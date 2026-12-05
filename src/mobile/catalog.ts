import data from './catalog.json';
import type {StudyPlan, StudyPath} from '../types';
import type {MobileLesson} from './learning';

export const catalog = data as unknown as {version: number; lessons: MobileLesson[]; paths: Omit<StudyPath, 'total' | 'completed' | 'available'>[]; specialization: StudyPlan['specialization']};
