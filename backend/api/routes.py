"""REST API для Mini App.

Эндпоинты (всё под префиксом /api):
  GET  /api/today               — дашборд текущего дня + агрегаты
  GET  /api/sprint              — весь спринт (30 дней) для истории
  POST /api/day/{day_id}/income — {courier, business}  → upsert доходов
  POST /api/day/{day_id}/habit  — {workout?, clean_food?, reading?}  → upsert привычек

Все POST-эндпоинты возвращают обновлённый дашборд, чтобы UI сразу
перерисовывал прогресс-бар и стрик без второго запроса.
"""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlmodel import Session, select

from db import get_session
from models import Day, Habit, Income
import services
from config import settings

router = APIRouter(prefix="/api", tags=["tracker"])


# --- Pydantic-схемы запросов -----------------------------------------

class IncomeIn(BaseModel):
    courier: int = Field(default=0, ge=0)
    business: int = Field(default=0, ge=0)


class HabitIn(BaseModel):
    # Все поля опциональны: None = «не менять» (см. services.upsert_habit).
    workout: Optional[bool] = None
    clean_food: Optional[bool] = None
    reading: Optional[bool] = None


# --- Эндпоинты --------------------------------------------------------

@router.get("/today")
def get_today(session: Session = Depends(get_session)) -> dict:
    """Дашборд текущего дня: день, доходы, привычки, стрик, прогресс."""
    return services.build_dashboard(session)


@router.get("/sprint")
def get_sprint_data(session: Session = Depends(get_session)) -> dict:
    """Весь спринт по дням — для истории/календаря в UI."""
    sprint = services.get_sprint(session)
    if sprint is None:
        raise HTTPException(status_code=404, detail="Sprint not found")

    days = session.exec(select(Day).order_by(Day.day_number)).all()
    result = []
    for day in days:
        income = session.get(Income, day.id)
        habit = session.get(Habit, day.id)
        result.append({
            "id": day.id,
            "day_number": day.day_number,
            "date": day.date.isoformat(),
            "income": {
                "courier": income.courier if income else 0,
                "business": income.business if income else 0,
            },
            "habits": {
                "workout": habit.workout if habit else None,
                "clean_food": habit.clean_food if habit else None,
                "reading": habit.reading if habit else None,
            },
        })
    return {"goal": sprint.goal, "days": result}


@router.post("/day/{day_id}/income")
def post_income(
    day_id: int,
    payload: IncomeIn,
    session: Session = Depends(get_session),
) -> dict:
    """Обновить доходы за день. Возвращает свежий дашборд."""
    if session.get(Day, day_id) is None:
        raise HTTPException(status_code=404, detail="Day not found")
    services.upsert_income(session, day_id, payload.courier, payload.business)
    return services.build_dashboard(session)


@router.post("/day/{day_id}/habit")
def post_habit(
    day_id: int,
    payload: HabitIn,
    session: Session = Depends(get_session),
) -> dict:
    """Обновить привычки за день. Возвращает свежий дашборд."""
    if session.get(Day, day_id) is None:
        raise HTTPException(status_code=404, detail="Day not found")
    services.upsert_habit(
        session,
        day_id,
        workout=payload.workout,
        clean_food=payload.clean_food,
        reading=payload.reading,
    )
    return services.build_dashboard(session)


@router.get("/debug-config")
def debug_config():
    return {
        "WEBAPP_URL": settings.webapp_url,
        "BOT_TOKEN_set": bool(settings.bot_token),
        "CHAT_ID": settings.chat_id,
        "DATABASE_URL_set": bool(settings.database_url),
    }
