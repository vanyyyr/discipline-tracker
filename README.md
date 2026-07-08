# 👊 Discipline Tracker — Telegram-бот + Mini App

Жёсткий трекер дисциплины и финансов на 30-дневный спринт. Для автокурьера,
который параллельно строит бизнес. Финансовая цель (80 000 ₽), ежедневные
привычки (спорт, питание, чтение) и **стрик**, который обнуляется при срыве.

**Один процесс:** FastAPI (API + статика Mini App) + aiogram (бот) + APScheduler (пуши).

---

## 🚀 Быстрый старт (локально, ~5 минут)

### 1. Подготовь бота
1. У [@BotFather](https://t.me/BotFather): `/newbot` → получи **BOT_TOKEN**.
2. Узнай свой **CHAT_ID** у [@userinfobot](https://t.me/userinfobot).

### 2. Настрой `.env`
```bash
cd backend
cp .env.example .env
# Открой .env и впиши BOT_TOKEN, CHAT_ID
```
Для Mini App укажи `WEBAPP_URL` (публичный HTTPS). Для локального теста —
пробрось порт через туннель (см. ниже).

### 3. Запусти бэкенд
```bash
pip install -r backend/requirements.txt
python backend/main.py
```
SQLite-файл `tracker.db` создастся сам, 30 дней спринта засеются автоматически.
API будет на http://localhost:8000 (проверь: http://localhost:8000/api/today).

### 4. Запусти фронтенд (Mini App)
```bash
cd frontend
npm install
npm run dev          # http://localhost:5173, проксирует /api → :8000
```

### 5. (Опционально) HTTPS-туннель для Telegram Mini App
Telegram требует публичный HTTPS. Локально — пробрось порт:
```bash
# Вариант A: cloudflared (бесплатно, без регистрации)
cloudflared tunnel --url http://localhost:8000
# Получишь https://xxx.trycloudflare.com → впиши в WEBAPP_URL

# Вариант B: ngrok
ngrok http 8000
```
Затем в **@BotFather → Bot Settings → Menu Button** укажи твой URL.

---

## 🔔 Что делает бот

| Время (MSK) | Сообщение |
|---|---|
| **08:30** | «День N/30. План: пресс, чистая еда, фокус» + `[✅ Тренировка]` |
| **21:00** | «Итоги дня. Введи цифры и отметь привычки» + `[✅ Питание]/[❌ Срыв]`, `[✅ Читал]`, `[📊 Дашборд]` |

`/start` — приветствие + кнопка открытия Mini App.

---

## 📊 Логика стрика
Стрик = дней подряд, где **И спорт, И чистое питание** = выполнено.
Кнопка «❌ Сорвался» ставит питание = `False` → **стрик мгновенно 0** (визуально мотивирует не срываться). Чтение в стрик не входит.

---

## 🗄 Данные

| Модель | Назначение |
|---|---|
| `Sprint` | активный спринт (дата старта, цель 80 000, chat_id) |
| `Day` | 30 строк (номер 1..30, дата) |
| `Income` | курьерка + бизнес за день (PK = day_id) |
| `Habit` | спорт / питание / чтение (bool \| null) |

Стрик **не хранится** — считается на лету из привычек.

---

## ☁️ Деплой на Render (24/7)

1. Запушь проект в GitHub.
2. На Render: **New → Blueprint** → выбери репозиторий (использует `render.yaml`).
3. В Environment задай `BOT_TOKEN`, `CHAT_ID`, `WEBAPP_URL`.
4. (Рекоменд.) Создай **PostgreSQL** и прилинкуй к сервису — `DATABASE_URL`
   подставится автоматически, данные не потеряются при рестарте.
   Без Postgres на free-тарифе SQLite живёт на ephemeral-диске.
5. В **@BotFather → Bot Settings → Menu Button** впиши `https://<app>.onrender.com`.

---

## 🧱 Стек
- **Бэкенд:** Python 3.12, FastAPI, aiogram 3, APScheduler, SQLModel
- **БД:** SQLite (локально) / Postgres (прод)
- **Фронтенд:** React 18 + Vite + TypeScript, Telegram WebApp SDK
