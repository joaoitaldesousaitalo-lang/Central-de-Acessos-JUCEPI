# Guia de instalação e atualização

## Pré-requisitos

- Windows, acesso a um terminal e Python 3.11 ou superior com SQLite 3.24 ou mais recente.
- Permissão de leitura dos módulos e de escrita na pasta do banco e no diretório de backups. Use uma pasta local privada. A sincronização de um SQLite em uso pode produzir conflitos entre cópias.
- Navegador atualizado. O VS Code é opcional. Abra a pasta do projeto inteira para executar os comandos no terminal integrado.

## Primeira instalação

1. Confira os arquivos de execução. São necessários `Iniciar.bat`, `app.py`, `agenda.py`, `indicadores.py`, `backups.py`, `validacao.py`, `central.html`, `central.css`, `central.js`, `indicadores.css` e `indicadores.js`.
2. No PowerShell da pasta, execute os comandos abaixo.
3. Mantenha a janela do servidor aberta. O navegador deve abrir automaticamente. Se isso não acontecer, entre em [Central local](http://127.0.0.1:5086/).
4. Somente em uma instalação realmente vazia, a pessoa responsável cria o primeiro administrador. Não há credenciais de fábrica.
5. Cadastre uma conta de teste autorizada em ambiente de homologação. Confira o perfil, a agenda e as permissões antes de usar dados de trabalho.

```powershell
py -3 --version
.\Iniciar.bat --check
.\Iniciar.bat
```

O verificador não abre o banco. Ele verifica o interpretador, os módulos da Central, a biblioteca SQLite e a presença dos arquivos da interface. O arquivo requirements.txt não solicita pacotes externos.

## Atualização com dados

1. Salve formulários, encerre a instância antiga com Ctrl+C e confirme que o servidor terminou.
2. Guarde uma cópia offline protegida da instalação anterior, inclusive banco, arquivos auxiliares SQLite existentes e código compatível. Nunca substitua uma base em uso.
3. Atualize os arquivos do programa preservando `central.sqlite3`. Ao mudar de pasta, confira se o banco correto foi acompanhado e se as permissões são adequadas. Não mantenha duas instâncias gravando cópias divergentes.
4. Execute o verificador e inicie a Central. O servidor tenta reservar a porta antes de inicializar o banco. Em versões anteriores, ele cria e valida uma cópia antes de migrar. A versão 12 cria índices e configuração de backup sem recadastrar contas.
5. Recarregue as abas com Ctrl+F5. Entre com a conta existente e confira usuários, sistemas e histórico. **Se a tela pedir para criar o primeiro administrador inesperadamente, pare** e confira a pasta e o banco instalado.
6. Gere um backup manual da versão atual e valide-o. A rotina automática começa desativada. Configure-a conforme a política da unidade.

## Diagnóstico

| Sintoma | Providência |
|---|---|
| Python não encontrado | Confira `py -3 --version` ou `python --version`. Solicite à TI um Python compatível com SQLite. |
| Porta ocupada | Verifique se a Central já está aberta. Encerre apenas a instância identificada e autorizada. Não altere o firewall. |
| Tela sem estilos ou controles | Confira os cinco arquivos da interface, a versão do servidor e o endereço HTTP. Atualize a página. |
| Erro no backup ou na migração | Pare e confira espaço, permissões e integridade das cópias. Mantenha o original intacto. |
| Sessão expirada | Entre novamente. O reinício do servidor também exige atualizar as abas para obter o novo token CSRF. |

O comando `py -3 -B app.py --no-browser` mantém a mesma porta sem abrir a janela do navegador. O arquivo .env.example é uma referência de planejamento e não altera a execução.
