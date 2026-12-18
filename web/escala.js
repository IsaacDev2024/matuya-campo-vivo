import * as T from 'three'

// Ordenar una vez de mayor a menor, conservando la pareja matriz/color.
// El recorte afecta solo al dibujo. Los sólidos se construyeron con todas
// las piezas y se conservan también en el mapa lejano.
function order(mesh,fronts){
 const rows=[]
 const width=new T.Vector3()
 const round=mesh.geometry.type==='CylinderGeometry'
 for(let i=0;i<mesh.count;i++){
   const transform=new T.Matrix4(),color=new T.Color()
   mesh.getMatrixAt(i,transform)
   mesh.getColorAt(i,color)
   width.setFromMatrixScale(transform)
   if(round){width.x*=2;width.y*=2}
   const [a,b,c]=width.toArray().sort((x,y)=>x-y)
   rows.push({i,transform,color,size:Math.max(b,.24*Math.sqrt(b*c),a)})
 }
 rows.sort((a,b)=>b.size-a.size)
 // El mostrador debe poder recuperar los índices tras ordenar los lotes.
 const indices=mesh.geometry.type==='BoxGeometry'?new Uint32Array(rows.length):null
 rows.forEach(({transform,color,i:old},i)=>{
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

export function scaleDetail(grid){
 const levels=grid.structures.map(mesh=>{
   const visible=order(mesh,grid.fronts)
   const source=mesh.geometry
   const distant=source.type==='DodecahedronGeometry'?new T.IcosahedronGeometry(1):
     source.type==='CylinderGeometry'?new T.CylinderGeometry(1,1,1,5).rotateX(Math.PI/2):null
   return pixels=>{
     visible(pixels)
     if(distant)mesh.geometry=pixels<10?distant:source
   }
 })
 let last=0
 return (view,camera)=>{
   const pixels=camera.isOrthographicCamera?view.pixels():Infinity
   if(grid.counters?.visible){
     const g=grid.counters.geometry
     g.setDrawRange(0,pixels<30?g.userData.distant:Infinity)
   }
   if(pixels===last)return
   for(const show of levels)show(pixels)
   last=pixels
 }
}
