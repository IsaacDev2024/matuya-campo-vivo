// En el viaje de mototaxi BESA mantiene a las dos personas a bordo.
// Un único cuadro y dos puestos independientes, con apoyos de tamaño fijo.
import * as T from 'three'
import {cycleScale,passengerSeat as seat} from './medidas.js'
import {vehiculo} from './movilidad.js'
import {character,appearance} from './personajes.js'
import {anatomyReady} from './rostros.js'
import {rigid,passengers} from './rodaje.js'

const cube=new T.BoxGeometry(),pipe=new T.CylinderGeometry(1,1,1,10).rotateX(Math.PI/2)
const metal=0x333d41,cushion=0x31353a,canvas=0xe2ae38
const paints=new Map(),up=new T.Vector3(0,0,1)
function part(g,color,x,y,z,w,d,h,geometry=cube){
 if(!paints.has(color))paints.set(color,new T.MeshStandardMaterial({color}))
 const obj=new T.Mesh(geometry,paints.get(color))
 obj.position.set(x,y,z);obj.scale.set(w,d,h);g.add(obj)
 return obj
}
function tube(g,k,x,y,z,u,v,h,r=.011,color=metal){
 const dir=new T.Vector3(k*(u-x),v-y,h-z)
 const mesh=part(g,color,k*(x+u)/2,(y+v)/2,(z+h)/2,r,r,dir.length(),pipe)
 mesh.quaternion.setFromUnitVectors(up,dir.normalize())
 return mesh
}

// El toldo cae a ambos lados y tiene costuras sobre los dos tubos
// longitudinales. Se comparte la misma geometría entre todos los viajes.
function cover(n){
 const roof=new T.BoxGeometry(.57,.88,.018,n,2,1)
 const p=roof.attributes.position
 for(let i=0;i<p.count;i++){
   const x=p.getX(i),y=p.getY(i)
   p.setZ(i,p.getZ(i)-.52*x*x-.032*y*y)
 }
 roof.computeVertexNormals()
 return roof
}
const roof=cover(12)
function shell(g,detailed){
 if(detailed)part(g,canvas,0,.035,1.293,1,1,1,roof)
 else part(g,canvas,0,.035,1.253,.57,.88,.054)
 part(g,cushion,0,seat.y,.516,.202,.231,.045)
 for(const k of [-1,1]){
   if(!detailed){
     part(g,metal,k*.232,.406,.885,.03,.03,.741)
     part(g,metal,k*.229,-.348,.885,.024,.024,.741)
     continue
   }
   tube(g,k,.218,.413,.515,.237,.39,1.255,.012).name='montante'
   tube(g,k,.052,-.326,.53,.221,-.324,.557,.01)
   tube(g,k,.221,-.324,.557,.237,-.371,1.255,.01).name='montante delantero'
   // Anclar los dos largueros a la parrilla trasera, lejos de los codos.
   tube(g,k,.218,.413,.515,.083,.28,.487)
   tube(g,k,.087,.26,.502,.221,.411,.65)
   tube(g,k,.237,.396,1.25,.237,-.368,1.25)
   tube(g,k,.237,.39,1.095,.237,.19,1.25,.008)
   part(g,0xd9952b,k*.276,.035,1.23,.017,.873,.043)
   part(g,0xf4d590,k*.285,.035,1.218,.003,.87,.009)
   // Cada agarradera deja espacio a los dedos entre el asiento y el tubo.
   tube(g,k,.103,.27,.504,seat.grip,seat.handY+.059,seat.handZ)
   tube(g,k,seat.grip,seat.handY-.059,seat.handZ,seat.grip,seat.handY+.059,seat.handZ,.014,0x262a2e).name='asidero'
   tube(g,k,seat.grip,seat.handY-.059,seat.handZ,.084,.154,.493)
   tube(g,k,.073,.176,.358,seat.peg-.026,seat.pegY,seat.pegZ-.016,.013)
   part(g,0x282d31,k*seat.peg,seat.pegY,seat.pegZ-.012,.093,.077,.024).name='estribo trasero'
   for(let j=-1;j<=1;j++)part(g,0x677273,k*seat.peg,seat.pegY+j*.021,seat.pegZ-.001,.087,.008,.002)
 }
 if(detailed){
   part(g,cushion,0,.413,.654,.25,.044,.177).rotation.x=-.115
   part(g,metal,0,.424,.653,.441,.026,.029)
   for(const y of [.392,-.37])part(g,metal,0,y,1.244,.47,.02,.017)
 }
}

export function taxiFrame(){
 const g=vehiculo('Moto')
 shell(g,true)
 return g
}

export function taxiOccupant(data,passenger){
 const actor=character(data,true,true,false,true)
 actor.animate(0,false,false,true,false,'Moto',passenger?'Pasajero':null)
 actor.root.position.y=passenger?seat.y:0
 actor.root.scale.divideScalar(cycleScale('Moto'))
 return actor
}

function distant(people){
 const g=new T.Group()
 part(g,metal,0,.133,.437,.193,.711,.17)
 part(g,0xb53829,0,-.192,.348,.193,.285,.25)
 for(const k of [-1,1])part(g,0x2c3434,0,k*.38,.19,.104,.314,.378)
 shell(g,false)
 for(const [i,person] of people.entries()){
   if(!person)continue
   const {skin,shirt}=appearance(person)
   const y=i?seat.y:0
   part(g,shirt,0,y-(i?.034:.086),.757,.221,.19,.381).rotation.x=i?.17:.51
   part(g,skin,0,y-(i?.076:.183),.972,.156,.17,.174)
   part(g,0x214853,0,y-(i?.076:.183),1.04,.188,.207,.095)
 }
 return rigid(g)
}

export function disposeTaxi(g){
 g.traverse(mesh=>{
   if(mesh.geometry?.userData.privatePose)mesh.geometry.dispose()
   if(mesh.isInstancedMesh)mesh.dispose()
 })
}

export function taxi(people){
 const g=rigid(taxiFrame())
 const frame=g.children.slice(),far=distant(people)
 let crew,loaded
 g.add(far)
 g.userData.distance=size=>{
   const near=size>(far.visible?45:37)
   // A distancia no se crean esqueletos ni copias privadas. Si el primer
   // plano precede al GLB, renovar sólo a los ocupantes al completarse.
   if(near&&(!crew||loaded!==anatomyReady())){
     if(crew){crew.removeFromParent();disposeTaxi(crew)}
     const riders=new T.Group()
     loaded=anatomyReady()
     for(const [i,person] of people.entries())if(person)riders.add(taxiOccupant(person,i===1).root)
     crew=riders.children.length?passengers(riders):riders
     disposeTaxi(riders)
     g.add(crew)
   }
   far.visible=!near
   if(crew)crew.visible=near
   for(const part of frame)part.visible=near
 }
 g.userData.distance(0)
 g.scale.setScalar(cycleScale('Moto'))
 return g
}
