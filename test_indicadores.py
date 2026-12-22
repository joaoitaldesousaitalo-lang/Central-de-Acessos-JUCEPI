"""Cenários de utilização em banco temporário, sem dados da instalação."""
import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import app
import indicadores
from agenda import local_time


class Indicadores(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.enterContext(patch.object(app, 'DB', Path(folder) / 'teste.sqlite3'))
        self.clock = self.enterContext(patch.object(app.time, 'time',
                                                  return_value=local_time('2025-01-01T00:00')))
        app.init()
        self.db = self.enterContext(closing(sqlite3.connect(app.DB)))
        self.db.execute('PRAGMA foreign_keys=ON')
        with self.db:
            for name,role,sector in [('admin','admin',None),('chefia','gestor',1),
                                     ('ana','servidor',1),('bia','servidor',2)]:
                self.db.execute("INSERT INTO users(name,role,prefs) VALUES(?,?,'{}')",(name,role))
                self.db.execute('UPDATE profiles SET sector=? WHERE name=?',(sector,name))
                self.db.execute('INSERT INTO sessions VALUES(?,?,?)',(name,name,10**10))
        self.keys = indicadores.ids(self.db)
        self.now = local_time('2026-03-05T10:30')
        self.clock.return_value = self.now

    def request(self, name='admin', route='indicators', status=200, **values):
        with self.db:
            code,result = app.action(self.db,'/'+route,dict(actor=name,**values),name)
        self.assertEqual(code,status,result)
        return result

    def click(self, user, index, when):
        self.clock.return_value = local_time(when)
        result = self.request(user,'save',prefs={'clicks':[]},click=self.keys[index])
        self.assertTrue(result['recorded'])
        self.clock.return_value = self.now

    def test_filtros_e_agregados(self):
        self.click('ana',0,'2026-03-05T00:00')
        self.click('ana',0,'2026-03-05T09:00')
        self.click('bia',1,'2026-03-04T23:59')
        self.click('bia',0,'2026-02-27T08:00')
        self.click('ana',2,'2026-02-26T17:00')
        self.click('ana',3,'2026-02-03T17:00')
        r = self.request(period='7')
        self.assertEqual(r['rolling'],[2,4,5])
        self.assertEqual([v['count'] for v in r['ranking']],[3,1])
        self.assertEqual(r['ranking'][0]['percent'],75)
        self.assertEqual(r['ranking'][0]['last'],local_time('2026-03-05T09:00'))
        self.assertEqual(r['monthly'],[('2026-02',1),('2026-03',3)])
        self.assertEqual(r['daily'][-1],['2026-03-05',2])
        self.assertEqual(r['hours'][23][1],1)
        self.assertEqual(self.request(period='today')['clicks'],2)
        self.assertEqual(self.request(period='month')['clicks'],3)
        self.assertEqual(self.request(period='year')['clicks'],6)
        self.assertEqual(self.request(system=self.keys[0])['clicks'],3)
        self.assertEqual(self.request(category='Documentos')['clicks'],1)
        self.assertEqual(self.request(sector=2)['clicks'],2)
        self.assertEqual(self.request(period='custom',**{'from':'2026-03-04','to':'2026-03-04'})['clicks'],1)
        self.request(period='custom',status=400,**{'from':'2026-03-05','to':'2026-03-04'})

    def test_permissoes(self):
        self.click('ana',0,'2026-03-05T07:00')
        self.click('bia',1,'2026-03-05T08:00')
        self.request('ana',status=403)
        self.request('chefia',sector=2,status=403)
        r = self.request('chefia')
        self.assertEqual((r['users'],r['clicks'],r['sector']),(2,1,1))
        self.assertEqual(len(r['sectors']),1)
        self.assertNotIn('ana',json.dumps(r))
        with self.db:
            self.db.execute("UPDATE profiles SET sector=2 WHERE name='ana'")
        self.assertEqual(self.request('chefia')['clicks'],1)

    def test_variacao(self):
        self.click('ana',0,'2026-03-04T01:00')
        for _ in range(2):
            self.click('ana',0,'2026-03-05T01:00')
        self.assertEqual(self.request(period='today')['ranking'][0]['change'],100)
        with self.db:
            self.db.execute('UPDATE usage_start SET at=?',(self.now-3600,))
        self.assertIsNone(self.request(period='today')['ranking'][0]['previous'])

    def test_ativacao_sem_retroagir(self):
        with self.db:
            self.db.execute('UPDATE usage_start SET at=NULL')
        app.init()
        self.assertEqual(self.request()['since'], self.now)
        self.assertEqual(indicadores.ids(self.db),self.keys)
        self.assertEqual(self.request()['daily'],[])
        self.assertEqual(self.request()['clicks'],0)
        self.clock.return_value+=30
        app.init()
        self.assertEqual(self.request()['since'], self.now)

    def test_catalogo_e_privacidade(self):
        self.request('ana','save',prefs={'clicks':[{'title':'anterior','at':1}]})
        self.assertEqual(self.request()['clicks'],0)
        self.click('ana',0,'2026-03-05T09:00')
        rows=[['Novo nome','',1,'https://example.org/?segredo=privado','M0']]
        self.request(route='save',catalog=dict(rows=rows,groups=['Categoria']),
                     systemIds=[self.keys[0]],prefs={},rev=0)
        app.init()
        r=self.request()
        self.assertEqual(r['ranking'][0]['label'],'Novo nome')
        self.assertNotIn('privado',json.dumps(r))
        self.assertEqual(r['totalSystems'],1)
        self.assertEqual([c[1] for c in self.db.execute('PRAGMA table_info(usage_clicks)')],
                         ['system_id','sector','at'])
        self.assertFalse(self.request('ana','save',prefs={},click=self.keys[1])['recorded'])
        for _ in range(101):
            self.click('ana',0,'2026-03-05T09:00')
        self.request('ana','save',prefs={'clicks':[]})
        self.assertEqual(self.request()['clicks'],102)


if __name__ == '__main__':
    unittest.main()
