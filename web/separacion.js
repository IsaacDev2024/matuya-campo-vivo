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
   if(previous&&previous<=.003&&moved&&placed)placed=!world.crossing(px,py,x,y)
   if(previous>.003){
     const decay=placed?Math.max(Math.exp(-dt/107),1-dt*.0045/previous):1
     placed=free(x+ox*decay,y+oy*decay)
     if(placed){p.x+=ox*decay;p.y+=oy*decay}
   }
   // Evitar repetir la misma búsqueda sin salida en cada cuadro.
   const stop=m.blockedReturn
   if(!placed&&stop&&stop.x===x&&stop.y===y&&stop.px===px&&stop.py===py&&
      stop.revision===world.revision&&clear(px,py)){
     placed=true;p.x=px;p.y=py
   }
   if(!placed){
     const dx=x-px,dy=y-py,distance=Math.hypot(dx,dy)
     // trace borra drawX si se interrumpe la trayectoria. Un cuadro lento
     // puede superar varias unidades y aun así debe respetar la esquina.
     const valid=m.drawX!=null&&!world.blocked(px,py)
     // Entre la posición anterior y la ruta. Al cruzarse, preferir el
     // lateral más cercano antes que retroceder delante de otro peatón.
     const blend=distance>.95 ? .65 : auto ? .32 : .13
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
         if(!clear(u,v)||(valid?world.crossing(px,py,u,v):world.blocked(u,v)))continue
         if(world.crossing(x,y,u,v)){
           alternative??=[u,v]
           continue
         }
         p.x=u;p.y=v;placed=true
         break search
       }
     }
     if(!placed&&alternative){p.x=alternative[0];p.y=alternative[1];placed=true}
     else if(!placed&&valid&&(!clear(x,y)||world.crossing(px,py,x,y))){
       // Al ceder el paso se pudo perder el giro. Buscarlo de nuevo desde
       // el lado visible, sin desplazar a nadie a través de la pared.
       let sx=dx,sy=dy
       if(world.crossing(px,py,x,y)){
         const path=[[0,px,py]]
         if(m.packet?.space?.append(path,[1,x,y])){
           sx=path[1][1]-px;sy=path[1][2]-py
         }else if(clear(px,py)){
           if(m.packet?.space)m.blockedReturn={x,y,px,py,revision:world.revision}
           sx=sy=0
         }
       }
       const span=Math.hypot(sx,sy)||1
       sx/=span;sy/=span
       const stride=Math.hypot(vx,vy)>.01 ? .56 : .48
       fallback:for(const jump of [Math.min(span,stride),.37,.18,0,.68,.84,.98,1.22,1.54]){
         for(const [c,s] of offsets){
           const u=px+(sx*c-sy*s)*jump,v=py+(sy*c+sx*s)*jump
           if(!clear(u,v)||world.crossing(px,py,u,v))continue
           p.x=u;p.y=v;placed=true
           break fallback
         }
       }
     }
     // En un grupo compacto, agotar los huecos entre los radios
     // anteriores antes de aceptar la posición de otro peatón.
     if(!placed&&(!clear(p.x,p.y)||valid&&world.crossing(px,py,p.x,p.y))){
       const a=valid?px:x,b=valid?py:y
       outer:for(let ring=1;ring<=24;ring++){
         const d=.1*ring
         for(let j=0;j<48;j++){
           const angle=j*Math.PI/24,u=a+d*Math.cos(angle),v=b+d*Math.sin(angle)
           if(!clear(u,v)||(valid?world.crossing(a,b,u,v):world.blocked(u,v)))continue
           p.x=u;p.y=v
           break outer
         }
       }
     }
   }
   // Recuperar la ruta en varios cuadros tras ceder el paso. El límite
   // se aplica a la corrección lateral, respetando el avance de la ruta.
   if(dt>0&&m.drawX!=null&&(previous>.003||Math.abs(p.x-px)>.48||Math.abs(p.y-py)>.48)){
     const dx=p.x-px,dy=p.y-py
     const speed=Math.hypot(vx,vy)
     const reach=Math.min(.83,Math.max(.12,dt*.011,speed+dt*.005))
     if(dx*dx+dy*dy>reach*reach){
       const span=Math.hypot(dx,dy),limit=Math.max(1.92,previous+Math.min(.58,speed+.16))**2
       const ux=dx/span,uy=dy/span
       // Preservar el avance de una moto en cuadros lentos y dar alcance
       // a la ruta sin recorrer toda la separación de golpe.
       const catchUp=previous>2.4||m.person.riding&&dt>55
       const cap=catchUp?Math.min(span,1.55,Math.max(.98,speed+dt*.005)):Math.min(.98,span)
       let fallback
       shorten:for(const d of [reach,(reach+cap)/2,cap,reach*.6,0]){
         for(let i=0;i<offsets.length;i++){
           const [c,s]=offsets[i]
           const u=px+(ux*c-uy*s)*d,v=py+(uy*c+ux*s)*d
           if(!clear(u,v)||world.crossing(px,py,u,v))continue
           const off=(u-x)**2+(v-y)**2
           if(off>limit){
             if(!fallback||off<fallback.off)fallback={u,v,off}
             continue
           }
           fallback=null
           p.x=u;p.y=v
           break shorten
         }
       }
       if(fallback){p.x=fallback.u;p.y=fallback.v}
     }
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
