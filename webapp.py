"""Entrada HTTPS para o serviço de demonstração."""
import hmac
import json
import os
import re

from flask import Flask, Response, jsonify, request
from werkzeug.exceptions import HTTPException
import psycopg

import app as core
import postgres


def demo_script():
    source=(core.ROOT/'central.js').read_text(encoding='utf-8')
    icons,rest=source.split('// Início do catálogo local',1)
    _,common=rest.split('// Fim do catálogo local',1)
    return icons+"const cats=['Todos','★ Favoritos'],data=[],base=''"+common


def create_app():
    env=os.environ
    key=env.get('SECRET_KEY','').encode()
    hosts=env.get('ALLOWED_HOSTS','').lower()
    if hosts=='auto':
        hosts=env.get('RENDER_EXTERNAL_HOSTNAME','').lower()
    allowed={h.strip() for h in hosts.split(',')}
    if (env.get('APP_ENV')!='demo' or len(key)<32 or
            env.get('SESSION_COOKIE_SECURE','').lower()!='true' or
            not all(re.fullmatch(r'[a-z0-9][a-z0-9.-]*',h) for h in allowed)):
        raise RuntimeError('Confira ambiente demo, chave, hosts e cookie seguro.')
    script=demo_script()
    url=postgres.database_url()
    try:
        postgres.initialize(url)
    except Exception:
        raise RuntimeError('Falha ao preparar o PostgreSQL da demonstração.') from None
    site=Flask(__name__,static_folder=None)
    site.config.update(DEBUG=False,SECRET_KEY=key,SESSION_COOKIE_SECURE=True,
                       SESSION_COOKIE_SAMESITE='Strict',MAX_CONTENT_LENGTH=3000000)

    def session_id(raw):
        return hmac.digest(key,b'session:'+raw.encode(),'sha256').hex() if raw else ''

    @site.before_request
    def host():
        if request.host.lower() not in allowed:
            return jsonify(error='Host não permitido.'),403

    @site.after_request
    def protect(response):
        response.headers.update({
            'Cache-Control':'no-store','Referrer-Policy':'no-referrer',
            'X-Frame-Options':'DENY','X-Content-Type-Options':'nosniff',
            'Permissions-Policy':'camera=(), microphone=(), geolocation=()',
            'Strict-Transport-Security':'max-age=31536000',
            'Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data: blob:; connect-src 'self'; frame-ancestors 'none'; "
                "base-uri 'none'; object-src 'none'; form-action 'none'"})
        return response

    @site.errorhandler(Exception)
    def failure(exc):
        if isinstance(exc,HTTPException):
            return jsonify(error='Requisição indisponível.'),exc.code
        site.logger.error('Falha na operação (%s)',type(exc).__name__)
        return jsonify(error='Serviço temporariamente indisponível.'),503 if isinstance(exc,psycopg.Error) else 500

    @site.get('/health')
    def health():
        return jsonify(status='ok')

    @site.get('/')
    @site.get('/<file>')
    def frontend(file=''):
        entry=core.STATIC.get('/'+file)
        if not entry:
            return jsonify(error='Arquivo indisponível.'),404
        path,mime=entry
        if path=='central.js':
            return Response(script,mimetype=mime)
        return Response((core.ROOT/path).read_bytes(),mimetype=mime)

    @site.post('/<route>')
    def api(route):
        path='/'+route
        if (request.headers.get('Origin')!='https://'+request.host
                or request.headers.get('X-Central')!='6' or path=='/setup'
                or path in core.BACKUP_ROUTES):
            return jsonify(error='Operação não permitida.'),403
        if request.mimetype!='application/json':
            return jsonify(error='Envie JSON.'),415
        sid=request.cookies.get('__Host-central6','')
        if not re.fullmatch('[a-zA-Z0-9_-]{43}',sid):
            sid=''
        if path not in ('/state','/login'):
            if not sid:
                return jsonify(error='Sessão necessária.'),401
            csrf=request.headers.get('X-CSRF-Token','')
            if not csrf.isascii() or not hmac.compare_digest(csrf,core.csrf_token(sid,key)):
                return jsonify(error='Atualize a página.'),403
        try:
            body=json.loads(request.get_data(),parse_constant=core.invalid_constant)
            if not isinstance(body,dict):
                raise ValueError()
            core.validate_json(body)
            # A tela de entrada nunca oferece cadastro inicial na demonstração.
            # Não abrir uma conexão com o Neon só para identificar um visitante.
            if path=='/state' and not sid:
                return jsonify(first=False,demo=True),401
            with postgres.connect(url) as db:
                status,out=core.action(db,path,body,session_id(sid))
                if '_sid' in out:
                    raw=out['_sid']
                    db.execute('UPDATE sessions SET token=? WHERE token=?',(session_id(raw),raw))
        except (TypeError,ValueError,KeyError,AttributeError,OverflowError,IndexError,
                RecursionError,psycopg.DataError,psycopg.IntegrityError):
            return jsonify(error='Revise os campos informados.'),400
        if path=='/state':
            out['demo']=True
            if status==200:
                out['csrf']=core.csrf_token(sid,key)
        token=out.pop('_sid',None)
        response=jsonify(out)
        if token or (status==200 and path in ('/logout','/password')):
            response.set_cookie('__Host-central6',token or '',secure=True,httponly=True,
                                samesite='Strict',max_age=28800 if token else 0)
        return response,status

    return site
