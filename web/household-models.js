import {character,signature} from './personajes.js'
import {trace,advance,ground} from './marchas.js'
export function householdModels(scene){
 const resident=new Map()
 let paused=false
 function update(w){
   if(!w.lab)return
   paused=w.paused
   const active=new Set()
   let seat=0
   for(const h of w.homes)for(const [i,r] of h.relatives.entries()){
     if(!r.uid||r.action==='En ruta escolar'||r.action==='Durmiendo'||(!r.action&&(w.minute<360||w.minute>=1200)))continue
     const school=w.humanRegistry?r.action==='En la escuela':r.attended&&w.minute>=420&&w.minute<720
     if(school&&w.life?.schoolPolicy)continue
     active.add(r.uid)
     let m=resident.get(r.uid)
     const n=school?seat++:i
     if(m?.signature!==signature(r)){
       if(m)scene.remove(m.root)
       m=character(r,true);resident.set(r.uid,m);scene.add(m.root)
       m.root.rotation.z=school?(n%2?.25:-.25):(i%2?-.48:.48)
     }
     // Compatibilidad con cortes históricos sin coordenadas individuales.
     const x=r.mapX??(school?14.6+(n%10)*.53:h.x-.58+(i%3)*.58)
     const y=r.mapY??(school?9.25-Math.floor(n/10)*.53:h.y-1.19-Math.floor(i/3)*.65)
     trace(m,r,x,y)
   }
   for(const [uid,m] of resident)if(!active.has(uid)){scene.remove(m.root);resident.delete(uid)}
 }
 function frame(view,camera,visible,people,now){
   for(const m of resident.values()){
     const g=m.root,moving=advance(m,now),size=view.pixels(g.position)
     g.position.z=ground(g.position.x,g.position.y)
     g.visible=people&&size>=6&&visible(g.position.clone().setZ(.5*g.scale.x).project(camera))
     if(g.visible){
       m.detail(size)
       if(size>=24)m.animate(paused?0:now,moving,m.person.gait==='Corriendo',false,false,false,m.person.action)
     }
   }
 }
 return {update,frame,models:()=>resident.values(),roots:()=>Array.from(resident.values(),m=>m.root)}
}
