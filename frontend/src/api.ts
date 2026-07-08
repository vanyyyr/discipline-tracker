// HTTP-клиент к FastAPI. Все методы возвращают обновлённый дашборд.

import { Dashboard, HabitPayload, IncomePayload } from "./types";

async function json<T>(promise: Promise<Response>): Promise<T> {
  const res = await promise;
  if (!res.ok) throw new Error(`API ${res.status}`);
  return res.json() as Promise<T>;
}

export function fetchToday(): Promise<Dashboard> {
  return json(fetch("/api/today"));
}

export function postIncome(dayId: number, payload: IncomePayload): Promise<Dashboard> {
  return json(
    fetch(`/api/day/${dayId}/income`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    })
  );
}

export function postHabit(dayId: number, payload: HabitPayload): Promise<Dashboard> {
  return json(
    fetch(`/api/day/${dayId}/habit`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    })
  );
}