
const paths=["M5 3h14v18H5z M9 8h6M9 12h6M9 16h3","M3 4h18v16H3z M3 9h18M3 14h18M14 9v11","M3 3v18h18M8 16v-5M13 16V5M18 16V8","M4 21V4h11v17M15 10h5v11M2 21h20M8 8h3M8 12h3M8 16h3","M12 6Q7 3 2 5v14q5-2 10 1q5-3 10-1V5q-5-2-10 1v14","M3 4h18v13H9l-6 4zM7 9h10M7 13h6","M5 3h14v18H5zM8 12l3 3 5-6","M2 6h8l2 2h10v12H2zM2 11h20","M2 20h20M3 20v-9h6v9M9 20V4h6v16M15 20v-6h6v6","M12 22Q4 14 4 9a8 8 0 1 1 16 0Q20 14 12 22M15 9a3 3 0 1 1-6 0a3 3 0 1 1 6 0"]
// Início do catálogo local
const cats=['Todos','Serviços','Documentos','Indicadores','Atendimento','★ Favoritos']
const data=[
['Certidões online','Consulte como solicitar certidões digitais.',1,'certidoes',paths[0]],
['Tabela de preços','Confira os valores dos serviços da Junta.',2,'tabela-de-precos',paths[1]],
['Painel Empresarial','Explore indicadores empresariais do Piauí.',3,'https://painelempresarial.jucepi.pi.gov.br/',paths[2]],
['Registro de empresas','Veja como abrir, alterar ou baixar uma empresa.',1,'abertura-alteracao-e-baixa-de-empresa',paths[3]],
['Manuais de serviços','Encontre instruções para cada procedimento.',2,'manuais-de-servicos',paths[4]],
['Fale conosco','Localize os canais de contato da JUCEPI.',4,'fale-conosco',paths[5]],
['Autenticação de livros','Consulte as etapas para autenticar livros.',1,'autenticacao-de-livros',paths[6]],
['Documentos da Junta','Acesse os arquivos disponíveis no portal.',2,'documentos',paths[7]],
['Ranking de abertura','Compare dados sobre abertura de empresas.',3,'https://rankingnacional.jucepi.pi.gov.br/',paths[8]],
['Endereço e horários','Planeje o atendimento presencial.',4,'endereco-e-horario-de-atendimento',paths[9]]]
const base='https://portal.pi.gov.br/jucepi/'
// Fim do catálogo local
let cat=0,fav=new Set()
const labels=['Certidão','Tabela','Gráfico','Empresa','Livro','Mensagem','Validação','Pasta','Ranking','Localização']
data.forEach(d=>{if(!d[3].startsWith('https:'))d[3]=base+d[3]+'/'})
const key='jucepi.central.v4'
function valid(v){try{let u=new URL(v);return ['http:','https:'].includes(u.protocol)&&!u.username&&!u.password?u.href:''}catch{return ''}}

let posts=['Exemplo de aviso · Consulte a tabela de preços antes de orientar sobre valores.'],ci=-1
let systemIds=[]
const newSystemId=()=>crypto.randomUUID().replaceAll('-','')
const snapshot=()=>({version:5,systemIds:systemIds.slice(),rows:data,groups:cats.slice(1,-1),posts:posts.map(p=>typeof p==="string"?p:fields(p)),stars:[...fav],dark:document.body.classList.contains('dark')})
const defaultState=JSON.parse(JSON.stringify(snapshot()))
const clean=(v,n)=>typeof v==='string'&&v.trim()&&v.length<=n
function check(b){
let {rows:r,groups:g,stars:f,posts:p,dark}=b
if(![4,5].includes(b.version)||![r,g,f,p].every(Array.isArray)||typeof dark!=='boolean'||!g.length||!g.every(x=>clean(x,35))||new Set(['Todos','Favoritos','★ Favoritos',...g].map(x=>x.trim().toLowerCase())).size!==g.length+3||!p.every(x=>clean(x,600)||(x&&clean(x.title,120)&&clean(x.description,600)&&kinds.includes(x.category)&&[1,2,3].includes(x.priority)&&typeof x.pinned==='boolean'&&Number.isInteger(x.published)&&x.published>=0&&x.published<=253402300799&&(x.expires===null||Number.isInteger(x.expires)&&x.expires>x.published&&x.expires<=253402300799))))throw Error()
if(!r.every(d=>Array.isArray(d)&&d.length===5&&clean(d[0],65)&&typeof d[1]==='string'&&d[1].length<=150&&Number.isInteger(d[2])&&d[2]>0&&d[2]<=g.length&&clean(d[3],8000)&&valid(d[3])===d[3]&&paths.includes(d[4])))throw Error()
let urls=new Set(r.map(d=>d[3]))
if(urls.size!==r.length||!f.every(x=>urls.has(x))||new Set(f).size!==f.length)throw Error()
}
function applyState(b){
check(b)
const oldIds=new Map(data.map((row,i)=>[row[3],systemIds[i]]))
if(b.systemIds?.length&&(!Array.isArray(b.systemIds)||b.systemIds.length!==b.rows.length||new Set(b.systemIds).size!==b.rows.length||!b.systemIds.every(id=>typeof id==='string'&&/^[a-f0-9]{32}$/.test(id))))throw Error('IDs inválidos no catálogo.')
systemIds=b.rows.map((row,i)=>b.systemIds?.[i]||oldIds.get(row[3])||newSystemId())
data.length=0;for(let d of b.rows)data.push(d.slice())
cats.length=1;for(let x of b.groups)cats.push(x);cats.push('★ Favoritos')
fav=new Set(b.stars);document.body.classList.toggle('dark',b.dark)
}

let me,rev,first=false,pending=Promise.resolve(),lastShared='',stopped=false
async function api(route,body={}){
 const response=await fetch('/'+route,{method:'POST',headers:{'Content-Type':'application/json','X-Central':'6','X-CSRF-Token':me?.csrf||''},body:JSON.stringify({...body,actor:me?.name})})
 const result=await response.json()
 if(!response.ok){
 if(route==='state'&&response.status===401)return result
 if(response.status===401&&me)location.reload()
 throw Error(result.error||(response.status===409?'O catálogo foi atualizado em outra janela. Recarregue a página.':'Operação recusada. Verifique a sessão.'))
 }
 return result
}
function shared(){return JSON.stringify({rows:data,groups:cats.slice(1,-1)})}
function save(restorePosts,click){
 if(!me||stopped)return
 const prefs={stars:[...fav],dark:document.body.classList.contains('dark'),clicks:clicks.slice()}
 const text=shared(),changed=me.role==='admin'&&(restorePosts!==undefined||text!==lastShared)
 const keys=changed?systemIds.slice():null
 lastShared=text
 pending=pending.then(async()=>{
 if(stopped)return
 const r=await api('save',changed?{catalog:JSON.parse(text),systemIds:keys,prefs,rev,restorePosts,click}:{prefs,click})
 if(r.recorded===false)notice.textContent='O catálogo mudou. Atualize a página para registrar novos cliques.'
 if(changed)rev=r.rev
 if(restorePosts)await updateFeed()
 }).catch(e=>{stopped=true;alert('Não foi possível salvar. '+e.message);location.reload()})
}
async function logout(){try{await pending;await api('logout');location.reload()}catch{alert('Não foi possível sair. Verifique a conexão e tente novamente.')}}
async function boot(){
 try{
 let user=await api('state')
 if(user.demo){
  document.querySelector('#welcome p').textContent='Demonstração · Use apenas dados fictícios.'
  backupBox.hidden=true
  upload.closest('.box').hidden=true
 }
 if(!user.name){
 first=user.first
 gateTitle.textContent=first?'Criar administrador':'Central de Acessos'
 hint.textContent=first?'Primeiro acesso. Escolha um usuário e uma senha exclusiva. Guarde esses dados.':'Entre com sua conta de administrador ou servidor.'
 if(user.demo)hint.textContent='Demonstração com dados fictícios. Use somente a conta de teste fornecida.'
 enter.textContent=first?'Criar conta e entrar':'Entrar'
 password.autocomplete=first?'new-password':'current-password'
 enter.disabled=false;return
 }
 if(!user.systemIds||!user.agenda||!user.profile||!user.csrf||!Array.isArray(user.posts)){
  hint.textContent='Versão incompatível. Atualize a página ou contate a administração.'
  return
 }
 me=user;rev=user.rev;receiveCalendar(user.agenda)
 const b={...defaultState,...user.catalog,systemIds:user.systemIds,posts:user.posts},prefs=user.prefs
 b.stars=(prefs.stars||[]).filter(url=>b.rows.some(d=>d[3]===url));b.dark=!!prefs.dark
 applyState(b);posts=user.posts;lastRefresh=Date.now();lastShared=shared();clicks=prefs.clicks||[]
 displayIdentity()
 document.body.classList.toggle('regular',user.role!=='admin')
 setIcon();render();renderFeed();document.body.classList.remove('locked')
 }catch(e){hint.textContent=location.protocol==='https:'?'Serviço indisponível. Aguarde e atualize a página.':'Não foi possível iniciar. Execute Iniciar.bat e use http://127.0.0.1:5086/';authMsg.textContent=e.message}
}
gate.onsubmit=async e=>{e.preventDefault();enter.disabled=true;authMsg.textContent="Verificando acesso…";try{await api(first?'setup':'login',{name:username.value,password:password.value});location.reload()}catch(err){authMsg.textContent=err.message;enter.disabled=false}}

