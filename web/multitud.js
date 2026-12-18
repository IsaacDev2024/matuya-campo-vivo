// El ancla conserva escala, orientación, selección y colisiones aunque cambie
// la representación. Solo se articulan en detalle las personas cercanas.
import * as T from 'three'
import {appearance,character,signature} from './personajes.js'
import {mount} from './movilidad.js'
import {advance,playback} from './marchas.js'
import {texture} from './superficies.js'

export function anchor(person){
 const root=new T.Group(),look=appearance(person)
 root.scale.copy(look.scale)
 root.userData.uid=person.uid
 return {root,look,signature:signature(person)}
}

export function step(m,now,space,dt,floor,stopped){
 const pos=m.root.position
 pos.x=m.baseX;pos.y=m.baseY
 m.moving=!stopped&&advance(m,playback(m.packet,now))
 m.root.userData.absent=m.absent
 if(m.absent)return
 space.place(m,stopped?0:dt,floor)
 m.root.userData.bike=m.bike
 pos.z=floor.height(pos.x,pos.y)
 const strength=m.strength||0
 m.strength=stopped?0:strength+(Number(m.moving)-strength)*(1-Math.exp(-dt/59))
}

// Un lote por geometría. No se duplica la geometría de los retratos, ni se
// mantienen en el árbol de Three los esqueletos de toda la población.
function batches(scene){
 const groups=new Map()
 const cloth=new T.MeshStandardMaterial({roughness:.92})
 function create(geo,material,capacity){
   const mesh=new T.InstancedMesh(geo,material,capacity)
   mesh.count=0
   mesh.frustumCulled=false // El visor ya descartó las personas fuera de cámara.
   mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
   mesh.receiveShadow=material===cloth
   scene.add(mesh)
   return mesh
 }
 function add(geo,matrix,color,material=cloth){
   let mesh=groups.get(geo)
   if(!mesh){
     mesh=create(geo,material,64)
     groups.set(geo,mesh)
   }else if(mesh.count===mesh.instanceMatrix.count){
     const old=mesh
     mesh=create(geo,material,old.count*2)
     mesh.instanceMatrix.array.set(old.instanceMatrix.array)
     mesh.count=old.count
     if(old.instanceColor){
       mesh.setColorAt(0,color)
       mesh.instanceColor.array.set(old.instanceColor.array)
     }
     groups.set(geo,mesh)
     old.removeFromParent()
     old.dispose()
   }
   mesh.setMatrixAt(mesh.count,matrix)
   if(color)mesh.setColorAt(mesh.count,color)
   mesh.count++
 }
 function begin(){
   for(const mesh of groups.values())mesh.count=0
 }
 function finish(){
   for(const mesh of groups.values()){
     mesh.visible=!!mesh.count
     if(!mesh.visible)continue
     for(const attr of [mesh.instanceMatrix,mesh.instanceColor])if(attr){
       attr.clearUpdateRanges()
       attr.addUpdateRange(0,mesh.count*attr.itemSize)
       attr.needsUpdate=true
     }
   }
 }
 return {add,begin,finish}
}

