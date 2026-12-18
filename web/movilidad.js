import {rigid,axles} from './rodaje.js'
import {cycleScale,cycleSize as dim,hipOnBike} from './medidas.js'
import {roadMotion} from './ruta-vial.js'
import * as T from 'three'

const wheel=new T.CylinderGeometry(1,1,1,24),cube=new T.BoxGeometry(),ring=new T.TorusGeometry(1,.10,8,20),materials=new Map()
function part(root,color,x,y,z,w,d,h,geo=cube){
 if(!materials.has(color))materials.set(color,new T.MeshStandardMaterial({color,roughness:.78}))
 const m=new T.Mesh(geo,materials.get(color))
 m.position.set(x,y,z);m.scale.set(w,d,h);root.add(m)
 return m
}
const dark=0x252e34,steel=0x99a5a7
function cycle(moto){
 const g=new T.Group(),paint=moto?0xb53829:0x258799
 const bar=(y,z,b,c,r=.033,color=paint)=>{
   const m=part(g,color,0,(y+b)/2,(z+c)/2,r,Math.hypot(b-y,c-z),r)
   m.rotation.x=Math.atan2(c-z,b-y)
 }
 for(const y of [-.38,.38]){
   const r=dim.wheel/1.1
   const tire=part(g,dark,0,y,dim.wheel,r,r,moto?.56:.17,ring)
   tire.rotation.y=Math.PI/2
   for(let n=0;n<5;n++){
     const spoke=part(g,steel,0,y,dim.wheel,.014,.34,moto?.021:.006)
     spoke.userData.spoke=spoke.rotation.x=n*Math.PI/5
   }
   part(g,dark,0,y,dim.wheel,.058,.042,.042)
   if(moto){
     part(g,steel,0,y,dim.wheel,.082,.088,.082,wheel).rotation.z=Math.PI/2
     for(let j=-2;j<=2;j++){
       const a=j*.45
       const side=.216*Math.sin(a)
       if(Math.abs(y+side)<.215)continue
       part(g,paint,0,y+side,.19+.216*Math.cos(a),.116,.104,.019).rotation.x=-a
     }
   }
 }
 bar(.38,.19,0,.19);bar(.38,.19,.07,.49)
 bar(.07,.49,0,.19);bar(.07,.49,-.31,.47)
 bar(0,.19,-.31,.47);bar(-.38,.19,dim.handle,dim.bar,.038,steel)
 part(g,dark,0,.033,.52,.163,moto?.396:.18,.048).userData.seat=true
 part(g,steel,0,dim.handle,dim.bar,.424,.03,.029)
 for(const k of [-1,1])part(g,dark,k*dim.grip,dim.handle,dim.bar,.098,.043,.037).name="puño"
 if(!moto){
   part(g,steel,0,0,.19,.172,.035,.03)
   part(g,steel,0,0,.19,.029,.022,.184).userData.crank=true
   for(const k of [-1,1])part(g,dark,k*dim.pedal,0,.19+k*dim.crank,.063,.065,.017).userData.pedal=k
   for(const side of [-1,1])part(g,dark,.039,.184,.19+side*.046,.008,.371,.01)
   part(g,steel,.039,0,.19,.053,.053,.072,ring).rotation.y=Math.PI/2
   part(g,0xc94524,0,.114,.477,.069,.027,.054)
   part(g,0xffedb1,0,-.324,.589,.057,.039,.049)
 }else{
   // El depósito y el motor caben entre las rodillas. Los reposapiés
   // quedan por fuera de la caja y debajo del centro de la suela.
   part(g,dark,0,.008,.264,.177,.352,.181)
   part(g,paint,0,-.162,.447,.173,.251,.132).rotation.x=-.226
   for(const side of [-1,1]){
     part(g,steel,.09*side,0,.248,.049,.238,.114)
     for(let n=0;n<3;n++)part(g,dark,.114*side,0,.224+n*.024,.01,.212,.009)
     part(g,dark,.145*side,dim.pegY,dim.pegZ-.011,.101,.075,.022).name="estribo"
     part(g,steel,.141*side,.238,.209,.049,.336,.047).rotation.x=.148
     part(g,0xf4b33b,.087*side,.314,.45,.04,.044,.026)
   }
   part(g,dark,0,-.327,.525,.094,.092,.094,wheel)
   part(g,0xffefbb,0,-.374,.525,.074,.018,.074,wheel)
   part(g,dark,0,.27,.481,.181,.154,.066)
   part(g,0xd83d2f,0,.341,.488,.115,.041,.052)
 }
 return g
}
const samples={}
export function vehiculo(kind){
 samples[kind]??=cycle(kind==='Moto')
 return samples[kind].clone()
}
export function spin(model,roll,crank=0){
 for(const part of model.children){
   const {spoke,pedal,crank:hub}=part.userData
   if(spoke!=null)part.rotation.x=spoke+roll
   if(hub)part.rotation.x=crank
   if(pedal){
     part.position.y=-dim.crank*pedal*Math.sin(crank)
     part.position.z=dim.wheel+dim.crank*pedal*Math.cos(crank)
   }
 }
}
export function mount(agent,kind,roll=0,crank=0){
 if(kind&&!agent.vehicle){
   agent.vehicle=vehiculo(kind)
   // El vehículo se hereda del esqueleto para dibujarlo con el mismo giro,
   // pero su tamaño es independiente del tamaño de la persona que conduce.
   agent.vehicle.scale.setScalar(cycleScale(kind)).divide(agent.root.scale)
   const seat=agent.vehicle.children.find(p=>p.userData.seat)
   seat.position.z+=hipOnBike(kind,agent.root.scale.z)-dim.seat
   agent.root.add(agent.vehicle)
 }
 if(agent.vehicle)agent.vehicle.visible=!!kind
 if(kind)spin(agent.vehicle,roll,crank)
}
// Apoyar cada rueda en su cota cuando el cuadro está a caballo entre
// calzada y andén. El punto de anclaje XY sigue siendo el del recorrido.
export function wheelSupport(floor,x,y,angle,kind,out){
 const span=.38*cycleScale(kind)
 const dx=-span*Math.sin(angle),dy=span*Math.cos(angle)
 const rear=floor?.height(x+dx,y+dy)??0,front=floor?.height(x-dx,y-dy)??0
 out.pitch=Math.asin(Math.max(-.42,Math.min(.42,(rear-front)/(2*span))))
 out.height=(front+rear)/2+cycleScale(kind)*dim.wheel*(1-Math.cos(out.pitch))
 return out
}
export function colectivo(scene,floor,name='Colectivo escolar',yellow=0xf4b22b){
 const g=new T.Group(),glass=0x235168,cream=0xffeed0
 const box=(...args)=>part(g,...args)
 box(yellow,0,0,.54,2.61,1.02,.6)
 box(cream,0,0,1.35,2.59,1.05,.10)
 box(glass,0,0,1.04,2.54,1,.53)
 box(yellow,1.27,0,.57,.34,1,.37)
 box(steel,1.42,0,.32,.12,1.03,.11)
 box(dark,1.45,0,.55,.02,.49,.19)
 box(yellow,1.29,0,1.19,.06,.87,.12)
 for(const s of [-1,1]){
   box(cream,1.452,s*.38,.6,.03,.17,.115)
   box(0xe33f23,-1.32,s*.42,.52,.05,.13,.22)
   box(dark,0,s*.52,.62,2.6,.025,.084)
   box(cream,0,s*.52,.765,2.6,.025,.065)
   box(yellow,.82,s*.53,.51,.032,.014,.55)
   box(dark,.74,s*.54,.71,.092,.016,.028)
   box(dark,1.15,s*.505,1.04,.085,.11,.16)
   for(let i=0;i<6;i++)box(yellow,i*.498-1.245,s*.503,1.04,.052,.04,.57)
 }
 // En este chasis la escala longitudinal difiere de la altura.
 axles(box,[-.85,.89],.47,.214,.14,.70/.88)
 rigid(g)
 g.scale.set(.88,.66,.70)
 const motion=roadMotion()
 g.name=name;g.visible=false;scene.add(g)
 let trip
 return {
   update(w){
     const old=trip
     trip=w.bus
     if(trip)motion.set(w,[[trip.x,trip.y]],trip.back?Math.PI:0,!old||old.back!==trip.back||old.start!==trip.start)
     g.visible=!!trip
   },
   frame(dt,positions){
     if(!trip)return
     const p=motion.frame(dt)
     g.userData.roll(Math.hypot(g.position.x-p.x,g.position.y-p.y),.214*g.scale.z)
     g.position.set(p.x,p.y,floor?.height(p.x,p.y)??0);g.rotation.z=p.angle
     positions.push({...p,name:g.name,a:1.31,b:.37,top:1.01+g.position.z})
   }
 }
}
