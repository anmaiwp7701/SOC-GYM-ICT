from flask import Blueprint, render_template

bp = Blueprint('network_detective', __name__, url_prefix='/network_detective')

@bp.get('/')
def index():
    # Chỉ hiển thị khung giao diện; chưa mở nghiệp vụ.
    return render_template('module.html', title='Network Detective')
