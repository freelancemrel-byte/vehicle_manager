from rest_framework import serializers

from .models import (
    Location,
    Product,
    InventoryItem,
    StockMovement,
)


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = "__all__"
        read_only_fields = (
            "created_at",
            "updated_at",
        )


class ProductSerializer(serializers.ModelSerializer):
    total_quantity = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = "__all__"
        read_only_fields = (
            "public_id",
            "created_at",
            "updated_at",
            "total_quantity",
        )


class InventoryItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source="product.name",
        read_only=True
    )

    location_name = serializers.CharField(
        source="location.name",
        read_only=True
    )

    is_low_stock = serializers.ReadOnlyField()

    class Meta:
        model = InventoryItem
        fields = (
            "id",
            "product",
            "product_name",
            "location",
            "location_name",
            "quantity",
            "reorder_level",
            "is_low_stock",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "quantity",
            "created_at",
            "updated_at",
        )


class StockMovementSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source="inventory_item.product.name",
        read_only=True
    )

    location_name = serializers.CharField(
        source="inventory_item.location.name",
        read_only=True
    )

    performed_by_name = serializers.CharField(
        source="performed_by.username",
        read_only=True
    )

    class Meta:
        model = StockMovement
        fields = "__all__"
        read_only_fields = "__all__"