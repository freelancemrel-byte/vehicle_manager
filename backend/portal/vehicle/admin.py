from django.contrib import admin

from .models import (
    Vehicle,
    VehicleAssignment,
    VehicleMaintenance,
    VehicleMaintenanceItem,
    VehicleExpense,
)


class VehicleAssignmentInline(admin.TabularInline):
    model = VehicleAssignment
    extra = 0


class VehicleMaintenanceInline(admin.TabularInline):
    model = VehicleMaintenance
    extra = 0


class VehicleExpenseInline(admin.TabularInline):
    model = VehicleExpense
    extra = 0


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "manufacturer",
        "model",
        "license_plate",
        "year",
        "mileage",
        "is_active",
    )
    list_filter = (
        "manufacturer",
        "year",
        "is_active",
    )
    search_fields = (
        "name",
        "model",
        "manufacturer",
        "vin",
        "license_plate",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    inlines = [
        VehicleAssignmentInline,
        VehicleMaintenanceInline,
        VehicleExpenseInline,
    ]


@admin.register(VehicleAssignment)
class VehicleAssignmentAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle",
        "user",
        "assigned_at",
    )
    list_filter = ("assigned_at",)
    search_fields = (
        "vehicle__name",
        "vehicle__license_plate",
        "user__email",
    )
    readonly_fields = (
        "assigned_at",
        "updated_at",
    )


class VehicleMaintenanceItemInline(admin.TabularInline):
    model = VehicleMaintenanceItem
    extra = 1


@admin.register(VehicleMaintenance)
class VehicleMaintenanceAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle",
        "maintenance_type",
        "maintenance_date",
    )
    list_filter = (
        "maintenance_type",
        "maintenance_date",
    )
    search_fields = (
        "vehicle__name",
        "vehicle__license_plate",
        "notes",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    inlines = [
        VehicleMaintenanceItemInline,
    ]


@admin.register(VehicleMaintenanceItem)
class VehicleMaintenanceItemAdmin(admin.ModelAdmin):
    list_display = (
        "maintenance",
        "items",
    )
    search_fields = (
        "maintenance__vehicle__name",
        "items__name",
    )


@admin.register(VehicleExpense)
class VehicleExpenseAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle",
        "expense_type",
        "amount",
        "odometer_reading",
        "expense_date",
    )
    list_filter = (
        "expense_type",
        "expense_date",
    )
    search_fields = (
        "vehicle__name",
        "vehicle__license_plate",
        "notes",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
