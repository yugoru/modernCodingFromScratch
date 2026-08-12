"""HTTP-эндпоинты: то, с чем работает браузер.

В этом слое не должно быть бизнес-правил. Его работа — принять запрос, вызвать сценарий,
превратить результат или ошибку в понятный ответ.
"""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from app.application.book_slot import book_slot, cancel_booking
from app.domain.booking import BookingError
from app.infrastructure.booking_repository import PostgresBookingRepository
from app.infrastructure.db import check_health

router = APIRouter()
repository = PostgresBookingRepository()


class BookingRequest(BaseModel):
    master_id: int
    service_id: int
    client_name: str = Field(min_length=1, max_length=100)
    client_phone: str = Field(min_length=5, max_length=20)
    starts_at: datetime
    duration_minutes: int = Field(gt=0, le=8 * 60)


@router.get("/", response_class=HTMLResponse)
def index() -> str:
    return """
    <!doctype html>
    <meta charset="utf-8">
    <title>Сервис записи</title>
    <div style="font-family: system-ui; max-width: 40rem; margin: 4rem auto; line-height: 1.5">
      <h1>Сервис записи работает</h1>
      <p>Это заготовка учебного проекта. Дальше вы наполните её сами.</p>
      <p><a href="/health">Проверка здоровья</a> · <a href="/docs">Описание API</a></p>
    </div>
    """


@router.get("/health")
def health() -> dict:
    """Health-check: короткий ответ «жив ли я».

    Его будет опрашивать сервер и система мониторинга. Важно, что он проверяет ещё и базу:
    приложение, которое отвечает, но не видит базу, для пользователя всё равно сломано.
    """
    database_ok = check_health()
    return {"status": "ok" if database_ok else "degraded", "database": database_ok}


@router.post("/bookings", status_code=201)
def create_booking(payload: BookingRequest) -> dict:
    try:
        booking = book_slot(
            repository,
            master_id=payload.master_id,
            service_id=payload.service_id,
            client_name=payload.client_name,
            client_phone=payload.client_phone,
            starts_at=payload.starts_at,
            duration_minutes=payload.duration_minutes,
        )
    except BookingError as error:
        # 409 — «конфликт»: запрос понятен и корректен, но противоречит текущему состоянию.
        # Это не 500: приложение не сломалось, оно осознанно отказало и объяснило причину.
        raise HTTPException(status_code=409, detail=str(error)) from error
    return {"id": booking.id, "status": booking.status.value}


@router.post("/bookings/{booking_id}/cancel")
def cancel(booking_id: int) -> dict:
    try:
        booking = cancel_booking(repository, booking_id=booking_id, now=datetime.now())
    except BookingError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return {"id": booking.id, "status": booking.status.value}
