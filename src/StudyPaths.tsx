import {useState} from 'react';
import {ArrowRight, Brain, Check, ChevronRight, Code2, Cpu, Flower2, Lightbulb, LockKeyhole, Network, Play, RotateCcw, Sprout} from 'lucide-react';
import type {Chapter, State, StudyPath} from './types';

const icons = {coding: Code2, systems: Cpu, design: Network};
export function PathCards({data, onSelect}: {data: State; onSelect: (id: string) => void}) {
  return <div className="study-path-cards">{data.study_plan.paths.map(path => {
    const Icon = icons[path.id as keyof typeof icons];
    return <button className={'study-path-card tone-' + path.color} onClick={() => onSelect(path.id)} key={path.id}>
      <div><span className="study-path-icon"><Icon size={22}/></span><span className="path-count">{path.completed}/{path.total} starter lessons</span></div>
      <h3>{path.name}</h3><p>{path.question}</p><span className="path-card-action">{path.available ? 'Explore this path' : 'See the first steps'}<ArrowRight size={15}/></span>
    </button>;
  })}</div>;
}

export function TodayPlan({data, onOpen, onPaths, onProjects}: {data: State; onOpen: (id: string) => void; onPaths: () => void; onProjects: () => void}) {
  const today = data.study_plan.today;
  const next = data.lessons.find(l => l.id === today.next_lesson);
  const review = data.lessons.find(l => l.id === today.review_lesson);
  return <section className="today-plan" aria-labelledby="today-plan-title"><div className="section-heading"><div><span className="eyebrow">ONE CONNECTED JOURNEY</span><h2 id="today-plan-title">A little plan for today.</h2></div><span className="gentle-label">Suggestions, never a daily limit</span></div><div className="today-cards">
    <button className="today-card suggested" onClick={() => next ? onOpen(next.id) : onPaths()}><span className="tiny-label"><Sprout size={13}/> YOUR NEXT STEP</span><h3>{next?.title || 'Your next chapter is growing'}</h3><p>{today.reason}</p><span className="text-button">{next ? `${next.minutes} min · ${next.path === 'coding' ? 'Coding' : next.path === 'systems' ? 'Computer Systems' : 'System Design'}` : 'Explore the roadmap'}<ArrowRight size={15}/></span></button>
    <button className="today-card" onClick={() => review ? onOpen(review.id) : onPaths()}><span className="tiny-label"><RotateCcw size={13}/> A USEFUL REVISIT</span><h3>{review?.concept || 'Give an idea time to settle'}</h3><p>{review ? 'This familiar idea is ready for a spaced review. Try it again before asking for help.' : 'Reviews appear a day after you finish a lesson. You can revisit completed lessons anytime.'}</p><span className="text-button">{review ? 'Take a little review' : 'Browse your paths'}<ArrowRight size={15}/></span></button>
    <button className="today-card" onClick={() => today.project_lesson ? onOpen(today.project_lesson) : onProjects()}><span className="tiny-label"><Lightbulb size={13}/> AN OPTIONAL PROJECT</span><h3>A pocket garden</h3><p>{today.project_lesson ? 'Your Python foundations are ready. Put them together in a small working program.' : 'Build toward a plant-care helper with input, variables, and choices. It’s waiting in Coding.'}</p><span className="text-button">{today.project_lesson ? 'Make something' : 'Visit my projects'}<ArrowRight size={15}/></span></button>
  </div></section>;
}

export function ChapterLessons({chapter, path, data, onOpen}: {chapter: Chapter; path: StudyPath; data: State; onOpen: (id: string) => void}) {
  const lessons = chapter.lesson_ids.map(id => data.lessons.find(l => l.id === id)!).filter(Boolean);
  const Icon = icons[path.id as keyof typeof icons];
  return <section className={'world-card chapter-card tone-' + path.color} aria-label={chapter.name}><div className="world-card-heading"><span className="world-icon"><Icon size={26}/></span><div><span className="tiny-label">{path.name.toUpperCase()} · STARTER CHAPTER</span><h3>{chapter.name}</h3><p>{chapter.description}</p></div><span className="world-fraction">{chapter.completed}<small>/{chapter.total}</small></span></div><div className="world-progress"><span style={{width: `${chapter.total ? chapter.completed / chapter.total * 100 : 0}%`}}/></div>
    {chapter.prerequisites.length > 0 && <div className="foundation-note"><LockKeyhole size={15}/><p>Start with {chapter.prerequisites.map(id => data.lessons.find(l => l.id === id)?.title).join(' and ')}. Those ideas make this chapter easier to follow.</p></div>}
    <div className="path-list">{lessons.map((lesson, i) => <button key={lesson.id} className={'path-lesson ' + (lesson.completed ? 'complete' : lesson.unlocked ? 'current' : 'locked')} disabled={!lesson.unlocked} onClick={() => onOpen(lesson.id)}>
      <span className="path-track"><span className="path-node">{lesson.completed ? <Check size={18}/> : lesson.unlocked ? <Play size={17} fill="currentColor"/> : <LockKeyhole size={15}/>}</span></span>
      <span className="path-info"><span className="lesson-kicker">{lesson.completed ? 'A LITTLE WIN' : lesson.phone_practiced ? 'PRACTICED ON PHONE' : lesson.unlocked ? 'READY WHEN YOU ARE' : `STEP ${String(i + 1).padStart(2, '0')}`}</span><strong>{lesson.title}</strong><small>{lesson.subtitle}</small></span>
      <span className="path-meta">{lesson.completed ? <span className="done-chip">Completed</span> : <><span>{lesson.minutes} min</span><small>+{lesson.xp} XP</small></>}{lesson.unlocked && <ChevronRight size={17}/>}</span>
    </button>)}</div><div className="world-bottom"><Flower2 size={16}/><span>{path.id === 'coding' ? 'Make a pocket garden at the end of this chapter.' : path.id === 'systems' ? 'Connect what you learn to the computer you use every day.' : 'Checked choices and your own reasoning, side by side.'}</span></div>
  </section>;
}

