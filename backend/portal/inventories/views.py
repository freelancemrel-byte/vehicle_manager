from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.views import APIView

from .models import (
    Location,
    Product,
    InventoryItem,
    StockMovement,
    transfer_stock,
)
from .serializers import (
    LocationSerializer,
    ProductSerializer,
    InventoryItemSerializer,
    StockMovementSerializer,
)


class LocationViewSet(viewsets.ModelViewSet):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer

    filter_backends = [
        SearchFilter,
        OrderingFilter,
    ]

    search_fields = [
        "code",
        "name",
    ]

    ordering_fields = "__all__"


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = [
        "unit",
        "is_active",
    ]

    search_fields = [
        "name",
        "barcode",
    ]

    ordering_fields = [
        "name",
        "created_at",
    ]


class InventoryItemViewSet(viewsets.ModelViewSet):
    queryset = (
        InventoryItem.objects
        .select_related(
            "product",
            "location",
        )
    )

    serializer_class = InventoryItemSerializer

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = [
        "product",
        "location",
    ]

    search_fields = [
        "product__name",
        "product__barcode",
        "location__name",
    ]

    ordering_fields = [
        "quantity",
        "created_at",
    ]

    @action(detail=False, methods=["get"])
    def low_stock(self, request):
        queryset = InventoryItem.objects.low_stock()

        serializer = self.get_serializer(
            queryset,
            many=True
        )

        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def out_of_stock(self, request):
        queryset = InventoryItem.objects.out_of_stock()

        serializer = self.get_serializer(
            queryset,
            many=True
        )

        return Response(serializer.data)


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = (
        StockMovement.objects
        .select_related(
            "inventory_item",
            "inventory_item__product",
            "inventory_item__location",
            "performed_by",
        )
    )

    serializer_class = StockMovementSerializer

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = [
        "reason",
        "inventory_item",
    ]

    search_fields = [
        "reference",
        "note",
        "inventory_item__product__name",
    ]

    ordering_fields = [
        "created_at",
    ]
class TransferStockView(APIView):

    def post(self, request):

        product = Product.objects.get(
            pk=request.data["product"]
        )

        from_location = Location.objects.get(
            pk=request.data["from_location"]
        )

        to_location = Location.objects.get(
            pk=request.data["to_location"]
        )

        transfer_stock(
            product=product,
            from_location=from_location,
            to_location=to_location,
            quantity=int(request.data["quantity"]),
            user=request.user,
        )

        return Response(
            {"message": "Stock transferred successfully"},
            status=status.HTTP_200_OK,
        )