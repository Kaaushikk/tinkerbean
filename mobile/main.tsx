import React from 'react';
import ReactDOM from 'react-dom/client';
import MobileApp from '../src/mobile/MobileApp';
import '../src/mobile/mobile.css';
import '../src/appearance.css';
import {APPEARANCE_KEY, initializeAppearance, setNativeDeviceTheme} from '../src/appearance';
import {Preferences} from '@capacitor/preferences';
import {Capacitor, registerPlugin, SystemBars, SystemBarsStyle} from '@capacitor/core';
import type {PluginListenerHandle} from '@capacitor/core';

const AndroidAppearance = registerPlugin<{
  setTheme: (options: {dark: boolean}) => Promise<void>;
  getSystemTheme: () => Promise<{dark: boolean}>;
  addListener: (event: 'systemThemeChanged', listener: (value: {dark: boolean}) => void) => Promise<PluginListenerHandle>;
}>('TinkerbeanAppearance');
async function start() {
if (Capacitor.isNativePlatform()) {
  setNativeDeviceTheme((await AndroidAppearance.getSystemTheme()).dark);
  await AndroidAppearance.addListener('systemThemeChanged', ({dark}) => setNativeDeviceTheme(dark));
}
await initializeAppearance({
  get: async () => (await Preferences.get({key: APPEARANCE_KEY})).value,
  set: async value => {await Preferences.set({key: APPEARANCE_KEY, value});},
}, Capacitor.isNativePlatform() ? async theme => {
  await AndroidAppearance.setTheme({dark: theme === 'dark'});
  await SystemBars.setStyle({style: theme === 'dark' ? SystemBarsStyle.Dark : SystemBarsStyle.Light});
} : undefined);
ReactDOM.createRoot(document.getElementById('root')!).render(<React.StrictMode><MobileApp/></React.StrictMode>);
}
void start();
