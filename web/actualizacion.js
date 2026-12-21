// Una cuenta atrás por transición. Al aplazar, la acción queda disponible sin
// que una respuesta repetida o una segunda revisión reinicien el temporizador.
const $=id=>document.getElementById(id)
const WAIT=20000
export function serverUpdates(initial,boot,refresh=()=>location.reload(),names={}){
 const bar=$('serverUpdate'),text=$('serverUpdateText'),count=$('serverUpdateCount')
 const now=$('serverUpdateNow'),later=$('serverUpdateLater')
 let current=initial,deadline=0,timer,closing=false,layout=false,flags={...boot.lab?.flags}
 function close(){
   clearTimeout(timer);bar.hidden=true
   document.title=document.title.replace(/^● /,'')
 }
 function open(title,detail){
   const b=document.createElement('b'),span=document.createElement('span')
   b.textContent=title;span.textContent=detail
   text.replaceChildren(b,span)
   bar.hidden=false;bar.classList.remove('flash');void bar.offsetWidth;bar.classList.add('flash')
   document.title='● '+document.title.replace(/^● /,'')
 }
 function apply(){
   if(closing)return
   closing=true;clearTimeout(timer);refresh()
 }
 function tick(){
   const left=Math.ceil((deadline-Date.now())/1000)
   if(left<=0)return apply()
   count.textContent='Recarga en '+left+' s'
   timer=setTimeout(tick,1000)
 }
 function schedule(title){
   if(deadline||closing)return
   clearTimeout(timer)
   open(title,'Se conservarán la cámara y la parcela elegida.')
   now.hidden=later.hidden=false
   later.setAttribute('aria-label','Aplazar la actualización')
   deadline=Date.now()+WAIT
   tick()
 }
 now.onclick=apply
 later.onclick=()=>{
   if(!deadline)return close()
   clearTimeout(timer);bar.classList.add('pending')
   count.textContent='';later.hidden=true
   now.textContent='Actualizar mapa'
 }
 return {
   get pending(){return layout},
   build(next){
     if(!next||!current){current=current||next||'';return}
     if(next===current)return
     current=next
     schedule('Hay una versión nueva del servidor')
   },
   reload(reason){
     layout=true
     schedule(reason)
   },
   state(w){
     const next=w.lab?.flags
     if(!next||deadline)return
     const changed=Object.keys(next).filter(k=>!!next[k]!==!!flags[k])
     flags={...next}
     if(!changed.length)return
     const list=changed.map(k=>(next[k]?'Se activó ':'Se desactivó ')+'«'+(names[k]||k)+'»')
     clearTimeout(timer)
     open('Cambió el escenario en el servidor',list.join(' · '))
     now.hidden=true
     timer=setTimeout(close,9000)
   }
 }
}
