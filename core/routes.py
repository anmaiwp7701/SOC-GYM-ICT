from flask import Blueprint, render_template, jsonify, Response
from core.training import api
from core.catalog import MODULES
from repositories import supabase

bp = Blueprint('core', __name__)

@bp.get('/')
def dashboard():
    return render_template('dashboard.html', modules=MODULES)

@bp.get('/stats')
def stats():
    rows = api('GET','gym_attempts',params={'select':'challenge_id,mode,score,hints_used,completed_at','completed_at':'not.is.null','order':'completed_at.desc','limit':'200'})
    return render_template('stats.html', rows=rows)

@bp.get('/healthz')
def health():
    # Liveness chỉ xác nhận Flask phản hồi, không xác nhận database.
    return jsonify(status='ok', version='0.3.0')

@bp.get('/readyz')
def readiness():
    try:
        supabase.call('GET','/auth/v1/settings')
        version = supabase.call('POST','/rest/v1/rpc/soc_gym_readiness',json={})
        if version != '0.3.0':
            raise supabase.SupabaseError(503)
    except supabase.SupabaseError:
        return jsonify(status='not_ready', message='Kiểm tra cấu hình Supabase và migration 004.'), 503
    return jsonify(status='ready', version='0.3.0', scope='auth_and_data_api')


@bp.get('/favicon.ico')
def favicon():
    return Response(status=204)
