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
         const dx=x-p.x,dy=y-p.y,limit=(r+spacing(other))**2
         if(dx*dx+dy*dy<limit)return other
       }
     }
   }
   return false
 }
 function place(m,dt){
   if(m.indoor||m.unplaced||m.person.action==='Ambulancia en camino')return
   const root=m.root,p=root.position
   const x=p.x,y=p.y,r=spacing(m)
   const ox=m.shiftX||0,oy=m.shiftY||0
   const previous=Math.hypot(ox,oy)
   const px=m.drawX??x,py=m.drawY??y
   const moved=px!==x||py!==y
   const vx=x-(m.lastX??x),vy=y-(m.lastY??y)
   m.lastX=x;m.lastY=y
   function clear(u,v){return !close(u,v,r)&&!world.vehicleAt(u,v)}
   function free(u,v){
     return clear(u,v)&&!world.crossing(x,y,u,v)&&(!moved||!world.crossing(px,py,u,v))
   }
   const auto=world.vehicle(x,y),other=close(x,y,r)
   let placed=!auto&&!other
   if(previous>.003){
     const decay=placed?Math.max(Math.exp(-dt/107),1-dt*.0045/previous):1
     placed=free(x+ox*decay,y+oy*decay)
     if(placed){p.x+=ox*decay;p.y+=oy*decay}
   }
   if(!placed){
     const dx=x-px,dy=y-py,distance=Math.hypot(dx,dy)
     // trace borra drawX si se interrumpe la trayectoria. Un cuadro lento
     // puede superar varias unidades y aun así debe respetar la esquina.
     const valid=m.drawX!=null&&!world.blocked(px,py)
     // Entre la posición anterior y la ruta. Al cruzarse, preferir el
     // lateral más cercano antes que retroceder delante de otro peatón.
     const blend=auto ? .32 : .13
     let cx=valid?px+dx*blend:x,cy=valid?py+dy*blend:y
     let ux=-dy/(distance||1),uy=dx/(distance||1)
     if(auto){
       ux=-auto.sin;uy=auto.cos
       if(auto.a<auto.b){ux=auto.cos;uy=auto.sin}
       if((px-auto.x)*ux+(py-auto.y)*uy<0){ux=-ux;uy=-uy}
       cx+=ux*.23;cy+=uy*.23
     }else if(other){
       const rx=other.vx-vx,ry=other.vy-vy,speed=Math.hypot(rx,ry)
       if(speed>.001){ux=-ry/speed;uy=rx/speed}
       else{ux=Math.cos(root.rotation.z);uy=Math.sin(root.rotation.z)}
       const q=other.root.position
       if((px-q.x)*ux+(py-q.y)*uy<0){ux=-ux;uy=-uy}
       cx+=ux*.107;cy+=uy*.107
     }else if(!distance){ux=1;uy=0}
     let alternative
     search:for(let ring=0;ring<=23;ring++){
       const d=ring<=10?ring*.045:.45+(ring-10)*.11
       for(const [c,s] of offsets){
         if(!ring&&c!==1)break
         const u=cx+(ux*c-uy*s)*d,v=cy+(uy*c+ux*s)*d
         if((u-x)**2+(v-y)**2>3.61)continue
         if(!clear(u,v)||valid&&world.crossing(px,py,u,v))continue
         if(world.crossing(x,y,u,v)){
           alternative??=[u,v]
           continue
         }
         p.x=u;p.y=v;placed=true
         break search
       }
     }
     if(!placed&&alternative){p.x=alternative[0];p.y=alternative[1]}
   }
   m.vx=p.x-px;m.vy=p.y-py
   m.shiftX=p.x-x;m.shiftY=p.y-y
   m.drawX=p.x;m.drawY=p.y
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
