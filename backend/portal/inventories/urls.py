from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

app_name = "inventories"

router = DefaultRouter()
router.register("locations", views.LocationViewSet, basename="location")
router.register("products", views.ProductViewSet, basename="product")
router.register("items", views.InventoryItemViewSet, basename="item")
router.register("movements", views.StockMovementViewSet, basename="movement")

urlpatterns = [
    # Move stock of a product between two locations.
    path("transfer/", views.TransferStockView.as_view(), name="transfer"),
    path("", include(router.urls)),
]

# Resulting endpoints (mounted at /api/inventories/ in the project urls.py):
#
#   locations/                      list, create
#   locations/<pk>/                 retrieve, update, delete
#   products/                       list, create
#   products/<public_id>/           retrieve, update, delete (soft)
#   items/                          list, create
#   items/<pk>/                     retrieve, update
#   items/low-stock/                @action(detail=False)  -> low-stock items
#   items/<pk>/adjust/              @action(detail=True)   -> adjust_stock()
#   items/<pk>/movements/           @action(detail=True)   -> ledger for one item
#   movements/                      list (read-only)
#   movements/<pk>/                 retrieve (read-only)
#   transfer/                       POST: transfer_stock()