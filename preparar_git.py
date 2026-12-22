"""Revisa a seleção local para o primeiro commit. Não cria remotos nem envia arquivos."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
FILES="""
.env.example .gitignore Iniciar.bat LEIA-ME.txt README.md CHANGELOG.md
DOCUMENTACAO_TECNICA.md GUIA_ADMINISTRADOR.md GUIA_BACKUP.md GUIA_DE_HOSPEDAGEM.md
GUIA_DE_INSTALACAO.md GUIA_GITHUB.md GUIA_HOSPEDAGEM.md GUIA_NEON.md GUIA_RENDER.md
MANUAL_DO_ADMINISTRADOR.md MANUAL_DO_USUARIO.md POLITICA_DE_BACKUP.md PROGRESSO.md
RELATORIO_DE_TESTES.md RELATORIO_FINAL.md administrar.py agenda.py app.py backups.py
central.css central.html central.js indicadores.css indicadores.js indicadores.py
migrar.py postgres.py postgres_001.sql preparar_git.py render.yaml requirements.txt
test_agenda.py test_indicadores.py test_notificacoes.py test_perfis.py test_revisao.py
validacao.py verificar_interface.py verificar_postgres.py webapp.py wsgi.py
""".split()
SECRET=re.compile(rb'-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|postgres(?:ql)?://[^/\s]+:[^/\s]+@|gh[pousr]_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{40,}|^[ \t]*(?:DATABASE_URL|SECRET_KEY)[ \t]*=[ \t]*[^\s#]+',re.M)


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT,stderr=subprocess.DEVNULL)


def main():
    if sys.argv[1:] not in ([],['--selecionar']):
        sys.exit('Use sem argumentos ou com --selecionar.')
    for name in FILES:
        path=ROOT/name
        if not path.is_file() or path.is_symlink() or SECRET.search(path.read_bytes()):
            sys.exit('Confira arquivo ausente, link ou possível segredo em '+name)
    print(len(FILES),'arquivos verificados por padrões. Revise manualmente antes do commit.')
    if not shutil.which('git') or not (ROOT/'.git').exists():
        if len(sys.argv)>1:
            sys.exit('Instale o Git e inicialize o repositório nesta pasta.')
        print('Sem Git ou repositório local. Apenas a lista de arquivos foi conferida.')
        return
    if Path(git('rev-parse','--show-toplevel').decode().strip()).resolve()!=ROOT:
        sys.exit('Raiz Git diferente do projeto.')
    tracked=set(git('ls-files','-z').decode().split('\0'))-{''}
    if tracked-set(FILES):
        sys.exit('Há arquivos rastreados fora da seleção. Confira git ls-files antes de continuar.')
    if len(sys.argv)>1:
        git('add','--',*FILES)
    for name in set(git('ls-files','-z').decode().split('\0'))-{''}:
        if name not in FILES or SECRET.search(git('show',':'+name)):
            sys.exit('Revise o índice antes de prosseguir. Possível segredo ou arquivo inesperado.')
    print('Índice conferido. Confira git diff --cached antes de autorizar o commit.')


if __name__=='__main__':
    try:
        main()
    except (OSError,subprocess.CalledProcessError):
        sys.exit('Não foi possível verificar os arquivos ou o índice Git.')
