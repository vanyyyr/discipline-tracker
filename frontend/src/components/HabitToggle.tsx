import { TriState } from "../types";

interface Props {
  label: string;
  icon: string;
  state: TriState; // null = не отмечено
  yesText?: string;
  noText?: string;
  onChange: (value: boolean) => void;
}

// Тоггл привычки: кнопки Да/Нет. Подсветка зависит от текущего состояния.
export function HabitToggle({
  label,
  icon,
  state,
  yesText = "Да",
  noText = "Нет",
  onChange,
}: Props) {
  return (
    <div className="habit">
      <span className="habit__label">
        {icon} {label}
      </span>
      <div className="habit__btns">
        <button
          className={`btn ${state === true ? "btn--yes" : ""}`}
          onClick={() => onChange(true)}
        >
          {state === true ? "✅" : ""} {yesText}
        </button>
        <button
          className={`btn ${state === false ? "btn--no" : ""}`}
          onClick={() => onChange(false)}
        >
          {state === false ? "❌" : ""} {noText}
        </button>
      </div>
    </div>
  );
}
