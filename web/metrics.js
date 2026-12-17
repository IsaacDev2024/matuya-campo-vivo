const $=id=>document.getElementById(id)
const fmt=n=>n.toLocaleString('es-CO',{maximumFractionDigits:2})
function size(bytes){
 const unit=bytes<1048576?0:bytes<1073741824?1:2
 return fmt(bytes/1024**(unit+1))+' '+['KiB','MiB','GiB'][unit]
}
const btn=$('resourceButton')
function bar(id,value,caption){
 const line=$(id)
 line.querySelector('span').textContent=caption
 const track=line.querySelector('i')
 track.style.width=Math.min(100,Math.max(0,value))+'%'
 track.style.background=value>=90?'#b73926':value>=75?'#d59022':'#24866a'
}
function show(m){
 $('resourceData').hidden=false
 const limits=$('containerCpu').previousElementSibling
 limits.textContent=m.container.cpuLimited===false&&m.container.memoryLimited===false?'Docker · Sin cuotas de CPU ni RAM':'Simulación · Docker'
 $('resourceBrief').textContent='CPU '+fmt(m.host.cpu)+' % · RAM '+fmt(100*m.host.used/m.host.total)+' %'
 for(const key of ['container','host']){
   const part=m[key]
   bar(key+'Cpu',part.cpu,fmt(part.cpu)+' % de '+part.cores+' CPU')
   bar(key+'Ram',100*part.used/part.total,size(part.used)+' / '+size(part.total))
 }
 bar('dataDisk',100*m.disk.used/m.disk.total,size(m.disk.free)+' libres de '+size(m.disk.total))
 $('resourceTrail').replaceChildren(...m.series.map(n=>{
   const col=document.createElement('i')
   col.style.height=Math.min(100,Math.max(3,n))+'%'
   col.title=fmt(n)+' %'
   return col
 }))
 $('simRate').textContent=m.paused?'En pausa':fmt(m.rate)+' de '+fmt(m.target)+' min/s'
 $('resourceInfo').textContent=m.agents+' agentes · Paso '+fmt(m.tick)+' · Historial '+size(m.disk.history)
 $('resourceTime').textContent='Actualizado a las '+new Date().toLocaleTimeString('es-CO')+' · Cada 5 s'
 const warnings=[]
 if(!m.engineOK)warnings.push('Revisar BESA')
 if(!m.historyOK)warnings.push('Revisar historial')
 if(m.disk.free/m.disk.total<.1)warnings.push('Poco espacio libre')
 if(m.host.used/m.host.total>.9)warnings.push('Memoria del servidor alta')
 if(m.container.used/m.container.total>.9)warnings.push('Memoria del contenedor alta')
 if(!m.paused&&m.rate===0)warnings.push('Reloj sin avance en la última muestra')
 $('resourceWarning').textContent=warnings.join(' · ')
 btn.classList.toggle('warning',warnings.length>0)
}
const archived=new URLSearchParams(location.search).has("tick")
if(archived)btn.hidden=true
let busy=false
async function refresh(){
 if(archived||document.hidden||busy)return
 busy=true
 try{
   const res=await fetch('metrics',{cache:'no-store',signal:AbortSignal.timeout(4500)})
   if(res.status===404){btn.hidden=true;clearInterval(timer);return}
   if(!res.ok)throw Error()
   show(await res.json())
 }catch{
   $('resourceData').hidden=true
   $('resourceBrief').textContent='Sin datos'
   $('resourceTime').textContent='Sin muestra reciente. Reintentando…'
 }finally{busy=false}
}
const timer=setInterval(refresh,5000)
document.addEventListener('visibilitychange',refresh)
refresh()