export default function StudyPaths({data, selected, onSelect, onOpen}: {data: State; selected: string; onSelect: (id: string) => void; onOpen: (id: string) => void}) {
  const path = data.study_plan.paths.find(p => p.id === selected) || data.study_plan.paths[0];
  const [showAI, setShowAI] = useState(false);
  const ai = data.study_plan.specialization;
  function select(id: string) { setShowAI(false); onSelect(id); }
  return <><div className="page-intro"><span className="eyebrow">THREE PATHS. ONE GROWING UNDERSTANDING.</span><h1>Find your way.</h1><p>Make things, understand the computer, and learn how the pieces fit together.</p></div>
    <PathCards data={data} onSelect={select}/><div className="path-selector" aria-label="Choose a study path">{data.study_plan.paths.map(p => <button aria-pressed={!showAI && selected === p.id} key={p.id} onClick={() => select(p.id)}>{p.name}</button>)}<button aria-pressed={showAI} onClick={() => setShowAI(true)}><Brain size={16}/> AI / ML specialization</button></div>
    {showAI ? <section className="specialization-detail"><span className="eyebrow">YOUR LONGER-TERM DESTINATION · PLANNED</span><h2>Growing toward AI / ML.</h2><p>{ai.description}</p><div className="ai-readiness"><h3>Your foundation checklist</h3>{ai.readiness.map(r => <div key={r.label}><span className={r.met ? 'readiness-met' : ''}>{r.met ? <Check size={16}/> : <Sprout size={16}/>}</span><p>{r.label}<small>{r.met ? 'Completed' : r.path === 'coding' && r.label.startsWith('Python') ? 'Build this in the Coding path' : 'Preparation chapter planned'}</small></p></div>)}</div><div className="ai-chapters">{ai.chapters.map((c, i) => <div key={c.name}><span>{String(i + 1).padStart(2, '0')}</span><div><h3>{c.name}</h3><p>{c.topics}</p></div><span className="status-tag">Planned</span></div>)}</div><div className="foundation-note"><Lightbulb size={19}/><p>{ai.note}</p></div></section> : <section className="path-detail"><div className="section-heading"><div><span className="eyebrow">{path.question.toUpperCase()}</span><h2>{path.name}</h2></div><span className="status-tag">{path.completed}/{path.total} playable starter lessons</span></div><p className="path-description">{path.description}</p>{path.chapters.map((chapter, i) => chapter.status === 'planned' ? <div className="planned-chapter" key={chapter.id}><span className="chapter-number">{String(i + 1).padStart(2, '0')}</span><div><h3>{chapter.name}</h3><p>{chapter.description}</p><div className="topic-tags">{chapter.topics.map(t => <span key={t}>{t}</span>)}</div></div><span className="status-tag">Planned</span></div> : <ChapterLessons key={chapter.id} chapter={chapter} path={path} data={data} onOpen={onOpen}/>)}</section>}
    {!showAI && <button className="specialization-link" onClick={() => setShowAI(true)}><span className="study-path-icon"><Brain size={25}/></span><div><span className="tiny-label">YOUR SPECIALIZATION · PLANNED</span><h3>And then, AI / ML.</h3><p>See the foundations you’ll need and the chapters ahead.</p></div><ArrowRight size={20}/></button>}
    <p className="roadmap-footnote">Starter chapters are playable now. Chapters marked Planned are a roadmap, not finished courses. Completion records practice; independent understanding grows through later reviews and projects.</p>
  </>;
}
