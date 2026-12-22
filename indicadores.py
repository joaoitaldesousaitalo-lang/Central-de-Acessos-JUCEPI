"""Indicadores agregados da Central. A tabela de cliques não identifica pessoas."""
import json
import re
import time
from collections import Counter
from datetime import date, datetime, timedelta, time as midnight
from uuid import uuid4

from agenda import ZONE

# O catálogo original existe no HTML até a primeira edição administrativa.
DEFAULT = [
    ('Certidões online', 'Serviços'), ('Tabela de preços', 'Documentos'),
    ('Painel Empresarial', 'Indicadores'), ('Registro de empresas', 'Serviços'),
    ('Manuais de serviços', 'Documentos'), ('Fale conosco', 'Atendimento'),
    ('Autenticação de livros', 'Serviços'), ('Documentos da Junta', 'Documentos'),
    ('Ranking de abertura', 'Indicadores'), ('Endereço e horários', 'Atendimento')
]


def ids(db):
    return [row[0] for row in db.execute(
        'SELECT id FROM usage_systems WHERE position IS NOT NULL ORDER BY position')]


def display_name(value):
    # Não copiar URLs ou credenciais eventualmente coladas no campo de nome.
    plain = re.sub(r'(?i)https?://\S+', '[endereço omitido]', value)
    return re.sub(r'(?i)(?:[?#].*|\b(?:senha|password|token|api_key|secret)\s*[:=].*)',
                  '[omitido]', plain).strip()


def sync(db, catalog, keys):
    entries = DEFAULT if catalog is None else [
        (r[0], catalog['groups'][r[2]-1]) for r in catalog['rows']]
    if keys is None:
        keys = [uuid4().hex for _ in entries]
    if (not isinstance(keys,list) or len(keys)!=len(entries) or
            not all(isinstance(k,str) and re.fullmatch('[a-f0-9]{32}',k) for k in keys)
            or len(set(keys))!=len(keys)):
        raise ValueError('Identificadores inválidos')
    db.execute('UPDATE usage_systems SET position=NULL WHERE position IS NOT NULL')
    for pos, (key, (label, category)) in enumerate(zip(keys, entries)):
        db.execute("""INSERT INTO usage_systems(id,label,category,position) VALUES(?,?,?,?)
            ON CONFLICT(id) DO UPDATE SET label=excluded.label,category=excluded.category,
            position=excluded.position""", (key,display_name(label),display_name(category),pos))


def migrate(db, prepare_only=False):
    db.execute('BEGIN IMMEDIATE')
    if db.execute('PRAGMA user_version').fetchone()[0] < 11:
        db.execute("""CREATE TABLE IF NOT EXISTS usage_systems(
            id TEXT PRIMARY KEY, label TEXT NOT NULL, category TEXT NOT NULL, position INTEGER UNIQUE)""")
        db.execute("""CREATE TABLE IF NOT EXISTS usage_clicks(
            system_id TEXT NOT NULL REFERENCES usage_systems(id),
            sector INTEGER REFERENCES sectors(id), at INTEGER NOT NULL)""")
        db.execute('CREATE INDEX IF NOT EXISTS usage_dates ON usage_clicks(at,system_id)')
        db.execute('CREATE INDEX IF NOT EXISTS usage_sector ON usage_clicks(sector,at)')
        db.execute('CREATE TABLE IF NOT EXISTS usage_start(id INTEGER PRIMARY KEY,at INTEGER)')
        db.execute('INSERT OR IGNORE INTO usage_start VALUES(1,?)',
                   (None if prepare_only else int(time.time()),))
        if not db.execute('SELECT 1 FROM usage_systems LIMIT 1').fetchone():
            sync(db,json.loads(db.execute('SELECT payload FROM catalog WHERE id=1').fetchone()[0]),None)
        db.execute('PRAGMA user_version=11')
    if not prepare_only and db.execute('SELECT at FROM usage_start WHERE id=1').fetchone()[0] is None:
        # A versão anterior pode ter editado o catálogo entre a preparação e o reinício.
        catalog=json.loads(db.execute('SELECT payload FROM catalog WHERE id=1').fetchone()[0])
        rows=DEFAULT if catalog is None else catalog['rows']
        keys=ids(db)
        sync(db,catalog,keys if len(keys)==len(rows) else None)
        db.execute('UPDATE usage_start SET at=? WHERE id=1',(int(time.time()),))
    db.commit()


def record(db, name, key):
    if not isinstance(key,str):
        return False
    return db.execute("""INSERT INTO usage_clicks(system_id,sector,at)
        SELECT s.id,p.sector,? FROM profiles p JOIN usage_systems s ON s.id=?
        WHERE p.name=? AND p.active=1 AND s.position IS NOT NULL""",
        (int(time.time()),key,name)).rowcount == 1


def epoch(day):
    return int(datetime.combine(day,midnight.min,tzinfo=ZONE).timestamp())


def period(params, today):
    kind = params.get('period','30')
    starts = {'today':today,'7':today-timedelta(days=6),'30':today-timedelta(days=29),
              'month':today.replace(day=1),'year':today.replace(month=1,day=1)}
    if kind in starts:
        return starts[kind],today
    if kind!='custom':
        raise ValueError()
    start,end = date.fromisoformat(params['from']),date.fromisoformat(params['to'])
    if end<start or end>today or start.year<2003:
        raise ValueError()
    return start,end


