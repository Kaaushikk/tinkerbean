import {useEffect, useState} from 'react';
import {ArrowLeft, ArrowRight, Pause, Play, RotateCcw, Sparkles} from 'lucide-react';
import type {Lesson} from './types';
import './visual-walkthrough.css';

type VisualLesson = Pick<Lesson, 'title' | 'visual' | 'walkthrough' | 'prediction' | 'options' | 'task' | 'sample_input' | 'expected_output' | 'kind'>;
type Mode = 'explain' | 'question' | 'solution' | 'doubt';

export default function VisualWalkthrough({lesson, onAsk}: {
  lesson: VisualLesson; onAsk: (question: string) => Promise<string[]>;
}) {
  const [expanded, setExpanded] = useState(true);
  const [mode, setMode] = useState<Mode>('explain');
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [question, setQuestion] = useState('');
  const [custom, setCustom] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const frames = mode === 'explain' ? lesson.visual : mode === 'question' ?
    [lesson.prediction, ...lesson.options.map((option, i) => `Choice ${String.fromCharCode(65 + i)}: ${option}`), 'Pause and trace the example yourself. Choose your answer below.'] :
    mode === 'solution' ? [lesson.task, ...(lesson.sample_input ? [`Example input: ${lesson.sample_input.trim()}`] : []), ...lesson.walkthrough,
      ...(lesson.kind === 'code' ? [`Expected output: ${lesson.expected_output}`] : [])] : custom;
  const active = frames[Math.min(index, frames.length - 1)];

  useEffect(() => {
    if (!playing || !expanded) return;
    const timer = window.setTimeout(() => {
      if (index >= frames.length - 1) setPlaying(false);
      else setIndex(i => i + 1);
    }, 2500);
    return () => window.clearTimeout(timer);
  }, [playing, expanded, index, frames.length]);

  function switchMode(next: Mode) {
    setMode(next); setIndex(0); setPlaying(false); setError('');
  }
  async function ask(event: React.FormEvent) {
    event.preventDefault();
    if (busy || !question.trim()) return;
    setBusy(true); setError(''); setPlaying(false);
    try {setCustom(await onAsk(question.trim())); setIndex(0);}
    catch (e) {setError(e instanceof Error ? e.message : 'Could not create a visual explanation.');}
    finally {setBusy(false);}
  }

  return <section className="visual-tutor" aria-label="Animated visual walkthrough">
    <button className="visual-toggle" type="button" aria-expanded={expanded} onClick={() => {setExpanded(!expanded); setPlaying(false);}}>
      <Sparkles size={19}/><span>See it in motion</span><span>{expanded ? '−' : '+'}</span>
    </button>
    {expanded && <><div className="visual-tabs" aria-label="Visual type">
      {(['explain','question','solution','doubt'] as Mode[]).map((value, i) => <button type="button" key={value} aria-pressed={mode === value} onClick={() => switchMode(value)}>{['Explain','Question','Solution','My doubt'][i]}</button>)}
    </div>
    {mode === 'doubt' && <form className="visual-ask" onSubmit={ask}><label>What would you like to understand?<textarea value={question} onChange={e => setQuestion(e.target.value)} maxLength={1000} placeholder="Why does the pointer move here?"/></label>
      <button type="submit" disabled={busy || !question.trim()}>{busy ? 'Drawing the steps…' : 'Animate my question'}</button><small>Uses Bean’s connected ChatGPT plan on your laptop. Built-in walkthroughs work offline.</small></form>}
    {error && <p className="visual-error" role="alert">{error}</p>}
    {mode === 'solution' && <p className="visual-note">Explore the solution steps when you need a clue, then try your own answer.</p>}
    {frames.length > 0 && <><div className="visual-board" aria-live={playing ? 'off' : 'polite'}>
      <div className="visual-track" aria-hidden="true">{frames.map((_, i) => <span key={i} className={i === index ? 'active' : i < index ? 'visited' : ''}/>)}</div>
      {active && <div className="visual-frame" key={`${mode}-${index}-${active}`}><small>Step {index+1} of {frames.length}</small><div className="visual-cells">{active.split(/\s*(→|↔)\s*/).map((part, i) => part === '→' || part === '↔' ? <span className="visual-arrow" key={i}>{part}</span> : <span className="visual-cell" key={i}>{part}</span>)}</div></div>}
    </div><div className="visual-controls"><button type="button" aria-label="Restart visual" onClick={() => {setIndex(0); setPlaying(false);}}><RotateCcw size={17}/></button><button type="button" aria-label="Previous visual step" disabled={index === 0} onClick={() => {setPlaying(false); setIndex(i => i-1);}}><ArrowLeft size={18}/></button><button type="button" className="visual-play" onClick={() => {if (index >= frames.length-1 && !playing) setIndex(0); setPlaying(!playing);}}>{playing ? <Pause size={17}/> : <Play size={17}/>} {playing ? 'Pause' : 'Play'}</button><button type="button" aria-label="Next visual step" disabled={index >= frames.length-1} onClick={() => {setPlaying(false); setIndex(i => i+1);}}><ArrowRight size={18}/></button></div></>}
    </>}
  </section>;
}
