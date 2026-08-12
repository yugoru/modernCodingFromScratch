"""Интеграционные тесты: проверяют работу с настоящей базой данных.

Медленнее юнитов, потому что поднимают соединение и пишут в таблицы. Зато проверяют то,
что юнит-тест не увидит никогда: правильно ли составлен SQL, работают ли ограничения базы,
не рассыпается ли структура после миграции.

Запускаются только когда база доступна (то есть внутри `make test`). На голом компьютере
без Docker они пропускаются, а не падают — иначе новичок решит, что сломал проект.
"""

from datetime import datetime, timedelta

import pytest

from app.application.book_slot import book_slot
from app.domain.booking import BookingError, BookingStatus
from app.infrastructure.booking_repository import PostgresBookingRepository
from app.infrastructure.db import check_health

pytestmark = pytest.mark.skipif(not check_health(), reason="База недоступна — нужен `make up`")

TOMORROW_NOON = (datetime.now() + timedelta(days=1)).replace(
    hour=12, minute=0, second=0, microsecond=0
)


@pytest.fixture
def repository() -> PostgresBookingRepository:
    return PostgresBookingRepository()


def test_saved_booking_can_be_read_back(repository):
    created = book_slot(
        repository,
        master_id=901,
        service_id=1,
        client_name="Тест",
        client_phone="+79990000001",
        starts_at=TOMORROW_NOON,
        duration_minutes=60,
    )
    assert created.id is not None

    loaded = repository.get(created.id)
    assert loaded is not None
    assert loaded.client_name == "Тест"
    assert loaded.status is BookingStatus.SCHEDULED


def test_second_booking_on_same_slot_is_rejected(repository):
    """Главный инвариант сервиса: два клиента не могут занять одно время у одного мастера."""
    book_slot(
        repository,
        master_id=902,
        service_id=1,
        client_name="Первый",
        client_phone="+79990000002",
        starts_at=TOMORROW_NOON,
        duration_minutes=60,
    )

    with pytest.raises(BookingError):
        book_slot(
            repository,
            master_id=902,
            service_id=1,
            client_name="Второй",
            client_phone="+79990000003",
            starts_at=TOMORROW_NOON + timedelta(minutes=30),
            duration_minutes=60,
        )
