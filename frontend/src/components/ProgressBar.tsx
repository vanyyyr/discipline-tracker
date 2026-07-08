interface Props {
  value: number; // текущая сумма
  goal: number; // цель
  pct: number; // проценты (0..100+)
}

// Прогресс-бар финансов: шкала от 0 до цели.
export function ProgressBar({ value, goal, pct }: Props) {
  const width = Math.min(pct, 100); // не вылезаем за пределы полосы
  return (
    <div className="progress">
      <div className="progress__head">
        <span className="progress__value">{value.toLocaleString("ru-RU")} ₽</span>
        <span className="progress__goal">/ {goal.toLocaleString("ru-RU")} ₽</span>
      </div>
      <div className="progress__track">
        <div className="progress__fill" style={{ width: `${width}%` }} />
      </div>
      <div className="progress__pct">{pct.toFixed(1)}% от цели</div>
    </div>
  );
}
