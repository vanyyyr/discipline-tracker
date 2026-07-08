"""ORM-модели данных (SQLModel).

Схема данных спринта:
  Sprint 1 ──< Day 30
                 │   (1:1)
                 ├── Income  (курьерка + бизнес за день)
                 └── Habit   (спорт / питание / чтение за день)

Income и Habit используют day_id как первичный ключ (1:1 с Day),
что даёт простой upsert «один день — одна запись».
"""
from __future__ import annotations

from datetime import date as date_type
from typing import Optional

from sqlmodel import Field, SQLModel


class Sprint(SQLModel, table=True):
    """Спринт: один активный, 30 дней, финансовая цель."""

    id: Optional[int] = Field(default=None, primary_key=True)
    start_date: date_type = Field(index=True)  # дата 1-го дня
    goal: int = Field(default=80000)  # цель по деньгам за спринт (₽)
    chat_id: int  # кому слать пуши


class Day(SQLModel, table=True):
    """Один день спринта. Засеивается 30 строк при старте."""

    id: Optional[int] = Field(default=None, primary_key=True)
    sprint_id: int = Field(foreign_key="sprint.id", index=True)
    day_number: int  # 1..30
    date: date_type = Field(index=True)


class Income(SQLModel, table=True):
    """Заработок за день. PK = day_id → upsert по дню.

    courier  — заработок на курьерке (чистыми, ₽)
    business — заработок по бизнесу (₽)
    """

    day_id: int = Field(foreign_key="day.id", primary_key=True)
    courier: int = Field(default=0)
    business: int = Field(default=0)


class Habit(SQLModel, table=True):
    """Привычки за день. PK = day_id → upsert по дню.

    None  — привычка ещё не отмечена
    True  — выполнена
    False — не выполнена (срыв по питанию обнуляет стрик)
    """

    day_id: int = Field(foreign_key="day.id", primary_key=True)
    workout: Optional[bool] = Field(default=None)  # спорт и пресс
    clean_food: Optional[bool] = Field(default=None)  # чистое питание
    reading: Optional[bool] = Field(default=None)  # чтение книги
