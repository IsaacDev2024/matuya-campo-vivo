import * as T from 'three'

// Ordenar una vez de mayor a menor, conservando la pareja matriz/color.
// El recorte afecta solo al dibujo. Los sólidos se construyeron con todas
// las piezas y se conservan también en el mapa lejano.
function order(mesh,fronts){
 const rows=[]
 const finish=mesh.geometry.attributes.finishId
 const width=new T.Vector3()
 const round=mesh.geometry.type==='CylinderGeometry'
 for(let i=0;i<mesh.count;i++){
   const transform=new T.Matrix4(),color=new T.Color()
   mesh.getMatrixAt(i,transform)
   mesh.getColorAt(i,color)
   width.setFromMatrixScale(transform)
   if(round){width.x*=2;width.y*=2}
   const [a,b,c]=width.toArray().sort((x,y)=>x-y)
   rows.push({i,transform,color,skin:finish?.getX(i),size:Math.max(b,.24*Math.sqrt(b*c),a)})
 }
 rows.sort((a,b)=>b.size-a.size)
 // El mostrador debe poder recuperar los índices tras ordenar los lotes.
 const indices=mesh.geometry.type==='BoxGeometry'?new Uint32Array(rows.length):null
 rows.forEach(({transform,color,i:old,skin},i)=>{
   if(finish)finish.setX(i,skin)
   if(indices)indices[old]=i
   mesh.setMatrixAt(i,transform)
   mesh.setColorAt(i,color)
 })
 if(indices)for(const front of fronts.values())for(const part of front.parts){
   if(part.mesh===mesh)part.i=indices[part.i]
 }
 mesh.computeBoundingSphere()
 const sizes=rows.map(r=>r.size)
 return pixels=>{
   const min=.72/pixels
   let low=0,high=sizes.length
   while(low<high){
     const mid=(low+high)>>1
     if(sizes[mid]>=min)low=mid+1
     else high=mid
   }
   mesh.count=low
 }
}

// A poca distancia una sola malla puede abarcar toda la vereda. Usar
// una copia compacta de los sectores visibles. El original ordenado sigue
// siendo la referencia de las fachadas que se abren o cierran durante el día.
function sectors(source){
 const cells=new Map(),matrix=new T.Matrix4(),p=new T.Vector3(),size=new T.Vector3()
 const box=source.geometry.type==='BoxGeometry'
 for(let i=0;i<source.count;i++){
   source.getMatrixAt(i,matrix)
   p.setFromMatrixPosition(matrix);size.setFromMatrixScale(matrix)
   const r=size.length()*(box?.5:1)
   const key=r>6?'grande':Math.floor(p.x/8)*4096+Math.floor(p.y/8)
   if(!cells.has(key))cells.set(key,{sphere:new T.Sphere(),indices:[],visible:false})
   const cell=cells.get(key)
   cell.sphere.union(new T.Sphere(p,r))
   cell.height=Math.max(cell.height||0,Math.min(6,p.z+r))
   cell.indices.push(i)
 }
 const geometry=box?source.geometry.clone():source.geometry
 const draw=new T.InstancedMesh(geometry,source.material,source.count)
 draw.instanceColor=new T.InstancedBufferAttribute(new Float32Array(source.count*3),3)
 draw.castShadow=source.castShadow;draw.receiveShadow=source.receiveShadow
 draw.frustumCulled=false;draw.visible=false
 source.parent.add(draw)
 const layers=[[source.instanceMatrix,draw.instanceMatrix],[source.instanceColor,draw.instanceColor]]
 if(box)layers.push([source.geometry.attributes.finishId,geometry.attributes.finishId])
 for(const [,target] of layers)target.setUsage(T.DynamicDrawUsage)
 const region=new T.Sphere()
 let version=-1,limit=-1
 return (frustum,sunX,sunY,moved)=>{
   source.visible=!frustum
   draw.visible=!!frustum
   if(!frustum)return
   let dirty=source.instanceMatrix.version!==version||limit!==source.count
   // Incluir la proyección de las sombras de cada sector. La copa de un
   // árbol cuya base salió de la vista aún puede oscurecer una fachada.
   if(moved||dirty)for(const cell of cells.values()){
     region.copy(cell.sphere)
     const z=cell.height*.5
     region.center.x+=sunX*z;region.center.y+=sunY*z
     region.radius+=1+z*Math.hypot(sunX,sunY)
     const active=frustum.intersectsSphere(region)
     if(cell.visible!==active){cell.visible=active;dirty=true}
   }
   if(!dirty)return
   version=source.instanceMatrix.version;limit=source.count
   for(const [from,to] of layers){
     let offset=0
     const a=from.array,b=to.array,stride=from.itemSize
     for(const {indices,visible} of cells.values()){
       if(!visible)continue
       for(const i of indices){
         if(i>=limit)break
         for(let k=i*stride,end=k+stride;k<end;k++)b[offset++]=a[k]
       }
     }
     draw.count=offset/stride
     to.clearUpdateRanges()
     if(offset)to.addUpdateRange(0,offset)
     to.needsUpdate=true
   }
 }
}

