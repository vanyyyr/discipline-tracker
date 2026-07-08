# Мультистейдж: собираем фронтенд, затем ставим бэкенд.
# Результат — образ с Python + собранной статикой Mini App.

# --- Этап 1: сборка фронтенда ---
FROM node:20-alpine AS frontend-build
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install
COPY frontend/ ./
RUN npm run build  # → /frontend/dist

# --- Этап 2: бэкенд ---
FROM python:3.12-slim
WORKDIR /app

# Системные библиотеки для psycopg2 (Postgres на Render).
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 gcc \
 && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./

# Копируем собранный фронтенд в каталог, который раздаёт FastAPI (backend/webapp).
COPY --from=frontend-build /frontend/dist ./webapp

EXPOSE 8000
CMD ["python", "main.py"]
