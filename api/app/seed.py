from pwdlib import PasswordHash
from sqlmodel import Session, select

from .db import engine
from .models import Room, User

password_hash = PasswordHash.recommended()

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
    print("Testdaten angelegt")


if __name__ == "__main__":
    main()