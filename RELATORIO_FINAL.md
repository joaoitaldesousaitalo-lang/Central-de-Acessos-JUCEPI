# Relatório final · Etapas 13 a 18

**22 de dezembro de 2026 · Preparação local para demonstração autenticada**

## Segunda revisão em 22/12/2026

Antes desta revisão, foi criada outra cópia em %LOCALAPPDATA%\CentralJUCEPI\revisao18\20261222-084123. Foram conferidos o ZIP com 48 arquivos, a integridade e as chaves estrangeiras do SQLite. O banco em uso não foi restaurado.

- Criado preparar_git.py para conferir uma lista explícita de arquivos e, com Git instalado, revisar o índice e preparar a seleção mediante --selecionar. O Git permanece indisponível. Não há .git na pasta nem nos diretórios superiores. O teste local não cobre o índice nem o histórico.
- Em webapp.py, o estado anônimo da demonstração dispensa consulta ao PostgreSQL. verificar_postgres.py testa essa condição e o tratamento de ALLOWED_HOSTS=auto. O render.yaml explicita o valor textual de desativação de implantações automáticas. Foram atualizados GUIA_GITHUB.md, GUIA_RENDER.md, PROGRESSO.md e este relatório.
- Iniciar.bat --check e pip check aprovados. Repetidos com sucesso os 28 testes SQLite, os cinco cenários do Chrome e a integração PostgreSQL 16.2. O registro de RuntimeError é esperado no teste de resposta 500.
- Backup lógico com pg_dump em formato custom, leitura do inventário e pg_restore em transação única concluídos em dois bancos fictícios do mesmo cluster local descartável. Todas as linhas das 17 tabelas do esquema jucepi_demo coincidiram. O cluster foi encerrado. Resta validar no provedor externo.

## Diagnóstico e preservação

O frontend é uma página HTML com logomarcas incorporadas, estilos, JavaScript, SVG e gráficos locais. A instalação Windows usa http.server, biblioteca padrão e SQLite versão de esquema 12. As APIs recebem JSON via POST e validam as permissões no servidor. Mantivemos a execução local, a identidade, o catálogo padrão e as contas. A persistência em arquivo, abertura de navegador, porta fixa, criação inicial pelo navegador, rotinas de backup e chave de processo exigiram tratamento próprio na nuvem.

Antes das mudanças, foi gerada uma cópia em %LOCALAPPDATA%\CentralJUCEPI\pre-etapa13\20261221-133336 com central.sqlite3 pela API de backup do SQLite, projeto.zip e SHA256SUMS. Verificação de integridade aprovada, sem violações de chaves estrangeiras e arquivo ZIP verificado. O hash do SQLite da instalação permaneceu igual nas conferências da rodada final. Não houve restauração, migração para a nuvem ou teste sobre a base real. A instalação fica em pasta sincronizada. Para uso contínuo, planeje com a TI uma pasta privada fora da sincronização.

## Implementação e arquivos

- Criados webapp.py e wsgi.py para o serviço Flask com Gunicorn. GET /health verifica o processo. GET / e os quatro arquivos permitidos entregam a interface. A API reutiliza app.action e os módulos de agenda, validação e indicadores.
- Criados postgres.py e postgres_001.sql para o esquema jucepi_demo, consultas parametrizadas, índices, relacionamentos, controle de versão, transações e carga inicial fictícia. A conexão exige configuração TLS. O adaptador cobre as consultas existentes e precisa de testes ao acrescentar SQL.
- Criados administrar.py, migrar.py e verificar_postgres.py para criação restrita do administrador, homologação reversível e testes isolados.
- Criados render.yaml, GUIA_HOSPEDAGEM.md, GUIA_GITHUB.md, GUIA_NEON.md, GUIA_RENDER.md, GUIA_ADMINISTRADOR.md, GUIA_BACKUP.md, PROGRESSO.md e este relatório.
- Alterados app.py, central.js, requirements.txt, .env.example, .gitignore, README.md, LEIA-ME.txt e CHANGELOG.md. O ambiente virtual .venv fica fora do versionamento. O inicializador Windows permanece independente de pip.

## Rotas e segurança

| Grupo | Rotas POST |
|---|---|
| Sessão | /state, /login, /logout e /setup somente para instalação local vazia |
| Gestão | /register, /directory, /sector, /edit-user, /reset-password |
| Pessoal e setor | /my-profile, /profile, /password, /team |
| Catálogo e uso | /save, /indicators |
| Avisos | /notifications, /read, /create-post, /update-post, /delete-post |
| Agenda | /agenda, /event-create, /event-update, /event-delete |
| SQLite local | /backup-list, /backup-create, /backup-config, /backup-verify, /backup-restore |

