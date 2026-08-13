"""Автотесты к форме из тренажёра 06. Все зелёные. В этом и весь смысл.

Эти тесты проверяют то, что автотесты вообще способны проверять: что запрос уходит с
правильными полями, что даты преобразуются, что ошибки не роняют страницу. Всё это работает.

Чего они не проверяют и проверить не могут: понятно ли человеку, что от него хотят; не потеряет
ли он введённое; догадается ли, что значит ERR_409; поместится ли его имя в поле на 15 символов.
Пользовательский опыт не автоматизируется.

Запуск: docker compose run --rm app pytest drills/06-terrible-ux -q
"""

from __future__ import annotations

import re
from pathlib import Path

FORM = (Path(__file__).parent / "booking-form.html").read_text(encoding="utf-8")


def test_form_has_all_required_fields():
    """Все поля, нужные API, на форме присутствуют."""
    for field in ("name", "phone", "master", "slot", "dur"):
        assert f'id="{field}"' in FORM


def test_form_sends_to_correct_endpoint():
    assert "'http://localhost:8000/bookings'" in FORM
    assert "method: 'POST'" in FORM


def test_date_is_converted_to_iso():
    """Дата из формата 01.12.2026 14:00 превращается в ISO, который ждёт API."""
    assert r"^(\d{2})\.(\d{2})\.(\d{4}) (\d{2}):(\d{2})$" in FORM
    assert "${m[3]}-${m[2]}-${m[1]}T${m[4]}:${m[5]}:00" in FORM


def test_numeric_fields_are_numbers():
    """master_id и duration_minutes уходят числами, а не строками."""
    assert "parseInt($('master').value, 10)" in FORM
    assert "parseInt($('dur').value, 10)" in FORM


def test_network_failure_is_handled():
    """Отказ сети не роняет страницу."""
    assert "catch (e) { fail('ERR_NETWORK'); return; }" in FORM


def test_successful_response_is_shown():
    assert "r.status === 201" in FORM
    assert "'ok id=' + data.id" in FORM


def test_no_secrets_in_page():
    assert not re.search(r"(api[_-]?key|token|password)\s*[:=]\s*['\"]", FORM, re.I)
