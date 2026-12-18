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
   const tire=part(g,dark,0,y,.19,.18,.18,moto?.59:.21,ring)
   tire.rotation.y=Math.PI/2
   for(let n=0;n<4;n++)part(g,steel,0,y,.19,.02,.34,.012).rotation.x=n*Math.PI/4
 }
 bar(.38,.19,0,.19);bar(.38,.19,.07,.5)
 bar(.07,.5,0,.19);bar(.07,.5,-.31,.47)
 bar(0,.19,-.31,.47);bar(-.38,.19,-.305,.685,.043,steel)
 part(g,dark,0,.04,.52,.17,moto?.38:.18,.048)
 part(g,steel,0,-.305,.685,.43,.038,.036)
 if(moto){
   part(g,dark,0,.01,.285,.25,.41,.16)
   part(g,paint,0,-.17,.46,.23,.28,.14)
   part(g,0xffefbb,0,-.36,.5,.14,.08,.12)
   part(g,0xd64c39,0,.32,.475,.17,.12,.095)
   part(g,steel,.132,.22,.215,.05,.39,.049)
 }
 return g
}
const samples={}
export function vehiculo(kind){
 samples[kind]??=cycle(kind==='Moto')
 return samples[kind].clone()
}
export function mount(agent,kind){
 if(kind&&!agent.vehicle){
   agent.vehicle=vehiculo(kind)
   agent.root.add(agent.vehicle)
 }
 if(agent.vehicle)agent.vehicle.visible=!!kind
}
export function colectivo(scene,name='Colectivo escolar',yellow=0xf4b22b){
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
   for(const x of [-.85,.89]){
     box(dark,x,s*.487,.21,.218,.146,.218,wheel)
     box(steel,x,s*.49,.21,.11,.16,.11,wheel)
   }
 }
 // En una calzada de 0,75 la carrocería y la caja de colisión deben caber.
 g.scale.set(.88,.66,.82)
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
     g.position.set(p.x,p.y,0);g.rotation.z=p.angle
     positions.push({...p,name:g.name,a:1.31,b:.37,top:1.16})
   }
 }
}
