from dataclasses import dataclass


@dataclass
class Vehicle:
    id: int
    plate_number: str
    make: str
    model: str
    year: int
    status: str  # "Available", "Assigned", "Maintenance"