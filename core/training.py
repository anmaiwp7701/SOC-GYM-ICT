from flask import Blueprint, abort, redirect, render_template, request, url_for
from core.auth import token_from_session, check_csrf
from repositories import supabase

bp = Blueprint('training', __name__, url_prefix='/training')


def api(method, path, **kwargs):
    try:
        return supabase.call(method, '/rest/v1/' + path, token_from_session(), **kwargs)
    except supabase.SupabaseError as exc:
        if exc.status in (400, 409, 422):
            abort(400)
        if exc.status in (401, 403):
            abort(403)
        abort(503)


def rpc(name, **kwargs):
    return api('POST', 'rpc/' + name, json=kwargs)


def catalog(module):
    return api('GET', 'gym_challenges', params={'select':'id,title,difficulty','module':'eq.'+module,'order':'id'})


def one(table, ident):
    rows = api('GET', table, params={'id':'eq.'+str(ident),'select':'*'})
    if not rows:
        abort(404)
    return rows[0]


@bp.get('/challenge/<ident>')
def challenge(ident):
    return render_template('challenge.html', challenge=one('gym_challenges', ident))


@bp.post('/challenge/<ident>/start')
def start(ident):
    if not check_csrf():
        abort(400)
    mode = request.form.get('mode')
    if mode not in ('training','assessment'):
        abort(400)
    attempt = rpc('gym_start', p_challenge=ident, p_mode=mode)
    return redirect(url_for('training.attempt', ident=attempt), code=303)


@bp.get('/attempt/<uuid:ident>')
def attempt(ident):
    a = one('gym_attempts', ident)
    return render_template('attempt.html', a=a, challenge=one('gym_challenges', a['challenge_id']))


@bp.post('/attempt/<uuid:ident>/hint')
def hint(ident):
    if not check_csrf():
        abort(400)
    message = rpc('gym_hint', p_attempt=str(ident))
    a = one('gym_attempts', ident)
    return render_template('attempt.html', a=a, challenge=one('gym_challenges',a['challenge_id']), hint=message)


@bp.post('/attempt/<uuid:ident>/submit')
def submit(ident):
    if not check_csrf():
        abort(400)
    answer = request.form.get('answer','')
    if answer not in ('0','1','2','3'):
        abort(400)
    result = rpc('gym_submit', p_attempt=str(ident), p_answer=int(answer))
    a = one('gym_attempts', ident)
    return render_template('attempt.html', a=a, challenge=one('gym_challenges',a['challenge_id']), result=result)
