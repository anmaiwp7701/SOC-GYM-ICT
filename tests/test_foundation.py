import pytest
from app import create_app

@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv('APP_ENV', 'local')
    return create_app({'TESTING': True}).test_client()

@pytest.mark.parametrize('path', ['/', '/log_triage/', '/rule_gym/', '/network_detective/', '/incident_lab/', '/mentor/', '/stats'])
def test_pages(client, path):
    assert client.get(path).status_code == 200

def test_health(client):
    assert client.get('/healthz').json['status'] == 'ok'
    assert client.get('/readyz').status_code == 503

def test_write_disabled(client):
    assert client.post('/network_detective/upload').status_code == 405
    assert client.post('/api/mentor/chat').status_code == 405

def test_headers(client):
    response = client.get('/')
    assert response.headers['X-Frame-Options'] == 'DENY'
    assert "frame-ancestors 'none'" in response.headers['Content-Security-Policy']

def test_not_found(client):
    assert client.get('/missing').status_code == 404

def test_production_closed(monkeypatch):
    monkeypatch.setenv('APP_ENV', 'production')
    monkeypatch.setenv('FLASK_SECRET_KEY', 'x'*40)
    client = create_app({'TESTING': True}).test_client()
    assert client.get('/').status_code == 503
    assert client.get('/healthz').status_code == 200

def test_production_requires_secret(monkeypatch):
    monkeypatch.setenv('APP_ENV', 'production')
    monkeypatch.setenv('FLASK_SECRET_KEY', '')
    with pytest.raises(RuntimeError):
        create_app()
