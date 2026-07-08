// Минимальная обёртка над Telegram WebApp SDK.
// Вне Telegram (локальная разработка в браузере) — безопасные заглушки.

interface TelegramWebApp {
  ready: () => void;
  expand: () => void;
  themeParams: Record<string, string>;
  colorScheme: "light" | "dark";
}

declare global {
  interface Window {
    Telegram?: { WebApp?: TelegramWebApp };
  }
}

export function getTelegram(): TelegramWebApp | undefined {
  return window.Telegram?.WebApp;
}

export function initTelegram(): void {
  const tg = getTelegram();
  if (tg) {
    tg.ready();
    tg.expand();
  }
}
