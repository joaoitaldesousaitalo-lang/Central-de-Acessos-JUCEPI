from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import backups
import validacao
import agenda
import indicadores
from pathlib import Path
from http.cookies import SimpleCookie, CookieError
from contextlib import closing
import hashlib,hmac,json,secrets,sqlite3,time,webbrowser,re,threading,os

ROOT=Path(__file__).resolve().parent
DB=ROOT/'central.sqlite3'
HOST='127.0.0.1:5086'
CATEGORIES=('Informativo','Importante','Urgente','Manutenção','Evento')
DEFAULT_POST='Exemplo de aviso · Consulte a tabela de preços antes de orientar sobre valores.'

def validate_post(item,now):
    if isinstance(item,str):
        item=dict(title='Comunicado institucional',description=item,category=CATEGORIES[0],
                  priority=1,pinned=False,published=now,expires=None)
    title,description=item['title'],item['description']
    category,priority,pinned=item['category'],item['priority'],item['pinned']
    start,end=item['published'],item['expires']
    if not all(isinstance(s,str) and s.strip() and len(s)<=n for s,n in ((title,120),(description,600))):
        raise ValueError()
    if category not in CATEGORIES or type(priority)!=int or not 1<=priority<=3 or type(pinned)!=bool:
        raise ValueError()
    if type(start)!=int or not 0<=start<=253402300799 or (end is not None and
            (type(end)!=int or not start<end<=253402300799)):
        raise ValueError()
    return title,description,category,priority,pinned,start,end

def insert_post(db,values):
    key=db.execute('''INSERT INTO announcements(title,description,category,priority,pinned,published,expires)
                      VALUES(?,?,?,?,?,?,?)''',values).lastrowid
    db.execute('INSERT INTO notifications(announcement_id) VALUES(?)',(key,))

def migrate_posts(db):
    db.execute('BEGIN IMMEDIATE')
    db.execute('''CREATE TABLE IF NOT EXISTS announcements(
        id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,description TEXT NOT NULL,
        category TEXT NOT NULL,priority INTEGER NOT NULL,pinned INTEGER NOT NULL,
        published INTEGER NOT NULL,expires INTEGER,version INTEGER NOT NULL DEFAULT 1)''')
    db.execute('''CREATE TABLE IF NOT EXISTS notifications(
        id INTEGER PRIMARY KEY AUTOINCREMENT,announcement_id INTEGER UNIQUE NOT NULL
        REFERENCES announcements(id) ON DELETE CASCADE)''')
    db.execute('''CREATE TABLE IF NOT EXISTS notification_reads(
        name TEXT REFERENCES users(name),notification_id INTEGER REFERENCES notifications(id) ON DELETE CASCADE,
        read_at INTEGER NOT NULL,PRIMARY KEY(name,notification_id))''')
    if db.execute('PRAGMA user_version').fetchone()[0]<8:
        catalog=json.loads(db.execute('SELECT payload FROM catalog WHERE id=1').fetchone()[0])
        legacy=[DEFAULT_POST] if catalog is None else catalog.pop('posts',[])
        now=int(time.time())
        for item in reversed(legacy):
            insert_post(db,validate_post(item,now))
        db.execute('UPDATE catalog SET payload=? WHERE id=1',(json.dumps(catalog,ensure_ascii=False),))
        db.execute('PRAGMA user_version=8')

ACTIVE='a.published<=? AND (a.expires IS NULL OR a.expires>?)'

def feed(db,name,role):
    now=int(time.time())
    query="""SELECT a.id,a.title,a.description,a.category,a.priority,a.pinned,a.published,a.expires,
             a.version,n.id,r.read_at FROM announcements a JOIN notifications n ON n.announcement_id=a.id
             LEFT JOIN notification_reads r ON r.notification_id=n.id AND r.name=?"""
    args=[name]
    if role!='admin':
        query+=' WHERE '+ACTIVE
        args.extend([now,now])
    query+=' ORDER BY a.published DESC,a.id DESC'
    result=[]
    for key,title,desc,category,priority,pinned,start,end,version,nid,read in db.execute(query,args):
        result.append(dict(id=key,title=title,description=desc,category=category,priority=priority,
                           pinned=bool(pinned),published=start,expires=end,version=version,nid=nid,
                           read=read is not None,active=start<=now and (end is None or end>now)))
    return result

