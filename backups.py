"""Cópias SQLite da geração 12. O chamador serializa operações com o servidor."""
import hashlib
import os
import re
import secrets
import sqlite3
import time
from contextlib import closing
from pathlib import Path

VERSION = 12
FILE = re.compile(r'(manual|automatico|pre-restauro)-([0-9]{10,12})-[a-f0-9]{12}\.sqlite3')
REQUIRED = {'users','profiles','sectors','sessions','catalog','notifications','announcements',
            'audit','calendar_events','usage_systems','usage_clicks','backup_settings'}


def folder(path):
    # Bancos temporários ficam inteiramente isolados das cópias da instalação.
    if path.parent == Path(__file__).resolve().parent and os.getenv('LOCALAPPDATA'):
        identity=os.path.normcase(str(path.resolve())).encode('utf-8')
        key=hashlib.sha256(identity).hexdigest()[:16]
        return Path(os.environ['LOCALAPPDATA']) / 'CentralJUCEPI' / 'backups' / key
    return path.parent / 'backups'


def migrate(db):
    db.execute('BEGIN IMMEDIATE')
    db.execute('''CREATE TABLE IF NOT EXISTS backup_settings(
      id INTEGER PRIMARY KEY CHECK(id=1), hours INTEGER NOT NULL, last_ok INTEGER, last_error INTEGER)''')
    db.execute('INSERT OR IGNORE INTO backup_settings VALUES(1,0,NULL,NULL)')
    for sql in (
        'CREATE INDEX IF NOT EXISTS sessions_expiry ON sessions(expiry)',
        'CREATE INDEX IF NOT EXISTS sessions_name ON sessions(name)',
        'CREATE INDEX IF NOT EXISTS failures_time ON failures(at)',
        'CREATE INDEX IF NOT EXISTS profiles_by_sector ON profiles(sector,active)',
        'CREATE INDEX IF NOT EXISTS published_posts ON announcements(published DESC,id DESC)',
        'CREATE INDEX IF NOT EXISTS alerts_for_user ON calendar_alerts(name,due DESC)',
        'CREATE INDEX IF NOT EXISTS invites_for_user ON calendar_invites(name,event)',
        'CREATE INDEX IF NOT EXISTS clicks_by_system ON usage_clicks(system_id,sector,at)',
        'CREATE INDEX IF NOT EXISTS events_by_sector ON calendar_events(sector,start,finish)',
    ):
        db.execute(sql)
    db.execute('PRAGMA user_version=12')
    db.commit()


def readonly(file):
    db = sqlite3.connect(file.resolve().as_uri()+'?mode=ro',uri=True,timeout=10)
    db.execute('PRAGMA trusted_schema=OFF')
    return db


def validate(db, full=True):
    if db.execute('PRAGMA integrity_check').fetchall()!=[('ok',)] or db.execute('PRAGMA foreign_key_check').fetchone():
        raise ValueError('Falha de integridade.')
    if full:
        tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if db.execute('PRAGMA user_version').fetchone()[0]!=VERSION or not REQUIRED <= tables:
            raise ValueError('Versão incompatível.')


def digest(file):
    with file.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def snapshot(path, kind):
    root=folder(path)
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    if root.is_symlink():
        raise ValueError('Diretório de backup inválido.')
    filename=f'{kind}-{int(time.time())}-{secrets.token_hex(6)}.sqlite3'
    dest=root/filename
    temp=dest.with_suffix('.partial')
    temp.touch(mode=0o600,exist_ok=False)
    try:
        with closing(readonly(path)) as source, closing(sqlite3.connect(temp)) as target:
            source.backup(target)
            validate(target,not kind.startswith('central-v'))
        checksum=dest.with_suffix('.sha256')
        checksum.touch(mode=0o600,exist_ok=False)
        checksum.write_text(digest(temp),encoding='ascii')
        temp.replace(dest)
        return filename
    finally:
        temp.unlink(missing_ok=True)


def inventory(path, db):
    root=folder(path)
    files=[]
    for file in root.glob('*.sqlite3'):
        match=FILE.fullmatch(file.name)
        if match and file.is_file() and not file.is_symlink():
            files.append(dict(file=file.name,kind=match[1],at=int(match[2]),size=file.stat().st_size))
    hours,ok,err=db.execute('SELECT hours,last_ok,last_error FROM backup_settings').fetchone()
    return dict(files=sorted(files,key=lambda f:f['at'],reverse=True),hours=hours,last=ok,error=err,
                directory=str(root))


def checked(path, filename):
    if not isinstance(filename,str) or not FILE.fullmatch(filename):
        raise ValueError('Nome inválido.')
    root=folder(path)
    file=root/filename
    checksum=file.with_suffix('.sha256')
    if (root.is_symlink() or file.is_symlink() or checksum.is_symlink() or
            file.resolve().parent!=root.resolve() or not file.is_file() or
            not secrets.compare_digest(digest(file),checksum.read_text(encoding='ascii'))):
        raise ValueError('Arquivo não confere.')
    db=readonly(file)
    try:
        validate(db)
        return db
    except Exception:
        db.close()
        raise


def restore(path, filename, actor):
    # O backup reverso é criado antes de qualquer escrita no destino.
    with closing(checked(path,filename)) as source, closing(sqlite3.connect(':memory:')) as stage:
        source.backup(stage)
        stage.execute('PRAGMA trusted_schema=OFF')
        if not stage.execute("""SELECT 1 FROM users JOIN profiles USING(name)
                                WHERE active=1 AND role='admin' LIMIT 1""").fetchone():
            raise ValueError('Sem administrador ativo.')
        rescue=snapshot(path,'pre-restauro')
        with stage:
            stage.execute('DELETE FROM sessions')
            stage.execute('INSERT INTO audit(at,actor,operation,target) VALUES(?,?,?,?)',
                          (int(time.time()),actor,'Restaurou SQLite',filename))
        validate(stage)
        # A API SQLite aplica a cópia em uma transação, sem remover o arquivo de destino.
        with closing(sqlite3.connect(path,timeout=10)) as target:
            stage.backup(target)
            validate(target)
    return rescue


def automatic(path):
    now=int(time.time())
    with closing(sqlite3.connect(path)) as db:
        hours,ok,err=db.execute('SELECT hours,last_ok,last_error FROM backup_settings').fetchone()
        if not hours or (ok and now-ok<hours*3600) or (err and now-err<900):
            return False
        try:
            file=snapshot(path,'automatico')
        except (OSError,ValueError,sqlite3.Error):
            with db:
                db.execute('UPDATE backup_settings SET last_error=?',(now,))
                db.execute("INSERT INTO audit(at,actor,operation,target) VALUES(?,'Central','Falha no backup','SQLite')",(now,))
            return False
        with db:
            db.execute('UPDATE backup_settings SET last_ok=?,last_error=NULL',(now,))
            db.execute("INSERT INTO audit(at,actor,operation,target) VALUES(?,'Central','Backup automático',?)",(now,file))
        return True
