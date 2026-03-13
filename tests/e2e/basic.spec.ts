import { test, expect } from '@playwright/test';

test.describe('SentinelAI E2E Flows', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the app
    await page.goto('http://localhost:5173');
  });

  test('should render dashboard and video feed', async ({ page }) => {
    await expect(page.getByText(/Auto_Monitor/i)).toBeVisible();
    await expect(page.getByText(/Alpha-7 Core Perimeter/i)).toBeVisible();
  });

  test('should navigate to threats page', async ({ page }) => {
    await page.getByText(/Threats/i).click();
    await expect(page.getByText(/THREAT_CENTRAL/i)).toBeVisible();
  });

  test('should navigate to biometrics page', async ({ page }) => {
    await page.getByText(/Biometrics/i).click();
    await expect(page.getByText(/Vault_Access/i)).toBeVisible();
  });
});