const esc=v=>v.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
let editing=-1,pick=0
function options(){category.innerHTML=cats.slice(1,-1).map((x,i)=>'<option value="'+(i+1)+'">'+esc(x)+'</option>').join('')}
function drawIcons(i){pick=i;icons.innerHTML=paths.map((p,j)=>'<button type="button" aria-label="'+labels[j]+'" title="'+labels[j]+'" aria-pressed="'+(j===i)+'" data-action="drawIconsById" data-index="'+j+'"><svg viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="2"><path d="'+p+'"/></svg></button>').join('')}
function editor(i=-1){if(me?.role!=='admin')return;
editing=i;let d=data[i]||['','',cat>0&&cat<cats.length-1?cat:1,'',paths[0]]
titleEdit.textContent=i<0?'Novo atalho':'Editar atalho'
nm.value=d[0];descr.value=d[1];category.value=d[2];addr.value=d[3];drawIcons(paths.indexOf(d[4]))
document.getElementById('remove').hidden=i<0;nm.setCustomValidity('');addr.setCustomValidity('');modal.showModal()}
nm.oninput=()=>nm.setCustomValidity('')
addr.oninput=()=>addr.setCustomValidity('')
function finish(msg){modal.close();notice.textContent=msg;save();cat=0;q.value='';render();heading.scrollIntoView({block:'nearest'})}
formEdit.onsubmit=e=>{
e.preventDefault();let url=valid(addr.value.trim()),name=nm.value.trim()
if(!name){nm.setCustomValidity('Informe um nome.');return nm.reportValidity()}
if(!url||data.some((d,i)=>i!==editing&&d[3]===url)){addr.setCustomValidity(url?'Já existe um atalho para este endereço.':'Use http:// ou https:// sem credenciais.');return addr.reportValidity()}
let row=[name,descr.value.trim(),Number(category.value),url,paths[pick]]
if(editing<0){data.unshift(row);systemIds.unshift(newSystemId())}
else{if(fav.delete(data[editing][3]))fav.add(url);data[editing]=row}
finish(name+(editing<0?' adicionado.':' atualizado.'))}
function askDelete(){if(editing<0)return;delText.textContent='Remover “'+data[editing][0]+'” desta Central e dos favoritos? O site original continuará disponível.';confirmBox.showModal()}
function erase(){if(editing<0)return;fav.delete(data[editing][3]);data.splice(editing,1);systemIds.splice(editing,1);confirmBox.close();finish('Atalho excluído.')}
function setIcon(){
 personalTheme.value=document.body.classList.contains('dark')?'dark':'light'
 const dark=document.body.classList.contains('dark')
 theme.textContent=dark?'☀':'☾'
 theme.title=dark?'Ativar modo claro':'Ativar modo escuro'
 theme.setAttribute('aria-label',theme.title)
};setIcon();theme.onclick=()=>{document.body.classList.toggle('dark');setIcon();save()}
const localFormat=options=>new Intl.DateTimeFormat('pt-BR',{timeZone:'America/Fortaleza',...options})
const clockFormat=localFormat({dateStyle:'short',timeStyle:'medium'})
const hourFormat=localFormat({hour:'2-digit',hourCycle:'h23'})
const dayFormat=localFormat({dateStyle:'full'})
function tick(){
 const now=new Date()
 clock.textContent=clockFormat.format(now)
 if(!me)return
 const hour=Number(hourFormat.format(now))
 const message=(hour<5||hour>=18?'Boa noite':hour<12?'Bom dia':'Boa tarde')+', '+(me.profile.full_name?.split(' ')[0]||me.name)+'!'
 if(greeting.textContent!==message)greeting.textContent=message
 const date=dayFormat.format(now)
 if(today.textContent!==date)today.textContent=date
}
tick();setInterval(tick,1000)
const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()

let clicks=[]
function track(i){
clicks.unshift({title:data[i][0],at:Date.now()});clicks.length=Math.min(100,clicks.length);save(undefined,systemIds[i]);insights()
}
function storeLog(){save()}
function insights(){
const totals=new Map()
clicks.forEach(e=>totals.set(e.title,(totals.get(e.title)||0)+1))
const top=[...totals].sort((a,b)=>b[1]-a[1]).slice(0,3)
popular.innerHTML=top.map(([t,n])=>'<li><b>'+n+'</b>'+esc(t)+'<div><span style="width:'+100*n/top[0][1]+'%"></span></div></li>').join('')||'<li>Abra um atalho para iniciar o ranking.</li>'
stats.innerHTML=[
 ['Sistemas',data.length,'<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z"/></svg>'],
 ['Favoritos',fav.size,'<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2l3 7 7 1-5 5 1 7-6-4-6 4 1-7-5-5 7-1z"/></svg>'],
 ['Comunicados',activePosts().length,'<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7h6l11-4v16l-11-4H3zM9 7v8M5 15l2 6h4l-2-6"/></svg>'],
 ['Acessos recentes',clicks.length,'<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 4v6h6M3 10a9 9 0 1 1 2 8M12 7v5l4 2"/></svg>']
].map(([t,n,svg])=>'<div class="metric"><i>'+svg+'</i><small>'+t+'</small><b>'+n+'</b></div>').join('')
for(let [el,on] of [[mgBtn,!management.hidden],[profileBtn,peopleMode==='personal'],[peopleBtn,peopleMode==='directory'],[teamBtn,peopleMode==='team'],[agendaBtn,!calendarPage.hidden],[inboxBtn,!inbox.hidden],[homeBtn,!catalog.hidden&&!compact&&cat!==cats.length-1],[systemsBtn,!catalog.hidden&&compact&&cat!==cats.length-1],[favBtn,!catalog.hidden&&cat===cats.length-1],[histBtn,!activity.hidden]])el.setAttribute('aria-pressed',String(on))
}
let compact=false
const narrow=matchMedia('(max-width:1020px)')
function fold(value){
 document.body.classList.toggle('folded',value)
 collapseBtn.setAttribute('aria-expanded',String(!value))
 collapseBtn.title=value?'Expandir menu':'Recolher menu'
 collapseBtn.setAttribute('aria-label',collapseBtn.title)
}
for(const button of menuItems.querySelectorAll('button')){
 button.title=button.textContent
 button.setAttribute('aria-label',button.title)
}
collapseBtn.onclick=()=>fold(!document.body.classList.contains('folded'))
narrow.onchange=()=>fold(narrow.matches)
fold(narrow.matches)
function systems(){go(0,true);q.focus()}
function go(i,onlySystems=false){
 compact=onlySystems||i===cats.length-1
 catalog.classList.toggle('compact',compact)
 if(narrow.matches){fold(true);collapseBtn.focus()}
 notice.textContent=''
leavePeople();inbox.hidden=true;catalog.hidden=false;activity.hidden=true;cat=i;q.value='';render();window.scrollTo(0,0)}
function showLog(){
if(narrow.matches){fold(true);collapseBtn.focus()}
leavePeople();inbox.hidden=true;catalog.hidden=true;activity.hidden=false;insights()
document.getElementById('events').innerHTML=clicks.map(e=>'<li>'+esc(e.title)+'<time>'+new Date(e.at).toLocaleString('pt-BR')+'</time></li>').join('')||'<li>Nenhum acesso registrado.</li>'
window.scrollTo(0,0)
}
function clearLog(){if(confirm('Apagar os cliques registrados e zerar o ranking local?')){clicks=[];storeLog();showLog()}}
let ownFull=false
async function present(){
go(0);document.body.classList.add('showcase');leave.hidden=false
try{if(!document.fullscreenElement&&document.documentElement.requestFullscreen){await document.documentElement.requestFullscreen();ownFull=true}}catch{notice.textContent='Modo de apresentação ativo. Use F11 para tela cheia.'}
}
function exitShow(){document.body.classList.remove('showcase');leave.hidden=true;if(ownFull&&document.fullscreenElement)document.exitFullscreen().catch(()=>{});ownFull=false}
document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement)exitShow()})
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!leave.hidden)exitShow()})
function render(){
insights()
options()
tabs.innerHTML=cats.map((c,i)=>'<button aria-pressed="'+(i===cat)+'" data-action="chooseById" data-index="'+i+'">'+esc(c)+(i===cats.length-1?' ('+fav.size+')':'')+'</button>').join('')
heading.textContent=cat?cats[cat]:'Todos os sistemas'
renderGrid()
}
function renderGrid(){
const query=norm(q.value.trim())
let n=0
grid.innerHTML=data.map(([name,desc,c,url,path],i)=>{
if((cat===cats.length-1?!fav.has(url):cat&&cat!==c)||query&&!norm(name+' '+desc+' '+cats[c]+' '+url).includes(query))return ''
n++;name=esc(name);desc=esc(desc)
let on=fav.has(url)
return '<article><div class="row"><i><svg width="25" height="25" viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="'+path+'"/></svg></i><small>'+esc(cats[c])+'</small></div><button id="star'+i+'" class="'+(on?'on':'')+'" aria-label="'+(on?'Remover dos favoritos':'Favoritar')+' — '+name+'" data-action="starById" data-index="'+i+'">'+'<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2l3 7 7 1-5 5 1 7-6-4-6 4 1-7-5-5 7-1z"/></svg>'+'</button><h3>'+name+'</h3><p>'+desc+'</p><a data-action="trackById" data-index="'+i+'" data-middle="true" target="_blank" rel="noopener" href="'+esc(url)+'">Acessar sistema <svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4h6v6M20 4 9 15M10 5H4v15h15v-6"/></svg></a><button class="edit" data-action="editorById" data-index="'+i+'" aria-label="Editar '+name+'">Editar atalho</button></article>'
}).join('')||'<article><p>'+(!data.length?'Use Novo atalho para cadastrar o primeiro serviço.':cat===cats.length-1&&!fav.size?'Marque a estrela de um serviço para vê-lo aqui.':'Nenhum resultado para esta busca.')+'</p><button data-action="choose0">Ver todos</button></article>'
count.textContent=n+(n===1?' sistema':' sistemas')
}
function choose(i){cat=i;q.value='';render();tabs.children[i].focus()}
function star(i){let u=data[i][3];fav.has(u)?fav.delete(u):fav.add(u);save();render();(document.getElementById('star'+i)||heading).focus()
notice.textContent=fav.has(u)?'Adicionado aos favoritos.':'Removido dos favoritos.'}

