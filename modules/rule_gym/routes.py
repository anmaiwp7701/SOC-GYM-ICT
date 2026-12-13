from flask import Blueprint, render_template

bp = Blueprint('rule_gym', __name__, url_prefix='/rule_gym')

@bp.get('/')
def index():
    # Chỉ hiển thị khung giao diện; chưa mở nghiệp vụ.
    return render_template('module.html', title='Detection Rule Gym')
