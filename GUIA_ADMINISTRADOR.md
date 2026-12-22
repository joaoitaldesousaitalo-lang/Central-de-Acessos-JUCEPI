# Primeiro administrador da demonstração

O operador precisa de autorização e acesso ao banco exclusivo de demonstração. Não há conta padrão. O cadastro pelo navegador permanece fechado mesmo quando o banco está vazio. Execute em um terminal privado do Windows, na pasta do código. Se já tiver criado o ambiente virtual, pule a primeira linha.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:APP_ENV="demo"
Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
.\.venv\Scripts\python.exe -B administrar.py
Remove-Item Env:APP_ENV
```

O comando remove somente variáveis da sessão do terminal. Use um terminal novo dedicado. Cole no prompt oculto a URL TLS direta do projeto Neon de demonstração. Confira o destino antes de colar. Escolha um nome fictício de 3 a 40 caracteres com letras minúsculas sem acento, números, ponto, hífen ou sublinhado. Gere uma senha aleatória exclusiva com 14 a 128 caracteres. Guarde-a em cofre autorizado. Confirme a senha. A ferramenta recusa nova criação se houver qualquer conta. Feche o terminal e limpe a área de transferência.

Após a publicação, faça login no endereço HTTPS. Em Administração, cadastre apenas pessoas e setores fictícios. Teste um servidor e um gestor vinculado a setor. Não conceda administração aos visitantes. Revise o registro de operações, desative contas ao fim da apresentação e mantenha um segundo administrador autorizado para contingência. Se perder todos os acessos, procure a TI para recuperação controlada do banco. Não habilite /setup.

O [manual de administração](MANUAL_DO_ADMINISTRADOR.md) explica a gestão diária. O backup SQLite, a restauração de padrões e a transferência JSON estão reservados à instalação local.
