import {useState} from 'react';
import {ArrowLeft, ArrowRight, Check, Lightbulb, X} from 'lucide-react';
import {Bean} from '../Bean';
import VisualWalkthrough from '../VisualWalkthrough';
import {answerActivity, answerPrediction, predictionDone} from './learning';
import type {MobileLesson, PocketProgress} from './learning';
import type {Result} from '../types';
import type {PocketCodeRequest} from './pocketSync';
import PocketCodeEditor from './PocketCodeEditor';

export default function PocketLesson({lesson, progress, paired, onRun, onVisualQuestion, onCodeDraft, onPair, onSave, onClose, onNext}: {
  lesson: MobileLesson; progress: PocketProgress; onSave: (value: PocketProgress) => Promise<void>; onClose: () => void; onNext: () => void;
  onVisualQuestion: (lessonId: string, question: string) => Promise<string[]>;
  paired: boolean; onRun: (request: PocketCodeRequest) => Promise<Result>;
  onCodeDraft: (code: string, stdin: string) => Promise<void>; onPair: () => void;
}) {
  const record = progress.records[lesson.id];
  const [stage, setStage] = useState<'learn' | 'predict' | 'try'>('learn');
  const [choice, setChoice] = useState<number | null>(record?.draft?.choice ?? null);
  const [prediction, setPrediction] = useState<{correct: boolean; earned: number} | null>(null);
  const [answers, setAnswers] = useState(record?.draft?.answers || lesson.activity?.rows.map(() => -1) || []);
  const [reflection, setReflection] = useState(record?.draft?.reflection || '');
  const [result, setResult] = useState<ReturnType<typeof answerActivity> | null>(null);
  const [hints, setHints] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  function changeStage(next: typeof stage) { setStage(next); window.scrollTo({top: 0, behavior: 'smooth'}); }
  async function predict() {
    if (choice === null) return;
    setBusy(true); setError('');
    try { const value = answerPrediction(lesson, choice, progress); await onSave(value.progress); setPrediction(value); }
    catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }
  async function check() {
    setBusy(true); setError('');
    try { const value = answerActivity(lesson, answers, reflection, progress); await onSave(value.progress); setResult(value); }
    catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }
  function saveDraft(newAnswers: number[], newReflection: string) {
    setAnswers(newAnswers); setReflection(newReflection); setResult(null);
    const old = progress.records[lesson.id] || {};
    void onSave({...progress, records: {...progress.records, [lesson.id]: {...old, draft: {...old.draft, answers: newAnswers, reflection: newReflection}}}}).catch(e => setError(e.message));
  }
  return <div className="pocket-lesson"><header className="pocket-lesson-header"><button className="p-icon" onClick={onClose} aria-label="Close lesson"><X size={22}/></button><div className="p-steps">{['learn', 'predict', 'try'].map((step, i) => <span className={stage === step ? 'active' : ''} key={step}><b>{i + 1}</b>{['Learn', 'Predict', lesson.kind === 'code' ? 'Code' : 'Try'][i]}</span>)}</div><span className="p-offline-dot" title="Read and practice offline"/></header>
    <main className="p-lesson-main"><span className="p-eyebrow">{lesson.path === 'coding' ? 'CODING' : lesson.path === 'systems' ? 'COMPUTER SYSTEMS' : lesson.path === 'ai' ? 'AI / ML & DATA' : 'SYSTEM DESIGN'}</span><h1>{lesson.title}</h1><p className="p-subtitle">{lesson.subtitle}</p><VisualWalkthrough lesson={lesson} onAsk={question => onVisualQuestion(lesson.id, question)}/>
      {stage === 'learn' && <><p className="p-explanation">{lesson.explanation}</p><div className={'p-example ' + (lesson.kind === 'activity' ? 'p-concept-example' : '')}><span>{lesson.kind === 'code' ? 'A little Python example' : 'Connect the ideas'}</span><pre>{lesson.example}</pre></div><div className="p-bean-note"><Bean pose="read"/><p>Take your time. Let’s figure out what this means, one little piece at a time.</p></div><button className="p-button primary full" onClick={() => changeStage('predict')}>Try a prediction <ArrowRight size={18}/></button>{lesson.kind === 'code' && predictionDone(lesson, progress) && <button className="p-button secondary full" onClick={() => changeStage('try')}>Continue to editor</button>}</>}
      {stage === 'predict' && <><div className={'p-example ' + (lesson.kind === 'activity' ? 'p-concept-example' : '')}><span>Follow the example</span><pre>{lesson.example}</pre></div><h2 className="p-question">{lesson.prediction}</h2><div className="p-choices">{lesson.options.map((option, i) => <button className={choice === i ? 'selected' : ''} key={option} onClick={() => { setChoice(i); setPrediction(null); }}><b>{String.fromCharCode(65 + i)}</b><span>{option}</span>{choice === i && <Check size={18}/>}</button>)}</div>{prediction && <div className={'p-feedback ' + (prediction.correct ? 'good' : '')} role="status"><h3>{prediction.correct ? 'A little idea, understood.' : 'Let’s have another look.'}</h3><p>{prediction.correct ? `Nice prediction.${prediction.earned ? ` +${prediction.earned} practice XP.` : ' You’ve practiced this before, so no extra XP this time.'}` : 'Trace the example one line at a time, then try another answer. There’s no limit on retries.'}</p></div>}<div className="p-actions"><button className="p-text-button" onClick={() => changeStage('learn')}><ArrowLeft size={17}/> Read again</button>{prediction?.correct ? <button className="p-button primary" onClick={() => changeStage('try')}>{lesson.kind === 'code' ? 'Write Python' : 'Try the activity'}<ArrowRight size={17}/></button> : <button className="p-button primary" disabled={choice === null || busy} onClick={predict}>{busy ? 'Saving…' : 'Check prediction'}</button>}</div></>}
      {stage === 'try' && (lesson.kind === 'code' ? <PocketCodeEditor
        lesson={lesson} code={record?.draft?.code ?? lesson.starter} stdin={record?.draft?.stdin ?? lesson.sample_input ?? ''}
        paired={paired} verified={Boolean(progress.completed?.[lesson.id])}
        onDraft={(code, stdin) => {void onCodeDraft(code, stdin).catch(e => setError(e.message));}}
        onRun={check => onRun({lesson: lesson.id, code: record?.draft?.code ?? lesson.starter,
          stdin: record?.draft?.stdin ?? lesson.sample_input ?? '', prediction: record?.prediction?.answer ?? -1, assisted: hints > 0, check})}
        onPair={onPair} onBack={() => changeStage('predict')} onNext={onNext}/> : <><p className="p-task">{lesson.task}</p><div className="p-matches">{lesson.activity!.rows.map((row, i) => <label key={row}><span><b>{i + 1}</b>{row}</span><select aria-label={row} value={answers[i]} onChange={e => { const value = [...answers]; value[i] = Number(e.target.value); saveDraft(value, reflection); }}><option value={-1}>Choose a match…</option>{lesson.activity!.choices.map((option, value) => <option value={value} key={option}>{option}</option>)}</select></label>)}</div>{lesson.activity!.reflection && <label className="p-reflection">Your reasoning<textarea value={reflection} maxLength={3000} placeholder="In my own words…" onChange={e => saveDraft(answers, e.target.value)}/><small>Write a sentence (at least 20 characters). Saved for reflection, not automatically scored.</small></label>}{result && <div className={'p-feedback ' + (result.correct ? 'good' : '')} role="status"><h3>{result.correct ? 'The pieces fit.' : 'A few pieces need another look.'}</h3>{result.earned > 0 && <span className="p-xp-tag">+{result.earned} practice XP</span>}<ul>{result.checks.map(c => <li key={c.name}><span>{c.correct ? '✓' : '○'}</span>{c.name}</li>)}</ul><p>{result.correct ? lesson.activity!.feedback : 'Revisit the example or ask for a built-in hint, then try a different arrangement.'}</p>{lesson.activity!.reflection && result.correct && <small>Your explanation is saved. Compare it with the reference above; the matches do not verify your reasoning.</small>}</div>}<div className="p-actions"><button className="p-text-button" onClick={() => changeStage('predict')}><ArrowLeft size={17}/> Back</button>{result?.correct ? <button className="p-button primary" onClick={onNext}>Keep growing <ArrowRight size={17}/></button> : <button className="p-button primary" disabled={busy || answers.some(a => a < 0) || (lesson.activity!.reflection && reflection.trim().length < 20) || !predictionDone(lesson, progress)} onClick={check}>{busy ? 'Saving…' : 'Check my activity'}</button>}</div></>)}
      <button className="p-hint-button" onClick={() => setHints(Math.min(lesson.hints.length, hints + 1))}><Lightbulb size={18}/> A little hint {hints ? `(${hints}/${lesson.hints.length})` : ''}</button>{hints > 0 && <div className="p-hints">{lesson.hints.slice(0, hints).map(h => <p key={h}>{h}</p>)}</div>}
      {error && <div className="p-error" role="alert">{error}</div>}
      <p className="p-lesson-footnote">No hearts. No hurry. You’re welcome to try again.</p>
    </main>
  </div>;
}
