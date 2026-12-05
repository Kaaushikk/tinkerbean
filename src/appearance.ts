import {useSyncExternalStore} from 'react';

export type ThemePreference = 'system' | 'light' | 'dark';
export type Theme = 'light' | 'dark';
export const APPEARANCE_KEY = 'tinkerbean.appearance.v1';
type Storage = {get: () => Promise<string | null>; set: (value: ThemePreference) => Promise<void>};
const valid = (value: unknown): ThemePreference => value === 'light' || value === 'dark' ? value : 'system';
const media = window.matchMedia('(prefers-color-scheme: dark)');
let deviceDark = media.matches;
let nativeDeviceTheme = false;
const listeners = new Set<() => void>();
let preference: ThemePreference = 'system';
try {preference = valid(localStorage.getItem(APPEARANCE_KEY));} catch { /* Device storage remains the source on Android. */ }
let snapshot = {preference, theme: (preference === 'system' ? media.matches ? 'dark' : 'light' : preference) as Theme};
let storage: Storage = {
  get: async () => localStorage.getItem(APPEARANCE_KEY),
  set: async value => {localStorage.setItem(APPEARANCE_KEY, value);},
};
let nativeChange: ((theme: Theme) => Promise<void>) | undefined;
let writes = Promise.resolve();
let nativeUpdates = Promise.resolve();

function apply() {
  const theme = preference === 'system' ? deviceDark ? 'dark' : 'light' : preference;
  snapshot = {preference, theme};
  document.documentElement.dataset.theme = theme;
  document.documentElement.style.colorScheme = theme;
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', theme === 'dark' ? '#171e19' : '#faf9f5');
  if (nativeChange) nativeUpdates = nativeUpdates.catch(() => {}).then(() => nativeChange!(theme));
  void nativeUpdates.catch(error => console.warn('Android appearance could not be updated:', error));
  for (const listener of listeners) listener();
}
apply(); // Apply the cached choice before mounting either React app.
media.addEventListener('change', () => {if (!nativeDeviceTheme) {deviceDark = media.matches; if (preference === 'system') apply();}});
window.addEventListener('storage', event => {
  if (event.key === APPEARANCE_KEY || event.key === null) {preference = valid(event.newValue); apply();}
});

export async function initializeAppearance(deviceStorage?: Storage, onNativeChange?: (theme: Theme) => Promise<void>) {
  if (deviceStorage) storage = deviceStorage;
  nativeChange = onNativeChange;
  try {preference = valid(await storage.get());}
  catch { /* Keep the cached appearance if device storage is temporarily unavailable. */ }
  apply();
}
// Android WebView can report the app's selected theme rather than the OS theme.
export function setNativeDeviceTheme(dark: boolean) {
  nativeDeviceTheme = true;
  deviceDark = dark;
  if (preference === 'system') apply();
}
export async function setThemePreference(value: ThemePreference) {
  preference = value;
  apply();
  // This cache prevents a light flash while Android's Preferences bridge initializes.
  try {localStorage.setItem(APPEARANCE_KEY, value);} catch {}
  writes = writes.catch(() => {}).then(() => storage.set(value));
  await writes;
}
export function useAppearance() {
  return useSyncExternalStore(listener => {listeners.add(listener); return () => {listeners.delete(listener);};}, () => snapshot);
}
