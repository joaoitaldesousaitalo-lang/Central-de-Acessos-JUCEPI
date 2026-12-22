# Relatório de revisão e testes · Etapa 12

**21 de dezembro de 2026 · Windows · Central de Acessos e Serviços JUCEPI**

## Resultado e escopo

Na rodada final, **28 de 28 testes automatizados passaram**. O ensaio adicional de navegador concluiu os cinco cenários previstos. A validação foi local, com servidores de teste vinculados a 127.0.0.1 em portas temporárias. Nenhum teste de restauração utilizou a instalação real.

O hash SHA-256 de central.sqlite3 antes e depois da revisão foi `C868AAB598E764E8652E42ACF54CF2B8B811935397DD953AD634CF4DC11D0763`. Os dois elementos de imagem incorporados também mantiveram seus hashes originais. O servidor da instalação não foi reiniciado. A atualização do banco real para a versão 12 está programada para sua próxima inicialização.

## Alterações entregues

- Interface separada em marcação, estilos e JavaScript. Ações de clique predefinidas, revisão de formulários, tabelas, estados de foco, diálogos, telas menores e temas.
- Backup SQLite separado da transferência em JSON. Rotina configurável, inventário, validação de integridade, autenticação de restauração e cópia anterior à substituição.
- Reforço da validação no servidor, tratamento de erros comuns, limitação de tentativas, cabeçalhos defensivos, política de scripts e controle dos arquivos servidos.
- Índices de banco, consultas de agenda mais específicas, perfil sem carregar o estado completo, atualização condicional das notificações e tabelas dos gráficos sob demanda.
- Verificação do Python e dos módulos no inicializador. Documentação de operação, hospedagem e recuperação.

**Arquivos de execução criados** — central.css, central.js, backups.py e validacao.py.

**Arquivos atualizados** — central.html, app.py, agenda.py, indicadores.js, Iniciar.bat, LEIA-ME.txt e test_perfis.py.

**Testes criados** — test_revisao.py e verificar_interface.py.

**Documentos e configuração** — README.md, MANUAL_DO_USUARIO.md, MANUAL_DO_ADMINISTRADOR.md, DOCUMENTACAO_TECNICA.md, GUIA_DE_INSTALACAO.md, GUIA_DE_HOSPEDAGEM.md, POLITICA_DE_BACKUP.md, RELATORIO_DE_TESTES.md, CHANGELOG.md, requirements.txt, .gitignore e .env.example.

## Reprodução no PowerShell

Execute no diretório do projeto. Os três primeiros comandos não iniciam o serviço com o banco de trabalho.

```powershell
.\Iniciar.bat --check
py -3 -B -m unittest discover -v
py -3 -B verificar_interface.py
```

Para iniciar efetivamente a Central, siga o [guia de instalação](GUIA_DE_INSTALACAO.md) e use `.\Iniciar.bat`. O teste de interface utiliza o Chrome instalado em `C:\Program Files\Google\Chrome\Application\chrome.exe`. O script copia os módulos para um diretório temporário e injeta as verificações nessa cópia. Ele não modifica o JavaScript da instalação.

## Suíte automatizada

| Arquivo | Testes | Cobertura principal |
|---|---:|---|
| test_perfis.py | 6 | Perfil, autorização, setor do gestor, último administrador, desativação, expiração, senhas e migração |
| test_notificacoes.py | 4 | Avisos antigos, datas, leitura individual, edição e exclusão |
| test_agenda.py | 5 | Eventos pessoais, institucionais e setoriais, participantes, horários e lembretes |
| test_indicadores.py | 5 | Agregação, filtros, períodos, variação, identidade dos sistemas, privacidade e coleta sem retroatividade |
| test_revisao.py | 8 | HTTP, arquivos públicos, cookies, CSRF, restauração, configuração automática, versão 12, entradas inválidas e respostas condicionais |
| **Total** | **28** | **Aprovados** |

O ensaio de migração 11 → 12 recriou o estado anterior retirando a configuração de backup de uma base sintética e ajustando sua versão. Verificou a cópia anterior, a preservação dos usuários e a repetição da inicialização. A versão instalada não foi restaurada nem migrada nesse ensaio.

