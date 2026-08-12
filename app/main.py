"""Точка входа: отсюда стартует приложение.

Если не знаете, с какого файла начинать чтение проекта, — начинайте с этого.
"""

from fastapi import FastAPI

from app.interface.http import router

app = FastAPI(
    title="Сервис записи на услуги",
    description="Учебный проект курса «Вайбкодинг всерьёз»",
    version="0.1.0",
)

app.include_router(router)
