"""Ensaio opcional do navegador em uma cópia temporária, executado diretamente no Windows."""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading

ROOT = pathlib.Path(__file__).resolve().parent
if __name__ != '__main__':
    raise SystemExit('Execute como script.')
if '--isolado' not in sys.argv:
    with tempfile.TemporaryDirectory(prefix='central-ui-', ignore_cleanup_errors=True) as folder:
        for name in ('app.py','agenda.py','indicadores.py','validacao.py','backups.py','central.html',
                     'central.js','central.css','indicadores.js','indicadores.css','verificar_interface.py'):
            shutil.copyfile(ROOT/name,pathlib.Path(folder)/name)
        result=subprocess.run([sys.executable,'-B','verificar_interface.py','--isolado'],cwd=folder)
        raise SystemExit(result.returncode)

if ROOT.parent != pathlib.Path(tempfile.gettempdir()).resolve() or not ROOT.name.startswith('central-ui-'):
    raise SystemExit('Pasta temporária obrigatória.')
import app
assert app.DB.parent==pathlib.Path.cwd() and not app.DB.exists()
import sqlite3,json,time
app.backups.folder=lambda path:path.parent/'backups'
with sqlite3.connect(app.DB) as db:
 db.execute('CREATE TABLE catalog(id INTEGER PRIMARY KEY, rev INTEGER, payload TEXT)')
 db.execute('insert into catalog values(1,0,?)',(json.dumps(dict(rows=[],groups=[],posts=['Legado 1','Legado 2'])),))
app.init()
app.init()
with sqlite3.connect(app.DB) as db:
 assert db.execute("select description from announcements order by id desc").fetchall()==[('Legado 1',),('Legado 2',)]
 print('Migration OK')
 db.execute("update catalog set payload='null'")
 app.indicadores.sync(db,None,None)

class BrowserTest(app.Handler):
 def do_GET(self):
  if self.path=='/frame-test':
   import html as codec
   content='<style>body{margin:0}iframe{border:0}</style><iframe width="375" height="812" srcdoc="'+codec.escape(html)+'"></iframe>'
   self.send_response(200);self.send_header("Content-Type","text/html;charset=utf-8");self.end_headers()
   self.wfile.write(content.encode())
  else:super().do_GET()
