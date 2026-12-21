// Sitios de trabajo en la terraza del mercado. La malla, la selección y
// el seguimiento comparten la posición dibujada. Ninguna función escribe
// en las fichas de la simulación, en sus rutas ni en la hora de llegada.
import {units} from './medidas.js'
import {counter} from './paso-libre.js'
import {bakeryTargets} from './panaderia.js'

const at=(x,y,yaw,task)=>({x,y,yaw,task})
const N=Math.PI
const bread=bakeryTargets.trays.x
const bakery=[
 at(bakeryTargets.oven.x,8.68,N,'pala'),
 at(bread,8.723,0,'despacho'),
 // Dejar accesible el lateral de la bóveda y el hueco entre los toldos.
 at(-8.425,8.40,2.36,'rodillo'),
 at(-8.797,8.593,2.74,'lata')
]
const vendors=[
 at(-4.2,8.715,0,'balanza'),at(-6,8.712,.15,'registro'),
 at(-4.66,8.687,2.92,'caja'),at(-5.555,8.691,-2.59,'registro'),
 at(-3.756,8.692,-.42,'registro'),at(-6.42,8.7,.36,'balanza'),
 at(-3.328,8.63,-1.35,'caja'),at(-6.755,8.62,1.25,'caja')
]
const client=(x,i)=>at(x,8.37-i*.253,N,i?'fila':'pedir')
const customers=[],orders=[]
// La primera columna sigue la ventanilla. Dejar libre la salida a la
// izquierda del cliente y el lateral del rodillo bajo el mismo toldo.
for(const x of [bread,bread+.341,bread-.37,bread+.68,-8.968]){
 for(let i=0;i<3;i++){
   customers.push(at(x,8.37-i*.318-(x< -8.9?.123:0),N,customers.length?'fila':'pedir'))
 }
}
for(let i=0;i<4;i++){
 for(const x of [-4.2,-6,-4.55,-5.65,-3.85,-6.35,-4.9,-3.5,-5.3,-3.15]){
   const slot=client(x,i)
   if(orders.length>1)slot.task='fila'
   orders.push(slot)
 }
}
const home=new Map([['horno',bakery],['pedido',customers],['venta',vendors],['compra',orders]])
const id=p=>p.uid||'C'+p.id
const near=(p,site)=>Number.isFinite(p.x)&&Number.isFinite(p.y)&&
 Math.abs(p.x-site.x)<=2.51&&Math.abs(p.y-site.y)<=2.51

// Conservar la llegada mientras continúe el mismo turno. Al abrir una
// repetición a mitad del turno, resolver el empate por la posición y el id.
export function seating(w,duties,previous){
 const slots=new Map(),lines=new Map()
 const sites=w.night?.places
 const rewind=w.tick<previous?.tick||w.night?.day!==previous?.day
 if(sites?.length)for(const p of w.farmers||[]){
   const duty=duties.get(p.action)
   if(!duty||p.absent||p.riding||p.indoors)continue
   const [key,job]=duty,site=sites.find(s=>s.key===key)
   if(!site||!near(p,site))continue
   let seats=home.get(job)
   if(!seats&&(key==='cafe'||key==='plaza')){
     const {x,y}=counter(site)
     seats=[-.24,.24,-.691,.691].map(u=>at(x+u,y+.332,0,'barra'))
   }
   if(!seats||(!site.staff&&job!=='pedido'&&job!=='compra'))continue
   if(!lines.has(job))lines.set(job,{members:[],seats})
   const {members}=lines.get(job),prior=!rewind&&previous?.slots?.get(id(p))
   const uid=id(p),state=site.service
   const order=state?.orders?.[uid]
   if(order==='collected')continue
   const rank=(order?state?.line:state?.workers)?.indexOf(uid)
   if(state&&!(rank>=0))continue
   members.push({p,rank:rank??(prior?.job===job?prior.rank:Infinity)})
 }
 for(const [job,{members,seats}] of lines){
   const front=seats[0]
   const distance=p=>(p.x-front.x)**2+(p.y-front.y)**2
   members.sort((a,b)=>a.rank-b.rank||distance(a.p)-distance(b.p)||id(a.p).localeCompare(id(b.p)))
   const available=seats.slice()
   for(let rank=0;rank<Math.min(members.length,seats.length);rank++){
     const p=members[rank].p
     const i=available.findIndex(s=>Math.hypot(s.x-p.x,s.y-p.y)<=2.65)
     if(i<0)continue
     const [seat]=available.splice(i,1)
     slots.set(id(p),{job,rank,seat})
   }
 }
 if(previous){
   previous.tick=w.tick;previous.day=w.night?.day
   previous.slots=slots
 }
 return (p,job)=>{
   const slot=slots.get(id(p))
   if(slot?.job===job&&Number.isFinite(p.x)&&Number.isFinite(p.y))return slot.seat
 }
}

// Una vez completada la marcha del motor, recorrer el tramo de acceso
// al mostrador a pie. El reloj de marcha y las colisiones son los mismos
// que en la calle. Los cortes estáticos presentan la postura final.
export function approach(m,dt,stopped){
 const s=m.service,seat=s?.seat,pos=m.root.position
 if(s)s.settled=false
 if(m.indoor||m.unplaced||m.person.riding||m.interrupted||m.path?.length>1||m.moving||m.row){
   m.approach=null
   return
 }
 const space=m.packet?.space
 if(!space)return
 let route=m.approach
 if(!seat&&!route)return
 const toX=seat?.x??pos.x,toY=seat?.y??pos.y
 if(!route||route.toX!==toX||route.toY!==toY||route.revision!==space.revision){
   const x=m.drawX??pos.x,y=m.drawY??pos.y
   const path=[[0,x,y]]
   const goal=space.point(1,toX,toY)
   if(!goal||Math.hypot(goal[1]-toX,goal[2]-toY)>.04||!space.append(path,goal)){
     m.approach=null
     return
   }
   route=m.approach={x,y,path,index:1,toX,toY,revision:space.revision}
   m.shiftX=m.shiftY=0
 }
 const {path}=route
 if(m.drawX==null){
   const end=path.at(-1)
   route.x=end[1];route.y=end[2];route.index=path.length
 }else if(!stopped&&route.index<path.length){
   const next=path[route.index]
   const dx=next[1]-route.x,dy=next[2]-route.y,d=Math.hypot(dx,dy)
   const distance=units(m.look?.elder?.98:1.31)*Math.min(dt,100)*.001
   const u=d?Math.min(1,distance/d):1
   route.x+=dx*u;route.y+=dy*u
   if(u===1)route.index++
   if(d>.001){
     m.moving=true
     const gap=Math.atan2(dx,-dy)-m.root.rotation.z
     m.root.rotation.z+=Math.atan2(Math.sin(gap),Math.cos(gap))*(1-Math.exp(-dt/77))
   }
 }
 pos.x=route.x;pos.y=route.y
 if(route.index===path.length&&!seat)m.approach=null
}

export function atCounter(m){
 const s=m.service
 if(!s?.seat)return
 const {x,y}=m.root.position
 s.settled=!m.moving&&Math.hypot(x-s.seat.x,y-s.seat.y)<.035
}
