"""Подключение к базе данных."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from app.infrastructure.settings import settings


@contextmanager
def connection() -> Iterator[psycopg.Connection]:
    """Открыть соединение с базой и закрыть его в любом случае.

    Блок `with` гарантирует, что соединение закроется даже при ошибке. Незакрытые соединения —
    одна из типовых причин, по которой приложение «работало, а через сутки перестало».

    Транзакция здесь тоже неявно управляется: при выходе без ошибки изменения сохраняются,
    при исключении — откатываются целиком. Это то самое «всё или ничего».
    """
    with psycopg.connect(settings.database_url, row_factory=dict_row) as conn:
        yield conn


def check_health() -> bool:
    """Жива ли база. Используется в /health."""
    try:
        with connection() as conn:
            conn.execute("SELECT 1")
        return True
    except Exception:
        return False
