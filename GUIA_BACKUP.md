# Backup e recuperação

## Windows e SQLite

Em Administração → Backup completo do SQLite, escolha Criar backup agora. Atualize o histórico, valide a cópia e confira a pasta privada indicada no painel. Guarde o banco e o arquivo .sha256 juntos, fora do Git e em armazenamento protegido. Configure o intervalo conforme a [política de backup](POLITICA_DE_BACKUP.md). A rotina precisa do servidor local aberto.

Para restaurar, interrompa o uso, confira a cópia, selecione a restauração, digite RESTAURAR e confirme a senha administrativa. O sistema gera uma cópia de segurança antes de substituir o banco e encerra sessões. Entre com uma conta do estado restaurado. Confira os registros. A cópia pré-Etapa 13 inclui projeto.zip, central.sqlite3 e SHA256SUMS e deve ser recuperada pela TI em pasta isolada, com servidor parado e verificação de hashes. Não sobrescreva o original.

## Demonstração PostgreSQL

A aplicação online não gera arquivos de backup no Render. Defina responsável, retenção, local privado cifrado e frequência. Verifique os recursos disponíveis no plano do Neon. Para cópia lógica use ferramentas PostgreSQL compatíveis com a versão do servidor e conexão direta. Configure serviços libpq protegidos chamados jucepi_origem e jucepi_teste com TLS, apontando para bancos diferentes, o segundo vazio e isolado. Informe a senha no prompt. Execute em diretório privado fora do projeto. Use um arquivo novo a cada execução.

```sh
pg_dump -W --dbname="service=jucepi_origem" --format=custom --no-owner --no-acl --file=central-data.dump
pg_restore --list central-data.dump
pg_restore -W --dbname="service=jucepi_teste" --exit-on-error --single-transaction --no-owner --no-acl central-data.dump
```

Confira o código de saída em cada passo. O inventário sozinho não comprova a recuperação. Compare contagens, versão, acessos e perfis no destino. Use nova SECRET_KEY para invalidar cookies antigos. Antes de qualquer troca, faça nova cópia da origem, suspenda gravações, valide o destino e preserve a configuração anterior no cofre. Só altere os segredos do serviço após aprovação. Para reverter, retorne ao banco anterior e concilie gravações posteriores. Faça ensaios periódicos. Estes comandos não foram testados no Neon.

## Futuro ensaio autorizado SQLite → PostgreSQL

Use exclusivamente uma cópia validada da versão 12 e um banco de homologação vazio fora da demonstração. Não execute com dados pessoais sem autorização formal. Por padrão o comando abaixo lê a cópia em modo somente leitura, confere versão, integridade, referências e tabelas, sem enviar dados.

```powershell
.\.venv\Scripts\python.exe -B migrar.py C:\Cofre\copia-aprovada.sqlite3
```

Para ensaio autorizado, injete DATABASE_URL do destino via cofre, acrescente --transferir e confirme TRANSFERIR. O esquema jucepi_validacao deve estar ausente. A operação copia 14 tabelas, incluindo hashes, histórico, links e auditoria. Exclui sessões, tentativas de login e configurações locais de backup. As chaves estrangeiras são validadas pelo PostgreSQL, com conferência de contagens e ajuste de sequências na mesma transação. Falhas desfazem a operação. Não há promoção automática para a aplicação. Se o catálogo local ainda for implícito, preserve a revisão do código com os padrões locais para a futura promoção.

Para descartar o ensaio, confira o destino, faça uma cópia e use migrar.py --reverter com a confirmação EXCLUIR VALIDACAO. A operação apaga o esquema de ensaio marcado e dependências. Nunca vincule objetos externos a ele. A reversão não altera o SQLite.
