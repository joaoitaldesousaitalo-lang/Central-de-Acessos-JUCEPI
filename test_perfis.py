"""Regressão da Etapa 9 com SQLite temporário."""
import sqlite3
import secrets
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import app


class Perfis(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.enterContext(patch.object(app, 'DB', Path(folder) / 'central.sqlite3'))
        app.init()
        self.db = self.enterContext(closing(sqlite3.connect(app.DB)))
        self.db.execute('PRAGMA foreign_keys=ON')
        self.secret = secrets.token_urlsafe(18)
        self.admin = self.call('setup', name='admin', password=self.secret)[1]['_sid']

    def call(self, route, sid='', **body):
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            actor = self.db.execute('SELECT name FROM sessions WHERE token=?', (sid,)).fetchone()
            if actor:
                body['actor'] = actor[0]
            return app.action(self.db, '/' + route, body, sid)

    def create(self, login='teste', role='servidor', sector=1):
        self.assertEqual(self.call('register', self.admin, role=role, sector=sector,
                                   name=login, password=self.secret)[0], 200)
        return self.call('login', name=login, password=self.secret)[1]['_sid']

    def test_perfil_e_permissoes(self):
        sid = self.create()
        for route in ('sector', 'register', 'directory', 'edit-user', 'reset-password', 'team'):
            self.assertEqual(self.call(route, sid)[0], 403)
        self.assertEqual(self.call('profile', sid, role='admin')[0], 403)
        self.assertEqual(self.call('profile', sid, sector=3)[0], 403)
        self.assertEqual(self.call('profile', sid, full_name='Ana Silva', email='ana@example.org')[0], 200)
        p = self.call('state', sid)[1]['profile']
        self.assertEqual((p['full_name'], p['role'], p['sector']), ('Ana Silva', 'servidor', 1))
        self.assertNotIn('digest', p)
        self.assertNotIn('salt', p)

    def test_gestor(self):
        sid = self.create('gestor', 'gestor')
        self.create('outro', sector=2)
        self.assertEqual(self.call('directory', sid)[0], 403)
        self.assertEqual(self.call('create-post', sid)[0], 403)
        self.assertEqual(self.call('team', sid, sector=2)[1]['members'], [dict(display='gestor', job='')])
        self.assertEqual(self.call('sector', self.admin, id=1, label='Teste', position=22)[0], 200)
        self.assertEqual(self.call('team', sid)[1]['department'], 'Teste')

    def test_protecao_administrador(self):
        for role, active in [('admin', False), ('servidor', True)]:
            self.assertEqual(self.call('edit-user', self.admin, target='admin',
                                       role=role, active=active)[0], 409)
        other = self.create('segundo', 'admin')
        self.assertEqual(self.call('edit-user', other, target='admin', role='servidor', active=True)[0], 200)
        self.assertEqual(self.call('state', self.admin)[0], 401)

    def test_desativacao_e_expiracao(self):
        sid = self.create()
        self.call('edit-user', self.admin, target='teste', role='servidor', active=False)
        self.assertEqual(self.call('state', sid)[0], 401)
        self.assertEqual(self.call('login', name='teste', password=self.secret)[0], 401)
        self.call('edit-user', self.admin, target='teste', role='servidor', active=True)
        self.assertEqual(self.call('login', name='teste', password=self.secret)[0], 200)
        with patch.object(app.time, 'time', return_value=10**10):
            self.assertEqual(self.call('state', self.admin)[0], 401)

    def test_senha(self):
        sid = self.create()
        new = secrets.token_urlsafe(18)
        self.assertEqual(self.call('password', sid, current='incorreta', password=new)[0], 403)
        self.assertEqual(self.call('password', sid, current=self.secret, password=new)[0], 200)
        self.assertEqual(self.call('state', sid)[0], 401)
        self.assertEqual(self.call('login', name='teste', password=self.secret)[0], 401)
        sid = self.call('login', name='teste', password=new)[1]['_sid']
        self.assertEqual(self.call('reset-password', self.admin, target='teste', password=self.secret)[0], 200)
        self.assertEqual(self.call('state', sid)[0], 401)
        self.assertEqual(self.call('login', name='teste', password=self.secret)[0], 200)
        dump = ''.join(self.db.iterdump())
        self.assertNotIn(new, dump)
        self.assertNotIn(self.secret, dump)

    def test_backup_e_migracao(self):
        with self.db:
            self.db.execute('DROP TRIGGER add_profile')
            for table in ('profiles', 'audit', 'sectors'):
                self.db.execute('DROP TABLE ' + table)
            self.db.execute('PRAGMA user_version=8')
        app.init()
        app.init()
        backups = list((app.DB.parent / 'backups').glob('*.sqlite3'))
        self.assertEqual(len(backups), 1)
        with closing(sqlite3.connect(backups[0])) as original:
            self.assertEqual(original.execute('PRAGMA user_version').fetchone()[0], 8)
            for table in ('users', 'catalog', 'notifications', 'notification_reads', 'sessions'):
                sql = 'SELECT * FROM ' + table
                self.assertEqual(original.execute(sql).fetchall(), self.db.execute(sql).fetchall())
        self.assertEqual(self.call('state', self.admin)[1]['profile']['created'], None)
        self.assertEqual(self.db.execute('SELECT count(*) FROM sectors').fetchone()[0], 10)


if __name__ == '__main__':
    unittest.main()
