import assert from 'node:assert/strict'
import test from 'node:test'
import {register} from 'node:module'
import {metresPerUnit,milking,observer} from '../../web/medidas.js'

register('../../ops/agricultura/three.mjs',import.meta.url)
const T=await import('three')
const {cow,hen}=await import('../../web/corral.js')
const {drawing,contact}=await import('../../web/piezas-rurales.js')
const {bovineNeck,ruralAnatomy}=await import('../../web/anatomia-rural.js')

// Reproducir en CPU la interpolación de jointMaterial para comprobar las
// superficies, además del punto central de colisión que usa el navegador.
function sweep(pose,detail=2,care=0,dark=0){
 const bounds=new T.Box3(),head=new T.Box3(),p=new T.Vector3(),q=new T.Quaternion()
 const low=new T.Box3(),peck=new T.Box3()
 let radius=0,clearance=0
 const {part}=drawing((g,m,c,joint)=>{
   if(g===contact)return
   const {position,influence,pivotZ}=g.attributes
   for(let i=0;i<position.count;i++){
     p.fromBufferAttribute(position,i)
     if(joint){
       const k=influence.getX(i),h=joint.quaternion,z=pivotZ.getX(i)
       q.set(k*h.x,k*h.y,k*h.z,1-k+k*h.w).normalize()
       p.z-=z;p.applyQuaternion(q);p.z+=z
     }
     p.applyMatrix4(m)
     bounds.expandByPoint(p)
     if(g.name.endsWith('/cabeza')){
       head.expandByPoint(p)
       if(p.z<.09)low.expandByPoint(p)
       if(p.z<.004)peck.expandByPoint(p)
     }
     if(pose===hen){
       radius=Math.max(radius,(p.x-.018)**2+p.y**2)
       // Dos sondas con el radio de la cámara, las mismas que room().
       clearance=Math.max(clearance,Math.min(p.x**2,(p.x-.042)**2)+p.y**2)
     }
   }
 })
 for(let i=0;i<=(detail===2?180:0);i++)pose(part,7,detail,i/12,care,dark)
 return {bounds,head,low,peck,radius:Math.sqrt(radius),clearance:Math.sqrt(clearance)}
}

test('la vaca conserva los cuatro apoyos dentro del sólido utilizado por herds',()=>{
 for(const level of [0,1,2]){
   const {bounds:{min,max},head}=sweep(cow,level)
   assert.ok(min.x>=-.327&&max.x<=.553)
   assert.ok(min.y>=-.114&&max.y<=.114)
   assert.ok(min.z>=0&&min.z<.001&&max.z+milking.ground<=.48)
   if(level===2){
     const height=(head.min.z+milking.ground-.008)*metresPerUnit
     assert.ok(height>0&&height<.06,'alcance del morro sobre el pasto')
   }
 }
 const {position:p,influence}=ruralAnatomy().cow.attributes
 const feet=new Set(),teats=new Set()
 for(let i=0;i<p.count;i++){
   const x=p.getX(i)+bovineNeck.x,y=p.getY(i),z=p.getZ(i)
   if(z===0){
     assert.equal(influence.getX(i),0)
     feet.add(Math.sign(x)+','+Math.sign(y))
   }
   if(Math.abs(Math.abs(x+milking.back)-milking.halfGrip)<1e-6&&
      Math.abs(Math.abs(y)-milking.side)<1e-6&&
      Math.abs(z+milking.ground-milking.height)<.02)teats.add(x+','+y)
 }
 assert.equal(feet.size,4)
 assert.equal(teats.size,4)
})

test('pico y dedos caben en el espacio del patio durante el picoteo',()=>{
 for(const level of [0,1,2]){
   const {bounds:{min,max},radius,clearance}=sweep(hen,level)
   assert.ok(radius<=.12)
   assert.ok(clearance<=observer.radius)
   assert.ok(min.z>=0&&min.z<.001)
   assert.ok(max.z*metresPerUnit<.60)
 }
 const {head,low,peck}=sweep(hen,2,1)
 assert.ok(head.min.z>0&&head.min.z*metresPerUnit<.02)
 assert.ok(low.max.x<=.127&&low.min.y>=-.023&&low.max.y<=.023)
 assert.ok(peck.max.x>.085&&peck.max.x<=.094)
})

test('el ordeño y la noche modulan el gesto sin desplazar los pies',()=>{
 for(const [pose,care,dark] of [[cow,1,0],[hen,0,1]]){
   const rest=sweep(pose)
   const calm=sweep(pose,2,care,dark)
   assert.ok(calm.head.min.z>rest.head.min.z)
   assert.equal(calm.bounds.min.z,rest.bounds.min.z)
 }
})