def notification_action(db,path,b,name,role):
    now=int(time.time())
    if path=='/read':
        args=[name,now,now,now]
        query="""INSERT OR IGNORE INTO notification_reads(name,read_at,notification_id)
                 SELECT ?,?,n.id FROM notifications n JOIN announcements a ON a.id=n.announcement_id
                 WHERE """+ACTIVE
        if b.get('all') is not True:
            if type(b.get('nid'))!=int:return 400,{}
            query+=' AND n.id=?'
            args.append(b['nid'])
        db.execute(query,args)
    elif path!='/notifications':
        if role!='admin':return 403,{}
        if path=='/delete-post':
            cursor=db.execute('DELETE FROM announcements WHERE id=? AND version=?',(b['id'],b['version']))
        else:
            try:values=validate_post(b['post'],now)
            except (ValueError,KeyError,TypeError):return 400,{'error':'Revise os campos e as datas do comunicado.'}
            if path=='/create-post':
                insert_post(db,values)
                cursor=None
            else:
                cursor=db.execute('''UPDATE announcements SET title=?,description=?,category=?,priority=?,
                    pinned=?,published=?,expires=?,version=version+1 WHERE id=? AND version=?''',
                    (*values,b['id'],b['version']))
        if cursor is not None and not cursor.rowcount:
            return 409,{'error':'Comunicado alterado em outra sessão. Atualize a lista e tente novamente.'}
        audit(db,name,path,str(b.get('id','novo')) if type(b.get('id'))==int else 'novo')
    result=dict(posts=feed(db,name,role),agenda=agenda.bundle(db,name,role,b if path=='/read' else None))
    if path=='/notifications':
        tag=hashlib.sha256(json.dumps(result,ensure_ascii=False).encode()).hexdigest()
        if b.get('tag')==tag:return 200,dict(unchanged=True)
        result['tag']=tag
    return 200,result

SECTORS=('Presidência','Vice-Presidência','Secretaria-Geral','Tecnologia da Informação',
         'Desenvolvimento','Atendimento','Administrativo','Financeiro','Recursos Humanos','Assessoria Jurídica')
CSRF_KEY=secrets.token_bytes(32)

def csrf_token(sid,key=CSRF_KEY):
    return hmac.new(key,sid.encode(),'sha256').hexdigest()

def backup_before_upgrade():
    if not DB.exists() or not DB.stat().st_size:return
    with closing(sqlite3.connect(DB)) as source:
        version=source.execute('PRAGMA user_version').fetchone()[0]
        if version>backups.VERSION:raise RuntimeError('Versão de banco incompatível.')
        if version==backups.VERSION:return
    backups.snapshot(DB,f'central-v{version}')

def migrate_profiles(db):
    db.execute('BEGIN IMMEDIATE')
    if db.execute('PRAGMA user_version').fetchone()[0]<9:
        db.execute('CREATE TABLE sectors(id INTEGER PRIMARY KEY,label TEXT NOT NULL UNIQUE,position INTEGER NOT NULL)')
        db.executemany('INSERT INTO sectors(label,position) VALUES(?,?)',[(s,i) for i,s in enumerate(SECTORS,1)])
        db.execute("""CREATE TABLE profiles(name TEXT PRIMARY KEY REFERENCES users(name),
            full_name TEXT NOT NULL DEFAULT '', email TEXT NOT NULL DEFAULT '',
            sector INTEGER REFERENCES sectors(id), job TEXT NOT NULL DEFAULT '',
            active INTEGER NOT NULL DEFAULT 1, created INTEGER, last_login INTEGER)""")
        db.execute("""CREATE TABLE audit(id INTEGER PRIMARY KEY,at INTEGER NOT NULL,
            actor TEXT NOT NULL,operation TEXT NOT NULL,target TEXT NOT NULL)""")
        db.execute('CREATE TRIGGER add_profile AFTER INSERT ON users BEGIN INSERT INTO profiles(name) VALUES(NEW.name); END')
        db.execute('INSERT INTO profiles(name) SELECT name FROM users')
        db.execute('PRAGMA user_version=9')
    db.commit()