function dashboard(){
metrics.innerHTML=[['Atalhos',data.length],['Categorias',cats.length-2],['Favoritos',fav.size],['Comunicados',posts.length]].map(([l,n])=>'<div class="metric"><small>'+l+'</small><b>'+n+'</b></div>').join('')
const actions=(kind,i)=>'<button data-action="editCategory" data-index="'+i+'">Editar</button><button data-action="dropCategory" data-index="'+i+'">Excluir</button>'
catList.innerHTML=cats.slice(1,-1).map((x,i)=>'<div class="row item"><span>'+esc(x)+' ('+data.filter(d=>d[2]===i+1).length+')</span>'+actions('Cat',i+1)+'</div>').join('')
managePosts()
}
function openAdmin(){if(me?.role!=='admin')return;refreshFeed();editCat();editPost();dashboard();adminStatus.textContent='';admin.showModal();if(!me.demo)refreshBackups()}
function commit(msg,restorePosts){leavePeople();inbox.hidden=true;catalog.hidden=false;activity.hidden=true;cat=0;q.value='';notice.textContent='';adminStatus.textContent=msg;save(restorePosts);render();dashboard()}
function editCat(i=-1){ci=i;catName.value=i<0?'':cats[i];catBtn.textContent=i<0?'Adicionar':'Salvar';catCancel.hidden=i<0;if(i>=0)catName.focus()}
catForm.onsubmit=e=>{e.preventDefault();let x=catName.value.trim()
if(!x||norm(x)==='favoritos'||cats.some((v,i)=>ci!==i&&norm(v)===norm(x)))return adminStatus.textContent='Escolha um nome exclusivo para a categoria.'
if(ci<0)cats.splice(-1,0,x);else cats[ci]=x;editCat();commit('Categoria salva.')}
function dropCat(i){
if(cats.length<=3||data.some(d=>d[2]===i))return adminStatus.textContent='Mantenha ao menos uma categoria. Para excluir uma categoria em uso, edite os atalhos e escolha outra categoria.'
if(confirm('Excluir a categoria '+cats[i]+'?')){cats.splice(i,1);data.forEach(d=>{if(d[2]>i)d[2]--});editCat();commit('Categoria excluída.')}}
const kinds=['Informativo','Importante','Urgente','Manutenção','Evento']
const levels=['','Normal','Alta','Máxima']
const kindOptions=kinds.map(k=>'<option>'+k+'</option>').join('')
postKind.innerHTML=kindOptions
kindFilter.innerHTML+=kindOptions+'<option>Agenda</option>'
const dateLabel=t=>new Date(t*1000).toLocaleString('pt-BR',{dateStyle:'short',timeStyle:'short',timeZone:'America/Fortaleza'})
const inputDate=t=>t==null?'':new Date((t-10800)*1000).toISOString().slice(0,19)
const toSeconds=v=>v?Date.parse(v+'-03:00')/1000:null
const activePosts=()=>posts.filter(p=>p.active)
const allMessages=()=>[...activePosts(),...schedule.alerts].sort((a,b)=>b.published-a.published)
const fields=({title,description,category,priority,pinned,published,expires})=>({title,description,category,priority,pinned,published,expires})
let editingPost=null,rotation=0,slide=0,featured=[],paused=matchMedia('(prefers-reduced-motion: reduce)').matches
let feedQueue=Promise.resolve(),lastRefresh=0,refreshing=false,feedTag='',contactsAt=0
function editPost(id){
 editingPost=posts.find(p=>p.id===id)
 const p=editingPost
 postTitle.value=p?.title||''
 postText.value=p?.description||''
 postKind.value=p?.category||kinds[0]
 postPriority.value=p?.priority||1
 postPin.checked=!!p?.pinned
 postStart.value=inputDate(p?.published)
 postEnd.value=inputDate(p?.expires)
 postBtn.textContent=p?'Salvar':'Publicar'
 postCancel.hidden=!p
 if(p)postTitle.focus()
}
postForm.onsubmit=async e=>{
 e.preventDefault()
 const p=editingPost
 const post={title:postTitle.value.trim(),description:postText.value.trim(),category:postKind.value,
 priority:Number(postPriority.value),pinned:postPin.checked,published:toSeconds(postStart.value)??Math.floor(Date.now()/1000),expires:toSeconds(postEnd.value)}
 if(!post.title||!post.description||post.expires!==null&&post.expires<=post.published){
  adminStatus.textContent='Informe título e descrição. A expiração deve ser posterior à publicação.'
  return
 }
 postBtn.disabled=true
 try{
  await updateFeed(p?'update-post':'create-post',{id:p?.id,version:p?.version,post})
  editPost()
  adminStatus.textContent=p?'Comunicado atualizado.':'Comunicado salvo.'
 }catch(error){adminStatus.textContent=error.message}
 finally{postBtn.disabled=false}
}
async function dropPost(id){
 const p=posts.find(x=>x.id===id)
 if(!p||!confirm('Excluir o comunicado “'+p.title+'”?'))return
 try{
  await updateFeed('delete-post',{id,version:p.version})
  if(editingPost?.id===id)editPost()
  adminStatus.textContent='Comunicado excluído.'
 }catch(error){adminStatus.textContent=error.message}
}
function meta(p){
 if(p.event)return '<div class="meta"><span>Agenda · '+p.lead+'</span> · '+dateLabel(p.published)+'</div>'
 return '<div class="meta"><span class="'+(p.category==='Urgente'?'urgent':'')+'">'+esc(p.category)+'</span> · '+dateLabel(p.published)+' · Prioridade '+levels[p.priority].toLowerCase()+(p.pinned?' · Fixado':'')+'</div>'
}
function managePosts(){
 postList.innerHTML=posts.map(p=>'<div class="item"><b>'+esc(p.title)+'</b>'+meta(p)+
 '<small>'+(p.active?'Publicado':p.expires&&p.expires<=Date.now()/1000?'Expirado':'Agendado')+(p.expires?' · Expira em '+dateLabel(p.expires):'')+'</small><p>'+esc(p.description)+'</p><div class="row"><button data-action="editPostById" data-index="'+p.id+'">Editar</button><button data-action="dropPostById" data-index="'+p.id+'">Excluir</button></div></div>').join('')||'<p>Nenhum comunicado.</p>'
}
function messageRow(p){
 return '<div class="message '+(p.read?'':'unread')+'">'+meta(p)+'<button class="subject" data-action="openMessageById" data-index="'+p.id+'">'+esc(p.title)+'</button>'+
 (p.read?'<small>Lida</small>':'<button class="mark" data-action="markReadById" data-index="'+p.nid+'">Marcar como lida</button>')+'</div>'
}
function renderInbox(){
 inboxTitle.textContent='Notificações'
 if(!inbox.hidden)insights()
 const filter=readFilter.value,kind=kindFilter.value
 const matches=allMessages().filter(p=>(!kind||p.category===kind)&&
 (!filter||filter==='urgent'&&p.category==='Urgente'||filter==='read'&&p.read||filter==='new'&&!p.read))
 inboxList.innerHTML=matches.map(messageRow).join('')||'<p>Nenhuma notificação para este filtro.</p>'
}
readFilter.onchange=kindFilter.onchange=renderInbox
function renderFeed(){
 const visible=activePosts(),messages=allMessages(),unread=messages.filter(p=>!p.read).length
 badge.textContent=unread
 badge.hidden=!unread
 bell.setAttribute('aria-label','Notificações, '+unread+' não lidas')
 for(const b of document.querySelectorAll('.allRead'))b.disabled=!unread
 recent.innerHTML=messages.slice(0,5).map(messageRow).join('')||'<p>Nenhuma notificação disponível.</p>'
 board.parentElement.hidden=!visible.length
 board.innerHTML='<summary>Comunicados internos ('+visible.length+')</summary>'+visible.map(messageRow).join('')
 renderInbox()
 const next=visible.filter(p=>p.pinned).sort((a,b)=>b.priority-a.priority)
 if(JSON.stringify(next.map(p=>[p.id,p.version]))!==JSON.stringify(featured.map(p=>[p.id,p.version]))){
  featured=next;slide=0;paintBanner()
 }
 if(admin.open)dashboard()
 insights()
}
function paintBanner(){
 clearTimeout(rotation)
 banner.hidden=!featured.length
 if(banner.hidden)return
 const p=featured[slide]
 featureText.innerHTML=meta(p)+'<h2>'+esc(p.title)+'</h2><p>'+esc(p.description)+'</p>'
 if(!matchMedia('(prefers-reduced-motion: reduce)').matches)featureText.animate([{opacity:.3},{opacity:1}],{duration:300})
 slideControls.hidden=featured.length<2
 positions.innerHTML=featured.map((_,i)=>'<button aria-label="Comunicado '+(i+1)+' de '+featured.length+'" aria-pressed="'+(slide===i)+'" data-action="moveSlideById" data-index="'+i+'"></button>').join('')
 pauseSlide.textContent=paused?'Retomar':'Pausar'
 scheduleSlide()
}
function scheduleSlide(){
 clearTimeout(rotation)
 if(!paused&&featured.length>1&&!document.hidden&&!banner.matches(':hover')&&!banner.contains(document.activeElement))
  rotation=setTimeout(()=>moveSlide(slide+1),8000)
}
function moveSlide(i){
 if(!featured.length)return
 const focus=positions.contains(document.activeElement)
 slide=(i+featured.length)%featured.length;paintBanner()
 if(focus)positions.children[slide].focus()
}
banner.onmouseenter=banner.onfocusin=()=>clearTimeout(rotation)
banner.onmouseleave=banner.onfocusout=()=>setTimeout(scheduleSlide,0)
pauseSlide.onclick=()=>{paused=!paused;paintBanner()}
function openMessage(id){
 const p=allMessages().find(x=>x.id===id)
 if(!p)return
 dropdown.hidden=true;bell.setAttribute('aria-expanded','false')
 if(p.event){calendarDetails(p.event);if(!p.read)markRead(p.nid);return}
 messageTitle.textContent=p.title
 messageBody.innerHTML=meta(p)+'<p>'+esc(p.description)+'</p>'+(p.expires?'<small>Expira em '+dateLabel(p.expires)+'</small>':'')
 messageDialog.showModal()
 if(!p.read)markRead(p.nid)
}
async function markRead(nid){
 try{await updateFeed('read',nid?{nid}:{all:true})}
 catch(error){alert('Não foi possível registrar a leitura. '+error.message)}
}
function closeDropdown(){
 dropdown.hidden=true;bell.setAttribute('aria-expanded','false')
}
bell.onclick=()=>{
 dropdown.hidden=!dropdown.hidden
 bell.setAttribute('aria-expanded',String(!dropdown.hidden))
 if(!dropdown.hidden)refreshFeed()
}
document.addEventListener('click',e=>{if(!notificationBox.contains(e.target))closeDropdown()})
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!dropdown.hidden){closeDropdown();bell.focus()}})
function showInbox(){
 leavePeople()
 closeDropdown()
 if(narrow.matches)fold(true)
 catalog.hidden=activity.hidden=true;inbox.hidden=false
 readFilter.value=kindFilter.value=''
 renderInbox();inboxTitle.focus();window.scrollTo(0,0);refreshFeed()
}
function updateFeed(route='notifications',payload={}){
 const task=feedQueue.then(()=>fetchFeed(route,payload))
 feedQueue=task.catch(()=>{})
 return task
}
async function fetchFeed(route,payload){
 const result=await api(route,route==='notifications'?{...payload,tag:feedTag}:payload)
 if(result.unchanged){lastRefresh=Date.now();syncState.textContent='';return}
 feedTag=result.tag||''
 if(result.posts)lastRefresh=Date.now()
 syncState.textContent=''
 const alertsChanged=JSON.stringify(schedule.alerts)!==JSON.stringify(result.agenda?.alerts)
 if(result.choices){calContacts=result.choices;contactsAt=Date.now()}
 receiveCalendar(result.agenda)
 if(alertsChanged||result.posts&&JSON.stringify(posts)!==JSON.stringify(result.posts)){
  if(result.posts)posts=result.posts
  renderFeed()
 }
}
async function refreshFeed(){
 if(!me||document.hidden||refreshing||Date.now()-lastRefresh<15000)return
 refreshing=true
 try{await updateFeed()}catch{syncState.textContent='Atualização indisponível. Nova tentativa automática.'}
 finally{refreshing=false}
}
let lastActivity=Date.now()
for(const event of ['pointerdown','keydown','scroll'])document.addEventListener(event,()=>{lastActivity=Date.now()},{passive:true})
setInterval(()=>{if(!me?.demo||Date.now()-lastActivity<180000)refreshFeed()},60000)
document.addEventListener('visibilitychange',()=>{refreshFeed();scheduleSlide()})
function downloadState(){let a=document.createElement('a');a.download='Central-JUCEPI-'+new Date().toISOString().slice(0,10)+'.json';a.href=URL.createObjectURL(new Blob([JSON.stringify(snapshot(),null,2)],{type:'application/json'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)}
function replaceAll(b,reset=false){check(b)
if(!confirm((reset?'Restaurar os padrões originais e apagar o histórico':'Importar '+b.rows.length+' atalhos, '+b.groups.length+' categorias e '+b.posts.length+' comunicados')+'? Isso substituirá o catálogo de todas as contas e seus favoritos e tema.'))return
applyState(b);if(reset){clicks=[]}editCat();editPost();setIcon();commit(reset?'Padrões restaurados.' :'Backup importado.',b.posts)}
upload.onchange=async()=>{let file=upload.files[0];if(!file)return;upload.value=''
try{replaceAll(JSON.parse(await file.text()))}catch{adminStatus.textContent='Backup inválido. Escolha um JSON exportado pela Central.'}}
const roleNames={admin:'Administrador',gestor:'Gestor',servidor:'Servidor'}
let peopleMode='',directoryData={users:[],sectors:[],log:[]},userPage=1,sectorKey=null,resetTarget=''
function initials(text){
 const parts=text.split(/[._\s-]+/).filter(Boolean)
 return (parts.length>1?parts[0][0]+parts.at(-1)[0]:text.slice(0,2)).toUpperCase()
}
function displayIdentity(){
 const p=me.profile
 userLabel.textContent=p.name
 roleLabel.textContent=roleNames[p.role]
 avatar.textContent=bigAvatar.textContent=initials(p.full_name||p.name)
 fullLabel.textContent=p.full_name||p.name
 loginLabel.textContent='@'+p.name+' · '+roleNames[p.role]
 profileInfo.innerHTML=[['Setor',p.department],['Cargo',p.job],['Tipo de acesso',roleNames[p.role]],['Cadastro',p.created&&dateLabel(p.created)],['Último acesso',p.last_login&&dateLabel(p.last_login)]].map(([label,value])=>'<div><dt>'+label+'</dt><dd>'+esc(value||'Não registrado')+'</dd></div>').join('')
 mgBtn.hidden=!['admin','gestor'].includes(p.role)||!me.systemIds
 peopleBtn.hidden=p.role!=='admin'
 teamBtn.hidden=p.role!=='gestor'
 tick()
}
function leavePeople(){
 management.hidden=true
 calendarPage.hidden=true
 peopleView.hidden=true
 passwordForm.reset()
 peopleMode=''
}
function metricCards(rows){
 return rows.map(([label,value])=>'<div class="metric"><small>'+label+'</small><b>'+value+'</b></div>').join('')
}
async function showPeople(mode){
 if(!me||mode==='directory'&&me.role!=='admin'||mode==='team'&&me.role!=='gestor')return
 closeDropdown()
 if(narrow.matches)fold(true)
 leavePeople()
 peopleMode=mode
 catalog.hidden=activity.hidden=inbox.hidden=true
 peopleView.hidden=false
 personal.hidden=directoryView.hidden=teamView.hidden=addUser.hidden=true
 peopleTitle.textContent={personal:'Meu Perfil',directory:'Gestão de usuários',team:'Meu setor'}[mode]
 peopleTitle.focus();window.scrollTo(0,0);insights()
 peopleStatus.textContent='Carregando…'
 try{
  if(mode==='personal'){
   const user=await api('my-profile')
   if(user.name!==me.name||user.role!==me.role)return location.reload()
   me.profile=user.profile;displayIdentity()
   personalName.value=me.profile.full_name
   personalMail.value=me.profile.email
   personalTheme.value=document.body.classList.contains('dark')?'dark':'light'
  }else if(mode==='directory'){
   await loadDirectory()
   editSector()
  }else{
   const team=await api('team')
   teamView.innerHTML='<h3>'+esc(team.department||'Sem setor')+'</h3><div class="metrics">'+metricCards([['Contas ativas',team.members.length],['Cargos distintos',new Set(team.members.map(p=>p.job).filter(Boolean)).size]])+'</div>'+
    team.members.map(p=>'<div class="item"><b>'+esc(p.display)+'</b> · '+esc(p.job||'Cargo não informado')+'</div>').join('')
  }
  if(mode!==peopleMode)return
  personal.hidden=mode!=='personal'
  directoryView.hidden=addUser.hidden=mode!=='directory'
  teamView.hidden=mode!=='team'
  peopleStatus.textContent=''
 }catch(e){peopleStatus.textContent=e.message}
}
function submitPeople(form,status,work){
 form.onsubmit=async e=>{
  e.preventDefault()
  const button=e.submitter||form.querySelector('.primary')
  button.disabled=true;status.textContent=''
  try{await work()}catch(error){status.textContent=error.message;status.scrollIntoView({block:'nearest'})}
  finally{button.disabled=false}
 }
}
submitPeople(personalForm,peopleStatus,async()=>{
 me.profile=await api('profile',{full_name:personalName.value,email:personalMail.value})
 displayIdentity()
 document.body.classList.toggle('dark',personalTheme.value==='dark')
 setIcon();save();await pending
 if(!stopped)peopleStatus.textContent='Perfil atualizado.'
})
submitPeople(passwordForm,peopleStatus,async()=>{
 if(nextSecret.value!==repeatSecret.value)throw Error('As senhas não coincidem.')
 await pending
 await api('password',{current:currentSecret.value,password:nextSecret.value})
 passwordForm.reset();alert('Senha alterada. Entre novamente.');location.reload()
})
async function loadDirectory(){
 directoryData=await api('directory')
 const {users,sectors,log}=directoryData
 const previous=departmentFilter.value
 const options=sectors.map(s=>'<option value="'+s.id+'">'+esc(s.label)+'</option>').join('')
 departmentFilter.innerHTML='<option value="">Todos</option><option value="0">Sem setor</option>'+options
 departmentFilter.value=previous
 accountSector.innerHTML='<option value="">Sem setor</option>'+options
 directoryStats.innerHTML=metricCards([['Contas',users.length],['Ativas',users.filter(u=>u.active).length],['Inativas',users.filter(u=>!u.active).length],['Setores',sectors.length]])
 sectorList.innerHTML=sectors.map(s=>'<div class="row item"><span>'+s.position+' · '+esc(s.label)+'</span><button data-action="editSectorById" data-index="'+s.id+'">Editar</button></div>').join('')
 auditLog.innerHTML=log.map(x=>'<div class="item"><small>'+dateLabel(x.at)+' · '+esc(x.actor)+'</small><br>'+esc(x.operation)+' · '+esc(x.target)+'</div>').join('')||'<p>Sem registros.</p>'
 renderPeople()
}
function renderPeople(){
 const term=norm(personSearch.value.trim())
 const list=directoryData.users.map((u,i)=>({...u,i})).filter(u=>norm(u.name+' '+u.full_name).includes(term)&&
 (!departmentFilter.value||Number(departmentFilter.value)===(u.sector||0))&&(!activeFilter.value||Number(activeFilter.value)===u.active))
 const pages=Math.max(1,Math.ceil(list.length/8))
 userPage=Math.min(pages,Math.max(1,userPage))
 personList.innerHTML=list.slice((userPage-1)*8,userPage*8).map(u=>
 '<div class="personRow"><div class="row"><b class="miniAvatar">'+esc(initials(u.full_name||u.name))+'</b><div><strong>'+esc(u.full_name||u.name)+'</strong><small>@'+esc(u.name)+'</small></div></div><div>'+roleNames[u.role]+'<small>'+esc(u.department||'Sem setor')+'</small></div><span class="state '+(u.active?'':'inactive')+'">'+(u.active?'Ativa':'Inativa')+'</span><div class="row"><button data-action="editPersonById" data-index="'+u.i+'">Editar</button>'+
 (u.name===me.name?'':'<button data-action="resetPersonById" data-index="'+u.i+'">Redefinir senha</button>')+'</div></div>').join('')||'<p>Nenhuma conta encontrada.</p>'
 pageLabel.textContent=list.length+' resultado(s) · Página '+userPage+' de '+pages
 prevUsers.disabled=userPage===1;nextUsers.disabled=userPage===pages
}
personSearch.oninput=departmentFilter.onchange=activeFilter.onchange=()=>{userPage=1;renderPeople()}
prevUsers.onclick=()=>{userPage--;renderPeople()}
nextUsers.onclick=()=>{userPage++;renderPeople()}
function editPerson(i){
 const p=directoryData.users[i]
 userError.textContent=''
 editUserTitle.textContent=p?'Editar conta':'Cadastrar servidor'
 accountName.value=p?.name||'';accountName.readOnly=!!p
 accountFull.value=p?.full_name||'';accountMail.value=p?.email||''
 accountJob.value=p?.job||'';accountSector.value=p?.sector||''
 accountRole.value=p?.role||'servidor'
 accountActive.value=String(p?.active??1);accountActive.disabled=!p
 initialSecret.required=!p;initialLabel.hidden=!!p
 userDialog.showModal()
}
userDialog.onclose=()=>userForm.reset()
resetDialog.onclose=()=>resetForm.reset()
submitPeople(userForm,userError,async()=>{
 const editing=accountName.readOnly
 const body={full_name:accountFull.value,email:accountMail.value,sector:Number(accountSector.value)||null,job:accountJob.value,role:accountRole.value}
 if(editing){
  body.target=accountName.value;body.active=accountActive.value==='1'
  const original=directoryData.users.find(p=>p.name===body.target)
  if((original.role!==body.role||!!original.active!==body.active)&&!confirm('Confirmar a alteração de acesso de '+body.target+'?'))return
 }else{body.name=accountName.value;body.password=initialSecret.value}
 const result=await api(editing?'edit-user':'register',body)
 userDialog.close()
 if(result.relogin)return location.reload()
 await loadDirectory()
 me.profile=directoryData.users.find(p=>p.name===me.name);displayIdentity()
 peopleStatus.textContent=editing?'Cadastro atualizado.':'Conta cadastrada.'
})
function resetPerson(i){
 resetTarget=directoryData.users[i].name
 resetTitle.textContent='Redefinir senha de '+resetTarget
 resetError.textContent='';resetDialog.showModal()
}
submitPeople(resetForm,resetError,async()=>{
 if(resetSecret.value!==resetRepeat.value)throw Error('As senhas não coincidem.')
 await api('reset-password',{target:resetTarget,password:resetSecret.value})
 resetDialog.close();await loadDirectory();peopleStatus.textContent='Senha redefinida. Sessões encerradas.'
})
function editSector(id){
 const s=directoryData.sectors.find(x=>x.id===id)
 sectorKey=id||null
 sectorName.value=s?.label||''
 sectorOrder.value=s?.position||directoryData.sectors.length+1
 sectorSave.textContent=s?'Salvar setor':'Cadastrar'
 sectorMsg.textContent=''
 if(s)sectorName.focus()
}
submitPeople(sectorForm,sectorMsg,async()=>{
 await api('sector',{id:sectorKey,label:sectorName.value,position:Number(sectorOrder.value)})
 await loadDirectory();editSector();sectorMsg.textContent='Setor salvo.'
})
// Agenda. Datas civis são chaves ISO no fuso do Piauí, sem depender do fuso do computador.
const calZone='America/Fortaleza'
const calFormatter=new Intl.DateTimeFormat('sv-SE',{timeZone:calZone,year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'})
const calLocal=seconds=>calFormatter.format(new Date(seconds*1000)).replace(' ','T')
const calDay=seconds=>calLocal(seconds).slice(0,10)
const calClock=seconds=>calLocal(seconds).slice(11,16)
const calNow=()=>calDay(Date.now()/1000)
const calDate=d=>new Date(d+'T12:00:00Z')
const calShift=(d,n)=>new Date(calDate(d).getTime()+n*86400000).toISOString().slice(0,10)
const calLabel=(day,options={day:'2-digit',month:'short'})=>calDate(day).toLocaleDateString('pt-BR',{...options,timeZone:calZone})
const calTones=['#0066CC','#8351C6','#00858B','#BD4D16','#B62249','#237749','#64748B']
let schedule={events:[],alerts:[],categories:[],sectors:[]},calContacts=[],calFocus=calNow(),calMode=0,editingEvent=null,periodEvents=[],lastCalDay=calNow()
const calScopeNames={personal:'Pessoal',sector:'Setor',institution:'Institucional'}
const calTone=e=>calTones[schedule.categories.indexOf(e.category)]
const calTag=e=>'<span class="calTag" style="--tone:'+calTone(e)+'">'+esc(e.category)+'</span>'
const calOptions=items=>items.map(x=>'<option value="'+esc(String(x[0]))+'">'+esc(x[1])+'</option>').join('')
function receiveCalendar(data){
 if(!data)return
 const changed=JSON.stringify(schedule)!==JSON.stringify(data)
 schedule=data
 if(changed){
  const category=calCategory.value,sector=calSector.value
  const options=calOptions(data.categories.map(c=>[c,c]))
  calCategory.innerHTML='<option value="">Todas</option>'+options
  calSector.innerHTML='<option value="">Todos</option><option value="personal">Pessoal</option>'+calOptions(data.sectors.map(s=>[s.id,s.label]))
  calCategory.value=category;calSector.value=sector
  calLegend.innerHTML=data.categories.map(category=>calTag({category})).join('')
  renderUpcoming()
  if(!calendarPage.hidden)renderCalendar()
 }
}
function calOverlaps(e,start,end){
 return calDay(e.start)<end&&calDay(e.finish-1)>=start
}
function calendarRows(list,empty='Nenhum compromisso neste período.'){
 return list.map(e=>{
  const day=calDay(e.start),end=calDay(e.finish)
  const delta=Math.round((calDate(day)-calDate(calNow()))/86400000)
  const remaining=e.finish<=Date.now()/1000?'Encerrado':e.start<=Date.now()/1000?'Em andamento':delta===0?'Hoje':delta===1?'Amanhã':'Em '+delta+' dias'
  return '<div class="calItem"><div class="calWhen"><time>'+calLabel(day)+' · '+calClock(e.start)+'</time><small>'+remaining+'</small></div><div><b>'+esc(e.title)+'</b>'+calTag(e)+'<small>'+esc(e.department||'Pessoal')+' · Até '+(day===end?'':calLabel(end)+' ')+calClock(e.finish)+(e.place?' · '+esc(e.place):'')+'</small></div><button data-action="calendarDetailsById" data-index="'+e.id+'">Ver detalhes</button></div>'
 }).join('')||'<p>'+empty+'</p>'
}
function renderUpcoming(){
 const day=calNow(),tomorrow=calShift(day,1)
 const todayEvents=schedule.events.filter(e=>calOverlaps(e,day,tomorrow))
 const later=schedule.events.filter(e=>calDay(e.start)>=tomorrow).slice(0,5)
 upcomingContent.innerHTML='<h3>Hoje · '+calLabel(day)+'</h3>'+calendarRows(todayEvents,'Nenhum compromisso hoje.')+
 (later.length?'<h3>Próximos dias</h3>'+calendarRows(later):'')
}
function calendarRange(){
 const first=calFocus.slice(0,7)+'-01'
 if(calMode===2)return [calFocus,calShift(calFocus,1)]
 if(calMode===1){
  const sun=calShift(calFocus,-calDate(calFocus).getUTCDay())
  return [sun,calShift(sun,7)]
 }
 return [first,calShift(first,32).slice(0,7)+'-01']
}
function calendarMove(direction){
 if(calMode===1||calMode===2)calFocus=calShift(calFocus,(calMode===1?7:1)*direction)
 else calFocus=calShift(calFocus.slice(0,7)+'-01',direction>0?32:-1).slice(0,7)+'-01'
 renderCalendar()
}
function calendarToday(){calFocus=calNow();renderCalendar()}
function calendarView(mode,day){
 calMode=mode
 if(day)calFocus=day
 renderCalendar()
}
function renderCalendar(){
 const [start,end]=calendarRange(),today=calNow(),term=norm(calSearch.value.trim())
 const matches=schedule.events.filter(e=>(!calCategory.value||e.category===calCategory.value)&&
 (!calSector.value||calSector.value===String(e.sector||'personal'))&&
 norm([e.title,e.description,e.place,e.department,e.guests,e.notes,...e.participants].join(' ')).includes(term))
 periodEvents=matches.filter(e=>calOverlaps(e,start,end))
 calPeriod.textContent=calMode===2?calLabel(start,{dateStyle:'full'}):calMode===1?calLabel(start)+' – '+calLabel(calShift(end,-1),{dateStyle:'medium'}):calLabel(start,{month:'long',year:'numeric'})
 Array.from(calViews.children).forEach((b,i)=>b.setAttribute('aria-pressed',String(i===calMode)))
 calPrint.innerHTML='<p>JUCEPI · Horário de Fortaleza</p>'+calendarRows(periodEvents)
 if(calMode>=2){
  calGrid.innerHTML=(calMode===2&&start===today?'<b class="todayTag">Hoje</b>':'')+calendarRows(periodEvents)
  return
 }
 const first=calShift(start,-calDate(start).getUTCDay())
 const cells=calMode===1?7:Math.ceil((calDate(end)-calDate(first))/604800000)*7
 let html='<div class="calTable '+(calMode===1?'week':'')+'">'+['Dom','Seg','Ter','Qua','Qui','Sex','Sáb'].map(d=>'<div class="dow">'+d+'</div>').join('')
 for(let i=0;i<cells;i++){
  const d=calShift(first,i),outside=d<start||d>=end
  const list=outside?[]:periodEvents.filter(e=>calOverlaps(e,d,calShift(d,1)))
  html+='<div class="'+(outside?'outside ':'')+(d===today?'today':'')+'"><button class="calDate" '+(d===today?'aria-current="date"':'')+' aria-label="'+calLabel(d,{dateStyle:'full'})+' · '+list.length+' eventos" data-day="'+d+'">'+Number(d.slice(-2))+'</button>'
  for(const e of list){
   const title=(d===calDay(e.start)?calClock(e.start):'Continua')+' · '+e.title
   html+='<button class="calEntry" style="--tone:'+calTone(e)+'" title="'+esc(title)+'" aria-label="'+esc(title+' · '+e.category)+'" data-action="calendarDetailsById" data-index="'+e.id+'">'+esc(title)+'<span>'+esc(e.category)+'</span></button>'
  }
  html+='</div>'
 }
 calGrid.innerHTML=html+'</div>'+(calMode===1||matchMedia('(max-width:720px)').matches?calendarRows(periodEvents):'')
}
calGrid.onclick=e=>{if(e.target.dataset.day)calendarView(2,e.target.dataset.day)}
calSearch.oninput=calCategory.onchange=calSector.onchange=renderCalendar
async function showCalendar(){
 leavePeople();closeDropdown()
 if(narrow.matches)fold(true)
 catalog.hidden=activity.hidden=inbox.hidden=true
 calendarPage.hidden=false;calendarTitle.focus();window.scrollTo(0,0)
 insights();renderCalendar()
 calStatus.textContent='Atualizando agenda…'
 try{
  await updateFeed('agenda')
  calStatus.textContent=''
 }catch(error){calStatus.textContent=error.message}
}
function calendarDetails(key){
 const e=schedule.events.find(x=>x.id===key)
 if(!e)return
 eventTitle.textContent=e.title;eventError.textContent=''
 const info=[['Início',dateLabel(e.start)],['Fim',dateLabel(e.finish)],['Visibilidade',calScopeNames[e.scope]],['Setor',e.department],['Local',e.place],['Descrição',e.description],['Participantes',[...e.participants,e.guests].filter(Boolean).join(', ')],['Observações',e.notes],['Lembretes',e.reminders.map(m=>m===1440?'24 h':m===60?'1 h':'15 min').join(', ')]]
 eventBody.innerHTML=calTag(e)+' · Prioridade '+levels[e.priority]+info.filter(x=>x[1]).map(([k,v])=>'<p><b>'+k+'</b><br>'+esc(v)+'</p>').join('')+
 (valid(e.link)?'<a target="_blank" rel="noopener noreferrer" href="'+esc(valid(e.link))+'">Abrir reunião ↗</a>':'')
 eventChange.hidden=eventDelete.hidden=!e.editable
 eventChange.onclick=()=>{eventDetail.close();calendarEdit(e)}
 eventIcs.onclick=()=>calendarExport([e])
 eventDelete.onclick=async()=>{
  if(!confirm('Excluir “'+e.title+'” e seus lembretes?'))return
  try{await updateFeed('event-delete',{id:e.id,version:e.version});eventDetail.close();calStatus.textContent='Evento excluído.'}
  catch(error){eventError.textContent=error.message}
 }
 eventDetail.showModal()
}
function calendarAudience(selected=[]){
 const personal=evScope.value==='personal'
 evSectorLabel.hidden=evAudience.hidden=personal
 evSector.required=!personal
 evSector.disabled=me.role==='gestor'
 evAccess.textContent=evScope.value==='institution'?'Visível para todas as contas. A seleção identifica os participantes.':'Sem seleção, todo o setor recebe o evento. Com seleção, somente os participantes, gestores do setor e administradores têm acesso.'
 const people=calContacts.filter(p=>evScope.value==='institution'||p.sector===Number(evSector.value))
 evUsers.innerHTML=personal?'':people.map(p=>'<label><input type="checkbox" value="'+esc(p.name)+'" '+(selected.includes(p.name)?'checked':'')+'>'+esc(p.full_name||p.name)+' · @'+esc(p.name)+'</label>').join('')
}
evScope.onchange=evSector.onchange=()=>calendarAudience()
async function calendarEdit(e=null){
 if(Date.now()-contactsAt>15000){
  try{await updateFeed('agenda')}catch(err){alert(err.message);return}
 }
 if(e&&!schedule.events.some(x=>x.id===e.id&&x.version===e.version&&x.editable)){alert('Evento alterado. Consulte a agenda novamente.');return}
 editingEvent=e;calForm.reset();evError.textContent=''
 calEditTitle.textContent=e?'Editar evento':'Novo evento'
 const scopes=['personal']
 if(me.role!=='servidor')scopes.push('sector')
 if(me.role==='admin')scopes.push('institution')
 evScope.innerHTML=calOptions(scopes.map(k=>[k,calScopeNames[k]]))
 evScope.value=e?.scope||'personal';evScope.disabled=!!e
 evSector.innerHTML='<option value="">Selecione</option>'+calOptions(schedule.sectors.map(s=>[s.id,s.label]))
 evSector.value=e?.sector||schedule.sector||''
 evCategory.innerHTML=calOptions(schedule.categories.map(c=>[c,c]))
 evCategory.value=e?.category||schedule.categories[0]
 evPriority.value=e?.priority||1
 evTitle.value=e?.title||'';evDescription.value=e?.description||''
 evPlace.value=e?.place||'';evLink.value=e?.link||''
 evGuests.value=e?.guests||'';evNotes.value=e?.notes||''
 evStart.value=e?calLocal(e.start):calFocus+'T09:00'
 evFinish.value=e?calLocal(e.finish):calFocus+'T10:00'
 for(const box of evReminders.querySelectorAll('input'))box.checked=!!e?.reminders.includes(Number(box.value))
 calendarAudience(e?.participants)
 calendarDialog.showModal()
}
calForm.onsubmit=async event=>{
 event.preventDefault()
 const e=editingEvent
 const selected=el=>Array.from(el.querySelectorAll('input:checked'),n=>n.value)
 const data={title:evTitle.value.trim(),description:evDescription.value,scope:evScope.value,sector:Number(evSector.value)||null,
 start:evStart.value,finish:evFinish.value,place:evPlace.value,link:evLink.value.trim(),category:evCategory.value,
 guests:evGuests.value,priority:Number(evPriority.value),notes:evNotes.value,participants:selected(evUsers),reminders:selected(evReminders).map(Number)}
 if(!data.title||data.finish<=data.start){evError.textContent='Informe o título e um fim posterior ao início.';return}
 if(data.link&&!valid(data.link)){evError.textContent='Informe um link HTTP ou HTTPS válido.';return}
 if(e?.participants.length&&data.scope==='sector'&&!data.participants.length&&!confirm('Sem participantes selecionados, o evento será visível para todo o setor. Continuar?'))return
 evSubmit.disabled=true
 try{
  await updateFeed(e?'event-update':'event-create',{id:e?.id,version:e?.version,event:data})
  calendarDialog.close();calFocus=data.start.slice(0,10)
  calSearch.value=calCategory.value=calSector.value=''
  renderCalendar();calStatus.textContent='Evento salvo.'
 }catch(error){evError.textContent=error.message}
 finally{evSubmit.disabled=false}
}
setInterval(()=>{
 const day=calNow()
 if(day!==lastCalDay){
  if(calFocus===lastCalDay)calFocus=day
  lastCalDay=day
  if(!calendarPage.hidden)renderCalendar()
 }
 if(me&&!document.hidden)renderUpcoming()
},60000)
function calendarICS(list){
 const stamp=sec=>new Date(sec*1000).toISOString().replace(/[-:]/g,'').replace(/\.\d+Z$/,'Z')
 const text=s=>s.replace(/\\/g,'\\\\').replace(/\r\n?|\n/g,'\\n').replace(/[;,]/g,'\\$&')
 const lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//JUCEPI//Central Agenda//PT-BR','CALSCALE:GREGORIAN','X-WR-TIMEZONE:America/Fortaleza']
 for(const e of list){
  lines.push('BEGIN:VEVENT','UID:central-'+e.id+'@jucepi.local','SEQUENCE:'+e.version,'DTSTAMP:'+stamp(e.modified),
   'DTSTART:'+stamp(e.start),'DTEND:'+stamp(e.finish),'SUMMARY:'+text(e.title),'LOCATION:'+text(e.place),
   'DESCRIPTION:'+text([e.description,e.department,e.notes,e.guests,...e.participants].filter(Boolean).join('\n')),
   'CLASS:'+(e.scope==='personal'?'PRIVATE':'CONFIDENTIAL'),'CATEGORIES:'+text(e.category),'PRIORITY:'+[0,5,3,1][e.priority])
  if(valid(e.link))lines.push('URL:'+valid(e.link))
  for(const m of e.reminders)lines.push('BEGIN:VALARM','ACTION:DISPLAY','TRIGGER:-PT'+m+'M','DESCRIPTION:'+text(e.title),'END:VALARM')
  lines.push('END:VEVENT')
 }
 lines.push('END:VCALENDAR')
 const encoder=new TextEncoder()
 return lines.map(line=>{
  let folded='',length=0
  for(const ch of line){
   const bytes=encoder.encode(ch).length
   if(length+bytes>75){folded+='\r\n ';length=1}
   folded+=ch;length+=bytes
  }
  return folded
 }).join('\r\n')+'\r\n'
}
function calendarExport(list=periodEvents){
 if(!list.length){calStatus.textContent='Não há eventos para exportar neste período.';return}
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([calendarICS(list)],{type:'text/calendar;charset=utf-8'}))
 a.download='Agenda-JUCEPI-'+calFocus+'.ics';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
}
// Administração de cópias completas. Não há upload de arquivos SQLite.
let selectedBackup='',backupBusy=false
async function refreshBackups(route='backup-list',body={}){
 if(backupBusy||me?.role!=='admin')return
 backupBusy=true
 bkStatus.textContent='Aguarde…'
 backupBox.setAttribute('aria-busy','true')
 try{
  await pending
  const result=await api(route,body)
  bkHours.value=String(result.hours)
  bkInfo.textContent='Pasta local · '+result.directory+
   (result.last?' · Última cópia automática em '+dateLabel(result.last):'')+
   (result.error?' · Falha em '+dateLabel(result.error)+'. Verifique espaço e permissões.':'')
  const kinds={manual:'Manual',automatico:'Automático','pre-restauro':'Antes de restaurar'}
  bkList.replaceChildren()
  for(const item of result.files){
   const row=document.createElement('div')
   row.className='row item'
   const info=document.createElement('span')
   info.textContent=kinds[item.kind]+' · '+dateLabel(item.at)+' · '+Math.ceil(item.size/1024)+' KB\n'+item.file
   const verify=document.createElement('button'),restore=document.createElement('button')
   verify.textContent='Validar'
   verify.onclick=()=>refreshBackups('backup-verify',{file:item.file})
   restore.textContent='Restaurar'
   restore.onclick=()=>{
    if(backupBusy)return
    selectedBackup=item.file
    bkSelected.textContent=item.file
    bkErr.textContent=''
    bkRestore.showModal()
   }
   row.append(info,verify,restore);bkList.append(row)
  }
  if(!result.files.length)bkList.textContent='Nenhuma cópia completa desta versão.'
  bkStatus.textContent=({'backup-create':'Cópia criada e verificada.','backup-config':'Rotina salva.','backup-verify':'Integridade confirmada · '+body.file})[route]||''
 }catch(error){bkStatus.textContent=error.message}
 finally{backupBusy=false;backupBox.removeAttribute('aria-busy')}
}
bkReload.onclick=()=>refreshBackups()
bkMake.onclick=()=>refreshBackups('backup-create')
bkSchedule.onsubmit=e=>{e.preventDefault();refreshBackups('backup-config',{hours:Number(bkHours.value)})}
bkCancel.onclick=()=>bkRestore.close()
bkRestore.onclose=()=>bkConfirm.reset()
bkRestore.oncancel=e=>{if(backupBusy)e.preventDefault()}
bkConfirm.onsubmit=async e=>{
 e.preventDefault()
 if(backupBusy)return
 backupBusy=true;bkCancel.disabled=true;e.submitter.disabled=true
 bkErr.textContent='Verificando a cópia e preparando a restauração…'
 try{
  await pending;await feedQueue
  const result=await api('backup-restore',{file:selectedBackup,password:bkPassword.value,confirm:bkWord.value})
  bkConfirm.reset()
  alert('Restauração concluída. Cópia anterior: '+result.rescue+'. Entre novamente.')
  location.reload()
 }catch(error){bkErr.textContent=error.message;bkPassword.value=''}
 finally{backupBusy=false;bkCancel.disabled=false;e.submitter.disabled=false}
}
// A lista é fechada. Atributos HTML nunca são interpretados como código.
const actionsUI=Object.freeze({
 markRead: n=>{markRead()},
 showInbox: n=>{showInbox()},
 exitShow: n=>{exitShow()},
 logout: n=>{logout()},
 go0: n=>{go(0)},
 systems: n=>{systems()},
 gocatslength1: n=>{go(cats.length-1)},
 showLog: n=>{showLog()},
 showCalendar: n=>{showCalendar()},
 showPeoplepersonal: n=>{showPeople('personal')},
 showPeopleteam: n=>{showPeople('team')},
 showPeopledirectory: n=>{showPeople('directory')},
 mgOpen: n=>{mgOpen()},
 openAdmin: n=>{openAdmin()},
 present: n=>{present()},
 mgRun: n=>{mgRun()},
 mgExecutive: n=>{mgExecutive()},
 mgExportcsv: n=>{mgExport('csv')},
 mgExportxlsx: n=>{mgExport('xlsx')},
 mgExportpdf: n=>{mgExport('pdf')},
 windowprint: n=>{window.print()},
 calendarExport: n=>{calendarExport()},
 calendarEdit: n=>{calendarEdit()},
 previousPeriod: n=>{calendarMove(-1)},
 calendarToday: n=>{calendarToday()},
 calendarMove1: n=>{calendarMove(1)},
 calendarView0: n=>{calendarView(0)},
 calendarView1: n=>{calendarView(1)},
 calendarView2: n=>{calendarView(2)},
 calendarView3: n=>{calendarView(3)},
 showInboxkindFiltervalueEventorenderInbox: n=>{showInbox();kindFilter.value='Evento';renderInbox()},
 editPerson: n=>{editPerson()},
 editSector: n=>{editSector()},
 openMessagefeaturedslideid: n=>{openMessage(featured[slide].id)},
 previousSlide: n=>{moveSlide(slide-1)},
 moveSlideslide1: n=>{moveSlide(slide+1)},
 editor: n=>{editor()},
 clearLog: n=>{clearLog()},
 calendarDialogclose: n=>{calendarDialog.close()},
 eventDetailclose: n=>{eventDetail.close()},
 userDialogclose: n=>{userDialog.close()},
 resetDialogclose: n=>{resetDialog.close()},
 messageDialogclose: n=>{messageDialog.close()},
 askDelete: n=>{askDelete()},
 modalclose: n=>{modal.close()},
 confirmBoxclose: n=>{confirmBox.close()},
 erase: n=>{erase()},
 adminclose: n=>{admin.close()},
 admincloseshowPeopledirectory: n=>{admin.close();showPeople('directory')},
 editCat: n=>{editCat()},
 editPost: n=>{editPost()},
 downloadState: n=>{downloadState()},
 uploadclick: n=>{upload.click()},
 replaceAlldefaultStatetrue: n=>{replaceAll(defaultState,true)},
 drawIconsById: n=>{drawIcons(n);icons.children[n].focus()},
 chooseById: n=>{choose(n)},
 starById: n=>{star(n)},
 trackById: n=>{track(n)},
 editorById: n=>{editor(n)},
 choose0: n=>{choose(0)},
 editCategory: n=>{editCat(n)},
 dropCategory: n=>{dropCat(n)},
 editPostById: n=>{editPost(n)},
 dropPostById: n=>{dropPost(n)},
 openMessageById: n=>{openMessage(n)},
 markReadById: n=>{markRead(n)},
 moveSlideById: n=>{moveSlide(n)},
 editSectorById: n=>{editSector(n)},
 editPersonById: n=>{editPerson(n)},
 resetPersonById: n=>{resetPerson(n)},
 calendarDetailsById: n=>{calendarDetails(n)},
 mgExportById: n=>{mgExport('png',n)}
})

document.addEventListener('click',event=>{
 const control=event.target.closest('[data-action]')
 if(!control||control.disabled)return
 const key=control.dataset.action
 if(Object.hasOwn(actionsUI,key))actionsUI[key](Number(control.dataset.index))
})
document.addEventListener('auxclick',event=>{
 const link=event.target.closest('a[data-middle]')
 if(link&&event.button===1)track(Number(link.dataset.index))
})

q.oninput=renderGrid;boot()
