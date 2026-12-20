// Aviso de cambios del lado del servidor. Dos casos:
// 1. Se publicó código nuevo (cambia X-Matuya-Build): la página vieja ya no
//    corresponde al servidor. Se avisa y se recarga sola tras una cuenta atrás.
// 2. Cambió el escenario en vivo (banderas del laboratorio): se avisa qué cambió.
import {flags as names} from './laboratory.js'

const $=id=>document.getElementById(id)
const WAIT=20

export function serverUpdates(initial,boot){
 const bar=$('serverUpdate'),text=$('serverUpdateText'),count=$('serverUpdateCount')
 let current=initial,timer=null,left=0,dismissed='',flags=boot.lab?.flags?{...boot.lab.flags}:null
 function open(title,detail,autoReload){
   bar.hidden=false
   bar.classList.remove('flash');void bar.offsetWidth;bar.classList.add('flash')
   text.innerHTML='<b>'+title+'</b>'+(detail?'<span>'+detail+'</span>':'')
   $('serverUpdateNow').hidden=!autoReload
   clearInterval(timer);count.textContent=''
   if(autoReload){
     left=WAIT
     const tick=()=>{
       count.textContent='Recarga en '+left+' s'
       if(left--<=0){clearInterval(timer);location.reload()}
     }
     tick();timer=setInterval(tick,1000)
   }else timer=setTimeout(()=>{bar.hidden=true},9000)
   document.title='● '+document.title.replace(/^● /,'')
 }
 $('serverUpdateNow').onclick=()=>location.reload()
 $('serverUpdateLater').onclick=()=>{
   clearInterval(timer);clearTimeout(timer);bar.hidden=true;dismissed=current
   document.title=document.title.replace(/^● /,'')
 }
 return {
   build(next){
     if(!next||!current){current=current||next||'';return}
     if(next===current||next===dismissed)return
     current=next
     open('Hay una versión nueva del servidor','El visor se actualiza para mostrar los cambios publicados.',true)
   },
   reload(reason){open(reason,'Se recarga el visor.',true)},
   state(w){
     const now=w.lab?.flags
     if(!now)return
     if(!flags){flags={...now};return}
     const changed=Object.keys(now).filter(k=>!!now[k]!==!!flags[k])
     flags={...now}
     if(!changed.length)return
     const list=changed.map(k=>(now[k]?'Se activó ':'Se desactivó ')+'«'+(names[k]||k)+'»')
     open('Cambió el escenario en el servidor',list.join(' · '),false)
   }
 }
}
