from datetime import datetime, timezone
from itertools import count
from threading import Lock


LIMITS = {"title": 150, "description": 4000, "category": 60, "assigned_to": 100}
CHOICES = {
    "priority": ("Low", "Medium", "High", "Critical"),
    "status": ("Open", "In Progress", "Resolved", "Closed"),
}


def validate(data):
    if not isinstance(data, dict) or not data:
        raise ValueError("Expected a non-empty JSON object")
    fields = {}
    for key, value in data.items():
        if key not in LIMITS and key not in CHOICES:
            raise ValueError(f"Unknown or read-only field: {key}")
        if not isinstance(value, str):
            raise ValueError(f"{key} must be a string")
        value = value.strip()
        if key in ("title", "category") and not value:
            raise ValueError(f"{key} cannot be empty")
        if key in LIMITS and len(value) > LIMITS[key]:
            raise ValueError(f"{key} exceeds {LIMITS[key]} characters")
        if key in CHOICES and value not in CHOICES[key]:
            raise ValueError(f"{key} must be one of: {', '.join(CHOICES[key])}")
        fields[key] = value
    return fields


class TicketStore:
    """Temporary single-process storage. Replace with PostgreSQL in phase 03."""

    def __init__(self):
        self.records = {}
        self.ids = count(1)
        self.lock = Lock()

    def create(self, data):
        fields = validate(data)
        if "title" not in fields:
            raise ValueError("title is required")
        with self.lock:
            number = next(self.ids)
            ticket = {
                "id": number, "reference": f"INC{number:04d}",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "priority": "Medium", "status": "Open", "category": "General",
                "assigned_to": "", "description": "", **fields,
            }
            self.records[number] = ticket
            return ticket

    def search(self, filters):
        with self.lock:
            return [t for t in self.records.values()
                    if all(t[k] == v for k, v in filters.items())]

    def get(self, number):
        with self.lock:
            return self.records[number]

    def update(self, number, data):
        fields = validate(data)
        with self.lock:
            ticket = self.records[number] | fields
            self.records[number] = ticket
            return ticket

    def delete(self, number):
        with self.lock:
            del self.records[number]
