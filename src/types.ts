export type Page = 'learn' | 'paths' | 'practice' | 'projects' | 'progress' | 'settings';
export type Lesson = {
  id: string; title: string; subtitle: string; concept: string; explanation: string;
  example: string; prediction: string; options: string[]; task: string; starter: string;
  hints: string[]; xp: number; minutes: number; completed: boolean; unlocked: boolean;
  assisted: boolean; due: boolean; review_count: number; sample_input: string; expected_output: string;
  visual: string[]; walkthrough: string[]; runtime?: 'science';
  phone_practiced?: boolean;
  kind: 'code' | 'activity'; path: 'coding' | 'systems' | 'design' | 'ai'; chapter: string; chapter_name: string; prerequisites: string[];
  activity?: {rows: string[]; choices: string[]; reflection: boolean};
};
export type Chapter = {id: string; name: string; description: string; topics: string[]; lesson_ids: string[]; completed: number; total: number; status: 'available' | 'planned' | 'needs-foundation'; prerequisites: string[]};
export type StudyPath = {id: string; name: string; question: string; icon: string; color: string; description: string; chapters: Chapter[]; completed: number; total: number; available: boolean};
export type StudyPlan = {
  paths: StudyPath[];
  today: {next_lesson: string | null; reason: string; review_lesson: string | null; project_lesson: string | null};
  specialization: {id: string; name: string; description: string; status: string; note: string;
    readiness: {label: string; met: boolean; path: string | null}[]; chapters: {name: string; topics: string}[]};
};
export type State = {
  worlds: {id: string; name: string; subtitle: string; icon: string; color: string; available: boolean}[];
  lessons: Lesson[]; xp: number; level: number; completed: number; streak: number;
  next_lesson: string | null; today_completed: number; attempts: number; study_plan: StudyPlan;
  sync_enabled?: boolean;
  badges: {id: string; name: string; description: string; earned: boolean}[];
  recent: {lesson_id: string; title: string; kind: 'code' | 'activity'; created_at: string; passed: boolean}[];
};
export type Auth = {connected: boolean; email?: string; pending: boolean; error?: string; uses_subscription: boolean};
export type Result = {stdout: string; stderr: string; passed?: boolean; feedback?: string; xp_earned?: number; checks?: {name: string; passed: boolean; input: string; expected: string; actual: string}[]};
