from flask import abort, request, current_app


def install_security(app):
    # Phase 01 chưa có xác thực: không cho phép thao tác ghi hoặc upload.
    @app.before_request
    def guard():
        if request.method not in ('GET', 'HEAD', 'OPTIONS'):
            abort(405)
        if current_app.config['APP_ENV'] == 'production' and request.path not in ('/healthz', '/readyz'):
            abort(503)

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
