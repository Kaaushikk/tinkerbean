import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {freshProgress, practiced, practiceXP, predictionDone, unlocked} from '../../src/mobile/learning.ts';
import type {MobileLesson} from '../../src/mobile/learning.ts';
import {mergeSync, syncUpload} from '../../src/mobile/syncMerge.ts';

const lessons = JSON.parse(readFileSync(new URL('../../src/mobile/catalog.json', import.meta.url), 'utf8')).lessons as MobileLesson[];
const hello = lessons.find(lesson => lesson.id === 'hello')!;
const variables = lessons.find(lesson => lesson.id === 'variables')!;

test('merges a coding completion and preserves a newer phone attempt and its draft', () => {
  const latest = '2026-11-09T17:00:00.000Z';
  const earlier = '2026-11-08T17:00:00.000Z';
  const progress = freshProgress();
  progress.records.variables = {prediction: {answer: variables.prediction_answer, at: latest}, draft: {choice: 0}};
  progress.days['2026-11-09'] = ['variables'];
  const response = {version: 1, records: {variables: {prediction: {answer: variables.prediction_answer, at: earlier}}},
    days: {'2026-11-08': ['hello', 'variables']}, completed: {hello: {at: earlier, dueAt: latest, xp: hello.xp}}};
  const merged = mergeSync(progress, response, lessons);
  assert.deepEqual(merged.records.variables, progress.records.variables);
  assert.deepEqual(merged.days, {'2026-11-09': ['variables'], '2026-11-08': ['hello', 'variables']});
  assert.ok(practiced(hello, merged));
  assert.ok(unlocked(variables, lessons, merged));
  assert.equal(predictionDone(hello, merged), false);
  assert.equal(practiceXP(lessons, merged), hello.xp + 5);
  assert.deepEqual(mergeSync(merged, response, lessons), merged);
  assert.deepEqual(syncUpload(merged), {version: 1, records: {variables: {prediction: progress.records.variables.prediction, activity: undefined}}, days: merged.days});
});