def audit(db,actor,operation,target):
    db.execute('INSERT INTO audit(at,actor,operation,target) VALUES(?,?,?,?)',
               (int(time.time()),actor,operation,target))

PROFILE_SQL="""SELECT u.name,u.role,p.full_name,p.email,p.job,p.sector,s.label AS department,
              p.active,p.created,p.last_login FROM users u JOIN profiles p ON u.name=p.name
              LEFT JOIN sectors s ON p.sector=s.id"""

def records(db,sql,args=()):
    cursor=db.execute(sql,args)
    keys=[col[0] for col in cursor.description]
    return [dict(zip(keys,row)) for row in cursor]

def profile(db,name):
    return records(db,PROFILE_SQL+' WHERE u.name=?',(name,))[0]

def details(db,b):
    full,email,job=(b.get(k,'').strip() for k in ('full_name','email','job'))
    department=b.get('sector')
    if len(full)>120 or len(job)>100 or len(email)>254 or (email and not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',email)):
        raise ValueError()
    if department is not None and (type(department)!=int or not db.execute('SELECT 1 FROM sectors WHERE id=?',(department,)).fetchone()):
        raise ValueError()
    return full,email,job,department

def change_secret(db,target,password):
    salt=secrets.token_bytes(16)
    db.execute('UPDATE users SET salt=?,digest=? WHERE name=?',(salt,encode(password,salt),target))
    db.execute('DELETE FROM sessions WHERE name=?',(target,))

def people_action(db,path,b,name,role):
    if path=='/profile':
        if set(b)-{'actor','full_name','email'}:return 403,{}
        full,email,_,_=details(db,b)
        db.execute('UPDATE profiles SET full_name=?,email=? WHERE name=?',(full,email,name))
        audit(db,name,'Atualizou perfil pessoal',name)
        return 200,profile(db,name)
    if path=='/team':
        if role!='gestor':return 403,{}
        p=profile(db,name)
        members=records(db,"""SELECT coalesce(nullif(full_name,''),name) AS display,job
            FROM profiles WHERE sector=? AND active=1 ORDER BY display""",(p['sector'],))
        return 200,dict(department=p['department'],members=members)
    if path!='/password' and role!='admin':return 403,{}
    if path=='/directory':
        return 200,dict(users=records(db,PROFILE_SQL+' ORDER BY u.name'),
            sectors=records(db,'SELECT * FROM sectors ORDER BY position,label'),
            log=records(db,'SELECT at,actor,operation,target FROM audit ORDER BY id DESC LIMIT 30'))
    if path=='/sector':
        label=b['label'].strip()
        position=b['position']
        if not 1<=len(label)<=80 or type(position)!=int or not 1<=position<=9999:return 400,{}
        key=b.get('id')
        if any(i!=key and x.casefold()==label.casefold() for i,x in db.execute('SELECT id,label FROM sectors')):
            return 409,{'error':'Já existe um setor com esse nome.'}
        if key is None:
            db.execute('INSERT INTO sectors(label,position) VALUES(?,?)',(label,position))
        elif not db.execute('UPDATE sectors SET label=?,position=? WHERE id=?',(label,position,key)).rowcount:
            return 404,{}
        audit(db,name,'Editou setor' if key else 'Criou setor',label)
        return 200,{}
    target=name if path=='/password' else b['target']
    found=db.execute('SELECT role,active,salt,digest FROM users JOIN profiles USING(name) WHERE name=?',(target,)).fetchone()
    if not found:return 404,{}
    old,active,salt,digest=found
    if path in ('/password','/reset-password'):
        password=b['password']
        if not isinstance(password,str) or not 10<=len(password)<=128:return 400,{'error':'Use de 10 a 128 caracteres.'}
        if path=='/password':
            if limited(db):return 429,{'error':'Aguarde um minuto e tente novamente.'}
            if not hmac.compare_digest(encode(b['current'],salt),digest):
                db.execute('INSERT INTO failures VALUES(?)',(int(time.time()),))
                return 403,{'error':'Senha atual incorreta.'}
        elif target==name:return 403,{'error':'Use Meu Perfil para alterar sua senha.'}
        change_secret(db,target,password)
        audit(db,name,'Alterou senha' if path=='/password' else 'Redefiniu senha',target)
        return 200,{}
    new_role=b['role']
    enabled=b['active']
    if new_role not in ('admin','gestor','servidor') or type(enabled)!=bool:return 400,{}
    full,email,job,department=details(db,b)
    if new_role=='gestor' and department is None:return 400,{'error':'Selecione um setor para o gestor.'}
    if old=='admin' and active and (not enabled or new_role!='admin'):
        if not db.execute("SELECT 1 FROM users JOIN profiles USING(name) WHERE active=1 AND role='admin' AND name<>?",(target,)).fetchone():
            return 409,{'error':'Mantenha pelo menos um administrador ativo.'}
    profile_before=db.execute('SELECT sector FROM profiles WHERE name=?',(target,)).fetchone()[0]
    db.execute('UPDATE users SET role=? WHERE name=?',(new_role,target))
    db.execute('UPDATE profiles SET full_name=?,email=?,job=?,sector=?,active=? WHERE name=?',
               (full,email,job,department,enabled,target))
    revoke=not enabled or new_role!=old or (old=='gestor' and profile_before!=department)
    if revoke:db.execute('DELETE FROM sessions WHERE name=?',(target,))
    audit(db,name,f'Editou cadastro · {old} → {new_role} · '+('ativo' if enabled else 'inativo'),target)
    return 200,dict(relogin=target==name and revoke)

def init(prepare_only=False):
    backup_before_upgrade()
    with closing(sqlite3.connect(DB)) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY, salt BLOB, digest BLOB, role TEXT, prefs TEXT);
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, name TEXT, expiry INTEGER);
        CREATE TABLE IF NOT EXISTS catalog(id INTEGER PRIMARY KEY, rev INTEGER, payload TEXT);
        CREATE TABLE IF NOT EXISTS failures(at INTEGER);
        """)
        db.execute("insert or ignore into catalog values(1,0,'null')")
        db.commit()
        migrate_posts(db)
        db.commit()
        migrate_profiles(db)
        agenda.migrate(db)
        indicadores.migrate(db,prepare_only)
        backups.migrate(db)
        db.execute("PRAGMA optimize")

def encode(p,s):
    return hashlib.pbkdf2_hmac('sha256',p.encode(),s,600000)

def action(db,path,b,token):
    now=int(time.time())
    db.execute('delete from sessions where expiry<=?',(now,))
    row=db.execute('select users.name,role,prefs from users join sessions using(name) join profiles using(name) where active=1 and token=?',(token,)).fetchone()
    online=getattr(db,'online',False)
    if online and (path=='/setup' or path in BACKUP_ROUTES or 'restorePosts' in b):
        return 403,{}
    first=not online and not row and not db.execute('select 1 from users limit 1').fetchone()
    if row and path not in ('/state','/login','/setup') and b.get('actor')!=row[0]:return 401,{}
    if path=='/logout':
        db.execute('delete from sessions where token=?',(token,))
        return 200,{}
    if path in ('/login','/register','/setup'):
        if path=='/register' and (not row or row[1]!='admin'):return 403,{}
        if path=='/setup' and not first:return 403,{}
        name=b['name'].strip().lower()
        password=b['password']
        if not isinstance(password,str) or not re.fullmatch('[a-z0-9._-]{3,40}',name) or not 10<=len(password)<=128:
            return 400,{'error':'Use um usuário de 3 a 40 caracteres sem espaços ou acentos e senha de 10 a 128 caracteres.'}
        if path=='/login':
            if limited(db):return 429,{'error':'Aguarde um minuto e tente novamente.'}
            u=db.execute('select salt,digest from users join profiles using(name) where name=? and active=1',(name,)).fetchone()
            candidate=encode(password,u[0] if u else bytes(16))
            if not u or not hmac.compare_digest(candidate,u[1]):
                db.execute('insert into failures values(?)',(now,))
                return 401,{'error':'Usuário ou senha incorretos.'}
        else:
            salt=secrets.token_bytes(16)
            role='admin' if path=='/setup' else 'servidor'
            if path=='/register':
                role=b.get('role','servidor')
                if role not in ('admin','gestor','servidor'):return 400,{}
                values=details(db,b)
                if role=='gestor' and values[3] is None:return 400,{'error':'Selecione o setor do gestor.'}
            try:
                inserted=db.execute('insert into users values(?,?,?,?,?)',(name,salt,encode(password,salt),role,'{}'))
                if not inserted.rowcount:return 409,{'error':'Usuário já cadastrado.'}
            except sqlite3.IntegrityError:return 409,{'error':'Usuário já cadastrado.'}
            db.execute('UPDATE profiles SET created=? WHERE name=?',(now,name))
            if path=='/register':
                db.execute('UPDATE profiles SET full_name=?,email=?,job=?,sector=? WHERE name=?',(*values,name))
                audit(db,row[0],'Criou conta · '+role,name)
                return 200,{}
            audit(db,name,'Criou administrador inicial',name)
        db.execute('UPDATE profiles SET last_login=? WHERE name=?',(now,name))
        if row:db.execute('DELETE FROM sessions WHERE token=?',(token,))
        sid=secrets.token_urlsafe(32)
        db.execute('insert into sessions values(?,?,?)',(sid,name,now+28800))
        return 200,{'_sid':sid}
    if not row:return 401,{'first':first}
    name,role,prefs=row
    if path=='/my-profile':
        return 200,dict(name=name,role=role,profile=profile(db,name))
    if path in BACKUP_ROUTES:
        if role!='admin':return 403,{}
        return backup_action(db,path,b,name)
    if path=='/indicators':
        return indicadores.report(db,name,role,b)
    if path in agenda.ROUTES:
        return agenda.action(db,path,b,name,role,audit)
    if path in ('/profile','/password','/team','/directory','/sector','/reset-password','/edit-user'):
        return people_action(db,path,b,name,role)
    if path in ('/notifications','/read','/create-post','/update-post','/delete-post'):
        return notification_action(db,path,b,name,role)
    rev,payload=db.execute('select rev,payload from catalog').fetchone()
    if path=='/state':return 200,dict(systemIds=indicadores.ids(db),profile=profile(db,name),csrf=csrf_token(token),name=name,role=role,prefs=json.loads(prefs),rev=rev,catalog=json.loads(payload),posts=feed(db,name,role),agenda=agenda.bundle(db,name,role))
    if path=='/save':
        if 'catalog' in b:
            if role!='admin':return 403,{}
            if rev!=b['rev']:return 409,{}
            obj=b['catalog']
            if set(obj)!={'rows','groups'} or not all(isinstance(obj[k],list) for k in ['rows','groups']):return 400,{}
            if 'systemIds' not in b:return 409,{'error':'Atualize a página antes de editar o catálogo.'}
            validacao.catalog(obj)
            if 'restorePosts' in b:
                if not isinstance(b['restorePosts'],list):return 400,{}
                restored=[validate_post(item,now) for item in b['restorePosts']]
                existing={}
                for item in feed(db,name,role):
                    existing.setdefault(validate_post(item,now),[]).append(item['id'])
                for values in reversed(restored):
                    if existing.get(values):existing[values].pop()
                    else:insert_post(db,values)
                for ids in existing.values():
                    db.executemany('DELETE FROM announcements WHERE id=?',[(key,) for key in ids])
            indicadores.sync(db,obj,b['systemIds'])
            audit(db,name,'Atualizou catálogo',str(rev+1))
            rev+=1
            db.execute('update catalog set rev=?,payload=?',(rev,json.dumps(obj,ensure_ascii=False)))
        validacao.preferences(b['prefs'])
        db.execute('update users set prefs=? where name=?',(json.dumps(b['prefs'],ensure_ascii=False),name))
        recorded=indicadores.record(db,name,b['click']) if 'click' in b else None
        return 200,{'rev':rev,'recorded':recorded}
    return 404,{}

LOCK=threading.RLock()
BACKUP_ROUTES={'/backup-list','/backup-create','/backup-config','/backup-verify','/backup-restore'}


def backup_action(db,path,b,actor):
    if path=='/backup-config':
        hours=b.get('hours')
        if type(hours)!=int or hours not in (0,1,6,12,24,48,168):
            return 400,{'error':'Intervalo inválido.'}
        db.execute('UPDATE backup_settings SET hours=?, last_error=NULL',(hours,))
        audit(db,actor,'Intervalo do backup em horas',str(hours))
    elif path=='/backup-create':
        filename=backups.snapshot(DB,'manual')
        audit(db,actor,'Backup manual',filename)
    elif path=='/backup-verify':
        with closing(backups.checked(DB,b.get('file'))):
            audit(db,actor,'Validou backup',b['file'])
    elif path=='/backup-restore':
        if b.get('confirm')!='RESTAURAR':
            return 400,{'error':'Digite RESTAURAR para confirmar.'}
        if limited(db):
            return 429,{'error':'Aguarde um minuto e tente novamente.'}
        salt,digest=db.execute('SELECT salt,digest FROM users WHERE name=?',(actor,)).fetchone()
        password=b.get('password')
        if not isinstance(password,str) or len(password)>128 or not hmac.compare_digest(encode(password,salt),digest):
            db.execute('INSERT INTO failures VALUES(?)',(int(time.time()),))
            return 403,{'error':'Senha administrativa incorreta.'}
        db.commit()
        rescue=backups.restore(DB,b['file'],actor)
        return 200,dict(rescue=rescue)
    return 200,backups.inventory(DB,db)


def limited(db):
    db.execute('DELETE FROM failures WHERE at<?',(int(time.time())-60,))
    return db.execute('SELECT count(*) FROM failures').fetchone()[0]>=10


def run_backups(stop):
    while not stop.is_set():
        try:
            with LOCK:
                backups.automatic(DB)
        except (OSError,sqlite3.Error,ValueError):
            print('Falha na rotina automática. Verifique o banco e o diretório de backup.')
        stop.wait(60)


def invalid_constant(_):
    raise ValueError()


def validate_json(value):
    if isinstance(value,str):
        value.encode('utf-8')
    elif isinstance(value,dict):
        for key,child in value.items():
            validate_json(key)
            validate_json(child)
    elif isinstance(value,list):
        for child in value:
            validate_json(child)


STATIC={'/':('central.html','text/html'),'/central.js':('central.js','text/javascript'),
        '/central.css':('central.css','text/css'),'/indicadores.js':('indicadores.js','text/javascript'),
        '/indicadores.css':('indicadores.css','text/css')}


class Handler(BaseHTTPRequestHandler):
    server_version='Central'
    sys_version=''
    timeout=20

    def log_request(self,code='-',size='-'):
        # Não gravar a URL, parâmetros, cookies ou conteúdo dos formulários.
        pass

    def reply(self,status,data,mime='application/json',cookie=None):
        self.send_response(status)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store' if mime!='text/css' else 'no-cache')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Permissions-Policy','camera=(), microphone=(), geolocation=()')
        self.send_header('Content-Security-Policy',
            "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: blob:; connect-src 'self'; frame-ancestors 'none'; "
            "base-uri 'none'; object-src 'none'; form-action 'none'")
        if cookie is not None:
            self.send_header('Set-Cookie',f'central6={cookie}; HttpOnly; SameSite=Strict; Path=/; Max-Age={28800 if cookie else 0}')
        self.end_headers()
        self.wfile.write(data)

    def error(self,status,message):
        self.reply(status,json.dumps({'error':message}).encode())

    def do_GET(self):
        if self.path=='/health' and self.headers.get('Host')==HOST:
            return self.reply(200,b'{"status":"ok"}')
        if self.headers.get('Host')!=HOST or self.path not in STATIC:
            return self.reply(404,b'{}')
        file,mime=STATIC[self.path]
        try:
            data=(ROOT/file).read_bytes()
        except OSError:
            return self.error(500,'Arquivo da Central indisponível.')
        self.reply(200,data,mime)

    def do_POST(self):
        if (self.headers.get('Host')!=HOST or self.headers.get('Origin')!='http://'+HOST
                or self.headers.get('X-Central')!='6'):
            return self.reply(403,b'{}')
        if self.headers.get_content_type()!='application/json':
            return self.reply(415,b'{}')
        try:
            cookie=SimpleCookie(self.headers.get('Cookie',''))
            sid=cookie['central6'].value if 'central6' in cookie else ''
            if self.path not in ('/state','/login','/setup'):
                supplied=self.headers.get('X-CSRF-Token','')
                if not sid:return self.reply(401,b'{}')
                if not supplied.isascii() or not hmac.compare_digest(supplied,csrf_token(sid)):
                    return self.error(403,'Sessão alterada. Atualize a página.')
            n=int(self.headers.get('Content-Length',0))
            if not 0<n<=3000000:return self.reply(413,b'{}')
            body=json.loads(self.rfile.read(n),parse_constant=invalid_constant)
            if not isinstance(body,dict):raise ValueError()
            validate_json(body)
            with LOCK,closing(sqlite3.connect(DB,timeout=10)) as db,db:
                db.execute('PRAGMA trusted_schema=OFF')
                db.execute('PRAGMA foreign_keys=ON')
                db.execute('BEGIN IMMEDIATE')
                status,out=action(db,self.path,body,sid)
        except (TypeError,KeyError,ValueError,AttributeError,OverflowError,IndexError,RecursionError,CookieError):
            return self.error(400,'Confira o arquivo, a integridade e a versão da cópia.' if self.path in BACKUP_ROUTES else 'Revise os campos informados.')
        except (OSError,sqlite3.Error):
            return self.error(503,'Operação indisponível. Verifique o armazenamento e tente novamente.')
        token=out.pop('_sid',None)
        clear=status==200 and self.path in ('/logout','/password','/backup-restore')
        self.reply(status,json.dumps(out).encode(),cookie='' if clear else token)


def check_installation():
    for file,_ in STATIC.values():
        if not (ROOT/file).is_file():
            raise RuntimeError('Arquivo ausente: '+file)
    if sqlite3.sqlite_version_info < (3,24,0):
        raise RuntimeError('Atualize o Python para uma versão com SQLite 3.24 ou posterior.')


def main():
    import sys
    check_installation()
    if '--check' in sys.argv:
        print('Python, SQLite e arquivos da Central disponíveis.')
        return
    with ThreadingHTTPServer(('127.0.0.1',5086),Handler) as server:
        init()
        stop=threading.Event()
        worker=threading.Thread(target=run_backups,args=(stop,),daemon=True)
        worker.start()
        print('Central JUCEPI: http://'+HOST+'/   |   Ctrl+C para encerrar')
        if '--no-browser' not in sys.argv:
            threading.Timer(1,webbrowser.open,args=('http://'+HOST+'/',)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            stop.set()
            worker.join()


if __name__=='__main__':
    try:
        main()
    except (RuntimeError,sqlite3.Error,OSError,ValueError) as error:
        if getattr(error,'winerror',None)==10048 or getattr(error,'errno',None)==98:
            print('Porta 5086 ocupada. Se a Central já estiver aberta, use http://127.0.0.1:5086/.')
        elif isinstance(error,RuntimeError):
            print(error)
        else:
            print('Não foi possível iniciar. Confira a porta 5086, as permissões da pasta e a integridade do banco.')
        raise SystemExit(1)
