"""Testes da Agenda Institucional com SQLite temporário."""
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import agenda
import app


class Agenda(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.enterContext(patch.object(app, 'DB', Path(folder) / 'agenda.sqlite3'))
        self.start = agenda.local_time('2027-02-01T10:00')
        self.clock = self.enterContext(patch.object(app.time, 'time', return_value=self.start - 86400))
        app.init()
        self.db = self.enterContext(closing(sqlite3.connect(app.DB)))
        self.db.execute('PRAGMA foreign_keys=ON')
        with self.db:
            for name, role, sector in [('admin', 'admin', None), ('gestor', 'gestor', 1),
                                       ('ana', 'servidor', 1), ('bia', 'servidor', 1),
                                       ('outro', 'gestor', 2), ('rui', 'servidor', 2)]:
                self.db.execute("INSERT INTO users(name,role,prefs) VALUES(?,?,'{}')", (name, role))
                self.db.execute('UPDATE profiles SET sector=? WHERE name=?', (sector, name))
                self.db.execute('INSERT INTO sessions VALUES(?,?,?)', (name, name, self.start + 999999))
        self.event = dict(title='Evento de teste', scope='sector', sector=1,
                          category='Reuniões', priority=2, start='2027-02-01T10:00',
                          finish='2027-02-01T11:00', reminders=[1440, 60, 15])

    def call(self, actor, route='agenda', status=200, **kwargs):
        with self.db:
            code, result = app.action(self.db, '/'+route, dict(actor=actor, **kwargs), actor)
            self.assertEqual(code, status, result)
            return result.get('agenda')

    def test_pessoal(self):
        data = self.call('ana', 'event-create', event=dict(self.event, scope='personal'))
        self.assertTrue(data['events'][0]['editable'])
        for other in ['admin', 'gestor', 'bia']:
            self.assertEqual(self.call(other)['events'], [])
            self.assertEqual(self.call(other, 'notifications')['alerts'], [])
            self.call(other, 'event-delete', 403, id=1, version=1)
        self.call('ana', 'event-update', 400, id=1, version=1, event=self.event)
        self.call('ana', 'event-delete', id=1, version=1)
        self.assertEqual(self.call('ana')['events'], [])

    def test_setor_e_participantes(self):
        self.call('ana', 'event-create', 403, event=self.event)
        self.call('outro', 'event-create', 403, event=self.event)
        self.call('gestor', 'event-create', 403, event=dict(self.event, participants=['rui']))
        self.call('gestor', 'event-create', event=dict(self.event, participants=['ana']))
        for other in ['bia', 'rui', 'outro']:
            self.assertEqual(self.call(other)['events'], [])
        self.assertFalse(self.call('ana')['events'][0]['editable'])
        self.call('ana', 'event-delete', 403, id=1, version=1)
        self.call('outro', 'event-update', 403, id=1, version=1, event=self.event)
        self.call('admin', 'event-update', id=1, version=1, event=self.event)
        self.assertEqual(len(self.call('bia')['events']), 1)
        self.call('gestor', 'event-delete', 409, id=1, version=1)
        self.call('gestor', 'event-delete', id=1, version=2)
        self.assertEqual(self.db.execute('SELECT count(*) FROM calendar_alerts').fetchone()[0], 0)

    def test_institucional(self):
        event = dict(self.event, scope='institution', finish='2027-02-04T12:00')
        self.call('gestor', 'event-create', 403, event=event)
        self.call('admin', 'event-create', event=event)
        app.init()
        for user in ['gestor', 'outro', 'ana', 'rui']:
            data = self.call(user, 'state')
            self.assertEqual(len(data['events']), 1)
            self.assertFalse(data['events'][0]['editable'])
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(), [])

    def test_validacao(self):
        for invalid in [dict(title=' '), dict(start='2027-02-30T12:00'), dict(finish=self.event['start']),
                        dict(start='2027-02-01T25:00'), dict(priority=4), dict(reminders=[12]),
                        dict(category='Inexistente'), dict(link='javascript:void(0)')]:
            self.call('admin', 'event-create', 400, event=dict(self.event, **invalid))
        self.assertEqual(self.call('admin')['events'], [])
        self.assertEqual(agenda.local_time('2027-02-01T10:00'),
                         int(agenda.datetime.fromisoformat('2027-02-01T13:00:00+00:00').timestamp()))

    def test_lembretes(self):
        self.call('gestor', 'event-create', event=self.event)
        for n, minutes in enumerate((1440, 60, 15), 1):
            self.clock.return_value = self.start - minutes * 60
            for _ in range(3):
                alerts = self.call('ana', 'notifications')['alerts']
                self.assertEqual(len(alerts), n)
            self.assertFalse(alerts[0]['read'])
            self.call('ana', 'read', nid=alerts[0]['nid'])
            self.assertTrue(self.call('ana')['alerts'][0]['read'])
        self.assertEqual(len(self.call('bia')['alerts']), 1)
        self.assertFalse(self.call('bia')['alerts'][0]['read'])
        self.assertTrue(self.call('bia', 'read', all=True)['alerts'][0]['read'])
        self.assertEqual(self.call('rui')['alerts'], [])
        self.clock.return_value = self.start + 3600
        self.assertEqual(self.call('ana')['alerts'], [])


if __name__ == '__main__':
    unittest.main()
