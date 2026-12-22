# Publicação autorizada no Render Free

1. Revise [limites do Free](https://render.com/docs/free) e [configuração Flask](https://render.com/docs/deploy-flask). Use GitHub privado e Neon exclusivo com administrador já criado.
2. No Render, escolha New → Blueprint. Autorize a integração do GitHub somente para Central-de-Acessos-JUCEPI, escolha a branch main e confira [render.yaml](https://render.com/docs/blueprint-spec). Confirme um único Web Service Python Free, sem discos, serviços adicionais ou banco Render. Se o nome estiver ocupado, escolha outro disponível.
3. Informe DATABASE_URL no campo secreto solicitado. O Blueprint gera SECRET_KEY, define APP_ENV=demo, SESSION_COOKIE_SECURE=true e ALLOWED_HOSTS=auto, que usa RENDER_EXTERNAL_HOSTNAME. Deixe PORT a cargo do Render. Preserve a chave entre implantações. Para domínio próprio use nomes exatos separados por vírgula, incluindo o hostname do Render, sem protocolo ou caminho.
4. Se preferir New → Web Service, selecione o mesmo repositório e plano Free, defina as variáveis acima e gere uma chave aleatória exclusiva de pelo menos 32 bytes em um gerenciador seguro. Desative implantações automáticas. Configure a verificação em /health e os comandos abaixo.

```sh
pip install -r requirements.txt
gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120
```

5. Somente após autorização, aplique o Blueprint ou crie o serviço. Confira o HTTPS fornecido, abra /health e espere status ok. Essa rota testa o processo. Para verificar o banco, entre com a conta fictícia, abra indicadores, salve um favorito e valide após nova implantação. Teste o bloqueio de administração como servidor.
6. A instância gratuita pode dormir após 15 minutos sem tráfego. A primeira abertura pode demorar. A página consulta lembretes durante uso ativo e ao retornar. Não há entrega em segundo plano com o serviço suspenso. Não configure pings ou cron para mantê-lo ativo.

Em caso de erro, verifique variáveis, hostname, região, cotas, TLS e permissões do esquema. Se acrescentar domínio personalizado, inclua-o em ALLOWED_HOSTS antes de ativá-lo. O Render pode usá-lo no [cabeçalho Host das verificações de saúde](https://render.com/docs/health-checks). Não copie logs com dados privados. Para voltar, selecione uma revisão anterior compatível com a versão do banco. Suspenda o serviço se houver dúvida de segurança.
