"""Inline-клавиатуры бота.

callback_data кодирует действие в формате "action:day_id".
Например: "workout:42" — отметить тренировку для дня #42.
"""
from __future__ import annotations

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    WebAppInfo,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import settings


def webapp_button(text: str = "📊 Открыть дашборд") -> InlineKeyboardButton:
    """Кнопка, открывающая Mini App."""
    return InlineKeyboardButton(
        text=text,
        web_app=WebAppInfo(url=settings.webapp_url),
    )


def webapp_keyboard() -> InlineKeyboardMarkup:
    """Простая клавиатура с одной кнопкой-переходом в Mini App."""
    kb = InlineKeyboardBuilder()
    kb.add(webapp_button())
    return kb.as_markup()


def morning_keyboard(day_id: int) -> InlineKeyboardMarkup:
    """Утренняя клавиатура: быстрая отметка тренировки + переход в Mini App."""
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Тренировка выполнена", callback_data=f"workout:{day_id}")
    kb.button(text="📊 Открыть дашборд", web_app=WebAppInfo(url=settings.webapp_url))
    kb.adjust(1)
    return kb.as_markup()


def evening_keyboard(day_id: int) -> InlineKeyboardMarkup:
    """Вечерняя клавиатура: отметка питания, чтения + переход в Mini App."""
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Питание удержал", callback_data=f"food_ok:{day_id}")
    kb.button(text="❌ Сорвался на мусор", callback_data=f"food_bad:{day_id}")
    kb.button(text="✅ Читал книгу", callback_data=f"read_ok:{day_id}")
    kb.button(text="➖ Не читал", callback_data=f"read_no:{day_id}")
    kb.button(text="📊 Открыть дашборд", web_app=WebAppInfo(url=settings.webapp_url))
    kb.adjust(2, 2, 1)
    return kb.as_markup()