O cadastro público fica fechado na demonstração. Senhas usam PBKDF2-HMAC-SHA256 com salt individual e 600 mil iterações. Sessões duram oito horas. Na demonstração o identificador é persistido como HMAC, com cookie Secure, HttpOnly, SameSite Strict e prefixo __Host-. Há validação de host, origem, tipo e tamanho de requisição, token CSRF nas operações autenticadas, CSP, escape de texto e erros genéricos. Trocar setor do gestor revoga a sessão anterior. Servidores não podem se promover. Gestores veem indicadores restritos ao setor. A limitação compartilhada de dez falhas por minuto pode afetar outros usuários. Avaliar limites complementares por origem no proxy antes de operação pública de maior escala.

Sem Git localizado no PATH ou instalações usuais e sem .git na pasta, não foi possível confirmar identidade Git, branch, remotos ou histórico rastreado. A triagem por padrões nos arquivos de texto não identificou credenciais reais. Faça revisão humana do conteúdo selecionado antes do primeiro commit. Nenhum envio realizado.

## Evidências de teste

| Verificação | Resultado |
|---|---|
| Windows | Iniciar.bat --check aprovado. Verificação de sintaxe Python e pip check aprovados. |
| SQLite temporário | 28 testes aprovados. Incluem autenticação, autorização, contas, senha, setores, agenda, notificações, indicadores e backup/restauração. |
| Chrome isolado | 1920×1080, 1366×768, 1280×720, 820×1050 e 375×812 aprovados. Fluxos distribuídos entre cenários, com logomarcas, temas, painel, edição de sistemas, favoritos, histórico, agenda, indicadores e modo apresentação. |
| Exportações locais | Verificação do CSV e ICS gerados, estrutura do XLSX, PDF e assinatura PNG. Sem homologação de impressão física ou validação em todos os leitores. |
| PostgreSQL 16.2 temporário | Servidor restrito a 127.0.0.1, senha aleatória e dados fictícios. Flask test_client com origem HTTPS simulada. Esquema idempotente, administrador único, três perfis, setores, catálogo, categoria, favorito, histórico, agenda, leitura, indicadores, logout e persistência após recriar a aplicação aprovados. |
| Segurança na demonstração | Host, origem, CSRF, cookie, arquivos internos, bloqueio de /setup e backups, permissões, falhas de login e respostas 403, 404 e 500 verificadas. O erro 500 foi induzido no teste. Configuração incompleta e URL sem TLS recusadas. |
| Migração | Cópia SQLite sintética para jucepi_validacao, autenticação com hash migrado e reversão aprovadas. Esquema de demonstração preservado. |
| Chrome com dados do PostgreSQL | Resposta de estado simulada a partir do banco temporário. Catálogo exibido e administração sem controles locais de backup/importação. Não foi uma sessão HTTPS real. |

O primeiro ensaio do servidor temporário ficou aguardando a saída do processo. A captura foi corrigida e o servidor encerrado. O pacote portátil não reconheceu o nome UTC. Foram usados deslocamentos numéricos nas consultas de indicadores, mantendo UTC−3 como no SQLite. A nova execução passou. O banco de teste foi encerrado.

## Reprodução

```powershell
.\Iniciar.bat --check
py -3 -B -m unittest discover -v
py -3 -B verificar_interface.py
.\Iniciar.bat
```

Para integração, use a .venv com requirements.txt e um PostgreSQL local descartável, vazio, com host 127.0.0.1 explícito e acesso exclusivo. A rotina deixa contas fictícias nesse banco. Descarte apenas a instância de teste depois da execução.

```powershell
.\.venv\Scripts\python.exe -B -c "import getpass, verificar_postgres as t; t.run(getpass.getpass('Conexao local descartavel: '))"
```

Flask 3.1.3, Psycopg e psycopg-binary 3.3.10 e Gunicorn 26.2.0 foram instalados no ambiente virtual de preparação. A instalação pelo arquivo de requisitos omite [Gunicorn no Windows](https://flask.palletsprojects.com/en/stable/deploying/gunicorn/). O PostgreSQL temporário não é dependência do serviço.

## Limitações e implantação

Não houve execução no Linux/Gunicorn, validação do Blueprint pelo Render, conexão Neon, ensaio de certificado público, restauração no Neon, teste de carga ou auditoria independente. A migração é de ensaio e não troca a base em uso. A serialização por trava transacional prioriza consistência em baixo volume. Lembretes dependem de consultas da página. Não existe serviço permanente de agendamento na nuvem.

Siga o [roteiro de publicação](GUIA_HOSPEDAGEM.md) e confira o [estado por etapa](PROGRESSO.md). A meta de R$ 0 depende das cotas e condições vigentes. Mantenha o ambiente demonstrativo sem dados institucionais internos.
