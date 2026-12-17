import {portraits} from './retratos.js'
const portrait=portraits(document.getElementById('portraits'),uid=>{
 stage=$('term').value=$('homes').value=$('sex').value=''
 render();show(uid)
},p=>location.href='campo.html?uid='+p.uid+(tick?'&tick='+tick:''))
const $=id=>document.getElementById(id)
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')
const time=m=>[Math.floor(m/60),m%60].map(n=>String(n).padStart(2,'0')).join(':')
const stamp=(d,m)=>'Día '+d+' · '+time(m)
const num=x=>x.toLocaleString('es-CO',{maximumFractionDigits:2})
const q=new URLSearchParams(location.search)
let w,selected=q.get('uid'),stage='',tick='',counter=0,version=0
const levels=[[0,1,'Bebés'],[2,5,'Primera infancia'],[6,11,'Infancia'],[12,17,'Adolescencia'],[18,26,'Juventud'],[27,59,'Adultez'],[60,74,'Mayores'],[75,Infinity,'75 y más']]
function card(k,v,text){return '<section><small>'+k+'</small><strong>'+v+'</strong><span>'+text+'</span></section>'}
function person(u){
 return '<button data-uid="'+esc(u)+'">'+esc(u)+'</button>'
}
function pulse(){
 const c=w.socialCounts||{},roles=Object.entries(w.staff||{})
 $('pulse').hidden=!w.residents.some(a=>a.socialLife)
 $('pulse').innerHTML='<h2>Vida en comunidad</h2><p>'+num(c.aceptada||0)+' acuerdos · '+num(c.rechazada||0)+' rechazos · '+num(c.contraofertas||0)+' contraofertas · '+(w.circles||[]).length+' círculos</p>'+
 (roles.map(([k,u])=>esc(k)+' '+person(u)).join(' &nbsp; ')||'Asignación de turnos a las 05:30')+
 '<p class="hint">Acumulado desde la activación. Las contraofertas pueden acabar en acuerdo o rechazo. Un círculo conecta a tres o más personas mediante vínculos recíprocos de al menos tres días.</p>'
}
function social(a){
 const p=a.socialLife
 if(!p)return ''
 let s='<a href="estudio.html?uid='+encodeURIComponent(a.uid)+(tick?'&tick='+tick:'')+'">Auditar decisiones ↗</a><h3>Vínculos y aprendizaje</h3>'+line('Sociabilidad · curiosidad',[p.social,p.curiosity].map(num).join(' · '))
 if(a.age<18)s+=line('Seguridad percibida · '+p.mood,num(p.security)+' / 1')
 if(a.lastTeacher)s+='<p>Último docente en clase · '+(w.residents.some(r=>r.uid===a.lastTeacher)?person(a.lastTeacher):esc(a.lastTeacher))+'</p>'
 if(p.lessons||a.age>=5&&a.age<18)s+=line('Aprendizaje · clases individuales',num(p.schoolScore)+' / 1 · '+p.lessons)
 if(a.specialty||p.services)s+=line(a.specialty||'Servicios anteriores',(p.services||0)+' servicios acumulados')
 for(const [k,v] of Object.entries(p.options||{}))s+=line('Interés · '+k,num(v))
 if(p.dating)s+='<p>Noviazgo desde el día '+p.since+' '+person(p.dating)+'</p>'
 for(const [u,m] of Object.entries(p.carers))s+='<p>Cuidado recibido de '+person(u)+' · '+num(m)+' min</p>'
 for(const [u,x] of Object.entries(p.links).sort((a,b)=>b[1].strength-a[1].strength))
   s+='<div>'+person(u)+' '+x.days+' días de contacto · intensidad '+num(x.strength)+' · último día '+x.last+'</div>'
 const group=w.circles.find(g=>g.includes(a.uid))
 if(group)s+='<p>Círculo '+group.map(person).join(' ')+'</p>'
 for(const [k,items] of [['Recuerdos recientes',p.memory],['Hitos conservados',p.landmarks]]){
   if(items?.length)s+='<details><summary>'+k+'</summary>'+items.map(m=>'<p>Día '+m.day+' · '+esc(m.text)+'</p>').join('')+'</details>'
 }
 return s
}
async function dialogues(uid,nonce){
 try{
   const res=await fetch('dialogues?uid='+encodeURIComponent(uid)+'&tick='+w.tick)
   const rows=await res.json()
   if(version!==nonce)return
   $('dialogues').innerHTML=rows.map(r=>'<details><summary>'+stamp(r.day,r.minute)+' · '+esc(r.kind)+' · '+esc(r.status)+'</summary>'+
    person(r.source)+' → '+person(r.target)+'<p>'+esc(r.reason)+'</p>'+
    line('Iniciativa · apertura · umbral',[r.initiative,r.openness,r.threshold].map(num).join(' · '))+
    Object.entries(r.factors||{}).map(([u,x])=>line(u+' · sociabilidad, seguridad, curiosidad y vínculo',[x.social,x.security,x.curiosity,x.bond].map(num).join(' · ')+(x.recentRejection?' · rechazo reciente':''))).join('')+
    (r.kind==='asesoría'?line('Oferta · mínimo · presupuesto (UM)',[r.offer,r.reserve,r.budget].map(v=>num(v/100)).join(' · '))+line(r.counter?'Con contraoferta':'Sin contraoferta',r.status==='aceptada'?num(r.price/100)+' UM':'Sin pago'):'')+'</details>').join('')||'Sin intercambios registrados hasta este corte.'
 }catch{if(version===nonce)$('dialogues').textContent='Diálogos no disponibles.'}
}

