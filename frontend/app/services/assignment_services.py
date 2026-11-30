from datetime import datetime

from ..models.abstracts.reposetory import Repository
from ..models.assingments import Assignment, PENDING, APPROVED, REJECTED
from .vehicle_services import VehicleService

AVAILABLE = "Available"
ASSIGNED = "Assigned"


class AssignmentService(Repository):

    _assignments = []
    _next_id = 1

    def __init__(self, vehicle_service=None):
        self.vehicle_service = vehicle_service or VehicleService()

    # ---------- Repository ----------

    def get(self, filters: dict = None):
        filters = filters or {}
        result = list(self._assignments)

        for key in ("id", "vehicle_id", "user_id", "status"):
            if key in filters:
                result = [a for a in result if getattr(a, key) == filters[key]]

        return result

    def create(self, data: dict):
        assignment = Assignment(
            id=AssignmentService._next_id,
            vehicle_id=data["vehicle_id"],
            user_id=data["user_id"],
            requested_by=data["requested_by"],
            status=data.get("status", PENDING),
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
            decided_by=data.get("decided_by"),
        )
        AssignmentService._assignments.append(assignment)
        AssignmentService._next_id += 1
        return assignment

    def update(self, id, data: dict):
        for assignment in self._assignments:
            if assignment.id == id:
                for key, value in data.items():
                    if hasattr(assignment, key) and key != "id":
                        setattr(assignment, key, value)
                return assignment
        return None

    def delete(self, id):
        for assignment in self._assignments:
            if assignment.id == id:
                AssignmentService._assignments.remove(assignment)
                return True
        return False

    # ---------- business rules ----------

    def submit(self, vehicle_id, user_id, actor):
        """Admins assign directly. Everyone else creates a pending request."""

        self._get_available_vehicle(vehicle_id)

        data = {
            "vehicle_id": vehicle_id,
            "user_id": user_id,
            "requested_by": actor.id,
        }

        if actor.is_admin:
            assignment = self.create({
                **data,
                "status": APPROVED,
                "decided_by": actor.id,
            })
            self._mark_assigned(vehicle_id)
            return assignment

        if self.get({"vehicle_id": vehicle_id, "status": PENDING}):
            raise ValueError("This vehicle already has a pending request.")

        return self.create({**data, "status": PENDING})

    def approve(self, assignment_id, actor):
        self._require_admin(actor)
        assignment = self._get_pending(assignment_id)
        self._get_available_vehicle(assignment.vehicle_id)

        assignment.status = APPROVED
        assignment.decided_by = actor.id
        self._mark_assigned(assignment.vehicle_id)
        return assignment

    def reject(self, assignment_id, actor):
        self._require_admin(actor)
        assignment = self._get_pending(assignment_id)

        assignment.status = REJECTED
        assignment.decided_by = actor.id
        return assignment

    # ---------- helpers ----------

    def _require_admin(self, actor):
        if actor is None or not actor.is_admin:
            raise PermissionError("Only admins can approve or reject requests.")

    def _get_pending(self, assignment_id):
        matches = self.get({"id": assignment_id, "status": PENDING})
        if not matches:
            raise ValueError("This request is no longer pending.")
        return matches[0]

    def _get_available_vehicle(self, vehicle_id):
        matches = self.vehicle_service.get({"id": vehicle_id})

        if not matches:
            raise ValueError("Vehicle not found.")

        vehicle = matches[0]
        if vehicle.status != AVAILABLE:
            raise ValueError(
                f"Vehicle {vehicle.plate_number} is not available "
                f"(status: {vehicle.status})."
            )
        return vehicle

    def _mark_assigned(self, vehicle_id):
        self.vehicle_service.update(vehicle_id, {"status": ASSIGNED})

        # Any other pending requests for this vehicle can no longer be met
        for other in self.get({"vehicle_id": vehicle_id, "status": PENDING}):
            other.status = REJECTED