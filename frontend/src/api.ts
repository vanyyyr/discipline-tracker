// HTTP-клиент к FastAPI. Все методы возвращают обновлённый дашборд.
// BASE_URL берётся из переменной окружения VITE_API_URL (для продакшена на Vercel).
// В режиме разработки Vite пустая строка приводит к относительному пути /api.

import { Dashboard, HabitPayload, IncomePayload } from "./types";

const API_BASE = import.meta.env.VITE_API_URL ?? '';

async function json<T>(promise: Promise<Response>): Promise<T> {
  const res = await promise;
  if (!res.ok) throw new Error(`API ${res.status}`);
  return res.json() as Promise<T>;
}

export function fetchToday(): Promise<Dashboard> {
  const url = API_BASE ? `${API_BASE.replace(/\/+$/, '')}/api/today` : '/api/today';
  return json(fetch(url));
}

export function postIncome(dayId: number, payload: IncomePayload): Promise<Dashboard> {
  const url = API_BASE ? `${API_BASE.replace(/\/+$/, '')}/api/day/${dayId}/income` : `/api/day/${dayId}/income`;
  return json(
    fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    })
  );
}

export function postHabit(dayId: number, payload: HabitPayload): Promise<Dashboard> {
  const url = API_BASE ? `${API_BASE.replace(/\/+$/, '')}/api/day/${dayId}/habit` : `/api/day/${dayId}/habit`;
  return json(
    fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    })
  );
}