server=app.ThreadingHTTPServer(('127.0.0.1',0),BrowserTest)
app.HOST='127.0.0.1:'+str(server.server_port)
threading.Thread(target=server.serve_forever,daemon=True).start()
file=pathlib.Path('central.html')
html=file.read_text(encoding='utf8')
baseJS=pathlib.Path('central.js').read_text(encoding='utf8')
import secrets
password=secrets.token_urlsafe(18)
for w,h,stage in [(1920,1080,'setup'),(1366,768,'desktop'),(1280,720,'small'),(820,1050,'reload'),(375,812,'regular')]:
 js="""(async()=>{
 const check=(v,msg)=>{if(!v)throw Error(msg)}
 try{
 await ready;check(!authMsg.textContent,authMsg.textContent)
 const pass='PASSWORD_HERE'
 if(stage==='setup'){
 await api('setup',{name:'ana.lima',password:pass});await boot()
 check(getComputedStyle(document.querySelector('.brandName')).color==='rgb(255, 255, 255)','contraste')
 check(avatar.textContent==='AL'&&grid.children.length===data.length,'avatar')
 collapseBtn.click();collapseBtn.click();systemsBtn.click();q.value='certid';q.oninput()
 check(grid.children.length===1,'busca')
 go(0);star(0);track(0);showLog();check(document.getElementById('events').children.length===1,'history')
 homeBtn.click()
 const original=data.length
 document.querySelector('[data-action="editor"]').click()
 check(modal.open,'new system')
 nm.value='Sistema de teste';addr.value='https://example.org/';descr.value='Descrição';formEdit.requestSubmit();await pending
 check(data.length===original+1&&!stopped,'add system')
 document.querySelector('.edit').click()
 nm.value='Sistema atualizado';formEdit.requestSubmit();await pending
 check(data[0][0]==='Sistema atualizado'&&!stopped,'edit system')
 editor(0);askDelete();erase();await pending
 check(data.length===original&&!stopped,'delete system')
 manageBtn.click();check(admin.open,'modal')
 while(backupBusy)await new Promise(r=>setTimeout(r,50))
 bkMake.click();while(backupBusy)await new Promise(r=>setTimeout(r,50))
 check(bkList.children.length===1,'backup '+bkStatus.textContent)
 bkList.querySelector('button').click();while(backupBusy)await new Promise(r=>setTimeout(r,50))
 check(bkStatus.textContent.includes('confirmada'),'backup check')
 const catSize=cats.length;catName.value='Nova área';catForm.requestSubmit();await pending
 check(cats.length===catSize+1&&!stopped,'new category')
 editCat(cats.length-2);catName.value='Área atualizada';catForm.requestSubmit();await pending
 check(cats.at(-2)==='Área atualizada','edit category')
 await api('register',{name:'servidor.teste',password:pass})
 postTitle.value='Teste urgente';postText.value='Aviso de teste';postPin.checked=true;postKind.value='Urgente';postForm.requestSubmit()
 while(postBtn.disabled)await new Promise(r=>setTimeout(r,50))
 check(!banner.hidden&&posts.length===3,'publicar '+adminStatus.textContent)
 let p=posts.find(p=>p.pinned)
 await updateFeed('update-post',{id:p.id,version:p.version,post:{...fields(p),title:'Editado'}})
 await updateFeed('create-post',{post:{...fields(p),title:'Outro'}})
 check(featured.length===2,'banner');moveSlide(1);pauseSlide.click()
 await updateFeed('create-post',{post:{...fields(p),title:'Depois',published:p.published+86400}})
 await updateFeed('create-post',{post:{...fields(p),title:'Ontem',published:1,expires:2}})
 check(activePosts().length===4,'agendamento')
 let temp=posts.find(x=>x.title==='Ontem')
 await updateFeed('delete-post',{id:temp.id,version:temp.version})
 admin.close();bell.click();check(!dropdown.hidden,'sino')
 await markRead(p.nid);check(badge.textContent==='3','leitura')
 showInbox();readFilter.value='urgent';renderInbox();check(inboxList.children.length===2,'urgentes')
 await markRead();check(badge.hidden,'todas')
 check(snapshot().posts.length===5,'export');check(snapshot())
 const before=snapshot()
 save(before.posts);await pending;check(!stopped&&posts.length===5&&badge.hidden,'backup')
 const old={...before,version:4,posts:['Aviso de backup antigo']}
 check(old)
 save(old.posts);await pending;check(posts.length===1&&posts[0].description===old.posts[0],'legado')
 save(before.posts);await pending;check(posts.length===5,'restaurar')
 await markRead()
 const testpost=await api('create-post',{post:{...fields(p),title:'Sincronização'}})
 lastRefresh=0;await refreshFeed();check(posts.length===6,'sync')
 const extra=posts.find(x=>x.title==='Sincronização')
 await updateFeed('delete-post',{id:extra.id,version:extra.version})
 check(badge.hidden,'resync')
 openMessage(posts.find(x=>x.active).id);check(messageDialog.open,'detalhe');messageDialog.close()
 
 go(0);
 board.open=false;theme.click();await pending;check(!stopped,'save')
 theme.click();await pending
 await showPeople('directory');check(!directoryView.hidden,'directory '+peopleStatus.textContent)
 editPerson();accountName.value='gestora';accountFull.value='Maria Silva';accountRole.value='gestor';accountSector.value='1';initialSecret.value=pass;userForm.requestSubmit()
 while(userForm.querySelector('.primary').disabled)await new Promise(r=>setTimeout(r,50))
 check(directoryData.users.length===3,'cadastro '+userError.textContent)
 personSearch.value='Maria';personSearch.oninput();check(personList.children.length===1,'filter')
 personSearch.value='';personSearch.oninput()
 for(let i=0;i<6;i++)await api('register',{name:'pessoa'+i,password:pass})
 await loadDirectory();nextUsers.click();check(personList.children.length===1,'paginação')
 departmentFilter.value='1';departmentFilter.onchange();check(personList.children.length===1,'setor')
 activeFilter.value='0';activeFilter.onchange();check(!personList.querySelector('.personRow'),'status')
 departmentFilter.value=activeFilter.value='';renderPeople()
 let blocked=await fetch('/profile',{method:'POST',headers:{'Content-Type':'application/json','X-Central':'6'},body:JSON.stringify({actor:me.name,full_name:'Inválido'})})
 check(blocked.status===403,'csrf')
 await showCalendar();check(!calendarPage.hidden&&schedule.events.length===0,'cal')
 await calendarEdit();evTitle.value='Reunião de teste';evScope.value='institution';evScope.onchange();evSector.value='1';evSector.onchange()
 evStart.value=calLocal(Date.now()/1000+600);evFinish.value=calLocal(Date.now()/1000+4200)
 evReminders.querySelector('input[value="15"]').checked=true;calForm.requestSubmit()
 await feedQueue
 check(!calendarDialog.open&&schedule.events.length===1,'save '+evError.textContent+' '+evStart.value)
 check(badge.textContent==='1','lembrete')
 openMessage(schedule.alerts[0].id);await feedQueue;check(eventDetail.open&&badge.hidden,'read')
 eventDetail.close()
 for(let i=0;i<4;i++){calendarView(i);check(periodEvents.length===1,'view '+i)}
 check(calendarICS(periodEvents).includes('BEGIN:VALARM'),'ics')
 calSearch.value='inexistente';renderCalendar();check(periodEvents.length===0,'busca agenda')
 calSearch.value='';calendarView(0);calendarMove(-1);calendarToday()
 check(upcomingContent.textContent.includes('Reunião de teste'),'home')
 const ics=calendarICS([{...schedule.events[0],description:'Ação; reunião, teste'.repeat(12)}])
 check(ics.includes('TRIGGER:-PT15M')&&ics.includes('DTSTART:')&&ics.split(String.fromCharCode(13,10)).every(l=>new TextEncoder().encode(l).length<=75),'ics lines')
 mgOpen();await mgRun();check(mgReport&&mgReport.clicks===1,'total '+mgStatus.textContent)
 check(mgPlots.querySelectorAll('svg').length===6,'chart count')
 const details=mgPlots.querySelector('details')
 check(!details.querySelector('table'),'dados sob demanda')
 details.open=true;await new Promise(r=>setTimeout(r,100))
 check(details.querySelector('table')?.rows.length,'tabela do gráfico')
 mgCategory.value='Documentos';await mgRun();check(mgReport.clicks===0&&mgPlots.querySelector('.mgEmpty'),'empty')
 mgCategory.value='';await mgRun()
 check(mgCSV().includes('Certidões online'),'csv')
 const pdf=await mgPDF()
 const put=async(id,blob)=>{const b=new FileReader();b.readAsDataURL(blob);await new Promise(ok=>b.onload=ok);const el=document.createElement('textarea');el.id=id;el.hidden=true;el.textContent=b.result.split(',')[1];document.body.append(el)}
 await put('xlsxTest',mgWorkbook());await put('pdfTest',pdf)
 await put('pngTest',await new Promise(async ok=>(await mgGraphic(0)).toBlob(ok)))
 await mgExecutive()
 check(management.classList.contains('executive')&&getComputedStyle(document.querySelector('.mgFilters')).display==='none','executivo')
 await mgExecutive()
 const printRule=Array.from(document.styleSheets).flatMap(s=>Array.from(s.cssRules)).find(r=>r.conditionText==='print'&&r.cssText.includes('#management'))
 printRule.media.mediaText='all'
 check(getComputedStyle(document.querySelector('aside')).display==='none'&&getComputedStyle(mgPlots).display==='grid','print')
 
 printRule.media.mediaText='print'
 await mgExecutive()
 }else if(stage==='desktop'){
 check(!document.body.classList.contains('locked'),'desktop login')
 await present();check(document.body.classList.contains('showcase'),'apresentação');exitShow()
 check(!document.body.classList.contains('showcase'),'fim apresentação')
 check([...document.querySelectorAll('script')].every(el=>el.src),'scripts externos')
 await updateFeed();await updateFeed();check(feedTag,'assinatura de atualização')
 profileBtn.click();await new Promise(r=>setTimeout(r,300));homeBtn.click()
 }else if(stage==='small'){
 await showCalendar();calendarView(0);manageBtn.click();while(backupBusy)await new Promise(r=>setTimeout(r,50));backupBox.scrollIntoView({block:'center'})
 }else if(stage==='reload'){
 check(me && fav.size===1&&clicks.length===1&&posts.some(x=>x.title==='Editado'&&x.read)&&badge.hidden,'persist')
 theme.click();await pending;openAdmin();editPost(posts[0].id);check(postTitle.value===posts[0].title,'editar')
 admin.close();await showPeople('personal');personalName.value='Ana Lima';personalMail.value='ana@example.org';personalForm.requestSubmit()
 while(personalForm.querySelector('.primary').disabled)await new Promise(r=>setTimeout(r,50))
 check(me.profile.full_name==='Ana Lima','perfil '+peopleStatus.textContent)
 mgOpen();await mgRun();check(mgReport&&mgReport.clicks===1,'dashboard tablet');await api('logout')
 }else{
 await api('login',{name:'servidor.teste',password:pass});await boot()
 check(getComputedStyle(manageBtn).display==='none'&&!fav.size,'permissions')
 showInbox();kindFilter.value='Urgente';renderInbox();check(inboxList.children.length===2,'categoria')
 readFilter.value='read';renderInbox();check(!inboxList.querySelector('.message'),'lidas')
 readFilter.value='new';renderInbox();check(inboxList.children.length===2,'novas')
 check(posts.length===4&&badge.textContent==='5','individual')
 for(let route of ['update-post','create-post','delete-post','save']){
 let r=await fetch('/'+route,{method:'POST',headers:{'Content-Type':'application/json','X-Central':'6','X-CSRF-Token':me.csrf},body:JSON.stringify({actor:me.name,catalog:{}})})
 check(r.status===403,'permission '+route)}
 collapseBtn.click();systemsBtn.click();homeBtn.click();await showPeople('personal');check(!personal.hidden&&peopleBtn.hidden&&mgBtn.hidden,'profile mobile');await showCalendar()
 check(innerWidth===375,'largura celular')
 }
 check([...document.querySelectorAll('[data-action]')].every(el=>Object.hasOwn(actionsUI,el.dataset.action)),'mapa de ações')
 check([...document.images].every(i=>i.naturalWidth),'logos')
 check(document.documentElement.scrollWidth<=innerWidth,'overflow '+document.documentElement.scrollWidth)
 document.title='PASS '+innerWidth+'x'+innerHeight+' '+greeting.textContent+' '+stats.innerText.replaceAll('\\n',' ')
 }catch(e){document.title='FAIL '+e.stack}
 })()"""
 if w==375:js=js.replace('document.title=', 'parent.document.title=')
 script=baseJS.replace('q.oninput=renderGrid;boot()', "q.oninput=renderGrid;const ready=boot();const stage='"+stage+"';"+js.replace('PASSWORD_HERE',password))
 pathlib.Path('central.js').write_text(script,encoding='utf8')
 args=[r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless','--disable-gpu','--no-first-run','--disable-background-networking','--user-data-dir='+str(pathlib.Path.cwd()/'profile'),'--window-size='+str(w+16)+','+str(h+95),'--hide-scrollbars','--virtual-time-budget=15000','--dump-dom','--screenshot='+str(pathlib.Path.cwd()/f'{w}.png'),'http://'+app.HOST+('/frame-test' if w==375 else '/')]
 res=subprocess.run(args,capture_output=True,timeout=20)
 if stage=='setup':
  import base64,zipfile,io,xml.etree.ElementTree as ET
  found=set()
  for kind,raw in re.findall(r'<textarea id="(xlsxTest|pdfTest|pngTest)" hidden="">([^<]+)</textarea>',res.stdout.decode('utf8')):
   found.add(kind)
   blob=base64.b64decode(raw)
   if kind=='xlsxTest':
    z=zipfile.ZipFile(io.BytesIO(blob))
    assert z.testzip()==None
    for entry in z.namelist(): ET.fromstring(z.read(entry))
    assert len(z.namelist())==12 and 'Certidões online' in z.read('xl/worksheets/sheet2.xml').decode()
   if kind=='pdfTest':
    assert blob.startswith(b'%PDF') and blob.rstrip().endswith(b'%%EOF')
    at=int(blob.split(b'startxref')[-1].strip().splitlines()[0])
    assert blob[at:].startswith(b'xref')
    lines=blob[at:].splitlines()
    for i in range(1,int(lines[1].split()[1])):
     assert blob[int(lines[i+2].split()[0]):].startswith((str(i)+' 0 obj').encode())
   if kind=='pngTest':assert blob[1:4]==b'PNG'
   print(kind,len(blob))
  assert len(found)==3, 'Exportações incompletas'
 title=re.search('<title>(.*?)</title>',res.stdout.decode('utf8'),re.S).group(1)
 print(w,h,title,flush=True)
 assert title.startswith('PASS '), 'Falha no navegador'
server.shutdown()
server.server_close()
