from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, col, select

from ..db import get_session
from ..models import Booking, Room, SlotPublic

TZ = ZoneInfo("Europe/Berlin")
router = APIRouter(prefix="/api/rooms", tags=["rooms"])


@router.get("")
def list_rooms(
    capacity: int | None = Query(default=None, gt=0),
    building: str | None = None,
    equipment: list[str] = Query(default=[]),      # ?equipment=beamer&equipment=whiteboard
    free_from: datetime | None = None,
    free_to: datetime | None = None,
    session: Session = Depends(get_session),
) -> list[Room]:
    stmt = select(Room).where(col(Room.bookable).is_(True))
    if capacity:
        stmt = stmt.where(Room.capacity >= capacity)
    if building:
        stmt = stmt.where(Room.building == building)
    if equipment:
        stmt = stmt.where(col(Room.equipment).contains(equipment))
    if (free_from is None) != (free_to is None):
        raise HTTPException(422, "free_from und free_to nur zusammen angeben")
    if free_from and free_to:
        if free_to <= free_from:
            raise HTTPException(422, "free_to muss nach free_from liegen")
        busy = select(Booking.room_id).where(
            Booking.status == "active",
            Booking.starts_at < free_to,    # zwei halboffene Intervalle überschneiden
            Booking.ends_at > free_from,    # sich genau dann, wenn beides gilt
        )
        stmt = stmt.where(col(Room.id).not_in(busy))
    return session.exec(stmt.order_by(Room.name)).all()


@router.get("/{room_id}")
def get_room(room_id: int, session: Session = Depends(get_session)) -> Room:
    room = session.get(Room, room_id)
    if room is None:
        raise HTTPException(404, "Raum nicht gefunden")
    return room


@router.get("/{room_id}/bookings")
def room_day(
    room_id: int,
    day: date = Query(alias="date"),
    session: Session = Depends(get_session),
) -> list[SlotPublic]:
    if session.get(Room, room_id) is None:
        raise HTTPException(404, "Raum nicht gefunden")
    start = datetime.combine(day, time.min, tzinfo=TZ)   # Mitternacht Ortszeit
    end = start + timedelta(days=1)
    stmt = (
        select(Booking)
        .where(Booking.room_id == room_id, Booking.status == "active",
               Booking.starts_at < end, Booking.ends_at > start)
        .order_by(Booking.starts_at)
    )
    return session.exec(stmt).all()