# Central de Acessos e Serviços JUCEPI

**Etapa 18 · Windows local e demonstração PostgreSQL preparada para publicação**

O [guia de hospedagem](GUIA_HOSPEDAGEM.md) descreve o ambiente separado em Flask e Gunicorn. Para testar, consulte o [relatório final](RELATORIO_FINAL.md). Os procedimentos abaixo referem-se ao SQLite local.

A Central reúne atalhos, favoritos, comunicados, notificações, agenda, contas e indicadores de utilização. O servidor atende somente no próprio computador, em [127.0.0.1 na porta 5086](http://127.0.0.1:5086/). Esta entrega prepara uma implantação futura. A configuração local continua restrita ao computador que executa o Python.

## Início rápido

Use Python 3.11 ou superior com SQLite. Mantenha o banco e os módulos na mesma pasta local protegida. Não use a pasta sincronizada para a operação institucional. Antes de atualizar uma instalação com dados, leia o [guia de instalação](GUIA_DE_INSTALACAO.md).

```powershell
.\Iniciar.bat --check
.\Iniciar.bat
```

Se preferir, execute `py -3 -B app.py --no-browser` e abra o endereço local. Para encerrar, use Ctrl+C no terminal. Não abra o HTML por duplo clique. A aplicação usa apenas a biblioteca padrão do Python. O Chrome é opcional para repetir o ensaio visual.

## Documentos

| Necessidade | Documento |
|---|---|
| Instalar, atualizar e diagnosticar | [Guia de instalação](GUIA_DE_INSTALACAO.md) |
| Usar catálogo, avisos, agenda e perfil | [Manual do usuário](MANUAL_DO_USUARIO.md) |
| Administrar contas, setores e conteúdos | [Manual do administrador](MANUAL_DO_ADMINISTRADOR.md) |
| Proteger e recuperar dados | [Política de backup](POLITICA_DE_BACKUP.md) |
| Manter o código e o banco | [Documentação técnica](DOCUMENTACAO_TECNICA.md) |
| Planejar a hospedagem institucional | [Guia de hospedagem](GUIA_DE_HOSPEDAGEM.md) |
| Consultar evidências e limitações | [Relatório de testes](RELATORIO_DE_TESTES.md) |
| Conferir a evolução do sistema | [Histórico de alterações](CHANGELOG.md) |

## Verificação sem usar o banco real

```powershell
py -3 -B -m unittest discover -v
py -3 -B verificar_interface.py
```

A suíte cria bancos e contas temporários. O segundo comando usa um perfil separado do Chrome. Não distribua o banco real, cópias, exportações ou perfis do navegador com os arquivos de código.
