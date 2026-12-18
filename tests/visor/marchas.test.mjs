import {test,beforeEach} from 'node:test'
import assert from 'node:assert/strict'
import {sample,trace,advance} from '../../web/marchas.js'

let m
const person={uid:'C1'}
function packet(tick,time,x,y=0,steps=[],flags={},who=person){
 sample({tick,steps,...flags},time)
 trace(m,who,x,y)
}
function position(){return [m.root.position.x,m.root.position.y]}
function start(){
 m={root:{position:{set(x,y){this.x=x;this.y=y}},rotation:{z:0}}}
 packet(0,0,0,0,[],{paused:true})
 packet(0,0,0)
}
beforeEach(start)

test('ocho muestras tras 12 pasos conservan sus tiempos y la posición final',()=>{
 const steps=Array.from({length:8},(_,i)=>[5+i,{C1:[2.5+i*.5,2]}])
 packet(12,500,6,2,steps)
 assert.deepEqual(position(),[0,0])
 advance(m,500+550*2/12)
 assert.ok(Math.abs(m.root.position.x-1)<1e-7)
 advance(m,500+550*5/12)
 assert.ok(Math.hypot(m.root.position.x-2.5,m.root.position.y-2)<1e-7)
 assert.ok(advance(m,1050))
 assert.deepEqual(position(),[6,2])
 assert.equal(advance(m,8000),false)
 assert.deepEqual(position(),[6,2])
})

test('una llegada anticipada conserva un giro pendiente y no retrocede',()=>{
 packet(2,500,1,1,[[1,{C1:[1,0]}],[2,{C1:[1,1]}]])
 advance(m,637.5)
 assert.deepEqual(position(),[.5,0])
 packet(3,640,1,1.5,[[3,{C1:[1,1.5]}]])
 assert.deepEqual(m.path.slice(1),[[1,1,0],[2,1,1],[3,1,1.5]])
 advance(m,700)
 assert.equal(m.root.position.y,0)
 const previous=position()
 advance(m,699)
 assert.deepEqual(position(),previous)
 advance(m,2000)
 assert.deepEqual(position(),[1,1.5])
})
test('redibujar el mismo intervalo no reinicia el reloj',()=>{
 packet(1,500,.5)
 advance(m,775)
 packet(1,820,.5)
 assert.deepEqual(position(),[.25,0])
 advance(m,1050)
 assert.deepEqual(position(),[.5,0])
})
test('pausa durante el movimiento y salto fijan la muestra',()=>{
 for(const flags of [{paused:true},{jumpTo:600},{jumpTo:0}]){
   start()
   packet(1,500,.5)
   advance(m,775)
   packet(1,800,.5,0,[],flags)
   assert.equal(m.path,null)
   assert.deepEqual(position(),[.5,0])
 }
})
test('no conecta interiores, ausencias, personas diferentes ni ubicaciones imposibles',()=>{
 for(const move of [
   ()=>packet(1,500,.5,0,[],{},{...person,indoors:true}),
   ()=>packet(1,500,.5,0,[],{},{uid:'C2'}),
   ()=>packet(1,500,8),
   ()=>packet(2,500,1,0,[[1,{C1:[42,1]}]]),
   ()=>packet(1,500,.5,0,[],{},{...person,action:'En la huerta'}),
   ()=>packet(1,4000,.5),()=>packet(-1,500,.5),()=>packet(100,500,.5)
 ]){
   start()
   move()
   assert.equal(m.path,null)
   assert.deepEqual(position(),[m.endX,m.endY])
 }
})
test('la última posición oficial prevalece sin alterar los datos recibidos',()=>{
 const steps=[[1,{C1:[.5,0]}],[2,{C1:[1,0]}]]
 const original=structuredClone(steps)
 packet(2,500,.9,0,steps)
 advance(m,1500)
 assert.deepEqual(position(),[.9,0])
 assert.deepEqual(steps,original)
})

test('respeta un intervalo sin posición exterior y recupera la marcha al salir',()=>{
 packet(4,500,3.5,0,[[1,{C1:[.5,0]}],[2,{}],[3,{C1:[3,0]}],[4,{C1:[3.5,0]}]])
 assert.equal(m.path,null)
 advance(m,568.75)
 assert.deepEqual(position(),[.25,0])
 advance(m,800)
 assert.equal(m.absent,true)
 assert.ok(m.root.position.x<=.5)
 advance(m,981.25)
 assert.equal(m.absent,false)
 assert.deepEqual(position(),[3.25,0])
 advance(m,1050)
 assert.deepEqual(position(),[3.5,0])
 assert.equal(m.interrupted,null)
})
