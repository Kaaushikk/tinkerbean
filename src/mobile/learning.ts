import type {Lesson} from '../types.ts';

export type MobileLesson = Omit<Lesson, 'completed' | 'unlocked' | 'assisted' | 'due' | 'review_count' | 'activity'> & {
  prediction_answer: number;
  activity?: {rows: string[]; choices: string[]; solution: number[]; feedback: string; reflection: boolean};
};
export type LessonRecord = {
  prediction?: {answer: number; at: string};
  activity?: {answers: number[]; reflection: string; at: string};
  draft?: {choice?: number; answers?: number[]; reflection?: string; code?: string; stdin?: string};
};
export type PracticeEvent = {lessonId: string; kind: 'prediction' | 'activity'; passed: boolean; at: string; day: string};
export type SyncedCompletion = {at: string; dueAt: string; xp: number};
export type PocketProgress = {version: 1; name: string; goal: number; records: Record<string, LessonRecord>; events: PracticeEvent[]; days: Record<string, string[]>; completed?: Record<string, SyncedCompletion>};
export const freshProgress = (): PocketProgress => ({version: 1, name: '', goal: 1, records: {}, events: [], days: {}});

export function predictionDone(lesson: MobileLesson, progress: PocketProgress) {
  return progress.records[lesson.id]?.prediction?.answer === lesson.prediction_answer;
}
export function activityDone(lesson: MobileLesson, progress: PocketProgress) {
  if (lesson.kind === 'activity' && progress.completed?.[lesson.id]) return true;
  const value = progress.records[lesson.id]?.activity;
  return Boolean(lesson.activity && value && value.answers.length === lesson.activity.solution.length &&
    value.answers.every((answer, i) => answer === lesson.activity!.solution[i]) &&
    (!lesson.activity.reflection || value.reflection.trim().length >= 20));
}
export function practiced(lesson: MobileLesson, progress: PocketProgress) {
  return lesson.kind === 'code' ? predictionDone(lesson, progress) || Boolean(progress.completed?.[lesson.id]) : activityDone(lesson, progress);
}
export function unlocked(lesson: MobileLesson, lessons: MobileLesson[], progress: PocketProgress) {
  return lesson.prerequisites.every(id => {
    const prerequisite = lessons.find(l => l.id === id);
    return prerequisite && practiced(prerequisite, progress);
  });
}
export function practiceXP(lessons: MobileLesson[], progress: PocketProgress) {
  return lessons.reduce((sum, lesson) => {
    const completionXP = progress.completed?.[lesson.id]?.xp ?? (activityDone(lesson, progress) ? lesson.xp : 0);
    return sum + (predictionDone(lesson, progress) ? 5 : 0) + completionXP;
  }, 0);
}
export function localDay(date = new Date()) {
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
}
function withEvent(progress: PocketProgress, event: PracticeEvent) {
  const days = event.passed ? {...progress.days, [event.day]: [...new Set([...(progress.days[event.day] || []), event.lessonId])]} : progress.days;
  return {...progress, days, events: [...progress.events, event].slice(-200)};
}
export function answerPrediction(lesson: MobileLesson, answer: number, progress: PocketProgress, date = new Date()) {
  if (!Number.isInteger(answer) || answer < 0 || answer >= lesson.options.length) throw new Error('Choose an answer first.');
  const correct = answer === lesson.prediction_answer;
  const before = predictionDone(lesson, progress);
  const record = {...progress.records[lesson.id], draft: {...progress.records[lesson.id]?.draft, choice: answer}};
  if (correct) record.prediction = {answer, at: date.toISOString()};
  const updated = withEvent({...progress, records: {...progress.records, [lesson.id]: record}},
    {lessonId: lesson.id, kind: 'prediction', passed: correct, at: date.toISOString(), day: localDay(date)});
  return {progress: updated, correct, earned: correct && !before ? 5 : 0};
}
export function answerActivity(lesson: MobileLesson, answers: number[], reflection: string, progress: PocketProgress, date = new Date()) {
  const activity = lesson.activity;
  if (!activity || !predictionDone(lesson, progress)) throw new Error('Try the prediction first.');
  if (answers.length !== activity.rows.length || answers.some(a => !Number.isInteger(a) || a < 0 || a >= activity.choices.length)) throw new Error('Choose a match for every part.');
  if (activity.reflection && reflection.trim().length < 20) throw new Error('Write a short sentence in your own words (at least 20 characters).');
  if (reflection.length > 3000) throw new Error('Keep your explanation under 3,000 characters.');
  const correct = answers.every((answer, i) => answer === activity.solution[i]);
  const before = activityDone(lesson, progress);
  const record = {...progress.records[lesson.id], draft: {...progress.records[lesson.id]?.draft, answers: [...answers], reflection}};
  if (correct) record.activity = {answers: [...answers], reflection: reflection.trim(), at: date.toISOString()};
  return {progress: withEvent({...progress, records: {...progress.records, [lesson.id]: record}},
    {lessonId: lesson.id, kind: 'activity', passed: correct, at: date.toISOString(), day: localDay(date)}),
    correct, earned: correct && !before ? lesson.xp : 0,
    checks: activity.rows.map((name, i) => ({name, correct: answers[i] === activity.solution[i]}))};
}
export function reviewDue(lesson: MobileLesson, progress: PocketProgress, date = new Date()) {
  const record = progress.records[lesson.id];
  const at = lesson.kind === 'activity' ? record?.activity?.at : record?.prediction?.at;
  const completed = progress.completed?.[lesson.id];
  if (completed && (!at || Date.parse(completed.at) >= Date.parse(at))) return date.getTime() >= Date.parse(completed.dueAt);
  return Boolean(practiced(lesson, progress) && at && date.getTime() - Date.parse(at) >= 24 * 60 * 60 * 1000);
}
export function nextLesson(lessons: MobileLesson[], progress: PocketProgress, paired = false) {
  const order = ['hello', 'computer-parts', 'variables', 'program-process', 'design-needs', ...lessons.filter(l => l.path === 'coding').map(l => l.id), 'design-roles'];
  return order.map(id => lessons.find(l => l.id === id)).find(lesson => {
    if (!lesson) return false;
    if (paired && lesson.kind === 'code') {
      return !progress.completed?.[lesson.id] && lesson.prerequisites.every(id => Boolean(progress.completed?.[id]));
    }
    return !practiced(lesson, progress) && unlocked(lesson, lessons, progress);
  });
}
export function practiceStreak(progress: PocketProgress, today = new Date()) {
  const days = new Set(Object.keys(progress.days).filter(day => progress.days[day].length));
  const cursor = new Date(today.getFullYear(), today.getMonth(), today.getDate(), 12);
  if (!days.has(localDay(cursor))) cursor.setDate(cursor.getDate() - 1);
  let count = 0;
  while (days.has(localDay(cursor))) { count++; cursor.setDate(cursor.getDate() - 1); }
  return count;
}

