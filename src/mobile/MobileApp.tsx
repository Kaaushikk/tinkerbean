import {useCallback, useEffect, useRef, useState} from 'react';
import {App as NativeApp} from '@capacitor/app';
import {Capacitor} from '@capacitor/core';
import {ArrowDownToLine, ArrowLeft, ArrowRight, Award, BookOpen, Brain, Check, ChevronRight, CloudOff, Code2, Cpu, Flame, Leaf, LockKeyhole, Map, Monitor, Network, RotateCcw, Settings, ShieldCheck, Sparkles, Sprout, Upload, X} from 'lucide-react';
import {Bean, Plant} from '../Bean';
import {catalog} from './catalog';
import {activityDone, localDay, nextLesson, practiced, practiceStreak, practiceXP, predictionDone, reviewDue, unlocked} from './learning';
import type {MobileLesson, PocketProgress} from './learning';
import {exportBackup, loadProgress, readBackup, saveProgress} from './storage';
import PocketLesson from './MobileLesson';
import AppearancePicker from '../AppearancePicker';
import PocketSyncSettings from './PocketSyncSettings';
import {usePocketSync} from './pocketSync';

type Page = 'today' | 'paths' | 'review' | 'wins' | 'settings';
const pages: {id: Page; label: string; icon: typeof Sprout}[] = [{id: 'today', label: 'Today', icon: Sprout}, {id: 'paths', label: 'Paths', icon: Map}, {id: 'review', label: 'Review', icon: RotateCcw}, {id: 'wins', label: 'Wins', icon: Award}, {id: 'settings', label: 'Settings', icon: Settings}];
const pathIcon = {coding: Code2, systems: Cpu, design: Network};

