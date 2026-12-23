from datetime import timedelta
import json

from backend.curriculum import BY_ID
from backend.database import Progress, Session
from backend.main import now


def passing_grade(item, code):
    return {"passed": True, "checks": [], "stdout": "Hello, Bean!", "stderr": "", "feedback": "It works."}


def test_prerequisites_and_private_answers(client):
    state = client.get('/api/state').json()
    assert state['completed'] == state['xp'] == state['streak'] == 0
    assert state['lessons'][0]['unlocked']
    assert not next(lesson for lesson in state['lessons'] if lesson['id'] == 'variables')['unlocked']
    assert all('tests' not in lesson and 'answer' not in lesson for lesson in state['lessons'])
    assert client.post('/api/lessons/variables/predict', json={'answer': 1}).status_code == 403
    assert client.post('/api/lessons/nope/predict', json={'answer': 0}).status_code == 404


def test_wrong_prediction_does_not_allow_completion(client, monkeypatch):
    def never_run(*args):
        raise AssertionError('Runner must not run without a correct prediction')
    monkeypatch.setattr('backend.main.grade', never_run)
    response = client.post('/api/lessons/hello/submit', json={'code': 'print("Hello, Bean!")', 'prediction': 2})
    assert response.status_code == 400
    assert client.get('/api/state').json()['xp'] == 0


def test_completion_xp_is_idempotent_and_review_is_spaced(client, monkeypatch):
    monkeypatch.setattr('backend.main.grade', passing_grade)
    body = {'code': 'print("Hello, Bean!")', 'prediction': 0, 'assisted': True, 'tz': 'America/Los_Angeles'}
    assert client.post('/api/lessons/hello/submit', json=body).json()['xp_earned'] == 25
    assert client.post('/api/lessons/hello/submit', json=body).json()['xp_earned'] == 0
    state = client.get('/api/state').json()
    assert state['xp'] == 25 and state['completed'] == 1 and state['streak'] == 1
    assert state['lessons'][1]['unlocked'] and state['lessons'][0]['assisted']
    assert state['lessons'][0]['review_count'] == 0
    with Session() as session:
        session.get(Progress, 'hello').due_at = now() - timedelta(minutes=1)
        session.commit()
    client.post('/api/lessons/hello/submit', json=body)
    state = client.get('/api/state').json()
    assert state['lessons'][0]['review_count'] == 1 and not state['lessons'][0]['due']
    assert state['xp'] == 25


def test_wrong_code_does_not_award_xp(client, monkeypatch):
    monkeypatch.setattr('backend.main.grade', lambda *_: {'passed': False, 'checks': [], 'stdout': 'wrong', 'stderr': '', 'feedback': 'Try again'})
    client.post('/api/lessons/hello/submit', json={'code': 'print("wrong")', 'prediction': 0})
    state = client.get('/api/state').json()
    assert state['attempts'] == 1 and state['xp'] == state['completed'] == state['streak'] == 0


def test_runtime_failure_is_not_a_learner_attempt(client, monkeypatch):
    monkeypatch.setattr('backend.main.grade', lambda *_: {'passed': False, 'stdout': '', 'stderr': 'The Python sandbox isn’t ready.'})
    response = client.post('/api/lessons/hello/submit', json={'code': 'print("Hello, Bean!")', 'prediction': 0})
    assert response.status_code == 503
    assert client.get('/api/state').json()['attempts'] == 0


def test_export_contains_evidence_not_credentials(client, monkeypatch):
    monkeypatch.setattr('backend.main.grade', passing_grade)
    client.post('/api/lessons/hello/submit', json={'code': 'print("Hello, Bean!")', 'prediction': 0})
    value = client.get('/api/export').json()
    assert value['format'] == 'tinkerbean-progress'
    assert value['attempts'][0]['code'] == 'print("Hello, Bean!")'
    assert 'token' not in json.dumps(value)


def test_local_origin_and_host_protection(client):
    assert client.post('/api/run', headers={'Origin': 'https://untrusted.example'}, json={'code': 'print(1)'}).status_code == 403
    assert client.post('/api/run', headers={'X-Tinkerbean': ''}, json={'code': 'print(1)'}).status_code == 403
    assert client.get('/api/state', headers={'Host': 'untrusted.example'}).status_code == 400
    assert client.get('/api/state?tz=invalid-zone').status_code == 400


def test_bad_syntax_and_concept_mismatch_never_execute():
    from backend.runner import grade
    assert not grade(BY_ID['hello'], 'print(')['passed']
    result = grade(BY_ID['loops'], 'print("Grow, Bean!\\nGrow, Bean!\\nGrow, Bean!")')
    assert not result['passed'] and 'for loop' in result['feedback']
