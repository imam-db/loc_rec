/**
 * E2E tests for complete user journey
 */
import { test, expect } from '@playwright/test'

test.describe('Complete User Journey', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the application
    await page.goto('/')
  })

  test('user can complete full location analysis workflow', async ({ page }) => {
    // Step 1: Navigate to the homepage
    await expect(page).toHaveTitle(/Location Intelligence/i)
    await expect(page.locator('h1')).toContainText(/Find the Perfect Location/i)

    // Step 2: Start location analysis without login (guest mode)
    await page.getByRole('button', { name: /analyze location/i }).click()

    // Should redirect to analysis page
    await expect(page).toHaveURL(/\/analysis/)

    // Step 3: Select business category
    await page.getByRole('combobox', { name: /business category/i }).click()
    await page.getByRole('option', { name: /coffee shop/i }).click()

    // Step 4: Click on map to select location
    const map = page.locator('[data-testid="map-container"]')
    await expect(map).toBeVisible()
    
    // Click on a location in Surabaya (simulate map click)
    await map.click({ position: { x: 400, y: 300 } })

    // Step 5: Wait for analysis results
    await expect(page.getByTestId('score-card')).toBeVisible({ timeout: 10000 })
    
    // Verify score is displayed
    await expect(page.getByTestId('location-score')).toBeVisible()
    const score = await page.getByTestId('location-score').textContent()
    expect(parseInt(score || '0')).toBeGreaterThanOrEqual(0)
    expect(parseInt(score || '0')).toBeLessThanOrEqual(100)

    // Verify factors are displayed
    await expect(page.getByText('Population Density')).toBeVisible()
    await expect(page.getByText('Competition Level')).toBeVisible()
    await expect(page.getByText('Accessibility')).toBeVisible()

    // Verify recommendation is shown
    await expect(page.getByTestId('recommendation')).toBeVisible()
    await expect(page.getByTestId('confidence-level')).toBeVisible()

    // Step 6: Try heatmap view
    await page.getByRole('tab', { name: /heatmap/i }).click()
    await expect(page.getByTestId('heatmap-legend')).toBeVisible()
    await expect(page.getByTestId('top-areas-list')).toBeVisible()

    // Step 7: Try comparison feature
    await page.getByRole('tab', { name: /compare/i }).click()
    await page.getByText(/click up to 3 locations/i).isVisible()

    // Add multiple locations for comparison
    const compareMap = page.locator('[data-testid="comparison-map"]')
    await compareMap.click({ position: { x: 300, y: 250 } })
    await compareMap.click({ position: { x: 500, y: 350 } })

    // Start comparison
    await page.getByRole('button', { name: /compare locations/i }).click()
    await expect(page.getByTestId('comparison-results')).toBeVisible({ timeout: 10000 })

    // Verify comparison table
    await expect(page.getByRole('table')).toBeVisible()
    await expect(page.getByText(/location 1/i)).toBeVisible()
    await expect(page.getByText(/location 2/i)).toBeVisible()
  })

  test('user registration and login flow', async ({ page }) => {
    // Step 1: Navigate to registration
    await page.getByRole('link', { name: /sign up/i }).click()
    await expect(page).toHaveURL(/\/auth\/register/)

    // Step 2: Fill registration form
    await page.getByLabel(/full name/i).fill('Test User')
    await page.getByLabel(/email/i).fill('test@example.com')
    await page.getByLabel(/^password/i).fill('TestPassword123')
    await page.getByLabel(/confirm password/i).fill('TestPassword123')

    // Step 3: Submit registration
    await page.getByRole('button', { name: /create account/i }).click()

    // Should redirect to dashboard on successful registration
    await expect(page).toHaveURL(/\/dashboard/)
    await expect(page.getByText(/welcome, test user/i)).toBeVisible()

    // Step 4: Verify user can access premium features
    await expect(page.getByTestId('quota-display')).toBeVisible()
    await expect(page.getByText(/free plan/i)).toBeVisible()

    // Step 5: Logout
    await page.getByRole('button', { name: /sign out/i }).click()
    await expect(page).toHaveURL(/\/auth\/login/)

    // Step 6: Login again
    await page.getByLabel(/email/i).fill('test@example.com')
    await page.getByLabel(/password/i).fill('TestPassword123')
    await page.getByRole('button', { name: /sign in/i }).click()

    // Should return to dashboard
    await expect(page).toHaveURL(/\/dashboard/)
  })

  test('mobile responsive behavior', async ({ page }) => {
    // Set mobile viewport
    await page.setViewportSize({ width: 375, height: 667 })

    // Navigate to analysis page
    await page.goto('/analysis')

    // Verify mobile-friendly layout
    await expect(page.getByTestId('mobile-category-selector')).toBeVisible()
    
    // Map should be responsive
    const map = page.locator('[data-testid="map-container"]')
    await expect(map).toBeVisible()
    
    // Mobile navigation should work
    await page.getByTestId('mobile-menu-trigger').click()
    await expect(page.getByTestId('mobile-menu')).toBeVisible()

    // Close menu
    await page.getByTestId('mobile-menu-close').click()
    await expect(page.getByTestId('mobile-menu')).not.toBeVisible()

    // Results should stack vertically on mobile
    await map.click({ position: { x: 200, y: 300 } })
    await expect(page.getByTestId('mobile-results-panel')).toBeVisible({ timeout: 10000 })
    
    // Should be able to scroll through factors
    await page.getByTestId('factors-list').scrollIntoViewIfNeeded()
    await expect(page.getByText('Population Density')).toBeVisible()
  })

  test('accessibility features', async ({ page }) => {
    await page.goto('/analysis')

    // Test keyboard navigation
    await page.keyboard.press('Tab') // Focus first element
    await page.keyboard.press('Tab') // Move to next element
    
    // Should be able to navigate with keyboard
    await expect(page.locator(':focus')).toBeVisible()

    // Test screen reader support
    await expect(page.getByRole('main')).toHaveAttribute('aria-label')
    await expect(page.getByTestId('map-container')).toHaveAttribute('role', 'application')

    // Test form labels
    await page.getByRole('combobox', { name: /business category/i }).click()
    await expect(page.getByLabel(/business category/i)).toBeVisible()

    // Test announcements for screen readers
    const map = page.locator('[data-testid="map-container"]')
    await map.click({ position: { x: 400, y: 300 } })
    
    // Should announce loading state
    await expect(page.getByRole('status')).toContainText(/analyzing/i)
    
    // Should announce results
    await expect(page.getByRole('status')).toContainText(/analysis complete/i, { timeout: 10000 })
  })

  test('error handling and recovery', async ({ page }) => {
    // Test network error handling
    await page.route('**/api/v1/locations/score*', (route) => {
      route.abort('failed')
    })

    await page.goto('/analysis')
    
    // Select category and location
    await page.getByRole('combobox', { name: /business category/i }).click()
    await page.getByRole('option', { name: /coffee shop/i }).click()
    
    const map = page.locator('[data-testid="map-container"]')
    await map.click({ position: { x: 400, y: 300 } })

    // Should show error message
    await expect(page.getByTestId('error-message')).toBeVisible({ timeout: 10000 })
    await expect(page.getByText(/failed to analyze location/i)).toBeVisible()

    // Should show retry button
    await expect(page.getByRole('button', { name: /retry/i })).toBeVisible()

    // Test retry functionality
    await page.unroute('**/api/v1/locations/score*')
    await page.getByRole('button', { name: /retry/i }).click()

    // Should succeed on retry
    await expect(page.getByTestId('score-card')).toBeVisible({ timeout: 10000 })
  })

  test('performance and loading states', async ({ page }) => {
    await page.goto('/analysis')

    // Test that page loads within acceptable time
    const startTime = Date.now()
    await expect(page.getByTestId('map-container')).toBeVisible()
    const loadTime = Date.now() - startTime
    expect(loadTime).toBeLessThan(5000) // Should load within 5 seconds

    // Test loading states
    await page.getByRole('combobox', { name: /business category/i }).click()
    await page.getByRole('option', { name: /coffee shop/i }).click()
    
    const map = page.locator('[data-testid="map-container"]')
    await map.click({ position: { x: 400, y: 300 } })

    // Should show loading state immediately
    await expect(page.getByTestId('loading-spinner')).toBeVisible()
    await expect(page.getByText(/analyzing location/i)).toBeVisible()

    // Loading state should disappear when results arrive
    await expect(page.getByTestId('loading-spinner')).not.toBeVisible({ timeout: 10000 })
    await expect(page.getByTestId('score-card')).toBeVisible()
  })

  test('data persistence and browser navigation', async ({ page }) => {
    await page.goto('/analysis')

    // Select category
    await page.getByRole('combobox', { name: /business category/i }).click()
    await page.getByRole('option', { name: /restaurant/i }).click()

    // Analyze location
    const map = page.locator('[data-testid="map-container"]')
    await map.click({ position: { x: 400, y: 300 } })
    await expect(page.getByTestId('score-card')).toBeVisible({ timeout: 10000 })

    // Navigate away and back
    await page.goto('/heatmap')
    await page.goBack()

    // Should persist selected category
    await expect(page.getByRole('combobox', { name: /business category/i })).toContainText(/restaurant/i)

    // Should maintain analysis results
    await expect(page.getByTestId('score-card')).toBeVisible()

    // Test browser refresh
    await page.reload()
    
    // Should maintain state after refresh
    await expect(page.getByRole('combobox', { name: /business category/i })).toContainText(/restaurant/i)
  })
})
