"""Сценарии: что происходит, когда клиент записывается или отменяет запись.

Слой сценариев — это оркестровка. Он не содержит правил (они в `domain`) и не знает,
как устроена база (это в `infrastructure`). Он соединяет одно с другим в нужном порядке.
"""

from __future__ import annotations

from datetime import datetime

from app.application.ports import BookingRepository
from app.domain.booking import Booking, BookingError


def book_slot(
    repository: BookingRepository,
    *,
    master_id: int,
    service_id: int,
    client_name: str,
    client_phone: str,
    starts_at: datetime,
    duration_minutes: int,
) -> Booking:
    """Записать клиента на свободное время.

    ВАЖНО, и об этом отдельный урок курса: проверка «свободно ли время» здесь недостаточна.
    Между чтением списка записей и сохранением новой проходит время, и за эти миллисекунды
    другой клиент может занять тот же слот — тогда в базе окажутся две записи на одно время.
    Настоящая защита — ограничение на уровне базы данных (см. migrations/0002),
    а эта проверка нужна, чтобы вернуть человеку понятное объяснение вместо ошибки базы.
    """
    candidate = Booking(
        id=None,
        master_id=master_id,
        service_id=service_id,
        client_name=client_name,
        client_phone=client_phone,
        starts_at=starts_at,
        duration_minutes=duration_minutes,
    )

    same_day = repository.list_for_master_on(master_id, starts_at.date())
    for existing in same_day:
        if candidate.overlaps(existing):
            raise BookingError(
                f"У мастера уже есть запись на это время "
                f"({existing.starts_at:%H:%M}–{existing.ends_at:%H:%M}). Выберите другое."
            )

    return repository.add(candidate)


def cancel_booking(repository: BookingRepository, *, booking_id: int, now: datetime) -> Booking:
    """Отменить существующую запись."""
    booking = repository.get(booking_id)
    if booking is None:
        raise BookingError("Запись не найдена.")
    return repository.update(booking.cancel(now))
