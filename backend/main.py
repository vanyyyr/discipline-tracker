"""Точка входа: один процесс — FastAPI + aiogram-бот + APScheduler.

Поток запуска:
  1. init_db() — создаёт таблицы и засевает 30-дневный спринт.
  2. Поднимаем бота (polling, т.к. на Render без webhook-сертификата проще).
  3. Настраиваем и стартуем планировщик пушей.
  4. Монтируем REST API и статику Mini App на FastAPI, запускаем uvicorn.

Всё крутится в одном asyncio-цикле: uvicorn (server loop) + бот (polling)
+ scheduler. Так для MVP не нужны webhook, домен для бота и очередь задач.
"""
from __future__ import annotations

import asyncio
import os
from contextlib import asynccontextmanager

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.routes import router as api_router
from bot.router import router as bot_router
from config import settings
from db import init_db
from scheduler import make_scheduler

import logging
logger = logging.getLogger(__name__)

# Глобальные объекты бота/планировщика — создаются в lifespan.
bot: Bot | None = None
scheduler = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Жизненный цикл приложения: старт и аккуратная остановка."""
    global bot, scheduler

    # 1. БД: таблицы + автосид спринта.
    init_db()

    # 2. Бот: polling в фоне (если токен задан).
    if settings.bot_token:
        try:
            bot = Bot(
                token=settings.bot_token,
                default=DefaultBotProperties(parse_mode="HTML"),
            )
            # Remove any existing webhook to avoid conflicts with polling
            try:
                await bot.delete_webhook(drop_pending_updates=True)
                logger.info("Вебхук удалён, polling будет работать")
            except Exception as e:
                logger.warning(f"Не удалось удалить вебхук: {e}")
            dp = Dispatcher()
            dp.include_router(bot_router)
            # Запускаем polling как фоновую задачу в том же цикле.
            polling_task = asyncio.create_task(
                dp.start_polling(bot, _bot=bot)
            )

            # 3. Планировщик пушей.
            scheduler = make_scheduler(bot)
            scheduler.start()
            print("[main] Бот и планировщик запущены.")
        except Exception as e:
            print(f"[main] Ошибка инициализации бота: {e}")
            bot = None
            scheduler = None
            polling_task = None
    else:
        polling_task = None
        print("[main] BOT_TOKEN не задан — бот отключён (только API).")

    try:
        yield
    finally:
        # Аккуратное завершение.
        if scheduler is not None:
            scheduler.shutdown(wait=False)
        if polling_task is not None:
            polling_task.cancel()
        if bot is not None:
            await bot.session.close()


# --- FastAPI-приложение ----------------------------------------------

app = FastAPI(title="Discipline Tracker", lifespan=lifespan)

# REST API для Mini App.
app.include_router(api_router)

# Статика собранного Mini App (frontend/dist копируется в backend/webapp).
WEBAPP_DIR = os.path.join(os.path.dirname(__file__), "webapp")
if os.path.isdir(WEBAPP_DIR):
    app.mount("/assets", StaticFiles(directory=os.path.join(WEBAPP_DIR, "assets")), name="assets")

    @app.get("/")
    def root():
        """Раздаём index.html Mini App по корневому маршруту."""
        return FileResponse(os.path.join(WEBAPP_DIR, "index.html"))

    # SPA fallback: любые не-API маршруты → index.html (чтобы роутинг фронта работал).
    @app.get("/{full_path:path}")
    def spa(full_path: str):
        if full_path.startswith("api"):
            return None
        index = os.path.join(WEBAPP_DIR, "index.html")
        if os.path.isfile(index):
            return FileResponse(index)
        return {"detail": "webapp not built"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=False,
    )