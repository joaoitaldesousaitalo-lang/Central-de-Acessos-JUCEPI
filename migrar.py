"""Ensaio de migração para esquema isolado, sem promover ou substituir dados."""
import argparse
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from psycopg import sql
import postgres

STAGE='jucepi_validacao'
TABLES=('users','sectors','profiles','audit','catalog','announcements','notifications',
        'notification_reads','calendar_events','calendar_invites','calendar_alerts',
        'usage_systems','usage_clicks','usage_start')
IDENTITIES={'sectors','audit','announcements','notifications','calendar_events','calendar_alerts'}


def validate(source):
    source.execute('PRAGMA trusted_schema=OFF')
    source.execute('BEGIN')
    if (source.execute('PRAGMA user_version').fetchone()!=(12,)
            or source.execute('PRAGMA integrity_check').fetchall()!=[('ok',)]
            or source.execute('PRAGMA foreign_key_check').fetchone()):
        raise ValueError()
    return {t:source.execute(f'SELECT count(*) FROM {t}').fetchone()[0] for t in TABLES}


def transfer(source,counts,url):
    with postgres.connect(url,STAGE) as db:
        conn=db.conn
        conn.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(STAGE)))
        postgres.schema(db)
        for table,count in counts.items():
            rows=source.execute(f'SELECT * FROM {table}')
            columns=sql.SQL(',').join(sql.Identifier(c[0]) for c in rows.description)
            query=sql.SQL('COPY {} ({}) FROM STDIN').format(sql.Identifier(table),columns)
            with conn.cursor() as cur,cur.copy(query) as copy:
                for row in rows:
                    copy.write_row(row)
            if db.execute(f'SELECT count(*) FROM {table}').fetchone()[0]!=count:
                raise ValueError()
            if table in IDENTITIES and count:
                db.execute(f"SELECT setval(pg_get_serial_sequence('{table}','id'),max(id)) FROM {table}")
        db.execute('CREATE TABLE migration_marker(v integer PRIMARY KEY)')
        db.execute('INSERT INTO migration_marker VALUES(12)')


def revert(url):
    with postgres.connect(url,STAGE) as db:
        if db.execute('SELECT v FROM migration_marker').fetchall()!=[(12,)]:
            raise ValueError()
        db.conn.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(STAGE)))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('copia',type=Path,nargs='?')
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--transferir',action='store_true')
    group.add_argument('--reverter',action='store_true')
    args=parser.parse_args()
    try:
        if args.reverter:
            if input('Digite EXCLUIR VALIDACAO para apagar o esquema de ensaio: ')!='EXCLUIR VALIDACAO':
                sys.exit('Cancelado.')
            revert(postgres.database_url())
        else:
            if not args.copia or args.copia.name.lower()=='central.sqlite3':
                sys.exit('Informe apenas uma cópia aprovada, fora da pasta da aplicação.')
            with closing(sqlite3.connect(args.copia.resolve().as_uri()+'?mode=ro',uri=True)) as source:
                counts=validate(source)
                print('Integridade local verificada.')
                if args.transferir:
                    if input('Confirme autorização para enviar dados e hashes ao destino com TRANSFERIR: ')!='TRANSFERIR':
                        sys.exit('Cancelado.')
                    transfer(source,counts,postgres.database_url())
    except Exception:
        sys.exit('Falha na validação ou operação. Confira versão, destino e permissões.')
    print('Operação concluída.')
