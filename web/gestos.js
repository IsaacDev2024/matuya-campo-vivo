import {units,flightTime,arcHeight} from './medidas.js'
import * as T from 'three'
import {routine,speaking,usesHands as occupied} from './oficios.js'

// Coordenadas locales del personaje. El frente es −Y y el suelo Z=0.
const hoop=new T.TorusGeometry(.085,.012,6,20)
const up=new T.Vector3(0,0,1)
const kinds=new Map([
 ['Regando','agua'],['Inspeccionando','lupa'],['Revisando','lupa'],
 ['Preparando terreno','azada'],['Volteando compost','azada'],['Tumbando monte','azada'],['Manteniendo vía','azada'],
 ['Cosechando','cosecha'],['En la huerta','azada'],['Sembrando','siembra'],
 ['Juego compartido','pelota'],['En la cancha','pelota'],['Explorando','salto']
])
export const usesHands=action=>kinds.has(action)||occupied(action)
const games=new Set(['Juego compartido','En la cancha','Explorando'])
export const holding=action=>usesHands(action)&&!speaking(action)&&!games.has(action)
export function gestures({root,body,head,legs,knees,arms,elbows,part,globe,tube,box,n,age,stance}){
 let props,kind,items
 const occupation=stance?routine({root,body,head,legs,arms,elbows,part,globe,tube,box,n,stance}):null
 const palm=new T.Vector3(),tip=new T.Vector3(),end=new T.Vector3()
 const transverse=new T.Vector3(),blade=new T.Vector3(),basis=new T.Matrix4()
 function setup(name){
   props?.removeFromParent()
   props=new T.Group()
   props.name=name
   root.add(props)
   kind=name
   items=[]
   if(kind==='cometa'){
     const kite=new T.Group()
     props.add(kite)
     const colors=[0xe44c3b,0xf7cd41,0x3276af,0x39a586]
     for(let j=0;j<4;j++){
       part(kite,box,colors[j],(j%2?1:-1)*.102,0,(j<2?1:-1)*.102,.203,.016,.203)
     }
     kite.rotation.y=.785
     items.push(part(props,tube,0xe6e5cc,0,0,0,.005,.005,1))
     for(let j=0;j<7;j++)items.push(part(props,box,colors[j%4],0,0,0,.067,.02,.042))
   }else if(kind==='agua'){
     const can=new T.Group()
     props.add(can)
     part(can,tube,0x26897c,0,0,-.119,.093,.093,.148)
     part(can,hoop,0x82c6b1,0,0,-.051,1,1,1).rotation.y=Math.PI/2
     part(can,tube,0x55ada6,0,-.158,-.096,.017,.017,.232).rotation.x=1.12
     globe(can,0xb6d7d1,0,-.26,-.043,.038,.022,.038)
     for(let i=0;i<13;i++)items.push(globe(props,0x8edbff,0,0,0,.009,.01,.019))
   }else if(kind==='lupa'){
     part(props,tube,0x704426,0,0,.055,.014,.014,.13)
     part(props,hoop,0xd3a33d,0,0,.2,1,1,1).rotation.x=Math.PI/2
     globe(props,0x88cfda,0,0,.2,.068,.009,.068)
   }else if(kind==='pelota'){
     // Escala uniforme incluso con una persona menuda o corpulenta.
     const ball=new T.Group()
     props.scale.setScalar(units(.109)).divide(root.scale)
     props.add(ball)
     const shell=globe(ball,0xffedc7,0,0,0,1)
     shell.userData.ball=true
     for(let i=0;i<6;i++){
       const a=i*Math.PI/3
       globe(ball,0x24585b,.85*Math.cos(a),.85*Math.sin(a),0,.196)
     }
     for(const k of [-1,1])globe(ball,0xc54e3a,0,0,.839*k,.21)
   }else if(kind==='azada'){
     part(props,tube,0x9e622e,0,0,.38,.015,.015,.76)
     for(const z of [.03,.436,.672])part(props,tube,0x65371f,0,0,z,.018,.018,.061)
     part(props,box,0x45565a,0,-.027,0,.141,.095,.023)
     part(props,box,0xaab1ad,0,-.071,0,.144,.012,.022)
   }else if(kind==='cosecha'||kind==='siembra'){
     part(props,tube,0xb57132,.42,-.19,.096,.168,.168,.174)
     part(props,hoop,0xe4b873,.42,-.19,.18,2,2,1)
     for(let i=0;i<6;i++)globe(props,0xe8ac35,.42+.09*Math.cos(i),-.19+.09*Math.sin(i),.19,.041,.042,.067)
     items.push(globe(props,0xffce48,0,0,0,.038,.037,.068))
   }
 }
 function hand(){
   palm.set(0,0,-.151).applyMatrix4(elbows[0].matrix).applyMatrix4(arms[0].matrix).applyMatrix4(body.matrix)
 }
 return (clock,moving,action)=>{
   const name=action==='Explorando'&&age>=5?['cometa','pelota','salto'][n%3]:kinds.get(action)
   if(!stance)head.rotation.x=0
   if(props)props.visible=false
   occupation?.(clock,moving,age>=2?action:null)
   if(!name||age<2||moving&&name!=='pelota'&&name!=='salto'&&name!=='cometa')return
   if(name!==kind)setup(name)
   props.visible=true
   const period=1580+47*(n%9)
   const cycle=(clock/period+n*.037)%1,phase=cycle*2*Math.PI
   const bend=(1-Math.cos(phase))*.5
   if(kind==='cometa'){
     arms[0].rotation.x=-1.74-.12*Math.sin(phase)
     elbows[0].rotation.x=-.49
     elbows[0].updateMatrix();arms[0].updateMatrix();body.updateMatrix();hand()
     const kite=props.children[0]
     kite.position.set(-.85+.28*Math.sin(phase),-.64,2.04+.18*bend)
     kite.rotation.z=.3*Math.sin(phase)
     tip.copy(kite.position).sub(palm)
     const line=items[0]
     line.position.copy(palm).addScaledVector(tip,.5)
     line.scale.z=tip.length()
     line.quaternion.setFromUnitVectors(up,tip.normalize())
     for(let j=1;j<items.length;j++){
       items[j].position.copy(kite.position).add(end.set(-j*.041,.02*j,-.27-.067*j+.04*Math.sin(phase-j*.56)))
       items[j].rotation.y=.56*Math.sin(phase-j*.5)
     }
     return
   }
   if(kind==='pelota'){
     const peak=units(moving?.21:.47)
     const turn=(clock*.001/(2*flightTime(peak))+n*.013)%1
     const u=turn*2%1,k=turn<.5?-1:1
     const rad=props.scale.z
     props.position.set(k*.061*(1-2*u),-.226-props.scale.y,rad+arcHeight(u,peak)/root.scale.z)
     props.children[0].rotation.x=turn*Math.PI*4
     props.children[0].rotation.y=.58*Math.sin(2*Math.PI*turn)
     if(!moving)stance?.kick(turn)
     head.rotation.x=.27
     return
   }
   if(kind==='salto'){
     if(!moving){
       const peak=units(.198),duration=flightTime(peak)
       const u=Math.max(0,1-(1-cycle)*period*.001/duration)
       const jump=arcHeight(u,1),dz=peak*jump/root.scale.z
       body.position.z+=dz
       for(let i=0;i<2;i++){
         legs[i].position.z+=dz
         knees[i].rotation.x+=.47*jump
         legs[i].rotation.x-=.235*jump
         arms[i].rotation.x=-.25-1.18*jump
       }
     }
     return
   }
   const squat=kind==='agua'?.04:kind==='lupa'?.18:.33*bend
   body.position.z=-squat*.4
   body.rotation.x=.18+squat+.26*bend
   head.rotation.x=.13*bend
   body.rotation.z=kind==='cosecha'?.45*Math.sin(phase):.09*Math.sin(phase)
   for(let i=0;i<2;i++){
     legs[i].position.z-=squat*.4
     legs[i].rotation.x=-2.5*squat
     knees[i].rotation.x=5*squat
     arms[i].rotation.x=kind==='agua'?-.74:kind==='lupa'?-1.23:-.98+.56*bend
     elbows[i].rotation.x=kind==='lupa'?-.64:-.43+.31*bend
   }
   if(stance){
     stance.plant(.503-squat*.4)
     if(kind==='agua')stance.grasp(0,-.16,-.289,.525+.046*bend)
     if(kind==='lupa')stance.grasp(0,-.113,-.272,.602)
     if(kind==='siembra'||kind==='cosecha'){
       stance.grasp(0,-.116,-.331,.526-.227*bend)
       stance.grasp(1,.143,-.186,.41+.043*bend)
     }
   }
   elbows[0].updateMatrix();arms[0].updateMatrix();body.updateMatrix();hand()
   if(kind==='agua'){
     const can=props.children[0]
     can.position.copy(palm);can.rotation.x=.22+bend*.62
     end.set(.061,-.012,-.105).applyQuaternion(can.quaternion).add(palm)
     stance?.grasp(1,end.x,end.y,end.z)
     tip.set(0,-.26,-.043).applyQuaternion(can.quaternion).add(palm)
     items.forEach((drop,i)=>{
       const u=(cycle*4+i/13)%1
       drop.visible=bend>.21
       drop.position.set(tip.x+.042*u*Math.sin(i*3),tip.y-.26*u,tip.z*(1-u*u)+.014)
     })
   }else if(kind==='azada'){
     // El mango conserva su largo y ambas manos lo acompañan durante
     // el golpe. El extremo metálico llega a la tierra al final del arco.
     tip.set(.546-.035*bend,.259+.086*bend,0)
     tip.z=Math.sqrt(1-tip.lengthSq())
     // Mantener el filo horizontal y a la altura de la tierra en el
     // impacto. La empuñadura pasa delante del torso durante todo el giro.
     transverse.set(-tip.y,tip.x,0).normalize()
     blade.crossVectors(tip,transverse)
     props.quaternion.setFromRotationMatrix(basis.makeBasis(transverse,blade,tip))
     const cut=.077*blade.z+.011*tip.z
     props.position.set(-.297+.104*bend,-.424-.108*bend,cut+.247*(1-bend))
     for(let i=0;i<2;i++){
       end.copy(props.position).addScaledVector(tip,i?.672:.436)
       stance?.grasp(i,end.x,end.y,end.z)
     }
   }else if(kind==='lupa'){
     props.position.copy(palm);props.rotation.x=.3*Math.sin(phase)
   }else{
     const grain=items[0]
     grain.position.copy(palm)
     if(kind==='siembra'){
       const u=cycle*3%1
       grain.scale.setScalar(.018)
       grain.position.z*=1-u*u
       grain.position.y-=.18*u
     }else if(cycle>.5){
       const u=(cycle-.5)*2
       grain.position.lerp(end.set(.42,-.19,.22),u)
       grain.position.z+=.3*Math.sin(Math.PI*u)
     }else grain.visible=false
     if(kind==='cosecha')grain.visible=cycle>.5
   }
 }
}
