from flask import Blueprint, render_template
from core.training import catalog

bp = Blueprint('rule_gym', __name__, url_prefix='/rule_gym')

@bp.get('/')
def index():
    # Chỉ hiển thị khung giao diện; chưa mở nghiệp vụ.
    return render_template('catalog.html', title='Detection Rule Gym', challenges=catalog('rule_gym'))
