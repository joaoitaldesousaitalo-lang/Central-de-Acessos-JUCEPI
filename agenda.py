"""Agenda institucional. As operações usam a transação autenticada da Central."""
import json
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

try:
    ZONE = ZoneInfo('America/Fortaleza')
except ZoneInfoNotFoundError:
    # Windows sem base IANA. Fortaleza segue UTC-3 no intervalo moderno da agenda.
    ZONE = timezone(timedelta(hours=-3), 'America/Fortaleza')

CATEGORIES = ('Reuniões', 'Treinamentos', 'Eventos institucionais', 'Prazos administrativos',
              'Manutenções de sistemas', 'Feriados cadastrados', 'Outros compromissos')
LEADS = {1440: '24 horas', 60: '1 hora', 15: '15 minutos'}
ROUTES = ('/agenda', '/event-create', '/event-update', '/event-delete')


def migrate(db):
    db.execute('BEGIN IMMEDIATE')
    if db.execute('PRAGMA user_version').fetchone()[0] < 10:
        db.execute("""CREATE TABLE IF NOT EXISTS calendar_events(
            id INTEGER PRIMARY KEY AUTOINCREMENT, owner TEXT NOT NULL REFERENCES users(name),
            scope TEXT NOT NULL, sector INTEGER REFERENCES sectors(id), start INTEGER NOT NULL,
            finish INTEGER NOT NULL CHECK(finish>start), payload TEXT NOT NULL,
            version INTEGER NOT NULL DEFAULT 1, modified INTEGER NOT NULL)""")
        db.execute('CREATE INDEX IF NOT EXISTS calendar_dates ON calendar_events(finish,start)')
        db.execute("""CREATE TABLE IF NOT EXISTS calendar_invites(
            event INTEGER REFERENCES calendar_events(id) ON DELETE CASCADE,
            name TEXT REFERENCES users(name), PRIMARY KEY(event,name))""")
        db.execute("""CREATE TABLE IF NOT EXISTS calendar_alerts(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event INTEGER REFERENCES calendar_events(id) ON DELETE CASCADE,
            name TEXT REFERENCES users(name), minutes INTEGER NOT NULL,
            due INTEGER NOT NULL, read_at INTEGER, UNIQUE(event,name,minutes))""")
        db.execute('PRAGMA user_version=10')
    db.commit()


def local_time(value):
    dt = datetime.strptime(value, '%Y-%m-%dT%H:%M')
    if dt.year < 2003 or dt.year > 9998:
        raise ValueError()
    return int(dt.replace(tzinfo=ZONE).timestamp())


def can_manage(name, role, sector, owner, scope, department):
    if scope == 'personal':
        return owner == name
    return role == 'admin' or (role == 'gestor' and scope == 'sector'
                               and sector is not None and sector == department)


def rows(db, sql, args=()):
    cur = db.execute(sql, args)
    keys = [col[0] for col in cur.description]
    return [dict(zip(keys, row)) for row in cur]


def visible(db, name, role, sector):
    result = rows(db, """SELECT e.*,s.label AS department,
        (SELECT group_concat(name, ',') FROM calendar_invites WHERE event=e.id) AS invitees
        FROM calendar_events e
        LEFT JOIN sectors s ON e.sector=s.id
        WHERE (scope='personal' AND owner=?) OR scope='institution'
        OR (scope='sector' AND (?='admin' OR
            (e.sector=? AND (?='gestor' OR
              NOT EXISTS(SELECT 1 FROM calendar_invites WHERE event=e.id) OR
              EXISTS(SELECT 1 FROM calendar_invites WHERE event=e.id AND name=?)))))
        ORDER BY start,id""", (name, role, sector, role, name))
    for event in result:
        logins=event.pop('invitees')
        event.update(json.loads(event.pop('payload')))
        event['editable'] = can_manage(name, role, sector, event['owner'], event['scope'], event['sector'])
        event['participants'] = sorted(logins.split(',')) if logins else []
    return result


def bundle(db, name, role, read=None):
    sector = db.execute('SELECT sector FROM profiles WHERE name=?', (name,)).fetchone()[0]
    events = visible(db, name, role, sector)
    now = int(time.time())
    current = {e['id']: e for e in events if e['finish'] > now}
    for key, event in current.items():
        # Se a Central esteve fechada, entregar só o lembrete vencido mais próximo.
        if now >= event['start']:
            continue
        due = [m for m in event['reminders'] if event['start']-m*60 <= now]
        if due:
            minutes = min(due)
            db.execute("""INSERT OR IGNORE INTO calendar_alerts(event,name,minutes,due)
                        VALUES(?,?,?,?)""", (key, name, minutes, event['start']-minutes*60))
    alerts = []
    for aid, key, minutes, due, seen in db.execute(
            '''SELECT a.id,a.event,a.minutes,a.due,a.read_at FROM calendar_alerts a
               JOIN calendar_events e ON e.id=a.event WHERE a.name=? AND e.finish>? ORDER BY a.due DESC''',
            (name,now)):
        if key not in current:
            continue
        event = current[key]
        if seen is None and read and (read.get('all') is True or read.get('nid') == -aid):
            seen = now
            db.execute('UPDATE calendar_alerts SET read_at=? WHERE id=?', (now, aid))
        alerts.append(dict(id=-aid, nid=-aid, event=key, category='Agenda', priority=event['priority'],
                           title=event['title'], published=due, read=seen is not None,
                           lead=LEADS[minutes]))
    return dict(events=events, alerts=alerts, categories=CATEGORIES, sector=sector,
                sectors=rows(db, 'SELECT id,label FROM sectors ORDER BY position,label'))


