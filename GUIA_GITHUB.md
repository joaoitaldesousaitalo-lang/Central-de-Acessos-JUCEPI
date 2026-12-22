# Repositório privado Central-de-Acessos-JUCEPI

O Git não foi localizado no Windows da revisão. Solicite à TI o [Git para Windows](https://git-scm.com/download/win). Reabra o terminal do VS Code na pasta do projeto. Confira a identidade e use a conta institucional com autenticação multifator.

```powershell
git --version
git init -b main
git config --get user.name
git config --get user.email
git status --short
git check-ignore central.sqlite3 .env .venv/ backups/
```

Se faltar identidade, configure apenas este projeto com git config --local user.name e git config --local user.email seguidos dos respectivos valores aprovados. Em uma pasta que já tenha repositório, pule git init e confira git branch --show-current e git remote. Não sobrescreva uma origem existente.

Selecione apenas o código revisado. A pasta logos-originais é opcional e as imagens usadas já estão no HTML.

```powershell
py -3 -B preparar_git.py
py -3 -B preparar_git.py --selecionar
git diff --cached --name-only
git diff --cached --stat
git diff --cached
```

O primeiro comando verifica a lista explícita por padrões e, quando disponível, o índice Git. O segundo adiciona somente os arquivos previstos ao índice. Pare em caso de erro. O script não examina todo o histórico. Revise o conteúdo no terminal privado, inclusive testes e documentação. Remova qualquer dado privado da seleção com git rm --cached -- seguido do caminho. Nunca envie banco, chaves, backups, credenciais ou exportações. Arquivos já rastreados não são protegidos pelo .gitignore. Em caso de exposição, interrompa o envio, revogue as credenciais e revise o histórico.

Com autorização, [crie o repositório](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository) em GitHub → New repository. Selecione o proprietário autorizado, nome Central-de-Acessos-JUCEPI, visibilidade **Private** e deixe desmarcadas as opções de README, licença e gitignore. Confirme a indicação Private. Copie a URL HTTPS sem tokens.

```powershell
git commit -m "Prepara demonstração isolada da Central JUCEPI"
git remote add origin (Read-Host "URL HTTPS do repositório privado")
git push -u origin main
```

Execute o envio apenas após aprovação. Autentique-se pelo navegador. Confira a lista de arquivos e limite o acesso da integração Render a esse repositório.
