"""Тренажёр: двое записываются на одно время одновременно.

Запускает два запроса на один и тот же слот в один и тот же момент — так, как это делают
два живых человека, нажавших «Записаться» с разницей в доли секунды.

Запуск (приложение должно быть поднято через make up):
    docker compose run --rm app python drills/05-double-booking/race.py
"""

from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

import httpx

BASE = "http://app:8000"  # внутри docker compose приложение доступно по имени сервиса
MASTER_ID = 777
SLOT = (datetime.now() + timedelta(days=30)).replace(hour=12, minute=0, second=0, microsecond=0)


def book(client_name: str) -> tuple[int, str]:
    payload = {
        "master_id": MASTER_ID,
        "service_id": 1,
        "client_name": client_name,
        "client_phone": "+79990000000",
        "starts_at": SLOT.isoformat(),
        "duration_minutes": 60,
    }
    try:
        r = httpx.post(f"{BASE}/bookings", json=payload, timeout=30)
        return r.status_code, r.text[:160]
    except Exception as e:  # noqa: BLE001
        return 0, f"запрос не дошёл: {e}"


def reset() -> None:
    """Освобождает слот перед запуском.

    Без этого второй прогон показывает два отказа вместо гонки — слот занят с прошлого раза,
    и тренажёр перестаёт демонстрировать то, ради чего написан.
    """
    from app.infrastructure.db import connection

    with connection() as conn:
        conn.execute("DELETE FROM bookings WHERE master_id = %s", (MASTER_ID,))


def main() -> int:
    reset()
    print(f"Слот: {SLOT:%d.%m.%Y %H:%M}, мастер {MASTER_ID}")
    print("Оба клиента жмут «Записаться» одновременно…\n")

    # Ключевой момент: запросы уходят ПАРАЛЛЕЛЬНО. Если отправить их по очереди,
    # проблемы не будет видно — второй увидит уже сохранённую запись первого.
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(book, ["Ирина", "Пётр"]))

    created = 0
    for name, (status, body) in zip(["Ирина", "Пётр"], results, strict=True):
        verdict = "ЗАПИСАЛСЯ" if status == 201 else "получил отказ"
        print(f"  {name}: HTTP {status} — {verdict}")
        print(f"      {body}\n")
        created += status == 201

    print("-" * 60)
    if created == 1:
        print("Создана ровно одна запись. Система защищена.")
        print("Защиту даёт ограничение базы из migrations/0002, а не проверка в коде.")
        return 0
    if created == 2:
        print("СОЗДАНЫ ДВЕ ЗАПИСИ НА ОДНО ВРЕМЯ.")
        print("Проверка в коде не спасла: оба запроса увидели слот свободным.")
        print("Мастер узнает об этом, когда в 12:00 придут два человека.")
        return 1
    print("Записей не создано вообще — посмотрите ответы выше, приложение могло не подняться.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
