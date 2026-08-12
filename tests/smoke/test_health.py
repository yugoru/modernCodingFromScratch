"""Дымовые тесты: приложение вообще запускается и отвечает.

Их мало и они грубые. Задача — не проверить логику, а поймать ситуацию «всё сломалось целиком»:
опечатка в импорте, приложение не стартует, главная страница отдаёт ошибку.
Такой тест первым ставят в пайплайн: он дешёвый и отсекает самые обидные поломки.
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_index_page_opens():
    response = client.get("/")
    assert response.status_code == 200
    assert "Сервис записи работает" in response.text


def test_health_endpoint_answers():
    """Health-check отвечает всегда, даже если база недоступна.

    Именно поэтому здесь не проверяется status == "ok": без базы будет "degraded",
    и это правильный ответ, а не поломка. Проверяем, что эндпоинт жив и говорит о состоянии.
    """
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] in ("ok", "degraded")


def test_booking_request_with_bad_data_is_rejected():
    """Некорректные данные отсекаются до бизнес-логики: пустое имя и отрицательная длительность."""
    response = client.post(
        "/bookings",
        json={
            "master_id": 1,
            "service_id": 1,
            "client_name": "",
            "client_phone": "+79990000000",
            "starts_at": "2026-09-01T12:00:00",
            "duration_minutes": -30,
        },
    )
    assert response.status_code == 422
