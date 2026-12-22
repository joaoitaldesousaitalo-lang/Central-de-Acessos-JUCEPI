// Painel gerencial local. Só recebe resultados agregados pelo servidor.
let mgReport=null,mgRequest=0,mgCharts=[],mgSummary=[],mgLabels='',mgStamp=''
const mgPalette=['#0066CC','#00A2AD','#8057BC','#D68D00','#C34270','#477837','#446AA8','#985230']
const mgNum=n=>n.toLocaleString('pt-BR',{maximumFractionDigits:2})
const mgDate=d=>d.split('-').reverse().join('/')
const mgHeaders=['Posição','Sistema','Categoria','Cliques','Participação','Último clique','Variação']
function mgRankData(r){
 return r.ranking.map((x,i)=>[i+1,x.label+(x.active?'':' (removido)'),x.category,x.count,mgNum(x.percent)+'%',dateLabel(x.last),
 x.previous===null?'Sem base':x.previous===0?'Novo':(x.change>0?'+':'')+mgNum(x.change)+'%'])
}
function mgOpen(){
 leavePeople();closeDropdown()
 if(narrow.matches)fold(true)
 catalog.hidden=activity.hidden=inbox.hidden=true
 management.hidden=false;mgTitle.focus();window.scrollTo(0,0);insights()
 mgRun()
}
function mgSelect(el,values,first){
 const selected=el.value
 el.innerHTML=(first?'<option value="">'+first+'</option>':'')+calOptions(values)
 if(values.some(([v])=>String(v)===selected))el.value=selected
}
async function mgRun(){
 const serial=++mgRequest,custom=mgPeriod.value==='custom'
 mgFrom.parentElement.hidden=mgTo.parentElement.hidden=!custom
 mgFrom.max=mgTo.max=calNow()
 if(!mgTo.value)mgTo.value=calNow()
 if(!mgFrom.value)mgFrom.value=calShift(calNow(),-29)
 mgStatus.textContent='Atualizando indicadores…'
 mgResult.hidden=true
 try{
  await pending
  const r=await api('indicators',{period:mgPeriod.value,from:mgFrom.value,to:mgTo.value,
    system:mgSystem.value,sector:mgSector.value===''?null:Number(mgSector.value),category:mgCategory.value})
  if(serial!==mgRequest)return
  mgSelect(mgSector,r.sectors,me.role==='admin'?'Todos os setores':'')
  mgSector.disabled=me.role==='gestor'
  mgSelect(mgCategory,[...new Set(r.systems.map(x=>x[2]))].sort().map(x=>[x,x]),'Todas as categorias')
  mgSelect(mgSystem,r.systems.filter(x=>!mgCategory.value||mgCategory.value===x[2]).map(([k,label,c,live])=>[k,label+(live?'':' (removido)')]),'Todos os sistemas')
  mgReport=r
  mgLabels=mgDate(r.start)+' a '+mgDate(r.end)+' · '+[mgSector,mgSystem,mgCategory].map(el=>el.selectedOptions[0].textContent).join(' · ')
  mgStamp='Gerado em '+dateLabel(r.generated)+' · Fortaleza'
  mgStatus.textContent=''
  mgResult.hidden=false
  mgRender(r)
 }catch(e){if(serial===mgRequest)mgStatus.textContent='Não foi possível atualizar. '+e.message}
}
document.addEventListener('DOMContentLoaded',()=>{
 for(const el of [mgPeriod,mgFrom,mgTo,mgSector,mgSystem,mgCategory])el.onchange=()=>{
  if(el===mgCategory||el===mgSector)mgSystem.value=''
  mgRun()
 }
})
function mgRender(r){
 mgContext.textContent=mgLabels+' · '+mgStamp
 mgSummary=[['Cliques no período',r.clicks],['Sistema mais utilizado',r.ranking[0]?.label||'Sem cliques'],['Sistemas cadastrados',r.totalSystems],
 ['Hoje',r.rolling[0]],['Últimos 7 dias',r.rolling[1]],['Últimos 30 dias',r.rolling[2]],['Eventos no período',r.events],
 ['Usuários cadastrados',r.users],['Contas ativas',r.active],['Contas desativadas',r.disabled],['Comunicados publicados',r.announcements]]
 mgCards.innerHTML=mgSummary.map(([k,v])=>'<div class="mgTile"><small>'+k+'</small><b>'+esc(typeof v==='number'?mgNum(v):v)+'</b></div>').join('')
 mgNote.textContent='Coleta desde '+dateLabel(r.since)+'. Cliques não confirmam a abertura do destino. As janelas de 1, 7 e 30 dias terminam hoje. Contas e catálogo refletem o cadastro atual. Comunicados são gerais. Eventos excluem compromissos pessoais.'
 mgComparison.textContent='Comparação com '+mgDate(r.previousStart)+' a '+mgDate(calShift(r.start,-1))+'. Sem base indica cobertura insuficiente. Novo indica zero cliques no período anterior.'
 mgRows.innerHTML=mgRankData(r).map(row=>'<tr>'+row.map(x=>'<td>'+esc(String(x))+'</td>').join('')+'</tr>').join('')||'<tr><td colspan="7">Ainda não há cliques para esta seleção.</td></tr>'
 mgCharts=[
  ['10 sistemas mais utilizados','bar',r.ranking.slice(0,10).map(x=>[x.label,x.count])],
  ['Evolução diária dos cliques','line',r.daily.map(([day,n])=>[mgDate(day),n])],
  ['Cliques por setor','bar',r.units],
  ['Sistemas por categoria','ring',r.categories],
  ['Cliques por horário','column',r.hours],
  ['Comparativo mensal','column',r.monthly.map(([m,n])=>[m.slice(5)+'/'+m.slice(0,4),n])]
 ]
 mgPlots.innerHTML=mgCharts.map(([title,type,values],i)=>{
  const box='<div class="mgBox"><div class="row"><h3>'+title+'</h3>'
  if(!values.length)return box+'</div><p class="mgEmpty">Nenhum dado nesta seleção.<br>Experimente outro período ou filtro.</p></div>'
  return box+'<button aria-label="Exportar '+title+' em PNG" data-action="mgExportById" data-index="'+i+'">PNG</button></div><figure>'+mgSvg(i,false)+'<figcaption>Explore o gráfico para ver os valores.</figcaption></figure><details data-chart="'+i+'"><summary>Dados do gráfico</summary><div class="mgScroll"></div></details></div>'
 }).join('')
 for(const details of mgPlots.querySelectorAll('details[data-chart]')){
  details.ontoggle=()=>{
   if(!details.open||details.querySelector('table'))return
   const values=mgCharts[Number(details.dataset.chart)][2]
   details.querySelector('.mgScroll').innerHTML='<table>'+values.map(([label,n])=>'<tr><td>'+esc(label)+'</td><td>'+mgNum(n)+'</td></tr>').join('')+'</table>'
  }
 }
}
function mgSvg(i,light){
 const [title,type,rows]=mgCharts[i]
 const dark=!light&&document.body.classList.contains('dark')
 const ink=dark?'#EAF3FF':'#102A43',blue=dark?'#82C6FF':'#0056A6',line=dark?'#35526F':'#D6E3F3'
 const max=rows.reduce((m,[,n])=>Math.max(m,n),1),width=560
 let height=285,parts=''
 const text=(x,y,s,anchor='start',size=14)=>'<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+ink+'" text-anchor="'+anchor+'">'+esc(String(s))+'</text>'
 const clip=(s,n)=>s.length>n?s.slice(0,n-1)+'…':s
 const point=(j,body)=>{
  const label=esc(rows[j][0]+' · '+mgNum(rows[j][1]))
  return '<g data-point="'+j+'" tabindex="0" role="img" aria-label="'+label+'"><title>'+label+'</title>'+body+'</g>'
 }
 if(type==='bar'){
  height=Math.max(240,rows.length*31+12)
  const step=Math.min(52,height/rows.length)
  rows.forEach(([name,n],j)=>{
   const y=step*(j+.5)
   parts+=point(j,text(0,y+5,clip(name,24))+'<rect x="198" y="'+(y-9)+'" width="298" height="18" rx="5" fill="'+line+'"/><rect x="198" y="'+(y-9)+'" width="'+(298*n/max)+'" height="18" rx="5" fill="'+blue+'"/>'+text(555,y+5,mgNum(n),'end'))
  })
 }else if(type==='ring'){
  const total=rows.reduce((sum,x)=>sum+x[1],0)
  let offset=0
  height=Math.max(255,rows.length*27+15)
  rows.forEach(([label,n],j)=>{
   const color=mgPalette[j%mgPalette.length],portion=n/total*100,y=24+j*27
   parts+=point(j,'<circle cx="125" cy="125" r="90" transform="rotate(-90 125 125)" fill="none" stroke="'+color+'" stroke-width="38" pathLength="100" stroke-dasharray="'+portion+' '+(100-portion)+'" stroke-dashoffset="'+(-offset)+'"/><circle cx="263" cy="'+(y-5)+'" r="6" fill="'+color+'"/>'+text(277,y,clip(label,26))+text(555,y,n,'end'))
   offset+=portion
  })
  parts+=text(125,127,mgNum(total),'middle',32)+text(125,151,'Sistemas','middle')
 }else{
  const top=Math.max(4,Math.ceil(max/4)*4),step=484/rows.length
  for(let k=0;k<=4;k++){
   const y=235-k*52
   parts+='<path d="M55 '+y+'H539" stroke="'+line+'"/>'+text(49,y+4,mgNum(top*k/4),'end',12)
  }
  const coords=rows.map(([,n],j)=>[55+step*(j+.5),235-208*n/top])
  if(type==='line')parts+='<polyline points="'+coords.map(p=>p.join(',')).join(' ')+'" stroke="'+blue+'" stroke-width="3" fill="none"/>'
  coords.forEach(([x,y],j)=>{
   const w=Math.min(50,step*.66)
   let shape=type==='line'?'<circle cx="'+x+'" cy="'+y+'" r="'+(step<6?2:4)+'" fill="'+blue+'"/>':'<rect x="'+(x-w/2)+'" y="'+y+'" width="'+w+'" height="'+(235-y)+'" rx="3" fill="'+blue+'"/>'
   shape+='<rect x="'+(x-step/2)+'" y="20" height="216" width="'+step+'" fill="transparent"/>'
   if(j%Math.ceil(rows.length/6)===0)shape+=text(x,258,type==='line'?rows[j][0].slice(0,5):rows[j][0],'middle',13)
   parts+=point(j,shape)
  })
 }
 return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 '+height+'" width="560" height="'+height+'" font-family="Segoe UI,Arial,sans-serif" role="group" aria-label="'+esc(title)+'">'+parts+'</svg>'
}
function mgInspect(e){
 const p=e.target.closest('[data-point]')
 if(p)p.closest('figure').querySelector('figcaption').textContent=p.getAttribute('aria-label')
}
document.addEventListener('pointerover',mgInspect)
document.addEventListener('focusin',mgInspect)
function mgExit(){
 management.classList.remove('executive')
 mgPresent.textContent='Apresentar'
 if(mgStatus.textContent.startsWith('Modo executivo'))mgStatus.textContent=''
}
async function mgExecutive(){
 if(management.classList.contains('executive')){
  mgExit()
  if(document.fullscreenElement===management)await document.exitFullscreen()
  return
 }
 management.classList.add('executive')
 mgPresent.textContent='Sair da apresentação'
 management.scrollTop=0
 try{await management.requestFullscreen()}catch{mgStatus.textContent='Modo executivo ativo. Use F11 para tela cheia.'}
}
document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement)mgExit()})
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&management.classList.contains('executive'))mgExit()})

