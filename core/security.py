from flask import abort, request, current_app
from core.auth import require_identity
from repositories import supabase


def install_security(app):
    # Chỉ endpoint POST được liệt kê mới được phép; mọi trang nghiệp vụ cần danh tính.
    @app.before_request
    def guard():
        if request.method not in ('GET', 'HEAD', 'OPTIONS') and request.endpoint not in ('auth.login','auth.logout','training.start','training.hint','training.submit','admin.create','admin.update'):
            abort(405)
        if request.endpoint in ('core.health','core.readiness','core.favicon','static','auth.login','auth.logout'):
            return None
        # Route không tồn tại không được thay đổi phiên đăng nhập.
        if request.endpoint is None:
            return None
        if not supabase.configured():
            abort(503)
        return require_identity()

    @app.after_request
    def headers(response):
        # CDN chỉ được phép từ jsDelivr; không dùng inline script.
        response.headers['Content-Security-Policy'] = (
            "default-src 'self'; script-src 'self' https://cdn.jsdelivr.net; "
            "style-src 'self' https://cdn.jsdelivr.net; img-src 'self' data:; "
            "object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
        )
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['Referrer-Policy'] = 'no-referrer'
        response.headers['Permissions-Policy'] = 'camera=(), microphone=(), geolocation=()'
        response.headers['Cache-Control'] = 'no-store'
        if current_app.config['APP_ENV'] == 'production':
            response.headers['Strict-Transport-Security'] = 'max-age=31536000'
        return response
