import {lazy, Suspense, useEffect, useRef, useState} from 'react';
import {ArrowLeft, ArrowRight, Check, ChevronRight, Lightbulb, Play, Send, Sparkles, Terminal, X} from 'lucide-react';
import {api, tz} from './api';
import {Bean} from './Bean';
import VisualWalkthrough from './VisualWalkthrough';
import ActivityExercise from './ActivityExercise';
import type {Auth, Lesson, Result} from './types';

const CodeEditor = lazy(() => import('./Editor'));
type Message = {role: 'user' | 'assistant'; content: string};

export default function LessonView({lesson, auth, onClose, onComplete, onNext, onSettings}: {
  lesson: Lesson; auth: Auth; onClose: () => void; onComplete: () => Promise<void>; onNext: () => void; onSettings: () => void;
}) {
  const [stage, setStage] = useState<'learn' | 'predict' | 'code'>('learn');
  const [choice, setChoice] = useState<number | null>(null);
  const [prediction, setPrediction] = useState<{correct: boolean; feedback: string} | null>(null);
  const [code, setCode] = useState(() => localStorage.getItem('tinkerbean.draft.' + lesson.id) || lesson.starter);
  const [stdin, setStdin] = useState(lesson.sample_input);
  const [result, setResult] = useState<Result | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [hint, setHint] = useState(0);
  const [tutorOpen, setTutorOpen] = useState(false);
  const [question, setQuestion] = useState('');
  const [messages, setMessages] = useState<Message[]>([]);
  const [thinking, setThinking] = useState(false);
  const [models, setModels] = useState<{id: string; name: string}[]>([]);
  const [model, setModel] = useState('');
  const [runtime, setRuntime] = useState<{ready: boolean; message: string} | null>(null);
  const abort = useRef<AbortController | null>(null);
  const dialog = useRef<HTMLDivElement>(null);
  const end = useRef<HTMLDivElement>(null);
  const resultPanel = useRef<HTMLDivElement>(null);
  useEffect(() => { resultPanel.current?.scrollIntoView({behavior: 'smooth', block: 'nearest'}); }, [result]);
  useEffect(() => { localStorage.setItem('tinkerbean.draft.' + lesson.id, code); }, [code, lesson.id]);
  useEffect(() => { if (stage === 'code' && lesson.kind === 'code') api<{ready: boolean; message: string}>('/runtime?lesson_id=' + encodeURIComponent(lesson.id)).then(setRuntime).catch(() => {}); }, [stage, lesson.kind]);
  useEffect(() => {
    if (tutorOpen && auth.connected) api<{models: {id: string; name: string}[]}>('/auth/models').then(r => {
      setModels(r.models); setModel(r.models[0]?.id || '');
      if (!r.models.length) setError('ChatGPT did not offer an available model. Try reconnecting in Settings.');
    }).catch(e => setError(e.message));
  }, [tutorOpen, auth.connected]);
  useEffect(() => { end.current?.scrollIntoView({behavior: 'smooth', block: 'nearest'}); }, [messages, thinking]);
  useEffect(() => {
    const previousFocus = document.activeElement as HTMLElement;
    dialog.current?.focus();
    const listener = (event: KeyboardEvent) => {
      if (event.key === 'Escape') { if (tutorOpen) setTutorOpen(false); else onClose(); }
      if (event.key === 'Tab') {
        const focusable = dialog.current?.querySelectorAll<HTMLElement>('button:not(:disabled), input, textarea, select, a[href], [tabindex="0"]');
        if (!focusable?.length) return;
        const first = focusable[0], last = focusable[focusable.length - 1];
        if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
        if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
      }
    };
    document.addEventListener('keydown', listener);
    return () => { document.removeEventListener('keydown', listener); previousFocus?.focus(); };
  }, [onClose, tutorOpen]);
  useEffect(() => () => abort.current?.abort(), []);

  async function checkPrediction() {
    if (choice === null) return;
    setBusy(true); setError('');
    try { setPrediction(await api('/lessons/' + lesson.id + '/predict', {answer: choice})); }
    catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }
  async function execute(submit: boolean) {
    setBusy(true); setError(''); setResult(null);
    try {
      const value = await api<Result>(submit ? '/lessons/' + lesson.id + '/submit' : '/run', {
        code, stdin, lesson_id: lesson.id, prediction: choice, assisted: hint > 0 || messages.length > 0, tz,
      });
      setResult(value);
      if (value.passed) await onComplete();
    } catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }
  async function ask(event: React.FormEvent) {
    event.preventDefault();
    if (!question.trim() || thinking || !model) return;
    const text = question.trim();
    setQuestion(''); setThinking(true); setError('');
    const history = messages.slice(-6);
    setMessages([...messages, {role: 'user', content: text}, {role: 'assistant', content: ''}]);
    abort.current = new AbortController();
    try {
      const response = await fetch('/api/tutor', {method: 'POST', headers: {'Content-Type': 'application/json', 'X-Tinkerbean': '1'},
        signal: abort.current.signal, body: JSON.stringify({lesson_id: lesson.id, code, question: text, model, history})});
      if (!response.ok) { const data = await response.json(); throw new Error(data.detail || 'Bean couldn’t connect.'); }
      const reader = response.body!.getReader(), decoder = new TextDecoder();
      let buffer = '';
      while (true) {
        const {value, done} = await reader.read();
        buffer += decoder.decode(value, {stream: !done});
        const lines = buffer.split('\n'); buffer = lines.pop() || '';
        for (const line of lines) {
          if (!line.trim()) continue;
          const part = JSON.parse(line);
          if (part.error) throw new Error(part.error);
          if (part.delta) setMessages(current => [...current.slice(0, -1), {role: 'assistant', content: current.at(-1)!.content + part.delta}]);
        }
        if (done) break;
      }
    } catch (e) { if ((e as Error).name !== 'AbortError') setError((e as Error).message); }
    finally { setThinking(false); }
  }

  return <div className="lesson-overlay"><div className={'lesson-dialog ' + (tutorOpen ? 'with-tutor' : '')} role="dialog" aria-modal="true" aria-labelledby="lesson-title" tabIndex={-1} ref={dialog}>
    <div className="lesson-main"><header className="lesson-top"><button className="icon-button" onClick={onClose} aria-label="Close lesson"><X size={21}/></button>
      <div className="lesson-steps">{['learn', 'predict', 'code'].map((s, i) => <span key={s} className={s === stage ? 'active' : ''}><b>{i + 1}</b>{['Learn', 'Predict', lesson.kind === 'code' ? 'Make' : 'Try'][i]}</span>)}</div>
      <span className="xp-pill"><Sparkles size={14}/>{lesson.xp} XP</span></header>
      <div className="lesson-body"><div className="eyebrow">{lesson.chapter_name.toUpperCase()} · {lesson.concept}</div><h1 id="lesson-title">{lesson.title}</h1><p className="lesson-subtitle">{lesson.subtitle}</p><VisualWalkthrough lesson={lesson} onAsk={async question => (await api<{frames: string[]}>('/visual-tutor', {lesson_id: lesson.id, question})).frames}/>
      {stage === 'learn' && <div className="learn-stage"><p className="explanation">{lesson.explanation}</p><div className={'code-example ' + (lesson.kind === 'activity' ? 'concept-example' : '')}><div><span className="code-dot"/> A little example <span>{lesson.kind === 'code' ? 'Python' : 'Connect the ideas'}</span></div><pre>{lesson.example}</pre></div>
        <div className="bean-note"><Bean pose="read"/><p>Take your time. Read it once, then imagine what the computer will do.</p></div>
        <button className="button primary" onClick={() => setStage('predict')}>Let’s try a prediction <ArrowRight size={17}/></button></div>}
      {stage === 'predict' && <div className="predict-stage"><div className={'code-example ' + (lesson.kind === 'activity' ? 'concept-example' : '')}><div><span className="code-dot"/> {lesson.kind === 'code' ? 'Read the code' : 'Follow the example'}</div><pre>{lesson.example}</pre></div><h2>{lesson.prediction}</h2>
        <div className="choices">{lesson.options.map((option, i) => <button key={option} className={'choice ' + (choice === i ? 'selected' : '')} onClick={() => { setChoice(i); setPrediction(null); }}><span>{String.fromCharCode(65 + i)}</span>{option}{choice === i && <Check size={18}/>}</button>)}</div>
        {prediction && <div className={'notice ' + (prediction.correct ? 'success' : '')}>{prediction.feedback}</div>}
        <div className="lesson-actions"><button className="button subtle" onClick={() => setStage('learn')}><ArrowLeft size={16}/> Read again</button>
          {prediction?.correct ? <button className="button primary" onClick={() => setStage('code')}>{lesson.kind === 'code' ? 'Make it yourself' : 'Try the activity'} <ArrowRight size={16}/></button> : <button className="button primary" disabled={choice === null || busy} onClick={checkPrediction}>{busy ? 'Checking…' : 'Check my prediction'}</button>}</div></div>}
      {stage === 'code' && lesson.kind === 'activity' && <ActivityExercise lesson={lesson} prediction={choice!} assisted={hint > 0 || messages.length > 0} hint={hint} onHint={() => setHint(Math.min(lesson.hints.length, hint + 1))} onBack={() => setStage('predict')} onNext={onNext} onComplete={onComplete} onContext={setCode}/>}
      {stage === 'code' && lesson.kind === 'code' && <div className="make-stage"><p className="task">{lesson.task}</p><div className="editor-card"><div className="editor-top"><span><span className="code-dot"/> garden.py</span><span>Python</span></div>
        <Suspense fallback={<div className="editor-loading">Opening your workspace…</div>}><CodeEditor value={code} onChange={value => { setCode(value); if (result?.passed) setResult(null); }}/></Suspense></div>
        {lesson.sample_input && <label className="stdin-label">Program input <small>One answer per line</small><textarea aria-label="Program input" value={stdin} onChange={e => setStdin(e.target.value)}/></label>}
        <div className="run-toolbar"><button className="button secondary small" disabled={busy || !code.trim()} onClick={() => execute(false)}><Play size={15}/>{busy ? 'Running…' : 'Run code'}</button>
          <button className="text-button" onClick={() => setHint(Math.min(lesson.hints.length, hint + 1))}><Lightbulb size={16}/> A little hint {hint > 0 ? `(${hint}/${lesson.hints.length})` : ''}</button></div>
        {hint > 0 && <div className="hint-card"><Lightbulb size={18}/><div>{lesson.hints.slice(0, hint).map((h, i) => <p key={h}><b>{i + 1}.</b> {h}</p>)}</div></div>}
        {runtime && !runtime.ready && <div className="notice">{runtime.message}</div>}
        {result && <div ref={resultPanel} className={'result-card ' + (result.passed ? 'passed' : '')}><div className="console-title"><Terminal size={15}/> {result.passed ? 'You did it!' : 'Your output'}{Boolean(result.xp_earned) && <span>+{result.xp_earned} XP</span>}</div>
          <pre>{result.stdout || '(no output yet)'}</pre>{result.stderr && <pre className="error-output">{result.stderr}</pre>}
          {result.feedback && <p>{result.feedback}</p>}{result.checks?.map(check => <details key={check.name}><summary><span className={check.passed ? 'check-pass' : 'check-fail'}>{check.passed ? '✓' : '○'}</span>{check.name}</summary><div className="check-detail">{check.input && <p>Input: <code>{check.input.trim()}</code></p>}<p>Expected: <code>{check.expected}</code></p><p>Your output: <code>{check.actual || '(empty)'}</code></p></div></details>)}</div>}
        <div className="lesson-actions"><button className="button subtle" onClick={() => setStage('predict')}><ArrowLeft size={16}/> Back</button>
          {result?.passed ? <button className="button primary" onClick={onNext}>{'Keep growing'}<ArrowRight size={16}/></button> : <button className="button primary" disabled={busy || !code.trim()} onClick={() => execute(true)}>{busy ? 'Checking your program…' : 'Check my program'}<Check size={17}/></button>}</div>
      </div>}
      {error && <div className="notice error" role="alert">{error}</div>}
      </div><footer className="lesson-footer"><span>No rush. No hearts. Every attempt is welcome.</span><button className="text-button" onClick={() => setTutorOpen(!tutorOpen)}><Sparkles size={15}/> Ask Bean <ChevronRight size={15}/></button></footer></div>
      {tutorOpen && <aside className="tutor-panel"><header><div className="tutor-avatar"><Bean/></div><div><h3>A little help from Bean</h3><small>Your learning companion</small></div><button className="icon-button" onClick={() => setTutorOpen(false)} aria-label="Close Bean"><X size={18}/></button></header>
        {!auth.connected ? <div className="tutor-empty"><Bean pose="read"/><h3>Let’s connect first.</h3><p>Connect your ChatGPT plan to ask Bean questions about this lesson. Your built-in hints work anytime.</p><button className="button primary" onClick={onSettings}>Open connection settings</button></div> : <><label className="model-label">ChatGPT model<select aria-label="ChatGPT model" value={model} onChange={e => setModel(e.target.value)}>{models.map(m => <option key={m.id} value={m.id}>{m.name}</option>)}</select></label>
          <div className="tutor-messages" aria-live="polite">{messages.length === 0 && <div className="tutor-welcome"><p>Stuck on a tiny thing? That’s what I’m here for.</p>{['Explain this in simpler words', 'Help me find my mistake', 'Give me a small clue'].map(q => <button key={q} onClick={() => setQuestion(q)}>{q}<ArrowRight size={14}/></button>)}</div>}{messages.map((m, i) => <div className={'message ' + m.role} key={i}><small>{m.role === 'user' ? 'You' : 'Bean'}</small><p>{m.content || (thinking ? 'Thinking it through…' : '')}</p></div>)}<div ref={end}/></div>
          <form onSubmit={ask} className="tutor-form"><textarea aria-label="Ask Bean a question" placeholder="Ask a little question…" value={question} maxLength={2000} onChange={e => setQuestion(e.target.value)}/><button className="icon-button" disabled={thinking || !model || !question.trim()} aria-label="Send question"><Send size={18}/></button></form><small className="tutor-footnote">Uses your ChatGPT plan allowance. Bean can make mistakes.</small></>}
      </aside>}
  </div></div>;
}
