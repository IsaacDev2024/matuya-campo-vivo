// Separación de muy corto alcance en pantalla. Las reservas del modelo siguen
// siendo la única fuente de verdad. Ni el desvío ni la cámara entran al reloj.
const angles=18
const offsets=Array.from({length:angles},(_,i)=>{
 const a=(i%2?-1:1)*Math.ceil(i/2)*Math.PI*2/angles
 return [Math.cos(a),Math.sin(a)]
})
const key=(x,y)=>x*4096+y
const spacing=m=>Math.min(.235,m.root.scale.x*.21)
export function separation(world){
 const cells=new Map()
 const bins=[]
 let count=0
 function begin(){
   cells.clear()
   count=0
 }
 function close(x,y,r){
   for(let i=Math.floor(x-.5);i<=Math.floor(x+.5);i++){
     for(let j=Math.floor(y-.5);j<=Math.floor(y+.5);j++){
       const bucket=cells.get(key(i,j))
       if(!bucket)continue
       for(const other of bucket){
         const p=other.root.position
         if((x-p.x)**2+(y-p.y)**2<(r+spacing(other))**2)return true
       }
     }
   }
   return false
 }
 function place(m,dt){
   if(m.indoor||m.unplaced||m.person.action==='Ambulancia en camino')return
   const root=m.root,p=root.position
   const x=p.x,y=p.y,r=spacing(m)
   const decay=Math.exp(-dt/85)
   let ox=m.shiftX||0,oy=m.shiftY||0
   const previous=Math.hypot(ox,oy)
   function free(u,v){
     return !close(u,v,r)&&!world.vehicleAt(u,v)&&!world.crossing(x,y,u,v)
   }
   // Regreso gradual a la trayectoria cuando queda libre.
   if(!close(x,y,r)&&!world.vehicleAt(x,y)){
     if(previous>.003&&free(x+ox*decay,y+oy*decay)){
       p.x+=ox*decay;p.y+=oy*decay
     }
   }else if(previous>.003&&free(x+ox,y+oy)){
     p.x+=ox;p.y+=oy
   }else{
     if(previous>.003){ox/=previous;oy/=previous}
     else{ox=Math.cos(root.rotation.z);oy=Math.sin(root.rotation.z)}
     // Buscar primero a un lado de la marcha. El mismo criterio se conserva
     // entre fotogramas para no alternar entre ambos lados de un vehículo.
     search:for(let ring=1;ring<=22;ring++){
       const d=ring<=9?ring*.055:.495+(ring-9)*.105
       for(const [c,s] of offsets){
         const u=x+(ox*c-oy*s)*d,v=y+(oy*c+ox*s)*d
         if(!free(u,v))continue
         p.x=u;p.y=v
         break search
       }
     }
   }
   m.shiftX=p.x-x;m.shiftY=p.y-y
   const k=key(Math.floor(p.x),Math.floor(p.y))
   if(!cells.has(k)){
     const bucket=bins[count]??=[]
     count++
     bucket.length=0
     cells.set(k,bucket)
   }
   cells.get(k).push(m)
 }
 return {begin,place}
}
