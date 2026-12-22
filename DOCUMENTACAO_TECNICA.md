# Documentação técnica · Etapa 12

## Componentes

| Arquivo | Responsabilidade |
|---|---|
| app.py | Entrada HTTP, autenticação, autorização, migração, contas, comunicados e coordenação das operações |
| validacao.py | Regras de catálogo, endereços e preferências |
| backups.py | Migração 12, índices, cópia consistente, inventário, verificação e recuperação |
| agenda.py | Eventos, convites, visibilidade, fuso e alertas |
| indicadores.py | Identificadores estáveis, registro de cliques e consultas agregadas |
| central.html | Marcação, formulários, diálogos e imagens institucionais incorporadas |
| central.css e central.js | Identidade visual, navegação, estado e ações da interface |
| indicadores.css e indicadores.js | Painel, gráficos SVG, modo executivo e exportações locais |
| test_*.py e verificar_interface.py | Testes temporários do servidor e da interface |

## Ciclo de execução

O processo tenta reservar 127.0.0.1 na porta 5086, valida a instalação e prepara o esquema antes de atender solicitações. A entrada --check valida módulos e arquivos sem iniciar o servidor. A opção --no-browser dispensa a abertura automática. Um trabalhador interno verifica a rotina de backup até o encerramento do processo.

A interface usa requisições de mesma origem e respostas JSON. GET serve exclusivamente a raiz, central.css, central.js, indicadores.css e indicadores.js. O servidor recusa outros caminhos. As rotas POST exigem origem local, X-Central e conteúdo JSON. O valor 6 em X-Central e o nome do cookie central6 são identificadores legados de compatibilidade. Não representam a versão da entrega.

| Grupo | Rotas principais |
|---|---|
| Sessão | /state, /setup, /login, /logout |
| Pessoas | /my-profile, /profile, /password, /team, /directory, /sector, /register, /reset-password, /edit-user |
| Catálogo e uso | /save, /indicators |
| Comunicados | /notifications, /read, /create-post, /update-post, /delete-post |
| Agenda | /agenda, /event-create, /event-update, /event-delete |
| Recuperação | /backup-list, /backup-create, /backup-config, /backup-verify, /backup-restore |

## Dados

A aplicação usa uma conexão SQLite por operação, transações curtas e controle de versão do catálogo. A camada HTTP serializa as operações com um bloqueio local que também protege o agendador e a restauração. Esse bloqueio não coordena processos distintos. Use uma única instância e não abra o banco ativo com outro gravador.

- Contas e segurança ficam em users, profiles, sectors, sessions, failures e audit.
- Catálogo e personalização usam catalog e users.prefs. O histórico pessoal guarda até 100 cliques. Os identificadores dos sistemas são preservados entre edições e nos arquivos JSON atuais.
- Comunicados usam announcements, notifications e notification_reads. A leitura é por usuário. A agenda usa calendar_events, calendar_invites e calendar_alerts.
- Uso agregado usa usage_systems, usage_clicks e usage_start. O evento gerencial guarda somente identificador, setor no instante do clique e horário. O catálogo, favoritos e outros campos de negócio podem conter URLs. Não cadastre links com credenciais.
- backup_settings contém intervalo em horas e horários do último sucesso e erro. As cópias ficam fora da lista HTTP de arquivos públicos.

A migração usa PRAGMA user_version. A versão 12 acrescenta metadados de backup e índices de sessão, setor, horário, anúncios, agenda e cliques. A cópia pré-migração é validada antes da atualização de um banco existente. Não force o número da versão manualmente.

O horário de apresentação é America/Fortaleza. A agenda usa zoneinfo ou UTC−3 quando o Windows não dispõe da base IANA. A agregação horária SQLite usa UTC−3. Mudanças futuras no fuso exigem revisão.

## Segurança e limites

As senhas usam PBKDF2-HMAC-SHA256 com 600.000 iterações e salt aleatório individual de 16 bytes. Os tokens de sessão são aleatórios, expiram em oito horas e permanecem no SQLite. Não há prazo adicional por inatividade. A limitação local compartilha uma janela de 10 falhas em 60 segundos. A TI deve rever esse mecanismo para múltiplos usuários na rede.

O cookie é HttpOnly, SameSite=Strict e restrito ao caminho raiz. O transporte local é HTTP e não usa Secure. Não reutilize essa configuração na rede. O token CSRF é vinculado à sessão e à chave aleatória do processo. O primeiro acesso, login e leitura inicial do estado dispensam o token e ainda exigem origem e cabeçalhos válidos. A página deve ser atualizada após reiniciar o servidor.

A política CSP aceita scripts locais e proíbe scripts inline, objetos e enquadramento. Estilos inline permanecem para atributos visuais dinâmicos. O navegador usa uma lista fechada de ações, sem interpretar atributos como código. A validação no servidor inclui tipos, limites, endereços e permissões. Os valores SQL de entrada passam por parâmetros. A auditoria registra ações administrativas e não inclui senhas. Ela não é imutável e não substitui monitoramento central.

O polling tem intervalo de um minuto com a página visível, evita chamadas simultâneas e utiliza uma assinatura do conteúdo para respostas sem mudanças. O cálculo da assinatura ainda exige consultar os dados. As tabelas de gestão são paginadas no cliente. Os gráficos só são montados ao consultar o painel. Não há comprovação de capacidade em grande escala.

Referências de revisão defensiva: [armazenamento de senhas](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) e [prevenção de CSRF](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html), ambas da OWASP.
