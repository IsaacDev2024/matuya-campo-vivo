const $=id=>document.getElementById(id),esc=x=>String(x??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')
const fmt=n=>Number.isFinite(n)?n.toLocaleString('es-CO',{maximumFractionDigits:2}):'—'
const time=m=>[Math.floor(m/60),m%60].map(x=>String(x).padStart(2,'0')).join(':')
const opt=(id,k)=>'<option value="'+id+'">'+k+id+'</option>'
const table=(head,rows)=>'<table><thead><tr>'+head.map(c=>'<th>'+esc(c)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+esc(c)+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
const focus=r=>r.focus>=0?' · P'+(r.focus+1):''
const effect={inspect:'Inspección',visit:'Visita',harvest:'Cosecha',water:'Riego'}
const title=r=>r.exit?'Salida del registro':(effect[r.effect]||r.action||r.events[0]?.kind||'Suceso')+focus(r)
const who=r=>r.id?'C'+r.id:r.home?'H'+r.home:'Pueblo'
const person=(i,text)=>'<button data-id="'+i+'" class="'+(i===data.id?'on':'')+'">'+esc(text||'C'+i)+'</button>'
let data,rows=[],selected,request=0,sample=null
const q=new URLSearchParams(location.search)
$('scope').value=q.get('scope')==='all'?'all':'one'
function point(m){$('hour').value=time(m);$('minute').value=m}
async function load(id,day,minute,home){
 const nonce=++request,params=new URLSearchParams()
 for(const [k,v] of Object.entries({id,day,minute,home}))if(v!=null&&v!=='')params.set(k,v)
 $('save').disabled=true;$('note').textContent='Consultando…'
 try{
  const res=await fetch('biography?'+params,{cache:'no-store'})
  if(nonce!==request)return
  if(!res.ok)throw Error('No se pudo abrir el corte ('+res.status+').')
  const result=await res.json()
  if(nonce!==request)return
  data=result
  $('report').hidden=false;$('save').disabled=false
  $('day').value=data.day;$('day').max=data.now[0]
  $('minute').max=data.day===data.now[0]?data.now[1]:1439
  $('prev').disabled=data.day===1;$('next').disabled=data.day===data.now[0]
  point(data.minute)
  const ids=Object.keys(data.roster).map(Number)
  if(data.id&&!ids.includes(data.id))ids.unshift(data.id)
  $('who').innerHTML=ids.map(i=>opt(i,'C')).join('');$('who').value=data.id
  $('home').innerHTML=[...new Set(Object.values(data.roster))].sort((a,b)=>a-b).map(i=>opt(i,'H')).join('');$('home').value=data.home
  $('search').value='';$('type').value=''
  render()
 }catch(e){$('report').hidden=true;$('note').textContent=e.message}
}
function render(){
 const {day,minute,id,home,roster}=data,all=$('scope').value==='all'
 history.replaceState(null,'','?'+new URLSearchParams({day,minute,id,home,scope:$('scope').value}))
 const members=Object.keys(roster).filter(i=>roster[i]===home).map(Number)
 const bio=data.rows.filter(r=>r.id===id&&r.action).at(-1),house=data.rows.filter(r=>r.home===home&&r.family).at(-1)?.family
 const snapshot=data.daily.find(r=>r.agente===id)
 $('name').textContent=(all?'Hogar H'+home:'Campesino C'+id)+' · '+time(minute)
 $('course').href='generaciones.html?uid='+encodeURIComponent(bio?.uid||'C'+id)+'&day='+day+'&minute='+minute
 $('context').textContent=['Día '+day,bio?.category,bio?.stage,home?(house?.name||'H'+home):'',bio?.role,(bio?.age||snapshot?.edad)?(bio?.age||snapshot.edad)+' años':'',bio?.profile.goal].filter(Boolean).join(' · ')
 $('family').innerHTML=members.map(i=>person(i)).join('')+(house?'<p class="hint">'+esc((house.rural?'Rural':'Casco urbano')+' · Vivienda nivel '+house.level+' · '+(house.relatives?.map(r=>r.role+' ('+r.age+')').join(', ')||'Sin otros familiares registrados')+' · Corte '+time(data.rows.filter(r=>r.home===home&&r.family).at(-1).minute))+'</p>':'')
 rows=data.rows.filter(r=>all?r.home===home:r.id===id&&id).reverse()
 const first=rows.at(-1)
 const text=first?'Detalle desde las '+time(first.minute)+' · Último registro '+time(rows[0].minute)+' · Ventana de '+data.retention+' días simulados.':'Sin traza BESA para esta selección. Se muestran únicamente los sucesos y cortes antiguos disponibles.'
 $('note').textContent=(data.error?'Error al guardar el diario. ':'')+text+' La consulta queda fija hasta que cambies el corte.'
 if(!rows.length)rows=data.decisions.filter(e=>all?e.hogar===home:e.agente===id&&id).reverse().map(e=>({id:e.agente,home:e.hogar,session:e.sesion,tick:e.paso,minute:e.minuto,events:[{kind:e.tipo,text:e.detalle}],legacy:true}))
 network(all,members);timeline();comparison();showSample();trajectory()
}
function network(all,members){
 const nodes=new Map(),seen=new Set()
 for(const r of rows)for(const e of r.events){
   if(!e.peer||!e.actor)continue
   const other=e.actor===r.id?e.peer:e.actor
   const key=[r.session,r.tick,e.kind,e.actor,e.peer,e.text].join('|')
   if(seen.has(key))continue
   seen.add(key)
   if(all&&members.includes(other)&&members.includes(r.id))continue
   if(!nodes.has(other))nodes.set(other,{id:other,n:0,types:new Set()})
   let node=nodes.get(other);node.n++;node.types.add(e.kind)
 }
 const list=[...nodes.values()].sort((a,b)=>b.n-a.n),top=list.slice(0,12)
 $('nLinks').textContent=list.length+(all?' EXTERNOS':' VÍNCULOS')
 const center=all?'H'+data.home:'C'+data.id
 let lines='',dots=''
 top.forEach(({n,id,types},i)=>{
   const a=2*Math.PI*i/top.length-Math.PI/2,x=200+146*Math.cos(a),y=128+102*Math.sin(a)
   lines+='<line x1="200" y1="128" x2="'+x+'" y2="'+y+'" stroke="#91b8a6" stroke-width="'+Math.min(9,1+Math.sqrt(n))+'"/>'
   dots+='<g tabindex="0" role="button" data-id="'+id+'" transform="translate('+x+' '+y+')"><title>'+esc([...types].join(', '))+'</title><circle r="22" fill="'+(members.includes(id)?'#fde1a3':'#dbedcf')+'"/><text y="4">C'+id+'</text></g>'
 })
 $('network').innerHTML='<svg viewBox="0 0 400 256" aria-label="Red de '+center+'">'+lines+dots+'<circle cx="200" cy="128" r="35" fill="#155746"/><text x="200" y="133" style="fill:white;font-size:16px">'+center+'</text>'+(top.length?'':'<text x="200" y="198">Sin interacciones identificadas al corte</text>')+'</svg>'
 $('edges').innerHTML=(list.length>12?'<p>Se dibujan los 12 vínculos más frecuentes.</p>':'')+list.map(v=>'<button data-id="'+v.id+'"><b>C'+v.id+'</b><span>'+esc([...v.types].join(' · '))+'</span>× '+v.n+'</button>').join('')
}
function timeline(){
 const k=$('type').value,term=$('search').value.trim().toLowerCase()
 let out='',first=-1,n=0
 rows.forEach((r,i)=>{
  const desc=r.events.map(e=>e.text).join(' · ')||r.reason
  if(k==='events'&&!r.events.length||k==='social'&&!r.events.some(e=>e.peer)||k==='effect'&&!r.effect||k==='winner'&&!r.winner?.total&&r.winner?.total!==0)return
  if(![title(r),who(r),r.reason,desc,r.task,r.emotion,time(r.minute)].join(' ').toLowerCase().includes(term))return
  if(first<0)first=i
  out+='<button data-row="'+i+'"><b>'+time(r.minute)+'</b><div><strong>'+esc(title(r))+'</strong><span>'+esc(desc)+'</span></div><b>'+who(r)+'</b></button>';n++
 })
 $('nSteps').textContent=n+' REGISTROS'
 $('log').innerHTML=out||'<p class="hint">Sin registros para este filtro.</p>'
 $('log').scrollTop=0;detail(first)
}
function detail(i){
 selected=rows[i]
 for(const b of $('log').children)b.setAttribute('aria-pressed',+b.dataset.row===i)
 const r=selected,p=r?.pre
 $('record').disabled=!r;$('status').textContent=''
 $('reviewKey').textContent=r?[who(r),'día '+data.day,time(r.minute),'paso '+r.tick].join(' · '):'Elige un registro para valorar.'
 const review=read(r);$('rating').value=review?.rating||'Sin evaluar';$('comment').value=review?.comment||''
 if(!r){$('decision').innerHTML='<h2>Sin decisión para mostrar</h2>';return}
 let html='<div class="line"><h2>'+time(r.minute)+' · '+who(r)+' · '+esc(title(r))+'</h2><button id="cut">Fijar aquí el corte</button></div>'
 html+=r.events.map(e=>'<p><b>'+esc(e.kind)+'</b> · '+esc(e.text)+'</p>').join('')
 if(p){
   html+='<div class="split"><div><small>REGLA APLICADA</small><h2>'+esc(r.rule)+'</h2><p>'+esc([r.reason,r.task,r.passage?r.passage+' ante '+r.yieldTo:null,r.stranded?'Ruta bloqueada':'',r.employer?'Empleador C'+r.employer:'',r.helpHome?'Apoyo a H'+r.helpHome:''].filter(Boolean).join(' · '))+'</p>'
   html+='<p>'+esc([p.careDuty?'Turno de cuidado':'',p.houseTask?'Tarea doméstica '+p.houseTask:'',p.assignment,p.outing,p.reports?.length?'Avisos '+p.reports.map(i=>'P'+(i+1)).join(', '):'',r.profile.goal].filter(Boolean).join(' · '))+'</p>'
   const plan=r.profile.project
   if(plan)html+='<p><b>Plan semanal · '+esc(plan.mode)+'</b> · '+plan.done+' de '+plan.target+' min</p><p>'+esc(Object.entries(plan.scores).map(([k,v])=>k+' '+fmt(v)).join(' · '))+'</p>'
   html+='<p><b>'+esc(r.emotion)+'</b> · '+esc(r.trigger)+'</p>'+table(['Estado','Antes','Después'],[['energy','Energía'],['hunger','Hambre'],['stress','Estrés'],['motivation','Motivación'],['cash','Saldo UM']].map(([k,name])=>[name,fmt(p[k]),fmt(r[k])]))+'</div><div>'
   if(r.winner?.total!=null){
     const alt=r.runnerUp>=0
     html+='<small>'+r.alternatives+' PARCELAS ELEGIBLES</small>'+table(['Puntos','P'+(r.focus+1)+' elegida',alt?'P'+(r.runnerUp+1):'—'],[...new Set([...Object.keys(r.winner),...Object.keys(r.alternate)])].map(k=>[k,fmt(r.winner[k]||0),alt?fmt(r.alternate[k]||0):'—']))
     if(alt)html+='<p>Ventaja sobre la segunda opción · '+fmt(r.winner.total-r.alternate.total)+' puntos.</p>'
   }else html+='<p>'+(['Emergencia','Selección de parcela'].includes(r.rule)?'Ninguna parcela elegible.':'La regla se aplicó antes de comparar parcelas.')+'</p>'
   html+='<p class="hint">Modo '+esc(r.mode)+' · Semilla '+r.seed+' · '+r.titles+' títulos · Posición ('+fmt(r.x)+', '+fmt(r.y)+')</p></div></div><details><summary>Perfil, memoria y parámetros del modelo</summary>'+esc(JSON.stringify({perfil:r.profile,entradas:r.pre,modulos:r.flags,politica:r.policy,sesion:r.session}))+'</details>'
 }else html+='<p class="hint">Registro sin puntuaciones de decisión.</p>'
 $('decision').innerHTML=html
 $('cut').onclick=()=>load(r.id||data.id,data.day,r.minute,r.home)
}
function trajectory(){
 const path=data.trajectory
 $('pathTitle').textContent='Trayectoria de C'+data.id+' · '+path.length+' jornadas anteriores con registro'
 const actions={},peers={}
 for(const day of path){
   for(const [k,n] of Object.entries(day.actions))actions[k]=(actions[k]||0)+n
   for(const [k,n] of Object.entries(day.peers))peers[k]=(peers[k]||0)+n
 }
 const ordered=o=>Object.entries(o).sort((a,b)=>b[1]-a[1])
 $('trend').innerHTML=path.length?'<p>Minutos observados en las últimas '+path.length+' jornadas registradas, sin incluir el día del corte. Las jornadas parciales solo suman los minutos disponibles.</p><p>'+ordered(actions).map(([k,n])=>esc(k)+' · '+fmt(n)).join(' / ')+'</p><p>Interacciones frecuentes '+ordered(peers).slice(0,10).map(([k,n])=>person(+k,'C'+k+' × '+n)).join('')+'</p>':'Las jornadas con detalle aparecerán aquí a partir del siguiente día simulado.'
 $('days').innerHTML=path.map(r=>'<button data-day="'+r.day+'">Día '+r.day+' · H'+r.home+' · '+Object.values(r.actions).reduce((s,n)=>s+n,0)+' min · '+Object.keys(r.peers).length+' vínculos · '+fmt(r.cash)+' UM · '+ordered(r.actions).slice(0,3).map(([k,n])=>esc(k)+' '+n+' min').join(' / ')+'</button>').join('')
}
$('days').onclick=e=>{if(e.target.dataset.day)load(data.id,+e.target.dataset.day,1439)}
function comparison(){
 const a=data.daily.find(x=>x.agente===data.id),g=data.daily.filter(x=>x.hogar===data.home)
 $('macro').innerHTML=a&&g.length?'<p>Corte de las '+time(a.minuto)+' · Medias del registro laboral</p>'+table(['Indicador','C'+data.id,'H'+data.home,'Pueblo'],[['saldo_um','Saldo UM'],['energia','Energía'],['hambre','Hambre'],['cuidado_min','Cuidado min']].map(([k,name])=>[name,fmt(+a[k]),fmt(g.reduce((s,x)=>s+Number(x[k]),0)/g.length),fmt(data.macro[k])])):'<p>El comparativo diario se registra a las 18:00. Selecciona una jornada anterior para consultarlo.</p>'
 $('macro').innerHTML+='<p><a href="analisis.html">Explorar indicadores del pueblo ↗</a></p>'
}
const key=r=>'matuya.life.'+[r.session,r.tick,r.id,r.home,r.legacy?r.events[0].text:''].join('.')
function read(r){try{return r&&JSON.parse(localStorage.getItem(key(r)))}catch{return null}}
$('record').onclick=()=>{
 try{
 const note={day:data.day,minute:selected.minute,id:selected.id,home:selected.home,session:selected.session,tick:selected.tick,action:title(selected),rating:$('rating').value,comment:$('comment').value,at:new Date().toISOString()}
 localStorage.setItem(key(selected),JSON.stringify(note));$('status').textContent='Guardado'
 }catch{$('status').textContent='No se pudo guardar'}
}
$('save').onclick=()=>{
 const reviews=rows.map(read).filter(Boolean)
 const notes=[]
 if(sample)for(let i=0;i<localStorage.length;i++){
   const k=localStorage.key(i)
   if(!k?.startsWith('matuya.life.'))continue
   const v=JSON.parse(localStorage.getItem(k))
   if(sample.ids.includes(v.id)&&v.day===data.day&&v.minute<=data.minute)notes.push(v)
 }
 const file=new Blob([JSON.stringify({...data,scope:$('scope').value,sample,reviews,sampleReviews:notes},null,2)],{type:'application/json'})
 const a=document.createElement('a');a.href=URL.createObjectURL(file);a.download='Matuya-D'+data.day+'-C'+data.id+'-H'+data.home+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
$('print').onclick=()=>window.print()
function showSample(){if(sample)$('sample').innerHTML=sample.ids.map(i=>person(i)).join('')||'Sin personas en este corte'}
$('draw').onclick=()=>{
 const pool=Object.keys(data.roster).map(Number).sort((a,b)=>a-b),seed=+$('seed').value>>>0
 let x=seed
 for(let i=pool.length-1;i>0;i--){
   x=(Math.imul(x,1664525)+1013904223)>>>0
   const j=Math.floor((x/4294967296)*(i+1))
   ;[pool[i],pool[j]]=[pool[j],pool[i]]
 }
 sample={seed,day:data.day,minute:data.minute,population:pool.length,ids:pool.slice(0,Math.max(1,Math.min(1000,+$('size').value)))}
 showSample()
}
function select(i){$('scope').value='one';load(i,data.day,data.minute)}
document.addEventListener('click',e=>{
 const a=e.target.closest('[data-id]'),b=e.target.closest('[data-row]')
 if(a)select(+a.dataset.id)
 if(b){detail(+b.dataset.row);$('decision').scrollIntoView({block:'nearest'})}
})
$('network').onkeydown=e=>{if(e.target.dataset.id&&e.key==='Enter')select(+e.target.dataset.id)}
$('who').onchange=e=>select(+e.target.value)
$('home').onchange=e=>{$('scope').value='all';load(0,data.day,data.minute,+e.target.value)}
$('scope').onchange=render
$('minute').oninput=e=>point(+e.target.value)
$('minute').onchange=e=>load(data.id,data.day,+e.target.value)
$('hour').onchange=e=>{if(e.target.value)load(data.id,data.day,e.target.valueAsNumber/60000)}
$('search').oninput=timeline;$('type').onchange=timeline
$('day').onchange=e=>load(data?.id,Math.max(1,Math.min(+e.target.value,data?.now[0]||Infinity)),data?.minute)
$('prev').onclick=()=>load(data.id,data.day-1,1439)
$('next').onclick=()=>load(data.id,data.day+1,1439)
$('now').onclick=()=>load(data?.id)
load(q.get('id'),q.get('day'),q.get('minute'),q.get('home'))
