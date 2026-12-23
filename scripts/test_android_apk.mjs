// Exercise the installed APK through its debug WebView, on our emulator only.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {chromium, expect} from '@playwright/test';

const root = fileURLToPath(new URL('../', import.meta.url));
const config = JSON.parse(readFileSync(resolve(root, '.local/android-tools/toolchain.json'), 'utf8'));
const adbPath = resolve(config.sdkRoot, 'platform-tools/adb.exe');
const serial = 'emulator-5580', app = 'app.tinkerbean.companion', key = 'tinkerbean.pocket.progress.v1';
const artifacts = resolve(root, '.local/android-apk-test');
mkdirSync(artifacts, {recursive: true});
const adb = (...args) => execFileSync(adbPath, ['-s', serial, ...args], {encoding: 'utf8', windowsHide: true, stdio: ['ignore', 'pipe', 'pipe'], timeout: 30000}).trim();
const sleep = ms => new Promise(r => setTimeout(r, ms));
let browser, page, savedValue, captured = false;
let wifi, airplane;
const errors = [];

async function attach() {
  for (let attempt = 0; attempt < 40; attempt++) {
    try {
      const pid = adb('shell', 'pidof', app).split(/\s+/)[0];
      if (!pid) throw new Error('App not running');
      adb('forward', 'tcp:9224', `localabstract:webview_devtools_remote_${pid}`);
      browser = await chromium.connectOverCDP('http://127.0.0.1:9224', {timeout: 5000, noDefaults: true});
      page = browser.contexts().flatMap(c => c.pages()).find(p => p.url().startsWith('https://localhost'));
      if (!page) throw new Error('App page not ready');
      page.setDefaultTimeout(15000);
      page.on('pageerror', e => errors.push(e.message));
      await expect(page.locator('.p-topbar')).toBeVisible({timeout: 15000});
      await expect(page.locator('.p-bottom-nav')).toBeVisible({timeout: 30000});
      return;
    } catch (error) {
      if (browser) await browser.close().catch(() => {});
      if (attempt === 39) throw error;
      await sleep(750);
    }
  }
}

async function preferences(method, value) {
  return page.evaluate(async ({key, method, value}) => {
    const plugin = window.Capacitor.Plugins.Preferences;
    return plugin[method]({key, ...(value !== undefined ? {value} : {})});
  }, {key, method, value});
}

async function restart() {
  await browser.close(); browser = null;
  adb('shell', 'am', 'force-stop', app);
  adb('shell', 'am', 'start', '-n', app + '/.MainActivity');
  await attach();
}

async function screenshot(name) {
  // DOM readiness can precede Android's first composed frame, especially on a cold emulator.
  for (let attempt = 0; attempt < 20; attempt++) {
    await sleep(500);
    const bytes = execFileSync(adbPath, ['-s', serial, 'exec-out', 'screencap', '-p'], {windowsHide: true, timeout: 30000});
    if (bytes.length > 40000) {writeFileSync(resolve(artifacts, name + '.png'), bytes); return;}
  }
  throw new Error('Android did not produce a rendered app frame for ' + name);
}

