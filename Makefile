# Короткие команды вместо длинных. Вместо того чтобы помнить
#   docker compose run --rm app pytest -q
# вы пишете
#   make test

.PHONY: up down logs migrate test lint fmt shell psql

up:            ## поднять приложение и базу
	docker compose up -d --build
	@echo ""
	@echo "Приложение: http://localhost:8000"
	@echo "Проверка:   http://localhost:8000/health"
	@echo "Если страница не открывается — сначала посмотрите: make logs"

down:          ## остановить всё
	docker compose down

logs:          ## смотреть, что происходит внутри
	docker compose logs -f app

migrate:       ## применить миграции базы данных
	docker compose run --rm app python scripts/migrate.py

test:          ## прогнать все тесты
	docker compose run --rm app pytest -q

lint:          ## проверить оформление кода
	docker compose run --rm app ruff check .

fmt:           ## привести оформление кода в порядок
	docker compose run --rm app ruff format .

shell:         ## командная строка внутри контейнера приложения
	docker compose run --rm app bash

psql:          ## командная строка базы данных
	docker compose exec db psql -U $${POSTGRES_USER} -d $${POSTGRES_DB}
