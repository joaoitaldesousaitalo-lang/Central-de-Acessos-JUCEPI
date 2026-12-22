"""Adaptador Psycopg 3 para o conjunto fechado de consultas da Central."""
import json
import os
import re
import time
from contextlib import contextmanager
from pathlib import Path

import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict
import indicadores

SCHEMA='jucepi_demo'
DDL=Path(__file__).with_name('postgres_001.sql')


def database_url():
    url=os.environ.get('DATABASE_URL','')
    try:
        options=conninfo_to_dict(url)
        valid=(url.startswith(('postgres://','postgresql://')) and options.get('host')
               and options.get('dbname') and options.get('user')
               and options.get('sslmode') in ('require','verify-ca','verify-full')
               and not options.get('host','').startswith('/'))
    except Exception:
        valid=False
    if not valid:
        raise RuntimeError('Configure DATABASE_URL PostgreSQL com TLS.')
    return url


class Insert:
    def __init__(self,key):
        self.lastrowid=key
        self.rowcount=1


class Database:
    online=True

    def __init__(self,connection):
        self.conn=connection

    def execute(self,query,args=()):
        args=tuple(int(v) if type(v) is bool else v for v in args)
        # Apenas modelos SQL internos. Cada valor é vinculado pelo driver.
        query=query.strip().replace("group_concat(name, ',')","string_agg(name, ',' ORDER BY name)")
        query=query.replace("date(at,'unixepoch','-3 hours')",
                            "to_char(to_timestamp(at) AT TIME ZONE INTERVAL '-03:00','YYYY-MM-DD')")
        query=query.replace("strftime('%H',at,'unixepoch','-3 hours')",
                            "extract(hour from to_timestamp(at) AT TIME ZONE INTERVAL '-03:00')")
        query=query.replace('? IS NULL','?::bigint IS NULL').replace('?','%s')
        if query.startswith('INSERT OR IGNORE INTO'):
            query=query.replace('INSERT OR IGNORE INTO','INSERT INTO',1)+' ON CONFLICT DO NOTHING'
        if re.match(r'INSERT INTO (announcements|calendar_events)\(',query):
            return Insert(self.conn.execute(query+' RETURNING id',args).fetchone()[0])
        if query.lower().startswith('insert into users values'):
            cursor=self.conn.execute(query+' ON CONFLICT DO NOTHING',args)
            if cursor.rowcount:
                self.conn.execute('INSERT INTO profiles(name) VALUES(%s)',(args[0],))
            return cursor
        return self.conn.execute(query,args)

    def executemany(self,query,args):
        with self.conn.cursor() as cursor:
            cursor.executemany(query.replace('?','%s'),args)


@contextmanager
def connect(url, schema=SCHEMA, initialize=False):
    # Conexão curta, compatível com o pool transacional do Neon.
    with psycopg.connect(url,connect_timeout=10,prepare_threshold=None) as conn:
        conn.execute("SET LOCAL statement_timeout='20s'")
        conn.execute("SET LOCAL lock_timeout='10s'")
        conn.execute("SET LOCAL TIME ZONE 0")
        conn.execute('SELECT pg_advisory_xact_lock(508618)')
        if initialize:
            conn.execute(sql.SQL('CREATE SCHEMA IF NOT EXISTS {}').format(sql.Identifier(schema)))
        conn.execute(sql.SQL('SET LOCAL search_path TO {}').format(sql.Identifier(schema)))
        yield Database(conn)


def schema(db):
    db.execute('CREATE TABLE IF NOT EXISTS schema_versions(version integer PRIMARY KEY)')
    current=db.execute('SELECT coalesce(max(version),0) FROM schema_versions').fetchone()[0]
    if current>1:
        raise RuntimeError('Esquema PostgreSQL mais recente que a aplicação.')
    if not current:
        db.conn.execute(DDL.read_text(encoding='utf-8'))
        db.execute('INSERT INTO schema_versions VALUES(1)')
    return current


def seed(db):
    import app
    # Não usar o catálogo, os dados ou as contas do SQLite.
    catalog={'groups':['Exemplos de atendimento','Exemplos de gestão'],'rows':[
        ['Atendimento fictício','Demonstração sem dados reais.',1,'https://example.org/',
         'M5 3h14v18H5z M9 8h6M9 12h6M9 16h3'],
        ['Relatórios fictícios','Somente para demonstração.',2,'https://example.com/',
         'M3 3v18h18M8 16v-5M13 16V5M18 16V8']]}
    db.execute('INSERT INTO catalog VALUES(1,0,?)',(json.dumps(catalog),))
    db.executemany('INSERT INTO sectors(label,position) VALUES(?,?)',
                   [('Setor fictício A',1),('Setor fictício B',2)])
    now=int(time.time())
    indicadores.sync(db,catalog,None)
    db.execute('INSERT INTO usage_start VALUES(1,?)',(now,))
    app.insert_post(db,('Demonstração · Dados fictícios',
                     'Não informe dados pessoais, credenciais reais ou links internos.',
                     'Informativo',1,1,now,None))


def initialize(url):
    with connect(url,initialize=True) as db:
        if not schema(db):
            seed(db)
