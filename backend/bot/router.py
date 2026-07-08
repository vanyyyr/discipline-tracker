"""Роутеры бота (aiogram 3).

Команды:
  /start — приветствие + кнопка Mini App

Callback'и (из inline-клавиатур пушей):
  workout:{day_id}   — отметить тренировку ✅
  food_ok:{day_id}   — питание удержано ✅
  food_bad:{day_id}  — срыв ❌ → стрик обнуляется
  read_ok:{day_id}   — читал ✅
  read_no:{day_id}   — не читал ➖
"""
from __future__ import annotations

from aiogram import Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from db import get_session
import services
from .keyboards import webapp_keyboard

router = Router()


# --- /start -----------------------------------------------------------

@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    """Приветствие и кнопка перехода в Mini App."""
    await message.answer(
        "👊 Жёсткий трекер на 30 дней.\n\n"
        "Финансы, спорт, питание и стрик — всё в одном дашборде.\n"
        "Жми кнопку ниже, чтобы открыть приложение 👇",
        reply_markup=webapp_keyboard(),
    )


# --- Обработка inline-отметок из пушей --------------------------------

async def _answer_callback(callback: CallbackQuery, day_id: int) -> None:
    """Общий обработчик: применяет отметку и отвечает коротким итогом со стриком."""
    action, _, _ = callback.data.partition(":")
    label = {
        "workout": "💪 Тренировка отмечена",
        "food_ok": "🥗 Питание удержано",
        "food_bad": "❌ Срыв: стрик обнулён",
        "read_ok": "📖 Чтение отмечено",
        "read_no": "➖ Чтение: не читал",
    }.get(action, "✅ Отмечено")

    with get_session() as session:
        services.upsert_habit(session, day_id, **_callback_to_habit_update(callback.data))
        streak = services.compute_streak(session)

    emoji = "🔥" if streak > 0 else "💔"
    # answer() — всплывающий тост со стриком (быстрая обратная связь).
    try:
        await callback.answer(f"{label}\nСтрик: {streak} дн. {emoji}")
    except Exception:
        # answer может падать, если уже отвечен — не критично.
        pass

    # Обновляем текст исходного сообщения с актуальным стриком.
    # Защищаемся от «message is not modified» при повторных нажатиях.
    base = _strip_streak_line(callback.message.text)
    new_text = f"{base}\n\n{emoji} Текущий стрик: {streak} дн."
    try:
        await callback.message.edit_text(new_text)
    except TelegramBadRequest:
        pass  # текст не изменился — ничего не делаем


def _strip_streak_line(text: str | None) -> str:
    """Убирает предыдущую строку «Текущий стрик: N дн.» из текста сообщения.

    Чтобы при повторном edit_text текст не дублировался и не рос.
    """
    if not text:
        return ""
    marker = "\n\n🔥 Текущий стрик:"
    marker_alt = "\n\n💔 Текущий стрик:"
    cut = max(text.rfind(marker), text.rfind(marker_alt))
    return text[:cut] if cut != -1 else text


def _callback_to_habit_update(callback_data: str) -> dict:
    """Разбирает callback_data в kwargs для services.upsert_habit.

    Пример: "food_bad:42" → {"clean_food": False}
    """
    action = callback_data.split(":", 1)[0]
    return {
        "workout": {"workout": True},
        "food_ok": {"clean_food": True},
        "food_bad": {"clean_food": False},  # срыв → стрик обнулится
        "read_ok": {"reading": True},
        "read_no": {"reading": False},
    }[action]


# Регистрируем один handler на все привычки-колбэки — логика одинакова.
@router.callback_query(lambda c: c.data.split(":", 1)[0] in {
    "workout", "food_ok", "food_bad", "read_ok", "read_no"
})
async def on_habit_callback(callback: CallbackQuery) -> None:
    """Единый обработчик всех inline-отметок привычек."""
    action, _, day_id_str = callback.data.partition(":")
    if not day_id_str:
        await callback.answer("Ошибка данных", show_alert=True)
        return
    await _answer_callback(callback, int(day_id_str))