function render(){
 pulse()
 const all=w.residents,children=all.filter(a=>a.age<18),adults=all.filter(a=>a.age>=18)
 const f=xs=>xs.filter(a=>a.sex==='F').length
 const eligible=children.filter(a=>a.attended!=null)
 $('totals').innerHTML=card('HABITANTES',all.length,w.homes.length+' hogares · '+(w.registry?.agents??all.filter(a=>a.id).length)+' BESA')+card('MENORES',children.length,f(children)+' niñas y adolescentes · '+(children.length-f(children))+' niños y adolescentes')+card('ADULTOS',adults.length,f(adults)+' mujeres · '+(adults.length-f(adults))+' hombres')+card('MAYORES DE 59',all.filter(a=>a.age>=60).length,w.homes.filter(h=>h.dueDay).length+' gestaciones en curso')
 $('totals').firstElementChild.id='band'
 const counts=levels.map(([a,b])=>{const xs=all.filter(r=>r.age>=a&&r.age<=b);return [f(xs),xs.length-f(xs)]})
 const max=Math.max(1,...counts.flat())
 $('bars').innerHTML=levels.map(([a,b,k],i)=>{
  const [x,y]=counts[i]
  return '<button data-stage="'+i+'" title="'+k+'" class="'+(stage===String(i)?'active':'')+'"><span class="side left">'+x+'<i style="width:'+x/max*70+'%"></i></span><span>'+k+'<br>'+(b===Infinity?'':a+'–'+b+' años')+'</span><span class="side right"><i style="width:'+y/max*70+'%"></i>'+y+'</span></button>'
 }).reverse().join('')
 $('note').textContent=(tick?'Escena archivada · Solo lectura. ':'Censo al instante de consulta. ')+w.totals.births+' nacimientos · '+w.totals.deaths+' fallecimientos · '+w.totals.weddings+' matrimonios acumulados.'+(eligible.length?' Cupos escolares de hoy · '+eligible.filter(a=>a.attended).length+' de '+eligible.length+'.':'')
 if(counts.slice(0,4).some(([x,y])=>x+y>=10&&(!x||!y)))$('note').textContent+=' Advertencia de muestreo · Hay etapas de la población inicial con un solo sexo. Evita comparar por sexo sin controlar la edad.'
 $('clock').textContent=stamp(w.day,w.minute)
 $('registry').hidden=!w.registry
 if(w.registry){
   const r=w.registry
   $('registry').innerHTML='<b>'+r.agents+' de '+all.length+' habitantes con agente BESA</b><span>'+r.workers+' en el registro laboral · '+(r.agents-r.workers)+' con actividades familiares</span><span>Cuidado en este minuto · '+(r.requests??0)+' solicitudes · '+(r.confirmed??0)+' atendidas</span>'
 }
}
function roster(){
 const term=$('term').value.trim().toLowerCase()
 const subset=w.residents.filter(a=>(
  (stage===''||a.age>=levels[stage][0]&&a.age<=levels[stage][1])&&
  (!$('sex').value||a.sex===$('sex').value)&&(!$('homes').value||a.home===+$('homes').value)&&
  (!term||(/^([crh])\d+$/.test(term)?[a.uid,'H'+a.home,a.id?'C'+a.id:''].includes(term.toUpperCase()):[a.role,a.category,a.stage].join(' ').toLowerCase().includes(term)))
 )).sort((a,b)=>a.home-b.home||a.age-b.age)
 $('group').textContent=subset.length+' personas en la selección'
 $('list').innerHTML=subset.map(a=>'<button data-uid="'+a.uid+'" class="'+(a.uid===selected?'active':'')+'"><b>'+a.uid+'</b>'+esc(a.category)+' · '+a.age+' años<span>H'+a.home+' · '+esc(a.role)+'</span></button>').join('')
 return subset
}
function link(a){return '<button data-uid="'+a.uid+'">'+a.uid+' · '+esc(a.category)+' · '+a.age+' años</button>'}
function line(k,v){return '<div class="track"><span>'+esc(k)+'</span><b>'+esc(v)+'</b></div>'}
async function show(uid){
 selected=uid
 const nonce=++version
 $('dialogues').textContent=uid?'Cargando…':'Selecciona una persona.'
 if(uid)dialogues(uid,nonce)
 const a=w.residents.find(a=>a.uid===uid)
 portrait(w,a,tick)
 roster()
 $('events').textContent=''
 $('before').textContent=''
 const args=new URLSearchParams()
 if(uid)args.set('uid',uid)
 if(tick)args.set('tick',tick)
 history.replaceState(null,'','?'+args)
 if(!a){
   $('detail').textContent=uid?'Esta persona no figura en el censo de este corte.':'Selecciona una persona.'
   if(!uid)return
 }else{
 const h=w.homes.find(h=>h.id===a.home),x=a.project
 let s='<div class="line"><small>'+a.uid+' · '+esc(a.stage.toUpperCase())+'</small>'+(a.id?'<a href="vida-red.html?id='+a.id+'&day='+w.day+'&minute='+w.minute+'">Auditar C'+a.id+' ↗</a>':(w.registry?'<small>BESA · HOGAR</small>':'<small>RUTINA FAMILIAR</small>'))+'</div>'
 s+='<h2>'+esc(a.category)+' · '+a.age+' años</h2><p>'+esc([a.role,h.name,h.rural?'Zona rural':'Casco urbano'].join(' · '))+'</p>'
 s+=line('Actividad',a.action||'Sin registro')+line('Próximo cumpleaños','Día '+a.birthday)
 if(a.gait)s+=line('Desplazamiento',a.gait)
 if(a.passage)s+=line('Paso ante '+a.yieldTo,a.passage)
 if(a.reason)s+=line('Motivo',a.reason)
 if(a.energy!=null)s+=line('Energía · hambre · conexión',[a.energy,a.hunger,a.connection].map(num).join(' · '))
 if(a.emotion)s+=line('Emoción',a.emotion)
 if(a.id)s+=line('Saldo',num(a.cash)+' UM')+line('Cuidado prestado hoy',a.careToday+' min')+line('Reputación del modelo',num(a.reputation??.5)+' / 1')
 else {
   s+=line('Cuidado recibido / meta diaria',(a.received??'—')+' / '+a.care+' min')
   if(a.message){
     const m=a.message
     s+='<h3>Última solicitud de cuidado</h3>'+line(m.initiative?'Iniciativa propia':'Turno propuesto',stamp(m.day,m.minute))+'<p><button data-uid="'+esc(m.from)+'">'+esc(m.from)+' ↗</button>'+esc(m.answer)+' · '+esc(m.key)+'</p>'
   }
 }
 if(a.school!=null&&a.age>=5&&(a.age<18||a.school+a.missed>0))s+=line('Escuela · con cupo / sin cupo',a.school+' / '+a.missed+' días')
 if(a.interest||a.path)s+=line('Trayectoria formativa',a.path||a.interest)
 if(a.skill!=null&&a.age>=5)s+=line('Habilidad acumulada',num(100*a.skill)+' / 100')
 if(a.experience)s+=line('Logros y resultados favorables / reveses',String(a.experience.success||0)+' / '+(a.experience.setbacks||0)+' · máximo 4')
 if(a.goal)s+='<h3>Objetivo personal</h3>'+esc(a.goal)
 if(x){
  s+='<h3>Plan de siete días</h3><p>'+esc(x.mode)+(x.peer?' · C'+x.peer:'')+' · '+x.done+' de '+x.target+' min · días '+x.day+'–'+(x.until-1)+'</p>'
  for(const [k,v] of Object.entries(x.scores).sort((a,b)=>b[1]-a[1]))s+=line(k,num(v))
  s+='<p class="hint">Puntuación al elegir el plan. El cuidado, la salud y las urgencias pueden aplazar su ejecución.</p>'
 }
 s+=social(a)
 const relatives=w.residents.filter(r=>r.home===a.home&&r.uid!==a.uid)
 s+='<h3>Hogar H'+h.id+'</h3>'+(relatives.map(link).join('')||'Sin otros residentes')
 if(h.dueDay)s+='<p>Nacimiento previsto para el día '+h.dueDay+'</p>'
 if(a.parents?.length)s+='<p>Progenitores registrados · '+a.parents.map(i=>'<button data-uid="'+i+'">'+i+'</button>').join('')+'</p>'
 const kids=w.residents.filter(r=>r.parents?.includes(a.uid))
 if(kids.length)s+='<p>Descendencia · '+kids.map(link).join('')+'</p>'
 if(a.partner)s+='<p>Pareja · C'+a.partner+'</p>'
 $('detail').innerHTML=s
 }
 $('before').textContent='Se muestran los 120 hitos más recientes disponibles al corte.'
 try{
   const log=await (await fetch('milestones?uid='+encodeURIComponent(uid)+'&tick='+w.tick)).json()
   if(nonce!==version)return
   $('events').innerHTML=log.map(([,d,m,k,text])=>'<p><b>'+stamp(d,m)+' · '+esc(k)+'</b>'+esc(text)+'</p>').join('')||'Aún no hay hitos registrados para esta persona.'
 }catch{if(nonce===version)$('events').textContent='Historial no disponible.'}
}
async function load(k='',fromLink=false){
 const nonce=++counter
 $('note').textContent='Consultando…'
 try{
  const r=await fetch('census'+(k?'?tick='+encodeURIComponent(k):''))
  if(!r.ok)throw Error('No se encuentra la escena. Usa Actualizar al presente.')
  const data=await r.json()
  if(nonce!==counter)return
  if(fromLink&&q.has('day')){
    const prior=data.frames.find(([,d,m])=>d<+q.get('day')||d===+q.get('day')&&m<=+q.get('minute'))
    if(!prior)throw Error('No hay escenas guardadas anteriores al corte solicitado. Usa Actualizar al presente.')
    return load(String(prior[0]))
  }
  w=data;tick=k
  $('frame').replaceChildren(new Option('Presente',''),...w.frames.map(([n,d,m])=>new Option(stamp(d,m),n)))
  $('frame').value=tick
  $('older').disabled=$('frame').selectedIndex>=$('frame').length-1
  $('newer').disabled=!tick
  $('map').hidden=!tick;$('map').href='campo.html?tick='+w.tick
  const home=fromLink?q.get('home'):$('homes').value
  $('homes').replaceChildren(new Option('Todos los hogares',''),...w.homes.map(h=>new Option('H'+h.id,h.id)))
  $('homes').value=home||''
  $('content').hidden=false
  render()
  if(selected&&!w.residents.some(a=>a.uid===selected)&&/^C\d+$/.test(selected)){
   const agent=w.residents.find(a=>a.id===+selected.slice(1))
   if(agent)selected=agent.uid
  }
  show(selected||roster()[0]?.uid)
 }catch(e){$('note').textContent=e.message;$('content').hidden=true}
}
function filter(){
 render()
 const a=roster(),uid=$('term').value.trim().toUpperCase()
 show(a.find(x=>x.uid===selected)?.uid||a[0]?.uid||(!stage&&!$('homes').value&&!$('sex').value&&/^[RC][0-9]+$/.test(uid)?uid:null))
}
$('bars').onclick=e=>{const b=e.target.closest('button');if(b){stage=stage===b.dataset.stage?'':b.dataset.stage;filter()}}
$('term').oninput=filter
$('homes').onchange=$('sex').onchange=filter
$('reset').onclick=()=>{stage=$('term').value=$('homes').value=$('sex').value='';filter()}
$('frame').onchange=e=>load(e.target.value)
$('older').onclick=()=>load($('frame').options[$('frame').selectedIndex+1].value)
$('newer').onclick=()=>load($('frame').options[$('frame').selectedIndex-1].value)
$('now').onclick=()=>load()
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-uid]')
 if(!b)return
 if(b.closest('#detail,#pulse,#dialogues')){stage=$('term').value=$('homes').value=$('sex').value='';render()}
 show(b.dataset.uid)
 if(innerWidth<850)$('detail').scrollIntoView({block:'start'})
})
load(q.get('tick')||'',true)
