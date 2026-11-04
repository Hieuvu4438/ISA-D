import { defineConfig } from "@playwright/test";
import path from "node:path";

// Each run gets its own database. These servers never use backend/atelier.db.
const database = path.resolve(`../evidence/runtime-v4-${Date.now()}.db`).replaceAll("\\", "/");
export default defineConfig({
  testDir: "./tests",
  workers: 1,
  fullyParallel: false,
  timeout: 60000,
  retries: 0,
  reporter: [["list"], ["json", { outputFile: "../evidence/v4/browser-tests.json" }]],
  use: {
    baseURL: "http://127.0.0.1:5174",
    channel: "chrome",
    headless: true,
    viewport: { width: 1440, height: 1000 },
    screenshot: "only-on-failure",
    trace: "retain-on-failure",
  },
  webServer: [
    {
      command: "python -m uvicorn app.main:app --host 127.0.0.1 --port 8044",
      cwd: "../backend",
      url: "http://127.0.0.1:8044/api/health",
      reuseExistingServer: false,
      env: {
        DATABASE_URL: `sqlite:///${database}`,
        FRONTEND_URL: "http://127.0.0.1:5174",
        APP_ENV: "development",
        PAYMENT_PROVIDER: "mock",
        DEMO_SEED: "true",
        AUTO_CREATE_DB: "true",
      },
    },
    {
      command: "npm run dev -- --host 127.0.0.1 --port 5174 --strictPort",
      url: "http://127.0.0.1:5174",
      reuseExistingServer: false,
      env: { API_PROXY: "http://127.0.0.1:8044" },
    },
  ],
});
