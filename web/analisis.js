const $=id=>document.getElementById(id)
const fmt=(x,d=1)=>Number.isFinite(x)?x.toLocaleString('es-CO',{maximumFractionDigits:d}):'—'
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')
const option=(v,t)=>'<option value="'+v+'">'+esc(t)+'</option>'
const sum=(xs,k)=>xs.reduce((n,x)=>n+x[k],0)
const mean=(xs,k)=>xs.length&&xs.every(x=>Number.isFinite(x[k]))?sum(xs,k)/xs.length:null
const metrics={stress:['Estrés','/100'],cash:['Saldo','UM'],work:['Trabajo no pago','min'],gap:['Faltante','kg'],hunger:['Hambre','/100'],joy:['Alegría','/100'],energy:['Energía','/100'],care:['Cuidado','min'],sleep:['Sueño','min']}
const groupNames={zone:['Casco urbano','Área rural'],land:['Sin títulos','Una parcela','Varias parcelas']}
const cols=['Selección','Pueblo','Hogar','Persona']
let ledger=[],policies=[]
let now,world,history=[],chosen=0,agent=0,series=[],dataKey='',busy=false
$('metric').innerHTML=Object.entries(metrics).map(([k,[label]])=>option(k,label)).join('')
for(const o of $('period').options){o.value=o.text;o.text+=' días'}
function live(w){
 const homes=new Map(w.homes.map(h=>[h.id,{id:h.id,zone:+h.rural,other:h.relatives.length,gap:h.food?.missing??null,foodDay:h.food?.day,people:[],target:h.target,provided:h.provided,raw:h}]))
 for(const a of w.farmers)homes.get(a.home).people.push({id:a.id,cash:a.cash,age:a.age,titles:a.titles,stress:a.stress,hunger:a.hunger,energy:a.energy,joy:a.joy,emotion:a.emotion,reason:a.trigger,care:a.careToday,work:a.careToday+a.domesticToday,sleep:w.life?.people[a.id]?.rest,action:a.action,raw:a})
 return finish(w.day,homes,true)
}
function finish(day,homes,current=false){
 for(const h of homes.values()){
   h.titles=h.titles??sum(h.people,'titles')
   h.land=Math.min(h.titles,2)
   h.cash=h.cash??sum(h.people,'cash')
   h.stress=mean(h.people,'stress')
   h.work=sum(h.people,'work')
 }
 return {day,current,list:[...homes.values()],homes}
}
// Los tres CSV usan campos numéricos y etiquetas de texto. Se respetan comillas y saltos.
function csv(text){
 const rows=[];let row=[],field='',quoted=false
 for(let i=0;i<text.length;i++){
   const c=text[i]
   if(c==='"'){
     if(quoted&&text[i+1]==='"'){field+='"';i++}else quoted=!quoted
   }else if(!quoted&&(c===','||c==='\n')){
     row.push(field);field=''
     if(c==='\n'){rows.push(row);row=[]}
   }else if(c!=='\r')field+=c
 }
 if(field||row.length)rows.push([...row,field])
 const keys=rows.shift()||[]
 return rows.map(r=>Object.fromEntries(keys.map((k,i)=>[k,r[i]===''?null:r[i]])))
}
async function fetchData(path,json=false){
 const r=await fetch(path,{cache:'no-store'})
 if(!r.ok)throw Error('HTTP '+r.status)
 return json?r.json():csv(await r.text())
}
async function load(){
 if(busy)return
 busy=true;$('refresh').disabled=true
 $('note').textContent='Leyendo el mundo y los cortes diarios…'
 try{
   const w=await fetchData('live',true),sample=live(w)
   const end=w.day-Number(w.minute<1080),start=Math.max(1,end-Number($('period').value)+1)
   const key=[start,end,w.townRevision||0].join('-')
   if(key!==dataKey){
     const rows=end>0?await Promise.all(['hogares','personas','emociones'].map(t=>fetchData('history/'+t+'.csv?desde='+start+'&hasta='+end))):[[],[],[]]
     const [hs,ps,es]=rows,session=hs.at(-1)?.sesion
     const frames=new Map(),emotions=new Map()
     for(const e of es)if(e.sesion===session)emotions.set(e.paso+'-'+e.agente,e)
     for(const h of hs)if(h.sesion===session){
       if(!frames.has(h.dia))frames.set(h.dia,new Map())
       frames.get(h.dia).set(+h.hogar,{id:+h.hogar,zone:sample.homes.get(+h.hogar)?.zone,other:+h.otros,gap:h.faltante_kg===null?null:+h.faltante_kg,cash:+h.saldo_um,titles:+h.titulos,provided:+h.cuidado_min,target:+h.meta_min,people:[],tick:h.paso})
     }
     for(const p of ps)if(p.sesion===session){
       const h=frames.get(p.dia)?.get(+p.hogar)
       if(!h||h.tick!==p.paso)continue
       const e=emotions.get(p.paso+'-'+p.agente)
       h.people.push({id:+p.agente,age:+p.edad,cash:+p.saldo_um,titles:+p.titulos,stress:e?+e.estres:null,joy:e?+e.alegria:null,emotion:e?.emocion,reason:e?.motivo,hunger:+p.hambre,energy:+p.energia,sleep:p.sueno_min===null?null:+p.sueno_min,care:+p.cuidado_min,work:+p.domestico_min + +p.cuidado_min})
     }
     history=Array.from(frames,([d,m])=>finish(+d,m)).sort((a,b)=>a.day-b.day)
     dataKey=key
   }
   if(w.lab?.dynamics){
     const daily=await fetchData('history/movilidad.csv?desde='+Math.max(1,start)+'&hasta='+w.day)
     const wealth=await fetchData('history/patrimonio.csv?desde='+Math.max(1,start)+'&hasta='+w.day)
     const joined=new Map(wealth.map(r=>[[r.sesion,r.paso,r.hogar].join('-'),r]))
     ledger=daily.filter(r=>r.sesion===daily.at(-1)?.sesion).map(r=>({...r,...joined.get([r.sesion,r.paso,r.hogar].join('-'))}))
     policies=await fetchData('policy',true)
   }
   now=sample;world=w
   const day=$('day').value
   $('day').innerHTML=option('','Ahora')+history.slice().reverse().map(t=>option(t.day,'Día '+t.day+' · 18 h')).join('')
   if(history.some(t=>t.day===+day))$('day').value=day
   $('clock').textContent='Día '+w.day+' · '+[Math.floor(w.minute/60),w.minute%60].map(x=>String(x).padStart(2,'0')).join(':')+(w.paused?' · En pausa':' · En marcha')
   render()
 }catch(e){$('note').textContent='No se pudo actualizar. '+e.message+' · Vuelve a intentarlo.';console.error(e)}
 finally{busy=false;$('refresh').disabled=false}
}
function subset(frame){
 return frame.list.filter(h=>['zone','land'].every(k=>$(k).value===''||h[k]===+$(k).value))
}
function aggregate(hs){
 const ps=hs.flatMap(h=>h.people)
 const values=hs.map(h=>h.cash).sort((a,b)=>a-b),total=values.reduce((a,b)=>a+b,0)
 const gini=total?values.reduce((n,x,i)=>n+(2*i+1-values.length)*x,0)/(total*values.length):null
 return {n:hs.length,count:ps.length,gini,ps,...Object.fromEntries(Object.keys(metrics).map(k=>[k,mean(k==='gap'?hs:ps,k)]))}
}
function render(){
 if(!now)return
 const t=history.find(x=>x.day===+$('day').value)||now
 const hs=subset(t),s=aggregate(hs)
 const sort=$('sort').value
 hs.sort((a,b)=>sort==='id'||sort==='cash'?a[sort]-b[sort]:(b[sort]??-1)-(a[sort]??-1)||a.id-b.id)
 const h=hs.find(h=>h.id===chosen)||hs[0]
 $('note').textContent=(t.current?'Instantánea del paso '+world.tick:'Día '+t.day+' · Corte de las 18 h')+'  /  '+s.count+' en registro laboral · '+sum(hs,'other')+' familiares · '+s.n+' hogares  /  '+history.length+' cortes disponibles'
 $('content').hidden=!h;$('export').disabled=!h||!history.length
 if(!h){$('note').textContent+=' · No hay hogares con esta combinación.';return}
 chosen=h.id
 const a=h.people.find(a=>a.id===agent)||h.people[0]
 agent=a?.id||0
 const k=$('metric').value
 const hints={stress:'Media por agente',cash:'UM por agente',work:'Minutos por agente',gap:'kg por hogar',hunger:'Media por agente'}
 $('cards').innerHTML=Object.keys(hints).map(key=>'<button data-key="'+key+'" aria-pressed="'+(key===k)+'">'+metrics[key][0]+'<span class="value">'+fmt(s[key],key==='gap'?3:1)+'</span>'+hints[key]+'</button>').join('')
 const counts=new Map()
 for(const p of s.ps){
   const label=(t.current?p.action:p.emotion)||'Sin registro'
   counts.set(label,(counts.get(label)||0)+1)
 }
 const bars=[...counts].sort((a,b)=>b[1]-a[1])
 if(bars.length>7)bars.splice(6,Infinity,['Otras',bars.slice(6).reduce((s,b)=>s+b[1],0)])
 $('distribution').textContent=t.current?'Actividad actual':'Emociones al cierre'
 $('bars').innerHTML=bars.map(([name,n])=>'<div class="bar"><span>'+esc(name)+'</span><i><b style="width:'+100*n/s.count+'%"></b></i><strong>'+n+'</strong></div>').join('')
 $('barNote').textContent='Agentes en la selección · Gini de saldos familiares '+fmt(s.gini,3)
 const group=$('group').value
 $('summary').innerHTML=table(['Grupo','Hogares','Registro laboral','UM/persona','Estrés','Trabajo min/persona','Faltante kg/hogar','Gini'],groupNames[group].map((name,i)=>{
   const v=aggregate(hs.filter(x=>x[group]===i))
   return row(['<button data-group="'+i+'">'+name+'</button>',v.n,v.count,fmt(v.cash),fmt(v.stress),fmt(v.work),fmt(v.gap,3),fmt(v.gini,3)])
 }).join(''))
 $('homes').innerHTML=table(['Hogar','Zona','Títulos','Saldo UM','Estrés','Trabajo min','Falta kg'],hs.map(x=>row(['<button>H'+x.id+'</button>',x.zone?'Rural':'Centro',x.titles,fmt(x.cash),fmt(x.stress),x.work,fmt(x.gap,3)],x.id)).join(''))
 $('home').innerHTML=hs.map(x=>option(x.id,'H'+x.id)).join('');$('home').value=chosen
 $('family').textContent='Hogar '+chosen
 $('houseInfo').textContent=h.people.length+' en registro laboral · '+h.other+' familiares · '+h.provided+' de '+h.target+' min de cuidado · '+fmt(h.cash)+' UM'+(h.raw?.debt!=null?' · Deuda '+fmt(h.raw.debt)+' UM':'')+(h.foodDay?' · Alimentos del día '+h.foodDay:'')
 $('members').innerHTML=h.people.map(p=>'<button class="'+(p===a?'active':'')+'" data-agent="'+p.id+'">C'+p.id+'</button>').join('')
 $('person').innerHTML=a?'<h2>C'+agent+' · '+a.age+' años</h2>'+(a.raw?'<p>'+esc(a.raw.role)+' · '+esc(a.action)+' · '+esc(a.raw.reason)+'</p>':'')+'<p>'+esc(a.emotion||'Sin emoción registrada')+' · '+esc(a.reason)+'</p><dl>'+Object.entries({'Saldo':fmt(a.cash)+' UM','Parcelas propias':a.titles,'Estrés':fmt(a.stress),'Alegría':fmt(a.joy),'Hambre':fmt(a.hunger),'Energía':fmt(a.energy),'Cuidado':a.care+' min','Trabajo doméstico':(a.work-a.care)+' min','Sueño':fmt(a.sleep)+' min','Trabajo no pago':a.work+' min'}).map(([l,v])=>'<div><dt>'+l+'</dt><dd>'+v+'</dd></div>').join('')+'</dl>':'Sin agente activo'
 if(a)$('person').insertAdjacentHTML('afterbegin','<a style="color:#08785c;font-weight:bold" href="vida-red.html?id='+agent+'&day='+t.day+'&minute='+(t.current?world.minute:1080)+'">Auditar red de vida ↗</a>')
 const events=t.current?world.lab?.events.filter(e=>e.home===chosen||agent&&e.agent===agent).slice(0,6):[]
 $('events').hidden=!events?.length
 $('log').innerHTML=(events||[]).map(e=>'<p>Día '+e.day+' · '+esc(e.kind)+' · '+esc(e.text)+'</p>').join('')
 series=history.map(d=>{
   const selected=aggregate(subset(d)),v=d.homes.get(chosen),p=v?.people.find(a=>a.id===agent)
   return {day:d.day,n:selected.n,count:selected.count,values:[selected[k],aggregate(d.list)[k],v?aggregate([v])[k]:null,k==='gap'?null:p?.[k]]}
 })
 chart(k,t)
 extended(t,h,a)
}
function row(values,id){return '<tr'+(id?' data-id="'+id+'" class="'+(id===chosen?'active':'')+'"':'')+'>'+values.map(v=>'<td>'+v+'</td>').join('')+'</tr>'}
function table(head,rows){return '<table><thead><tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows+'</tbody></table>'}
function chart(k,t){
 const root=$('chart'),[label,unit]=metrics[k],digits=k==='gap'?3:1
 $('title').textContent=label+' · '+unit
 $('third').textContent='H'+chosen
 $('fourth').hidden=k==='gap'||!agent;$('fourth').textContent='C'+agent
 $('comparison').textContent='Cortes diarios de las 18 h · Selecciona un punto para ver ese día.'
 const vs=series.flatMap(r=>r.values).filter(Number.isFinite)
 if(!vs.length){root.textContent='Todavía no hay cortes diarios para este indicador.';$('readout').textContent='';return}
 const W=Math.max(300,root.clientWidth),H=220,L=49,R=W-14,B=189
 const min=Math.min(...vs),max=Math.max(...vs),pad=(max-min)*.08||1
 const lo=Math.max(0,min-pad),hi=max+pad
 const first=series[0].day,last=series.at(-1).day
 const x=d=>first===last?(L+R)/2:L+(d-first)/(last-first)*(R-L)
 const y=v=>B-(v-lo)/(hi-lo)*(B-12)
 const labels=['Selección','Pueblo','H'+chosen,'C'+agent]
 const colors=['#08785c','#83979a','#b66a14','#825599']
 let svg='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Tendencia diaria de '+label+'">'
 for(let i=0;i<=4;i++){
   const v=lo+(hi-lo)*i/4
   svg+='<path d="M'+L+' '+y(v)+' H'+R+'" stroke="#e1e8df"/><text x="'+(L-6)+'" y="'+(y(v)+4)+'" text-anchor="end" font-size="11" fill="#586e68">'+fmt(v,digits)+'</text>'
 }
 const stride=Math.ceil(series.length/(W<480?5:8))
 series.forEach((d,i)=>{if(i%stride===0)svg+='<text x="'+x(d.day)+'" y="209" font-size="11" text-anchor="middle" fill="#586e68">D'+d.day+'</text>'})
 for(const j of [1,2,3,0]){
   let path='',prev=-2
   for(const d of series){
     const v=d.values[j]
     if(!Number.isFinite(v))continue
     path+=(prev===d.day-1?'L':'M')+x(d.day)+' '+y(v)+' '
     prev=d.day
     svg+='<circle cx="'+x(d.day)+'" cy="'+y(v)+'" r="'+(series.length<=30?2.5:1.4)+'" fill="'+colors[j]+'"/>'
   }
   if(path)svg+='<path d="'+path+'" fill="none" stroke="'+colors[j]+'" stroke-width="'+(j===0?3:1.8)+'" '+(j===1?'stroke-dasharray="4 3"':'')+'/>'
 }
 root.innerHTML=svg+'<path id="guide" stroke="#243e32" stroke-dasharray="3 4"/></svg>'
 function read(d){
   $('guide').setAttribute('d','M'+x(d.day)+' 8 V'+B)
   $('readout').textContent='Día '+d.day+'  ·  '+labels.map((v,j)=>j===3&&(k==='gap'||!agent)?'':v+' '+fmt(d.values[j],digits)).filter(Boolean).join('   /   ')
 }
 function near(e){
   const target=(e.clientX-root.getBoundingClientRect().left)*W/root.clientWidth
   return series.reduce((a,b)=>Math.abs(x(a.day)-target)<Math.abs(x(b.day)-target)?a:b)
 }
 const baseline=series.find(d=>!t.current&&d.day===t.day)||series.at(-1)
 read(baseline)
 root.onpointermove=e=>read(near(e))
 root.onpointerleave=()=>read(baseline)
 root.onclick=e=>{$('day').value=near(e).day;render()}
}
for(const key of ['zone','land','day','group','sort','metric'])$(key).onchange=render
$('period').onchange=load
$('refresh').onclick=load
$('reset').onclick=()=>{for(const id of ['zone','land','day'])$(id).value='';chosen=agent=0;$('metric').value='stress';$('sort').value='gap';$('group').value='land';$('period').value='30';load()}
$('home').onchange=()=>{chosen=+$('home').value;render();$('homes').querySelector('tr.active')?.scrollIntoView({block:'nearest'})}
$('cards').onclick=e=>{const b=e.target.closest('button');if(b){$('metric').value=b.dataset.key;render()}}
$('summary').onclick=e=>{const b=e.target.closest('button');if(b){const sel=$($('group').value);sel.value=sel.value===b.dataset.group?'':b.dataset.group;render()}}
$('members').onclick=e=>{if(e.target.dataset.agent){agent=+e.target.dataset.agent;render()}}
$('homes').onclick=e=>{
 const tr=e.target.closest('tr[data-id]')
 if(tr){chosen=+tr.dataset.id;const top=$('homes').scrollTop;render();$('homes').scrollTop=top;if(innerWidth<1050)$('family').scrollIntoView({block:'start'})}
}
$('export').onclick=()=>{
 const k=$('metric').value
 const rows=[['dia','hora','zona','tenencia','hogares','agentes','indicador','unidad','seleccion','pueblo','hogar','valor_hogar','persona','valor_persona'],...series.map(d=>[d.day,18,...['zone','land'].map(id=>$(id).selectedOptions[0].text),d.n,d.count,...metrics[k],d.values[0],d.values[1],chosen,d.values[2],k==='gap'?'':agent,d.values[3]])]
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob(['\uFEFF'+rows.map(r=>r.join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}))
 a.download='matuya-'+k+'-H'+chosen+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
let width
new ResizeObserver(()=>{if(now&&width!==$('chart').clientWidth){width=$('chart').clientWidth;render()}}).observe($('chart'))
load()

async function trials(){
 try{
  const {base,trials}=await fetchData('analisis.json',true)
  const homes=[...new Set(trials.filter(r=>r.ambito==='home'&&+r.grupo).map(r=>+r.grupo))].sort((a,b)=>a-b)
  $('trialGroup').innerHTML=option('total','Todos los casos')+option('comunal','Parcelas comunales')+option('centro','Titular del casco urbano')+homes.map(id=>option(id,'Hogar H'+id)).join('')
  $('base').textContent='Referencia clásica de '+base.days+' días en una copia independiente. Promedios diarios de '+fmt(base.harvest)+' kg cosechados y '+fmt(base.wages)+' UM en jornales. Mediana de las medianas diarias de cuidado de '+fmt(base.care)+' min por agente.'
  function draw(){
   const group=$('trialGroup').value
   const rows=trials.filter(r=>group==='total'?r.ambito==='total':r.ambito===(+group?'home':'area')&&r.grupo===group)
   const modes={A:'Global',B:'Observación',C:'Con avisos'}
   const num=x=>x===''?'—':fmt(+x)
   $('trialTable').innerHTML=table(['Semilla','Información','Reales','Sin verificar','Mediana min','P90 min','Falsas verificadas','Avisos repetidos'],rows.map(r=>row([+r.semilla,r.modo+' · '+modes[r.modo],+r.reales,+r.sin_verificar,num(r.mediana_respuesta),num(r.p90_respuesta),r.falsas_verificadas+' / '+r.falsas,num(r.avisos_repetidos)])).join(''))
  }
  $('trialGroup').onchange=draw;draw();$('trials').hidden=false
 }catch(e){$('trials').hidden=false;$('trials').textContent='Resumen experimental no disponible.'}
}
trials()

function extended(t,h,a){
 const l=world.lab,d=l?.dynamics
 $('extended').hidden=!d||!t.current
 if($('extended').hidden)return
 const pop=world.farmers,by=new Map(pop.map(p=>[p.id,p]))
 const p=l.people[agent],origin=d.origin[agent]
 $('ego').textContent='Red de C'+agent
 const ids=[...new Set([...h.people.map(f=>f.id),...pop.filter(f=>origin&&d.origin[f.id]===origin).map(f=>f.id),...Object.keys(d.tensions).filter(k=>k.startsWith(agent+'-')).map(k=>+k.split('-')[1]),...(p?.contacts||[])])].filter(i=>i!==agent&&by.has(i)).slice(0,20)
 let lines='',nodes=''
 ids.forEach((i,j)=>{
   const f=by.get(i),angle=Math.PI*2*j/ids.length,x=255+210*Math.cos(angle),y=165+135*Math.sin(angle)
   const key=agent+'-'+i,bond=p?.ties?.[i]
   const family=f.home===chosen||origin&&d.origin[i]===origin
   const friend=bond?.days>=3&&world.day-bond.last<=30
   const color=d.tensions[key]?'#cf622c':family?'#2868a3':friend?'#078456':'#647b75'
   const subtitle=(d.partners[agent]===i?'Cónyuge · ':'')+'H'+f.home+' · '+(bond?.days||0)+' días de encuentro · Confianza técnica '+fmt(l.trust[key],2)
   lines+='<line x1="255" y1="165" x2="'+x+'" y2="'+y+'" stroke="'+color+'" stroke-width="'+(family||friend?3:1.3)+'"/>'
   nodes+='<g data-peer="'+i+'" role="button" tabindex="0" style="cursor:pointer"><title>'+subtitle+'</title><rect x="'+(x-22)+'" y="'+(y-14)+'" width="44" height="28" rx="12" fill="'+color+'"/><text x="'+x+'" y="'+(y+4)+'">C'+i+'</text></g>'
 })
 $('net').innerHTML='<svg viewBox="0 0 510 335" text-anchor="middle" fill="white" font-size="13">'+lines+nodes+'<circle cx="255" cy="165" r="26" fill="#133f34"/><text x="255" y="169">C'+agent+'</text></svg>'
 function move(e){
   const i=+e.target.closest('[data-peer]')?.dataset.peer
   if(!by.has(i))return
   $('land').value=$('zone').value='';agent=i;chosen=by.get(i).home;render()
 }
 $('net').onclick=move
 $('net').onkeydown=e=>{if(e.key==='Enter')move(e)}
 $('relations').textContent='C'+agent+' · '+(d.influence[agent]||0)+' destinatarios de avisos acertados · '+(d.partners[agent]?'Pareja C'+d.partners[agent]:'Sin pareja registrada')
 $('censusD').textContent=d.births+' nacimientos · '+d.deaths+' fallecimientos · '+d.weddings+' matrimonios · '+Object.keys(d.tensions).length+' conflictos activos'
 const bands=d.ecv.bands.map((label,j)=>row([label,fmt(100*pop.filter(a=>[30,45,60].filter(n=>a.age>=n).length===j).length/pop.length)+' %',fmt(100*d.ecv.weights[j])+' %']))
 $('ageChart').innerHTML=table(['Edad','Mundo','ECV'],bands.join(''))
 $('socialD').textContent=d.swaps.length+' intercambios de residencia · '+new Set(pop.filter(f=>f.titles&&now.homes.get(f.home).zone).map(f=>f.home)).size+' hogares rurales con título'
 $('changes').textContent=d.days?'Último cierre · '+d.up+' subieron de quintil · '+d.down+' bajaron · '+d.low+' bajo el umbral de '+fmt(d.line)+' UM por residente':'Primer corte a las 18 h'
 if(d.share!=null)$('changes').textContent+=' · El 20 % superior posee el '+fmt(d.share*100)+' % del patrimonio neto estimado.'
 const rows=ledger.filter(r=>+r.hogar===chosen).slice(-10).reverse()
 $('trajectory').innerHTML=rows.length?table(['Hogar','Día','UM/persona','Quintil','Deuda UM','Por cobrar UM','Días bajo umbral','Racha','Patrimonio UM'],rows.map(r=>row(['H'+chosen,r.dia,fmt(+r.saldo_neto_persona),'Q'+r.anterior+' → Q'+r.quintil,fmt(+r.deuda),fmt(+r.por_cobrar),r.dias_bajos,r.racha_dias??"—",fmt(+r.patrimonio_um)])).join('')):''
 const sel=$('effectGroup'),prior=sel.value
 sel.innerHTML=Object.keys(policies[0]?.effects||{}).map(k=>option(k,k)).join('')
 if(policies.length)sel.value=prior||'total'
 sel.onchange=()=>{
   $('policyTable').innerHTML=policies.length?table(['Semilla','Hogares','Δ Saldo UM','Δ Faltante kg','Δ Cuidado min','Δ Estrés','Más saldo','Menos saldo','Gasto total'],policies.map(r=>{
    const v=r.effects[sel.value];return v?row([r.seed,v.n,fmt(v.balance.mean,2),fmt(v.missing.mean,3),fmt(v.care.mean),fmt(v.stress.mean,3),v.balance.positive,v.balance.negative,fmt(r.spent)]):''
   }).join('')):'Aún no hay réplicas completas.'
 }
 sel.onchange()
}