try {
  assert.equal(adb('emu', 'avd', 'name').split(/\s+/)[0], 'Tinkerbean_API_36', 'Refusing to test another device');
  wifi = adb('shell', 'settings', 'get', 'global', 'wifi_on');
  airplane = adb('shell', 'settings', 'get', 'global', 'airplane_mode_on');
  await attach();
  assert.equal(await page.evaluate(() => window.Capacitor.getPlatform()), 'android');
  savedValue = (await preferences('get')).value;
  captured = true;
  writeFileSync(resolve(artifacts, 'progress-before-test.json'), JSON.stringify({value: savedValue}, null, 2));
  await preferences('remove');
  await page.reload();
  await expect(page.locator('.p-topbar')).toBeVisible();
  // Disable the emulator's network before a fresh process launch, not just after the page loads.
  adb('shell', 'svc', 'wifi', 'disable');
  adb('shell', 'cmd', 'connectivity', 'airplane-mode', 'enable');
  await restart();
  assert.equal(adb('shell', 'settings', 'get', 'global', 'wifi_on'), '0');
  assert.equal(adb('shell', 'settings', 'get', 'global', 'airplane_mode_on'), '1');
  await expect(page.getByRole('heading', {name: 'A little hello'})).toBeVisible();
  await screenshot('offline-start');
  console.log('PASS: Installed APK cold-starts in airplane mode with emulator Wi-Fi disabled.');

  await page.getByRole('button', {name: 'Start a little lesson'}).click();
  await page.getByRole('button', {name: 'Next visual step'}).click();
  await expect(page.locator('.visual-frame')).toContainText('Step 2');
  await page.getByRole('button', {name: 'Try a prediction'}).click();
  await page.getByRole('button', {name: 'A Hello, garden!'}).click();
  await page.getByRole('button', {name: 'Check prediction'}).click();
  await expect(page.getByRole('status')).toContainText('+5 practice XP');
  // Android Back must close the lesson through the native App plugin.
  adb('shell', 'input', 'keyevent', 'KEYCODE_BACK');
  await expect(page.locator('.p-mini-stats')).toContainText('5');
  console.log('PASS: Offline prediction and Android Back navigation work in the APK.');

  await page.getByRole('button', {name: 'Settings', exact: true}).click();
  await page.getByLabel('What should we call you?').fill('Emulator learner');
  await expect.poll(async () => JSON.parse((await preferences('get')).value).name).toBe('Emulator learner');
  assert.equal(await page.evaluate(() => localStorage.getItem('CapacitorStorage.' + 'tinkerbean.pocket.progress.v1')), null,
    'Native progress must not use the browser localStorage fallback');
  await restart();
  await expect(page.locator('.p-mini-stats')).toContainText('5');
  await expect(page.locator('.p-hello')).toHaveText('Hey Emulator learner.');
  console.log('PASS: Native Preferences survive force-stop and offline relaunch.');
  adb('install', '-r', resolve(root, 'downloads/Tinkerbean-Pocket-0.1.0-debug.apk'));
  await restart();
  await expect(page.locator('.p-mini-stats')).toContainText('5');
  await expect(page.locator('.p-hello')).toHaveText('Hey Emulator learner.');
  console.log('PASS: Installing an APK update preserves native progress.');

  await page.getByRole('button', {name: 'Paths', exact: true}).click();
  await page.getByRole('button', {name: /0\/\d+ lessons explored Computer Systems/}).click();
  await page.getByRole('button', {name: /Meet your computer Learn/}).click();
  await page.getByRole('button', {name: 'Try a prediction'}).click();
  await page.getByRole('button', {name: 'B On storage, such as an SSD'}).click();
  await page.getByRole('button', {name: 'Check prediction'}).click();
  await page.getByRole('button', {name: 'Try the activity'}).click();
  for (const [index, answer] of ['2', '1', '0'].entries()) await page.locator('.p-matches select').nth(index).selectOption(answer);
  await page.getByRole('button', {name: 'Check my activity'}).click();
  await expect(page.getByRole('status')).toContainText('The pieces fit');
  await screenshot('offline-activity');
  console.log('PASS: Native offline systems activity is checked and saved.');
  await page.getByRole('button', {name: 'Keep growing'}).click();
  await expect(page.getByRole('heading', {name: 'A place for things'})).toBeVisible();
  console.log('PASS: Continue crosses from Systems to Coding automatically.');
  await page.getByRole('button', {name: 'Close lesson'}).click();
  await page.getByRole('button', {name: 'Settings', exact: true}).click();
  const expectedAt = JSON.parse((await preferences('get')).value).records.hello.prediction.at;
  await page.getByRole('button', {name: 'Export pocket progress'}).click();
  await expect.poll(() => {try {return JSON.parse(adb('shell', 'run-as', app, 'cat', 'cache/tinkerbean-pocket-progress.json')).progress.records.hello.prediction.at;} catch {return '';}}, {timeout: 20000}).toBe(expectedAt);
  const exported = JSON.parse(adb('shell', 'run-as', app, 'cat', 'cache/tinkerbean-pocket-progress.json'));
  assert.equal(exported.format, 'tinkerbean-pocket-progress');
  assert.equal(exported.progress.name, 'Emulator learner');
  await expect.poll(() => {
    try {adb('shell', 'uiautomator', 'dump', '/sdcard/tinkerbean-test-ui.xml'); return adb('shell', 'cat', '/sdcard/tinkerbean-test-ui.xml');}
    catch {return '';}
  }, {timeout: 30000}).toMatch(/resolver|chooser|sharesheet/i);
  await screenshot('android-share-sheet');
  adb('shell', 'input', 'keyevent', 'KEYCODE_BACK');
  console.log('PASS: Backup uses native Filesystem and opens Android’s share sheet.');
  assert.deepEqual(errors, [], 'Unexpected WebView errors');
  const report = {passed: true, device: serial, android: adb('shell', 'getprop', 'ro.build.version.release'),
    sdk: adb('shell', 'getprop', 'ro.build.version.sdk'), checks: 6, artifacts, testedAt: new Date().toISOString()};
  writeFileSync(resolve(artifacts, 'report.json'), JSON.stringify(report, null, 2));
  console.log('APK smoke test passed. Screenshots: ' + artifacts);
} finally {
  if (captured) {
    try {
      // Restore the emulator user's own pocket progress, even after a failed check.
      adb('shell', 'input', 'keyevent', 'KEYCODE_BACK');
      adb('shell', 'am', 'start', '-n', app + '/.MainActivity');
      if (!page || page.isClosed()) {
        adb('shell', 'am', 'start', '-n', app + '/.MainActivity');
        await attach();
      }
      if (savedValue === null || savedValue === undefined) await preferences('remove');
      else await preferences('set', savedValue);
      await page.reload();
      await expect(page.locator('.p-topbar')).toBeVisible();
      await restart();
    } catch (error) {console.error('Restore the saved emulator progress from ' + resolve(artifacts, 'progress-before-test.json'), error); process.exitCode = 1;}
  }
  try {
    if (airplane !== undefined) adb('shell', 'cmd', 'connectivity', 'airplane-mode', airplane === '1' ? 'enable' : 'disable');
    if (wifi !== undefined) adb('shell', 'svc', 'wifi', wifi === '1' ? 'enable' : 'disable');
  } catch (error) {console.error('Could not restore emulator network settings:', error.message); process.exitCode = 1;}
  if (browser) await browser.close().catch(() => {});
  try {adb('forward', '--remove', 'tcp:9224');} catch {}
}
