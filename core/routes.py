from flask import Blueprint, render_template, jsonify
from core.catalog import MODULES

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
    return jsonify(status='ok', version='0.1.0')

@bp.get('/readyz')
def readiness():
    return jsonify(status='not_ready', message='Chưa tích hợp Supabase và xác thực.'), 503
