from flask import Blueprint, render_template

bp = Blueprint('mentor', __name__, url_prefix='/mentor')

@bp.get('/')
def index():
    # Chỉ hiển thị khung giao diện; chưa mở nghiệp vụ.
    return render_template('module.html', title='SOC Mentor')
