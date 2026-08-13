"""Общая подготовка для интеграционных тестов.

Тест, который пишет в базу, обязан за собой убирать. Без этого второй запуск `make test`
падает на данных, оставшихся от первого: наше же ограничение на пересечение записей честно
не даёт занять то же время повторно.

Это не мелочь удобства. Тест, падающий через раз, перестают воспринимать всерьёз — и вместе
с ним перестают верить всем остальным.
"""

from __future__ import annotations

import pytest

from app.infrastructure.db import check_health, connection

# Мастера с этими номерами используются только в тестах: их записи можно смело удалять.
TEST_MASTER_IDS = (901, 902, 903, 904, 905)


def _wipe() -> None:
    with connection() as conn:
        conn.execute("DELETE FROM bookings WHERE master_id = ANY(%s)", (list(TEST_MASTER_IDS),))


@pytest.fixture(autouse=True)
def clean_test_bookings():
    """Чистит тестовые записи до и после каждого теста.

    До — чтобы прогон не зависел от того, чем закончился предыдущий.
    После — чтобы не оставлять мусор в базе разработчика.
    """
    if not check_health():
        yield
        return
    _wipe()
    yield
    _wipe()
