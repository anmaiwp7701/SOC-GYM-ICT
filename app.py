from flask import Flask, render_template
from config import get_config
from core.catalog import MODULES
from core.security import install_security
from core.auth import bp as auth_bp, csrf_token
from core.training import bp as training_bp
from core.admin import bp as admin_bp
from core.routes import bp as core_bp
from modules.log_triage.routes import bp as log_bp
from modules.rule_gym.routes import bp as rule_bp
from modules.network_detective.routes import bp as network_bp
from modules.incident_lab.routes import bp as incident_bp
from mentor.routes import bp as mentor_bp


def create_app(test_config=None):
    # Factory giúp kiểm thử từng môi trường mà không khởi động server.
    app = Flask(__name__)
    app.config.update(get_config())
    if test_config:
        app.config.update(test_config)
    install_security(app)
    for bp in (auth_bp, core_bp, log_bp, rule_bp, network_bp, incident_bp, mentor_bp, training_bp, admin_bp):
        app.register_blueprint(bp)
    app.jinja_env.globals['navigation'] = MODULES
    app.jinja_env.globals['csrf_token'] = csrf_token
    messages = {400:'Yêu cầu không hợp lệ.', 403:'Không có quyền truy cập.',
                404:'Không tìm thấy trang.', 405:'Phương thức chưa được phép.',
                413:'Dữ liệu vượt giới hạn.', 500:'Lỗi nội bộ máy chủ.',
                503:'Ứng dụng hoặc Supabase chưa sẵn sàng.'}
    def handle_error(error):
        code = error.code
        return render_template('error.html', code=code, message=messages[code]), code
    for code in messages:
        app.register_error_handler(code, handle_error)
    return app


if __name__ == '__main__':
    app = create_app()
    if app.config['APP_ENV'] != 'local':
        raise SystemExit('Không chạy development server trong production.')
    app.run(host='127.0.0.1', port=5000, debug=False)
