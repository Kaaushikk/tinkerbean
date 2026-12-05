import {useCallback, useEffect, useState} from 'react';
import {ArrowDownToLine, ArrowRight, Award, BookOpen, Check, ChevronRight, CircleHelp, Code2, Coffee, Flame, Heart, Leaf, LockKeyhole, Map, Menu, MoreHorizontal, RotateCcw, Settings, ShieldCheck, Sparkles, Sprout, TrendingUp, X} from 'lucide-react';
import {api, tz} from './api';
import {Bean, Plant} from './Bean';
import LessonView from './LessonView';
import StudyPaths, {ChapterLessons, PathCards, TodayPlan} from './StudyPaths';
import type {Auth, Page, State} from './types';
import AppearancePicker from './AppearancePicker';
import DesktopSyncSettings from './DesktopSyncSettings';

const nav: {id: Page; label: string; icon: typeof Map}[] = [
  {id: 'learn', label: 'Today', icon: Sprout}, {id: 'paths', label: 'Study paths', icon: Map}, {id: 'practice', label: 'A little practice', icon: RotateCcw},
  {id: 'projects', label: 'Things I’ve made', icon: Code2}, {id: 'progress', label: 'My little wins', icon: Award},
];
const titles: Record<Page, string> = {learn: 'Today', paths: 'Study paths', practice: 'A little practice', projects: 'Things I’ve made', progress: 'My little wins', settings: 'Make yourself at home'};

