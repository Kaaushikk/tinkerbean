import {Preferences} from '@capacitor/preferences';
import {Capacitor} from '@capacitor/core';
import {Directory, Encoding, Filesystem} from '@capacitor/filesystem';
import {Share} from '@capacitor/share';
import {catalog} from './catalog';
import {freshProgress, validateProgress} from './learning';
import type {PocketProgress} from './learning';

const KEY = 'tinkerbean.pocket.progress.v1';
let writeQueue: Promise<void> = Promise.resolve();

export async function loadProgress(): Promise<PocketProgress> {
  const {value} = await Preferences.get({key: KEY});
  return value === null ? freshProgress() : validateProgress(JSON.parse(value), catalog.lessons);
}
export function saveProgress(progress: PocketProgress) {
  const value = JSON.stringify(progress);
  writeQueue = writeQueue.catch(() => {}).then(() => Preferences.set({key: KEY, value}));
  return writeQueue;
}
export async function exportBackup(progress: PocketProgress) {
  const value = JSON.stringify({format: 'tinkerbean-pocket-progress', version: 1, exportedAt: new Date().toISOString(), progress}, null, 2);
  const filename = 'tinkerbean-pocket-progress.json';
  if (Capacitor.isNativePlatform()) {
    const result = await Filesystem.writeFile({path: filename, data: value, directory: Directory.Cache, encoding: Encoding.UTF8});
    await Share.share({title: 'My Tinkerbean pocket progress', files: [result.uri], dialogTitle: 'Save your progress backup'});
  } else {
    const url = URL.createObjectURL(new Blob([value], {type: 'application/json'}));
    const a = document.createElement('a'); a.href = url; a.download = filename; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
}
export async function readBackup(file: File) {
  if (file.size > 2_000_000) throw new Error('Choose a pocket backup smaller than 2 MB.');
  let value;
  try { value = JSON.parse(await file.text()); } catch { throw new Error('This file is not a readable JSON backup.'); }
  if (value?.format !== 'tinkerbean-pocket-progress' || value.version !== 1) throw new Error('Choose a Tinkerbean pocket backup. To bring over computer progress, use Sync with laptop in Settings.');
  return validateProgress(value.progress, catalog.lessons);
}
