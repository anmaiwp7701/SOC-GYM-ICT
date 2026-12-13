from flask import Blueprint, render_template

bp = Blueprint('incident_lab', __name__, url_prefix='/incident_lab')

@bp.get('/')
def index():
    # Chỉ hiển thị khung giao diện; chưa mở nghiệp vụ.
    return render_template('module.html', title='Incident Lab')
