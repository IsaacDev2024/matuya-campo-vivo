const $=id=>document.getElementById(id)
const labels={assembly:'Asamblea semanal',farm:'Venta en finca',fair:'Mercado campesino',association:'Acopio asociativo'}
const num=n=>n.toLocaleString('es-CO',{maximumFractionDigits:1})
export function vereda(boot,edit){
 $('ruralTab').hidden=!boot.rural
 if(!boot.rural)return ()=>{}
 $('canal').onchange=e=>edit({op:'canal',value:+e.target.value})
 const blocks=boot.society.groups.map((g,group)=>{
   const box=document.createElement('div')
   box.className='routeBox'
   const name=document.createElement('b'),choices=document.createElement('select'),info=document.createElement('small')
   name.textContent=g.name
   choices.setAttribute('aria-label','Canal comercial de '+g.name)
   for(const [id,text] of Object.entries(labels))choices.add(new Option(text,id))
   choices.onchange=e=>edit({op:'channel',group,value:e.target.value})
   box.append(name,choices,info);$('channels').append(box)
   return {choices,info}
 })
 return w=>{
   const r=w.rural
   if($('ruralPanel').hidden)return
   $('canal').value=r.limit
   $('waterMeter').max=r.capacity
   $('waterMeter').value=r.stored
   $('waterSupply').textContent=r.stored+' de '+r.capacity+' turnos en reserva · '+r.used+' usados hoy'
   const wait=w.plots.flatMap((z,i)=>z.blocked?['P'+(i+1)]:[])
   $('waiting').textContent=wait.length?'En espera · '+wait.join(', '):'Sin parcelas en espera de riego'
   $('patio').textContent=num(r.garden)+' kg de autoconsumo · '+num(r.domestic/60)+' h de cocina y huerta · '+r.familyTasks+' tareas en fincas de familiares'
   $('unmetFood').textContent=w.homes.some(h=>h.food)?w.homes.filter(h=>h.food?.missing>0).length+' de '+w.homes.length+' hogares con faltantes al último cierre':'El primer balance se calcula a las 17:00'
   r.channels.forEach((c,i)=>{
     const {choices,info}=blocks[i]
     choices.value=c.policy
     const votes=c.policy==='assembly'?(c.assembly?'Día '+c.assembly+' · '+Object.entries(c.votes).map(([k,v])=>labels[k]+' '+v).join(' · '):'Primera votación a las 06:00'):'Decisión manual'
     info.textContent=labels[c.route]+'\n'+votes+'\n'+num(c.net)+' UM netas · '+num(c.fees)+' UM de costos · '+num(c.loss)+' kg de merma'
   })
 }
}
