import * as T from 'three'

// La vivienda en reserva y la obra ocupan el mismo solar. Al entrar una
// familia, el modelo permanente de territory.js sustituye esta representación.
export function publicWorks(scene){
 let mesh=new T.InstancedMesh(new T.BoxGeometry(1,1,1),new T.MeshStandardMaterial({roughness:.9}),320)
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
 return (w,physics,panes=[],fronts=null)=>{
   const v=w.lab?.flags?.infrastructure?w.village:null
   if(!v){mesh.count=0;key='';physics?.sites([]);return}
   if(fronts)for(const h of w.homes)fronts.get(h.id)?.maintain?.(h.condition)
   const jobs=(w.lab.shifts??[]).filter(s=>s.site&&s.day===w.day&&s.minutes<90&&w.minute<720)
   const houses=w.homes.filter(h=>h.buildPlan)
   const stores=w.homes.filter(h=>h.store)
   const stages=houses.map(h=>[h.id,Math.floor(5*h.buildPlan.minutes/h.buildPlan.target)])
   const current=JSON.stringify([v.tasks,v.constructionSite,v.vacant,stages,stores.map(h=>[h.id,h.store.id,h.store.good]),jobs.map(s=>[s.site,Math.floor(s.minutes/30)])])
   if(current===key)return
   key=current;mesh.count=0
   const capacity=320+12*(houses.length+jobs.length)+25*stores.length
   if(mesh.instanceMatrix.count<capacity){
     scene.remove(mesh);mesh.dispose()
     mesh=new T.InstancedMesh(mesh.geometry,mesh.material,capacity)
     mesh.count=0;scene.add(mesh)
   }
   // EMPRESAS.md define el toldo como señal de la sede. El patio es el
   // destino de los familiares en Paths.java. Dejarlo libre incluso si
   // se adjudica la tienda mientras la familia ya se encuentra allí.
   for(const {x,y,id,store} of stores){
     const color={milk:0x3879a7,oil:0x558035,eggs:0xd07829}[store.good]
     const pane=panes.find(p=>p.id===id&&p.x>=x&&p.z<.9)??
       {x:x+.54,y:y-.66,z:.55,width:.31,height:.38}
     // Apoyar el toldo en la fachada a la altura del dintel. La esquina
     // inferior deja más de dos metros libres sobre el patio.
     const bay=fronts?.get(id)
     const wall=bay?.face??pane.y,z=Math.max(.897,(bay?.top??.84)+.067)
     const cx=bay?(bay.left+bay.right)/2:pane.x
     const span=bay?bay.right-bay.left+.13:1
     const pitch=span/7
     for(const side of [-1,1]){
       part(cx+side*(span/2-.026),wall-.021,z-.061,.028,.046,.23,0x744628)
       part(cx+side*(span/2-.026),wall-.138,z-.045,.027,.371,.026,0x744628,.235)
     }
     for(let i=-3;i<=3;i++){
       const c=i%2?color:0xfff3cb
       part(cx+i*pitch,wall-.152,z,pitch,.42,.027,c,.245)
       part(cx+i*pitch,wall-.352,z-.079,pitch,.022,.058,c)
       part(cx+i*pitch,wall-.352,z-.115,pitch*.82,.022,.014,c)
     }
   }
   for(const [id,stage] of stages){
     const {x,y}=w.homes[id-1]
     for(const side of [-1,1]){
       part(x+1.04,y+.48*side,.56,.055,.055,1.12,0x98653d)
       part(x+.72,y+.48*side,.89,.68,.06,.07,0xc3915e)
     }
     part(x+1.04,y,.91,.1,1.06,.06,0xd4ae77)
     for(let i=0;i<=stage;i++)part(x+1,y,.1+i*.14,.11,.88,.125,i%2?0xbd653e:0xdf8346)
   }
   for(const s of jobs){
     const {x,y}=w.homes[s.site-1]
     for(const dx of [-.67,.67])part(x+dx,y-.765,.55,.05,.05,1.1,0x385764)
     part(x,y-.765,.31,1.51,.15,.049,0xbf8749)
     part(x,y-.765,1.05,1.4,.04,.065,0xebaa31)
     for(let i=0;i<=Math.floor(s.minutes/30);i++)part(x-.4+i*.28,y-.765,.388,.23,.11,.108,0xad5230)
   }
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
   // La valla aparece al asignar el solar, antes del primer minuto de obra.
   // Desviar desde entonces a los peatones evita que el cimiento nazca bajo
   // sus pies. En una mejora de vivienda ya existe la colisión de la casa.
   if(build&&!build.occupant)sites.push({x:build.x,y:build.y+1.5,stage:Math.min(1,(build.work||0)/360)})
   physics?.sites(sites)
   for(const {x,y,stage=1,condition=100} of sites){
     if(stage===0){
       for(const dx of [-1,1])for(const dy of [-.85,.85])part(x+dx,y+dy,.24,.055,.055,.48,0x77543a)
       for(const side of [-1,1]){
         part(x+side,y,.38,.034,1.7,.05,0xeab34c)
         part(x,y+.85*side,.38,2,.034,.05,0xeab34c)
       }
       continue
     }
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
