"""Хранение записей в PostgreSQL — выполнение контракта из app/application/ports.py."""

from __future__ import annotations

from datetime import date, datetime, time

import psycopg

from app.domain.booking import Booking, BookingError, BookingStatus
from app.infrastructure.db import connection

SLOT_TAKEN = "Это время только что занял другой клиент. Выберите, пожалуйста, другое."

_COLUMNS = (
    "id, master_id, service_id, client_name, client_phone, "
    "starts_at, duration_minutes, status"
)


def _to_booking(row: dict) -> Booking:
    return Booking(
        id=row["id"],
        master_id=row["master_id"],
        service_id=row["service_id"],
        client_name=row["client_name"],
        client_phone=row["client_phone"],
        starts_at=row["starts_at"],
        duration_minutes=row["duration_minutes"],
        status=BookingStatus(row["status"]),
    )


class PostgresBookingRepository:
    def add(self, booking: Booking) -> Booking:
        """Сохранить запись.

        Проверка «свободно ли время» в сценарии не даёт гарантии: между проверкой и записью
        проходит время, и два одновременных клиента оба видят слот свободным. Гарантию даёт
        ограничение базы (migrations/0002) — но оно падает технической ошибкой, а не понятным
        отказом. Поэтому здесь ошибка базы переводится на человеческий язык: без этого второй
        клиент видел «Internal Server Error» вместо объяснения (проверено drills/05).

        Второй сюрприз: при одновременной вставке PostgreSQL иногда обнаруживает взаимную
        блокировку раньше, чем нарушение ограничения, и обрывает одну из транзакций с
        DeadlockDetected. Это не ошибка данных, а следствие гонки, поэтому такую попытку
        имеет смысл повторить: со второго раза конкурент уже закончил, и мы либо запишемся,
        либо получим честный отказ «занято».
        """
        try:
            return self._insert(booking)
        except psycopg.errors.ExclusionViolation as error:
            raise BookingError(SLOT_TAKEN) from error
        except (psycopg.errors.DeadlockDetected, psycopg.errors.SerializationFailure):
            pass  # разошлись с конкурентом — пробуем ещё раз

        try:
            return self._insert(booking)
        except psycopg.errors.ExclusionViolation as error:
            raise BookingError(SLOT_TAKEN) from error
        except (psycopg.errors.DeadlockDetected, psycopg.errors.SerializationFailure) as error:
            raise BookingError(SLOT_TAKEN) from error

    def _insert(self, booking: Booking) -> Booking:
        with connection() as conn:
            row = conn.execute(
                f"""
                INSERT INTO bookings
                    (master_id, service_id, client_name, client_phone, starts_at,
                     duration_minutes, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING {_COLUMNS}
                """,
                (
                    booking.master_id,
                    booking.service_id,
                    booking.client_name,
                    booking.client_phone,
                    booking.starts_at,
                    booking.duration_minutes,
                    booking.status.value,
                ),
            ).fetchone()
        return _to_booking(row)

    def get(self, booking_id: int) -> Booking | None:
        with connection() as conn:
            row = conn.execute(
                f"SELECT {_COLUMNS} FROM bookings WHERE id = %s", (booking_id,)
            ).fetchone()
        return _to_booking(row) if row else None

    def list_for_master_on(self, master_id: int, day: date) -> list[Booking]:
        day_start = datetime.combine(day, time.min)
        day_end = datetime.combine(day, time.max)
        with connection() as conn:
            rows = conn.execute(
                f"""
                SELECT {_COLUMNS} FROM bookings
                WHERE master_id = %s AND starts_at BETWEEN %s AND %s
                ORDER BY starts_at
                """,
                (master_id, day_start, day_end),
            ).fetchall()
        return [_to_booking(r) for r in rows]

    def update(self, booking: Booking) -> Booking:
        with connection() as conn:
            row = conn.execute(
                f"""
                UPDATE bookings
                   SET status = %s, starts_at = %s, duration_minutes = %s
                 WHERE id = %s
                RETURNING {_COLUMNS}
                """,
                (booking.status.value, booking.starts_at, booking.duration_minutes, booking.id),
            ).fetchone()
        return _to_booking(row)
