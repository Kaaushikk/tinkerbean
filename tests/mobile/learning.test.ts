import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {activityDone, answerActivity, answerPrediction, freshProgress, localDay, nextLesson, practiced, practiceStreak, practiceXP, reviewDue, unlocked, validateProgress} from '../../src/mobile/learning.ts';
import type {MobileLesson} from '../../src/mobile/learning.ts';

const lessons = JSON.parse(readFileSync(new URL('../../src/mobile/catalog.json', import.meta.url), 'utf8')).lessons as MobileLesson[];
const lesson = (id: string) => lessons.find(l => l.id === id)!;
const day = new Date(2026, 10, 4, 12);
const predict = (id: string, p = freshProgress(), at = day) => answerPrediction(lesson(id), lesson(id).prediction_answer, p, at).progress;

test('phone predictions unlock foundations without awarding desktop coding completion', () => {
  const start = freshProgress();
  assert.equal(nextLesson(lessons, start)?.id, 'hello');
  assert.equal(unlocked(lesson('variables'), lessons, start), false);
  const p = predict('hello');
  assert.equal(unlocked(lesson('variables'), lessons, p), true);
  assert.equal(practiceXP(lessons, p), 5);
  assert.equal('completed' in p.records.hello, false);
  assert.equal('code' in p.records.hello, false);
});

test('repeat predictions do not farm XP and wrong reviews preserve earlier success', () => {
  let p = predict('hello');
  const repeat = answerPrediction(lesson('hello'), 0, p, day);
  assert.equal(repeat.earned, 0);
  p = answerPrediction(lesson('hello'), 1, repeat.progress, day).progress;
  assert.equal(practiceXP(lessons, p), 5);
  assert.equal(practiced(lesson('hello'), p), true);
  assert.throws(() => answerPrediction(lesson('hello'), 99, p));
});

test('conceptual activities check every match and award XP only once', () => {
  const l = lesson('computer-parts');
  assert.throws(() => answerActivity(l, l.activity!.solution, '', freshProgress()));
  const p = predict(l.id);
  const wrong = answerActivity(l, [0, 0, 0], '', p, day);
  assert.equal(wrong.correct, false);
  assert.equal(activityDone(l, wrong.progress), false);
  const pass = answerActivity(l, l.activity!.solution, '', wrong.progress, day);
  assert.equal(pass.correct, true);
  assert.equal(pass.earned, l.xp);
  assert.equal(practiceXP(lessons, pass.progress), l.xp + 5);
  assert.equal(answerActivity(l, l.activity!.solution, '', pass.progress, day).earned, 0);
  assert.equal(activityDone(l, answerActivity(l, [0, 0, 0], '', pass.progress, day).progress), true);
});

test('design path requires a Python prediction and a completed systems activity', () => {
  let p = predict('hello');
  p = predict('computer-parts', p);
  assert.equal(unlocked(lesson('design-needs'), lessons, p), false);
  p = answerActivity(lesson('computer-parts'), [2, 1, 0], '', p, day).progress;
  assert.equal(unlocked(lesson('design-needs'), lessons, p), true);
});

test('reflection has a length requirement, not a claim of semantic grading', () => {
  const l = lesson('design-needs');
  const p = predict(l.id);
  assert.throws(() => answerActivity(l, l.activity!.solution, 'short', p));
  const reflection = 'This is saved for my own later reflection.';
  const result = answerActivity(l, l.activity!.solution, reflection, p, day);
  assert.equal(result.correct, true);
  assert.equal(result.progress.records[l.id].activity?.reflection, reflection);
});

test('reviews become due after a day and wrong attempts do not reset the due date', () => {
  let p = predict('hello');
  assert.equal(reviewDue(lesson('hello'), p, new Date(+day + 86400000 - 1)), false);
  const tomorrow = new Date(+day + 86400000);
  assert.equal(reviewDue(lesson('hello'), p, tomorrow), true);
  p = answerPrediction(lesson('hello'), 1, p, tomorrow).progress;
  assert.equal(reviewDue(lesson('hello'), p, tomorrow), true);
  p = predict('hello', p, tomorrow);
  assert.equal(reviewDue(lesson('hello'), p, tomorrow), false);
});

test('streaks and daily goals survive pruning recent attempts and use local calendar days', () => {
  const yesterday = new Date(2026, 10, 3, 23, 59);
  let p = predict('hello', freshProgress(), yesterday);
  p = predict('hello', p, day);
  for (let i = 0; i < 205; i++) p = answerPrediction(lesson('hello'), 1, p, day).progress;
  assert.equal(p.events.length, 200);
  assert.equal(practiceStreak(p, day), 2);
  assert.deepEqual(p.days[localDay(day)], ['hello']);
  assert.equal(practiceStreak(p, new Date(2026, 10, 7, 12)), 0);
});

test('backup validation preserves drafts and rejects unknown or malformed success records', () => {
  const p = predict('hello');
  p.records['computer-parts'] = {draft: {answers: [2, -1, 0], reflection: ''}};
  assert.deepEqual(validateProgress(JSON.parse(JSON.stringify(p)), lessons), p);
  assert.throws(() => validateProgress({...p, records: {unknown: {}}}, lessons));
  assert.throws(() => validateProgress({...p, records: {hello: {prediction: {answer: 1, at: day.toISOString()}}}}, lessons));
  assert.throws(() => validateProgress({...p, days: {'__proto__': ['unknown'], bad: ['hello']}}, lessons));
  assert.throws(() => validateProgress({...p, records: {'computer-parts': {draft: {answers: [99]}}}}, lessons));
});


test('the mobile recommendation follows the shared curriculum through every path', () => {
  let progress = freshProgress();
  for (const l of lessons) {
    assert.equal(nextLesson(lessons, progress, true)?.id, l.id);
    progress = {...progress, completed: {...progress.completed, [l.id]: {at: day.toISOString(), dueAt: new Date(+day+86400000).toISOString(), xp: l.xp}}};
  }
  assert.equal(nextLesson(lessons, progress, true), undefined);
});
