import base64
import hashlib
import json
import time
from urllib.parse import parse_qs, urlparse

import httpx
import pytest
from backend.auth import ChatGPTConnection, SignInError


def test_authorization_is_bound_to_attempt_and_loopback(monkeypatch, tmp_path):
    monkeypatch.setattr('backend.auth.DATA', tmp_path)
    connection = ChatGPTConnection()
    url = connection.begin('http://127.0.0.1:8741')
    query = parse_qs(urlparse(url).query)
    assert url.startswith('https://auth.openai.com/api/accounts/authorize?')
    assert query['client_id'] == ['dynamic_agent_client']
    assert query['agent_name_hint'] == ['Tinkerbean']
    assert query['redirect_uri'] == ['http://127.0.0.1:8741/auth/callback']
    assert 'chatgpt.tokens.use.direct' in query['scope'][0]
    digest = base64.urlsafe_b64encode(hashlib.sha256(connection.pending['verifier'].encode()).digest()).decode().rstrip('=')
    assert query['code_challenge'] == [digest]
    assert connection.pending['nonce'] != connection.pending['state']
    first_host = connection.metadata()['host_id']
    connection.begin('http://127.0.0.1:8741')
    assert connection.metadata()['host_id'] == first_host
    assert 'access_token' not in (tmp_path / 'connection.json').read_text()


def test_invalid_callback_state_fails_before_network(monkeypatch, tmp_path):
    import asyncio
    monkeypatch.setattr('backend.auth.DATA', tmp_path)
    connection = ChatGPTConnection()
    connection.begin('http://127.0.0.1:8741')
    with pytest.raises(SignInError, match='doesn’t match'):
        asyncio.run(connection.finish({'state': 'wrong', 'code': 'should-not-exchange'}))


def test_missing_dynamic_client_never_exchanges_code(monkeypatch, tmp_path):
    import asyncio
    monkeypatch.setattr('backend.auth.DATA', tmp_path)
    connection = ChatGPTConnection()
    connection.begin('http://127.0.0.1:8741')
    with pytest.raises(SignInError, match='registering'):
        asyncio.run(connection.finish({'state': connection.pending['state'], 'code': 'test-code'}))


def test_disconnected_tutor_has_no_paid_fallback(client, monkeypatch):
    monkeypatch.setattr('backend.auth.keyring.get_password', lambda *_: None)
    assert client.get('/api/auth/status').json()['connected'] is False
    response = client.post('/api/tutor', json={'lesson_id': 'hello', 'question': 'Help', 'model': 'test', 'code': ''})
    assert response.status_code == 401
    assert 'Connect your ChatGPT plan' in response.json()['detail']


def test_refresh_is_serialized_and_rotates_os_credentials(monkeypatch, tmp_path):
    import asyncio
    monkeypatch.setattr('backend.auth.DATA', tmp_path)
    connection = ChatGPTConnection()
    connection.save_metadata({'host_id': 'test-host', 'client_id': 'oaiapp_test'})
    saved = {'access_token': 'old-test-access', 'refresh_token': 'old-test-refresh', 'scope': 'chatgpt.tokens.use.direct', 'expires_at': 0}
    calls = []
    monkeypatch.setattr(connection, 'credential', lambda *_: dict(saved))
    def store(name, value):
        saved.clear(); saved.update(value)
    monkeypatch.setattr('backend.auth.save_credential', store)
    class FakeClient:
        async def __aenter__(self): return self
        async def __aexit__(self, *args): pass
        async def post(self, url, data):
            calls.append(data)
            return httpx.Response(200, json={'access_token': 'new-test-access', 'refresh_token': 'new-test-refresh', 'expires_in': 3600})
    monkeypatch.setattr('backend.auth.httpx.AsyncClient', lambda **_: FakeClient())
    async def refresh_twice():
        return await asyncio.gather(connection.access_token(), connection.access_token())
    assert asyncio.run(refresh_twice()) == ['new-test-access', 'new-test-access']
    assert len(calls) == 1 and calls[0]['client_id'] == 'oaiapp_test'
    assert saved['refresh_token'] == 'new-test-refresh'