export function validateProgress(value: unknown, lessons: MobileLesson[]): PocketProgress {
  const validDate = (v: unknown) => typeof v === 'string' && v.length < 40 && Number.isFinite(Date.parse(v));
  if (!value || typeof value !== 'object') throw new Error('That is not a Tinkerbean pocket backup.');
  const data = value as PocketProgress;
  if (data.version !== 1 || typeof data.name !== 'string' || data.name.length > 30 || ![1, 2, 3].includes(data.goal) ||
      !data.records || typeof data.records !== 'object' || Array.isArray(data.records) || !Array.isArray(data.events) || data.events.length > 200) throw new Error('The saved progress format is not supported.');
  const records: Record<string, LessonRecord> = {};
  for (const [id, source] of Object.entries(data.records)) {
    const lesson = lessons.find(l => l.id === id);
    if (!lesson || !source || typeof source !== 'object') throw new Error('The backup contains an unknown lesson.');
    const record: LessonRecord = {};
    if (source.prediction) {
      if (source.prediction.answer !== lesson.prediction_answer || !validDate(source.prediction.at)) throw new Error('A prediction record is invalid.');
      record.prediction = {answer: source.prediction.answer, at: source.prediction.at};
    }
    if (source.activity) {
      const a = source.activity;
      if (!lesson.activity || !Array.isArray(a.answers) || a.answers.length !== lesson.activity.rows.length || a.answers.some((answer, i) => answer !== lesson.activity!.solution[i]) ||
          typeof a.reflection !== 'string' || a.reflection.length > 3000 || (lesson.activity.reflection && a.reflection.trim().length < 20) || !validDate(a.at) || !record.prediction) throw new Error('An activity record is invalid.');
      record.activity = {answers: [...a.answers], reflection: a.reflection, at: a.at};
    }
    if (source.draft) {
      const d = source.draft;
      if (d.choice !== undefined && (!Number.isInteger(d.choice) || d.choice < 0 || d.choice >= lesson.options.length)) throw new Error('A saved answer is invalid.');
      if (d.reflection !== undefined && (typeof d.reflection !== 'string' || d.reflection.length > 3000)) throw new Error('A saved explanation is invalid.');
      if (d.answers !== undefined && (!lesson.activity || !Array.isArray(d.answers) || d.answers.length !== lesson.activity.rows.length || d.answers.some(a => !Number.isInteger(a) || a < -1 || a >= lesson.activity!.choices.length))) throw new Error('A saved arrangement is invalid.');
      record.draft = {...(d.choice !== undefined ? {choice: d.choice} : {}), ...(d.answers ? {answers: [...d.answers]} : {}), ...(d.reflection !== undefined ? {reflection: d.reflection} : {})};
      if (d.code !== undefined) {
        if (lesson.kind !== 'code' || typeof d.code !== 'string' || d.code.length > 12000) throw new Error('A Python draft is invalid.');
        record.draft.code = d.code;
      }
      if (d.stdin !== undefined) {
        if (lesson.kind !== 'code' || typeof d.stdin !== 'string' || d.stdin.length > 2000) throw new Error('Saved program input is invalid.');
        record.draft.stdin = d.stdin;
      }
    }
    records[id] = record;
  }
  const events: PracticeEvent[] = data.events.map(e => {
    if (!e || !lessons.some(l => l.id === e.lessonId) || !['prediction', 'activity'].includes(e.kind) || typeof e.passed !== 'boolean' || !validDate(e.at) || typeof e.day !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(e.day)) throw new Error('A practice-history record is invalid.');
    return {lessonId: e.lessonId, kind: e.kind, passed: e.passed, at: e.at, day: e.day};
  });
  const days: Record<string, string[]> = {};
  if (data.days !== undefined) {
    if (!data.days || typeof data.days !== 'object' || Array.isArray(data.days) || Object.keys(data.days).length > 36500) throw new Error('The daily practice history is invalid.');
    for (const [day, ids] of Object.entries(data.days)) {
      if (!/^\d{4}-\d{2}-\d{2}$/.test(day) || !Number.isFinite(Date.parse(day)) || !Array.isArray(ids) || ids.length > lessons.length || ids.some(id => !lessons.some(l => l.id === id))) throw new Error('A daily practice record is invalid.');
      days[day] = [...new Set(ids)];
    }
  } else {
    // Preserve backups from the first pocket build before daily summaries existed.
    for (const e of events.filter(e => e.passed)) days[e.day] = [...new Set([...(days[e.day] || []), e.lessonId])];
  }
  const completed: Record<string, SyncedCompletion> = {};
  if (data.completed !== undefined) {
    if (!data.completed || typeof data.completed !== 'object' || Array.isArray(data.completed)) throw new Error('The synced completions are invalid.');
    for (const [id, result] of Object.entries(data.completed)) {
      if (!lessons.some(l => l.id === id) || !result || !validDate(result.at) || !validDate(result.dueAt) ||
          !Number.isSafeInteger(result.xp) || result.xp < 0 || result.xp > 10000) throw new Error('A synced completion is invalid.');
      completed[id] = {at: result.at, dueAt: result.dueAt, xp: result.xp};
    }
  }
  return {version: 1, name: data.name, goal: data.goal, records, events, days, ...(data.completed ? {completed} : {})};
}