const mgBytes=str=>new TextEncoder().encode(str)
function mgTables(){
 const meta=[['JUCEPI · Indicadores Gerenciais'],[mgLabels],[mgStamp],[mgNote.textContent]]
 return [['Resumo',[...meta,...mgSummary]],['Ranking',[...meta,[mgComparison.textContent],mgHeaders,...mgRankData(mgReport)]],
 ...mgCharts.map(([title,,rows],i)=>['Gráfico '+(i+1),[...meta,[title],...rows]])]
}
function mgCSV(){
 const cell=value=>{
  let s=String(value)
  if(typeof value==='string'&&/^[\s]*[=+\-@]/.test(s))s="'"+s
  return '"'+s.replaceAll('"','""')+'"'
 }
 return '\uFEFF'+mgTables().map(([name,rows])=>[name,...rows.map(row=>row.map(cell).join(';'))].join('\r\n')).join('\r\n\r\n')
}
// Pacote OOXML em ZIP sem compressão. Células de texto nunca são fórmulas.
function mgZip(files){
 const chunks=[],central=[]
 let offset=0,length=0
 const u16=n=>new Uint8Array([n&255,(n>>>8)&255])
 const u32=n=>new Uint8Array([n&255,(n>>>8)&255,(n>>>16)&255,n>>>24])
 for(const [path,text] of Object.entries(files)){
  const name=mgBytes(path),body=mgBytes(text)
  let crc=-1
  for(const byte of body){
   crc^=byte
   for(let j=0;j<8;j++)crc=(crc>>>1)^((crc&1)?0xedb88320:0)
  }
  const fields=[u16(20),u16(0),u16(0),u16(0),u16(33),u32(~crc),u32(body.length),u32(body.length),u16(name.length),u16(0)]
  chunks.push(u32(0x04034b50),...fields,name,body)
  central.push(u32(0x02014b50),u16(20),...fields,u16(0),u16(0),u16(0),u32(0),u32(offset),name)
  offset+=30+name.length+body.length
  length+=46+name.length
 }
 const count=Object.keys(files).length
 return new Blob([...chunks,...central,u32(0x06054b50),u16(0),u16(0),u16(count),u16(count),u32(length),u32(offset),u16(0)],{type:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'})
}
function mgWorkbook(){
 const sheets=mgTables()
 const ns='http://schemas.openxmlformats.org/',r=ns+'officeDocument/2006/relationships',main=ns+'spreadsheetml/2006/main'
 const rels=body=>'<Relationships xmlns="'+ns+'package/2006/relationships">'+body+'</Relationships>'
 const files={
 '[Content_Types].xml':'<Types xmlns="'+ns+'package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'+sheets.map((_,i)=>'<Override PartName="/xl/worksheets/sheet'+(i+1)+'.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>').join('')+'</Types>',
 '_rels/.rels':rels('<Relationship Id="rId1" Type="'+r+'/officeDocument" Target="xl/workbook.xml"/>'),
 'xl/workbook.xml':'<workbook xmlns="'+main+'" xmlns:r="'+r+'"><sheets>'+sheets.map(([name],i)=>'<sheet name="'+name+'" sheetId="'+(i+1)+'" r:id="rId'+(i+1)+'"/>').join('')+'</sheets></workbook>',
 'xl/_rels/workbook.xml.rels':rels(sheets.map((_,i)=>'<Relationship Id="rId'+(i+1)+'" Type="'+r+'/worksheet" Target="worksheets/sheet'+(i+1)+'.xml"/>').join(''))
 }
 sheets.forEach(([,rows],i)=>{
  files['xl/worksheets/sheet'+(i+1)+'.xml']='<worksheet xmlns="'+main+'"><cols><col min="1" max="1" width="'+(i===1?12:36)+'" customWidth="1"/><col min="2" max="2" width="48" customWidth="1"/><col min="3" max="7" width="24" customWidth="1"/></cols><sheetData>'+rows.map((row,j)=>'<row r="'+(j+1)+'">'+row.map((x,k)=>{
   const ref=String.fromCharCode(65+k)+(j+1)
   return '<c r="'+ref+'" '+(typeof x==='number'?'t="n"><v>'+x+'</v>':'t="inlineStr"><is><t>'+esc(String(x).replace(/[\x00-\x08\x0b\x0c\x0e-\x1f]/g,''))+'</t></is>')+'</c>'
  }).join('')+'</row>').join('')+'</sheetData></worksheet>'
 })
 return mgZip(files)
}
function mgCanvas(w,h){
 const c=document.createElement('canvas')
 c.width=w*2;c.height=h*2
 const ctx=c.getContext('2d')
 ctx.scale(2,2);ctx.fillStyle='#fff';ctx.fillRect(0,0,w,h)
 return ctx
}
function mgText(ctx,s,x,y,width,size=14,color='#102A43',bold=false){
 ctx.fillStyle=color;ctx.font=(bold?'bold ':'')+size+'px Segoe UI, Arial'
 ctx.fillText(String(s),x,y,width)
}
async function mgGraphic(i){
 const svg=mgSvg(i,true)
 const url=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml;charset=utf-8'}))
 try{
  const img=new Image();img.src=url;await img.decode()
  const c=mgCanvas(620,img.height+124)
  mgText(c,'JUCEPI   /   '+mgCharts[i][0],30,32,560,19,'#003B73',true)
  mgText(c,mgLabels,30,57,560,13)
  c.drawImage(img,30,76)
  mgText(c,mgStamp,30,img.height+108,560,12,'#526B89')
  return c.canvas
 }finally{URL.revokeObjectURL(url)}
}
// Cada página é renderizada localmente em alta resolução, incluindo os gráficos.
function mgPdfFile(pages){
 const parts=[],offsets=[0];let size=0
 function add(x){const bytes=typeof x==='string'?mgBytes(x):x;parts.push(bytes);size+=bytes.length}
 function obj(id,body){offsets[id]=size;add(id+' 0 obj\n'+body+'\nendobj\n')}
 add('%PDF-1.4\n')
 obj(1,'<< /Type /Catalog /Pages 2 0 R >>')
 obj(2,'<< /Type /Pages /Count '+pages.length+' /Kids ['+pages.map((_,i)=>(3+i*3)+' 0 R').join(' ')+'] >>')
 pages.forEach((jpeg,i)=>{
  const id=3+i*3
  obj(id,'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /XObject << /Im '+(id+2)+' 0 R >> >> /Contents '+(id+1)+' 0 R >>')
  const ops='q 595 0 0 842 0 0 cm /Im Do Q\n'
  obj(id+1,'<< /Length '+ops.length+' >>\nstream\n'+ops+'endstream')
  offsets[id+2]=size
  add((id+2)+' 0 obj\n<< /Type /XObject /Subtype /Image /Width 1600 /Height 2264 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length '+jpeg.length+' >>\nstream\n')
  add(jpeg);add('\nendstream\nendobj\n')
 })
 const at=size
 add('xref\n0 '+offsets.length+'\n0000000000 65535 f \n'+offsets.slice(1).map(n=>String(n).padStart(10,'0')+' 00000 n \n').join(''))
 add('trailer\n<< /Size '+offsets.length+' /Root 1 0 R >>\nstartxref\n'+at+'\n%%EOF\n')
 return new Blob(parts,{type:'application/pdf'})
}
async function mgPDF(){
 const pages=[]
 let ctx,y
 function begin(){
  ctx=mgCanvas(800,1132);ctx.fillStyle='#002855';ctx.fillRect(0,0,800,82)
  mgText(ctx,'JUCEPI   /   Indicadores Gerenciais',36,36,720,24,'white',true)
  mgText(ctx,mgStamp,36,62,720,14,'#EAF3FF')
  mgText(ctx,mgLabels,36,112,726,14,'#003B73',true)
  mgText(ctx,'Junta Comercial do Estado do Piauí   ·   '+(pages.length+1),36,1105,720,13)
  y=150
 }
 function finish(){
  const data=atob(ctx.canvas.toDataURL('image/jpeg',.93).split(',')[1])
  pages.push(Uint8Array.from(data,ch=>ch.charCodeAt(0)))
 }
 begin()
 for(const [label,value] of mgSummary){
  mgText(ctx,label,36,y,300);mgText(ctx,value,350,y,410,16,'#0056A6',true);y+=27
 }
 for(const line of mgNote.textContent.split('. ')){mgText(ctx,line,36,y,725,13);y+=19}
 for(let i=0;i<mgCharts.length;i++){
  if(!mgCharts[i][2].length){
   if(y>1020){finish();begin()}
   mgText(ctx,mgCharts[i][0]+' · Sem dados no período',36,y+20,725);y+=44;continue
  }
  const img=await mgGraphic(i),h=Math.min(860,img.height/2)
  if(y+h>1060){finish();begin()}
  ctx.drawImage(img,90,y,620,h);y+=h+18
 }
 finish()
 const widths=[44,200,119,69,99,117,78]
 const draw=(row,header)=>{
  ctx.fillStyle=header?'#003B73':'#F2F6FC';ctx.fillRect(36,y-18,726,26)
  let x=36
  row.forEach((v,i)=>{mgText(ctx,v,x+4,y,widths[i]-8,13,header?'white':'#102A43',header);x+=widths[i]})
  y+=29
 }
 function ranking(){begin();mgText(ctx,'Ranking dos sistemas',36,y,720,19,'#003B73',true);y+=24;mgText(ctx,mgComparison.textContent,36,y,722,13);y+=35;draw(mgHeaders,true)}
 ranking()
 for(const row of mgRankData(mgReport)){if(y>1060){finish();ranking()}draw(row,false)}
 if(!mgReport.ranking.length)mgText(ctx,'Nenhum clique no período selecionado.',36,y+10,720)
 finish()
 return mgPdfFile(pages)
}
async function mgExport(type,i){
 const serial=mgRequest
 try{
  const blob=type==='xlsx'?mgWorkbook():type==='csv'?new Blob([mgCSV()],{type:'text/csv;charset=utf-8'}):type==='pdf'?await mgPDF():await new Promise(async(resolve,reject)=>{
   try{(await mgGraphic(i)).toBlob(resolve,'image/png')}catch(e){reject(e)}
  })
  if(serial!==mgRequest)throw Error('Os filtros mudaram. Exporte novamente.')
  const a=document.createElement('a')
  a.href=URL.createObjectURL(blob)
  a.download='JUCEPI-'+(type==='png'?'grafico-'+(i+1):'indicadores')+'-'+mgReport.end+'.'+type
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
 }catch(e){mgStatus.textContent='Falha ao exportar. '+e.message}
}
