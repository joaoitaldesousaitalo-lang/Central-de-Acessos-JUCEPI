"""Testes HTTP e de recuperação sem conexão com o banco da instalação."""
import http.client
import json
import secrets
import sqlite3
import threading
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import app
import backups


class CentralLocal(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.path = Path(folder) / 'isolado.sqlite3'
        self.enterContext(patch.object(app, 'DB', self.path))
        self.enterContext(patch.object(backups, 'folder', lambda p: p.parent/'backups'))
        app.init()
        server = self.enterContext(app.ThreadingHTTPServer(('127.0.0.1', 0), app.Handler))
        self.enterContext(patch.object(app, 'HOST', '127.0.0.1:'+str(server.server_port)))
        worker = threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True)
        worker.start()
        self.addCleanup(server.shutdown)
        self.password = secrets.token_urlsafe(18)
        self.actor = 'admin'
        self.cookie = self.csrf = ''
        self.login('setup')

    def request(self, path, expected=200, headers=None, **fields):
        params = {'Origin':'http://'+app.HOST, 'Content-Type':'application/json',
                  'X-Central':'6', 'Cookie':self.cookie, 'X-CSRF-Token':self.csrf}
        params.update(headers or {})
        with closing(http.client.HTTPConnection(app.HOST, timeout=10)) as conn:
            conn.request('POST','/'+path,json.dumps(dict(actor=self.actor,**fields)),params)
            response=conn.getresponse()
            result=json.loads(response.read())
            self.assertEqual(response.status, expected, (path,result.get('error')))
            if response.getheader('Set-Cookie'):
                self.assertIn('HttpOnly', response.getheader('Set-Cookie'))
                self.assertIn('SameSite=Strict', response.getheader('Set-Cookie'))
                self.cookie=response.getheader('Set-Cookie').split(';')[0]
            return result

    def login(self, route='login'):
        self.request(route,name=self.actor,password=self.password)
        self.csrf=self.request('state')['csrf']

    def test_login_logout_limite_e_csrf(self):
        self.request('profile',403,headers={'X-CSRF-Token':''})
        self.request('profile',403,headers={'Origin':'https://example.invalid'})
        self.request('profile',415,headers={'Content-Type':'text/plain'})
        self.request('logout')
        self.request('state',401)
        self.login()
        self.request('logout')
        with closing(sqlite3.connect(self.path)) as db,db:
            db.executemany('INSERT INTO failures VALUES(?)',[(int(app.time.time()),)]*9)
        self.request('login',401,name=self.actor,password=secrets.token_urlsafe(18))
        self.request('login',429,name=self.actor,password=self.password)

    def test_arquivos_e_cabecalhos(self):
        for path in ['/', '/central.css', '/indicadores.js', '/central.js',
                     '/central.sqlite3', '/backups.py', '/.env.example']:
            with closing(http.client.HTTPConnection(app.HOST,timeout=5)) as conn:
                conn.request('GET',path)
                response=conn.getresponse()
                self.assertEqual(response.status,200 if path in app.STATIC else 404)
                self.assertEqual(response.getheader('X-Content-Type-Options'),'nosniff')
                self.assertIn("script-src 'self';",response.getheader('Content-Security-Policy'))
                response.read()

    def test_corrupcao_e_autorizacao(self):
        self.request('backup-verify',400,file='invalido')
        result=self.request('backup-create')
        filename=result['files'][0]['file']
        (backups.folder(self.path)/filename).write_bytes(b'copia de teste danificada')
        self.request('backup-verify',400,file=filename)
        self.request('backup-restore',400,file=filename,confirm='RESTAURAR',password=self.password)
        self.assertEqual(self.request('state')['name'],self.actor)
        self.request('register',name='servidor',password=self.password)
        self.request('logout')
        self.actor='servidor'
        self.login()
        for path in app.BACKUP_ROUTES:
            self.request(path,403)

    def test_restauracao_isolada(self):
        self.request('profile',full_name='Antes da cópia')
        result=self.request('backup-create')
        filename=result['files'][0]['file']
        self.request('backup-verify',file=filename)
        self.request('profile',full_name='Depois da cópia')
        self.request('backup-restore',400,file=filename,password=self.password)
        self.request('backup-restore',403,file=filename,confirm='RESTAURAR',password='errada')
        result=self.request('backup-restore',file=filename,confirm='RESTAURAR',password=self.password)
        with closing(backups.checked(self.path,result['rescue'])) as previous:
            self.assertEqual(previous.execute('SELECT full_name FROM profiles').fetchone()[0],'Depois da cópia')
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM sessions').fetchone()[0],0)
            backups.validate(db)
        self.login()
        self.assertEqual(self.request('my-profile')['profile']['full_name'],'Antes da cópia')

    def test_automatico(self):
        self.assertFalse(backups.automatic(self.path))
        self.request('backup-config',400,hours=-1)
        self.request('backup-config',hours=6)
        self.assertTrue(backups.automatic(self.path))
        self.assertFalse(backups.automatic(self.path))
        result=self.request('backup-list')
        self.assertEqual(result['files'][0]['kind'],'automatico')
        with patch.object(backups.time,'time',return_value=result['last']+21601):
            self.assertTrue(backups.automatic(self.path))
        self.assertEqual(len(self.request('backup-list')['files']),2)

    def test_migracao_11_12_em_copia(self):
        with closing(sqlite3.connect(self.path)) as db,db:
            db.execute('DROP TABLE backup_settings')
            db.execute('PRAGMA user_version=11')
            before=db.execute('SELECT * FROM users').fetchall()
        app.init()
        app.init()
        files=list(backups.folder(self.path).glob('central-v11-*.sqlite3'))
        self.assertEqual(len(files),1)
        with closing(backups.readonly(files[0])) as old:
            self.assertEqual(old.execute('PRAGMA user_version').fetchone()[0],11)
            self.assertEqual(old.execute('SELECT * FROM users').fetchall(),before)
        with closing(backups.readonly(self.path)) as db:
            backups.validate(db)
            self.assertEqual(db.execute('SELECT * FROM users').fetchall(),before)

    def test_notificacoes_sem_alteracao(self):
        first=self.request('notifications')
        self.assertEqual(self.request('notifications',tag=first['tag']),dict(unchanged=True))
        self.request('create-post',post='Comunicado de teste')
        refreshed=self.request('notifications',tag=first['tag'])
        self.assertNotEqual(first['tag'],refreshed['tag'])

    def test_validacao_e_rollback(self):
        state=self.request('state')
        self.request('save',400,prefs=dict(clicks=[{'at':1,'title':'a'}]*101))
        self.request('save',400,prefs=dict(dark='sim'))
        for url in ('file:///teste','https://usuario:senha@example.org','sem endereço'):
            self.request('save',400,catalog=dict(groups=['A'],rows=[['Nome','',1,url,'M0']]),
                         systemIds=state['systemIds'][:1],rev=state['rev'],prefs={})
        self.assertEqual(self.request('state')['rev'],state['rev'])


if __name__=='__main__':
    unittest.main()
