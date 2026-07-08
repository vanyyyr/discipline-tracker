interface Props {
  streak: number;
}

// Бейдж стрика: 🔥 + число дней. 0 = 💔 (визуально мотивирует не срываться).
export function StreakBadge({ streak }: Props) {
  return (
    <div className={`streak ${streak === 0 ? "streak--broken" : ""}`}>
      <span className="streak__icon">{streak > 0 ? "🔥" : "💔"}</span>
      <span className="streak__num">{streak}</span>
      <span className="streak__label">дн.</span>
    </div>
  );
}
