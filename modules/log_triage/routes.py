from flask import Blueprint, render_template

bp = Blueprint('log_triage', __name__, url_prefix='/log_triage')

@bp.get('/')
def index():
    # Chỉ hiển thị khung giao diện; chưa mở nghiệp vụ.
    return render_template('module.html', title='Log Triage')
