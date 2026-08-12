"""Юнит-тесты: проверяют правила предметной области.

Быстрые, потому что не трогают ни базу, ни сеть. Их можно прогонять хоть после каждой правки.
Именно сюда должны попадать критерии приёмки, сформулированные на этапе анализа.
"""

from datetime import datetime, timedelta

import pytest

from app.domain.booking import Booking, BookingError, BookingStatus


def make_booking(**overrides) -> Booking:
    """Заготовка записи. Тест переопределяет только то, что для него важно, —
    иначе за деталями не видно сути проверки."""
    defaults = dict(
        id=1,
        master_id=10,
        service_id=100,
        client_name="Ирина",
        client_phone="+79990000000",
        starts_at=datetime(2026, 9, 1, 12, 0),
        duration_minutes=60,
        status=BookingStatus.SCHEDULED,
    )
    return Booking(**{**defaults, **overrides})


class TestOverlap:
    def test_bookings_of_same_master_at_same_time_overlap(self):
        first = make_booking()
        second = make_booking(id=2, starts_at=datetime(2026, 9, 1, 12, 30))
        assert first.overlaps(second)

    def test_touching_bookings_do_not_overlap(self):
        """Запись 12:00–13:00 и запись с 13:00 не пересекаются.

        Граница — самое частое место ошибок. Если бы сравнение было нестрогим,
        мастер терял бы каждый второй слот, и заметили бы это далеко не сразу.
        """
        first = make_booking()
        second = make_booking(id=2, starts_at=datetime(2026, 9, 1, 13, 0))
        assert not first.overlaps(second)

    def test_different_masters_never_overlap(self):
        first = make_booking()
        second = make_booking(id=2, master_id=999)
        assert not first.overlaps(second)

    def test_cancelled_booking_frees_the_slot(self):
        first = make_booking()
        second = make_booking(id=2, status=BookingStatus.CANCELLED)
        assert not first.overlaps(second)


class TestCancellation:
    def test_can_cancel_long_before_start(self):
        booking = make_booking()
        cancelled = booking.cancel(now=datetime(2026, 9, 1, 8, 0))
        assert cancelled.status is BookingStatus.CANCELLED

    def test_cannot_cancel_less_than_two_hours_before(self):
        booking = make_booking()
        with pytest.raises(BookingError, match="не позднее"):
            booking.cancel(now=datetime(2026, 9, 1, 11, 0))

    def test_cancelling_does_not_change_original(self):
        """Запись неизменяема: отмена возвращает новую, старая остаётся прежней."""
        booking = make_booking()
        booking.cancel(now=datetime(2026, 9, 1, 8, 0))
        assert booking.status is BookingStatus.SCHEDULED


class TestTransitions:
    def test_cannot_cancel_completed_booking(self):
        booking = make_booking(status=BookingStatus.COMPLETED)
        with pytest.raises(BookingError, match="нельзя перевести"):
            booking.cancel(now=datetime(2026, 9, 1, 8, 0))

    def test_cannot_complete_cancelled_booking(self):
        booking = make_booking(status=BookingStatus.CANCELLED)
        with pytest.raises(BookingError):
            booking.complete()

    def test_ends_at_is_start_plus_duration(self):
        booking = make_booking(duration_minutes=90)
        assert booking.ends_at == booking.starts_at + timedelta(minutes=90)
