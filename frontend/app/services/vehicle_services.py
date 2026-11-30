from ..models.abstracts.reposetory import Repository
from ..models.vehicle import Vehicle


class VehicleService(Repository):

    STATUSES = ["Available", "Assigned", "Maintenance"]

    # Class-level store, so every VehicleService instance shares the same data
    _vehicles = [
        Vehicle(1, "ABC-1234", "Toyota", "Hilux", 2021, "Assigned"),
        Vehicle(2, "XYZ-5678", "Ford", "Transit", 2019, "Available"),
        Vehicle(3, "LMN-4321", "Nissan", "Patrol", 2022, "Maintenance"),
        Vehicle(4, "QRS-8765", "Hyundai", "Accent", 2020, "Available"),
        Vehicle(5, "TUV-1357", "Toyota", "Corolla", 2018, "Assigned"),
    ]
    _next_id = 6

    def get(self, filters: dict = None):
        filters = filters or {}
        result = list(self._vehicles)

        if "id" in filters:
            result = [v for v in result if v.id == filters["id"]]

        status = filters.get("status")
        if status and status != "All":
            result = [v for v in result if v.status == status]

        search = (filters.get("search") or "").strip().lower()
        if search:
            result = [
                v for v in result
                if search in v.plate_number.lower()
                or search in v.make.lower()
                or search in v.model.lower()
                or search in str(v.year)
            ]

        return result

    def create(self, data: dict):
        vehicle = Vehicle(
            id=VehicleService._next_id,
            plate_number=data["plate_number"],
            make=data["make"],
            model=data["model"],
            year=int(data["year"]),
            status=data.get("status", "Available"),
        )
        VehicleService._vehicles.append(vehicle)
        VehicleService._next_id += 1
        return vehicle

    def update(self, id, data: dict):
        for vehicle in self._vehicles:
            if vehicle.id == id:
                for key, value in data.items():
                    if hasattr(vehicle, key) and key != "id":
                        setattr(vehicle, key, value)
                return vehicle
        return None

    def delete(self, id):
        for vehicle in self._vehicles:
            if vehicle.id == id:
                VehicleService._vehicles.remove(vehicle)
                return True
        return False