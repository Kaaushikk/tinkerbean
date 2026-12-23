from datetime import datetime, timedelta
import json

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text

from backend.curriculum import BY_ID, LESSONS, PYTHON_IDS
from backend.database import Progress, Session
from backend.main import now
from backend.study_plan import build_plan


def finish(id):
    with Session() as session:
        session.add(Progress(lesson_id=id, completed_at=now(), due_at=now() + timedelta(days=1), assisted=False, xp=BY_ID[id]['xp'], review_count=0))
        session.commit()


def test_all_paths_have_playable_chapters_and_keep_answers_private(client):
    state = client.get('/api/state').json()
    plan = state['study_plan']
    assert [p['id'] for p in plan['paths']] == ['coding', 'systems', 'design', 'ai']
    assert sum(p['total'] for p in plan['paths']) == len(LESSONS) == len(state['lessons'])
    assert all(ch['total'] > 0 for p in plan['paths'] for ch in p['chapters'])
    assert plan['specialization']['status'] == 'available'
    assert plan['paths'][0]['chapters'][1]['status'] == 'needs-foundation'
    assert plan['paths'][2]['chapters'][0]['status'] == 'needs-foundation'
    for lesson in state['lessons']:
        if lesson['kind'] == 'activity':
            assert 'solution' not in lesson['activity'] and 'feedback' not in lesson['activity']


def test_systems_can_start_in_parallel_but_design_checks_cross_path_prerequisites(client):
    assert client.post('/api/lessons/computer-parts/predict', json={'answer': 1}).json()['correct']
    assert client.post('/api/lessons/design-needs/predict', json={'answer': 2}).status_code == 403
    finish('hello')
    assert client.post('/api/lessons/design-needs/predict', json={'answer': 2}).status_code == 403
    finish('computer-parts')
    assert client.post('/api/lessons/design-needs/predict', json={'answer': 2}).json()['correct']
    assert client.post('/api/lessons/design-roles/predict', json={'answer': 1}).status_code == 403


def test_today_connects_subjects_and_does_not_require_finishing_systems_for_ai():
    assert build_plan(set(), set())['today']['next_lesson'] == 'hello'
    assert build_plan({'hello'}, set())['today']['next_lesson'] == 'computer-parts'
    assert build_plan({'hello', 'computer-parts'}, set())['today']['next_lesson'] == 'variables'
    assert build_plan(set(PYTHON_IDS), {'hello'})['today']['review_lesson'] == 'hello'
    readiness = build_plan(set(PYTHON_IDS), set())['specialization']['readiness']
    assert readiness[0]['met'] and not readiness[1]['met']
    assert not any('Operating' in r['label'] or 'System Design' in r['label'] for r in readiness)
    assert build_plan({l['id'] for l in LESSONS}, set())['today']['next_lesson'] is None


def test_activity_grading_is_server_checked_and_xp_only_awarded_once(client):
    body = {'answers': [0, 0, 0], 'prediction': 1}
    result = client.post('/api/activities/computer-parts/submit', json=body).json()
    assert not result['passed'] and result['xp_earned'] == 0
    body['answers'] = [2, 1, 0]
    result = client.post('/api/activities/computer-parts/submit', json=body).json()
    assert result['passed'] and result['xp_earned'] == 20
    assert client.post('/api/activities/computer-parts/submit', json=body).json()['xp_earned'] == 0
    state = client.get('/api/state').json()
    assert state['study_plan']['paths'][1]['completed'] == 1 and state['xp'] == 20
    assert not state['badges'][1]['earned']


def test_activity_cannot_bypass_prediction_shape_or_submission_type(client):
    assert client.post('/api/activities/computer-parts/submit', json={'answers': [2, 1, 0], 'prediction': 0}).status_code == 400
    assert client.post('/api/activities/computer-parts/submit', json={'answers': [2], 'prediction': 1}).status_code == 400
    assert client.post('/api/activities/computer-parts/submit', json={'answers': [2, 1, 90], 'prediction': 1}).status_code == 400
    assert client.post('/api/lessons/computer-parts/submit', json={'code': 'print(1)', 'prediction': 1}).status_code == 400
    assert client.post('/api/activities/hello/submit', json={'answers': [0], 'prediction': 0}).status_code == 400
    assert client.get('/api/state').json()['attempts'] == 0


def test_design_reflection_is_saved_without_claiming_it_was_graded(client):
    finish('hello'); finish('computer-parts')
    body = {'answers': [0, 1, 2], 'prediction': 2, 'reflection': 'short'}
    assert client.post('/api/activities/design-needs/submit', json=body).status_code == 400
    body['reflection'] = 'Saved habits should survive closing and reopening the app.'
    result = client.post('/api/activities/design-needs/submit', json=body).json()
    assert result['passed'] and result['reflection_graded'] is False
    exported = client.get('/api/export').json()
    response = json.loads(exported['attempts'][0]['response'])
    assert response['reflection'] == body['reflection'] and not response['reflection_graded']
    assert exported['attempts'][0]['code'] == ''


def test_sequencing_checks_each_step_and_unlocks_only_its_followup(client):
    finish('computer-parts')
    wrong = client.post('/api/activities/program-process/submit', json={'answers': [0, 1, 2, 3], 'prediction': 0}).json()
    assert not wrong['passed']
    right = client.post('/api/activities/program-process/submit', json={'answers': [1, 2, 3, 0], 'prediction': 0}).json()
    assert right['passed']
    assert client.get('/api/state').json()['study_plan']['paths'][1]['completed'] == 2


def test_additive_migration_preserves_existing_progress_and_attempts(monkeypatch, tmp_path):
    import backend.database
    migration_engine = create_engine('sqlite:///' + str(tmp_path / 'migration.db').replace('\\', '/'))
    monkeypatch.setattr(backend.database, 'engine', migration_engine)
    config = Config('alembic.ini')
    command.upgrade(config, '0001')
    with migration_engine.begin() as conn:
        conn.execute(text("INSERT INTO progress (lesson_id, completed_at, due_at, assisted, xp, review_count) VALUES ('hello', '2026-11-01 12:00:00', '2026-11-02 12:00:00', 0, 25, 2)"))
        conn.execute(text("INSERT INTO attempts (lesson_id, created_at, local_day, passed, assisted, code) VALUES ('hello', '2026-11-01 12:00:00', '2026-11-01', 1, 0, 'original learner code')"))
    command.upgrade(config, 'head')
    with migration_engine.connect() as conn:
        assert conn.execute(text('SELECT xp, review_count FROM progress')).one() == (25, 2)
        assert conn.execute(text('SELECT code, response FROM attempts')).one() == ('original learner code', None)
    assert 'response' in {c['name'] for c in inspect(migration_engine).get_columns('attempts')}
    migration_engine.dispose()


def test_entire_catalog_has_a_valid_interleaved_completion_sequence():
    completed = set()
    assert len(BY_ID) == len(LESSONS)
    assert len(LESSONS) >= 140
    for expected in LESSONS:
        recommendation = build_plan(completed, set())['today']['next_lesson']
        assert recommendation == expected['id']
        assert set(expected['prerequisites']) <= completed
        assert expected['visual'] and expected['walkthrough']
        assert 0 <= expected['answer'] < len(expected['options'])
        if expected['kind'] == 'activity':
            exercise = expected['activity']
            assert len(exercise['rows']) == len(exercise['solution']) <= 8
            assert all(0 <= x < len(exercise['choices']) for x in exercise['solution'])
        else:
            assert len(expected['tests']) >= 1
        completed.add(recommendation)
    assert build_plan(completed, set())['today']['next_lesson'] is None
