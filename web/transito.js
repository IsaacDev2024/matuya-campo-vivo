import * as T from 'three'
import {colectivo,vehiculo} from './movilidad.js'
import {character} from './personajes.js'

const cube=new T.BoxGeometry(),paint=new Map()
function block(g,color,x,y,z,w,d,h){
 if(!paint.has(color))paint.set(color,new T.MeshStandardMaterial({color}))
 const obj=new T.Mesh(cube,paint.get(color))
 obj.position.set(x,y,z);obj.scale.set(w,d,h);g.add(obj)
 return obj
}
function ambulance(){
 const g=new T.Group(),white=0xf7f6eb,red=0xd33c29,ink=0x243743
 block(g,white,0,0,.57,1.8,.93,.75)
 block(g,white,-.32,0,1.04,1.17,.93,.32)
 block(g,ink,.56,0,.91,.62,.87,.39)
 block(g,white,.56,0,1.13,.68,.95,.06)
 block(g,red,.5,0,1.21,.15,.62,.11)
 for(const s of [-1,1]){
   block(g,red,0,s*.47,.49,1.8,.025,.09)
   block(g,red,-.32,s*.47,.9,.39,.025,.11)
   block(g,red,-.32,s*.47,.9,.11,.025,.39)
   block(g,0xffe59a,.91,s*.32,.63,.05,.16,.12)
   for(const x of [-.56,.56]){
     const tire=new T.Mesh(new T.CylinderGeometry(.2,.2,.14,16),paint.get(ink))
     tire.position.set(x,s*.415,.19);g.add(tire)
   }
 }
 return g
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
function bays(){
 const g=new T.Group()
 for(const x of [-22,-6,17]){
   block(g,0x808479,x,5.53,-.032,2.6,1.08,.045)
   for(let i=-2;i<=2;i++)block(g,0xf9ecbf,x+i*.62,5.53,.002,.028,1,.02)
   block(g,0x405154,x-1.39,5.9,.53,.05,.05,1.06)
   block(g,0x2166a4,x-1.39,5.9,1.07,.39,.053,.43)
   for(const [dx,dz,w,h] of [[-.06,0,.045,.28],[.01,.116,.175,.044],[.01,0,.175,.044],[.08,.063,.045,.14]]){
     block(g,0xffffff,x-1.39+dx,5.866,1.07+dz,w,.02,h)
   }
 }
 return g
}
export function transit(scene){
 let bus,parking,targets=[],parked=[],last=''
 // Una malla instanciada por geometría, sin replicar las piezas de cada bicicleta.
 const batches=new Map(),sources=new Map(),matrix=new T.Matrix4()
 function park(rows){
   const key=JSON.stringify(rows)
   if(key===last)return
   last=key
   parked=rows.map(p=>({name:p.kind+' estacionada',x:p.x,y:p.y,angle:0,a:.18,b:.53,top:.7}))
   const groups=new Map()
   for(const p of rows){
     if(!sources.has(p.kind)){
       const model=vehiculo(p.kind)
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
       mesh=new T.InstancedMesh(geo,paint.get(0xffffff)||new T.MeshStandardMaterial(),Math.max(128,items.length*2))
       scene.add(mesh);batches.set(geo,mesh)
     }
     mesh.visible=true;mesh.count=items.length
     items.forEach(([p,part],i)=>{
       mesh.setMatrixAt(i,matrix.makeTranslation(p.x,p.y,0).multiply(part.matrixWorld))
       mesh.setColorAt(i,part.material.color)
     })
     mesh.instanceMatrix.needsUpdate=true;mesh.instanceColor.needsUpdate=true
     mesh.computeBoundingSphere()
   }
 }
 const pool=new Map()
 function show(type,key,x,y,angle,create,collider){
   const id=type+key
   let g=pool.get(id)
   if(!g){g=create();pool.set(id,g);scene.add(g)}
   if(!g.visible||!g.userData.initial||Math.hypot(x-g.position.x,y-g.position.y)>4)g.position.set(x,y,0)
   g.userData.initial=true;g.visible=true;g.rotation.z=angle
   targets.push({g,x,y,collider})
 }
 function update(w){
   const s=w.traffic
   targets=[]
   park(s?.parked||[])
   if(s&&w.lab?.flags?.traffic&&!parking){parking=bays();scene.add(parking)}
   if(parking)parking.visible=!!(s&&w.lab?.flags?.traffic&&w.lab.flags.mobility)
   let line
   if(s){
     for(const car of s.cars){
       if(car.kind==='Bus')line={x:car.x,y:car.y,back:car.end<car.start}
       else show('taxi',car.driver+'-'+car.passengers[0],car.x,car.y,car.end<car.start?-Math.PI/2:Math.PI/2,()=>taxi([car.driver,car.passengers[0]].map(u=>w.farmers?.find(a=>a.uid===u))),{name:'Mototaxi',a:.32,b:.64,top:1.25})
     }

     for(const r of s.alerts){
       show('warning',r.uid,r.x,r.y,0,()=>{
         const g=new T.Group()
         for(const x of [-.5,.5]){
           block(g,0xf36f28,x,0,.22,.09,.1,.5)
           block(g,0xffffff,x,0,.33,.098,.11,.083)
         }
         block(g,0xefaa26,0,0,.19,.95,.1,.089)
         return g
       },{name:'Incidente vial',a:.55,b:.16,top:.48})
       const a=w.farmers.find(f=>f.uid===r.medic)
       if(a)show('rescue',r.uid,a.x,a.y,Math.atan2(r.y-a.y,r.x-a.x),ambulance,{name:'Ambulancia',a:.92,b:.48,top:1.24})
     }
   }
   if(line&&!bus)bus=colectivo(scene,'Bus público',0x279174)
   bus?.update({bus:line,paused:w.paused})
   if(w.paused)for(const {g,x,y} of targets)g.position.set(x,y,0)
   const active=new Set(targets.map(t=>t.g))
   for(const [id,g] of pool)if(!active.has(g)){
     g.visible=false
     if(id.startsWith('taxi')){scene.remove(g);pool.delete(id)}
   }
 }
 function frame(dt,positions){
   bus?.frame(dt,positions)
   positions.push(...parked)
   for(const {g,x,y,collider} of targets){
     const p=g.position,k=1-Math.exp(-dt/110)
     p.x+=(x-p.x)*k;p.y+=(y-p.y)*k
     positions.push({...collider,x:p.x,y:p.y,angle:g.rotation.z})
   }
 }
 return {update,frame}
}
