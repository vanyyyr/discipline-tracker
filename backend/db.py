"""Инициализация БД и движок SQLModel.

Один движок обслуживает и SQLite (локально), и Postgres (на Render):
если задан DATABASE_URL — берём его, иначе падаем на файловый SQLite.
"""
from __future__ import annotations

from datetime import date, timedelta

from sqlmodel import Session, SQLModel, create_engine, select

from config import settings
from models import Day, Sprint

# connect_args нужны только SQLite для потокобезопасности в одном процессе.
connect_args = {"check_same_thread": False} if settings.is_sqlite else {}

engine = create_engine(
    settings.sqlalchemy_url,
    echo=False,
    connect_args=connect_args,
)


def init_db() -> None:
    """Создаёт таблицы и засевает спринт + 30 дней, если БД пуста.

    Идемпотентно: безопасно вызывать при каждом старте приложения.
    """
    SQLModel.metadata.create_all(engine)

    seeded = _ensure_sprint_and_days()
    if seeded:
        print(f"[db] Спринт засеян: {settings.sprint_days} дней, цель {settings.money_goal} ₽.")


def _ensure_sprint_and_days() -> bool:
    """Создаёт активный спринт и его дни, если их ещё нет.

    Возвращает True, если что-то было создано (для лога).
    """
    with Session(engine) as session:
        existing = session.exec(select(Sprint)).first()
        if existing is not None:
            return False

        sprint = Sprint(
            start_date=date.today(),
            goal=settings.money_goal,
            chat_id=settings.chat_id,
        )
        session.add(sprint)
        session.flush()  # получаем sprint.id

        for n in range(1, settings.sprint_days + 1):
            session.add(
                Day(
                    sprint_id=sprint.id,
                    day_number=n,
                    date=sprint.start_date + timedelta(days=n - 1),
                )
            )
        session.commit()
        return True


def get_session() -> Session:
    """Фабрика сессий для FastAPI-зависимостей."""
    return Session(engine)
