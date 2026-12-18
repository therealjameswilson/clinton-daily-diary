'use strict'
const $=id=>document.getElementById(id)
const path={
info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-9v.2"/>',
download:'<path d="M12 3v12m-5-5 5 5 5-5M4 15v4a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-4"/>',
book:'<path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/>',
folder:'<path d="M2 7V5a1 1 0 0 1 1-1h6l3 3h9a1 1 0 0 1 1 1v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2ZM2 9h20"/>',
archive:'<path d="M4 9v11h16V9M2 4h20v5H2zM10 13h4"/>',
search:'<circle cx="10.7" cy="10.7" r="7.3"/><path d="m16 16 5 5"/>',
calendar:'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18"/>',
copy:'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/>',
file:'<path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9zM13 2v7h7M8 13h8m-8 4h6"/>',
down:'<path d="m6 9 6 6 6-6"/>',left:'<path d="m15 6-6 6 6 6"/>',right:'<path d="m9 6 6 6-6 6"/>',x:'<path d="m6 6 12 12M6 18 18 6"/>',check:'<path d="m4 12 5 5L20 6"/>',plus:'<path d="M5 12h14M12 5v14"/>',minus:'<path d="M5 12h14"/>'}
const icon=k=>'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+path[k]+'</svg>'
document.querySelectorAll('[data-icon]').forEach(el=>el.innerHTML=icon(el.dataset.icon))
const months='January February March April May June July August September October November December'.split(' ')
const weekdays='Sunday Monday Tuesday Wednesday Thursday Friday Saturday'.split(' ')
const offline=location.protocol==='file:'
const year=$('year'),month=$('month'),query=$('query'),gaps=$('gaps')
for(let y=1993;y<=2000;y++)year.add(new Option(y,y))
months.forEach((m,i)=>month.add(new Option(m,String(i+1).padStart(2,'0'))))
year.value='1993';month.value='01'
const normalize=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim()
const byDate=new Map(rows.map((r,j)=>{
 r.j=j;r.fr=folders[r.i-1];r.weekday=weekdays[new Date(r.date+'T12:00:00').getDay()]
 let [y,m,d]=r.date.split('-')
 r.match=normalize([r.date,r.title,r.weekday,r.source,r.fr.naid,m+'/'+d+'/'+y,(+m)+'/'+(+d)+'/'+y,r.kind,r.note].join(' '))
 return [r.date,r]
}))
const catalog=id=>'https://catalog.archives.gov/id/'+id
const external=(url,label)=>'<a href="'+url+'" rel="noopener" target="_blank">'+label+'</a>'
let noticeTimer
function notify(message){$('toast').textContent=message;clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>$('toast').textContent='',2700)}
async function copy(btn){
 const v=rows[+btn.dataset.copy].source
 try{await navigator.clipboard.writeText(v)}catch{
 const t=document.createElement('textarea');t.value=v;t.style.cssText='position:fixed;left:-999px;top:0';document.body.append(t);t.select()
 let done=false;try{done=document.execCommand('copy')}catch{}t.remove();btn.focus()
 if(!done){prompt('Copy this source note',v);return}
 }
 const old=btn.innerHTML;btn.innerHTML=icon('check')+'Copied';btn.disabled=true
 setTimeout(()=>{btn.innerHTML=old;btn.disabled=false},1600)
}
const copyBtn=(r,long=false)=>'<button class="copy" data-copy="'+r.j+'" aria-label="Copy provenance for '+r.title+'">'+icon('copy')+(long?'Copy provenance':'Copy')+'</button>'
const saveBtn=(r,long=false)=>'<a class="'+(long?'btn':'square')+'" href="'+r.filename+'" download="'+r.filename.split('/').pop()+'" data-save="'+r.j+'" title="Download PDF with provenance" aria-label="Download '+r.title+' PDF">'+icon('download')+(long?'Download PDF':'')+'</a>'
function item(r){
 const regular=r.kind==='Diary',link='#'+r.date
 return '<article class="row '+(regular?'':'gap')+'"><div><a class="date" href="'+link+'">'+r.title+'</a><div class="meta">'+r.weekday+(regular?' · '+r.pages.length+(r.pages.length===1?' page':' pages'):'')+'</div></div>'+
 '<div class="prov">'+(regular?'<p class="citation">'+r.source+'</p>'+copyBtn(r):'<div><strong>'+r.kind+'</strong> · '+r.note+(r.ref?' '+external(catalog(r.ref),'Related record'):'')+'</div>')+'</div>'+
 '<div class="doc">'+(r.filename?'<a class="view" href="'+link+'">'+icon('file')+'View PDF</a>'+saveBtn(r):'<a href="'+link+'">Folder details</a>')+'</div></article>'
}
let offset=0,found=[],timer,loading,searchBefore
function ensureText(){
 if(window.ocr||loading)return
 loading=true
 const script=document.createElement('script')
 script.src='text.js';script.onload=()=>{loading=false;render()}
 script.onerror=()=>{loading=false;notify('Text unavailable. Searching dates and source notes only.')}
 document.head.append(script)
}
function explicitDate(q){
 const a=q.match(/^(\d{4}) (\d{1,2}) (\d{1,2})$/)
 const b=q.match(/^(\d{1,2}) (\d{1,2}) (\d{4})$/)
 const c=q.match(/^([a-z]+) (\d{1,2}) (\d{4})$/)
 const m=c?months.findIndex(v=>v.toLowerCase().startsWith(c[1]))+1:0
 const v=a?[a[1],a[2],a[3]]:b?[b[3],b[1],b[2]]:m?[c[3],m,c[2]]:null
 return v&&v.map(n=>String(n).padStart(2,'0')).join('-')
}
function render(){
 let q=normalize(query.value)
 const exact=explicitDate(q)
 if(q&&!exact&&!window.ocr&&!loading)ensureText()
 const y=year.value,m=month.value
 found=rows.filter(r=>(!y||r.date.startsWith(y))&&(!m||r.date.slice(5,7)===m)&&(exact?r.date===exact:gaps.checked||r.kind==='Diary')&&(exact||!q||r.match.includes(q)||window.ocr?.[r.j].includes(q)))
 const total=found.length
 if(offset>=total)offset=0
 let limit=y&&m?31:25
 const range=total>limit?(offset+1)+'–'+Math.min(total,offset+limit)+' of ':''
 const what=gaps.checked?'date':'entry'
 const label=(gaps.checked||exact)?(total===1?'date':'dates'):(total===1?'entry':'entries')
 const period=[m?months[+m-1]:'',y].filter(Boolean).join(' ')
 $('status').textContent=loading&&q?'Searching diary text…':range+total.toLocaleString('en-US')+' '+label+(period?' in '+period:' across all years')
 $('list').innerHTML=found.slice(offset,offset+limit).map(item).join('')||'<div class="empty">No matching entries. Try another date or enable gaps and markers.<br><button id="reset">Clear filters</button></div>'
 let step=y&&m&&!q
 const index=(+y-1993)*12+(+m-1)
 const move=(n)=>{if(step){const k=index+n;year.value=''+(1993+Math.floor(k/12));month.value=String(1+k%12).padStart(2,'0');offset=0}else offset+=n*limit
 render();$('entries').scrollIntoView()}
 const pager=$('pager');pager.replaceChildren()
 if(step||total>limit){
 for(const dir of [-1,1]){
  const b=document.createElement('button');b.className='link'
  b.disabled=dir<0?(step?index===0:offset===0):(step?index===95:offset+limit>=total)
  b.innerHTML=dir<0?icon('left')+'Previous '+(step?'month':'page'):'Next '+(step?'month':'page')+icon('right')
  b.onclick=()=>move(dir);pager.append(b)
 }}
}
query.oninput=()=>{
 if(query.value&&!searchBefore){searchBefore=[year.value,month.value];year.value='';month.value=''}
 if(!query.value&&searchBefore){[year.value,month.value]=searchBefore;searchBefore=null}
 offset=0;clearTimeout(timer);timer=setTimeout(render,140)
}
for(let el of [month,year,gaps])el.onchange=()=>{offset=0;render()}
async function bytesFor(r){
 const response=await fetch(r.filename)
 if(!response.ok)throw Error('Missing scan')
 const bytes=await response.arrayBuffer()
 if(bytes.byteLength!==r.size)throw Error('Incomplete file')
 return bytes
}
let pdf,lib,readerID=0,pageNo,zoom,turn=0
function control(id,k,label){return '<button class="square" id="'+id+'" aria-label="'+label+'" title="'+label+'">'+icon(k)+'</button>'}
async function reader(r){
 const token=readerID;pageNo=1;zoom=1
 if(offline){$('paper').innerHTML='<iframe title="Daily PDF" src="'+r.filename+'"></iframe>';$('readerbar').hidden=true;return}
 try{
 const [m,bytes]=await Promise.all([lib??=import('./pdf.min.mjs'),bytesFor(r)])
 if(token!==readerID)return
 m.GlobalWorkerOptions.workerSrc=new URL('pdf.worker.min.mjs',location.href).href
 const loaded=await m.getDocument({data:new Uint8Array(bytes),isEvalSupported:false}).promise
 if(token!==readerID){loaded.destroy();return}
 pdf=loaded
 $('prev').onclick=()=>{pageNo--;paint()};$('next').onclick=()=>{pageNo++;paint()}
 $('larger').onclick=()=>{zoom+=.25;paint()};$('smaller').onclick=()=>{zoom-=.25;paint()}
 $('last').onclick=()=>{pageNo=pageNo===pdf.numPages?1:pdf.numPages;paint()}
 $('readerbar').hidden=false;await paint()
 }catch{if(token!==readerID)return
 $('paper').innerHTML='<iframe title="Daily PDF" src="'+r.filename+'"></iframe>';$('readerbar').hidden=true}
}
async function paint(){
 const token=++turn
 $('prev').disabled=pageNo===1;$('next').disabled=pageNo===pdf.numPages
 $('larger').disabled=zoom>=3;$('smaller').disabled=zoom<=1
 $('pageNo').textContent=pageNo+' / '+pdf.numPages
 $('last').textContent=pageNo===pdf.numPages?'First page':'Provenance'
 const page=await pdf.getPage(pageNo)
 const canvas=document.createElement('canvas'),paper=$('paper')
 if(turn!==token||!paper)return
 const vp=page.getViewport({scale:Math.min(2900,Math.max(1350,paper.clientWidth*1.8*zoom))/page.getViewport({scale:1}).width})
 canvas.width=vp.width;canvas.height=vp.height;canvas.style.width=(zoom*100)+'%'
 canvas.setAttribute('aria-label','Scan page '+pageNo)
 await page.render({canvasContext:canvas.getContext('2d'),viewport:vp}).promise
 if(turn===token){paper.replaceChildren(canvas);paper.scrollTo(0,0)}
}
function detail(r){
 const fr=r.fr,has=!!r.filename
 const set=found.includes(r)?found:rows.filter(x=>x.kind==='Diary'||x===r)
 const i=set.indexOf(r),prev=set[i-1],next=set[i+1]
 const nav=(x,left)=>x?'<a class="link" href="#'+x.date+'" aria-label="'+x.title+'">'+(left?icon('left')+'<span>Previous entry</span>':'<span>Next entry</span>'+icon('right'))+'</a>':''
 $('detail').innerHTML='<div class="detailnav"><a class="back" href="#entries">'+icon('left')+'Diary entries</a><div class="group">'+nav(prev,true)+nav(next,false)+'</div></div><div class="detailgrid"><div class="side"><div class="eyebrow">'+r.weekday+' · '+r.kind+'</div><h2>'+r.title+'</h2>'+
 (r.note?'<p class="note">'+r.note+'</p>':'')+(has?saveBtn(r,true):'')+
 '<div class="box"><div class="eyebrow">'+(r.kind==='Diary'?'FRUS provenance':has?'Archival reference':'Folder reference only')+'</div><p class="citation">'+r.source+'</p>'+copyBtn(r,true)+'</div>'+
 '<dl><dt>National Archives Catalog</dt><dd>'+external(catalog(fr.naid),'NAID '+fr.naid)+'</dd><dt>Folder · OA/ID '+fr.cf+'</dt><dd>'+fr.title+'</dd><dt>FOIA 2013-0549-F</dt><dd>'+external(fr.url+(has?'#page='+r.pages[0]:''),has?'Original PDF · pp. '+r.range:'Original folder PDF')+'</dd>'+
 (r.ref?'<dt>Related release · 2010-0083-F</dt><dd>'+external(catalog(r.ref),'NAID '+r.ref)+'</dd>':'')+'</dl></div>'+
 (has?'<section class="reader"><div class="readerbar" id="readerbar" hidden><div class="group">'+control('prev','left','Previous page')+'<span id="pageNo"></span>'+control('next','right','Next page')+'</div><button class="link" id="last">Provenance</button><div class="group">'+control('smaller','minus','Zoom out')+control('larger','plus','Zoom in')+'</div></div><div id="paper">Opening scan…</div></section>':'')+'</div>'
 if(has)reader(r)
}
let previousY=0,returnHash='',inDetail=false
function route(){
 const hash=location.hash.slice(1),r=byDate.get(hash)
 if(hash==='about'||hash==='download'){
 const dlg=$(hash+'Dialog');if(!dlg.open)dlg.showModal();return
 }
 returnHash=location.hash
 for(const dlg of document.querySelectorAll('dialog[open]'))dlg.close()
 readerID++;turn++;if(pdf){pdf.destroy();pdf=null}
 if(r&&!inDetail){previousY=window.scrollY;if(!found.includes(r)){year.value=r.date.slice(0,4);month.value=r.date.slice(5,7);gaps.checked=r.kind!=='Diary';query.value='';searchBefore=null;offset=0;render()}}
 $('browse').hidden=!!r;$('detail').hidden=!r
 document.title=r?r.title+' | Clinton Daily Diary':'Clinton Daily Diary | Presidential Records'
 if(r){detail(r);window.scrollTo(0,0)}
 else{$('detail').replaceChildren();if(inDetail)window.scrollTo(0,previousY||$('entries').offsetTop)}
 inDetail=!!r
}
document.addEventListener('click',event=>{
 const b=event.target.closest('button,a');if(!b)return
 if(b.hasAttribute('data-copy'))copy(b)

 if(b.id==='reset'){query.value='';year.value='';month.value='';searchBefore=null;offset=0;render()}
 if(b.classList.contains('close'))b.closest('dialog').close()
})
for(const dlg of document.querySelectorAll('dialog')){
 dlg.onclose=()=>{if(['#download','#about'].includes(location.hash))history.replaceState(null,'',location.pathname+location.search+returnHash)}
 dlg.onclick=e=>{if(e.target===dlg&&!(e.clientX>=dlg.getBoundingClientRect().left&&e.clientX<=dlg.getBoundingClientRect().right&&e.clientY>=dlg.getBoundingClientRect().top&&e.clientY<=dlg.getBoundingClientRect().bottom))dlg.close()}
}
if(offline){
 $('download').setAttribute('aria-label','Download source notes CSV');$('download').href='provenance.csv';$('download').download='provenance.csv';$('download').lastElementChild.textContent='CSV'
 $('start').hidden=true;$('fileInfo').textContent='You are using the offline edition. Copy the entire folder to transfer it.'
}else{
 $('fileInfo').textContent='ZIP · 440 MB'
}
window.addEventListener('hashchange',route)
history.scrollRestoration='manual'
render();route()
