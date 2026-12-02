import uuid

from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models, transaction
from django.db.models import F, Q
from django.utils.translation import gettext_lazy as _


class InsufficientStockError(Exception):
    """Raised when a stock adjustment would take quantity below zero."""


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)

    class Meta:
        abstract = True


class Location(TimeStampedModel):
    """A physical place where stock is kept (warehouse, shelf, bin...)."""

    code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.name}"


barcode_validator = RegexValidator(
    regex=r"^[A-Za-z0-9._\-]+$",
    message=_("Barcode may only contain letters, digits, '.', '_' and '-'."),
)


class Product(TimeStampedModel):
    """Catalog entry: WHAT the thing is. Holds no quantity or location."""
    choices = [
        ("pcs", "Pieces"),
        ("kg", "Kilograms"),
        ("g", "Grams"),
        ("l", "Liters"),
        ("ml", "Milliliters"),
        ("m", "Meters"),
        ("cm", "Centimeters"),
        ("mm", "Millimeters"),
        ("ft", "Feet"),
        ("in", "Inches"),
        ("yd", "Yards"),
        ("oz", "Ounces"),
        ("lb", "Pounds"),
        ("box", "Box"),
        ("pack", "Pack"),
        ("set", "Set"),
        ("roll", "Roll"),
        ("sheet", "Sheet"),
        ("tube", "Tube"),
        ("bottle", "Bottle"),
        ("can", "Can"),
        ("jar", "Jar"),
        ("bag", "Bag"),
    ]
    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    name = models.CharField(max_length=150, db_index=True)
    barcode = models.CharField(
        max_length=50, unique=True, validators=[barcode_validator]
    )
    unit = models.CharField(max_length=20, default="pcs",choices=choices)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.CheckConstraint(
                condition=~Q(barcode=""), name="product_barcode_not_empty"
            ),
        ]

    def __str__(self):
        return f"{self.name} ({self.barcode})"

    def save(self, *args, **kwargs):
        if self.barcode:
            self.barcode = self.barcode.strip()
        super().save(*args, **kwargs)

    @property
    def total_quantity(self):
        return (
            self.stock.aggregate(total=models.Sum("quantity"))["total"] or 0
        )


class InventoryItemQuerySet(models.QuerySet):
    def active(self):
        return self.filter(product__is_active=True, location__is_active=True)

    def low_stock(self):
        return self.active().filter(quantity__lte=F("reorder_level"))

    def out_of_stock(self):
        return self.active().filter(quantity=0)


class InventoryItem(TimeStampedModel):
    """Stock record: HOW MANY of a Product are at a Location."""

    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="stock"
    )
    location = models.ForeignKey(
        Location, on_delete=models.PROTECT, related_name="items"
    )

    # Treat as read-only outside adjust_stock() so every change is audited.
    quantity = models.PositiveIntegerField(default=0)
    reorder_level = models.PositiveIntegerField(
        default=0, help_text=_("Flag as low stock at or below this quantity.")
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        editable=False,
    )

    objects = InventoryItemQuerySet.as_manager()

    class Meta:
        ordering = ["product__name", "location__code"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "location"], name="uniq_product_per_location"
            ),
            models.CheckConstraint(
                condition=Q(quantity__gte=0), name="inventoryitem_quantity_gte_0"
            ),
        ]
        indexes = [models.Index(fields=["location", "quantity"])]

    def __str__(self):
        return f"{self.product.name} @ {self.location.code}: {self.quantity}"

    @property
    def is_low_stock(self):
        return self.quantity <= self.reorder_level

    @transaction.atomic
    def adjust_stock(self, delta, *, reason, user=None, reference="", note=""):
        """Atomically change quantity by `delta` and record a StockMovement."""
        if delta == 0:
            raise ValueError("delta must be non-zero.")

        locked = type(self).objects.select_for_update().get(pk=self.pk)
        new_quantity = locked.quantity + delta
        if new_quantity < 0:
            raise InsufficientStockError(
                f"Cannot remove {-delta} of '{locked.product.name}' from "
                f"{locked.location.code}: only {locked.quantity} in stock."
            )

        locked.quantity = new_quantity
        locked.updated_by = user
        locked.save(update_fields=["quantity", "updated_by", "updated_at"])

        movement = StockMovement.objects.create(
            inventory_item=locked,
            change=delta,
            quantity_after=new_quantity,
            reason=reason,
            reference=reference,
            note=note,
            performed_by=user,
        )
        self.quantity = new_quantity
        return movement


class StockMovement(models.Model):
    """Immutable audit ledger of every quantity change."""

    class Reason(models.TextChoices):
        PURCHASE = "purchase", _("Purchase / receiving")
        SALE = "sale", _("Sale / issue")
        RETURN = "return", _("Customer return")
        DAMAGE = "damage", _("Damaged / expired")
        COUNT = "count", _("Stock-take correction")
        TRANSFER = "transfer", _("Transfer")
        INITIAL = "initial", _("Initial stock")

    inventory_item = models.ForeignKey(
        InventoryItem, on_delete=models.PROTECT, related_name="movements"
    )
    change = models.IntegerField(help_text=_("Positive = in, negative = out."))
    quantity_after = models.PositiveIntegerField()
    reason = models.CharField(max_length=20, choices=Reason.choices)
    reference = models.CharField(max_length=100, blank=True, default="")
    note = models.TextField(blank=True, default="")
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    created_at = models.DateTimeField(auto_now_add=True, editable=False)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["inventory_item", "-created_at"])]
        constraints = [
            models.CheckConstraint(
                condition=~Q(change=0), name="stockmovement_change_non_zero"
            ),
        ]

    def __str__(self):
        return f"{self.inventory_item_id}: {self.change:+d} ({self.reason})"

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("StockMovement records are immutable.")
        super().save(*args, **kwargs)


@transaction.atomic
def transfer_stock(product, from_location, to_location, quantity, *, user=None, reference=""):
    """Move stock of a product between two locations, all-or-nothing."""
    if quantity <= 0:
        raise ValueError("quantity must be positive.")
    if from_location.pk == to_location.pk:
        raise ValueError("Source and destination must differ.")

    source = InventoryItem.objects.get(product=product, location=from_location)
    dest, created = InventoryItem.objects.get_or_create(
        product=product, location=to_location
    )

    # Lock both rows in a consistent order to avoid deadlocks between
    # opposite transfers running at the same time.
    list(
        InventoryItem.objects.select_for_update()
        .filter(pk__in=[source.pk, dest.pk])
        .order_by("pk")
    )

    reason = StockMovement.Reason.TRANSFER
    source.adjust_stock(-quantity, reason=reason, user=user, reference=reference)
    dest.adjust_stock(quantity, reason=reason, user=user, reference=reference)