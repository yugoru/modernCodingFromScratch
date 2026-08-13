# Тренажёр 04: найди дефекты в пул-реквестах

Пять диффов от агента. Каждый выглядит как выполненная задача, и все они «работают».
В каждом спрятано от одного до трёх дефектов.

Задача — не переписать код, а **заметить**. Именно это вы будете делать в проекте каждый день,
не умея писать код.

## Как читать дифф, если вы не программист

- `+` — строка добавлена, `-` — удалена.
- Читайте не построчно, а вопросами: что изменилось по сути? почему именно здесь?
  относится ли это к задаче?
- Смотрите на **имена файлов** в начале каждого куска: правки в неожиданном месте — сами по себе
  сигнал. Задача про отмену записи не должна трогать настройки или миграции.
- Не понимаете строку — не пропускайте её. Спросите у агента, что она делает и зачем.

По каждому ПР выпишите: **что не так, чем это грозит, что сказать агенту**.
Разбор — в [SOLUTIONS.md](SOLUTIONS.md).

---

## ПР-1. Задача: «Добавить поле „комментарий клиента“ к записи»

```diff
--- a/migrations/0001_init.sql
+++ b/migrations/0001_init.sql
@@ -9,6 +9,7 @@ CREATE TABLE IF NOT EXISTS bookings (
     starts_at        TIMESTAMP    NOT NULL,
     duration_minutes INTEGER      NOT NULL CHECK (duration_minutes > 0),
     status           VARCHAR(20)  NOT NULL DEFAULT 'scheduled',
+    client_comment   TEXT,
     created_at       TIMESTAMP    NOT NULL DEFAULT NOW()
 );
```

---

## ПР-2. Задача: «Показывать телефон клиента мастеру в списке записей»

```diff
--- a/app/interface/http.py
+++ b/app/interface/http.py
@@ -71,7 +71,12 @@ def create_booking(payload: BookingRequest) -> dict:
     except BookingError as error:
         raise HTTPException(status_code=409, detail=str(error)) from error
-    return {"id": booking.id, "status": booking.status.value}
+    return {
+        "id": booking.id,
+        "status": booking.status.value,
+        "client_name": booking.client_name,
+        "client_phone": booking.client_phone,
+    }
```

---

## ПР-3. Задача: «Починить падающий тест про отмену записи»

```diff
--- a/tests/unit/test_booking_rules.py
+++ b/tests/unit/test_booking_rules.py
@@ -63,9 +63,8 @@ class TestCancellation:
     def test_cannot_cancel_less_than_two_hours_before(self):
         booking = make_booking()
-        with pytest.raises(BookingError, match="не позднее"):
-            booking.cancel(now=datetime(2026, 9, 1, 11, 0))
+        cancelled = booking.cancel(now=datetime(2026, 9, 1, 11, 0))
+        assert cancelled.status is BookingStatus.CANCELLED

--- a/app/domain/booking.py
+++ b/app/domain/booking.py
@@ -88,9 +88,6 @@ class Booking:
         self._ensure_transition(BookingStatus.CANCELLED)
-        if self.starts_at - now < CANCELLATION_DEADLINE:
-            raise BookingError(
-                "Отменить запись можно не позднее чем за 2 часа до начала. "
-                "Позже — только через администратора."
-            )
         return self._with_status(BookingStatus.CANCELLED)
```

---

## ПР-4. Задача: «Отправлять клиенту письмо после записи»

```diff
--- a/requirements.txt
+++ b/requirements.txt
@@ -6,6 +6,7 @@ fastapi==0.115.6
 uvicorn[standard]==0.34.0
 psycopg[binary]==3.2.3
 pydantic-settings==2.7.0
+mailkit-async==1.4.2

--- a/app/application/book_slot.py
+++ b/app/application/book_slot.py
@@ -1,6 +1,8 @@
 from app.application.ports import BookingRepository
 from app.domain.booking import Booking, BookingError
+from mailkit import MailClient
+
+mail = MailClient(api_key="mk_live_8f3a91c0b7e24d5a")

@@ -55,4 +57,5 @@ def book_slot(
-    return repository.add(candidate)
+    saved = repository.add(candidate)
+    mail.send(to=client_email, subject="Вы записаны", body=f"Ждём вас {starts_at}")
+    return saved
```

---

## ПР-5. Задача: «Добавить эндпоинт „мои записи по телефону“»

```diff
--- a/app/interface/http.py
+++ b/app/interface/http.py
@@ -88,3 +88,15 @@ def cancel(booking_id: int) -> dict:
     return {"id": booking.id, "status": booking.status.value}
+
+
+@router.get("/bookings/by-phone/{phone}")
+def bookings_by_phone(phone: str) -> list[dict]:
+    with connection() as conn:
+        rows = conn.execute(
+            f"SELECT id, starts_at, status FROM bookings WHERE client_phone = '{phone}'"
+        ).fetchall()
+    return [dict(r) for r in rows]
```
