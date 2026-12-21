import {test} from 'node:test'
import assert from 'node:assert/strict'
import {shifts,serviceNote,serviceTitle} from '../../web/turnos.js'
import {approach,atCounter} from '../../web/filas.js'
import {walkingSpace} from '../../web/paso-libre.js'

const actor=(n,action='Comprando pan',x=-7.5,y=8)=>({uid:'C'+n,x,y,action})
const sample=()=>{
 const workers=[3,4,5,6].map(i=>actor(i,'Horneando pan',-8,8.5))
 const service={workers:workers.map(p=>p.uid),line:['C2','C1'],orders:{C1:'waiting',C2:'served'},
   oven:{ready:0,count:0,elapsed:0,phase:'empty',flour:0}}
 return {tick:40,night:{day:2,places:[{key:'horno',x:-8,y:8,staff:4,visitors:2,service}]},
   farmers:[actor(1),actor(2),...workers]}
}
test('la llegada confirmada manda incluso si el identificador y el archivo están al revés',()=>{
 const w=sample(),copy=structuredClone(w),s=shifts(w)
 const [p,q,b,c,r,t]=w.farmers.map(s)
 assert.deepEqual([b,c,r,t].map(x=>x.seat.task),['pala','despacho','rodillo','lata'])
 assert.equal(p.seat.task,'fila')
 assert.equal(q.seat.task,'pedir')
 assert.equal(q.seat.x,c.seat.x)
 assert.equal(q.exchange,c.exchange)
 assert.equal(serviceTitle(q),'Recibiendo el pan')
 assert.equal(serviceTitle(c),'Entregando pan')
 assert.equal(serviceNote(q),'Pago registrado')
 assert.match(serviceTitle(p),/fila/)
 assert.deepEqual(w,copy)
})
test('la última pieza pagada no vuelve al mostrador y queda libre el primer lugar',()=>{
 const w=sample(),orders={},[p,q]=w.farmers
 const at=()=>shifts(w,null,null,orders)
 const first=at()(q)
 w.tick++
 assert.equal(at()(q).exchange,first.exchange)
 const service=w.night.places[0].service
 service.orders.C2='collected'
 service.line=['C1']
 w.tick++
 const latest=at()
 assert.equal(latest(p).seat.task,'pedir')
 assert.equal(latest(q).seat,undefined)
 assert.equal(latest(p).exchange,undefined)
 assert.equal(serviceTitle(latest(q)),'Con el pan comprado')
 assert.equal(serviceNote(latest(q)),'Compra completada')
})
test('separar existencias de pan, harina, masa y cocción',()=>{
 const w=sample(),p=w.farmers[1],service=w.night.places[0].service
 const info=()=>serviceNote(shifts(w)(p))
 service.orders.C2='empty'
 assert.equal(info(),'Sin insumos')
 service.oven.flour=4
 assert.equal(info(),'Sin pan listo')
 for(const [phase,text] of [['preparing','Preparando la masa'],['baking','Pan en el horno'],['cooling','Enfriando la tanda']]){
   service.oven.phase=service.orders.C2=phase
   assert.equal(info(),text)
 }
})
test('el cliente se acerca despacio, se congela al pausar y solo pide en posición',()=>{
 const seat={x:1,y:0}
 const space=walkingSpace({revision:1,blocked:()=>false,crossing:()=>false})
 const m={root:{position:{x:0,y:0},rotation:{z:0}},service:{seat},packet:{space},person:{},drawX:0,drawY:0}
 const frame=stopped=>{
   m.moving=false
   approach(m,100,stopped)
   atCounter(m)
   return m.drawX=m.root.position.x
 }
 const first=frame(false)
 assert.ok(first>0&&first<.05)
 assert.equal(m.service.settled,false)
 assert.equal(frame(true),first)
 for(let i=0;i<30;i++)frame(false)
 assert.equal(m.drawX,1)
 assert.equal(m.service.settled,true)
})
test('ni la ruta de reproducción de un solo punto ni el recorte de cámara cambian el turno',()=>{
 const s=sample(),p=s.farmers[2],duty=shifts(s)(p)
 const space=walkingSpace({revision:1,blocked:()=>false,crossing:()=>false})
 const m={root:{position:{x:p.x,y:p.y},rotation:{z:0}},service:duty,path:[[0,p.x,p.y]],packet:{space},person:p}
 approach(m,0,true)
 atCounter(m)
 assert.equal(duty.settled,true)
 assert.equal(m.root.position.x,duty.seat.x)
 assert.equal(m.root.position.y,duty.seat.y)
})
test('cada caja y cada puesto de espera caben en la terraza del mercado',()=>{
 const vendors=Array.from({length:8},(_,i)=>actor(i,'Vendiendo en la madrugada',-5,8.5))
 const buyers=Array.from({length:40},(_,i)=>actor(i+10,'Mercando temprano',-5,8))
 const w={farmers:[...buyers,...vendors],night:{places:[{key:'mercado',x:-5,y:8,staff:8,visitors:40}]}}
 const seats=w.farmers.map(shifts(w)).map(s=>s.seat)
 assert.equal(seats.filter(s=>s.task==='pedir').length,2)
 for(const [i,a] of seats.entries()){
   assert.ok(a.y>7.55&&a.y<8.8)
   for(const b of seats.slice(i+1))assert.ok(Math.hypot(a.x-b.x,a.y-b.y)>.248)
 }
})
