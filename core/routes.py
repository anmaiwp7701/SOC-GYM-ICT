from flask import Blueprint, render_template, jsonify, Response
from core.catalog import MODULES
from repositories import supabase

bp = Blueprint('core', __name__)

@bp.get('/')
def dashboard():
    return render_template('dashboard.html', modules=MODULES)

@bp.get('/stats')
def stats():
    return render_template('stats.html')

@bp.get('/healthz')
def health():
    # Liveness chỉ xác nhận Flask phản hồi, không xác nhận database.
    return jsonify(status='ok', version='0.2.2')

@bp.get('/readyz')
def readiness():
    try:
        supabase.call('GET','/auth/v1/settings')
        version = supabase.call('POST','/rest/v1/rpc/soc_gym_readiness',json={})
        if version != '0.2.0':
            raise supabase.SupabaseError(503)
    except supabase.SupabaseError:
        return jsonify(status='not_ready', message='Kiểm tra cấu hình Supabase và migration 003.'), 503
    return jsonify(status='ready', version='0.2.2', scope='auth_and_data_api')


@bp.get('/favicon.ico')
def favicon():
    return Response(status=204)
