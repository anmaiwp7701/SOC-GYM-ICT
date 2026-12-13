import pytest
from app import create_app
from repositories import supabase

@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv('APP_ENV','local')
    monkeypatch.setenv('SUPABASE_URL','https://example.supabase.co')
    monkeypatch.setenv('SUPABASE_PUBLISHABLE_KEY','sb_publishable_test')
    monkeypatch.delenv('SUPABASE_SECRET_KEY',raising=False)
    app=create_app({'TESTING':True})
    return app.test_client()


def sign_in(client,monkeypatch,admin=False):
    monkeypatch.setattr(supabase,'call',lambda *a,**k:{'access_token':'test','expires_in':900})
    monkeypatch.setattr(supabase,'identity',lambda t:{'id':'id','name':'Test','memberships':[{'role':'analyst','organizations':{'name':'Test'}}],'platform_admin':admin})
    client.get('/login')
    with client.session_transaction() as s:
        csrf=s['csrf']
    assert client.post('/login',data={'csrf_token':csrf,'email':'test@example.com','password':'example'}).status_code==303
    with client.session_transaction() as s:
        return s['csrf']


def test_admin_forbidden(client,monkeypatch):
    csrf=sign_in(client,monkeypatch)
    assert client.get('/admin/').status_code==403
    assert client.post('/admin/create',data={'csrf_token':csrf}).status_code==403


def test_training_csrf(client,monkeypatch):
    sign_in(client,monkeypatch)
    assert client.post('/training/challenge/LT-001/start',data={'mode':'training'}).status_code==400


def test_training_start(client,monkeypatch):
    csrf=sign_in(client,monkeypatch)
    def call(method,path,token=None,**kwargs):
        assert token=='test'
        assert path.endswith('/gym_start')
        assert kwargs['json']=={'p_challenge':'LT-001','p_mode':'training'}
        return '00000000-0000-0000-0000-000000000001'
    monkeypatch.setattr(supabase,'call',call)
    assert client.post('/training/challenge/LT-001/start',data={'csrf_token':csrf,'mode':'training'}).status_code==303


def test_admin_no_key(client,monkeypatch):
    csrf=sign_in(client,monkeypatch,True)
    assert client.post('/admin/create',data={'csrf_token':csrf}).status_code==503
