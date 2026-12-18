import * as T from 'three'

// Dos lotes de geometría compartida. El límite afecta al dibujo, nunca al inventario.
export function sanitation(scene,floor){
 const box=new T.BoxGeometry(.088,.051,.003)
 const bag=new T.DodecahedronGeometry(.085)
 const knot=new T.InstancedMesh(bag,new T.MeshStandardMaterial({color:0x5e6951}),80)
 const palette=[0xeec065,0xe7e0c9,0x93553b,0x73a3a2]
 const paper=new T.InstancedMesh(box,new T.MeshStandardMaterial(),160)
 const sacks=new T.InstancedMesh(bag,new T.MeshStandardMaterial({color:0x35413e}),80)
 const pose=new T.Object3D()
 for(const mesh of [paper,sacks,knot]){mesh.count=0;scene.add(mesh)}
 let last=''
 return state=>{
   const zones=Object.values(state?.zones||{})
   const key=JSON.stringify(zones)
   if(key===last)return
   last=key
   paper.count=sacks.count=knot.count=0
   for(const {x,y,loose,bags} of zones){
     for(let i=0;i<Math.min(loose,32)&&paper.count<paper.instanceMatrix.count;i++){
       const angle=i*2.4,r=.32+.17*Math.sqrt(i)
       const u=x+r*Math.cos(angle),v=y+r*Math.sin(angle)
       pose.position.set(u,v,floor.height(u,v)+.003)
       pose.rotation.set(.018,.012,angle)
       pose.scale.set(1,1,1);pose.updateMatrix()
       paper.setColorAt(paper.count,new T.Color(palette[i%4]))
       paper.setMatrixAt(paper.count++,pose.matrix)
     }
     for(let i=0;i<Math.min(bags,16)&&sacks.count<sacks.instanceMatrix.count;i++){
       const u=x-.55+(i%4)*.35,v=y-.55-Math.floor(i/4)*.33
       pose.position.set(u,v,floor.height(u,v)+.094)
       pose.rotation.set(.1,0,i);pose.scale.set(1,1,1.19);pose.updateMatrix()
       sacks.setMatrixAt(sacks.count++,pose.matrix)
       pose.position.z+=.096
       pose.scale.set(.31,.26,.26);pose.updateMatrix()
       knot.setMatrixAt(knot.count++,pose.matrix)
     }
   }
   for(const mesh of [paper,sacks,knot]){
     mesh.instanceMatrix.needsUpdate=true
     if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true
     mesh.computeBoundingSphere()
   }
 }
}
