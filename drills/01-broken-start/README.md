# Тренажёр 01: сломанный запуск

Пять ситуаций, в которых проект не поднимается. Все взяты из жизни — именно на них новички
бросают на первой неделе. Задача не в том, чтобы починить (починит агент), а в том, чтобы
**понять по тексту ошибки, что произошло**.

Это ключевой навык всего курса. Человек, умеющий читать ошибку, не зависит от чужой помощи.

## Как проходить

Для каждой ситуации:

1. Прочитайте сообщение об ошибке.
2. Ответьте письменно на три вопроса: **что сломалось, где, что делать**.
3. Сверьтесь с разбором в [SOLUTIONS.md](SOLUTIONS.md).

Не открывайте разбор заранее. Смысл упражнения в попытке, а не в чтении ответа.

---

## Ситуация 1

```
Error response from daemon: driver failed programming external connectivity on endpoint
booking-app-1: Bind for 0.0.0.0:8000 failed: port is already allocated
```

## Ситуация 2

```
app-1  | pydantic_settings.exceptions.SettingsError: error parsing value for field
app-1  |   "postgres_port" from source "EnvSettingsSource"
app-1  | ValidationError: 1 validation error for Settings
app-1  | postgres_port
app-1  |   Input should be a valid integer, unable to parse string as an integer
```

## Ситуация 3

```
app-1  | psycopg.OperationalError: connection failed:
app-1  |   connection to server at "db" (172.18.0.2), port 5432 failed:
app-1  |   FATAL:  password authentication failed for user "booking"
```

## Ситуация 4

```
app-1  | psycopg.errors.UndefinedTable: relation "bookings" does not exist
app-1  | LINE 2: SELECT id, master_id, service_id ... FROM bookings WHERE id = 1
```

## Ситуация 5

```
=> ERROR [4/5] RUN pip install --no-cache-dir -r requirements.txt
   Could not find a version that satisfies the requirement fastapi==0.115.6
   Could not fetch URL https://pypi.org/simple/fastapi/:
   There was a problem confirming the ssl certificate
```

---

## Подсказка на общий случай

Читая незнакомую ошибку, ищите три вещи по порядку:

1. **Кто говорит** — имя перед сообщением: `app-1`, `db-1`, `docker`, `pip`. Это сразу сужает поиск.
2. **Последнюю строку** — в ней обычно суть, а не в первой. Верх простыни часто просто путь,
   по которому шла программа.
3. **Знакомые слова** — `port`, `password`, `does not exist`, `not found`. Даже без знания
   английского эти пять-шесть слов покрывают большинство случаев.
