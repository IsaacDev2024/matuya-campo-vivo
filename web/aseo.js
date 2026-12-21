import * as T from 'three'
import {wasteSites} from './residuos.js'
import {texture} from './superficies.js'

// El pliegue superior y el nudo nacen de la misma superficie. Una base
// plana impide colocar el peso de la bolsa sobre un vértice aislado.
function sack(){
 const positions=[],colors=[],faces=[],steps=16
 const loop=[[0,.42],[.032,.8],[.16,.95],[.38,1],[.65,.84],[.81,.52],
   [.85,.19],[.88,.23],[.91,.14],[.978,.33],[1,.18],[.94,0]]
 for(let i=0;i<loop.length;i++){
   const [h,r]=loop[i]
   for(let j=0;j<steps;j++){
     const a=Math.PI*2*j/steps,fold=Math.sin(6*a+.76*h)
     const width=r*(.895+.059*Math.sin(3*a)+fold*(.03+.13*h*h))
     const z=h+Math.min(.045,h*.14,(1-h)*.41)*Math.sin(2*a+.38)
     const n=positions.length/3
     positions.push(Math.cos(a)*width+.19*h*h,Math.sin(a)*width*.94-.11*h,z)
     const c=(.68+.32*h+.14*fold)*(i===7?1.82:1)
     colors.push(c,c,c)
     if(!i)continue
     const b=n+(j===steps-1?1-steps:1)
     faces.push(n-steps,b-steps,n,n,b-steps,b)
   }
 }
 const shape=new T.BufferGeometry()
 shape.setAttribute('position',new T.Float32BufferAttribute(positions,3))
 shape.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 shape.setIndex(faces)
 shape.computeVertexNormals()
 return shape
}

// Tres lotes independientemente del inventario. El límite es solamente visual.
export function sanitation(scene,floor,physics){
 const fold=new T.PlaneGeometry(.077,.044,2,1)
 const p=fold.attributes.position
 for(const i of [0,2,3,5])p.setZ(i,i===5?.014:.003)
 fold.computeVertexNormals()
 const palette=[0xb49d63,0xe7e0c9,0x93553b,0x73a3a2]
 const paper=new T.InstancedMesh(fold,new T.MeshStandardMaterial({side:T.DoubleSide}),160)
 const sacks=new T.InstancedMesh(sack(),new T.MeshStandardMaterial({vertexColors:true,roughness:.58}),80)
 const shadowMap=texture(32,32,c=>{
   const g=c.createRadialGradient(16,16,4,16,16,16)
   g.addColorStop(0,'#211709d9');g.addColorStop(1,'#21170900')
   c.fillStyle=g;c.fillRect(0,0,32,32)
 })
 const shade=new T.InstancedMesh(new T.PlaneGeometry(),new T.MeshBasicMaterial(
   {map:shadowMap,transparent:true,depthWrite:false}),80)
 const pose=new T.Object3D()
 const batches=[paper,sacks,shade]
 paper.receiveShadow=sacks.receiveShadow=true
 for(const mesh of batches){mesh.count=0;scene.add(mesh)}
 let last='',items=[]
 return (state,furniture)=>{
   const zones=state?.zones
   // Evitar depender de la revisión del propio lote de bolsas o del
   // estacionamiento. Solo interesan otros objetos en las cinco zonas.
   const sites=Object.values(zones||{})
   const near=furniture.filter(o=>sites.some(s=>Math.abs(o.x-s.x)<3.16+o.a&&Math.abs(o.y-s.y)<2.16+o.b))
   const key=JSON.stringify([zones,near,physics.buildingRevision])
   if(key===last)return items
   last=key
   for(const m of batches)m.count=0
   const occupied=(x,y)=>physics.builtAt(x,y)||near.some(o=>Math.abs(x-o.x)<o.a+.13&&Math.abs(y-o.y)<o.b+.13)
   items=wasteSites(zones,floor,occupied)
   for(const {x,y,a,bottom,top} of items){
     pose.position.set(x,y,bottom)
     pose.rotation.set(0,0,x*47+y*19)
     pose.scale.set(a,a,top-bottom);pose.updateMatrix()
     sacks.setColorAt(sacks.count,new T.Color([0x333c3b,0x464d46,0x363f44][sacks.count%3]))
     sacks.setMatrixAt(sacks.count++,pose.matrix)
     pose.position.z+=.002
     pose.scale.set(a*3.55,a*3.49,1);pose.updateMatrix()
     shade.setMatrixAt(shade.count++,pose.matrix)
   }
   for(const {x,y,loose} of sites){
     for(let i=0;i<Math.min(loose,32)&&paper.count<paper.instanceMatrix.count;i++){
       const angle=i*2.4,r=.28+.184*Math.sqrt(i)
       const u=x+r*Math.cos(angle),v=y+r*Math.sin(angle)
       if(occupied(u,v)||items.some(b=>Math.hypot(u-b.x,v-b.y)<b.a))continue
       pose.position.set(u,v,floor.height(u,v)+.002)
       pose.rotation.set(0,0,angle*5.23)
       pose.scale.set(.6+.46*Math.abs(Math.sin(i)),.8+.29*Math.cos(i),1);pose.updateMatrix()
       paper.setColorAt(paper.count,new T.Color(palette[i%4]))
       paper.setMatrixAt(paper.count++,pose.matrix)
     }
   }
   for(const mesh of batches){
     mesh.visible=!!mesh.count
     mesh.instanceMatrix.needsUpdate=true
     if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true
     mesh.computeBoundingSphere()
   }
   return items
 }
}
