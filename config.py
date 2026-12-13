"""Cấu hình môi trường; production luôn đóng mặc định."""
import os
import secrets
import re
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
    url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
    key = os.getenv("SUPABASE_PUBLISHABLE_KEY", "").strip()
    if url and not re.fullmatch(r"https://[a-z0-9-]+\.supabase\.co", url):
        raise RuntimeError("SUPABASE_URL không hợp lệ.")
    if key and not key.startswith("sb_publishable_"):
        raise RuntimeError("Chỉ chấp nhận Supabase publishable key.")
    admin_key = os.getenv("SUPABASE_SECRET_KEY", "").strip()
    if admin_key and not admin_key.startswith("sb_secret_"):
        raise RuntimeError("SUPABASE_SECRET_KEY không hợp lệ.")
    return dict(SUPABASE_SECRET_KEY=admin_key, SUPABASE_URL=url, SUPABASE_PUBLISHABLE_KEY=key, APP_ENV=env, SECRET_KEY=secret or secrets.token_hex(32),
                DEBUG=False, SESSION_COOKIE_HTTPONLY=True,
                SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_SECURE=env == 'production',
                MAX_CONTENT_LENGTH=20*1024*1024, PCAP_UPLOAD_ENABLED=False,
                PUBLIC_SIGNUP_ENABLED=False, AI_ENABLED=False)
