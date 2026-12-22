# Banco de demonstração

1. Confira o [plano Free](https://neon.com/pricing). Entre no console do Neon, escolha a organização autorizada e crie um projeto exclusivo para demonstração. Escolha região aprovada pela TI e PostgreSQL suportado. Confira que o plano continua Free.
2. Em Connect, confira projeto, branch, banco e função. Use uma função exclusiva com permissão para criar o esquema no banco vazio. Escolha conexão PostgreSQL com pooling para a aplicação. Mantenha TLS e os parâmetros de segurança gerados pelo [assistente de conexão](https://neon.com/docs/connect/connect-from-any-app).
3. Copie a URI inteira diretamente para o campo secreto DATABASE_URL do Render ou para o prompt oculto de administrar.py. Use preferencialmente a conexão direta do mesmo banco para o administrador e backups. Preserve sslmode=require ou verificação mais estrita. Nunca envie a URI em mensagens, prints, comandos, Git ou documentos. Limpe a área de transferência.
4. Execute o [procedimento administrativo](GUIA_ADMINISTRADOR.md). No console, confira apenas a existência de jucepi_demo.schema_versions e versão 1. O inicializador cria o catálogo fictício uma única vez. Não importe o SQLite.
5. Monitore consumo. Se uma credencial sair do controle da equipe, rotacione a senha da função, atualize o segredo no Render e reimplante.
