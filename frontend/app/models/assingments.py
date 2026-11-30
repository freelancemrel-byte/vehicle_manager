from dataclasses import dataclass
from typing import Optional

PENDING = "Pending"
APPROVED = "Approved"
REJECTED = "Rejected"


@dataclass
class Assignment:
    id: int
    vehicle_id: int
    user_id: int          # the person the vehicle is assigned to
    requested_by: int     # the person who submitted it
    status: str           # Pending / Approved / Rejected
    created_at: str = ""
    decided_by: Optional[int] = None