import * as T from 'three'
import {ground} from './marchas.js'

// Dos lotes de geometría compartida. El límite afecta al dibujo, nunca al inventario.
export function sanitation(scene){
 const box=new T.BoxGeometry(.19,.115,.018)
 const bag=new T.DodecahedronGeometry(.15)
 const palette=[0xeec065,0xe7e0c9,0x93553b,0x73a3a2]
 const paper=new T.InstancedMesh(box,new T.MeshStandardMaterial(),160)
 const sacks=new T.InstancedMesh(bag,new T.MeshStandardMaterial({color:0x35413e}),80)
 const pose=new T.Object3D()
 for(const mesh of [paper,sacks]){mesh.count=0;scene.add(mesh)}
 let last=''
 return state=>{
   const zones=Object.values(state?.zones||{})
   const key=JSON.stringify(zones)
   if(key===last)return
   last=key
   paper.count=sacks.count=0
   for(const {x,y,loose,bags} of zones){
     for(let i=0;i<Math.min(loose,32);i++){
       const angle=i*2.4,r=.32+.17*Math.sqrt(i)
       const u=x+r*Math.cos(angle),v=y+r*Math.sin(angle)
       pose.position.set(u,v,ground(u,v)+.06)
       pose.rotation.set(.07,.09,angle)
       pose.scale.set(1,1,1);pose.updateMatrix()
       paper.setColorAt(paper.count,new T.Color(palette[i%4]))
       paper.setMatrixAt(paper.count++,pose.matrix)
     }
     for(let i=0;i<Math.min(bags,16);i++){
       const u=x-.55+(i%4)*.35,v=y-.55-Math.floor(i/4)*.33
       pose.position.set(u,v,ground(u,v)+.21)
       pose.rotation.set(.1,0,i);pose.scale.set(1,1,1.35);pose.updateMatrix()
       sacks.setMatrixAt(sacks.count++,pose.matrix)
     }
   }
   for(const mesh of [paper,sacks]){
     mesh.instanceMatrix.needsUpdate=true
     if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true
     mesh.computeBoundingSphere()
   }
 }
}
