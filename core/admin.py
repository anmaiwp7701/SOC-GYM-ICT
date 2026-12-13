import re
from flask import Blueprint, abort, current_app, g, render_template, request, redirect, url_for
import requests
from core.auth import check_csrf
from core.training import rpc

bp = Blueprint('admin', __name__, url_prefix='/admin')

@bp.before_request
def admin_guard():
    if not g.identity['platform_admin']:
        abort(403)
    if request.method == 'POST' and not check_csrf():
        abort(400)

@bp.get('/')
def index():
    return render_template('admin.html', users=rpc('gym_users'), create_enabled=bool(current_app.config['SUPABASE_SECRET_KEY']))


def fields():
    name = request.form.get('name','').strip()
    role = request.form.get('role','')
    if not 1 <= len(name) <= 100 or role not in ('analyst','mentor','org_admin'):
        abort(400)
    return name,role

@bp.post('/create')
def create():
    # Secret key used only for Auth Admin API after platform admin check.
    key = current_app.config['SUPABASE_SECRET_KEY']
    if not key:
        abort(503)
    name,role = fields()
    email = request.form.get('email','').strip()
    password = request.form.get('password','')
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or len(email)>254 or not 12<=len(password)<=128:
        abort(400)
    # Verify current privilege at database before privileged Auth operation.
    rpc('gym_users')
    try:
        response = requests.post(current_app.config['SUPABASE_URL']+'/auth/v1/admin/users',
                                 headers={'apikey':key}, json={'email':email,'password':password,'email_confirm':True},
                                 timeout=(3,8),allow_redirects=False)
        if not response.ok:
            current_app.logger.warning('ADMIN_CREATE_FAIL: upstream_status=%s',response.status_code)
            return render_template('admin_error.html', message='Không tạo được Auth user. Kiểm tra email đã tồn tại hoặc cấu hình Secret Key.'), 400
        uid = response.json()['id']
    except (requests.RequestException,ValueError,KeyError):
        abort(503)
    # If membership assignment fails, account stays unassigned and cannot log in.
    rpc('gym_set_user',p_user=uid,p_name=name,p_role=role,p_active=True)
    return redirect(url_for('admin.index'),code=303)

@bp.post('/user/<uuid:ident>')
def update(ident):
    name,role = fields()
    active = request.form.get('active')
    if active not in ('yes','no'):
        abort(400)
    rpc('gym_set_user',p_user=str(ident),p_name=name,p_role=role,p_active=active=='yes')
    return redirect(url_for('admin.index'),code=303)
