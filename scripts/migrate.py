"""Применение миграций базы данных.

Намеренно простой инструмент вместо готовой библиотеки: здесь всё видно насквозь.
Файлы из migrations/ применяются по порядку имён, каждый — ровно один раз.
Что уже применено, записано в таблице schema_migrations в самой базе.

Запуск: make migrate
"""

from __future__ import annotations

import sys
from pathlib import Path

import psycopg

from app.infrastructure.settings import settings

MIGRATIONS_DIR = Path(__file__).resolve().parent.parent / "migrations"


def main() -> int:
    files = sorted(MIGRATIONS_DIR.glob("*.sql"))
    if not files:
        print("Миграций не найдено.")
        return 0

    with psycopg.connect(settings.database_url) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                name       TEXT PRIMARY KEY,
                applied_at TIMESTAMP NOT NULL DEFAULT NOW()
            )
            """
        )
        applied = {r[0] for r in conn.execute("SELECT name FROM schema_migrations").fetchall()}

        new = [f for f in files if f.name not in applied]
        if not new:
            print(f"Всё уже применено ({len(files)} миграций).")
            return 0

        for path in new:
            print(f"Применяю {path.name} …", end=" ")
            try:
                # Каждая миграция — одна транзакция: применится целиком или не применится вовсе.
                # Половинчато применённая миграция — худшее, что может случиться с базой.
                with conn.transaction():
                    conn.execute(path.read_text(encoding="utf-8"))
                    conn.execute(
                        "INSERT INTO schema_migrations (name) VALUES (%s)", (path.name,)
                    )
            except Exception as error:
                print("ОШИБКА")
                print(f"\nМиграция {path.name} не применена, база осталась в прежнем состоянии.")
                print(f"Причина: {error}")
                return 1
            print("готово")

    print(f"Применено миграций: {len(new)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
