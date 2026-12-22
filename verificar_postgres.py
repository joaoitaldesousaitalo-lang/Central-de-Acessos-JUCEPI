"""Teste de integração. Requer cluster local vazio e descartável."""
import os
import secrets
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from psycopg.conninfo import conninfo_to_dict
import administrar
import agenda
import app
import migrar
import postgres
import webapp


def run(url):
    options=conninfo_to_dict(url)
    if options['host']!='127.0.0.1' or options.get('hostaddr') or not __debug__:
        raise RuntimeError('Use PostgreSQL local descartável e verificação de asserções.')
    with postgres.connect(url) as db:
        if db.execute("SELECT 1 FROM pg_namespace WHERE nspname IN ('jucepi_demo','jucepi_validacao')").fetchone():
            raise RuntimeError('É necessário um banco vazio.')
    env=dict(APP_ENV='demo',SECRET_KEY=secrets.token_hex(32),ALLOWED_HOSTS='auto',
             RENDER_EXTERNAL_HOSTNAME='demo.example',
             SESSION_COOKIE_SECURE='true')
    with patch.dict(os.environ,env),patch.object(postgres,'database_url',return_value=url):
        def client():
            return webapp.create_app().test_client()
        browser=client()
        origin='https://demo.example'
        assert browser.get('/health',base_url=origin).json=={'status':'ok'}
        assert browser.get('/health').status_code==403
        assert '.gov.br' not in browser.get('/central.js',base_url=origin).text
        for file in ('/','/central.js','/indicadores.js','/central.css','/indicadores.css'):
            assert browser.get(file,base_url=origin).status_code==200
        for file in ('/app.py','/.env','/central.sqlite3','/postgres_001.sql'):
            assert browser.get(file,base_url=origin).status_code==404
        headers={'Origin':origin,'X-Central':'6'}
        actor=''
        def post(route,status=200,**body):
            r=browser.post('/'+route,base_url=origin,headers=headers,json=dict(body,actor=actor))
            assert r.status_code==status,(route,r.status_code,status)
            if route=='login' and status==200:
                cookie=r.headers['Set-Cookie']
                assert all(k in cookie for k in ('HttpOnly','Secure','SameSite=Strict'))
            return r.json

        with patch.object(postgres,'connect',side_effect=AssertionError('Conexão desnecessária')):
            assert post('state',401)==dict(first=False,demo=True)
        post('setup',403)
        post('directory',401)
        password=secrets.token_urlsafe(24)
        administrar.create(url,'operador',password)
        try:
            administrar.create(url,'outro',password)
        except RuntimeError:
            pass
        else:
            raise AssertionError()
        def login(name):
            nonlocal actor
            actor=name
            post('login',name=name,password=password)
            state=post('state')
            headers['X-CSRF-Token']=state['csrf']
            return state
        state=login('operador')
        with patch.dict(headers,{'X-CSRF-Token':''}):
            post('directory',403)
        with patch.dict(headers,{'Origin':'https://other.example'}):
            post('state',403)
        post('backup-list',403)
        post('sector',label='Unidade de teste',position=3)
        post('register',name='servidor',role='servidor',password=password,sector=1)
        post('register',name='gestor',role='gestor',password=password,sector=1)
        assert len(post('directory')['users'])==3
        catalog=state['catalog']
        catalog['groups'].append('Teste')
        catalog['rows'].append(['Teste','',3,'https://example.net/',catalog['rows'][0][4]])
        keys=state['systemIds']+[secrets.token_hex(16)]
        prefs=dict(stars=['https://example.net/'],dark=True,clicks=[dict(title='Teste',at=1000)])
        post('save',catalog=catalog,rev=state['rev'],systemIds=keys,prefs=prefs,click=keys[-1])
        post('create-post',post=dict(title='Teste',description='Aviso',category='Evento',
             priority=1,pinned=True,published=1,expires=None))
        post('read',all=True)
        post('event-create',event=dict(title='Teste',category=agenda.CATEGORIES[0],scope='sector',
            sector=1,priority=1,start='2028-02-01T10:00',finish='2028-02-01T11:00',reminders=[60]))
        assert post('indicators')['clicks']==1
        post('logout')
        post('state',401)
        browser=client()
        state=login('operador')
        assert state['catalog']==catalog and state['prefs']==prefs and state['agenda']['events']
        assert len(state['posts'])==2 and all(p['read'] for p in state['posts'])
        post('logout')
        login('gestor')
        assert post('indicators')['sector']==1
        post('indicators',403,sector=2)
        post('directory',403)
        post('logout')
        assert not any(p['read'] for p in login('servidor')['posts'])
        post('indicators',403)
        post('register',403)
        post('create-post',403)
        post('profile',403,role='admin')
        post('profile',full_name='Pessoa fictícia')
        post('logout')
        for _ in range(10):
            post('login',401,name='servidor',password=secrets.token_urlsafe(18))
        post('login',429,name='servidor',password=password)
        with patch.object(app,'action',side_effect=RuntimeError()):
            assert set(post('login',500))=={'error'}
        print('Flask, sessão, perfis, catálogo, agenda, avisos, indicadores e reinício OK')

    with tempfile.TemporaryDirectory() as temp,patch.object(app,'DB',Path(temp)/'teste.sqlite3'):
        app.init()
        with closing(sqlite3.connect(app.DB)) as source:
            with source:
                assert app.action(source,'/setup',dict(name='teste',password=password),'')[0]==200
            counts=migrar.validate(source)
            migrar.transfer(source,counts,url)
        with postgres.connect(url,migrar.STAGE) as db:
            assert app.action(db,'/login',dict(name='teste',password=password),'')[0]==200
        migrar.revert(url)
        with postgres.connect(url) as db:
            assert not db.execute("SELECT 1 FROM pg_namespace WHERE nspname='jucepi_validacao'").fetchone()
            assert db.execute('SELECT count(*) FROM users').fetchone()==(3,)
        print('Migração, autenticação migrada e reversão isolada OK')
