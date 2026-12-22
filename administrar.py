"""Criação única pelo operador com acesso ao banco de demonstração."""
import getpass
import os
import re
import secrets
import sys
import time
import app
import postgres


def create(url,name,password):
    if not re.fullmatch('[a-z0-9._-]{3,40}',name) or not 14<=len(password)<=128:
        raise ValueError()
    with postgres.connect(url,initialize=True) as db:
        if not postgres.schema(db):
            postgres.seed(db)
        if db.execute('SELECT 1 FROM users LIMIT 1').fetchone():
            raise RuntimeError()
        salt=secrets.token_bytes(16)
        db.execute('insert into users values(?,?,?,?,?)',
                   (name,salt,app.encode(password,salt),'admin','{}'))
        db.execute('UPDATE profiles SET created=? WHERE name=?',(int(time.time()),name))
        app.audit(db,name,'Criou administrador inicial',name)


if __name__=='__main__':
    if os.getenv('APP_ENV')!='demo' or not sys.stdin.isatty():
        sys.exit('Use um terminal interativo com APP_ENV=demo.')
    try:
        if not os.getenv('DATABASE_URL'):
            os.environ['DATABASE_URL']=getpass.getpass('URL TLS da demonstração (oculta): ')
        url=postgres.database_url()
        name=input('Usuário fictício: ').strip().lower()
        password=getpass.getpass('Senha exclusiva de 14 a 128 caracteres: ')
        if password!=getpass.getpass('Repita a senha: '):
            sys.exit('Senhas diferentes.')
        create(url,name,password)
    except Exception:
        sys.exit('Criação recusada. Confira a conexão, os campos e se já existem contas.')
    print('Administrador criado.')
