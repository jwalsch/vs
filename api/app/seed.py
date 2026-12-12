from pwdlib import PasswordHash
from sqlmodel import Session, select

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo 

from .db import engine
from .models import Room, User, Booking

password_hash = PasswordHash.recommended()

TZ = ZoneInfo("Europe/Berlin")

USERS = [ 
    ("student1@campus.test", "Student Eins", "test123", "student"),
    ("student2@campus.test", "Student Zwei", "test123", "student"),
    ("admin@campus.test", "Admin", "admin123", "admin"),
]
ROOMS = [
    ("A1.101", "A", 30, ["beamer", "whiteboard"]),
    ("A1.102", "A", 12, ["whiteboard"]),
    ("B2.010", "B", 80, ["beamer", "mikrofon"]),
    ("C0.005", "C", 6, []),
]

BOOKING = [
    ("A1.101", "student1@campus.test", 1, time(10,0), time(12,0), "Lerngruppe 1")
]

def main() -> None:
    with Session(engine) as session:
        for email, name, password, role in USERS:
            if not session.exec(select(User).where(User.email == email)).first():
                session.add(User(email=email, name=name, role=role,
                                 password_hash=password_hash.hash(password)))
        for name, building, capacity, equipment in ROOMS:
            if not session.exec(select(Room).where(Room.name == name)).first():
                session.add(Room(name=name, building=building,
                                 capacity=capacity, equipment=equipment))
        session.commit()

        today = datetime.now(TZ).date()
        for room_name, email, days, start, end, zweck in BOOKING:
            room = session.exec(select(Room).where(Room.name == room_name)).one()
            user = session.exec(select(User).where(User.email == email)).one()
            day = today + timedelta(days=days)
            start = datetime.combine(day,start,tzinfo=TZ)
            end = datetime.combine(day,end, tzinfo=TZ)

            busy = session.exec(select(Booking).where(Booking.room_id == room.id, Booking.status == "active", Booking.starts_at > end, Booking.ends_at >start)).first()

            if not busy:
                session.add(Booking(room_id = room.id, user_id = user.id, starts_at = start, ends_at = end, purpose = zweck))
                session.commit()

    print("Testdaten angelegt")


if __name__ == "__main__":
    main()