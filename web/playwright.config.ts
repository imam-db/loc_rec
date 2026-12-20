import { defineConfig, devices } from "@playwright/test"

// E2E memakai kota sintetis `uji` (api/tests/fixture_city.py) di database tes.
// Wajib: E2E_DATABASE_URL, mis. postgresql://user:pass@localhost:5432/locintel_test
const DB = process.env.E2E_DATABASE_URL
if (!DB) throw new Error("E2E_DATABASE_URL belum di-set (lihat web/README.md)")

const API_PORT = 8001
const WEB_PORT = 3001
const CI = !!process.env.CI
const py = process.env.PYTHON ?? "python"

export default defineConfig({
  testDir: "./e2e",
  timeout: 30_000,
  retries: CI ? 1 : 0,
  reporter: CI ? [["list"], ["html", { open: "never" }]] : "list",
  use: { baseURL: `http://localhost:${WEB_PORT}`, trace: "retain-on-failure" },
  // Di CI memakai Chromium bawaan Playwright; di lokal boleh memakai Chrome terpasang (PW_CHANNEL=chrome).
  projects: [
    { name: "chromium", use: { ...devices["Desktop Chrome"], channel: process.env.PW_CHANNEL || undefined } },
  ],
  webServer: [
    {
      command: `${py} -m api.tests.fixture_city "${DB}" && ${py} -m uvicorn api.main:app --port ${API_PORT}`,
      cwd: "..",
      url: `http://localhost:${API_PORT}/api/v1/health`,
      env: { DATABASE_URL: DB, RATE_LIMIT_PER_MINUTE: "1000", CORS_ORIGINS: `http://localhost:${WEB_PORT}` },
      reuseExistingServer: false,
      timeout: 60_000,
    },
    {
      command: CI ? `npm run build && npx next start -p ${WEB_PORT}` : `npm run dev -- -p ${WEB_PORT}`,
      url: `http://localhost:${WEB_PORT}`,
      env: { NEXT_PUBLIC_API_URL: `http://localhost:${API_PORT}` },
      reuseExistingServer: false,
      timeout: 180_000,
    },
  ],
})
