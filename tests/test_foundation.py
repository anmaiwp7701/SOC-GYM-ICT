import pytest
from app import create_app
from repositories import supabase


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv('APP_ENV', 'local')
    monkeypatch.setenv('SUPABASE_URL', 'https://example.supabase.co')
    monkeypatch.setenv('SUPABASE_PUBLISHABLE_KEY', 'sb_publishable_test')
    app = create_app({'TESTING': True})
    return app.test_client()


@pytest.mark.parametrize('path', ['/', '/log_triage/', '/rule_gym/', '/network_detective/', '/incident_lab/', '/mentor/', '/stats'])
def test_pages_require_login(client, path):
    assert client.get(path).status_code == 302


def test_health(client, monkeypatch):
    monkeypatch.setattr(supabase, 'call', lambda *a, **k: '0.2.0')
    assert client.get('/healthz').json['version'] == '0.2.0'
    assert client.get('/readyz').status_code == 200


def test_write_disabled(client):
    assert client.post('/network_detective/upload').status_code == 405
    assert client.post('/api/mentor/chat').status_code == 405


def test_headers(client):
    response = client.get('/login')
    assert response.headers['X-Frame-Options'] == 'DENY'
    assert "frame-ancestors 'none'" in response.headers['Content-Security-Policy']


def test_csrf(client):
    assert client.post('/login', data={'email':'x','password':'x'}).status_code == 400
    assert client.post('/logout').status_code == 400


def test_login_logout(client, monkeypatch):
    monkeypatch.setattr(supabase, 'call', lambda *a, **k: {'access_token':'test-jwt','expires_in':3600})
    monkeypatch.setattr(supabase, 'identity', lambda token: {'id':'id','name':'Test','memberships':[{'role':'analyst','organizations':{'name':'Demo'}}],'platform_admin':False})
    client.get('/login')
    with client.session_transaction() as s:
        csrf = s['csrf']
    assert client.post('/login',data={'email':'test@example.com','password':'test','csrf_token':csrf}).status_code == 303
    assert client.get('/').status_code == 200
    with client.session_transaction() as s:
        assert 'test-jwt' not in s['credential']
        csrf = s['csrf']
    assert client.post('/logout',data={'csrf_token':csrf}).status_code == 303
    assert client.get('/').status_code == 302


def test_no_workspace(client, monkeypatch):
    monkeypatch.setattr(supabase, 'call', lambda *a, **k: {'access_token':'test-jwt','expires_in':3600})
    def denied(token):
        raise supabase.SupabaseError(403)
    monkeypatch.setattr(supabase, 'identity', denied)
    client.get('/login')
    with client.session_transaction() as s:
        csrf = s['csrf']
    assert client.post('/login',data={'email':'test@example.com','password':'test','csrf_token':csrf}).status_code == 401
    assert client.get('/').status_code == 302


def test_production_requires_secret(monkeypatch):
    monkeypatch.setenv('APP_ENV', 'production')
    monkeypatch.setenv('FLASK_SECRET_KEY', '')
    with pytest.raises(RuntimeError):
        create_app()
