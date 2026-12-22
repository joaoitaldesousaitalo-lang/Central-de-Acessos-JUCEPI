# Hospedagem da demonstração

Use uma conta institucional autorizada, com autenticação multifator. A meta é R$ 0. Verifique preços e cotas nos painéis antes de confirmar. Se houver cobrança, interrompa. A demonstração usa dados fictícios e um domínio público com login. A marca ficará visível na tela inicial, portanto obtenha autorização para publicá-la.

1. Confira os arquivos e prepare o [repositório privado](GUIA_GITHUB.md).
2. Crie um [banco exclusivo no Neon](GUIA_NEON.md) e o [administrador](GUIA_ADMINISTRADOR.md).
3. Com autorização, publique no [Render](GUIA_RENDER.md) e valide os três perfis.
4. Registre responsáveis e teste a [recuperação](GUIA_BACKUP.md).

O Windows continua executando app.py em 127.0.0.1 com SQLite e backups locais. Não encaminhe essa porta. Na nuvem o Gunicorn carrega wsgi.py, o Flask entrega a interface e chama as regras de app.py. O Psycopg usa transações curtas no esquema jucepi_demo. Nenhum disco persistente é necessário. Não compartilhe DATABASE_URL com a instalação local.

A demonstração não tem garantia de disponibilidade. Para produção, submeta capacidade, contratos, LGPD, localização dos dados, retenção, continuidade e domínio à TI. O [plano anterior](GUIA_DE_HOSPEDAGEM.md) descreve alternativas institucionais.