def choices(db, role, sector):
    if role not in ('admin','gestor'):
        return []
    return rows(db, """SELECT name,full_name,sector FROM profiles
                       WHERE active=1 AND (?='admin' OR sector=?) ORDER BY full_name,name""", (role, sector))


def action(db, path, body, name, role, audit):
    sector = db.execute('SELECT sector FROM profiles WHERE name=?', (name,)).fetchone()[0]
    if path == '/agenda':
        return 200, dict(agenda=bundle(db, name, role), choices=choices(db, role, sector))
    key = None
    old = None
    if path != '/event-create':
        key = body['id']
        if type(key) != int:
            return 400, {}
        old = db.execute('SELECT owner,scope,sector,version,start FROM calendar_events WHERE id=?',
                         (key,)).fetchone()
        if not old or not can_manage(name, role, sector, *old[:3]):
            return 403, {}
        if old[3] != body.get('version'):
            return 409, {'error':'O evento mudou. Atualize a agenda antes de tentar novamente.'}
    if path == '/event-delete':
        db.execute('DELETE FROM calendar_events WHERE id=?', (key,))
    else:
        data = body['event']
        scope, department = data['scope'], data.get('sector')
        if scope not in ('personal','sector','institution') or (old and old[1] != scope):
            return 400, {'error':'O público de um evento existente não pode ser alterado.'}
        if not can_manage(name, role, sector, name, scope, department):
            return 403, {}
        if scope == 'personal':
            department = None
        elif type(department) != int or not db.execute('SELECT 1 FROM sectors WHERE id=?',(department,)).fetchone():
            return 400, {'error':'Selecione o setor responsável.'}
        try:
            start, finish = local_time(data['start']), local_time(data['finish'])
        except (TypeError, ValueError, KeyError):
            return 400, {'error':'Confira as datas e horários.'}
        if finish <= start:
            return 400, {'error':'O fim deve ser posterior ao início.'}
        payload = {}
        for field, limit in [('title',120),('description',2000),('place',200),('link',2000),
                             ('notes',1500),('guests',500)]:
            value = data.get(field,'')
            if not isinstance(value,str) or len(value)>limit:
                return 400, {'error':'Texto inválido ou muito longo.'}
            payload[field] = value.strip()
        if not payload['title'] or data['category'] not in CATEGORIES or type(data['priority']) != int or data['priority'] not in (1,2,3):
            return 400, {'error':'Confira título, categoria e prioridade.'}
        if payload['link']:
            url = urlsplit(payload['link'])
            if url.scheme not in ('http','https') or not url.hostname or url.username or url.password:
                return 400, {'error':'Use um endereço HTTP ou HTTPS válido, sem credenciais.'}
        leads = data.get('reminders',[])
        participants = data.get('participants',[])
        if not isinstance(leads,list) or not all(type(m)==int and m in LEADS for m in leads):
            return 400, {}
        if not isinstance(participants,list) or not all(isinstance(p,str) for p in participants):
            return 400, {}
        if participants:
            if scope == 'personal':
                return 403, {}
            allowed = {p['name'] for p in choices(db,role,sector)
                       if scope == 'institution' or p['sector'] == department}
            if not set(participants) <= allowed:
                return 403, {'error':'Confira os participantes permitidos.'}
        payload.update(category=data['category'],priority=data['priority'],reminders=sorted(set(leads),reverse=True))
        values = (scope, department, start, finish, json.dumps(payload,ensure_ascii=False), int(time.time()))
        if old:
            db.execute("""UPDATE calendar_events SET scope=?,sector=?,start=?,finish=?,payload=?,
                         modified=?,version=version+1 WHERE id=?""", (*values,key))
            db.execute('DELETE FROM calendar_invites WHERE event=?',(key,))
            if old[4] != start:
                db.execute('DELETE FROM calendar_alerts WHERE event=?',(key,))
            else:
                for minutes in LEADS.keys()-set(leads):
                    db.execute('DELETE FROM calendar_alerts WHERE event=? AND minutes=?',(key,minutes))
        else:
            key = db.execute("""INSERT INTO calendar_events(scope,sector,start,finish,payload,modified,owner)
                                VALUES(?,?,?,?,?,?,?)""", (*values,name)).lastrowid
        db.executemany('INSERT INTO calendar_invites(event,name) VALUES(?,?)',
                       [(key,p) for p in set(participants)])
    if (old[1] if old else scope) != 'personal':
        audit(db,name,path,str(key))
    return 200, dict(agenda=bundle(db,name,role))
