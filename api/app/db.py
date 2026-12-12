import os

from sqlmodel import Session, create_engine

engine = create_engine(
    os.environ["DATABASE_URL"],
    pool_size=5,            # Verbindungen pro Instanz
    max_overflow=5,
    pool_pre_ping=True,     # erkennt tote Verbindungen, z. B. nach DB-Neustart
)


def get_session():
    with Session(engine) as session:
        yield session