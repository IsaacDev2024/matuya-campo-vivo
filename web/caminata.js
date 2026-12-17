import * as T from 'three'
import {places} from './territory.js'
const $=id=>document.getElementById(id)

export function interaction(canvas,view,inspect,choose){
 let action=null
 function use(){
   if(!action)return
   if(document.pointerLockElement)document.exitPointerLock()
   action()
 }
 $('use').onclick=use
 window.addEventListener('keydown',e=>{
   if($('foot').hidden||e.repeat||e.code!=='KeyE'||e.altKey||e.ctrlKey||e.metaKey||
     document.querySelector('dialog[open]')||e.target.matches('input,select,textarea'))return
   e.preventDefault();use()
 })
 return (camera,state,roots,plots)=>{
   if($('foot').hidden||!state)return
   const eye=camera.position,dir=camera.getWorldDirection(new T.Vector3())
   let best=Infinity,label='Acércate',fn=null
   function test(pos,radius,limit,name,callback){
     const delta=pos.sub(eye),depth=delta.dot(dir)
     if(depth<0||depth>limit)return
     const offset=delta.addScaledVector(dir,-depth).length()
     if(offset>radius+.09*depth)return
     const score=depth-radius+offset
     if(score<best){best=score;fn=callback;label=name}
   }
   if(state.lab){
     for(const root of roots()){
       if(!root.visible)continue
       const p=root.position.clone();p.z+=.55*root.scale.x
       test(p,.46,4.2,'Ver '+root.userData.uid,()=>inspect(root.userData.uid))
     }
     if(!fn)for(const h of state.homes)test(new T.Vector3(h.x,h.y,.65),1,4.1,'Hogar H'+h.id,()=>inspect(null,h.id))
   }
   const panel=fn=>{if(document.body.classList.contains('expanded'))$('expand').click();fn()}
   for(const p of places)test(new T.Vector3(p.x,p.y,1),1.78,5.6,p.name,()=>panel(()=>view.open(p,false)))
   if(!fn&&dir.z<-.08){
     const spot=eye.clone().addScaledVector(dir,-eye.z/dir.z)
     if(spot.distanceTo(eye)<5){
       const i=plots.findIndex(p=>Math.abs(spot.x-p.center.x)<1.91&&Math.abs(spot.y-p.center.y)<1.85)
       if(i>=0){fn=()=>panel(()=>choose(i));label='Parcela P'+(i+1)}
     }
   }
   action=fn
   $('use').disabled=!fn
   if($('use').textContent!=='E · '+label)$('use').textContent='E · '+label
 }
}
