from django.contrib import admin

from .models import (
    Location,
    Product,
    InventoryItem,
    StockMovement,
)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "name",
        "is_active",
        "created_at",
    )
    list_filter = (
        "is_active",
        "created_at",
    )
    search_fields = (
        "code",
        "name",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "barcode",
        "unit",
        "total_quantity",
        "is_active",
    )
    list_filter = (
        "unit",
        "is_active",
    )
    search_fields = (
        "name",
        "barcode",
    )
    readonly_fields = (
        "public_id",
        "created_at",
        "updated_at",
        "total_quantity",
    )


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = (
        "product",
        "location",
        "quantity",
        "reorder_level",
        "is_low_stock",
        "updated_by",
    )
    list_filter = (
        "location",
        "product__is_active",
    )
    search_fields = (
        "product__name",
        "product__barcode",
        "location__code",
        "location__name",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
        "updated_by",
        "is_low_stock",
    )

    autocomplete_fields = (
        "product",
        "location",
    )

    @admin.display(boolean=True, description="Low Stock")
    def is_low_stock(self, obj):
        return obj.quantity <= obj.reorder_level


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = (
        "inventory_item",
        "change",
        "quantity_after",
        "reason",
        "performed_by",
        "created_at",
    )

    list_filter = (
        "reason",
        "created_at",
    )

    search_fields = (
        "inventory_item__product__name",
        "inventory_item__product__barcode",
        "reference",
        "note",
    )

    readonly_fields = (
        "inventory_item",
        "change",
        "quantity_after",
        "reason",
        "reference",
        "note",
        "performed_by",
        "created_at",
    )

    autocomplete_fields = (
        "inventory_item",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

