import {defineConfig} from '@playwright/test';

export default defineConfig({
  testDir: './tests/ui',
  outputDir: './test-results/desktop',
  fullyParallel: false,
  workers: 1,
  timeout: 60000,
  use: {baseURL: 'http://127.0.0.1:8750', headless: true, screenshot: 'only-on-failure', trace: 'retain-on-failure'},
  webServer: {
    command: (process.platform === 'win32' ? '.venv\\Scripts\\python.exe' : '.venv/bin/python') + ' scripts/test_server.py',
    url: 'http://127.0.0.1:8750/api/health',
    reuseExistingServer: false,
    timeout: 20000,
  },
});
