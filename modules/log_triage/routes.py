from flask import Blueprint, render_template
from core.training import catalog

bp = Blueprint('log_triage', __name__, url_prefix='/log_triage')

@bp.get('/')
def index():
    # Chỉ hiển thị khung giao diện; chưa mở nghiệp vụ.
    return render_template('catalog.html', title='Log Triage', challenges=catalog('log_triage'))
