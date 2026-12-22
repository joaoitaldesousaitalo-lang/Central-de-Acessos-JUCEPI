# Política de backup e recuperação

**Proposta operacional para aprovação da JUCEPI.** A TI deve designar responsáveis, frequência, retenção e destinos autorizados considerando o volume, a disponibilidade e os dados pessoais.

## Escopo e localização

A cópia SQLite inclui todas as tabelas, inclusive credenciais derivadas, sessões, contas, favoritos, histórico, agenda, indicadores, configurações e auditoria. A exportação JSON do catálogo cobre apenas parte do conteúdo. Uma instalação pode ter arquivos anexos fora do banco, como código e documentação, que precisam de versionamento separado.

- No Windows, a instalação normal grava em `%LOCALAPPDATA%\CentralJUCEPI\backups\<identificador>`. O identificador deriva do caminho absoluto do banco. Mudar a pasta ou o usuário do Windows pode alterar a localização. Confira o caminho mostrado no painel.
- Sem LOCALAPPDATA, a pasta fica ao lado do banco, em `backups`. O servidor não publica esse diretório.
- Cada cópia possui um arquivo .sqlite3 e um .sha256 correspondente. Mantenha o par junto. A soma permite detectar alterações acidentais. Quem puder alterar os dois arquivos também pode substituir a soma. Não há assinatura nem criptografia embutida.
- As cópias pré-migração usam o prefixo central-v. Elas e as cópias de outras versões ficam fora da restauração pelo painel. Mantenha o código compatível para recuperação assistida pela TI.

## Rotina recomendada

1. Faça uma cópia manual antes de importações, atualizações e operações de impacto. Selecione **Criar backup agora** e depois **Validar** no histórico.
2. Configure a rotina no painel. Ela começa desativada. Estão disponíveis intervalos de 1, 6, 12, 24, 48 ou 168 horas. O servidor verifica a agenda a cada minuto enquanto está ligado. Não exige navegador aberto. Sem cópia automática recente, a próxima verificação pode gerar uma imediatamente.
3. Uma falha automática é sinalizada no painel e no registro administrativo. A rotina espera 15 minutos antes de tentar outra vez. Se houver alerta, confirme espaço e permissões, crie e valide uma cópia manual e acompanhe a execução seguinte.
4. Como ponto de partida, avaliar cópias diárias, retenção de 30 dias e uma cópia adicional criptografada em destino institucional independente. Essas medidas não estão habilitadas automaticamente. Não há exclusão automática. Acompanhe espaço, quantidade e idade dos arquivos.
5. Planeje ensaios periódicos em ambiente isolado. Registre a duração, o intervalo máximo perdido e o resultado. A frequência é uma meta, sujeita à disponibilidade do servidor.

## Restauração pelo painel

Somente uma conta administradora ativa pode restaurar. Agende indisponibilidade, interrompa alterações concorrentes e confirme a existência de uma conta administrativa utilizável na cópia escolhida.

1. Na seção de backup completo, confira data, tamanho e nome do arquivo. Selecione **Validar**. A Central confere a soma, a versão, tabelas necessárias, integridade e chaves estrangeiras.
2. Selecione **Restaurar**. Confira novamente o nome, informe a senha administrativa atual e digite **RESTAURAR**. Cancelar encerra o diálogo sem substituir o banco.
3. O servidor prepara a cópia em memória, verifica a existência de um administrador ativo e cria uma cópia **Antes de restaurar**. Se uma dessas verificações falhar, a substituição não começa.
4. A restauração usa a API de backup SQLite e limpa sessões da imagem restaurada. A auditoria registra a operação. Alterações posteriores ao ponto escolhido ficam apenas na cópia de segurança anterior à restauração.
5. Entre com uma conta da cópia recuperada. Confira usuários, permissões, catálogo, agenda, leituras, métricas e a configuração automática, que também volta ao estado da cópia. Recarregue as demais abas.

Em caso de falha, preserve as duas cópias e não repita a operação sem diagnóstico. Se o banco não abrir ou o acesso administrativo estiver indisponível, a TI deve recuperar a imagem em ambiente separado e validar versão, integridade, contas e sessões antes da retomada.

## Controles necessários

Restrinja leitura e gravação ao operador e à conta de serviço. Proteja os volumes e as cópias externas com criptografia institucional. Nunca use uma pasta pública, um repositório Git ou sincronização genérica para o banco ativo. Não aceite arquivos de origem desconhecida. Para procedimentos e limites da cópia consistente, consulte a [API de backup do SQLite](https://www.sqlite.org/backup.html).
