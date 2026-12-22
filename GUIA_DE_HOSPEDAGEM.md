# Guia de hospedagem · Planejamento para a TI

**Estado atual.** A Central usa HTTP no loopback do computador local. Nenhum domínio, certificado, contêiner, firewall ou serviço de rede foi configurado nesta entrega. O [servidor http.server do Python](https://docs.python.org/3/library/http.server.html) é destinado ao uso local nesta solução. A aplicação ainda precisa de adaptações para produção.

## Alternativas de infraestrutura

| Alternativa | Benefício | Trabalho necessário |
|---|---|---|
| Servidor interno Windows da JUCEPI | Aproxima a operação do ambiente atual | Conta de serviço, disco protegido, supervisão, cópias fora do perfil interativo e desativação da abertura do navegador |
| Servidor Linux institucional | Permite operação sem interface gráfica | Serviço supervisionado, diretórios de dados separados do código, permissões mínimas, base de fuso e monitoramento |
| Docker em infraestrutura interna | Facilita versão reproduzível do aplicativo | Criar imagem revisada, processo sem privilégios, volumes persistentes separados, cópias externas e política de atualização |
| Rede institucional ou VPN | Define quem pode alcançar a aplicação | Aprovação de acesso, segmentação, DNS interno, HTTPS, registros e gestão de identidade |

Rede interna é uma decisão de acesso que pode acompanhar qualquer uma das três alternativas de execução. Uma imagem Docker por si só não resolve concorrência de gravação, criptografia ou recuperação.

## Caminho recomendado para homologação

1. Definir responsável técnico, quantidade esperada de usuários, disponibilidade, retenção, requisitos de privacidade, prazo de recuperação e tolerância à perda de dados.
2. Preparar ambiente separado com dados sintéticos. Adaptar os manipuladores para uma aplicação WSGI ou ASGI antes de escolher um servidor de produção. Alternativas a avaliar incluem Waitress para WSGI ou Uvicorn para ASGI. O código atual não expõe um objeto WSGI ou ASGI pronto.
3. Manter o aplicativo atrás de um proxy reverso institucional. Definir domínio aprovado, certificado confiável, renovação, redirecionamento HTTPS e política de origens. Rever Host, Origin, CSRF, cabeçalhos de proxy confiáveis, cookie Secure e HSTS após validar HTTPS. Não basta mudar o endereço de escuta.
4. Separar conta de serviço, segredos, configuração, arquivos estáticos e volumes de dados. Planejar chave CSRF compartilhada se houver vários processos. Avaliar identidade institucional, autenticação multifator, gestão de sessão e limitação de tentativas por contexto.
5. Limitar a exposição à rede aprovada. Definir logs sem senhas, tokens ou URLs sensíveis, alertas de indisponibilidade, espaço de disco, falhas de backup e trilha de auditoria com retenção aprovada.
6. Validar restauração isolada, carga, concorrência, permissões entre setores, acessibilidade, funcionamento em navegadores corporativos e retorno à versão anterior. Formalizar o aceite antes de disponibilizar aos usuários.

## SQLite e evolução para PostgreSQL

Para operação inicial com baixa concorrência, avaliar um único processo com SQLite em disco local. Não compartilhar o arquivo SQLite em uma unidade de rede. A rotina automática e o bloqueio da aplicação atual pressupõem um único processo.

Para maior volume, inventariar transações, consultas específicas do SQLite, JSON de preferências, índices, gatilhos e migrações. Projetar a camada de acesso PostgreSQL, criar identificadores e relacionamentos equivalentes, testar em cópia isolada, contar registros e reconciliar relatórios. Planejar expiração das sessões na mudança, janela de corte, congelamento das escritas, cópia final e retorno documentado. Substituir o mecanismo de backup SQLite pelo mecanismo aprovado para PostgreSQL.

## Decisão de implantação

A autorização para produção depende de validação técnica e administrativa. Permanecem pendentes a infraestrutura, o teste de carga, o transporte HTTPS, as permissões do sistema operacional, a recuperação externa e a revisão de segurança da versão hospedada. O arquivo .env.example apenas registra parâmetros futuros e não habilita nenhuma dessas opções.
