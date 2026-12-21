import * as T from 'three'

// Un búfer reutilizable por geometría. Cada geometría tiene un solo material
// dentro del lote. Solo se sube a la GPU el prefijo de instancias en uso.
export function instances(scene){
 const groups=new Map()
 function create(geo,material,capacity){
   const mesh=new T.InstancedMesh(geo,material,capacity)
   mesh.count=0
   mesh.frustumCulled=false // El llamante ya recortó los elementos por cámara.
   mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
   mesh.receiveShadow=material.isMeshStandardMaterial
   mesh.castShadow=!!geo.userData.caster
   scene.add(mesh)
   return mesh
 }
 function add(geo,matrix,color,material){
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
   if(color){
     mesh.setColorAt(mesh.count,color)
     if(!mesh.count)mesh.instanceColor.setUsage(T.DynamicDrawUsage)
   }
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
