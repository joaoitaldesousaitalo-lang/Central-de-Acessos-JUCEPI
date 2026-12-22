# Manual do administrador

## Responsabilidades por perfil

| Operação | Administrador | Gestor | Servidor |
|---|---|---|---|
| Perfil, tema, favoritos e histórico | Próprios | Próprios | Próprios |
| Contas, setores, catálogo e comunicados | Gerencia | Consulta conteúdos publicados | Consulta conteúdos publicados |
| Compromissos pessoais | Próprios | Próprios | Próprios |
| Eventos de setor | Todos | Próprio setor | Visualiza os destinados a ele |
| Eventos institucionais | Gerencia | Visualiza | Visualiza |
| Indicadores | Visão geral ou filtrada | Próprio setor | Sem acesso |
| Backup completo e restauração | Gerencia | Sem acesso | Sem acesso |

## Contas e setores

Em **Usuários**, pesquise pelo nome completo ou identificador e filtre por setor ou situação. A listagem é paginada. Escolha **Cadastrar servidor**, informe um usuário de 3 a 40 caracteres com letras sem acento, números, ponto, hífen ou sublinhado e uma senha exclusiva de 10 a 128 caracteres. Não envie credenciais por canais públicos.

O identificador da conta é fixo. Em **Editar**, revise nome, e-mail, setor, cargo, perfil e situação. Um gestor precisa de setor. Desativar uma conta ou mudar seu perfil encerra as sessões. Deve permanecer ao menos um administrador ativo. Para a própria senha, use Meu Perfil. A redefinição de outra conta encerra as sessões dela e não força automaticamente uma nova troca no primeiro login.

Em **Gestão de setores**, cadastre ou edite a descrição e a posição numérica. Os dez nomes iniciais são sugestões, sujeitos à validação interna. Confira as 30 últimas operações em **Últimas alterações administrativas**.

## Catálogo e avisos

- Cadastre atalhos com nome, descrição, categoria, ícone e endereço HTTP ou HTTPS. Prefira HTTPS. Não inclua identificadores de sessão, senhas ou parâmetros confidenciais. Uma alteração no catálogo é compartilhada.
- Edite categorias em Administração. Antes de excluir uma categoria em uso, reclassifique os atalhos. Deve restar ao menos uma categoria.
- Cadastre o comunicado com título, descrição, categoria, prioridade e datas. Publicação em branco significa publicação imediata. Expiração é opcional. Fixar coloca o aviso no banner. Editar preserva leituras anteriores. A exclusão requer confirmação.
- Alterações concorrentes podem exigir recarregar a página. Antes, preserve o texto não salvo. O catálogo de outras abas não é sincronizado continuamente.

## Agenda e indicadores

Eventos institucionais ficam visíveis para todas as contas. Eventos de setor sem seleção de participantes abrangem o setor. Com seleção, ficam disponíveis aos participantes daquele setor, aos gestores do setor e à administração. Apenas o dono acessa compromissos pessoais.

Em **Indicadores Gerenciais**, selecione o período, setor, sistema e categoria. As contas e os sistemas refletem o cadastro atual. As janelas de hoje, 7 e 30 dias terminam hoje. Comunicados são gerais e os eventos contabilizados excluem os pessoais. O registro indica clique, sem confirmar abertura do site.

O ranking compara o período escolhido com o anterior de mesma duração. “Sem base” indica cobertura insuficiente. “Novo” indica zero cliques no período anterior. Gráficos podem ser consultados por ponteiro, teclado e tabela. Exporte PNG por gráfico ou CSV, Excel e PDF pelo painel. No modo executivo, use Esc ou o botão de saída. Se o navegador bloquear a tela cheia, use F11.

## Cópias e incidentes

Em **Administração → Backup completo do SQLite**, crie, valide e programe cópias. Consulte a [política de backup](POLITICA_DE_BACKUP.md) antes de restaurar. **Transferência do catálogo em JSON** substitui dados compartilhados e preferências da conta atual. Restaurar padrões também apaga o histórico pessoal da conta atual. Faça backup integral antes dessas ações.

Em caso de suspeita de exposição, interrompa a operação afetada, preserve evidências e acione a TI. Não compartilhe o banco ou os registros em canais não autorizados.
