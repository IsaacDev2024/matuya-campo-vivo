import * as T from 'three'

// La vivienda en reserva y la obra ocupan el mismo solar. Al entrar una
// familia, el modelo permanente de territory.js sustituye esta representación.
export function publicWorks(scene){
 const mesh=new T.InstancedMesh(new T.BoxGeometry(1,1,1),new T.MeshStandardMaterial({roughness:.9}),128)
 mesh.count=0
 scene.add(mesh)
 let key=''
 const pose=new T.Object3D()
 function part(x,y,z,width,length,height,color,tilt=0){
   pose.position.set(x,y,z)
   pose.scale.set(width,length,height)
   pose.rotation.set(tilt,0,0);pose.updateMatrix()
   mesh.setColorAt(mesh.count,new T.Color(color))
   mesh.setMatrixAt(mesh.count++,pose.matrix)
 }
 return w=>{
   const v=w.lab?.flags?.infrastructure?w.village:null
   if(!v){mesh.count=0;key='';return}
   const current=JSON.stringify([v.tasks,v.constructionSite])
   if(current===key)return
   key=current;mesh.count=0
   for(const [job,task] of Object.entries(v.tasks)){
     const {x,y}=task
     for(const d of [-.5,.5]){
       part(x+d,y,.27,.06,.08,.52,0x66472e)
       part(x+d,y,.08,.28,.2,.08,0x393b38)
     }
     for(let i=-3;i<=3;i++)part(x+i*.16,y,.45,.16,.07,.16,i%2?0xf7ede0:0xd67416)
   }
   const build=v.tasks['Construcción']
   const site=v.constructionSite||(build?.work?{x:build.x,y:build.y+1.5}:null)
   if(site){
     const {x,y}=site,stage=build?build.work/360:1
     part(x,y,.1,2.1,1.8,.18,0x988f7c)
     const h=.2+stage*1.05
     for(const dx of [-.88,.88])part(x+dx,y,.18+h/2,.16,1.46,h,0xd9986d)
     part(x,y+.7,.18+h/2,1.75,.16,h,0xe4b381)
     for(const dx of [-.62,.62])part(x+dx,y-.7,.18+h/2,.62,.15,h,0xf5d397)
     if(stage>.8)for(const d of [-1,1])part(x,y+.48*d,.33+h,2.28,1.12,.12,0x994634,-.38*d)
   }
   mesh.instanceMatrix.needsUpdate=true
   if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true
   mesh.computeBoundingSphere()
 }
}
