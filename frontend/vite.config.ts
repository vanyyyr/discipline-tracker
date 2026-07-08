import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// В dev — проксируем /api на локальный FastAPI (порт 8000).
// В prod-билде — Vite собирает статику, которую FastAPI раздаёт как Mini App.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
  build: {
    outDir: "dist", // билд в стандартный dist; при локальном запуске копируется в backend/webapp
    emptyOutDir: true,
  },
});
