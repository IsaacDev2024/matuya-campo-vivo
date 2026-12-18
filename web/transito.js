import {ambulanceRoute,bays,parkingPosts,roadMotion} from './ruta-vial.js'
import * as T from 'three'
import {colectivo,vehiculo} from './movilidad.js'
import {character} from './personajes.js'

const cube=new T.BoxGeometry(),paint=new Map()
function block(g,color,x,y,z,w,d,h,geometry=cube){
 if(!paint.has(color))paint.set(color,new T.MeshStandardMaterial({color}))
 const obj=new T.Mesh(geometry,paint.get(color))
 obj.position.set(x,y,z);obj.scale.set(w,d,h);g.add(obj)
 return obj
}
// Se agrupan una sola vez las piezas que se mueven como un cuerpo rígido.
// Un lote para la carrocería y otro para ruedas y tapacubos.
const finish=new T.MeshStandardMaterial({roughness:.78})
function rigid(group){
 const pieces=new Map()
 for(const part of group.children){
   if(!pieces.has(part.geometry))pieces.set(part.geometry,[])
   pieces.get(part.geometry).push(part)
 }
 group.clear()
 for(const [geometry,items] of pieces){
   const mesh=new T.InstancedMesh(geometry,finish,items.length)
   items.forEach((part,i)=>{
     part.updateMatrix()
     mesh.setMatrixAt(i,part.matrix)
     mesh.setColorAt(i,part.material.color)
   })
   mesh.computeBoundingSphere()
   group.add(mesh)
 }
 return group
}
const wheel=new T.CylinderGeometry(1,1,1,16)
function ambulance(){
 const g=new T.Group(),white=0xf7f6eb,red=0xd33c29,ink=0x243743
 const glass=0x20506a,steel=0xb9cacc
 const panel=(...params)=>block(g,...params)
 panel(ink,0,0,.24,1.79,.85,.12)
 panel(white,0,0,.51,1.8,.92,.5)
 panel(white,-.34,0,.97,1.13,.93,.46)
 panel(glass,.546,0,.913,.63,.88,.343)
 panel(white,.54,0,1.106,.67,.92,.062)
 panel(white,.84,0,.662,.13,.925,.14)
 panel(ink,.915,0,.334,.04,.937,.1)
 panel(ink,.91,0,.54,.03,.42,.134)
 for(const z of [.512,.559])panel(steel,.928,0,z,.012,.38,.014)
 panel(steel,.5,0,1.16,.158,.684,.045)
 panel(white,.5,0,1.212,.15,.15,.075)
 panel(ink,-.916,0,.72,.026,.017,.95)
 panel(ink,-.916,0,.285,.036,.923,.105)
 for(const s of [-1,1]){
   panel(red,.5,s*.21,1.215,.15,.249,.084)
   panel(red,0,s*.47,.49,1.8,.021,.09)
   panel(red,-.32,s*.47,.9,.39,.021,.11)
   panel(red,-.32,s*.47,.9,.11,.021,.39)
   panel(white,.827,s*.441,.916,.047,.032,.36)
   panel(ink,.338,s*.46,.669,.109,.021,.033)
   panel(0xffe59a,.919,s*.326,.587,.031,.165,.109)
   panel(red,-.914,s*.403,.48,.032,.086,.2)
   panel(glass,-.914,s*.209,.924,.026,.289,.238)
   for(const x of [-.56,.56]){
     panel(ink,x,s*.415,.2,.2,.139,.2,wheel)
     panel(steel,x,s*.49,.2,.094,.013,.094,wheel)
   }
 }
 return rigid(g)
}
function taxi(people){
 const g=vehiculo('Moto')
 for(let i=0;i<2;i++){
   const person=character(people[i]||{uid:'C'+(5+i),age:34,sex:i?'F':'M'})
   person.detail(45);person.animate(0,false,false,true,false,'Moto')
   person.root.position.y=.25*i-.08
   person.root.scale.setScalar(.92)
   g.add(person.root)
 }
 block(g,0xffc93d,0,.13,1.21,.57,.83,.052)
 for(const s of [-1,1])block(g,0x273446,.233*s,.36,.78,.024,.025,.87)
 return g
}
function parkingSigns(){
 const g=new T.Group()
 for(const {x,y,turn} of bays){
   const w=turn?.84:.62,d=turn?.35:.98
   block(g,0x808479,x,y,-.032,w,d,.045)
   for(const sign of [-1,1])block(g,0xf9ecbf,x+sign*w/2,y,.002,.024,d,.02)
 }
 for(const {x:px,y} of parkingPosts){
   block(g,0x405154,px,y,.53,.05,.05,1.06)
   block(g,0x2166a4,px,y,1.07,.39,.053,.43)
   for(const [dx,dz,a,b] of [[-.06,0,.045,.28],[.01,.116,.175,.044],[.01,0,.175,.044],[.08,.063,.045,.14]]){
     block(g,0xffffff,px+dx,y-.034,1.07+dz,a,.02,b)
   }
 }
 return rigid(g)
}
export function transit(scene,physics){
 let bus,parking,targets=[],last=''
 // Una malla instanciada por geometría, sin replicar las piezas de cada bicicleta.
 const batches=new Map(),sources=new Map(),matrix=new T.Matrix4()
 function park(rows){
   const key=physics.revision+JSON.stringify(rows)
   if(key===last)return
   last=key
   const groups=new Map()
   for(const p of physics.parking(rows)){
     if(!sources.has(p.kind)){
       const model=vehiculo(p.kind)
       model.scale.setScalar(.66)
       model.updateMatrixWorld()
       sources.set(p.kind,model.children)
     }
     for(const part of sources.get(p.kind)){
       if(!groups.has(part.geometry))groups.set(part.geometry,[])
       groups.get(part.geometry).push([p,part])
     }
   }
   for(const mesh of batches.values())mesh.visible=false
   for(const [geo,items] of groups){
     let mesh=batches.get(geo)
     if(!mesh||mesh.instanceMatrix.count<items.length){
       if(mesh){scene.remove(mesh);mesh.dispose()}
       mesh=new T.InstancedMesh(geo,finish,Math.max(128,items.length*2))
       scene.add(mesh);batches.set(geo,mesh)
     }
     mesh.visible=true;mesh.count=items.length
     items.forEach(([p,part],i)=>{
       mesh.setMatrixAt(i,matrix.makeRotationZ(p.turn?Math.PI/2:0).setPosition(p.x,p.y,0).multiply(part.matrixWorld))
       mesh.setColorAt(i,part.material.color)
     })
     mesh.instanceMatrix.needsUpdate=true;mesh.instanceColor.needsUpdate=true
     mesh.computeBoundingSphere()
   }
 }
 const pool=new Map(),spares=[],cones=[]
 function emergency(w,r){
   // En auxilio una asignación de médico puede significar un viaje a pie.
   // El coche existe únicamente si BESA comunicó su recorrido.
   const route=ambulanceRoute(r)
   if(!route||w.lab?.flags?.auxilio)return
   const id='rescue'+r.uid
   let g=pool.get(id)
   if(!g){
     g=spares.pop()||ambulance();g.scale.setScalar(.64);g.name='Ambulancia'
     pool.set(id,g);scene.add(g)
   }
   const old=g.userData,reset=!g.visible||!old.motion||old.since!==r.since||
     old.driver!==r.medic||old.index>route.index
   if(reset)old.motion=roadMotion()
   const path=route.points.slice(reset?route.index:old.index+1,route.index+1)
   old.motion.set(w,path.length?path:[route.points[route.index]],route.angle,reset)
   old.index=route.index;old.since=r.since;old.driver=r.medic
   g.visible=true
   targets.push({g,motion:old.motion,collider:{name:g.name,a:.60,b:.32,top:.82}})
 }
 function motorcycle(w,car){
   const id='taxi'+car.driver+'-'+car.passengers[0]
   let g=pool.get(id)
   if(!g){
     const people=[car.driver,car.passengers[0]].map(u=>w.farmers?.find(a=>a.uid===u))
     g=taxi(people)
     g.userData.motion=roadMotion()
     pool.set(id,g);scene.add(g)
   }
   const motion=g.userData.motion
   motion.set(w,[[car.x,car.y]],car.end<car.start?Math.PI:0,!g.visible||g.userData.start!==car.start)
   g.userData.start=car.start
   g.visible=true
   targets.push({g,motion,offset:Math.PI/2,collider:{name:'Mototaxi',a:.32,b:.64,top:1.25}})
 }
 function warning(r){
   const id='warning'+r.uid
   let g=pool.get(id)
   if(!g&&cones.length){
     g=cones.pop()
     pool.set(id,g);scene.add(g)
   }
   if(!g){
     g=new T.Group()
     for(const x of [-.5,.5]){
       block(g,0xf36f28,x,0,.22,.09,.1,.5)
       block(g,0xffffff,x,0,.33,.098,.11,.083)
     }
     block(g,0xefaa26,0,0,.19,.95,.1,.089)
     rigid(g)
     pool.set(id,g);scene.add(g)
   }
   g.position.set(r.x,r.y,0)
   g.visible=true
   targets.push({g,collider:{name:'Incidente vial',a:.55,b:.16,top:.48}})
 }
 function update(w){
   const s=w.traffic
   targets=[]
   park(s?.parked||[])
   if(s&&w.lab?.flags?.traffic&&!parking){parking=parkingSigns();scene.add(parking)}
   if(parking)parking.visible=!!(s&&w.lab?.flags?.traffic&&w.lab.flags.mobility)
   let line
   if(s){
     for(const car of s.cars){
       if(car.kind==='Bus')line={x:car.x,y:car.y,back:car.end<car.start}
       else motorcycle(w,car)
     }
     for(const r of s.alerts){
       warning(r)
       emergency(w,r)
     }
   }
   if(line&&!bus)bus=colectivo(scene,'Bus público',0x279174)
   bus?.update({bus:line,paused:w.paused,tick:w.tick})
   const active=new Set(targets.map(t=>t.g))
   for(const [id,g] of pool)if(!active.has(g)){
     g.visible=false
     // Reutilizar por avisos simultáneos, sin retener una malla por
     // cada persona que haya tenido un accidente durante la sesión.
     scene.remove(g);pool.delete(id)
     if(id.startsWith('rescue'))spares.push(g)
     else if(id.startsWith('warning'))cones.push(g)
   }
 }
 function frame(dt,positions){
   bus?.frame(dt,positions)
   for(const {g,collider,motion,offset=0} of targets){
     const p=g.position
     if(motion){
       const next=motion.frame(dt)
       p.set(next.x,next.y,0);g.rotation.z=next.angle+offset
     }
     positions.push({...collider,x:p.x,y:p.y,angle:g.rotation.z})
   }
 }
 return {update,frame}
}
