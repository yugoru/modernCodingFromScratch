# Тренажёр 05: двое записались на одно время

Самая недооценённая проблема в приложениях, где несколько человек работают одновременно.
Она не видна ни в коде, ни при ручной проверке: вы кликаете один, и всё работает.
А потом в 12:00 к мастеру приходят два клиента.

## Часть 1. Как система ведёт себя сейчас

Приложение должно быть поднято (`make up`, затем `make migrate`).

```bash
docker compose run --rm app python drills/05-double-booking/race.py
```

Скрипт отправляет два запроса на один слот **одновременно** — так, как это делают два живых
человека. Запишите, что увидели: сколько записей создано и какой ответ получил второй клиент.

## Часть 2. Уберите защиту и повторите

Теперь посмотрите, что было бы без ограничения в базе. Проверка «свободно ли время» в коде
при этом останется на месте — в этом весь смысл упражнения.

```bash
docker compose exec db psql -U booking -d booking \
  -c "ALTER TABLE bookings DROP CONSTRAINT no_overlapping_bookings;"

docker compose run --rm app python drills/05-double-booking/race.py
```

Запишите результат. Он отличается от первого.

## Часть 3. Верните защиту

```bash
docker compose exec db psql -U booking -d booking -c "
ALTER TABLE bookings ADD CONSTRAINT no_overlapping_bookings
EXCLUDE USING gist (
  master_id WITH =,
  tsrange(starts_at, starts_at + (duration_minutes * INTERVAL '1 minute')) WITH &&
) WHERE (status <> 'cancelled');"
```

Если команда ругается на пересекающиеся строки — значит, во второй части вы их и создали.
Удалите лишние записи мастера 777 и повторите:

```bash
docker compose exec db psql -U booking -d booking -c "DELETE FROM bookings WHERE master_id = 777;"
```

## Вопросы

Ответьте письменно, потом откройте [SOLUTIONS.md](SOLUTIONS.md).

1. Почему проверка «свободно ли время» в коде не спасает, хотя выглядит совершенно логично?
2. Зачем скрипт отправляет запросы параллельно? Что изменится, если отправить их по очереди?
3. Какой ответ должен получить второй клиент и почему не «Internal Server Error»?
4. Где ещё в вашем проекте возможна такая же гонка?
