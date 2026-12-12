CREATE EXTENSION IF NOT EXISTS btree_gist;   -- nötig für "room_id WITH =" im Constraint

CREATE TABLE users (
    id            SERIAL PRIMARY KEY,
    email         TEXT NOT NULL UNIQUE,
    name          TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL DEFAULT 'student'
                  CHECK (role IN ('student', 'staff', 'admin'))
);

CREATE TABLE rooms (
    id        SERIAL PRIMARY KEY,
    name      TEXT NOT NULL UNIQUE,
    building  TEXT NOT NULL,
    capacity  INT  NOT NULL CHECK (capacity > 0),
    equipment TEXT[] NOT NULL DEFAULT '{}',
    bookable  BOOLEAN NOT NULL DEFAULT TRUE,
    version   INT NOT NULL DEFAULT 1
);

CREATE TABLE bookings (
    id         SERIAL PRIMARY KEY,
    room_id    INT NOT NULL REFERENCES rooms(id),
    user_id    INT NOT NULL REFERENCES users(id),
    starts_at  TIMESTAMPTZ NOT NULL,
    ends_at    TIMESTAMPTZ NOT NULL,
    purpose    TEXT NOT NULL DEFAULT '',
    status     TEXT NOT NULL DEFAULT 'active'
               CHECK (status IN ('active', 'cancelled')),
    version    INT NOT NULL DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (ends_at > starts_at),
    -- Kern des Projekts: keine zwei AKTIVEN Buchungen eines Raums,
    -- deren Zeitbereiche [starts_at, ends_at) sich überschneiden (&&)
    CONSTRAINT no_overlap EXCLUDE USING gist (
        room_id WITH =,
        tstzrange(starts_at, ends_at) WITH &&
    ) WHERE (status = 'active')
);
CREATE INDEX bookings_user_idx ON bookings (user_id);

CREATE TABLE idempotency_keys (
    key           UUID PRIMARY KEY,
    user_id       INT NOT NULL REFERENCES users(id),
    request_hash  TEXT NOT NULL,
    status_code   INT,
    response_body JSONB,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);