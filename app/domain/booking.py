"""Правила предметной области: что в сервисе записи можно, а чего нельзя.

Это самый защищённый слой проекта. Здесь НЕТ базы данных, HTTP и внешних сервисов — только
правила. Благодаря этому их можно проверять мгновенно и без запуска приложения (см. tests/unit).

Если в этот файл захотелось добавить запрос к базе — значит, задача поставлена неверно.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum


class BookingStatus(str, Enum):
    """Состояния записи.

    Набор состояний — это не список слов, а решение о том, что вообще может
    произойти с записью.
    Каждое новое состояние стоит дорого: оно добавляет переходы, которые нужно
    продумать и проверить.
    """

    SCHEDULED = "scheduled"   # запись создана и ждёт
    COMPLETED = "completed"   # клиент пришёл, услуга оказана
    CANCELLED = "cancelled"   # запись отменена


# Разрешённые переходы. Всё, чего здесь нет, запрещено.
# Явная таблица переходов лучше россыпи проверок по коду: её видно целиком и легко обсуждать.
ALLOWED_TRANSITIONS: dict[BookingStatus, set[BookingStatus]] = {
    BookingStatus.SCHEDULED: {BookingStatus.COMPLETED, BookingStatus.CANCELLED},
    BookingStatus.COMPLETED: set(),   # завершённую запись уже не изменить
    BookingStatus.CANCELLED: set(),   # отменённую — тоже
}

# За сколько до начала клиент ещё может отменить запись сам.
CANCELLATION_DEADLINE = timedelta(hours=2)


class BookingError(Exception):
    """Нарушение правила предметной области.

    Отдельный тип ошибки нужен, чтобы отличать «пользователь просит недопустимое»
    от «сломалась база» — это разные ситуации с разной реакцией.
    """


@dataclass(frozen=True)
class Booking:
    """Запись клиента на услугу.

    frozen=True означает, что объект нельзя менять на месте: любое изменение возвращает новую
    запись. Так исключается целый класс ошибок, когда объект незаметно поменяли в другом месте.
    """

    id: int | None
    master_id: int
    service_id: int
    client_name: str
    client_phone: str
    starts_at: datetime
    duration_minutes: int
    status: BookingStatus = BookingStatus.SCHEDULED

    @property
    def ends_at(self) -> datetime:
        return self.starts_at + timedelta(minutes=self.duration_minutes)

    def overlaps(self, other: Booking) -> bool:
        """Пересекается ли эта запись с другой у того же мастера.

        Главный инвариант сервиса: у одного мастера не может быть двух записей на одно время.
        Обратите внимание на строгие сравнения: запись с 10:00 до 11:00 и запись с 11:00 не
        пересекаются. Такие граничные случаи и есть места, где рождаются тихие ошибки.
        """
        if self.master_id != other.master_id:
            return False
        if BookingStatus.CANCELLED in (self.status, other.status):
            return False
        return self.starts_at < other.ends_at and other.starts_at < self.ends_at

    def cancel(self, now: datetime) -> Booking:
        """Отменить запись.

        `now` передаётся аргументом, а не берётся внутри через datetime.now(). Это позволяет
        проверить поведение «за час до начала» в тесте, не переводя часы на компьютере.
        """
        self._ensure_transition(BookingStatus.CANCELLED)
        if self.starts_at - now < CANCELLATION_DEADLINE:
            raise BookingError(
                "Отменить запись можно не позднее чем за 2 часа до начала. "
                "Позже — только через администратора."
            )
        return self._with_status(BookingStatus.CANCELLED)

    def complete(self) -> Booking:
        self._ensure_transition(BookingStatus.COMPLETED)
        return self._with_status(BookingStatus.COMPLETED)

    def _ensure_transition(self, new_status: BookingStatus) -> None:
        if new_status not in ALLOWED_TRANSITIONS[self.status]:
            raise BookingError(
                f"Запись в состоянии «{self.status.value}» нельзя перевести "
                f"в «{new_status.value}»."
            )

    def _with_status(self, status: BookingStatus) -> Booking:
        return Booking(
            id=self.id,
            master_id=self.master_id,
            service_id=self.service_id,
            client_name=self.client_name,
            client_phone=self.client_phone,
            starts_at=self.starts_at,
            duration_minutes=self.duration_minutes,
            status=status,
        )