def report(db, name, role, params):
    if role not in ('admin','gestor'):
        return 403,{}
    now = int(time.time())
    today = datetime.fromtimestamp(now,ZONE).date()
    try:
        start,end = period(params,today)
    except (ValueError,TypeError,KeyError):
        return 400,{'error':'Informe um período válido, sem datas futuras.'}
    sector = params.get('sector')
    if role=='gestor':
        assigned = db.execute('SELECT sector FROM profiles WHERE name=?',(name,)).fetchone()[0]
        if assigned is None or sector not in (None,assigned):
            return 403,{}
        sector = assigned
    labels = dict(db.execute('SELECT id,label FROM sectors ORDER BY position,label'))
    labels[0]='Sem setor'
    if sector is not None and (type(sector)!=int or sector not in labels):
        return 400,{}
    sectors = [[i,x] for i,x in labels.items() if role=='admin' or i==sector]
    systems = list(db.execute("""SELECT id,label,category,position IS NOT NULL FROM usage_systems s
        WHERE position IS NOT NULL OR EXISTS (SELECT 1 FROM usage_clicks c WHERE c.system_id=s.id
        AND (? IS NULL OR coalesce(c.sector,0)=?)) ORDER BY label""",(sector,sector)))
    key,category = params.get('system'),params.get('category')
    chosen = {k:(label,cat,active) for k,label,cat,active in systems
              if (not key or key==k) and (not category or category==cat)}
    categories = Counter(cat for _,cat,active in chosen.values() if active)
    total,active = db.execute("""SELECT count(*),coalesce(sum(active),0) FROM profiles
        WHERE ? IS NULL OR coalesce(sector,0)=?""",(sector,sector)).fetchone()
    a,b = epoch(start),epoch(end+timedelta(days=1))
    prior = epoch(start-(end-start)-timedelta(days=1))
    since = db.execute('SELECT at FROM usage_start').fetchone()[0]
    announcements = db.execute('SELECT count(*) FROM announcements WHERE published>=? AND published<? AND published<=?',
                               (a,b,now)).fetchone()[0]
    events = db.execute("""SELECT count(*) FROM calendar_events WHERE scope!='personal'
        AND start<? AND finish>? AND (? IS NULL OR sector=?)""",(b,a,sector,sector)).fetchone()[0]
    ranges = [epoch(today-timedelta(days=n)) for n in (0,6,29)]
    rolling = [0,0,0]
    current,previous,daily,monthly,units,hours = (Counter() for _ in range(6))
    last = {}
    sql = """SELECT system_id,coalesce(sector,0),date(at,'unixepoch','-3 hours'),
             cast(strftime('%H',at,'unixepoch','-3 hours') AS INTEGER),count(*),max(at)
             FROM usage_clicks WHERE at BETWEEN ? AND ?"""
    args = [min(prior,ranges[-1]),now]
    if sector is not None:
        sql+=' AND coalesce(sector,0)=?'
        args.append(sector)
    sql+=' GROUP BY 1,2,3,4'
    for k,unit,day,hour,n,stamp in db.execute(sql,args):
        if k not in chosen:
            continue
        for i,t in enumerate(ranges):
            if stamp>=t:
                rolling[i]+=n
        if prior<=stamp<a:
            previous[k]+=n
        if not a<=stamp<b:
            continue
        current[k]+=n
        daily[day]+=n
        hours[hour]+=n
        monthly[day[:7]]+=n
        units[labels[unit]]+=n
        last[k]=max(last.get(k,0),stamp)
    clicks = sum(current.values())
    ranking = []
    for k,n in sorted(current.items(),key=lambda pair:(-pair[1],chosen[pair[0]][0].casefold())):
        label,cat,live=chosen[k]
        old=previous[k] if since<=prior else None
        ranking.append(dict(id=k,label=label,category=cat,count=n,last=last[k],
                            percent=100*n/clicks,previous=old,active=bool(live),
                            change=100*(n-old)/old if old else None))
    # Não representar dias sem cobertura como se tivessem zero cliques.
    first=max(start,datetime.fromtimestamp(since,ZONE).date())
    days=[]
    months={}
    while first<=end:
        d=first.isoformat()
        days.append([d,daily[d]])
        months[d[:7]]=monthly[d[:7]]
        first+=timedelta(days=1)
    return 200,dict(generated=now,since=since,start=start.isoformat(),end=end.isoformat(),
        previousStart=datetime.fromtimestamp(prior,ZONE).date().isoformat(),sector=sector,
        sectors=sectors,systems=systems,users=total,active=active,disabled=total-active,
        totalSystems=sum(categories.values()),categories=categories.most_common(),
        announcements=announcements,events=events,clicks=clicks,rolling=rolling,ranking=ranking,
        daily=days if clicks else [],monthly=list(months.items()) if clicks else [],
        units=units.most_common(),hours=[[f'{h:02}h',hours[h]] for h in range(24)] if clicks else [])
