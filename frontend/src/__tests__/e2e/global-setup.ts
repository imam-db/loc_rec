/**
 * Global setup for E2E tests
 */
import { chromium } from '@playwright/test'

async function globalSetup() {
  // Set up test environment variables
  process.env.NODE_ENV = 'test'
  process.env.NEXT_PUBLIC_API_BASE_URL = 'http://localhost:8000'

  // Start a browser instance for setup tasks if needed
  const browser = await chromium.launch()
  const page = await browser.newPage()

  // Perform any global setup tasks here
  // For example, clear any existing test data, set up test users, etc.

  // Clean up local storage and session storage
  await page.goto('http://localhost:3000')
  await page.evaluate(() => {
    localStorage.clear()
    sessionStorage.clear()
  })

  // Set up test data if needed
  // await setupTestData(page)

  await browser.close()
}

export default globalSetup
