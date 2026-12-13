"""Cấu hình môi trường; production luôn đóng mặc định."""
import os
import secrets
from dotenv import load_dotenv


def get_config():
    # Không ghi secret xuống source code hoặc log.
    load_dotenv()
    env = os.getenv('APP_ENV', 'local').lower()
    if env not in ('local', 'production'):
        raise RuntimeError('APP_ENV không hợp lệ.')
    secret = os.getenv('FLASK_SECRET_KEY', '')
    if env == 'production' and len(secret) < 32:
        raise RuntimeError('Production yêu cầu FLASK_SECRET_KEY tối thiểu 32 ký tự.')
    return dict(APP_ENV=env, SECRET_KEY=secret or secrets.token_hex(32),
                DEBUG=False, SESSION_COOKIE_HTTPONLY=True,
                SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_SECURE=env == 'production',
                MAX_CONTENT_LENGTH=20*1024*1024, PCAP_UPLOAD_ENABLED=False,
                PUBLIC_SIGNUP_ENABLED=False, AI_ENABLED=False)
