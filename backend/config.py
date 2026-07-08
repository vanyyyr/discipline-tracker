"""Конфигурация приложения.

Все настройки читаются из переменных окружения (.env).
Параметры по умолчанию рассчитаны на локальный запуск.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

# Загружаем .env из каталога backend, если он есть (для локального запуска).
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))


@dataclass(frozen=True)
class Settings:
    # --- Telegram ---------------------------------------------------------
    # Токен бота от @BotFather.
    bot_token: str = os.getenv("BOT_TOKEN", "")
    # chat_id, куда слать утренние/вечерние пуши (это только ты).
    chat_id: int = int(os.getenv("CHAT_ID", "0"))
    # Публичный HTTPS-URL Mini App (прописывается в @BotFather).
    webapp_url: str = os.getenv("WEBAPP_URL", "")

    # --- База данных ------------------------------------------------------
    # Если задан DATABASE_URL (psycopg/Render Postgres) — используем Postgres.
    # Иначе — локальный файл SQLite (мгновенный старт без настройки).
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./tracker.db")

    # --- Логика спринта ---------------------------------------------------
    # Длина спринта в днях и финансовая цель за месяц (₽).
    sprint_days: int = int(os.getenv("SPRINT_DAYS", "30"))
    money_goal: int = int(os.getenv("MONEY_GOAL", "80000"))

    # --- Сервер -----------------------------------------------------------
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))

    @property
    def is_sqlite(self) -> bool:
        """True, если используем файловый SQLite (локальный запуск)."""
        return self.database_url.startswith("sqlite")

    @property
    def sqlalchemy_url(self) -> str:
        """DATABASE_URL, приведённый к формату, понятному SQLAlchemy.

        Render Postgres отдаёт URL вида postgres://...,
        а SQLAlchemy 1.4+ ждёт postgresql:// — нормализуем.
        psycopg2 выбран драйвером по умолчанию (есть в requirements).
        """
        url = self.database_url
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql://", 1)
        return url


settings = Settings()
