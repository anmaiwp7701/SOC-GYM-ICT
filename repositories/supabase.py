"""Truy vấn Supabase bằng JWT của người dùng, không dùng service role."""
from flask import current_app
import requests


class SupabaseError(Exception):
    def __init__(self, status):
        self.status = status
        super().__init__('Không thể xử lý yêu cầu Supabase.')


def configured():
    return bool(current_app.config['SUPABASE_URL'] and current_app.config['SUPABASE_PUBLISHABLE_KEY'])


def call(method, path, token=None, **kwargs):
    if not configured():
        raise SupabaseError(503)
    headers = {'apikey': current_app.config['SUPABASE_PUBLISHABLE_KEY'], 'Accept': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    try:
        response = requests.request(method, current_app.config['SUPABASE_URL'] + path,
                                    headers=headers, timeout=(3, 8), allow_redirects=False, **kwargs)
        if not 200 <= response.status_code < 300:
            raise SupabaseError(response.status_code)
        return response.json() if response.content else None
    except (requests.RequestException, ValueError) as exc:
        raise SupabaseError(503) from exc


def identity(token):
    # Xác thực JWT tại Auth, sau đó đọc quyền hiện tại qua RLS.
    user = call('GET', '/auth/v1/user', token)
    uid = user['id']
    profiles = call('GET', '/rest/v1/profiles', token, params={'select':'id,display_name', 'id':f'eq.{uid}'})
    memberships = call('GET', '/rest/v1/memberships', token, params={'select':'organization_id,role,organizations(name,slug)', 'user_id':f'eq.{uid}'})
    admins = call('GET', '/rest/v1/platform_admins', token, params={'select':'user_id', 'user_id':f'eq.{uid}'})
    memberships = [m for m in memberships if m.get('organizations', {}).get('slug') == 'soc-gym-ict']
    if not profiles or not memberships:
        raise SupabaseError(403)
    return {'id':uid, 'email':user.get('email',''), 'name':profiles[0]['display_name'],
            'memberships':memberships, 'platform_admin':bool(admins)}
