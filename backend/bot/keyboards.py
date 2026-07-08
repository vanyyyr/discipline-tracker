"""Inline-клавиатуры бота.

callback_data кодирует действие в формате "action:day_id".
Например: "workout:42" — отметить тренировку для дня #42.
"""
from __future__ import annotations

import logging
from urllib.parse import urlparse

from aiogram import Bot
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    WebAppInfo,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import settings

logger = logging.getLogger(__name__)


def _validate_url(url: str) -> str:
    """Validate and return a safe URL for WebAppInfo.

    Raises ValueError if the URL is invalid.
    """
    if not url or not url.startswith("http"):
        raise ValueError(f"Invalid WEBAPP_URL: {url!r}")
    parsed = urlparse(url)
    if not parsed.netloc:
        raise ValueError(f"URL missing host: {url!r}")
    return url


def webapp_button(text: str = "📊 Открыть дашборд") -> InlineKeyboardButton:
    """Кнопка, открывающую Mini App с проверкой URL."""
    try:
        safe_url = _validate_url(settings.webapp_url)
    except Exception as e:
        logger.error(f"WEBAPP_URL invalid: {e}. Falling back to plain URL button.")
        # Fallback to a regular URL button (will open in browser)
        return InlineKeyboardButton(text=text, url=settings.webapp_url or "https://example.com")
    return InlineKeyboardButton(text=text, web_app=WebAppInfo(url=safe_url))


def webapp_keyboard() -> InlineKeyboardMarkup:
    """Простая клавиатура с одной кнопкой-переходом в Mini App."""
    kb = InlineKeyboardBuilder()
    kb.add(webapp_button())
    return kb.as_markup()


def morning_keyboard(day_id: int) -> InlineKeyboardMarkup:
    """Утренняя клавиатура: быстрая отметка тренировки + переход в Mini App."""
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Тренировка выполнена", callback_data=f"workout:{day_id}")
    kb.button(text="📊 Открыть дашборд", web_app=WebAppInfo(url=_validate_url_or_fallback(settings.webapp_url)))
    kb.adjust(1)
    return kb.as_markup()


def evening_keyboard(day_id: int) -> InlineKeyboardMarkup:
    """Вечерняя клавиатура: отметка питания, чтения + переход в Mini App."""
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Питание удержал", callback_data=f"food_ok:{day_id}")
    kb.button(text="❌ Сорвался на мусор", callback_data=f"food_bad:{day_id}")
    kb.button(text="✅ Читал книгу", callback_data=f"read_ok:{day_id}")
    kb.button(text="➖ Не читал", callback_data=f"read_no:{day_id}")
    kb.button(text="📊 Открыть дашборд", web_app=WebAppInfo(url=_validate_url_or_fallback(settings.webapp_url)))
    kb.adjust(2, 2, 1)
    return kb.as_markup()


def _validate_url_or_fallback(url: str) -> str:
    """Return validated URL or fallback to a safe placeholder."""
    try:
        return _validate_url(url)
    except Exception as e:
        logger.error(f"WEBAPP_URL invalid in keyboard: {e}. Using fallback.")
        return "https://example.com"