import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {readFileSync, mkdirSync, writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {inflateSync} from 'node:zlib';
import {chromium, expect} from '@playwright/test';

const root = fileURLToPath(new URL('../', import.meta.url));
const config = JSON.parse(readFileSync(resolve(root, '.local/android-tools/toolchain.json'), 'utf8'));
const adbPath = resolve(config.sdkRoot, 'platform-tools/adb.exe');
const serial = 'emulator-5580', app = 'app.tinkerbean.companion', key = 'tinkerbean.appearance.v1';
const artifacts = resolve(root, '.local/android-appearance-test');
mkdirSync(artifacts, {recursive:true});
const adb = (...args) => execFileSync(adbPath, ['-s', serial, ...args], {encoding:'utf8',windowsHide:true,stdio:['ignore','pipe','pipe'],timeout:30000}).trim();
let browser, page, saved, captured = false, originalNight;
const errors = [];
const sleep = ms => new Promise(r => setTimeout(r,ms));
async function attach() {
  for (let i=0;i<20;i++) {
    try {
      const pid = adb('shell','pidof',app).split(/\s+/)[0];
      adb('forward','tcp:9225',`localabstract:webview_devtools_remote_${pid}`);
      browser = await chromium.connectOverCDP('http://127.0.0.1:9225',{noDefaults:true,timeout:5000});
      page = browser.contexts().flatMap(c=>c.pages()).find(p=>p.url().startsWith('https://localhost'));
      if (!page) throw new Error('WebView not ready');
      page.on('pageerror',e=>errors.push(e.message));
      await expect(page.locator('.p-bottom-nav')).toBeVisible({timeout:30000});
      return;
    } catch(e) {if(browser) await browser.close().catch(()=>{}); if(i===19) throw e; await sleep(500);}
  }
}
const pref = (method,value) => page.evaluate(async ({method,key,value}) => window.Capacitor.Plugins.Preferences[method]({key,...(value!==undefined?{value}:{})}),{method,key,value});
async function restart() {
  await browser.close(); browser=null;
  adb('shell','am','force-stop',app);
  adb('shell','am','start','-n',app+'/.MainActivity');
  await attach();
}
function capture() {return execFileSync(adbPath,['-s',serial,'exec-out','screencap','-p'],{windowsHide:true,timeout:30000});}
function topLeft(png) {
  // At the first pixel of the first scanline, all PNG filter predictors are zero.
  assert.equal(png[24],8); assert.ok([2,6].includes(png[25])); assert.equal(png[28],0);
  const chunks=[];
  for(let offset=8;offset<png.length;) {
    const size=png.readUInt32BE(offset);
    if(png.toString('ascii',offset+4,offset+8)==='IDAT') chunks.push(png.subarray(offset+8,offset+8+size));
    offset+=size+12;
  }
  return '#'+inflateSync(Buffer.concat(chunks)).subarray(1,4).toString('hex');
}
async function nativeSurface(theme) {
  await expect(page.locator('html')).toHaveAttribute('data-theme',theme,{timeout:15000});
  const color=theme==='dark'?'#171e19':'#faf9f5';
  await expect.poll(()=>topLeft(capture()),{timeout:15000}).toBe(color);
}
try {
  assert.equal(adb('emu','avd','name').split(/\s+/)[0],'Tinkerbean_API_36');
  originalNight=adb('shell','cmd','uimode','night').match(/Night mode:\s*(\w+)/i)?.[1];
  assert.ok(['yes','no','auto','custom'].includes(originalNight),'Unknown original Android night-mode setting');
  await attach(); saved=(await pref('get')).value; captured=true;
  writeFileSync(resolve(artifacts,'appearance-before-test.json'),JSON.stringify({value:saved,night:originalNight},null,2));
  await page.getByRole('button',{name:'Settings',exact:true}).click();
  await page.getByRole('button',{name:'Dark',exact:true}).click();
  await expect.poll(async()=>(await pref('get')).value).toBe('dark');
  await nativeSurface('dark');
  writeFileSync(resolve(artifacts,'android-dark-settings.png'),capture());
  await restart();
  await nativeSurface('dark');
  writeFileSync(resolve(artifacts,'android-dark-home.png'),capture());
  console.log('PASS: Android dark mode persists across process restart and darkens native status-bar surfaces.');
  await page.getByRole('button',{name:'Settings',exact:true}).click();
  await page.getByRole('button',{name:'Light',exact:true}).click();
  await nativeSurface('light');
  console.log('PASS: Android light mode restores native and WebView surfaces.');
  await page.getByRole('button',{name:'Follow device',exact:true}).click();
  adb('shell','cmd','uimode','night','yes');
  await nativeSurface('dark');
  adb('shell','cmd','uimode','night','no');
  await nativeSurface('light');
  console.log('PASS: Follow device responds to live Android system-theme changes.');
  await page.getByRole('button',{name:'Dark',exact:true}).click();
  adb('shell','cmd','uimode','night','yes');
  adb('shell','cmd','uimode','night','no');
  await nativeSurface('dark');
  assert.deepEqual(errors,[]);
  writeFileSync(resolve(artifacts,'report.json'),JSON.stringify({passed:true,checks:4,testedAt:new Date().toISOString()},null,2));
  console.log('PASS: An explicit dark choice stays dark when Android changes to light.');
} finally {
  try {
    if(originalNight) adb('shell','cmd','uimode','night',originalNight);
    if(captured) {
      if (!browser?.isConnected() || page.isClosed()) {
        adb('shell','am','start','-n',app+'/.MainActivity');
        await attach();
      }
      if(saved===null||saved===undefined) await pref('remove'); else await pref('set',saved);
      await page.reload();
      await expect(page.locator('.p-bottom-nav')).toBeVisible({timeout:30000});
    }
  } catch(error) {console.error('Restore the theme from '+resolve(artifacts,'appearance-before-test.json'),error);process.exitCode=1;}
  if(browser) await browser.close().catch(()=>{});
  try {adb('forward','--remove','tcp:9225');} catch {}
}
