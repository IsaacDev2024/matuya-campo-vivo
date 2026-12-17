import * as T from 'three'

// La vivienda en reserva y la obra ocupan el mismo solar. Al entrar una
// familia, el modelo permanente de territory.js sustituye esta representación.
export function publicWorks(scene){
 const mesh=new T.InstancedMesh(new T.BoxGeometry(1,1,1),new T.MeshStandardMaterial({roughness:.9}),320)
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
 return (w,physics)=>{
   const v=w.lab?.flags?.infrastructure?w.village:null
   if(!v){mesh.count=0;key='';physics?.sites([]);return}
   const current=JSON.stringify([v.tasks,v.constructionSite,v.vacant])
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
   const sites=[...(v.vacant??(v.constructionSite?[v.constructionSite]:[]))]
   if(build?.work&&!build.occupant)sites.push({x:build.x,y:build.y+1.5,stage:Math.min(1,build.work/360)})
   physics?.sites(sites)
   for(const {x,y,stage=1,condition=100} of sites){
     part(x,y,.1,2.1,1.8,.18,0x988f7c)
     if(stage<.2){
       for(const dx of [-.87,.87])for(const dy of [-.7,.7])part(x+dx,y+dy,.48,.07,.07,.75,0x715745)
       for(let n=0;n<4;n++)part(x-.4,y,.23+n*.085,.96,.3,.08,0xa96a45)
       continue
     }
     const h=Math.min(1.25,.15+stage*1.52)
     for(const dx of [-.88,.88])part(x+dx,y,.18+h/2,.16,1.46,h,0xd9986d)
     part(x,y+.7,.18+h/2,1.75,.16,h,0xe4b381)
     for(const dx of [-.62,.62])part(x+dx,y-.7,.18+h/2,.62,.15,h,0xf5d397)
     if(stage>=.65){
       part(x,y-.7,.17+h,1.8,.16,.14,0x64392d)
       for(const d of [-1,1])part(x,y+.48*d,.4+h,2.28,1.12,.12,condition<70?0x76564a:0xa5442e,-.38*d)
     }
     if(stage>=.9){
       part(x,y-.71,.67,.54,.11,.97,0x426454)
       for(const dx of [-.62,.62]){
         part(x+dx,y-.79,.92,.32,.05,.42,0x345867)
         part(x+dx,y-.82,.92,.028,.04,.42,0xffefcc)
         part(x+dx,y-.82,.92,.32,.04,.028,0xffefcc)
       }
     }
   }
   mesh.instanceMatrix.needsUpdate=true
   if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true
   mesh.computeBoundingSphere()
 }
}
