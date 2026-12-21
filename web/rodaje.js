import * as T from 'three'
import {texture} from './superficies.js'

export const finish=new T.MeshStandardMaterial({roughness:.78})
const painted=new T.MeshStandardMaterial({roughness:.76,vertexColors:true})
const matrix=new T.Matrix4(),scale=new T.Vector3()

// Lotes estáticos para las señales y la mototaxi con sus ocupantes.
export function rigid(group){
 const pieces=new Map(),spokes=[]
 group.updateMatrixWorld()
 group.traverseVisible(part=>{
   if(!part.isMesh||part.material.transparent)return
   if(!pieces.has(part.geometry))pieces.set(part.geometry,[])
   pieces.get(part.geometry).push(part)
 })
 group.clear()
 for(const [geometry,items] of pieces){
   const mesh=new T.InstancedMesh(geometry,geometry.attributes.color?painted:finish,items.length)
   items.forEach((part,i)=>{
     mesh.setMatrixAt(i,part.matrixWorld)
     mesh.setColorAt(i,part.material.color)
     const {spoke}=part.userData
     if(spoke!=null)spokes.push({mesh,i,part,spoke})
   })
   mesh.computeBoundingSphere()
   group.add(mesh)
 }
 if(spokes.length){
   let roll=0
   group.userData.roll=(distance,radius)=>{
     if(!distance)return
     roll=(roll+distance/radius)%(Math.PI*2)
     for(const {mesh,i,part,spoke} of spokes){
       part.rotation.x=spoke+roll
       part.updateMatrix()
       mesh.setMatrixAt(i,part.matrix)
     }
     spokes[0].mesh.instanceMatrix.needsUpdate=true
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
 function shadow({x,y,a,b,angle=0,contacts}){
   const z=floor?.height(x,y)??0
   matrix.makeRotationZ(angle).scale(scale.set(a*2.8,b*2.6,1)).setPosition(x,y,z+.004)
   mesh.setMatrixAt(mesh.count++,matrix)
   if(contacts)for(const point of contacts){
     matrix.makeRotationZ(angle).scale(scale.set(.29,.224,1)).setPosition(point.x,point.y,point.z+.004)
     mesh.setMatrixAt(mesh.count++,matrix)
   }
 }
 return (cars,parked)=>{
   let count=cars.length+parked.length
   for(const car of cars)count+=car.contacts?.length||0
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
