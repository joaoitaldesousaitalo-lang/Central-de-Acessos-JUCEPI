# Histórico de alterações

## Etapas 13 a 18 · 22 de dezembro de 2026

- Diagnóstico e cópia externa do projeto e do SQLite.
- Entrada Flask para demonstração com PostgreSQL, administrador por terminal e migração de ensaio reversível.
- Preparação para GitHub privado, Render Free e Neon Free. Reforço das sessões e do isolamento entre os ambientes.
- Testes de integração e guias de implantação. Consulte o [relatório final](RELATORIO_FINAL.md).

## Etapa 12 · 21 de dezembro de 2026

### Operação e segurança

- Backup SQLite manual e automático, histórico por instalação, validação de integridade e restauração autenticada com cópia de retorno.
- Esquema 12 com configuração de backup e índices adicionais. Migração somente ao iniciar a aplicação.
- Validação de catálogo, URLs, preferências e requisições JSON. Limites para reautenticação e respostas de erro sem detalhes do banco.
- Política de conteúdo com scripts locais e ações predefinidas. Restrições de arquivos HTTP, origem, cookies e permissões de navegador.
- Inicializador Windows com verificação separada de dependências e arquivos. Inclusão de documentação, testes HTTP e verificação visual reproduzível.

### Interface e desempenho

- Separação de central.html, central.js e central.css, mantendo os dois PNGs institucionais.
- Padronização de campos, modais, estados de foco, cores e ações de backup. Ajustes no modo escuro e em telas pequenas.
- Busca atualiza apenas os cartões. Perfil pessoal usa uma rota menor. Os dados tabulares dos gráficos são construídos sob demanda.
- Menos tráfego quando notificações e eventos permanecem iguais. A agenda consulta participantes apenas dos eventos visíveis.

## Funcionalidades herdadas

| Etapa | Entrega |
|---|---|
| 11 | Indicadores gerenciais, ranking, filtros, gráficos e exportações |
| 10 | Agenda, participantes, lembretes, visões de calendário, impressão e ICS |
| 9 | Perfil individual, setores, gestores, administração de contas e auditoria |
| 8 | Comunicados institucionais, banner e leitura de notificações |
| 7 | Painel pessoal, saudação, menu retrátil, interface responsiva e temas |
| 6 e anteriores | Catálogo, autenticação local, favoritos, histórico, apresentação e armazenamento SQLite |

Os itens anteriores são um resumo funcional. Não especificam datas de implantação ou aprovação institucional.
