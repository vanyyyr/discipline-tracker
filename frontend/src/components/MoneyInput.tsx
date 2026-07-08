import { useState } from "react";

interface Props {
  label: string;
  icon: string;
  value: number;
  onChange: (value: number) => void; // зовёт POST-эндпоинт у родителя
}

// Поле ввода денег с дебаунсом через onBlur/Enter (простой MVP-подход).
export function MoneyInput({ label, icon, value, onChange }: Props) {
  const [local, setLocal] = useState(String(value || ""));

  const commit = () => {
    const n = parseInt(local.replace(/\D/g, ""), 10);
    onChange(Number.isNaN(n) ? 0 : n);
  };

  return (
    <label className="money">
      <span className="money__label">
        {icon} {label}
      </span>
      <input
        className="money__input"
        inputMode="numeric"
        placeholder="0"
        value={local}
        onChange={(e) => setLocal(e.target.value)}
        onBlur={commit}
        onKeyDown={(e) => e.key === "Enter" && commit()}
      />
    </label>
  );
}