export function crowd(scene,sun){
 const {add,begin,finish}=batches(scene)
 const globe=new T.SphereGeometry(1,8,5).rotateX(Math.PI/2)
 const coat=new T.CylinderGeometry(.91,1,1,8).rotateX(Math.PI/2)
 const low=new T.IcosahedronGeometry(1)
 const pixel=new T.OctahedronGeometry(1)
 const circle=new T.CircleGeometry(1,12)
 const falloff=texture(64,64,ctx=>{
   const gradient=ctx.createRadialGradient(32,32,0,32,32,32)
   gradient.addColorStop(0,'#fff')
   gradient.addColorStop(.34,'#ffffffc0')
   gradient.addColorStop(1,'#ffffff00')
   ctx.fillStyle=gradient;ctx.fillRect(0,0,64,64)
 })
 const shade=new T.MeshBasicMaterial({color:0x151910,map:falloff,transparent:true,opacity:.49,depthWrite:false})
 const direction=new T.Vector3()
 const part=new T.Object3D(),matrix=new T.Matrix4(),tint=new T.Color()
 const full=new Set(),candidates=[]
 let base
 function piece(geometry,color,x,y,z,w,d,h,angle=0){
   part.position.set(x,y,z);part.scale.set(w,d,h);part.rotation.x=angle
   part.updateMatrix()
   matrix.multiplyMatrices(base,part.matrix)
   if(geometry===circle)add(circle,matrix,null,shade)
   else add(geometry,matrix,tint.setHex(color))
 }
 function silhouette(m){
   const {n,skin,hair,shirt,trim,hat,pants,baby,skirt,elder}=m.look
   const {strength,seated,size}=m
   const near=size>=14
   const stride=seated?0:strength*Math.sin(n+(m.phase||0))*(elder?.32:.56)
   const lift=.03*Math.abs(stride)-(seated?.18:0)
   const ball=near?globe:low
   if(baby){
     piece(ball,trim,0,0,.051,.32,.62,.07)
     piece(ball,0xffebc9,0,-.02,.32,.25,.26,.38,-.55)
     piece(ball,skin,0,.18,.73,.23,.22,.24)
     piece(ball,hair,0,.25,.85,.23,.21,.15)
     return
   }
   if(m.person.riding){
     // Las ruedas y el cuadro comparten los lotes del resto de la multitud.
     // También se distingue al conductor cuando el mapa usa siluetas.
     for(const sign of [-1,1])piece(ball,0x252e34,0,sign*.38,.19,.065,.19,.19)
     piece(low,m.person.riding==='Moto'?0xb53829:0x258799,0,0,.315,.12,.385,.145)
   }
   if(size<9){
     piece(low,shirt,0,0,.42,.269,.21,.51)
     piece(pixel,hat===1?0xffdb80:hat===2?trim:hat===3?0xe9dbab:hair,0,0,.939,hat?.39:.244,.243,.236)
     return
   }
   if(!near)piece(low,pants,0,0,.24,.2,.14,.23)
   else for(const side of [-1,1]){
     const swing=side*stride
     piece(ball,skirt?skin:pants,.087*side,.17*swing,.22,.073,.079,.239,seated?-1.24:swing)
     piece(ball,0x423327,.087*side,.34*swing-.04,.062+Math.abs(swing)*.06,.075,.122,.058)
     piece(ball,shirt,.18*side,-.052*swing,.60+lift,.078,.085,.127,-swing)
     piece(ball,skin,.199*side,-.145*swing-.022,.43+lift,.053,.06,.125,-swing-.09)
   }
   if(skirt)piece(coat,trim,0,0,.313+lift,.21,.17,.25)
   piece(coat,shirt,0,0,.54+lift,near?.17:.227,.156,.396)
   piece(ball,skin,0,-.018,.871+lift,.163,.157,.184)
   piece(ball,hair,0,.026,.946+lift,.174,.161,.143)
   if(hat){
     const c=hat===2?shirt:hat===1?0xf5c374:0xe9dbab
     piece(coat,c,0,hat===2?-.082:0,1.008+lift,hat===2?.16:.307,.262,.04)
     piece(coat,hat===3?0x5a402b:c,0,0,1.075+lift,.163,.16,.105)
   }
 }
 function copyPart(o){
   if(o.isMesh&&!o.material.transparent)add(o.geometry,o.matrixWorld,o.material.color)
 }
 function detailed(m,clock){
   if(!m.rig){
     m.rig=character({...m.person,uid:m.root.userData.uid},true)
     full.add(m)
   }
   const rig=m.rig
   rig.root.position.copy(m.root.position)
   rig.root.quaternion.copy(m.root.quaternion)
   const p=m.person
   const riding=p.riding
   if(rig.vehicle&&riding&&riding!==rig.kind){
     rig.vehicle.removeFromParent()
     rig.vehicle=null
   }
   if(riding)rig.kind=riding
   mount(rig,riding)
   rig.animate(clock,m.moving,p.gait==='Corriendo',m.seated,m.working,riding,
     p.effect==='harvest'?'Sembrando':p.action,m.phase||0,m.strength)
   rig.root.updateMatrixWorld()
   rig.root.traverseVisible(copyPart)
 }
 function collect(m,size,tracked){
   m.size=size
   m.seated=!!m.person.riding||m.resting&&!m.moving
   m.priority=m===tracked?Infinity:m.person.riding?size*1.55:size
   candidates.push(m)
 }
 function draw(clock,budget=32,threshold=54){
   begin()
   candidates.sort((a,b)=>b.priority-a.priority)
   const limit=Math.min(candidates.length,budget)
   direction.subVectors(sun.target.position,sun.position)
   const length=Math.min(1.32,Math.hypot(direction.x,direction.y)/Math.max(1,-direction.z))
   const angle=Math.atan2(direction.y,direction.x)
   const dx=.38*length*Math.cos(angle),dy=.38*length*Math.sin(angle)
   let count=0
   for(const m of candidates){
     const root=m.root
     root.updateMatrix()
     base=root.matrix
     piece(circle,null,0,0,.006,.36,.27,1)
     if(m.size>=11&&sun.intensity>.9){
       // Proyección suave sobre el suelo, sin volver a generar el mapa
       // de sombras del pueblo cada vez que un habitante da un paso.
       const s=root.scale.z,p=root.position
       matrix.makeRotationZ(angle).scale(part.scale.set(s*(.24+.43*length),s*.22,1))
       matrix.setPosition(p.x+dx*s,p.y+dy*s,p.z+.005)
       add(circle,matrix,null,shade)
     }
     const close=count<limit&&(m.priority>=(m.rig?threshold*.88:threshold)||m.person.riding&&m.size>=24)
     if(close){
       count++
       detailed(m,clock)
       m.close=true
     }else{
       m.close=false
       silhouette(m)
     }
   }
   // También soltar referencias cuando desaparece una familia de la vista.
   for(const m of full){
     if(!m.close||!m.root.parent||!m.root.visible){
       m.rig=null
       full.delete(m)
     }
   }
   candidates.length=0
   finish()
 }
 return {collect,draw}
}

// Prueba de selección contra el cuerpo, independiente del nivel de detalle.
export function hitPerson(ray,roots,view,physics,tracked){
 const a=new T.Vector3(),b=new T.Vector3(),point=new T.Vector3()
 let best=Infinity,uid
 for(const root of roots){
   if(!root.visible||view.pixels(root.position)<6)continue
   a.copy(root.position);b.copy(a)
   const radius=root.scale.x*.24
   a.z+=.17*root.scale.z;b.z+=.94*root.scale.z
   if(ray.distanceSqToSegment(a,b,point)>radius*radius)continue
   const distance=point.distanceToSquared(ray.origin)
   if(distance>=best||root!==tracked?.root&&physics.occluded(ray.origin,point))continue
   best=distance;uid=root.userData.uid
 }
 return uid
}
