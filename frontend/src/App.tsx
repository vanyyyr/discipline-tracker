import { useCallback, useEffect, useState } from "react";
import { fetchToday, postHabit, postIncome } from "./api";
import { initTelegram } from "./telegram";
import { Dashboard } from "./types";
import { ProgressBar } from "./components/ProgressBar";
import { StreakBadge } from "./components/StreakBadge";
import { MoneyInput } from "./components/MoneyInput";
import { HabitToggle } from "./components/HabitToggle";

export default function App() {
  const [data, setData] = useState<Dashboard | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Первичная загрузка дашборда.
  useEffect(() => {
    initTelegram();
    fetchToday()
      .then(setData)
      .catch((e) => setError(String(e)));
  }, []);

  // POST доходов → обновляем дашборд целиком.
  const saveIncome = useCallback((courier: number, business: number) => {
    if (!data) return;
    postIncome(data.day.id, { courier, business })
      .then(setData)
      .catch((e) => setError(String(e)));
  }, [data]);

  // POST привычки → обновляем дашборд целиком.
  const saveHabit = useCallback((payload: Parameters<typeof postHabit>[1]) => {
    if (!data) return;
    postHabit(data.day.id, payload)
      .then(setData)
      .catch((e) => setError(String(e)));
  }, [data]);

  if (error) return <div className="error">Ошибка: {error}</div>;
  if (!data) return <div className="loading">Загрузка…</div>;

  return (
    <div className="app">
      {/* Шапка: день спринта + стрик */}
      <header className="head">
        <div className="head__day">
          🗓 День {data.day.day_number} / {data.day.sprint_days}
        </div>
        <StreakBadge streak={data.stats.streak} />
      </header>

      {/* Финансы */}
      <section className="card">
        <ProgressBar
          value={data.stats.total_income}
          goal={data.stats.goal}
          pct={data.stats.progress_pct}
        />
      </section>

      {/* Ввод доходов */}
      <section className="card">
        <h2 className="card__title">💰 Заработано сегодня</h2>
        <MoneyInput
          label="Курьерка"
          icon="📦"
          value={data.income.courier}
          onChange={(v) => saveIncome(v, data.income.business)}
        />
        <MoneyInput
          label="Бизнес"
          icon="💼"
          value={data.income.business}
          onChange={(v) => saveIncome(data.income.courier, v)}
        />
        <div className="daytotal">
          Итого за день: {(data.income.courier + data.income.business).toLocaleString("ru-RU")} ₽
        </div>
      </section>

      {/* Привычки */}
      <section className="card">
        <h2 className="card__title">🎯 Привычки</h2>
        <HabitToggle
          label="Пресс / спорт"
          icon="💪"
          state={data.habits.workout}
          yesText="Выполнил"
          noText="Нет"
          onChange={(v) => saveHabit({ workout: v })}
        />
        <HabitToggle
          label="Чистое питание"
          icon="🥗"
          state={data.habits.clean_food}
          yesText="Удержал"
          noText="Сорвался"
          onChange={(v) => saveHabit({ clean_food: v })}
        />
        <HabitToggle
          label="Чтение"
          icon="📖"
          state={data.habits.reading}
          yesText="Читал"
          noText="Не читал"
          onChange={(v) => saveHabit({ reading: v })}
        />
      </section>
    </div>
  );
}