// Barandillas, listones, flores y marcos vienen ordenados por barrios.
// Agrupar solo los barrios visibles mantiene una llamada por geometría.
// Si el mostrador oculta un marco se invalida la copia de ese lote.
function joinCloseups(rows){
 const groups=new Map()
 for(const mesh of rows){
   const geo=mesh.geometry
   if(!groups.has(geo))groups.set(geo,{geo,parts:[]})
   mesh.visible=false
   groups.get(geo).parts.push({mesh,active:false})
 }
 return (frustum,view,moved)=>{
   for(const group of groups.values()){
     const {parts,geo}=group
     let dirty=false,count=0
     for(const p of parts){
       const {instanceMatrix,boundingSphere}=p.mesh
       if(moved){
         const active=!!frustum&&frustum.intersectsSphere(boundingSphere)&&view.pixels(boundingSphere.center)>27
         if(active!==p.active){p.active=active;dirty=true}
       }
       if(p.active){
         if(p.version!==instanceMatrix.version)dirty=true
         p.version=instanceMatrix.version
         count+=p.mesh.count
       }
     }
     if(!dirty)continue
     let draw=group.draw
     if(!count){if(draw)draw.visible=false;continue}
     if(!draw||draw.instanceMatrix.count<count){
       if(draw){draw.removeFromParent();draw.dispose()}
       const base=parts[0].mesh
       const cap=Math.max(512,Math.ceil(count*1.32))
       draw=group.draw=new T.InstancedMesh(geo,base.material,cap)
       draw.instanceColor=new T.InstancedBufferAttribute(new Float32Array(cap*3),3)
       draw.instanceMatrix.setUsage(T.DynamicDrawUsage)
       draw.instanceColor.setUsage(T.DynamicDrawUsage)
       draw.frustumCulled=false
       base.parent.add(draw)
     }
     draw.count=count;draw.visible=true
     let first=0
     for(const {active,mesh} of parts){
       if(!active)continue
       draw.instanceMatrix.array.set(mesh.instanceMatrix.array,first*16)
       draw.instanceColor.array.set(mesh.instanceColor.array,first*3)
       first+=mesh.count
     }
     for(const attr of [draw.instanceMatrix,draw.instanceColor]){
       attr.clearUpdateRanges()
       attr.addUpdateRange(0,count*attr.itemSize)
       attr.needsUpdate=true
     }
   }
 }
}

export function scaleDetail(grid,sun){
 const nearby=joinCloseups(grid.closeups)
 const levels=grid.structures.map(mesh=>{
   const visible=order(mesh,grid.fronts),local=sectors(mesh)
   const source=mesh.geometry
   const distant=source.type==='DodecahedronGeometry'?new T.IcosahedronGeometry(1):
     source.type==='CylinderGeometry'?new T.CylinderGeometry(1,1,1,5).rotateX(Math.PI/2):null
   return (pixels,frustum,x,y,moved)=>{
     visible(pixels)
     if(distant)mesh.geometry=pixels<10?distant:source
     local(frustum,x,y,moved)
   }
 })
 const frustum=new T.Frustum(),projection=new T.Matrix4()
 let last=0,sx,sy,store
 return (view,camera,moved=true)=>{
   const pixels=camera.isOrthographicCamera?view.pixels():Infinity
   const active=pixels>22
   const z=Math.max(1,sun.position.z-sun.target.position.z)
   const x=Math.round(4*(sun.target.position.x-sun.position.x)/z)/4
   const y=Math.round(4*(sun.target.position.y-sun.position.y)/z)/4
   const changed=moved||pixels!==last||x!==sx||y!==sy
   if(active&&changed)frustum.setFromProjectionMatrix(projection.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
   if(grid.counters?.visible){
     const g=grid.counters.geometry
     if(changed||store!==g)g.userData.clip?.(pixels>=30?frustum:null,view)
     store=g
   }
   if(!changed&&!active)return
   nearby(active?frustum:null,view,changed)
   for(const show of levels)show(pixels,active?frustum:null,x,y,changed)
   last=pixels;sx=x;sy=y
 }
}
