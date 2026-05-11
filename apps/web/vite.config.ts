import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/health": "http://localhost:8000",
      "/agent": "http://localhost:8000",
      "/repos": "http://localhost:8000",
      "/governance": "http://localhost:8000",
      "/releases": "http://localhost:8000",
      "/approvals": "http://localhost:8000",
    },
  },
});
