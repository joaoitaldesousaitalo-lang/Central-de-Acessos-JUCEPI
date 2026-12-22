# Progresso da Central

As etapas anteriores permanecem documentadas no [histórico](CHANGELOG.md) e no [relatório da Etapa 12](RELATORIO_DE_TESTES.md).

| Etapa | Situação em 22/12/2026 | Evidência e próximo passo |
|---|---|---|
| 13 · Diagnóstico | Concluída | Arquitetura revisada. Cópia anterior às mudanças em diretório privado do Windows com validação de integridade. |
| 14 · Backend e banco | Concluída no projeto | Entrada Flask, esquema versionado, dados fictícios, administrador por terminal e ensaio reversível testados em PostgreSQL local. |
| 15 · GitHub | Parcial | Seleção explícita em preparar_git.py. Git indisponível. Falta conferir a identidade, criar o repositório privado e autorizar o envio. |
| 16 · Render | Concluída a preparação | Blueprint Free e guias prontos. Implantação externa pendente de autorização. |
| 17 · Segurança | Concluída na aplicação | Controles revisados e testes defensivos locais. Revalidar TLS, proxy, segredos e privilégios após implantação. |
| 18 · Testes e documentação | Parcial | Windows, Chrome, Flask, PostgreSQL temporário e restauração local das 17 tabelas aprovados. Faltam Linux/Gunicorn, Render, Neon e restauração remota. |

Nenhum serviço foi contratado ou publicado. A aprovação de publicação é separada da preparação do projeto.
