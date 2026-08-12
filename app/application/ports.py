"""Порты — описание того, что сценариям нужно от внешнего мира, без подробностей «как».

Сценарий говорит: «мне нужно уметь сохранить запись и найти записи мастера за день».
Как именно — через PostgreSQL, через файл или через заглушку в тесте — его не касается.

Это и есть контракт между слоями: `application` зависит от этого описания,
а `infrastructure` обязуется его выполнить.
"""

from __future__ import annotations

from datetime import date
from typing import Protocol

from app.domain.booking import Booking


class BookingRepository(Protocol):
    """Хранилище записей."""

    def add(self, booking: Booking) -> Booking:
        """Сохранить запись и вернуть её с присвоенным идентификатором."""
        ...

    def get(self, booking_id: int) -> Booking | None:
        ...

    def list_for_master_on(self, master_id: int, day: date) -> list[Booking]:
        """Все записи мастера за день — нужны, чтобы проверить пересечения."""
        ...

    def update(self, booking: Booking) -> Booking:
        ...
