from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import DjangoModelPermissions, IsAuthenticated
from rest_framework.response import Response

from .models import (
    Vehicle,
    VehicleAssignment,
    VehicleExpense,
    VehicleMaintenance,
    VehicleMaintenanceItem,
)
from .serializers import (
    VehicleAssignmentSerializer,
    VehicleExpenseSerializer,
    VehicleMaintenanceItemSerializer,
    VehicleMaintenanceSerializer,
    VehicleSerializer,
)

User = get_user_model()


# --------------------------------------------------------------------------
# Shared building blocks
# --------------------------------------------------------------------------
class ModelPermissionsWithView(DjangoModelPermissions):
    """
    DRF's DjangoModelPermissions doesn't check `view_*` for GET requests.
    This enforces Django's built-in view_<model> permission as well.
    """

    perms_map = {
        **DjangoModelPermissions.perms_map,
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "HEAD": ["%(app_label)s.view_%(model_name)s"],
    }


class VehicleScopedMixin:
    """
    Staff/superusers see everything. Everyone else only sees records that
    belong to vehicles currently assigned to them.

    `vehicle_path` is the ORM path from this model to Vehicle
    ("" when the model IS Vehicle).
    """

    vehicle_path = "vehicle"

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_staff or user.is_superuser:
            return qs
        prefix = f"{self.vehicle_path}__" if self.vehicle_path else ""
        return qs.filter(**{f"{prefix}vehicleassignment__user": user}).distinct()


class BaseVehicleViewSet(VehicleScopedMixin, viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, ModelPermissionsWithView]
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]


