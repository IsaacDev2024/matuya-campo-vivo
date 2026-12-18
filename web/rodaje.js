import * as T from 'three'
import {texture} from './superficies.js'

export const finish=new T.MeshStandardMaterial({roughness:.78})
const rim=new T.CylinderGeometry(1,1,1,20)
const matrix=new T.Matrix4(),scale=new T.Vector3(),tint=new T.Color()

// Construir los ejes, tapacubos y pernos con el mismo cilindro. Las
// coordenadas son locales. En los autobuses compensar la escala del chasis.
export function axles(add,xs,y,r,width,stretch=1){
 for(const x of xs)for(const s of [-1,1]){
   const edge=s*(y+width*.5)
   add(0x242d35,x,s*y,r,r*stretch,width,r,rim)
   add(0xa1afb0,x,edge,r,r*.59*stretch,.012,r*.59,rim)
   add(0x455158,x,edge+s*.007,r,r*.227*stretch,.012,r*.227,rim)
   for(let i=0;i<5;i++){
     const a=i*Math.PI*.4,d=r*.414
     const m=add(0x38434a,x+d*Math.cos(a)*stretch,edge+s*.009,r+d*Math.sin(a),
       r*.076*stretch,.01,r*.076,rim)
     m.userData.bolt={x,r,d,a,stretch}
   }
 }
}

// Agrupar también los pasajeros de una mototaxi y las ventanillas del
// colectivo. Las piezas que giran siguen formando parte de su lote.
export function rigid(group){
 const pieces=new Map(),spokes=[],bolts=[],beacons=[]
 group.updateMatrixWorld()
 group.traverseVisible(part=>{
   if(!part.isMesh||part.material.transparent)return
   if(!pieces.has(part.geometry))pieces.set(part.geometry,[])
   pieces.get(part.geometry).push(part)
 })
 group.clear()
 for(const [geometry,items] of pieces){
   const mesh=new T.InstancedMesh(geometry,finish,items.length)
   items.forEach((part,i)=>{
     mesh.setMatrixAt(i,part.matrixWorld)
     mesh.setColorAt(i,part.material.color)
     const {spoke,bolt,beacon}=part.userData
     if(spoke!=null)spokes.push({mesh,i,part,spoke})
     if(bolt)bolts.push({mesh,i,...bolt})
     if(beacon)beacons.push({mesh,i,color:part.material.color,beacon})
   })
   mesh.computeBoundingSphere()
   group.add(mesh)
 }
 if(bolts.length||spokes.length||beacons.length){
   let roll=0,elapsed=0
   group.userData.roll=(d,radius,seconds=0)=>{
     if(d>.000001&&d<1.6){
       roll=(roll+d/radius)%(Math.PI*2)
       for(const {mesh,i,part,spoke} of spokes){
         part.rotation.x=spoke+roll
         part.updateMatrix()
         mesh.setMatrixAt(i,part.matrix)
       }
       for(const {mesh,i,x,r,a,d,stretch} of bolts){
         const arr=mesh.instanceMatrix.array
         arr[i*16+12]=x+d*stretch*Math.cos(a-roll)
         arr[i*16+14]=r+d*Math.sin(a-roll)
       }
       if(bolts.length)bolts[0].mesh.instanceMatrix.needsUpdate=true
       if(spokes.length)spokes[0].mesh.instanceMatrix.needsUpdate=true
     }
     if(beacons.length&&seconds){
       elapsed+=seconds
       const glow=Math.sin(elapsed*Math.PI*1.55)
       for(const {mesh,i,color,beacon} of beacons)
         mesh.setColorAt(i,tint.copy(color).multiplyScalar(1.78+.71*beacon*glow))
       beacons[0].mesh.instanceColor.needsUpdate=true
     }
   }
 }
 return group
}

// Sombra de contacto compartida. No se recalcula el mapa solar al circular.
// El suelo es el mismo que para los peatones, incluidas las plazoletas.
export function vehicleShadows(scene,floor){
 const map=texture(64,64,ctx=>{
   const g=ctx.createRadialGradient(32,32,1,32,32,32)
   g.addColorStop(0,'#fff');g.addColorStop(.48,'#ffffffaa');g.addColorStop(1,'#ffffff00')
   ctx.fillStyle=g;ctx.fillRect(0,0,64,64)
 })
 const mat=new T.MeshBasicMaterial({map,color:0x201806,transparent:true,opacity:.59,depthWrite:false})
 const surface=new T.PlaneGeometry()
 let mesh,last
 function shadow({x,y,a,b,angle=0}){
   const z=floor?.height(x,y)??0
   matrix.makeRotationZ(angle).scale(scale.set(a*2.8,b*2.6,1)).setPosition(x,y,z+.004)
   mesh.setMatrixAt(mesh.count++,matrix)
 }
 return (cars,parked)=>{
   const count=cars.length+parked.length
   if(!mesh||mesh.instanceMatrix.count<count){
     if(mesh){mesh.removeFromParent();mesh.dispose()}
     last=null
     mesh=new T.InstancedMesh(surface,mat,Math.max(64,count*2))
     mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
     mesh.frustumCulled=false;scene.add(mesh)
   }
   const rebuild=last!==parked
   last=parked
   mesh.visible=!!count
   if(!count)return
   // La parte fija del búfer solo se actualiza al llegar otro estacionamiento.
   mesh.count=rebuild?0:parked.length
   if(rebuild)for(const p of parked)shadow(p)
   for(const p of cars)shadow(p)
   if(!rebuild&&!cars.length)return
   mesh.instanceMatrix.clearUpdateRanges()
   mesh.instanceMatrix.addUpdateRange(rebuild?0:parked.length*16,(rebuild?count:cars.length)*16)
   mesh.instanceMatrix.needsUpdate=true
 }
}
