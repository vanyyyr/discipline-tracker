"""Планировщик пушей (APScheduler).

Два ежедневных уведомления (часовой пояс — Europe/Moscow):
  08:30 — утренний план на день
  21:00 — вечерняя рефлексия

Бот-инстанс прокидывается через make_scheduler(bot), чтобы не создавать
глобальную зависимость на этапе импорта.
"""
from __future__ import annotations

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from config import settings
from db import get_session
import services
from bot.keyboards import evening_keyboard, morning_keyboard

# Часовой пояс расписания. Меняй при необходимости.
TZ = "Europe/Moscow"


def _morning_text() -> str:
    """Текст утреннего пуша с номером текущего дня."""
    with get_session() as session:
        day = services.get_current_day(session)
        total = services.sprint_days_count()
    n = day.day_number if day else "?"
    return (
        f"🌅 День {n}/{total}. План на сегодня:\n\n"
        "1️⃣ Тренировка на пресс.\n"
        "2️⃣ Чистая еда за рулём — никакого мусора.\n"
        "3️⃣ Фокус на бизнесе + курьерка.\n\n"
        "Сделай пресс прямо сейчас и отметься 👇"
    )


def _evening_text() -> str:
    """Текст вечернего пуша с прогрессом за день."""
    with get_session() as session:
        dashboard = services.build_dashboard(session)
    inc = dashboard.get("income", {})
    return (
        "🌙 Итоги дня. Введи цифры и отметь привычки.\n\n"
        f"📦 Курьерка сегодня: {inc.get('courier', 0)} ₽\n"
        f"💼 Бизнес сегодня: {inc.get('business', 0)} ₽\n\n"
        "Отметь питание и чтение, или открой дашборд 👇"
    )


async def send_morning(bot) -> None:
    """Утренний пуш: план + кнопка отметки тренировки."""
    with get_session() as session:
        day = services.get_current_day(session)
    if day is None:
        return
    await bot.send_message(
        settings.chat_id,
        _morning_text(),
        reply_markup=morning_keyboard(day.id),
    )


async def send_evening(bot) -> None:
    """Вечерний пуш: итоги + кнопки питания/чтения."""
    with get_session() as session:
        day = services.get_current_day(session)
    if day is None:
        return
    await bot.send_message(
        settings.chat_id,
        _evening_text(),
        reply_markup=evening_keyboard(day.id),
    )


def make_scheduler(bot) -> AsyncIOScheduler:
    """Создаёт и настраивает планировщик (не запускает)."""
    scheduler = AsyncIOScheduler(timezone=TZ)
    scheduler.add_job(send_morning, CronTrigger(hour=8, minute=30), args=[bot])
    scheduler.add_job(send_evening, CronTrigger(hour=21, minute=0), args=[bot])
    return scheduler
