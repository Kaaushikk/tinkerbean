import {useCallback, useEffect, useRef, useState} from 'react';
import {Capacitor, registerPlugin} from '@capacitor/core';
import {App as NativeApp} from '@capacitor/app';
import {Preferences} from '@capacitor/preferences';
import {catalog} from './catalog';
import type {PocketProgress, SyncedCompletion} from './learning';
import type {Result} from '../types';
import {mergeSync, syncUpload} from './syncMerge';

type Pairing = {host: string; token: string; pin: string};
export type PocketCodeRequest = {lesson: string; code: string; stdin: string; prediction: number; assisted: boolean; check: boolean};
type PocketCodeResult = Result & {completion?: SyncedCompletion; day?: string};
const KEY = 'tinkerbean.pocket.pairing.v1';
const PREFIX = 'tinkerbean-sync:v1:';
const plugin = registerPlugin<{
  scan(): Promise<{code?: string}>;
  exchange(value: Pairing & {payload: string}): Promise<{payload: string}>;
  visual(value: Pairing & {payload: string}): Promise<{payload: string}>;
  exercise(value: Pairing & {payload: string}): Promise<{payload: string}>;
}>('PocketSync');
export const nativeSync = Capacitor.getPlatform() === 'android';

function decode(code: string): Pairing {
  const value = code.trim();
  if (!value.startsWith(PREFIX) || value.length > 500) throw new Error('Scan or paste the pairing code from Tinkerbean on your laptop.');
  try {
    const pairing = JSON.parse(atob(value.slice(PREFIX.length).replaceAll('-', '+').replaceAll('_', '/')));
    if (typeof pairing.host !== 'string' || !/^\d{1,3}(\.\d{1,3}){3}$/.test(pairing.host) ||
        typeof pairing.token !== 'string' || !/^[a-f0-9]{64}$/.test(pairing.token) ||
        typeof pairing.pin !== 'string' || !/^[a-f0-9]{64}$/.test(pairing.pin)) throw new Error();
    return {host: pairing.host, token: pairing.token, pin: pairing.pin};
  } catch {throw new Error('That pairing code is incomplete or invalid.');}
}

export function usePocketSync(read: () => PocketProgress | null, commit: (value: PocketProgress) => Promise<void>) {
  const [paired, setPaired] = useState(false);
  const [ready, setReady] = useState(!nativeSync);
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState('');
  const [error, setError] = useState('');
  const pairing = useRef<Pairing | null>(null);
  const running = useRef(false);
  const runningCode = useRef(false);

  const exchange = useCallback(async (candidate?: {pair: Pairing; code: string}) => {
    const connection = candidate?.pair || pairing.current;
    const start = read();
    if (!connection || !start || running.current || runningCode.current) return;
    running.current = true;
    setBusy(true);
    setError('');
    try {
      const {payload} = await plugin.exchange({...connection, payload: JSON.stringify(syncUpload(start))});
      const latest = read();
      if (!latest) return;
      const merged = mergeSync(latest, JSON.parse(payload), catalog.lessons);
      if (JSON.stringify(merged) !== JSON.stringify(latest)) await commit(merged);
      if (candidate) {
        await Preferences.set({key: KEY, value: candidate.code});
        pairing.current = candidate.pair;
        setPaired(true);
      }
      setStatus('Synced at ' + new Date().toLocaleTimeString([], {hour: 'numeric', minute: '2-digit'}));
    } catch (error) {
      setError(error instanceof Error ? error.message : 'Couldn’t sync right now. Try again when your laptop is available.');
    } finally {
      running.current = false;
      setBusy(false);
    }
  }, [read, commit]);

  useEffect(() => {
    if (!nativeSync) return;
    let disposed = false;
    void Preferences.get({key: KEY}).then(({value}) => {
      if (disposed || !value) return;
      pairing.current = decode(value);
      setPaired(true);
      void exchange();
    }).catch(() => {if (!disposed) setError('Your saved pairing couldn’t be opened. Pair this phone again.');})
      .finally(() => {if (!disposed) setReady(true);});
    const interval = window.setInterval(() => {if (document.visibilityState === 'visible') void exchange();}, 20000);
    const resumed = NativeApp.addListener('appStateChange', ({isActive}) => {if (isActive) void exchange();});
    return () => {disposed = true; window.clearInterval(interval); void resumed.then(listener => listener.remove());};
  }, [exchange]);

  async function connect(code: string) {
    try {await exchange({pair: decode(code), code: code.trim()});}
    catch (error) {setError((error as Error).message);}
  }
  async function scan() {
    try {const {code} = await plugin.scan(); if (code) await connect(code);}
    catch {setError('The scanner couldn’t open. Check the camera permission or paste the pairing code.');}
  }
  async function forget() {
    if (running.current || runningCode.current) return;
    try {
      await Preferences.remove({key: KEY});
      pairing.current = null;
      setPaired(false);
      setStatus('');
      setError('');
    } catch {setError('Couldn’t remove the pairing. Try again.');}
  }
  async function runCode(request: PocketCodeRequest): Promise<Result> {
    const connection = pairing.current;
    if (!connection) throw new Error('Pair your laptop in Settings to run Python.');
    if (runningCode.current) throw new Error('Wait for your current program to finish.');
    await exchange();
    runningCode.current = true;
    let result: PocketCodeResult;
    try {
      const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC';
      const {payload} = await plugin.exercise({...connection, payload: JSON.stringify({...request, tz})});
      result = JSON.parse(payload);
      const latest = read();
      if (result.passed && result.completion && result.day && latest) {
        const packet = {version: 1, records: {}, days: {[result.day]: [request.lesson]}, completed: {[request.lesson]: result.completion}};
        await commit(mergeSync(latest, packet, catalog.lessons)).catch(() => {
          setError('Your laptop saved the completion. Sync again to refresh the progress on this phone.');
        });
      }
    } finally {
      runningCode.current = false;
    }
    if (result.passed) void exchange();
    return result;
  }
  async function visualQuestion(lessonId: string, question: string): Promise<string[]> {
    if (!pairing.current) throw new Error('Pair your laptop and connect ChatGPT in its Settings.');
    await exchange();
    const {payload} = await plugin.visual({...pairing.current, payload: JSON.stringify({lesson_id: lessonId, question})});
    const value = JSON.parse(payload);
    if (!Array.isArray(value.frames) || value.frames.some((f: unknown) => typeof f !== 'string')) throw new Error('Could not read the visual steps.');
    return value.frames;
  }
  return {paired, ready, busy, status, error, connect, scan, forget, runCode, visualQuestion, syncNow: () => exchange()};
}
