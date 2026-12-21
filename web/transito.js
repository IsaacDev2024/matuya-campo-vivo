import {parkingAt} from './marchas.js'
import {rigid,finish} from './rodaje.js'
import {chassis,glass,trim,wipers} from './chapa.js'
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
function ambulance(){
 return chassis('auxilio',{axles:[-.56,.56],side:.384,radius:.2,beacon:true},({panel:p,strip})=>{
   const white=0xf2f3ef,red=0xc92c1b,steel=0xb0bfc3,amber=0xffaf23,blue=0x12639b
   // Los pasos de rueda quedan abiertos. Los estribos se apoyan en el chasis.
   p(trim,0,0,.272,1.80,.654,.11)
   p(white,0,0,.555,1.80,.855,.326,.046)
   p(white,-.334,0,.931,1.134,.871,.517,.06)
   p(white,.538,0,.858,.68,.835,.434,.046,.21)
   p(glass,.546,0,.87,.693,.842,.33,.034,.166)
   p(white,.421,0,1.068,.519,.853,.075,.035)
   p(trim,-.313,0,1.193,.397,.41,.026)
   p(steel,-.313,0,1.212,.379,.39,.044,.021)
   for(let i=-3;i<=3;i++)p(trim,-.313+i*.045,0,1.236,.018,.25,.008)
   p(white,.012,0,.338,.68,.858,.164)
   p(white,-.832,0,.346,.141,.83,.164)
   p(white,.833,0,.369,.131,.831,.119)
   p(trim,.85,0,.317,.169,.87,.128,.045)
   p(steel,.933,0,.313,.007,.579,.041)
   p(trim,.896,0,.535,.041,.41,.16,.018)
   for(let k=0;k<4;k++)p(steel,.917,0,.483+k*.035,.008,.369,.011)
   p(white,.841,0,.67,.144,.829,.116,.047)
   p(trim,.366,0,1.127,.168,.735,.038,.017)
   p(white,.366,0,1.17,.147,.169,.062)
   p(trim,-.889,0,.307,.085,.89,.122,.027)
   p(amber,-.912,0,.435,.012,.176,.069)
   p(amber,.934,0,.393,.006,.173,.072)
   wipers(strip,.892,.731,.781)
   for(const s of [-1,1]){
     p(red,.366,s*.223,1.191,.143,.283,.095,.031,0,0,0,0,s)
     p(white,-.902,s*.207,.784,.022,.405,.738,.01)
     p(glass,-.917,s*.194,.933,.021,.30,.258,.009)
     for(let i=0;i<3;i++)strip(i===1?amber:red,[-.918,.028*s,.52+i*.082],[-.918,.32*s,.62+i*.082],.016,.073)
     for(const x of [-.81,.14])p(amber,x,s*.431,1.093,.073,.018,.042)
     p(trim,.022,s*.427,.272,.628,.04,.036)
     p(steel,.221,s*.431,.585,.009,.011,.32)
     p(red,0,s*.431,.523,1.743,.014,.099)
     p(red,0,s*.431,.455,1.743,.014,.017)
     p(trim,.318,s*.432,.645,.103,.014,.025)
     p(steel,.318,s*.44,.654,.088,.011,.009)
     p(white,.264,s*.417,.876,.051,.016,.38)
     p(trim,.552,s*.42,.868,.016,.012,.34)
     strip(white,[.875,s*.409,.7],[.708,s*.409,1.038],.036,.032)
     strip(trim,[.704,s*.407,.759],[.669,s*.47,.802],.023)
     p(trim,.665,s*.458,.829,.038,.079,.103,.016)
     p(steel,.645,s*.458,.83,.008,.062,.085)
     for(let i=0;i<3;i++)p(blue,-.346,s*.44,.877,.39,.014,.111,0,0,0,i*Math.PI/3)
     p(white,-.346,s*.45,.877,.019,.009,.261)
     p(white,-.346,s*.45,.975,.096,.008,.022)
     p(0xffedc2,.899,s*.302,.56,.044,.172,.09,.019)
     p(amber,.892,s*.395,.56,.033,.036,.089)
     p(white,.93,s*.333,.327,.01,.087,.032)
     p(red,-.912,s*.378,.646,.023,.059,.303)
     p(amber,-.922,s*.378,.68,.01,.058,.062)
     p(white,-.923,s*.378,.556,.009,.06,.035)
   }
 })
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
   const person=character(people[i],true,true,false,true)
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
       if(offset){
         g.userData.roll(motion.distance,.19*cycleScale('Moto'))
         p.set(next.x,next.y,0)
         g.rotation.set(0,0,next.angle+offset,'ZXY')
         const support=wheelSupport(floor,next.x,next.y,g.rotation.z,'Moto',g.userData)
         p.z=support.height;g.rotation.x=support.pitch
       }else collider.contacts=g.userData.place(next,motion,floor,signals&&!reduced.matches?dt*.001:0)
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