export default function MobileApp() {
  const [progress, setProgress] = useState<PocketProgress | null>(null);
  const [page, setPage] = useState<Page>('today');
  const [selectedPath, setSelectedPath] = useState<string | null>(null);
  const [lessonId, setLessonId] = useState<string | null>(null);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [restore, setRestore] = useState<PocketProgress | null>(null);
  const input = useRef<HTMLInputElement>(null);
  const live = useRef({page, lessonId, progress}); live.current = {page, lessonId, progress};
  useEffect(() => { loadProgress().then(setProgress).catch(() => setError('Your saved progress couldn’t be opened. It has not been changed. You can restore a pocket backup below.')); }, []);
  const commit = useCallback(async (value: PocketProgress) => {
    live.current.progress = value;
    setProgress(value);
    try { await saveProgress(value); setError(''); }
    catch { setError('Your last change has not been saved to this device. Keep the app open and try again, or export a backup.'); throw new Error('Couldn’t save this change. Please try again.'); }
  }, []);
  const readProgress = useCallback(() => live.current.progress, []);
  const sync = usePocketSync(readProgress, commit);
  useEffect(() => {
    if (!Capacitor.isNativePlatform()) return;
    const back = NativeApp.addListener('backButton', () => {
      if (live.current.lessonId) setLessonId(null);
      else if (live.current.page !== 'today') { setPage('today'); setSelectedPath(null); }
      else void NativeApp.exitApp();
    });
    const paused = NativeApp.addListener('appStateChange', ({isActive}) => {
      if (!isActive && live.current.progress) void saveProgress(live.current.progress).catch(() => {});
    });
    return () => { void back.then(l => l.remove()); void paused.then(l => l.remove()); };
  }, []);
  function navigate(next: Page) { setPage(next); setSelectedPath(null); setNotice(''); window.scrollTo({top: 0}); }
  function open(id: string) { setLessonId(id); window.scrollTo({top: 0}); }
  async function backup() {
    if (!progress) return;
    try { await exportBackup(progress); setNotice('Your pocket backup is ready. Keep a copy before changing phones or uninstalling.'); }
    catch (e) { if (!String(e).toLowerCase().includes('cancel')) setError('The backup couldn’t be shared. Please try again.'); }
  }
  async function chooseBackup(file?: File) {
    if (!file) return;
    try { setRestore(await readBackup(file)); setError(''); }
    catch (e) { setError((e as Error).message); }
    if (input.current) input.current.value = '';
  }
  const lesson = catalog.lessons.find(l => l.id === lessonId);
  const next = progress ? nextLesson(catalog.lessons, progress, sync.paired) : undefined;
  const total = progress ? catalog.lessons.filter(l => practiced(l, progress)).length : 0;
  const xp = progress ? practiceXP(catalog.lessons, progress) : 0;
  const streak = progress ? practiceStreak(progress) : 0;
  const due = progress ? catalog.lessons.filter(l => reviewDue(l, progress)) : [];
  const todayCount = progress ? (progress.days[localDay()] || []).length : 0;

  function lessonButton(item: MobileLesson) {
    if (!progress) return null;
    const ready = unlocked(item, catalog.lessons, progress);
    const done = practiced(item, progress);
    return <button className={'p-lesson-row ' + (done ? 'done' : '')} disabled={!ready} key={item.id} onClick={() => open(item.id)}><span className="p-lesson-symbol">{done ? <Check size={20}/> : ready ? <BookOpen size={19}/> : <LockKeyhole size={17}/>}</span><span><strong>{item.title}</strong><small>{done ? item.kind === 'code' ? progress.completed?.[item.id] ? 'Coding complete' : 'Prediction practiced · code exercise available' : 'Activity practiced' : item.kind === 'code' ? 'Read, predict & code · 5 min' : 'Learn & try · 5 min'}</small></span>{ready && <ChevronRight size={18}/>}</button>;
  }

  if (lesson && progress) return <PocketLesson key={lesson.id} lesson={lesson} progress={progress} paired={sync.paired} onRun={sync.runCode}
    onPair={() => {setLessonId(null); navigate('settings');}}
    onCodeDraft={async (code, stdin) => {
      const current = live.current.progress;
      if (!current) return;
      const record = current.records[lesson.id] || {};
      await commit({...current, records: {...current.records, [lesson.id]: {...record, draft: {...record.draft, code, stdin}}}});
    }} onSave={commit} onClose={() => { setLessonId(null); window.scrollTo({top: 0}); }} onNext={() => {
    const chapter = catalog.lessons.filter(l => l.chapter === lesson.chapter);
    const following = chapter[chapter.findIndex(l => l.id === lesson.id) + 1];
    setLessonId(following && unlocked(following, catalog.lessons, live.current.progress!) ? following.id : null);
    window.scrollTo({top: 0});
  }}/>;

  return <div className="pocket-app"><header className="p-topbar"><button className="p-brand" onClick={() => navigate('today')} aria-label="Tinkerbean home"><Sprout size={24}/><span>tinkerbean.</span></button><span className="p-offline"><CloudOff size={14}/> Offline ready</span></header>
    <input ref={input} type="file" accept="application/json,.json" className="p-file-input" aria-label="Choose a pocket progress backup" onChange={e => void chooseBackup(e.target.files?.[0])}/>
    <main className="p-main">{notice && <div className="p-notice" role="status"><span>{notice}</span><button className="p-icon" aria-label="Dismiss message" onClick={() => setNotice('')}><X size={17}/></button></div>}{error && <div className="p-error" role="alert">{error}</div>}
      {!progress ? <div className="p-loading"><Bean pose="read"/><h1>{error ? 'Your story is still yours.' : 'A little room for you…'}</h1><p>{error ? 'Choose a saved pocket backup to restore your learning.' : 'Opening your pocket garden.'}</p>{error && <button className="p-button primary" onClick={() => input.current?.click()}>Restore a pocket backup <Upload size={17}/></button>}</div> : <>
      {page === 'today' && <><span className="p-eyebrow">A LITTLE LEARNING, WHEREVER YOU ARE</span><section className="p-hero"><div><p className="p-hello">Hey {progress.name || 'friend'}.</p><h1>A little progress,<br/><em>everywhere.</em></h1><p>Five minutes.<br/>One lovely little idea.</p></div><div className="p-hero-bean"><span>✧</span><Bean/><Plant/></div></section><div className="p-mini-stats"><span><Sparkles size={18}/><b>{xp}</b> {sync.paired || progress.completed ? 'XP' : 'practice XP'}</span><i/><span><Flame size={18}/><b>{streak}</b> day streak</span></div>
        <section className="p-next-card"><span className="p-eyebrow">YOUR NEXT LITTLE STEP</span><h2>{next?.title || 'Look how far you’ve come.'}</h2><p>{next ? next.subtitle : 'You’ve explored the starter lessons. Revisit a familiar idea or see the chapters ahead.'}</p>{next && <span className="p-lesson-tag">{next.path === 'coding' ? 'Coding · Python' : next.path === 'systems' ? 'Computer Systems' : 'System Design'} · {next.minutes} min</span>}<button className="p-button primary full" onClick={() => next ? open(next.id) : navigate('review')}>{next ? 'Start a little lesson' : 'Take a little review'}<ArrowRight size={18}/></button></section>
        <section className="p-goal-card"><div className="p-goal-ring" style={{'--p-goal': `${Math.min(1, todayCount / progress.goal) * 360}deg`} as React.CSSProperties}><span>{Math.min(todayCount, progress.goal)}<small>/{progress.goal}</small></span></div><div><h3>{todayCount >= progress.goal ? 'A promise kept.' : 'A small promise to yourself.'}</h3><p>{todayCount >= progress.goal ? 'Anything more is a lovely bonus.' : `${progress.goal === 1 ? 'One little lesson' : progress.goal + ' little lessons'} today. Never a limit.`}</p></div></section>
        <div className="p-section-heading"><h2>Three ways to grow.</h2><button className="p-text-button" onClick={() => navigate('paths')}>All paths <ArrowRight size={16}/></button></div><div className="p-path-tiles">{catalog.paths.map(path => { const Icon = pathIcon[path.id as keyof typeof pathIcon]; return <button key={path.id} className={'p-path-tile ' + path.color} onClick={() => { navigate('paths'); setSelectedPath(path.id); }}><span><Icon size={23}/></span><div><h3>{path.name}</h3><p>{path.question}</p></div><ChevronRight size={18}/></button>; })}</div>
        <div className="p-device-note"><Monitor size={18}/><p>Pair your phone with your laptop in Settings to share your progress. You can keep learning offline.</p></div>
      </>}
      {page === 'paths' && <>{!selectedPath ? <><span className="p-eyebrow">ONE GROWING UNDERSTANDING</span><h1 className="p-page-title">Find your way.</h1><p className="p-intro">Make things, understand your computer, and connect the pieces.</p>{catalog.paths.map(path => { const Icon = pathIcon[path.id as keyof typeof pathIcon], items = catalog.lessons.filter(l => l.path === path.id), count = items.filter(l => practiced(l, progress)).length; return <button className={'p-path-card ' + path.color} key={path.id} onClick={() => setSelectedPath(path.id)}><div><span className="p-path-icon"><Icon size={26}/></span><small>{count}/{items.length} {path.id === 'coding' ? 'lessons explored' : 'activities practiced'}</small></div><h2>{path.name}</h2><p>{path.description}</p><span className="p-text-button">Explore this path <ArrowRight size={17}/></span></button>; })}<button className="p-ai-card" onClick={() => setSelectedPath('ai')}><Brain size={26}/><span><small>YOUR SPECIALIZATION · PLANNED</small><h2>Growing toward AI / ML.</h2></span><ArrowRight size={20}/></button></> : selectedPath === 'ai' ? <><button className="p-text-button p-back" onClick={() => setSelectedPath(null)}><ArrowLeft size={17}/> All paths</button><span className="p-eyebrow">YOUR LONGER-TERM DESTINATION</span><h1 className="p-page-title">AI / ML.</h1><p className="p-intro">{catalog.specialization.description}</p><div className="p-readiness"><h2>Your foundation checklist</h2>{catalog.specialization.readiness.map(r => <div key={r.label}><Sprout size={18}/><span>{r.label}<small>{r.label.startsWith('Python') ? 'Complete the verified Python project' : 'Preparation chapter planned'}</small></span></div>)}</div>{catalog.specialization.chapters.map((chapter, i) => <div className="p-roadmap-chapter" key={chapter.name}><span>0{i + 1}</span><div><h3>{chapter.name}</h3><p>{chapter.topics}</p></div><small>Planned</small></div>)}<div className="p-device-note"><Leaf size={19}/><p>{catalog.specialization.note} Phone predictions are not verified coding work.</p></div></> : (() => { const path = catalog.paths.find(p => p.id === selectedPath)!; return <><button className="p-text-button p-back" onClick={() => setSelectedPath(null)}><ArrowLeft size={17}/> All paths</button><span className="p-eyebrow">{path.question}</span><h1 className="p-page-title">{path.name}.</h1><p className="p-intro">{path.description}</p>{path.id === 'coding' && <div className="p-device-note"><Monitor size={18}/><p>Write Python right here. Pair your laptop to run your code and share verified completions.</p></div>}{path.chapters.map((chapter, i) => { const items = catalog.lessons.filter(l => l.chapter === chapter.id); const missing = [...new Set(items.flatMap(l => l.prerequisites).filter(id => !items.some(l => l.id === id) && !practiced(catalog.lessons.find(l => l.id === id)!, progress)))]; return items.length ? <section className="p-chapter" key={chapter.id}><div><span className="p-eyebrow">CHAPTER 0{i + 1} · OFFLINE READY</span><h2>{chapter.name}</h2><p>{chapter.description}</p></div>{missing.length > 0 && <p className="p-foundation">First practice: {missing.map(id => catalog.lessons.find(l => l.id === id)!.title).join(' and ')}.</p>}{items.map(lessonButton)}</section> : <div className="p-roadmap-chapter" key={chapter.id}><span>0{i + 1}</span><div><h3>{chapter.name}</h3><p>{chapter.description}</p></div><small>Planned</small></div>; })}</>; })()}</>}
      {page === 'review' && <><span className="p-eyebrow">LET AN IDEA TAKE ROOT</span><h1 className="p-page-title">A little revisit.</h1><p className="p-intro">Spaced reviews appear a day after successful practice. You can revisit an idea anytime.</p><div className="p-review-hero"><Bean pose="read"/><div><h2>{due.length ? `${due.length} little ${due.length === 1 ? 'idea is' : 'ideas are'} ready.` : total ? 'Let it settle. Then return.' : 'First, plant a little knowledge.'}</h2><p>{due.length ? 'Try remembering before you peek at a hint.' : total ? 'Your practiced lessons are here whenever you’d like them.' : 'Your first lesson is a lovely place to begin.'}</p></div></div>{due.length > 0 && <><h2 className="p-section-title">Ready for review</h2><div className="p-lesson-list">{due.map(lessonButton)}</div></>}{total > 0 ? <><h2 className="p-section-title">Whenever you like</h2><div className="p-lesson-list">{catalog.lessons.filter(l => practiced(l, progress) && !due.includes(l)).map(lessonButton)}</div></> : <button className="p-button primary full" onClick={() => open(next!.id)}>Try my first lesson <ArrowRight size={17}/></button>}</>}
      {page === 'wins' && <><span className="p-eyebrow">SMALL THINGS ADD UP</span><h1 className="p-page-title">My little wins.</h1><p className="p-intro">See your predictions, activities, and verified coding completions from both devices.</p><div className="p-win-grid"><div><Sparkles size={24}/><strong>{xp}</strong><span>{sync.paired || progress.completed ? 'XP' : 'practice XP'}</span></div><div><BookOpen size={24}/><strong>{total}</strong><span>lessons explored</span></div><div><Code2 size={24}/><strong>{catalog.lessons.filter(l => predictionDone(l, progress)).length}</strong><span>predictions practiced</span></div><div><Check size={24}/><strong>{catalog.lessons.filter(l => activityDone(l, progress)).length}</strong><span>activities completed</span></div></div><section className="p-keepsake"><span><Sprout size={29}/></span><div><h2>{total ? 'A little growth, already.' : 'A beginning worth keeping.'}</h2><p>{total ? 'You showed up and worked through an idea. That counts.' : 'Your first practiced lesson will appear here.'}</p></div></section><h2 className="p-section-title">A few recent steps</h2>{progress.events.length ? <div className="p-history">{progress.events.slice(-12).reverse().map((event, i) => <div key={i}><span className={event.passed ? 'good' : ''}>{event.passed ? <Check size={17}/> : <RotateCcw size={17}/>}</span><div><strong>{catalog.lessons.find(l => l.id === event.lessonId)!.title}</strong><small>{event.passed ? event.kind === 'prediction' ? 'Prediction practiced' : 'Activity checked' : 'An attempt worth making'}</small></div><time>{new Date(event.at).toLocaleDateString(undefined, {month: 'short', day: 'numeric'})}</time></div>)}</div> : <p className="p-small">A quiet page for now. Your first step is waiting.</p>}</>}
      {page === 'settings' && <><span className="p-eyebrow">YOUR OWN LITTLE CORNER</span><h1 className="p-page-title">Make yourself at home.</h1><PocketSyncSettings sync={sync}/><section className="p-setting-card"><h2>Appearance</h2><AppearancePicker/></section><section className="p-setting-card"><h2>Your daily rhythm</h2><label>What should we call you?<input value={progress.name} placeholder="A curious human" maxLength={30} onChange={e => void commit({...progress, name: e.target.value}).catch(() => {})}/></label><label>A gentle daily goal<select value={progress.goal} onChange={e => void commit({...progress, goal: Number(e.target.value)}).catch(() => {})}><option value={1}>One little lesson</option><option value={2}>Two little lessons</option><option value={3}>Three little lessons</option></select></label><p className="p-small">No hearts, daily caps, or penalties for taking a break.</p></section><section className="p-setting-card"><h2>Keep your little story</h2><p>Your progress and unfinished activities are saved on this device. Save a backup before uninstalling or changing phones.</p><button className="p-button secondary full" onClick={backup}><ArrowDownToLine size={18}/> Export pocket progress</button><button className="p-button subtle full" onClick={() => input.current?.click()}><Upload size={17}/> Restore a pocket backup</button></section><section className="p-setting-card"><h2>What works here</h2><div className="p-capability"><Check size={18}/><span>14 bundled lessons and built-in hints</span></div><div className="p-capability"><Check size={18}/><span>Offline predictions, activities, and reviews</span></div><div className="p-capability"><Check size={18}/><span>Phone progress saved locally</span></div><div className="p-capability"><Monitor size={18}/><span>Progress sync with a paired laptop</span></div><div className="p-capability"><Code2 size={18}/><span>Python editor<small>Run and check programs through your paired laptop</small></span></div><div className="p-capability planned"><Sparkles size={18}/><span>Bean with your ChatGPT plan<small>Mobile connection not verified yet</small></span></div></section><div className="p-device-note"><ShieldCheck size={19}/><p>The companion works offline. Pair it on the same Wi-Fi to exchange learning progress with your laptop.</p></div><p className="p-version">Tinkerbean Pocket · 0.1.0<br/>Made for growing, not rushing.</p></>}
      </>}
    </main>
    {restore && <div className="p-restore-overlay"><div role="dialog" aria-modal="true" aria-labelledby="restore-title"><h2 id="restore-title">Restore this little story?</h2><p>This replaces this device’s current pocket progress with the selected backup.</p><div className="p-backup-summary"><strong>{restore.name || 'A curious human'}</strong><span>{practiceXP(catalog.lessons, restore)} practice XP · {catalog.lessons.filter(l => practiced(l, restore)).length} lessons explored</span></div><button className="p-button primary full" onClick={() => void commit(restore).then(() => { setRestore(null); setNotice('Your pocket backup is restored. Welcome back.'); }).catch(() => {})}>Restore this backup</button><button className="p-button subtle full" onClick={() => setRestore(null)}>Keep my current progress</button></div></div>}
    {progress && <nav className="p-bottom-nav" aria-label="Main navigation">{pages.map(item => <button key={item.id} aria-current={page === item.id ? 'page' : undefined} onClick={() => navigate(item.id)}><item.icon size={21}/><span>{item.label}</span></button>)}</nav>}
  </div>;
}
