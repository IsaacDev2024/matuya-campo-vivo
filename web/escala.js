import * as T from 'three'

// Ordenar una vez de mayor a menor, conservando la pareja matriz/color.
// El recorte afecta solo al dibujo. Los sólidos se construyeron con todas
// las piezas y se conservan también en el mapa lejano.
function order(mesh){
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
   rows.push({transform,color,size:Math.max(b,.24*Math.sqrt(b*c),a)})
 }
 rows.sort((a,b)=>b.size-a.size)
 rows.forEach(({transform,color},i)=>{
   mesh.setMatrixAt(i,transform)
   mesh.setColorAt(i,color)
 })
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
   const visible=order(mesh)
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
   if(pixels===last)return
   for(const show of levels)show(pixels)
   last=pixels
 }
}
