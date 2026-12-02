import re
from datetime import date

from django.db import transaction
from rest_framework import serializers

from .models import (
    Vehicle,
    VehicleAssignment,
    VehicleExpense,
    VehicleMaintenance,
    VehicleMaintenanceItem,
)

# VINs are 17 chars, letters + digits, never I, O or Q.
VIN_RE = re.compile(r"^[A-HJ-NPR-Z0-9]{17}$")
MAX_BILL_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB


# --------------------------------------------------------------------------
# Vehicle
# --------------------------------------------------------------------------
class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = [
            "id",
            "name",
            "model",
            "manufacturer",
            "year",
            "vin",
            "license_plate",
            "color",
            "mileage",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_vin(self, value):
        value = value.strip().upper()
        if not VIN_RE.match(value):
            raise serializers.ValidationError(
                "VIN must be 17 characters (letters and digits, no I, O or Q)."
            )
        return value

    def validate_license_plate(self, value):
        return value.strip().upper()

    def validate_year(self, value):
        max_year = date.today().year + 1
        if not 1886 <= value <= max_year:
            raise serializers.ValidationError(
                f"Year must be between 1886 and {max_year}."
            )
        return value

    def validate_mileage(self, value):
        # Odometers don't go backwards.
        if self.instance is not None and value < self.instance.mileage:
            raise serializers.ValidationError(
                f"Mileage cannot be lower than the current value ({self.instance.mileage})."
            )
        return value


# --------------------------------------------------------------------------
# Assignment
# --------------------------------------------------------------------------
class VehicleAssignmentSerializer(serializers.ModelSerializer):
    vehicle_name = serializers.CharField(source="vehicle.name", read_only=True)
    license_plate = serializers.CharField(source="vehicle.license_plate", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = VehicleAssignment
        fields = [
            "id",
            "vehicle",
            "vehicle_name",
            "license_plate",
            "user",
            "user_email",
            "assigned_at",
            "updated_at",
        ]
        read_only_fields = ["id", "assigned_at", "updated_at"]
        # unique_together ('vehicle', 'user') gives an automatic validator.

    def validate_vehicle(self, vehicle):
        if not vehicle.is_active:
            raise serializers.ValidationError("Cannot assign an inactive vehicle.")
        return vehicle


# --------------------------------------------------------------------------
# Maintenance
# --------------------------------------------------------------------------
class VehicleMaintenanceItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="items.name", read_only=True)
    product_barcode = serializers.CharField(source="items.barcode", read_only=True)

    class Meta:
        model = VehicleMaintenanceItem
        fields = ["id", "maintenance", "items", "product_name", "product_barcode"]
        read_only_fields = ["id"]


class VehicleMaintenanceSerializer(serializers.ModelSerializer):
    vehicle_name = serializers.CharField(source="vehicle.name", read_only=True)
    # Items are managed through the maintenance-items endpoint.
    items = VehicleMaintenanceItemSerializer(many=True, read_only=True)

    class Meta:
        model = VehicleMaintenance
        fields = [
            "id",
            "vehicle",
            "vehicle_name",
            "maintenance_type",
            "maintenance_date",
            "notes",
            "items",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_vehicle(self, vehicle):
        if not vehicle.is_active:
            raise serializers.ValidationError("Vehicle is inactive.")
        return vehicle

    def validate_maintenance_date(self, value):
        if value > date.today():
            raise serializers.ValidationError("Maintenance date cannot be in the future.")
        return value


# --------------------------------------------------------------------------
# Expense
# --------------------------------------------------------------------------
class VehicleExpenseSerializer(serializers.ModelSerializer):
    vehicle_name = serializers.CharField(source="vehicle.name", read_only=True)

    class Meta:
        model = VehicleExpense
        fields = [
            "id",
            "vehicle",
            "vehicle_name",
            "expense_type",
            "amount",
            "odometer_reading",
            "expense_date",
            "notes",
            "bill_image",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def validate_expense_date(self, value):
        if value > date.today():
            raise serializers.ValidationError("Expense date cannot be in the future.")
        return value

    def validate_bill_image(self, image):
        if image and image.size > MAX_BILL_IMAGE_BYTES:
            raise serializers.ValidationError("Image must be 5 MB or smaller.")
        return image

    def validate(self, attrs):
        """Odometer readings must be consistent with the vehicle's history."""
        instance = self.instance
        vehicle = attrs.get("vehicle", getattr(instance, "vehicle", None))
        reading = attrs.get("odometer_reading", getattr(instance, "odometer_reading", None))
        when = attrs.get("expense_date", getattr(instance, "expense_date", None))

        if vehicle is None or reading is None or when is None:
            return attrs  # field-level errors will already be reported

        if not vehicle.is_active:
            raise serializers.ValidationError({"vehicle": "Vehicle is inactive."})

        others = VehicleExpense.objects.filter(vehicle=vehicle)
        if instance is not None:
            others = others.exclude(pk=instance.pk)

        previous = (
            others.filter(expense_date__lte=when).order_by("-expense_date", "-odometer_reading").first()
        )
        following = (
            others.filter(expense_date__gt=when).order_by("expense_date", "odometer_reading").first()
        )

        if previous and reading < previous.odometer_reading:
            raise serializers.ValidationError(
                {
                    "odometer_reading": (
                        f"Cannot be lower than {previous.odometer_reading}, "
                        f"recorded on {previous.expense_date}."
                    )
                }
            )
        if following and reading > following.odometer_reading:
            raise serializers.ValidationError(
                {
                    "odometer_reading": (
                        f"Cannot be higher than {following.odometer_reading}, "
                        f"recorded on {following.expense_date}."
                    )
                }
            )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        expense = super().create(validated_data)
        # Keep the vehicle's mileage in step with the newest reading.
        Vehicle.objects.filter(
            pk=expense.vehicle_id, mileage__lt=expense.odometer_reading
        ).update(mileage=expense.odometer_reading)
        return expense