from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

app_name = "vehicles"

router = DefaultRouter()
router.register("assignments", views.VehicleAssignmentViewSet, basename="assignment")
router.register("maintenance-items", views.VehicleMaintenanceItemViewSet, basename="maintenance-item")
router.register("maintenance", views.VehicleMaintenanceViewSet, basename="maintenance")
router.register("expenses", views.VehicleExpenseViewSet, basename="expense")
router.register("", views.VehicleViewSet, basename="vehicle")

urlpatterns = [
    path("", include(router.urls)),
]

# Resulting endpoints (mounted at /api/vehicles/ in the project urls.py):
#
#   /                               list, create vehicles
#   <pk>/                           retrieve, update, delete a vehicle
#   <pk>/assign/                    @action(detail=True, POST)  -> assign to a user
#   <pk>/unassign/                  @action(detail=True, POST)  -> unassign from a user
#   <pk>/maintenance/               @action(detail=True, GET)   -> that vehicle's maintenance records
#   <pk>/expenses/                  @action(detail=True, GET)   -> that vehicle's expenses
#
#   assignments/                    list, create
#   assignments/<pk>/               retrieve, delete
#
#   maintenance/                    list, create
#   maintenance/<pk>/               retrieve, update, delete
#   maintenance-items/              list, create
#   maintenance-items/<pk>/         retrieve, update, delete
#
#   expenses/                       list, create (multipart for bill_image)
#   expenses/<pk>/                  retrieve, update, delete
#   expenses/summary/               @action(detail=False, GET) -> totals by type/period