# --------------------------------------------------------------------------
# Vehicles
# --------------------------------------------------------------------------
class VehicleViewSet(BaseVehicleViewSet):
    queryset = Vehicle.objects.all().order_by("name")
    serializer_class = VehicleSerializer
    vehicle_path = ""
    permission_classes = [IsAuthenticated, ModelPermissionsWithView]
    filterset_fields = ["is_active", "manufacturer", "year", "color"]
    search_fields = ["name", "model", "manufacturer", "vin", "license_plate"]
    ordering_fields = ["name", "year", "mileage", "created_at"]
    
    def perform_destroy(self, instance):
        # Soft delete: keeps maintenance/expense history intact.
        instance.is_active = False
        instance.save(update_fields=["is_active", "updated_at"])

    # ---- assignment -------------------------------------------------------
    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated],  # custom perm checked below
    )
    def assign(self, request, pk=None):
        if not request.user.has_perm("vehicles.can_assign_vehicle"):
            raise PermissionDenied("You cannot assign vehicles.")

        vehicle = self.get_object()
        user_id = request.data.get("user")
        if not user_id:
            raise ValidationError({"user": "This field is required."})

        user = get_object_or_404(User, pk=user_id)
        assignment, created = VehicleAssignment.objects.get_or_create(
            vehicle=vehicle, user=user
        )
        return Response(
            VehicleAssignmentSerializer(assignment).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated],
    )
    def unassign(self, request, pk=None):
        if not request.user.has_perm("vehicles.can_unassign_vehicle"):
            raise PermissionDenied("You cannot unassign vehicles.")

        vehicle = self.get_object()
        user_id = request.data.get("user")
        if not user_id:
            raise ValidationError({"user": "This field is required."})

        deleted, _ = VehicleAssignment.objects.filter(
            vehicle=vehicle, user_id=user_id
        ).delete()
        if not deleted:
            return Response(
                {"detail": "That user is not assigned to this vehicle."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)

    # ---- related lists ----------------------------------------------------
    def _paginated(self, queryset, serializer_class):
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = serializer_class(page, many=True, context={"request": self.request})
            return self.get_paginated_response(serializer.data)
        serializer = serializer_class(queryset, many=True, context={"request": self.request})
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def maintenance(self, request, pk=None):
        vehicle = self.get_object()
        qs = (
            VehicleMaintenance.objects.filter(vehicle=vehicle)
            .prefetch_related("items__items")
            .order_by("-maintenance_date")
        )
        return self._paginated(qs, VehicleMaintenanceSerializer)

    @action(detail=True, methods=["get"])
    def expenses(self, request, pk=None):
        vehicle = self.get_object()
        qs = VehicleExpense.objects.filter(vehicle=vehicle).order_by("-expense_date")
        return self._paginated(qs, VehicleExpenseSerializer)


# --------------------------------------------------------------------------
# Assignments (no update: unassign + assign again instead)
# --------------------------------------------------------------------------
class VehicleAssignmentViewSet(
    VehicleScopedMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    queryset = VehicleAssignment.objects.select_related("vehicle", "user").order_by(
        "-assigned_at"
    )
    serializer_class = VehicleAssignmentSerializer
    permission_classes = [IsAuthenticated, ModelPermissionsWithView]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["vehicle", "user"]
    ordering_fields = ["assigned_at"]

    def _require(self, perm):
        if not self.request.user.has_perm(f"vehicles.{perm}"):
            raise PermissionDenied()

    def perform_create(self, serializer):
        self._require("can_assign_vehicle")
        serializer.save()

    def perform_destroy(self, instance):
        self._require("can_unassign_vehicle")
        instance.delete()


# --------------------------------------------------------------------------
# Maintenance
# --------------------------------------------------------------------------
class VehicleMaintenanceViewSet(BaseVehicleViewSet):
    queryset = (
        VehicleMaintenance.objects.select_related("vehicle")
        .prefetch_related("items__items")
        .order_by("-maintenance_date")
    )
    serializer_class = VehicleMaintenanceSerializer

    filterset_fields = ["vehicle", "maintenance_type", "maintenance_date"]
    search_fields = ["notes", "vehicle__name", "vehicle__license_plate"]
    ordering_fields = ["maintenance_date", "created_at"]


class VehicleMaintenanceItemViewSet(BaseVehicleViewSet):
    queryset = VehicleMaintenanceItem.objects.select_related(
        "maintenance__vehicle", "items"
    )
    serializer_class = VehicleMaintenanceItemSerializer
    vehicle_path = "maintenance__vehicle"

    filterset_fields = ["maintenance", "items"]
    search_fields = ["items__name", "items__barcode"]


# --------------------------------------------------------------------------
# Expenses
# --------------------------------------------------------------------------
class VehicleExpenseViewSet(BaseVehicleViewSet):
    queryset = VehicleExpense.objects.select_related("vehicle").order_by("-expense_date")
    serializer_class = VehicleExpenseSerializer
    parser_classes = [JSONParser, MultiPartParser, FormParser]  # bill_image upload

    filterset_fields = ["vehicle", "expense_type", "expense_date"]
    search_fields = ["notes", "vehicle__name", "vehicle__license_plate"]
    ordering_fields = ["expense_date", "amount", "odometer_reading", "created_at"]

    @action(detail=False, methods=["get"])
    def summary(self, request):
        """
        Totals per expense type. Optional query params:
        ?vehicle=<id>&date_from=YYYY-MM-DD&date_to=YYYY-MM-DD
        """
        qs = self.filter_queryset(self.get_queryset()).order_by()

        date_from = request.query_params.get("date_from")
        date_to = request.query_params.get("date_to")
        try:
            if date_from:
                qs = qs.filter(expense_date__gte=date_from)
            if date_to:
                qs = qs.filter(expense_date__lte=date_to)
            by_type = list(
                qs.values("expense_type")
                .annotate(total=Sum("amount"), count=Count("id"))
                .order_by("expense_type")
            )
        except (ValueError, TypeError, DjangoValidationError):
            raise ValidationError({"detail": "Dates must be in YYYY-MM-DD format."})

        grand_total = sum((row["total"] or 0) for row in by_type)
        return Response({"by_type": by_type, "grand_total": grand_total})
