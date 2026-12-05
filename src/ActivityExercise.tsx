import {useEffect, useRef, useState} from 'react';
import {ArrowLeft, ArrowRight, Check, Lightbulb} from 'lucide-react';
import {api, tz} from './api';
import type {Lesson} from './types';

type Evidence = {answers: number[]; reflection: string};
type ActivityResult = {passed: boolean; feedback: string; xp_earned: number; checks: {name: string; passed: boolean}[]; reflection_graded: false};
function loadDraft(lesson: Lesson): Evidence {
  try {
    const draft = JSON.parse(localStorage.getItem('tinkerbean.activity.' + lesson.id) || 'null');
    if (draft && Array.isArray(draft.answers) && draft.answers.length === lesson.activity!.rows.length && typeof draft.reflection === 'string') return draft;
  } catch { /* A damaged local draft should not prevent opening a lesson. */ }
  return {answers: lesson.activity!.rows.map(() => -1), reflection: ''};
}

export default function ActivityExercise({lesson, prediction, assisted, hint, onHint, onBack, onNext, onComplete, onContext}: {
  lesson: Lesson; prediction: number; assisted: boolean; hint: number; onHint: () => void; onBack: () => void;
  onNext: () => void; onComplete: () => Promise<void>; onContext: (work: string) => void;
}) {
  const [draft, setDraft] = useState(() => loadDraft(lesson));
  const [result, setResult] = useState<ActivityResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const panel = useRef<HTMLDivElement>(null);
  const activity = lesson.activity!;
  useEffect(() => {
    localStorage.setItem('tinkerbean.activity.' + lesson.id, JSON.stringify(draft));
    onContext(JSON.stringify({choices: draft.answers.map((answer, i) => ({part: activity.rows[i], answer: activity.choices[answer] || 'Not chosen yet'})), reflection: draft.reflection}));
  }, [draft, lesson.id, activity, onContext]);
  useEffect(() => { panel.current?.scrollIntoView({behavior: 'smooth', block: 'nearest'}); }, [result]);
  async function check() {
    setBusy(true); setError(''); setResult(null);
    try {
      const value = await api<ActivityResult>('/activities/' + lesson.id + '/submit', {...draft, prediction, assisted, tz});
      setResult(value);
      if (value.passed) await onComplete();
    } catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }
  return <div className="activity-exercise"><p className="task">{lesson.task}</p><div className="activity-matches">{activity.rows.map((row, i) => <label className="match-row" key={row}><span><b>{i + 1}</b>{row}</span><select value={draft.answers[i]} aria-label={row} onChange={e => { const answers = [...draft.answers]; answers[i] = Number(e.target.value); setDraft({...draft, answers}); setResult(null); }}><option value={-1}>Choose a match…</option>{activity.choices.map((choice, value) => <option value={value} key={choice}>{choice}</option>)}</select></label>)}</div>
    {activity.reflection && <label className="reflection-label">Your reasoning<textarea value={draft.reflection} maxLength={3000} placeholder="In my own words…" onChange={e => { setDraft({...draft, reflection: e.target.value}); setResult(null); }}/><small>Saved for your own review. Bean can discuss it with you; it is not automatically scored.</small></label>}
    <button className="text-button" onClick={onHint}><Lightbulb size={16}/> A little hint {hint ? `(${hint}/${lesson.hints.length})` : ''}</button>
    {hint > 0 && <div className="hint-card"><Lightbulb size={18}/><div>{lesson.hints.slice(0, hint).map(h => <p key={h}>{h}</p>)}</div></div>}
    {result && <div className={'activity-feedback ' + (result.passed ? 'passed' : '')} ref={panel}><h3>{result.passed ? 'The pieces fit.' : 'Let’s look again.'}{result.xp_earned > 0 && <span>+{result.xp_earned} XP</span>}</h3><ul>{result.checks.map(c => <li key={c.name}><span>{c.passed ? '✓' : '○'}</span>{c.name}</li>)}</ul><p>{result.feedback}</p>{activity.reflection && result.passed && <small>Your explanation is saved. Compare it with the reference above; passing the matches does not verify the reasoning.</small>}</div>}
    {error && <div className="notice error" role="alert">{error}</div>}
    <div className="lesson-actions"><button className="button subtle" onClick={onBack}><ArrowLeft size={16}/> Back</button>{result?.passed ? <button className="button primary" onClick={onNext}>Keep growing <ArrowRight size={16}/></button> : <button className="button primary" disabled={busy || draft.answers.some(a => a < 0) || (activity.reflection && draft.reflection.trim().length < 20)} onClick={check}>{busy ? 'Checking the pieces…' : 'Check my activity'}<Check size={17}/></button>}</div>
  </div>;
}
