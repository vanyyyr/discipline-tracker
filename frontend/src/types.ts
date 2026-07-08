// Типы данных, возвращаемых API. Зеркало бэкенд-дашборда (services.build_dashboard).

export type TriState = boolean | null; // null = не отмечено

export interface Dashboard {
  day: {
    id: number;
    day_number: number;
    date: string;
    sprint_days: number;
  };
  income: {
    courier: number;
    business: number;
    day_total: number;
  };
  habits: {
    workout: TriState;
    clean_food: TriState;
    reading: TriState;
  };
  stats: {
    total_income: number;
    goal: number;
    progress_pct: number;
    streak: number;
  };
}

export interface IncomePayload {
  courier: number;
  business: number;
}

export interface HabitPayload {
  workout?: boolean;
  clean_food?: boolean;
  reading?: boolean;
}
