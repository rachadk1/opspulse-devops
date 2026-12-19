from datetime import datetime, timezone
import os
from pathlib import Path

from sqlalchemy import (Column, DateTime, Integer, MetaData, String, Table,
                        URL, create_engine, select)


tickets = Table(
    "tickets", MetaData(),
    Column("id", Integer, primary_key=True),
    Column("created_at", DateTime(timezone=True), nullable=False),
    *(Column(key, String, nullable=False) for key in
      ("title", "description", "category", "assigned_to", "priority", "status")),
)


def database():
    password = os.getenv("APP_DB_PASSWORD")
    if not password:
        password = (Path(__file__).resolve().parents[2] / ".app-password").read_text().strip()
    url = URL.create("postgresql+psycopg", username="opspulse_app", password=password,
                     host=os.getenv("DB_HOST", "127.0.0.1"), port=5432, database="opspulse")
    return create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 3})


def serialize(row):
    if row is None:
        raise KeyError("ticket")
    data = dict(row)
    data["reference"] = f"INC{data['id']:04d}"
    data["created_at"] = data["created_at"].isoformat()
    return data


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
    def __init__(self, engine=None):
        self.engine = engine if engine is not None else database()

    def probe(self):
        with self.engine.connect() as conn:
            conn.execute(select(tickets).limit(0))

    def write(self, statement):
        with self.engine.begin() as conn:
            return serialize(conn.execute(statement.returning(tickets)).mappings().first())

    def create(self, data):
        fields = validate(data)
        if "title" not in fields:
            raise ValueError("title is required")
        values = dict(priority="Medium", status="Open", category="General",
                      assigned_to="", description="", created_at=datetime.now(timezone.utc))
        return self.write(tickets.insert().values(values | fields))

    def search(self, filters):
        with self.engine.connect() as conn:
            rows = conn.execute(select(tickets).filter_by(**filters).order_by(tickets.c.id))
            return [serialize(row) for row in rows.mappings()]

    def get(self, number):
        with self.engine.connect() as conn:
            return serialize(conn.execute(select(tickets).where(tickets.c.id == number)).mappings().first())

    def update(self, number, data):
        return self.write(tickets.update().where(tickets.c.id == number).values(validate(data)))

    def delete(self, number):
        self.write(tickets.delete().where(tickets.c.id == number))