O teste de recuperação criou uma cópia, alterou um campo, recusou confirmação e senha inválidas, restaurou a cópia temporária e verificou o conteúdo anterior ao restauro, o encerramento das sessões e a autenticação posterior. Outro teste danificou somente um arquivo temporário e confirmou a recusa. A rotina automática foi chamada diretamente com relógio simulado para verificar intervalos, sem aguardar seis horas reais.

## Ensaio no Chrome

| Área interna medida | Cenário de referência | Resultado |
|---|---|---|
| 1920 × 1080 | Painel gerencial, gráficos, exportações e apresentação | Aprovado |
| 1366 × 768 | Início, cabeçalho, indicadores, banner e menu | Aprovado |
| 1280 × 720 | Agenda e diálogo administrativo de backups | Aprovado |
| 820 × 1050 | Perfil e painel gerencial em tema escuro | Aprovado |
| 375 × 812 | Conta de servidor, navegação, notificações, perfil e agenda | Aprovado |

As capturas foram inspecionadas em diferentes rodadas. Na execução final, o script registrou as dimensões internas e verificou a largura da página, as imagens e o vínculo dos elementos renderizados com ações cadastradas. A tela de celular foi reproduzida em um quadro de teste local com a largura e a altura indicadas. Não se utilizou dispositivo físico.

O roteiro também verificou cadastro e alteração de dados, pesquisa, favoritos, histórico, inclusão, edição e exclusão de atalhos, criação e edição de categoria, publicação e leitura, backup manual e sua validação, agenda, edição do perfil, filtros e paginação. Usou uma combinação de chamadas de API, funções da interface e cliques programáticos. Não houve acionamento manual individual de todas as combinações possíveis de botões e permissões.

### Exportações e apresentação

- CSV e ICS foram verificados em memória por conteúdo. O ICS também teve conferência de alarmes e limite de bytes por linha.
- XLSX passou pela verificação do ZIP, leitura dos XMLs e conferência de uma linha do ranking.
- O PDF gerado foi conferido por cabeçalho, encerramento e posições dos objetos. A assinatura binária do PNG foi verificada.
- As regras de impressão do painel foram ativadas na cópia de teste. O modo de apresentação do catálogo e o modo executivo entraram e saíram. O navegador sem janela usou a alternativa visual quando recusou tela cheia automática.

## Falhas identificadas e corrigidas

1. O perfil carregava o conjunto de dados da Central. A nova consulta carrega somente os dados pessoais necessários.
2. A busca recriava indicadores e categorias a cada tecla. A atualização passou a se restringir à grade de atalhos.
3. O recebimento de dados permitia formatos inconsistentes de catálogo e preferências. Foram adicionadas validações e testes de rejeição.
4. Os scripts e eventos inline impediam uma política restrita a scripts locais. As ações passaram para arquivos externos e uma lista fechada.
5. Duas instalações de teste podiam compartilhar o histórico de backups no mesmo perfil do Windows. A segunda rodada sinalizou essa mistura. A pasta agora depende do caminho da instalação. As quatro cópias sintéticas daquela etapa e seus arquivos de verificação foram identificados e movidos para os diretórios temporários correspondentes. A verificação reproduzível mantém seus backups exclusivamente na pasta de teste.
6. A dimensão externa da janela diferia da área de conteúdo. O roteiro passou a registrar a área interna e foi repetido nas cinco dimensões solicitadas.

## Limites da validação e pendências

- O Iniciar.bat foi executado em modo --check. O lançamento automático do navegador em uma sessão interativa e o cenário de computador sem Python não foram exercitados.
- Não houve impressão física, abertura das exportações em aplicativos corporativos, verificação de todos os destinos externos, teste com leitor de tela ou homologação de tela cheia nativa.
- Não foram executados testes de carga, falha de energia, disco cheio, concorrência em múltiplos servidores ou avaliação independente de segurança. As otimizações são mudanças de implementação, sem percentual de ganho medido.
- Não foram realizados publicação, ajuste de firewall, hospedagem, configuração de TLS, Docker ou migração para PostgreSQL.
- Antes do uso institucional, a TI precisa validar ambiente, proteção e criptografia dos arquivos, retenção e destino externo das cópias, acesso, HTTPS, recuperação independente, carga e homologação. A pasta de desenvolvimento atual está no OneDrive. A aplicação não moveu o banco para fora dela.
