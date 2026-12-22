"""Testes locais da Etapa 8. Nenhum teste abre o banco de produção."""
import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import app


class Notificacoes(unittest.TestCase):
    def setUp(self):
        pasta = self.enterContext(TemporaryDirectory())
        self.enterContext(patch.object(app, 'DB', Path(pasta) / 'teste.sqlite3'))
        self.enterContext(patch.object(app.time, 'time', return_value=1000))
        self.db = self.enterContext(closing(sqlite3.connect(app.DB)))
        self.db.execute('PRAGMA foreign_keys=ON')
        with self.db:
            self.db.execute('CREATE TABLE catalog(id INTEGER PRIMARY KEY, rev INTEGER, payload TEXT)')
            antigo = dict(rows=[], groups=['Geral'], posts=['Aviso A', 'Aviso B'])
            self.db.execute('INSERT INTO catalog VALUES(1,7,?)', (json.dumps(antigo),))
        app.init()
        with self.db:
            for conta in ('admin', 'servidor'):
                self.db.execute("INSERT INTO users(name,role,prefs) VALUES(?,?,'{}')", (conta, conta))
                self.db.execute('INSERT INTO sessions VALUES(?,?,2000)', (conta, conta))
        self.post = dict(title='Aviso', description='Texto', category='Urgente',
                         priority=3, pinned=True, published=1000, expires=1100)

    def request(self, path, conta='admin', **body):
        with self.db:
            return app.action(self.db, '/'+path, dict(actor=conta, **body), conta)

    def avisos(self, conta='servidor'):
        return self.request('notifications', conta)[1]['posts']

    def test_migracao(self):
        app.init()
        self.assertEqual([p['description'] for p in self.avisos()], ['Aviso A', 'Aviso B'])
        estado = self.request('state')[1]
        self.assertEqual(estado['catalog'], dict(rows=[], groups=['Geral']))
        self.assertEqual(estado['rev'], 7)

    def test_permissoes(self):
        for path in ['create-post', 'update-post', 'delete-post', 'save']:
            self.assertEqual(self.request(path, 'servidor', post=self.post, catalog={})[0], 403)
        self.assertEqual(self.request('read', 'servidor', all=True)[0], 200)
        self.assertTrue(all(p['read'] for p in self.avisos()))
        self.assertFalse(any(p['read'] for p in self.avisos('admin')))

    def test_validade(self):
        self.assertEqual(self.request('create-post', post=dict(self.post, expires=999))[0], 400)
        self.request('create-post', post=dict(self.post, published=1001))
        self.assertEqual(len(self.avisos()), 2)
        with patch.object(app.time, 'time', return_value=1001):
            self.assertEqual(len(self.avisos()), 3)
        with patch.object(app.time, 'time', return_value=1100):
            self.assertEqual(len(self.avisos()), 2)
            self.assertEqual(len(self.avisos('admin')), 3)

    def test_edicao_e_exclusao(self):
        self.request('create-post', post=self.post)
        item = self.avisos()[0]
        self.request('read', 'servidor', nid=item['nid'])
        self.assertEqual(sum(p['read'] for p in self.avisos()), 1)
        self.request('update-post', id=item['id'], version=1, post=dict(self.post, title='Retificado'))
        self.assertTrue(self.avisos()[0]['read'])
        self.assertEqual(self.request('delete-post', id=item['id'], version=1)[0], 409)
        self.assertEqual(self.request('delete-post', id=item['id'], version=2)[0], 200)
        self.assertEqual(self.db.execute('SELECT count(*) FROM notification_reads').fetchone()[0], 0)
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(), [])


if __name__ == '__main__':
    unittest.main()