export default function App() {
  const [page, setPage] = useState<Page>(new URLSearchParams(location.search).has('settings') ? 'settings' : 'learn');
  const [data, setData] = useState<State | null>(null);
  const [auth, setAuth] = useState<Auth>({connected: false, pending: false, uses_subscription: true});
  const [error, setError] = useState('');
  const [active, setActive] = useState<string | null>(null);
  const [mobileNav, setMobileNav] = useState(false);
  const [selectedPath, setSelectedPath] = useState('coding');
  const [notice, setNotice] = useState('');
  const [connecting, setConnecting] = useState(false);
  const [runtime, setRuntime] = useState<{ready: boolean; message: string} | null>(null);
  const [dailyGoal, setDailyGoal] = useState(() => Number(localStorage.getItem('tinkerbean.goal') || 1));
  const [name, setName] = useState(() => localStorage.getItem('tinkerbean.name') || 'friend');
  const refresh = useCallback(async () => { const value = await api<State>('/state?tz=' + encodeURIComponent(tz)); setData(value); setError(''); }, []);
  useEffect(() => {
    refresh().catch(e => setError(e.message));
    api<Auth>('/auth/status').then(setAuth).catch(() => {});
    if (new URLSearchParams(location.search).has('connected')) { setNotice('Your ChatGPT plan is connected. Bean is ready when you are.'); history.replaceState({}, '', '/'); }
  }, [refresh]);
  useEffect(() => {
    if (page === 'settings') api<{ready: boolean; message: string}>('/runtime').then(setRuntime).catch(() => {});
  }, [page]);
  useEffect(() => {
    if (!data?.sync_enabled) return;
    const timer = window.setInterval(() => {
      if (document.visibilityState === 'visible') void refresh().catch(() => {});
    }, 15000);
    return () => window.clearInterval(timer);
  }, [data?.sync_enabled, refresh]);
  useEffect(() => {
    if (!auth.pending) return;
    const timer = setInterval(() => { api<Auth>('/auth/status').then(setAuth).catch(() => {}); }, 2500);
    return () => clearInterval(timer);
  }, [auth.pending]);
  useEffect(() => { document.body.style.overflow = active ? 'hidden' : ''; return () => { document.body.style.overflow = ''; }; }, [active]);
  const navigate = (next: Page) => { setPage(next); setMobileNav(false); setNotice(''); window.scrollTo({top: 0, behavior: 'smooth'}); };
  const next = data?.lessons.find(l => l.id === data.next_lesson);
  const lesson = data?.lessons.find(l => l.id === active);
  const completed = data?.completed || 0;
  const recommendedPath = data?.study_plan.paths.find(p => p.id === next?.path) || data?.study_plan.paths[0];
  const recommendedChapter = recommendedPath?.chapters.find(c => c.id === next?.chapter) || recommendedPath?.chapters[0];
  const garden = data?.lessons.find(l => l.id === 'garden');
  function browsePath(id: string) { setSelectedPath(id); navigate('paths'); }
  async function connect() {
    setConnecting(true); setNotice('');
    try { const {url} = await api<{url: string}>('/auth/start', {}); location.assign(url); }
    catch (e) { setNotice((e as Error).message); setConnecting(false); }
  }
  async function disconnect() {
    try { const result = await api<{message: string}>('/auth/disconnect', {}); setNotice(result.message); setAuth(await api<Auth>('/auth/status')); }
    catch (e) { setNotice((e as Error).message); }
  }
  function openLesson(id: string) { setActive(id); }
  function nextLesson() {
    if (!data || !lesson) { setActive(null); return; }
    const chapterLessons = data.lessons.filter(l => l.chapter === lesson.chapter);
    const index = chapterLessons.findIndex(l => l.id === active);
    setActive(chapterLessons[index + 1]?.unlocked ? chapterLessons[index + 1].id : null);
  }
  return <div className="app-shell">
    {mobileNav && <button className="nav-scrim" onClick={() => setMobileNav(false)} aria-label="Close navigation"/>}
    <aside inert={Boolean(active)} className={'sidebar ' + (mobileNav ? 'open' : '')}><button className="brand" onClick={() => navigate('learn')} aria-label="Tinkerbean home"><span className="brand-icon"><Sprout size={23} strokeWidth={1.8}/></span><span>tinkerbean<span className="brand-period">.</span></span></button>
      <div className="sidebar-label">A LITTLE EVERY DAY</div><nav>{nav.map(item => <button key={item.id} className={'nav-item ' + (page === item.id ? 'active' : '')} onClick={() => navigate(item.id)}><item.icon size={19}/>{item.label}{page === item.id && <span className="nav-dot"/>}</button>)}</nav>
      <div className="sidebar-garden"><span className="tiny-label">YOUR NEXT CHAPTER</span><div className="garden-title">From curious<br/>to capable.</div><Plant/><p>One small thing at a time.</p><div className="mini-progress"><span style={{width: `${completed / (data?.lessons.length || 14) * 100}%`}}/></div><small>{completed} of {data?.lessons.length || 14} starter steps taken</small></div>
      <div className="sidebar-bottom"><button className={'nav-item ' + (page === 'settings' ? 'active' : '')} onClick={() => navigate('settings')}><Settings size={19}/> Settings <span className={'connection-dot ' + (auth.connected ? 'connected' : '')}/></button><button className="profile" onClick={() => navigate('settings')}><span className="profile-avatar">{name.charAt(0).toUpperCase()}</span><span><b>{name === 'friend' ? 'A curious human' : name}</b><small>Code seedling · Level {data?.level || 1}</small></span><MoreHorizontal size={18}/></button></div>
    </aside>
    <div inert={Boolean(active)} className="main-shell"><header className="topbar"><div><button className="icon-button mobile-menu" aria-label="Open navigation" onClick={() => setMobileNav(true)}><Menu size={22}/></button><span className="breadcrumb">My little corner <ChevronRight size={13}/><b>{titles[page]}</b></span></div><div className="top-stats"><span title="Consecutive days with a successful lesson"><Flame size={18}/><b>{data?.streak || 0}</b><span>day streak</span></span><i/><span><Sparkles size={18}/><b>{data?.xp || 0}</b><span>XP</span></span><button className="help-button" onClick={() => setNotice('Today suggests a next step across your paths. Read an example, make a prediction, then write code or try an activity. Use hints whenever you need them. Your work is saved on this computer.')} aria-label="How Tinkerbean works"><CircleHelp size={20}/></button></div></header>
      <main className="page"><div className="greeting-line"><span className="eyebrow"><span className="live-dot"/> YOUR OWN PACE. YOUR OWN PATH.</span><span className="date-label">{new Date().toLocaleDateString('en-US', {month: 'short', day: 'numeric', year: 'numeric'})}</span></div>
        {notice && <div className="notice dismissible" role="status"><span>{notice}</span><button className="icon-button" onClick={() => setNotice('')} aria-label="Dismiss message"><X size={16}/></button></div>}
        {error ? <div className="empty-state"><Bean pose="sleep"/><h1>Let’s get your garden ready.</h1><p>{error}</p><button className="button primary" onClick={() => refresh().catch(e => setError(e.message))}>Try connecting again <RotateCcw size={16}/></button></div> : !data ? <div className="empty-state"><Bean/><h1>Making a little room for you…</h1><p>Opening your learning garden.</p></div> : <>
        {page === 'learn' && <><section className="welcome"><div><h1>A little progress,<br/><em>every day.</em><span className="heading-sparkle">✧</span></h1><p>Hey {name}. Ready to make something?<br/>Your next little adventure is waiting.</p><button className="button primary welcome-cta" onClick={() => next ? openLesson(next.id) : navigate('paths')}>{!next ? 'Explore my study paths' : completed ? 'Continue my journey' : 'Plant my first seed'}<ArrowRight size={17}/></button><div className="welcome-foot"><Coffee size={14}/> Five minutes is a lovely place to start.</div></div>
          <div className="welcome-illustration"><span className="ill-star star-one">✧</span><span className="ill-star star-two">✦</span><div className="illustration-orbit"/><Bean/><span className="bean-bubble">Let’s grow something.</span><span className="plant-one"><Plant/></span><span className="plant-two"><Plant variant={1}/></span><div className="illustration-ground"/></div></section>
          <TodayPlan data={data} onOpen={openLesson} onPaths={() => navigate('paths')} onProjects={() => navigate('projects')}/>
          <PathCards data={data} onSelect={browsePath}/>
          <div className="content-grid"><div className="learning-column"><section className="world-section"><div className="section-heading"><div><span className="eyebrow">YOUR NEXT CHAPTER</span><h2>Small steps. Real skills.</h2></div><button className="world-switch" onClick={() => navigate('paths')}>See all paths <ChevronRight size={14}/></button></div>
            {recommendedPath && recommendedChapter && <ChapterLessons chapter={recommendedChapter} path={recommendedPath} data={data} onOpen={openLesson}/>}
          </section><button className="future-world paths-invitation" onClick={() => navigate('paths')}><span className="future-icon"><Leaf size={24}/></span><div><small>THREE CONNECTED PATHS</small><h3>Curiosity can take a few routes.</h3><p>Explore Coding, Computer Systems, and System Design.</p></div><ArrowRight size={18}/></button></div>
          <aside className="right-column"><section className="daily-card"><div className="card-title"><h3>A small promise to yourself</h3><span className="sun-symbol">☀</span></div><p>A little learning goes a long way.</p><div className="daily-goal"><div className="goal-ring" style={{'--progress': `${Math.min(1, data.today_completed / dailyGoal) * 360}deg`} as React.CSSProperties}><span>{Math.min(data.today_completed, dailyGoal)}<small>/{dailyGoal}</small></span></div><div><strong>{data.today_completed >= dailyGoal ? 'A promise kept.' : dailyGoal === 1 ? 'Just one little lesson' : `${dailyGoal} little lessons`}</strong><small>{data.today_completed >= dailyGoal ? 'Anything else is a lovely bonus.' : 'A gentle goal, never a limit.'}</small></div></div><div className="week-dots">{['M', 'T', 'W', 'T', 'F', 'S', 'S'].map((d, i) => <span key={i} className={i === (new Date().getDay() + 6) % 7 ? 'today' : ''}>{d}<b>{i === (new Date().getDay() + 6) % 7 ? data.today_completed ? <Check size={12}/> : '·' : '·'}</b></span>)}</div></section>
            <section className="bean-card"><div className="bean-card-header"><span className="mini-bean"><Bean/></span><div><h3>A friend along the way</h3><small>MEET BEAN, YOUR AI TUTOR</small></div></div><p>Big questions. Tiny confusions.<br/>We’ll figure them out together.</p><button className="button secondary" onClick={() => auth.connected && next ? openLesson(next.id) : navigate('settings')}>{auth.connected ? 'Learn with Bean' : 'Connect my ChatGPT'}<ArrowRight size={16}/></button><div className="subtle-caption"><span className={'connection-dot ' + (auth.connected ? 'connected' : '')}/>{auth.connected ? 'Your ChatGPT plan is connected' : 'Uses your existing plan allowance'}</div></section>
            <section className="quote-card"><span>“</span><blockquote>You don’t have to see the whole staircase. Just take the first step.</blockquote><p>A LITTLE REMINDER FOR TODAY</p><svg viewBox="0 0 100 35" aria-hidden="true"><path d="M5 25q20-20 38-5t48-7M54 22q-8-20 10-20M72 21q20-8 17 8" fill="none" stroke="#a0ad84" strokeWidth="2"/></svg></section>
          </aside></div></>}
        {page === 'paths' && <StudyPaths data={data} selected={selectedPath} onSelect={setSelectedPath} onOpen={openLesson}/>}
        {page === 'practice' && <><div className="page-intro"><span className="eyebrow">MAKE IT STICK</span><h1>A little practice.</h1><p>Revisit familiar ideas. Let them take root.</p></div><section className="review-banner"><Bean pose="read"/><div><h2>{data.lessons.some(l => l.due) ? 'A few ideas are ready for a revisit.' : completed ? 'Your garden is growing nicely.' : 'First, plant a little knowledge.'}</h2><p>{completed ? 'Reviews become due a day after you finish a lesson. You can revisit anything you’ve learned, anytime.' : 'Complete your first lesson, then come back to practice. There’s no limit on how often you can try.'}</p><button className="button primary" onClick={() => completed ? openLesson((data.lessons.find(l => l.due) || data.lessons.find(l => l.completed))!.id) : navigate('learn')}>{completed ? 'Take a little review' : 'Find my first lesson'}<ArrowRight size={16}/></button></div></section>
          <div className="practice-grid">{data.lessons.filter(l => l.completed).map(l => <button key={l.id} className="practice-card" onClick={() => openLesson(l.id)}><span className="world-icon"><RotateCcw size={22}/></span><span className={'status-tag ' + (l.due ? 'due' : '')}>{l.due ? 'Ready for review' : 'Practiced'}</span><h3>{l.concept}</h3><p>{l.title}</p><small>{l.assisted ? 'Completed with a little help' : 'No hints on the completion attempt'} · {l.review_count} later reviews</small><span className="text-button">Revisit this idea <ArrowRight size={15}/></span></button>)}</div></>}
        {page === 'projects' && <><div className="page-intro"><span className="eyebrow">FROM LEARNING TO MAKING</span><h1>Things I’ve made.</h1><p>Little projects. Real proof of what you can do.</p></div><div className="project-feature"><div className="project-illustration"><Plant/><Bean pose="read"/></div><div><span className="eyebrow">YOUR FIRST PYTHON PROJECT</span><h2>A pocket garden</h2><p>A tiny plant-care helper that listens, makes a choice, and gives useful advice. Built with your own Python.</p><div className="project-tags"><span>Input</span><span>Variables</span><span>Conditionals</span></div><button className="button primary" disabled={!garden?.unlocked} onClick={() => openLesson('garden')}>{garden?.completed ? 'Revisit my project' : garden?.unlocked ? 'Make my pocket garden' : 'Waiting in the Python Patch'}{garden?.unlocked ? <ArrowRight size={16}/> : <LockKeyhole size={15}/>}</button></div></div><div className="coming-note"><Sprout size={20}/><p>Your portfolio starts small. Data explorations, ML models, and AI applications will come in later chapters.</p></div></>}
        {page === 'progress' && <><div className="page-intro"><span className="eyebrow">LOOK HOW FAR YOU’VE COME</span><h1>My little wins.</h1><p>Every working program is something to be proud of.</p></div><div className="stats-grid"><div><Sparkles/><strong>{data.xp}</strong><span>XP earned</span></div><div><Sprout/><strong>{data.completed}</strong><span>Lessons completed</span></div><div><Flame/><strong>{data.streak}</strong><span>Day streak</span></div><div><TrendingUp/><strong>{data.attempts}</strong><span>Attempts checked</span></div></div><h2 className="standalone-heading">Keepsakes from your journey</h2><div className="badge-grid">{data.badges.map((b, i) => <div className={'badge-card ' + (!b.earned ? 'unearned' : '')} key={b.id}><span>{i === 0 ? <Heart size={28}/> : i === 1 ? <Sprout size={30}/> : <Award size={30}/>}</span><h3>{b.name}</h3><p>{b.description}</p><small>{b.earned ? 'Earned with your own code' : 'A little win still to come'}</small></div>)}</div><section className="activity-card"><div className="section-heading"><h2>A few recent steps</h2><a className="text-button" href="/api/export" download><ArrowDownToLine size={16}/> Export progress</a></div>{!data.recent.length ? <p>Your first working program will appear here. Let’s make one.</p> : data.recent.map((a, i) => <div className="activity-row" key={i}><span className={'activity-symbol ' + (a.passed ? 'good' : '')}>{a.passed ? <Check size={16}/> : <RotateCcw size={16}/>}</span><div><strong>{a.title}</strong><small>{a.passed ? (a.kind === 'code' ? 'A working program' : 'An activity completed') : 'An attempt worth making'}</small></div><time>{new Date(a.created_at).toLocaleDateString('en-US', {month: 'short', day: 'numeric'})}</time></div>)}</section></>}
        {page === 'settings' && <><div className="page-intro"><span className="eyebrow">YOUR LITTLE CORNER</span><h1>Make yourself at home.</h1><p>A few things to help Tinkerbean feel like yours.</p></div><div className="settings-grid"><section className="settings-card"><div className="settings-title"><Sparkles size={22}/><h2>Bring your ChatGPT plan</h2><span className={'status-tag ' + (auth.connected ? 'connected-tag' : '')}>{auth.connected ? 'Connected' : 'Not connected'}</span></div><p>Use your existing ChatGPT Plus allowance to talk with Bean. Sign in on OpenAI’s page and choose whether to allow plan usage.</p>{auth.connected && <div className="connected-account"><ShieldCheck size={20}/><span>{auth.email}</span></div>}{auth.error && <div className="notice error">{auth.error}</div>}<div className="settings-buttons"><button className="button chatgpt-button" onClick={connect} disabled={connecting}><Sparkles size={18}/>{connecting ? 'Opening ChatGPT…' : auth.connected ? 'Reconnect with ChatGPT' : 'Continue with ChatGPT'}</button>{auth.connected && <button className="text-button" onClick={disconnect}>Disconnect</button>}</div><div className="settings-note"><ShieldCheck size={16}/><p>The connection stays in your computer’s credential store. Your ChatGPT conversations and memories aren’t shared with Tinkerbean.</p></div><p className="small-print">Uses your shared Codex / ChatGPT Work allowance. Manage app limits and whether purchased credits can be used in <a href="https://chatgpt.com/#settings" target="_blank" rel="noreferrer">ChatGPT Settings → Usage</a>. Tinkerbean has no separate API-key billing fallback. Account eligibility and supported models are checked when you connect.</p></section>
          <DesktopSyncSettings onChange={refresh}/><section className="settings-card"><div className="settings-title"><Leaf size={22}/><h2>Appearance</h2></div><AppearancePicker/></section><section className="settings-card"><div className="settings-title"><Coffee size={22}/><h2>Your daily rhythm</h2></div><label className="field-label">What should we call you?<input value={name === 'friend' ? '' : name} placeholder="A curious human" maxLength={30} onChange={e => { setName(e.target.value || 'friend'); localStorage.setItem('tinkerbean.name', e.target.value || 'friend'); }}/></label><label className="field-label">A gentle daily goal<select value={dailyGoal} onChange={e => { setDailyGoal(Number(e.target.value)); localStorage.setItem('tinkerbean.goal', e.target.value); }}><option value={1}>One little lesson</option><option value={2}>Two little lessons</option><option value={3}>Three little lessons</option></select></label><p className="small-print">Your goal is encouragement, never a limit. There are no hearts, daily lesson caps, or penalties for taking a break.</p></section>
          <section className="settings-card"><div className="settings-title"><ShieldCheck size={22}/><h2>Safe little experiments</h2></div><div className="runtime-status"><span className={'connection-dot ' + (runtime?.ready ? 'connected' : '')}/><strong>{runtime?.ready ? 'Python sandbox ready' : runtime ? 'Python sandbox needs attention' : 'Checking your Python sandbox'}</strong><button className="icon-button" aria-label="Check Python sandbox" onClick={() => api<{ready: boolean; message: string}>('/runtime').then(setRuntime).catch(e => setNotice(e.message))}><RotateCcw size={16}/></button></div><p>{runtime?.message || 'Python programs run separately from the app in disposable containers.'}</p><p className="small-print">Runs have time, memory, and output limits. The runner has no access to your personal files or ChatGPT credentials.</p></section>
          <section className="settings-card"><div className="settings-title"><BookOpen size={22}/><h2>Keep your little story</h2></div><p>Your lesson history and progress live on this computer. Export a copy of your completed lessons and code attempts whenever you like.</p><a className="button secondary" href="/api/export" download><ArrowDownToLine size={17}/> Export learning progress</a><p className="small-print">Exports include your submitted code, and never include your ChatGPT connection. Keep the JSON export somewhere safe. Importing an export is planned for a later version.</p></section></div></>}
        </>}
        <footer className="page-footer"><span><Sprout size={14}/> Made for growing, not rushing.</span><span>Tinkerbean · A cozy beginning</span></footer>
      </main>
    </div>{lesson && <LessonView key={lesson.id} lesson={lesson} auth={auth} onClose={() => setActive(null)} onComplete={refresh} onNext={nextLesson} onSettings={() => { setActive(null); navigate('settings'); }}/>}
  </div>;
}
