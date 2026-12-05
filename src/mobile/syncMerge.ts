import {freshProgress, validateProgress} from './learning.ts';
import type {MobileLesson, PocketProgress} from './learning.ts';

export function syncUpload(progress: PocketProgress) {
  const records = Object.fromEntries(Object.entries(progress.records).flatMap(([id, {prediction, activity}]) =>
    prediction ? [[id, {prediction, activity}]] : []));
  return {version: 1, records, days: progress.days};
}

export function mergeSync(progress: PocketProgress, value: unknown, lessons: MobileLesson[]): PocketProgress {
  if (!value || typeof value !== 'object' || !('version' in value) || value.version !== 1) throw new Error('The laptop uses a different sync format.');
  if (!('records' in value) || !('days' in value) || !('completed' in value) || !value.records || !value.days || !value.completed) {
    throw new Error('The laptop sent an incomplete sync.');
  }
  const incoming = validateProgress({...freshProgress(), records: value.records, days: value.days, completed: value.completed}, lessons);
  const records = {...progress.records};
  for (const [id, other] of Object.entries(incoming.records)) {
    const current = records[id] || {};
    records[id] = {...current};
    if (other.prediction && (!current.prediction || Date.parse(other.prediction.at) > Date.parse(current.prediction.at))) records[id].prediction = other.prediction;
    if (other.activity && (!current.activity || Date.parse(other.activity.at) > Date.parse(current.activity.at))) records[id].activity = other.activity;
  }
  const days = {...progress.days};
  for (const [day, ids] of Object.entries(incoming.days)) days[day] = [...new Set([...(days[day] || []), ...ids])].sort();
  const completed = {...progress.completed};
  for (const [id, other] of Object.entries(incoming.completed || {})) {
    const current = completed[id];
    if (!current || Date.parse(other.at) >= Date.parse(current.at)) completed[id] = other;
  }
  return {...progress, records, days, completed};
}
