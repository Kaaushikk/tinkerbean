import {useRef, useState} from 'react';
import {ArrowLeft, ArrowRight, Check, Play} from 'lucide-react';
import type {Result} from '../types';
import type {MobileLesson} from './learning';

type Props = {
  lesson: MobileLesson;
  code: string;
  stdin: string;
  paired: boolean;
  verified: boolean;
  onDraft: (code: string, stdin: string) => void;
  onRun: (check: boolean) => Promise<Result>;
  onPair: () => void;
  onBack: () => void;
  onNext: () => void;
};

export default function PocketCodeEditor({lesson, code, stdin, paired, verified, onDraft, onRun, onPair, onBack, onNext}: Props) {
  const editor = useRef<HTMLTextAreaElement>(null);
  const [busy, setBusy] = useState<'run' | 'check' | null>(null);
  const [result, setResult] = useState<Result | null>(null);
  const [error, setError] = useState('');

  function edit(nextCode: string, nextInput = stdin) {
    onDraft(nextCode, nextInput);
    setResult(null);
    setError('');
  }
  function indent() {
    const field = editor.current;
    if (!field) return;
    const start = field.selectionStart;
    const value = code.slice(0, start) + '    ' + code.slice(field.selectionEnd);
    if (value.length > field.maxLength) return;
    edit(value);
    field.focus();
    requestAnimationFrame(() => field.setSelectionRange(start + 4, start + 4));
  }
  async function execute(check: boolean) {
    setBusy(check ? 'check' : 'run');
    setError('');
    setResult(null);
    try {setResult(await onRun(check));}
    catch (failure) {setError((failure as Error).message);}
    finally {setBusy(null);}
  }

  return <section className="p-python-workspace">
    <p className="p-task">{lesson.task}</p>
    <label className="p-reflection">Python editor
      <textarea ref={editor} className="p-python-code" value={code} maxLength={12000} disabled={!!busy}
        spellCheck={false} autoCapitalize="none" autoCorrect="off" autoComplete="off" wrap="off"
        onChange={event => edit(event.target.value)}/>
    </label>
    <button className="p-button secondary" disabled={!!busy} onMouseDown={event => event.preventDefault()} onClick={indent}>Insert 4 spaces</button>
    {lesson.sample_input && <label className="p-reflection">Program input
      <textarea className="p-python-input" value={stdin} maxLength={2000} disabled={!!busy} onChange={event => edit(code, event.target.value)}/>
      <small>Checking uses the lesson’s own test inputs.</small>
    </label>}
    <p className="p-python-note">{paired ? 'Drafts are saved on this phone. Run and check Python over Wi-Fi while Tinkerbean is running on your laptop.' : 'You can write and save code now. Pair your laptop to run and check it over Wi-Fi.'}</p>
    <div className="p-python-buttons">
      {!paired && <button className="p-button secondary" onClick={onPair}>Open sync settings</button>}
      <button className="p-button secondary" disabled={!paired || !!busy || !code.trim()} onClick={() => void execute(false)}><Play size={16}/>{busy === 'run' ? 'Running…' : 'Run code'}</button>
      <button className="p-button primary" disabled={!paired || !!busy || !code.trim()} onClick={() => void execute(true)}><Check size={16}/>{busy === 'check' ? 'Checking…' : 'Check my program'}</button>
    </div>
    {error && <p className="p-error" role="alert">{error}</p>}
    {result && <div className={'p-feedback ' + (result.passed ? 'good' : '')} role="status">
      <h3>{result.passed ? 'You did it!' : 'Your output'}</h3>
      {result.xp_earned ? <span className="p-xp-tag">+{result.xp_earned} XP</span> : null}
      <pre>{result.stdout || '(no output)'}</pre>
      {result.stderr && <pre>{result.stderr}</pre>}
      {result.feedback && <p>{result.feedback}</p>}
      {result.checks?.map(check => <details key={check.name}>
        <summary>{check.passed ? '✓' : '○'} {check.name}</summary>
        {check.input && <pre>Input: {check.input}</pre>}
        <pre>Expected: {check.expected}</pre>
        <pre>Your output: {check.actual || '(no output)'}</pre>
      </details>)}
    </div>}
    <div className="p-actions">
      <button className="p-text-button" disabled={!!busy} onClick={onBack}><ArrowLeft size={17}/> Back</button>
      {(verified || result?.passed) && <button className="p-button primary" disabled={!!busy} onClick={onNext}>Keep growing <ArrowRight size={17}/></button>}{!paired && !verified && <button className="p-button secondary" onClick={onNext}>Continue offline practice <ArrowRight size={17}/></button>}
    </div>
  </section>;
}
