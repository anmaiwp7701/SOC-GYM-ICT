"""Phiên đăng nhập ngắn hạn, cookie mã hóa; không lưu mật khẩu hoặc refresh token."""
import base64
import hashlib
import hmac
import secrets
import time
from cryptography.fernet import Fernet, InvalidToken
from flask import Blueprint, abort, current_app, g, redirect, render_template, request, session, url_for
from repositories import supabase

bp = Blueprint('auth', __name__)


def cipher():
    key = hmac.new(current_app.secret_key.encode(), b'soc-gym/auth-cookie/v1', hashlib.sha256).digest()
    return Fernet(base64.urlsafe_b64encode(key))


def csrf_token():
    if 'csrf' not in session:
        session['csrf'] = secrets.token_urlsafe(32)
    return session['csrf']


def check_csrf():
    expected = session.get('csrf', '')
    supplied = request.form.get('csrf_token', '')
    if not expected or not hmac.compare_digest(expected.encode(), supplied.encode()):
        abort(400)


def token_from_session():
    try:
        if time.time() >= session.get('expires', 0):
            return None
        return cipher().decrypt(session.get('credential','').encode(), ttl=900).decode()
    except (InvalidToken, ValueError, TypeError):
        return None


@bp.route('/login', methods=['GET','POST'])
def login():
    if not supabase.configured():
        abort(503)
    if request.method == 'GET':
        return render_template('login.html')
    check_csrf()
    email = request.form.get('email','').strip()
    password = request.form.get('password','')
    if not email or len(email)>254 or not password or len(password)>1024:
        abort(400)
    try:
        data = supabase.call('POST','/auth/v1/token?grant_type=password', json={'email':email,'password':password})
        token = data['access_token']
        identity = supabase.identity(token)
        if not identity['memberships']:
            abort(403)
        duration = min(900, int(data.get('expires_in', 0)))
        if duration <= 0:
            abort(503)
        encrypted = cipher().encrypt(token.encode()).decode()
        if len(encrypted)>2900:
            abort(503)
    except (KeyError, TypeError, ValueError):
        abort(503)
    except supabase.SupabaseError as exc:
        if exc.status in (400,401,403,422):
            return render_template('login.html', error='Thông tin đăng nhập không hợp lệ hoặc chưa được cấp workspace.'), 401
        if exc.status == 429:
            return render_template('login.html', error='Quá nhiều lần đăng nhập. Vui lòng thử lại sau.'), 429
        abort(503)
    session.clear()
    session['credential'] = encrypted
    session['expires'] = int(time.time()) + duration
    csrf_token()
    return redirect(url_for('core.dashboard'), code=303)


@bp.post('/logout')
def logout():
    check_csrf()
    token = token_from_session()
    session.clear()
    if token:
        try:
            supabase.call('POST','/auth/v1/logout?scope=local',token)
        except supabase.SupabaseError:
            current_app.logger.warning('Không thể kết thúc phiên tại Supabase; cookie đã được xóa.')
    return redirect(url_for('auth.login'), code=303)


def require_identity():
    token = token_from_session()
    if not token:
        session.clear()
        return redirect(url_for('auth.login'))
    try:
        g.identity = supabase.identity(token)
    except (KeyError, TypeError, ValueError):
        abort(503)
    except supabase.SupabaseError as exc:
        if exc.status == 401:
            session.clear()
            return redirect(url_for('auth.login'))
        if exc.status == 403:
            session.clear()
            abort(403)
        abort(503)
