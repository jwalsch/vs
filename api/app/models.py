from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import Column, String
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


# ---------- Tabellen ----------

class User(SQLModel, table=True):
    __tablename__ = "users"
    id: int | None = Field(default=None, primary_key=True)
    email: str
    name: str
    password_hash: str
    role: str = "student"


class Room(SQLModel, table=True):
    __tablename__ = "rooms"
    id: int | None = Field(default=None, primary_key=True)
    name: str
    building: str
    capacity: int
    equipment: list[str] = Field(
        default_factory=list, sa_column=Column(ARRAY(String), nullable=False)
    )
    bookable: bool = True
    version: int = 1


class Booking(SQLModel, table=True):
    __tablename__ = "bookings"
    id: int | None = Field(default=None, primary_key=True)
    room_id: int = Field(foreign_key="rooms.id")
    user_id: int = Field(foreign_key="users.id")
    starts_at: datetime
    ends_at: datetime
    purpose: str = ""
    status: str = "active"
    version: int = 1
    created_at: datetime = Field(default_factory=utcnow)


class IdempotencyKey(SQLModel, table=True):
    __tablename__ = "idempotency_keys"
    key: UUID = Field(primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    request_hash: str
    status_code: int | None = None
    response_body: dict | None = Field(default=None, sa_column=Column(JSONB))
    created_at: datetime = Field(default_factory=utcnow)


# ---------- Schemas für Ein- und Ausgabe ----------

class UserPublic(SQLModel):          # ohne password_hash!
    id: int
    email: str
    name: str
    role: str


class RoomCreate(SQLModel):
    name: str
    building: str
    capacity: int = Field(gt=0)
    equipment: list[str] = []
    bookable: bool = True


class RoomUpdate(SQLModel):          # alle Felder optional (PATCH)
    name: str | None = None
    building: str | None = None
    capacity: int | None = Field(default=None, gt=0)
    equipment: list[str] | None = None
    bookable: bool | None = None


class BookingCreate(SQLModel):
    room_id: int
    starts_at: datetime
    ends_at: datetime
    purpose: str = Field(default="", max_length=200)


class BookingUpdate(SQLModel):
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    purpose: str | None = Field(default=None, max_length=200)


class BookingPublic(SQLModel):
    id: int
    room_id: int
    user_id: int
    starts_at: datetime
    ends_at: datetime
    purpose: str
    status: str
    version: int


class SlotPublic(SQLModel):          # Tagesansicht: wer gebucht hat, bleibt privat
    starts_at: datetime
    ends_at: datetime