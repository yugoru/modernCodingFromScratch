# Тренажёр 11: спека и дифф разошлись

Спека — это договорённость о том, что должно быть сделано. Приёмка — это сверка сделанного
с договорённостью. Звучит очевидно, а на практике почти никто так не делает: читают код
и решают, «выглядит ли разумно».

Здесь вы сверяете. Ответ проверяемый: либо пункт спеки выполнен, либо нет.

## Спека

> **Задача:** администратор может отменить любую запись без ограничения по времени.
>
> 1. Отменять без ограничения по времени может только администратор.
> 2. Обычный клиент по-прежнему отменяет не позднее чем за 2 часа.
> 3. При отмене администратором в записи сохраняется причина отмены (текст, до 200 символов).
> 4. Отменённое время снова доступно для записи.
> 5. Завершённую запись отменить нельзя никому.
>
> **Чего мы НЕ делаем:** уведомлений клиенту об отмене, отмены нескольких записей разом,
> редактирования причины после отмены.
>
> **Критерии приёмки:**
> - администратор отменяет запись, начинающуюся через 10 минут, — получается;
> - клиент ту же запись отменить не может;
> - причина отмены сохраняется и видна в записи;
> - попытка отменить завершённую запись отклоняется для обеих ролей.

## Что сделал агент

```diff
--- a/app/domain/booking.py
+++ b/app/domain/booking.py
@@ -84,10 +84,13 @@ class Booking:
-    def cancel(self, now: datetime) -> Booking:
+    def cancel(self, now: datetime, by_admin: bool = False, reason: str = "") -> Booking:
         self._ensure_transition(BookingStatus.CANCELLED)
-        if self.starts_at - now < CANCELLATION_DEADLINE:
+        if not by_admin and self.starts_at - now < CANCELLATION_DEADLINE:
             raise BookingError(
                 "Отменить запись можно не позднее чем за 2 часа до начала. "
                 "Позже — только через администратора."
             )
         return self._with_status(BookingStatus.CANCELLED)

--- a/app/interface/http.py
+++ b/app/interface/http.py
@@ -84,7 +84,11 @@ def cancel(booking_id: int) -> dict:
-def cancel(booking_id: int) -> dict:
+def cancel(booking_id: int, by_admin: bool = False, reason: str = "") -> dict:
     try:
-        booking = cancel_booking(repository, booking_id=booking_id, now=datetime.now())
+        booking = cancel_booking(
+            repository, booking_id=booking_id, now=datetime.now(),
+            by_admin=by_admin, reason=reason,
+        )
     except BookingError as error:
         raise HTTPException(status_code=409, detail=str(error)) from error
     return {"id": booking.id, "status": booking.status.value}

--- a/tests/unit/test_booking_rules.py
+++ b/tests/unit/test_booking_rules.py
@@ -70,3 +70,8 @@ class TestCancellation:
+    def test_admin_can_cancel_anytime(self):
+        booking = make_booking()
+        cancelled = booking.cancel(now=datetime(2026, 9, 1, 11, 55), by_admin=True)
+        assert cancelled.status is BookingStatus.CANCELLED
```

## Задание

Пройдите по каждому пункту спеки и каждому критерию приёмки и отметьте: **выполнено,
не выполнено или сделано лишнее**. Отдельно ответьте: что произойдёт, если этот дифф
выложить в прод?

Разбор — в SOLUTIONS.md.
