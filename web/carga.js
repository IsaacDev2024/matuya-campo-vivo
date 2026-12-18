import {roadMotion,freightTurns} from './ruta-vial.js'
import {transit} from './transito.js'
import {colectivo} from './movilidad.js'
import * as T from 'three'

// Coordenadas del servidor en el plano XY. El eje +X es el frente del vehículo.
function truck(id){
 const body=new T.Group(),paint=id===1?0x138584:0xe3a534,iron=0x25333c,cream=0xffefd2
 body.name='Camión '+id
 const parts=[]
 function box(color,x,y,z,a,b,c){parts.push({color,x,y,z,a,b,c})}
 box(iron,0,0,.26,1.96,.69,.13)
 box(paint,.58,0,.55,.75,.86,.47)
 box(paint,.49,0,.85,.58,.86,.41)
 box(cream,.49,0,1.08,.64,.91,.075)
 box(0x314956,.79,0,.88,.035,.78,.3)
 box(cream,.81,0,.88,.04,.026,.31)
 box(iron,.966,0,.51,.03,.4,.19)
 box(0xc2cbd0,1,0,.32,.09,.93,.09)
 box(0x995a33,-.42,0,.4,1.11,.92,.09)
 for(let j=0;j<3;j++)box(0xb8bbbc,.988,0,.45+j*.057,.024,.39,.018)
 for(const s of [-1,1]){
   box(0x365464,.5,s*.434,.88,.45,.02,.27)
   box(iron,.66,s*.49,.84,.09,.12,.13)
   box(cream,.42,s*.438,.64,.14,.025,.026)
   box(0xffeb97,.966,s*.32,.55,.05,.16,.13)
   box(0xd93426,-.987,s*.34,.36,.06,.13,.1)
   for(let k=0;k<3;k++)box(k===1?0xb66532:0xdb9855,-.42,s*.441,.5+k*.126,1.11,.047,.101)
   for(const x of [-.94,-.44,.09])box(paint,x,s*.46,.65,.05,.05,.52)
 }
 for(const x of [-.965,.11])box(0xb9804c,x,0,.64,.052,.86,.37)
 const shell=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshStandardMaterial(),parts.length)
 const m=new T.Matrix4()
 parts.forEach(({color,x,y,z,a,b,c},i)=>{
   shell.setMatrixAt(i,m.makeScale(a,b,c).setPosition(x,y,z))
   shell.setColorAt(i,new T.Color(color))
 })
 shell.castShadow=true
 body.add(shell)
 const wheels=new T.InstancedMesh(new T.CylinderGeometry(1,1,1,18),new T.MeshStandardMaterial(),8)
 let n=0
 for(const x of [-.63,.63])for(const s of [-1,1])for(const r of [.202,.103]){
   wheels.setMatrixAt(n,m.makeScale(r,r>.2?.147:.16,r).setPosition(x,s*.397,.16))
   wheels.setColorAt(n++,new T.Color(r>.2?0x222428:0xdde0d7))
 }
 body.add(wheels)
 const cargo=new T.InstancedMesh(new T.BoxGeometry(.45,.36,.23),new T.MeshStandardMaterial(),8)
 for(let i=0;i<8;i++){
   cargo.setMatrixAt(i,m.makeTranslation(-.67+.5*(i%2),-.2+.4*((i>>1)%2),.56+.244*(i>>2)))
   cargo.setColorAt(i,new T.Color([0x56994d,0xf4cc65,0xd85737][i%3]))
 }
 body.add(cargo)
 return {body,cargo}
}

export function freight(scene,physics){
 const bus=colectivo(scene),roads=transit(scene,physics)
 const pool=[]
 let fleet=[]
 function update(w){
   bus.update(w);roads.update(w)
   fleet=(w.shop?.fleet||[]).filter(v=>v.status!=='En bodega')
   for(const entry of pool){
     if(!entry.body.visible)entry.body.userData.vehicle=null
     entry.body.visible=false
   }
   fleet.forEach((v,i)=>{
     if(!pool[i]){
       pool[i]=truck(v.id)
       pool[i].motion=roadMotion()
       pool[i].body.scale.setScalar(.65)
       scene.add(pool[i].body)
     }
     const {body,cargo,motion}=pool[i]
     motion.set(w,freightTurns(motion.last,v.x,v.y),v.angle,body.userData.vehicle!==v.id)
     body.userData.vehicle=v.id;body.visible=true
     cargo.count=v.status==='Hacia la plaza'||(v.status==='En plaza'&&w.minute<1020)?8:0
   })
 }
 function frame(dt){
   const positions=[]
   fleet.forEach((v,i)=>{
     const {body,motion}=pool[i],p=motion.frame(dt)
     body.position.set(p.x,p.y,0);body.rotation.z=p.angle
     positions.push({...p,name:body.name,a:.69,b:.36,top:.74})
   })
   bus.frame(dt,positions);roads.frame(dt,positions)
   physics.vehicles(positions)
 }
 return {update,frame}
}
