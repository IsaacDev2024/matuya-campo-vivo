import {parkingAt} from './marchas.js'
import {rigid,axles,finish} from './rodaje.js'
import {cycleScale,cycleBody} from './medidas.js'
import {ambulanceRoute,bays,parkingPosts,roadMotion} from './ruta-vial.js'
import * as T from 'three'
import {colectivo,vehiculo,wheelSupport} from './movilidad.js'
import {character,appearance} from './personajes.js'

const cube=new T.BoxGeometry(),paint=new Map()
function block(g,color,x,y,z,w,d,h,geometry=cube){
 if(!paint.has(color))paint.set(color,new T.MeshStandardMaterial({color}))
 const obj=new T.Mesh(geometry,paint.get(color))
 obj.position.set(x,y,z);obj.scale.set(w,d,h);g.add(obj)
 return obj
}
const wheel=new T.CylinderGeometry(1,1,1,20)
function ambulance(){
 const g=new T.Group(),white=0xf7f6eb,red=0xd33c29,ink=0x243743
 const glass=0x20506a,steel=0xb9cacc
 const panel=(...params)=>block(g,...params)
 panel(ink,0,0,.24,1.79,.85,.12)
 panel(white,0,0,.51,1.8,.92,.5)
 panel(steel,-.31,0,1.215,.42,.44,.03)
 for(let i=-3;i<=3;i++)panel(ink,-.31+i*.049,0,1.232,.019,.283,.009)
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
   panel(red,.5,s*.21,1.211,.15,.249,.084).userData.beacon=s
   panel(red,0,s*.47,.49,1.8,.021,.09)
   panel(ink,0,s*.461,.327,1.78,.026,.036)
   panel(steel,.218,s*.468,.623,.014,.018,.166)
   panel(ink,.367,s*.477,.742,.111,.015,.023)
   panel(white,.62,s*.441,.912,.021,.024,.352)
   panel(0xf9ca43,-.831,s*.471,1.13,.063,.018,.038)
   panel(steel,-.65,s*.47,.87,.13,.017,.032)
   panel(red,-.32,s*.47,.9,.39,.021,.11)
   panel(red,-.32,s*.47,.9,.11,.021,.39)
   panel(white,.827,s*.441,.916,.047,.032,.36)
   panel(ink,.338,s*.46,.669,.109,.021,.033)
   panel(0xffe59a,.919,s*.326,.587,.031,.165,.109)
   panel(red,-.914,s*.403,.48,.032,.086,.2)
   panel(glass,-.914,s*.209,.924,.026,.289,.238)
 }
 axles(panel,[-.56,.56],.409,.2,.138)
 return rigid(g)
}
// Una mototaxi lejana no necesita los dedos, hebillas y caras completas.
// Conservar la misma posición, carrocería y colores de las dos personas.
function taxiFar(people){
 const g=new T.Group()
 block(g,0x303f41,0,.133,.437,.193,.711,.17)
 block(g,0xffc93d,0,.055,1.268,.57,.83,.052)
 block(g,0xb53829,0,-.192,.348,.193,.285,.25)
 for(const k of [-1,1]){
   block(g,0x2c3434,0,k*.38,.19,.104,.314,.378)
   block(g,0x273446,k*.233,.36,.808,.024,.025,.918)
 }
 for(const [i,person] of people.entries()){
   const {skin,shirt}=appearance(person)
   const y=.276*i
   block(g,shirt,0,y-.061,.757,.221,.19,.381).rotation.x=.36
   block(g,skin,0,y-.155,.972,.156,.17,.174)
   block(g,0x214853,0,y-.151,1.04,.188,.207,.095)
 }
 return rigid(g)
}
function taxi(people){
 const g=vehiculo('Moto')
 for(let i=0;i<2;i++){
   const person=character(people[i],true,true)
   person.detail(45)
   person.animate(0,false,false,true,false,'Moto',i?'Pasajero':null)
   person.root.position.y=.276*i
   person.root.scale.divideScalar(cycleScale('Moto'))
   g.add(person.root)
 }
 block(g,0x303f41,0,.285,.52,.187,.21,.048)
 block(g,0xffc93d,0,.055,1.268,.57,.83,.052)
 for(const s of [-1,1])block(g,0x273446,.233*s,.36,.808,.024,.025,.918)
 rigid(g)
 const near=g.children.slice(),far=taxiFar(people)
 far.visible=false
 g.add(far)
 g.userData.distance=size=>{
   const show=size>(far.visible?45:37)
   if(far.visible===!show)return
   far.visible=!show
   for(const part of near)part.visible=show
 }
 g.userData.distance(0)
 g.scale.setScalar(cycleScale('Moto'))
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
const cone=new T.CylinderGeometry(.24,1,1,16).rotateX(Math.PI/2)
const tape=new T.CylinderGeometry(.036,.045,1,16).rotateX(Math.PI/2)
const smallTire=new T.TorusGeometry(1,.16,4,8)
function parkedModel(kind,detail){
 const moto=kind==='Moto'
 const model=detail===3?vehiculo(kind):new T.Group()
 if(detail===3)block(model,0x363933,.097,.088,.094,.017,.019,.25).rotation.y=-.73
 else{
   for(const y of [-.38,.38]){
     if(detail===1)block(model,0x29343b,0,y,.188,.093,.319,.375)
     else block(model,0x29343b,0,y,.19,.164,.164,moto?.32:.168,smallTire).rotation.y=Math.PI/2
   }
   block(model,moto?0xb9382b:0x247f91,0,0,.32,moto?.226:.077,.681,moto?.286:.19)
   block(model,0x273135,0,.056,.496,.164,moto?.372:.169,.061)
   block(model,0x34444b,0,-.246,.674,.418,.047,.053)
   block(model,0x949f9e,0,-.313,.428,.046,.054,.503).rotation.x=-.228
 }
 model.scale.setScalar(cycleScale(kind))
 model.updateMatrixWorld()
 return model.children
}

export function transit(scene,physics,floor){
 let bus,parking,targets=[],standing=[],last='',signals=false
 const reduced=matchMedia('(prefers-reduced-motion: reduce)')
 // Una malla instanciada por geometría, sin replicar las piezas de cada bicicleta.
 const batches=new Map(),sources=new Map(),matrix=new T.Matrix4()
 const sphere=new T.Sphere(new T.Vector3(),.54)
 let changed=true
 function park(rows){
   const key=physics.revision+JSON.stringify(rows)
   if(key===last)return
   last=key
   changed=true
   standing=physics.parking(rows)
   for(const p of standing){
     const angle=p.turn?Math.PI/2:0
     Object.assign(p,cycleBody(p.kind),{angle})
     wheelSupport(floor,p.x,p.y,angle,p.kind,p)
     p.base=new T.Matrix4().makeRotationZ(angle).multiply(
       new T.Matrix4().makeRotationX(p.pitch)).setPosition(p.x,p.y,p.height)
   }
 }
 // El recinto de colisión se conserva completo. Mantener los lotes de
 // dibujo mientras la cámara no cambie de sector ni de distancia útil.
 function detail(view,frustum,moved){
   for(const {g} of targets)if(g.userData.distance)g.userData.distance(view.pixels(g.position))
   if(!changed&&!moved)return
   for(const p of standing){
     sphere.center.set(p.x,p.y,p.height+.17)
     let level=0
     if(frustum.intersectsSphere(sphere)){
       const size=view.pixels(p)
       level=size>(p.detail===3?39:45)?3:size>14?2:1
     }
     if(level!==p.detail){p.detail=level;changed=true}
   }
   if(!changed)return
   changed=false
   const groups=new Map()
   for(const p of standing){
     if(!p.detail)continue
     const key=p.kind+p.detail
     if(!sources.has(key))sources.set(key,parkedModel(p.kind,p.detail))
     for(const part of sources.get(key)){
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
       mesh.setMatrixAt(i,matrix.multiplyMatrices(p.base,part.matrixWorld))
       mesh.setColorAt(i,part.material.color)
     })
     for(const attribute of [mesh.instanceMatrix,mesh.instanceColor]){
       attribute.clearUpdateRanges()
       attribute.addUpdateRange(0,mesh.count*attribute.itemSize)
       attribute.needsUpdate=true
     }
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
     const people=[car.driver,car.passengers[0]].map((uid,i)=>
       w.farmers?.find(a=>a.uid===uid)||{uid:uid||'C'+(5+i),age:34,sex:i?'F':'M'})
     g=taxi(people)
     g.userData.motion=roadMotion()
     pool.set(id,g);scene.add(g)
   }
   const motion=g.userData.motion
   motion.set(w,[[car.x,car.y]],car.end<car.start?Math.PI:0,!g.visible||g.userData.start!==car.start)
   g.userData.start=car.start
   g.visible=true
   targets.push({g,motion,offset:Math.PI/2,collider:{name:'Mototaxi',a:.17,b:.34,top:.74}})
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
     // Señalizar por los lados. La persona atendida y sus piernas quedan
     // visibles entre los dos conos, incluso con la cámara a ras del suelo.
     for(const x of [-.31,.31]){
       block(g,0x3b3b33,x,0,.014,.153,.153,.027)
       block(g,0xf57b16,x,0,.114,.065,.065,.178,cone)
       block(g,0xfffaea,x,0,.12,1,1,.032,tape)
     }
     rigid(g)
     pool.set(id,g);scene.add(g)
   }
   g.position.set(r.x,r.y,floor?.height(r.x,r.y)??0)
   g.visible=true
   targets.push({g,cones:true,collider:{name:'Incidente vial',a:.077,b:.077,top:.21}})
 }
 function update(w){
   const s=w.traffic
   signals=!w.paused&&!w.error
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
   if(line&&!bus)bus=colectivo(scene,floor,'Bus público',0x279174)
   bus?.update({bus:line,paused:w.paused,tick:w.tick})
   const active=new Set(targets.map(t=>t.g))
   for(const [id,g] of pool)if(!active.has(g)){
     g.visible=false
     // Reutilizar por avisos simultáneos, sin retener una malla por
     // cada persona que haya tenido un accidente durante la sesión.
     scene.remove(g);pool.delete(id)
     if(id.startsWith('rescue'))spares.push(g)
     else if(id.startsWith('warning'))cones.push(g)
     else g.traverse(mesh=>{
       if(mesh.geometry?.userData.privatePose)mesh.geometry.dispose()
       if(mesh.isInstancedMesh)mesh.dispose()
     })
   }
 }
 function frame(dt,positions,now){
   const pads=parkingAt(now)
   if(pads)park(pads)
   bus?.frame(dt,positions)
   for(const {g,collider,motion,cones,offset=0} of targets){
     const p=g.position
     if(motion){
       const next=motion.frame(dt)
       const d=Math.hypot(next.x-p.x,next.y-p.y)
       g.userData.roll(d,offset?.19*cycleScale('Moto'):.128,signals&&!reduced.matches?dt*.001:0)
       p.set(next.x,next.y,floor?.height(next.x,next.y)??0)
       g.rotation.set(0,0,next.angle+offset,'ZXY')
       if(offset){
         const support=wheelSupport(floor,next.x,next.y,g.rotation.z,'Moto',g.userData)
         p.z=support.height;g.rotation.x=support.pitch
       }
     }
     if(cones){
       for(const dx of [-.31,.31])positions.push({...collider,x:p.x+dx,y:p.y,top:collider.top+p.z,angle:0})
       continue
     }
     positions.push({...collider,x:p.x,y:p.y,top:collider.top+p.z,angle:g.rotation.z})
   }
 }
 return {update,frame,detail,get standing(){return standing}}
}
