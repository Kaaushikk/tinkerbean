import {defineConfig} from '@playwright/test';

export default defineConfig({
  testDir: './tests/mobile-ui',
  outputDir: './test-results/mobile',
  fullyParallel: false,
  workers: 1,
  timeout: 30000,
  use: {baseURL: 'http://127.0.0.1:8752', headless: true, viewport: {width: 390, height: 844}, isMobile: true, hasTouch: true, screenshot: 'only-on-failure', trace: 'retain-on-failure'},
  webServer: {command: 'npm run mobile:preview -- --port 8752', url: 'http://127.0.0.1:8752', reuseExistingServer: false, timeout: 15000},
});