def test_large_credentials_are_encrypted_and_only_short_key_reaches_os_store(monkeypatch, tmp_path):
    from backend.auth import save_credential, delete_credential, credential_path
    monkeypatch.setattr('backend.auth.DATA', tmp_path)
    vault = {}
    monkeypatch.setattr('backend.auth.keyring.get_password', lambda s, u: vault.get(u))
    monkeypatch.setattr('backend.auth.keyring.set_password', lambda s, u, p: vault.update({u: p}))
    monkeypatch.setattr('backend.auth.keyring.delete_password', lambda s, u: vault.pop(u))
    connection = ChatGPTConnection()
    connection.save_metadata({'host_id': 'test', 'client_id': 'oaiapp_test'})
    tokens = {'access_token': 'test-token-' + 'a' * 5000, 'refresh_token': 'test-refresh', 'scope': 'chatgpt.tokens.use.direct'}
    save_credential('oaiapp_test', tokens)
    assert len(vault['oaiapp_test']) < 100
    assert b'test-token' not in credential_path('oaiapp_test').read_bytes()
    assert connection.credential() == tokens
    delete_credential('oaiapp_test')
    assert connection.credential() is None


@pytest.mark.parametrize('invalid', ['', 'nonce', 'audience', 'issuer', 'expired', 'scope'])
def test_callback_verifies_signed_identity_before_storing_connection(monkeypatch, tmp_path, invalid):
    import asyncio
    from cryptography.hazmat.primitives.asymmetric import rsa
    import jwt
    from types import SimpleNamespace
    monkeypatch.setattr('backend.auth.DATA', tmp_path)
    connection = ChatGPTConnection()
    connection.begin('http://127.0.0.1:8741')
    pending = dict(connection.pending)
    private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    claims = {'iss': 'https://auth.openai.com', 'aud': 'oaiapp_test', 'exp': time.time() + 300,
              'sub': 'test-subject', 'nonce': pending['nonce'], 'email': 'test@example.invalid'}
    if invalid == 'nonce': claims['nonce'] = 'wrong'
    if invalid == 'audience': claims['aud'] = 'different-client'
    if invalid == 'issuer': claims['iss'] = 'https://different.example.invalid'
    if invalid == 'expired': claims['exp'] = time.time() - 60
    tokens = {'id_token': jwt.encode(claims, private, algorithm='RS256'), 'access_token': 'test-access',
              'refresh_token': 'test-refresh', 'scope': 'openid' if invalid == 'scope' else 'openid chatgpt.tokens.use.direct', 'expires_in': 3600}
    class FakeClient:
        async def __aenter__(self): return self
        async def __aexit__(self, *args): pass
        async def post(self, url, data):
            assert data['code_verifier'] == pending['verifier']
            assert data['redirect_uri'] == pending['redirect']
            assert data['client_id'] == 'oaiapp_test'
            return httpx.Response(200, json=tokens)
    async def discovery(): return {'jwks_uri': 'https://auth.openai.com/test-jwks'}
    monkeypatch.setattr(connection, 'discovery', discovery)
    monkeypatch.setattr('backend.auth.httpx.AsyncClient', lambda **_: FakeClient())
    monkeypatch.setattr('backend.auth.jwt.PyJWKClient', lambda _: SimpleNamespace(get_signing_key_from_jwt=lambda _: SimpleNamespace(key=private.public_key())))
    stored = []
    monkeypatch.setattr('backend.auth.save_credential', lambda c, t: stored.append((c, t)))
    query = {'state': pending['state'], 'client_id': 'oaiapp_test', 'code': 'test-code'}
    if invalid:
        with pytest.raises(SignInError): asyncio.run(connection.finish(query))
        assert stored == [] and connection.metadata().get('subject') is None
    else:
        assert asyncio.run(connection.finish(query)) == 'http://127.0.0.1:8741'
        assert stored[0][0] == 'oaiapp_test'
        assert connection.metadata()['subject'] == 'test-subject'
        assert 'test-access' not in (tmp_path / 'connection.json').read_text()
