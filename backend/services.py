"""Сервисный слой: вся бизнес-логика трекера.

Тут сосредоточены операции над данными:
  - получение текущего дня и спринта
  - upsert доходов и привычек
  - расчёт финансового прогресса и стрика
  - сборка «дашборда» (агрегаты) для API и бота

API и бот вызывают только эти функции — никакой прямой работы с БД снаружи.
"""
from __future__ import annotations

from datetime import date
from typing import Optional

from sqlmodel import Session, func, select

from db import engine
from models import Day, Habit, Income, Sprint


# ----------------------------------------------------------------------
# Чтение: спринт, день, текущий день
# ----------------------------------------------------------------------

def get_sprint(session: Session) -> Optional[Sprint]:
    """Возвращает активный спринт (он один в MVP)."""
    return session.exec(select(Sprint)).first()


def get_day(session: Session, day_id: int) -> Optional[Day]:
    return session.get(Day, day_id)


def get_current_day(session: Session) -> Optional[Day]:
    """Текущий день спринта по сегодняшней дате.

    Если сегодня вне диапазона спринта — возвращается последний день
    (чтобы UI оставался可用ным и после окончания спринта).
    """
    today = date.today()
    today_day = session.exec(
        select(Day).where(Day.date == today)
    ).first()
    if today_day is not None:
        return today_day

    # Вне спринта: берём последний день (исторический/завершённый режим).
    return session.exec(select(Day).order_by(Day.day_number.desc())).first()


# ----------------------------------------------------------------------
# Upsert: доходы и привычки
# ----------------------------------------------------------------------

def upsert_income(session: Session, day_id: int, courier: int, business: int) -> Income:
    """Обновляет или создаёт запись о доходах за день."""
    income = session.get(Income, day_id)
    if income is None:
        income = Income(day_id=day_id, courier=courier, business=business)
    else:
        income.courier = courier
        income.business = business
    session.add(income)
    session.commit()
    session.refresh(income)
    return income


def upsert_habit(
    session: Session,
    day_id: int,
    *,
    workout: Optional[bool] = None,
    clean_food: Optional[bool] = None,
    reading: Optional[bool] = None,
) -> Habit:
    """Частичное обновление привычек: меняются только переданные поля.

    Поля со значением None НЕ затирают существующие (они означают «не трогать»).
    Чтобы явно отметить «не выполнено», передавайте False.
    """
    habit = session.get(Habit, day_id)
    if habit is None:
        habit = Habit(day_id=day_id)

    if workout is not None:
        habit.workout = workout
    if clean_food is not None:
        habit.clean_food = clean_food
    if reading is not None:
        habit.reading = reading

    session.add(habit)
    session.commit()
    session.refresh(habit)
    return habit


# ----------------------------------------------------------------------
# Агрегаты: деньги и стрик
# ----------------------------------------------------------------------

def total_income(session: Session) -> int:
    """Суммарный заработок за спринт (курьерка + бизнес), ₽."""
    courier_sum = session.exec(select(func.coalesce(func.sum(Income.courier), 0))).one()
    business_sum = session.exec(select(func.coalesce(func.sum(Income.business), 0))).one()
    return int(courier_sum) + int(business_sum)


def compute_streak(session: Session, up_to_day_number: Optional[int] = None) -> int:
    """Текущий стрик (дней подряд).

    Стрик = число дней подряд назад от текущего дня, в которых
    ВЫПОЛНЕН спорт (workout=True) И удержано питание (clean_food=True).

    Кнопка «❌ Сорвался» ставит clean_food=False → стрик обнуляется тут же.
    Чтение в стрик не входит (оно «по желанию»).

    Если up_to_day_number не задан — считаем от текущего дня спринта.
    """
    if up_to_day_number is None:
        current = get_current_day(session)
        if current is None:
            return 0
        up_to_day_number = current.day_number

    streak = 0
    days = session.exec(
        select(Day).where(Day.day_number <= up_to_day_number).order_by(Day.day_number.desc())
    ).all()

    for day in days:
        habit = session.get(Habit, day.id)
        # Для стрика день засчитывается только при обеих выполненных привычках.
        if habit is not None and habit.workout is True and habit.clean_food is True:
            streak += 1
        else:
            # Первый же «разрыв» останавливает подсчёт.
            break
    return streak


def build_dashboard(session: Session) -> dict:
    """Собирает полный снапшот для дашборда (UI и бот).

    Возвращает словарь со всеми данными текущего дня и агрегатами спринта.
    """
    sprint = get_sprint(session)
    if sprint is None:
        return {"error": "no sprint"}

    today_day = get_current_day(session)
    income = session.get(Income, today_day.id) if today_day else None
    habit = session.get(Habit, today_day.id) if today_day else None

    return {
        "day": {
            "id": today_day.id,
            "day_number": today_day.day_number,
            "date": today_day.date.isoformat(),
            "sprint_days": sprint_days_count(),
        },
        "income": {
            "courier": income.courier if income else 0,
            "business": income.business if income else 0,
            "day_total": (income.courier if income else 0) + (income.business if income else 0),
        },
        "habits": {
            "workout": habit.workout if habit else None,
            "clean_food": habit.clean_food if habit else None,
            "reading": habit.reading if habit else None,
        },
        "stats": {
            "total_income": total_income(session),
            "goal": sprint.goal,
            "progress_pct": round(total_income(session) / sprint.goal * 100, 1),
            "streak": compute_streak(session),
        },
    }


def sprint_days_count() -> int:
    """Длина спринта из настроек (для отображения «День N/30»)."""
    # Импортируем здесь, чтобы избежать циклической зависимости.
    from config import settings
    return settings.sprint_days
