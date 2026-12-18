import {test} from 'node:test'
import assert from 'node:assert/strict'
import {collisionWorld} from '../../web/colisiones.js'
import {walkingSpace} from '../../web/paso-libre.js'
import {separation} from '../../web/separacion.js'
import {sample,trace,advance} from '../../web/marchas.js'

function check(world,path){
 for(let i=1;i<path.length;i++){
   const [a,x,y]=path[i-1],[b,u,v]=path[i]
   assert.ok(a<b)
   assert.equal(world.crossing(x,y,u,v),'')
   for(let j=0;j<=100;j++)assert.equal(world.blocked(x+(u-x)*j/100,y+(v-y)*j/100),'')
 }
}
function actor(uid,x,y){
 const position={x,y,set(x,y){this.x=x;this.y=y}}
 return {person:{uid},root:{position,rotation:{z:0},scale:{x:1,z:1}}}
}

test('el barrido comprueba postes finos, esquinas y paredes giradas',()=>{
 const w=collisionWorld()
 w.piece('Farol',.03,-.3,.032,.032,0,2.1,0,true)
 w.piece('Banco',1,1.5,.87,.15,0,.63,Math.PI/4)
 w.piece('Toldo',-1,1,1,1,1.5,1.62)
 assert.equal(w.crossing(-2,-.3,2,-.3),'Farol')
 assert.equal(w.crossing(-2,1.5,2,1.5),'Banco')
 assert.equal(w.crossing(-1,0,-1,1.2),'')
 assert.equal(w.crossing(1.68,2,2.1,2),'Banco')
 assert.equal(w.crossing(3,-1,3,2),'')
})
test('bordea un árbol sin mover las muestras válidas ni el reloj',()=>{
 const w=collisionWorld(),space=walkingSpace(w)
 w.piece('Árbol',0,0,.12,.12,0,1.6,0,true)
 const path=[[12,-.5,0]]
 assert.ok(space.append(path,[13,.5,0]))
 assert.ok(path.length>2)
 assert.deepEqual(path[0],[12,-.5,0])
 assert.deepEqual(path.at(-1),[13,.5,0])
 check(w,path)
})
test('cercas, obras y puestos actualizan el espacio libre incluso al ocultarse',()=>{
 const w=collisionWorld(),nav=walkingSpace(w)
 const fence={count:1,userData:{},instanceMatrix:{array:[2,0,0,0,0,.06,0,0,0,0,.8,0,0,0,.4,1]}}
 for(const enabled of [true,false,true,false]){
   w.fence(0,fence,enabled)
   assert.equal(!!w.crossing(0,-1,0,1),enabled)
   assert.equal(nav.point(2,0,0)[2]===0,!enabled)
 }
 w.sites([{x:0,y:0}])
 assert.equal(w.blocked(0,0),'Vivienda libre')
 const point=nav.point(1,0,0)
 assert.equal(w.blocked(point[1],point[2]),'')
 w.sites([])
 w.displays([{x:0,y:.1,name:'Tienda',a:.82,b:.32,top:1}])
 assert.equal(w.blocked(0,0),'Tienda')
 w.displays([])
 assert.deepEqual(nav.point(3,0,0),[3,0,0])
})
test('no abre un atajo por una pared que exceda la búsqueda local',()=>{
 const w=collisionWorld()
 w.piece('Muro',0,0,.08,10,0,1)
 const path=[[5,-1,0]]
 assert.equal(walkingSpace(w).append(path,[6,1,0]),false)
 assert.deepEqual(path,[[5,-1,0]])
})
test('la búsqueda fina pasa por un callejón sin tocar las fachadas',()=>{
 const w=collisionWorld()
 w.piece('Pared oeste',-.84,0,.50,1.5,0,1.2)
 w.piece('Pared este',.89,0,.50,1.5,0,1.2)
 w.piece('Tronco',-.25,.41,.095,.095,0,2,0,true)
 const nav=walkingSpace(w),path=[[1,0,0]]
 assert.ok(nav.append(path,nav.point(2,0,.5)))
 check(w,path)
})
test('un lote con un punto dentro de una casa conserva los datos originales',()=>{
 const w=collisionWorld(),nav=walkingSpace(w)
 w.piece('Casa',0,0,.31,.25,0,1.25)
 const m=actor('C1',-1,0)
 sample({tick:0},0,nav)
 trace(m,m.person,-1,0)
 const steps=[[1,{C1:[0,0]}],[2,{C1:[1,0]}]]
 const original=structuredClone(steps)
 sample({tick:2,steps},500,nav)
 trace(m,m.person,1,0)
 assert.ok(m.path)
 check(w,m.path)
 for(let t=500;t<=1100;t+=10){
   advance(m,t)
   const {x,y}=m.root.position
   assert.equal(w.blocked(x,y),'')
 }
 assert.deepEqual(steps,original)
 assert.equal(m.root.position.x,1)
 assert.equal(m.root.position.y,0)
})
test('separa dos peatones y un vehículo sin tocar sus coordenadas de origen',()=>{
 const w=collisionWorld(),s=separation(w)
 const a=actor('C1',0,0),b=actor('R3',0,.01),c=actor('C7',3,0)
 w.vehicles([{name:'Bus',x:3,y:0,angle:.4,a:1.48,b:.56}])
 s.begin()
 for(const m of [a,b,c])s.place(m,16)
 const q=b.root.position,p=c.root.position
 assert.ok(Math.hypot(q.x,q.y)>=.42)
 assert.equal(w.vehicleAt(p.x,p.y),'')
 assert.deepEqual(a.person,{uid:'C1'})
 assert.deepEqual(c.person,{uid:'C7'})
})
test('una fila de puestos mantiene al visitante del lado desde el que llegó',()=>{
 const w=collisionWorld(),nav=walkingSpace(w)
 w.piece('Mostrador',0,0,3.6,.48,0,.8)
 const left=[0,-.48,.8]
 const end=nav.point(1,0,-.03,left)
 assert.ok(end[2]>.69)
 assert.equal(w.crossing(left[1],left[2],end[1],end[2]),'')
 const lower=nav.point(1,0,-.03,[0,-.4,-.8])
 assert.ok(lower[2]<-.69)
 assert.deepEqual(nav.point(1,0,-1,left),[1,0,-1])
})

test('instalar un puesto conserva la marcha donde queda paso y revisa los giros pendientes',()=>{
 const w=collisionWorld(),nav=walkingSpace(w)
 const m=actor('C4',0,0)
 sample({tick:0},0,nav)
 trace(m,m.person,0,0)
 sample({tick:2,steps:[[1,{C4:[.5,0]}]]},400,nav)
 trace(m,m.person,1,0)
 advance(m,510)
 w.displays([{name:'Mesa',x:.5,y:-.18,a:.05,b:.05,top:.87}])
 sample({tick:3},560,nav)
 trace(m,m.person,1.5,0)
 assert.ok(m.path)
 assert.ok(Math.abs(m.path[0][1]-.25)<1e-9)
 check(w,m.path)
 advance(m,2000)
 assert.equal(m.root.position.x,1.5)
})
