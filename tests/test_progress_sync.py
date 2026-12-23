from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from backend.curriculum import BY_ID
from backend.main import record_attempt
from backend.sync_listener import SyncListener, sync_listener


def test_paired_phone_checks_python_in_shared_progress_database(client, monkeypatch):
    monkeypatch.setattr(sync_listener, 'token', 'test-pairing')
    monkeypatch.setattr('backend.main.run_python', lambda code, stdin: {'stdout': 'Preview\n', 'stderr': '', 'exit_code': 0})
    monkeypatch.setattr('backend.main.grade', lambda lesson, code: {'passed': code == 'print("Hello, Bean!")', 'stdout': '', 'stderr': ''})
    payload = {'lesson': 'hello', 'prediction': BY_ID['hello']['answer'], 'code': 'print("Hello, Bean!")', 'check': False}
    headers = {'Authorization': 'Bearer test-pairing'}
    with TestClient(sync_listener.app, client=('127.0.0.1', 50000)) as phone:
        assert phone.post('/exercise', json=payload).status_code == 401
        assert phone.post('/exercise', json=payload, headers=headers).json()['stdout'] == 'Preview\n'
        assert client.get('/api/state').json()['completed'] == 0
        assert phone.post('/exercise', json={**payload, 'lesson': 'variables', 'check': True}, headers=headers).status_code == 403
        wrong = phone.post('/exercise', json={**payload, 'code': 'print("wrong")', 'check': True}, headers=headers).json()
        assert not wrong['passed'] and 'completion' not in wrong
        result = phone.post('/exercise', json={**payload, 'check': True}, headers=headers).json()
        assert result['passed'] and result['completion']['xp'] == BY_ID['hello']['xp']
        assert client.get('/api/state').json()['completed'] == 1
        repeated = phone.post('/exercise', json={**payload, 'check': True}, headers=headers).json()
        assert repeated['xp_earned'] == 0
        assert repeated['completion']['xp'] == result['completion']['xp']


def test_two_way_sync_preserves_verified_work_and_deduplicates_activity_xp(client):
    now = datetime.now(timezone.utc)
    today = now.date().isoformat()
    record_attempt(BY_ID['hello'], True, False, today, code='print("Hello, Bean!")')
    record_attempt(BY_ID['computer-parts'], True, False, today)
    sync = SyncListener()
    sync.token = 'test-pairing'
    with TestClient(sync.app, client=('127.0.0.1', 50000)) as phone:
        activity = BY_ID['computer-parts']
        later = (now + timedelta(seconds=2)).isoformat()
        earlier = (now - timedelta(days=1)).isoformat()
        upload = {'version': 1, 'records': {
            'variables': {'prediction': {'answer': BY_ID['variables']['answer'], 'at': now.isoformat()}},
            'computer-parts': {'prediction': {'answer': activity['answer'], 'at': now.isoformat()},
                               'activity': {'answers': activity['activity']['solution'], 'reflection': '', 'at': later}},
        }, 'days': {today: ['variables', 'computer-parts'], earlier[:10]: ['computer-parts']}}
        assert phone.post('/sync', json=upload).status_code == 401
        headers = {'Authorization': 'Bearer test-pairing'}
        response = phone.post('/sync', json=upload, headers=headers)
        assert response.status_code == 200, response.text
        merged = response.json()
        assert set(merged['completed']) == {'hello', 'computer-parts'}
        assert set(merged['days'][today]) == {'hello', 'variables', 'computer-parts'}
        assert merged['completed']['computer-parts']['at'] == merged['records']['computer-parts']['activity']['at']

        upload['records']['computer-parts']['activity']['at'] = earlier
        assert phone.post('/sync', json=upload, headers=headers).json() == merged

        upload['records']['computer-parts']['activity']['answers'] = [9, 9, 9]
        assert phone.post('/sync', json=upload, headers=headers).status_code == 422

    web = client.get('/api/state?tz=UTC').json()
    lessons = {lesson['id']: lesson for lesson in web['lessons']}
    assert lessons['variables']['phone_practiced'] and not lessons['variables']['completed']
    assert web['completed'] == 2
    assert web['xp'] == BY_ID['hello']['xp'] + activity['xp'] + 10
    assert web['streak'] == 2


def test_phone_activity_unlocks_website_lesson_without_an_extra_submission(client):
    now = datetime.now(timezone.utc)
    lesson = BY_ID['computer-parts']
    sync = SyncListener()
    sync.token = 'test-pairing'
    with TestClient(sync.app, client=('127.0.0.1', 50000)) as phone:
        response = phone.post('/sync', headers={'Authorization': 'Bearer test-pairing'}, json={
            'version': 1, 'records': {lesson['id']: {
                'prediction': {'answer': lesson['answer'], 'at': now.isoformat()},
                'activity': {'answers': lesson['activity']['solution'], 'reflection': '', 'at': now.isoformat()},
            }}, 'days': {now.date().isoformat(): [lesson['id']]},
        })
    assert response.status_code == 200, response.text
    lessons = {lesson['id']: lesson for lesson in client.get('/api/state').json()['lessons']}
    assert lessons['computer-parts']['completed']
    assert lessons['program-process']['unlocked']


def test_visual_question_is_available_through_pairing_and_validates_frames(client, monkeypatch):
    from fastapi.responses import StreamingResponse
    import json

    async def fake_models():
        return {'models': [{'id': 'test-model', 'name': 'Test'}]}

    async def fake_tutor(payload):
        assert 'simple words' in payload.question and 'My doubt: Why variables?' in payload.question
        async def chunks():
            yield json.dumps({'delta': json.dumps(['Name → value', 'Read name', 'Use value'])}) + '\n'
        return StreamingResponse(chunks())

    monkeypatch.setattr('backend.main.models', fake_models)
    monkeypatch.setattr('backend.main.tutor', fake_tutor)
    monkeypatch.setattr(sync_listener, 'token', 'test-pairing')
    payload = {'lesson_id': 'hello', 'question': 'Why variables?'}
    assert client.post('/api/visual-tutor', json=payload).json()['frames'][0] == 'Name → value'
    with TestClient(sync_listener.app, client=('127.0.0.1', 50000)) as phone:
        assert phone.post('/visual-tutor', json=payload).status_code == 401
        result = phone.post('/visual-tutor', json=payload, headers={'Authorization': 'Bearer test-pairing'})
        assert result.status_code == 200 and len(result.json()['frames']) == 3
