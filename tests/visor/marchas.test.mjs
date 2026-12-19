import {test,beforeEach} from 'node:test'
import assert from 'node:assert/strict'
import {sample,trace,advance,playback,parkingAt} from '../../web/marchas.js'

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

test('al aparcar una moto mantiene el tramo motorizado y el final a pie',()=>{
 const steps=[[1,{C1:[1.5,1.5]}],[2,{C1:[3,2.5]}],[3,{C1:[3.5,2.5]}]]
 const flags={traffic:{parked:[{kind:'Moto',uid:'C1'}]}}
 packet(3,500,3.5,2.5,steps,flags)
 assert.ok(m.path)
 advance(m,500+550/3)
 assert.ok(Math.hypot(m.root.position.x-1.5,m.root.position.y-1.5)<1e-7)
 advance(m,1050)
 assert.deepEqual(position(),[3.5,2.5])
 start()
 packet(3,500,3.5,2.5,steps,{traffic:{parked:[{kind:'Moto',uid:'C2'}]}})
 assert.equal(m.path,null)
 start()
 packet(1,500,2,0,[],flags)
 assert.equal(m.path,null)
})

test('un cuadro lento reparte la demora de todo el grupo sin adelantar el reloj',()=>{
 const batch={time:0,duration:500}
 assert.equal(playback(batch,16),16)
 assert.equal(playback(batch,242),56)
 for(let i=0;i<450;i++)assert.equal(playback(batch,242),56)
 let previous=56
 for(let now=258;now<=738;now+=16){
   const t=playback(batch,now)
   assert.ok(t>previous&&t<=now&&t-previous<23)
   previous=t
 }
 assert.equal(previous,738)
})

test('la espera tiene un límite y no pasa a otra respuesta ni sobrevive a una suspensión',()=>{
 const a={time:500,duration:550}
 assert.equal(playback(a,900),700)
 assert.equal(playback({time:900,duration:500},916),916)
 assert.equal(playback(a,1510),1510)
 assert.equal(playback({time:900,duration:0},1190),1190)
})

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

test('el traslado en ambulancia no se dibuja como un peatón',()=>{
 packet(1,500,1,1,[],{},{...person,action:'Ambulancia en camino'})
 assert.equal(m.ready,false)
 assert.equal(m.path,null)
 packet(2,1000,6,4,[],{},{...person,action:'Atendiendo accidente'})
 assert.equal(m.ready,true)
 assert.equal(m.path,null)
 assert.deepEqual(position(),[6,4])
})

test('un viaje completo entre lecturas interrumpe la marcha sin unir los extremos',()=>{
 packet(6,600,6,3,[[1,{C1:[.5,0]}],[2,{}],[3,{}],[4,{}],[5,{C1:[5.5,3]}],[6,{C1:[6,3]}]])
 assert.ok(m.interrupted)
 advance(m,710)
 assert.deepEqual(position(),[.5,0])
 advance(m,930)
 assert.equal(m.absent,true)
 advance(m,1150)
 assert.equal(m.absent,false)
 assert.deepEqual(position(),[5.5,3])
 advance(m,1260)
 assert.deepEqual(position(),[6,3])
})

test('al acelerar reparte un tramo rápido y conserva cada esquina y espera',()=>{
 const moto={uid:'C1',riding:'Moto'}
 const steps=[[1,{C1:[1.5,0]}],[2,{C1:[1.5,.5]}],[3,{C1:[1.5,.5]}],[4,{C1:[1.5,2]}]]
 packet(4,500,1.5,2,steps,{speed:24},moto)
 const at=k=>{advance(m,500+550*k/4);return position()}
 assert.deepEqual(at(1),[1,0])
 assert.deepEqual(at(1.5),[1.5,0])
 assert.deepEqual(at(2),[1.5,.5])
 assert.deepEqual(at(2.75),[1.5,.5])
 assert.deepEqual(at(4),[1.5,2])
})
test('con el reloj habitual conserva el tiempo original del giro rápido',()=>{
 const steps=[[1,{C1:[1.5,0]}],[2,{C1:[1.5,.5]}]]
 packet(2,500,1.5,.5,steps,{speed:8},{uid:'C1',riding:'Moto'})
 advance(m,775)
 assert.deepEqual(position(),[1.5,0])
})

test('conserva el estacionamiento intermedio hasta recoger la misma moto',()=>{
 const origin={uid:'C1',kind:'Moto',x:0,y:0,bay:null}
 const one={...origin,x:2.5}
 const end={...origin,x:5.5}
 const source=Object.freeze({uid:'C1',action:'Caminando'})
 packet(0,0,0,0,[],{traffic:{parked:[origin]},paused:true})
 packet(0,0,0,0,[],{traffic:{parked:[origin]}})
 const steps=[.5,1.5,2.5,3,2.5,4,5.5,6].map((x,i)=>[i+1,{C1:[x,0]}])
 const mounts=[[1,{},[]],[2,{C1:'Moto'},[]],[4,{},[one]],
   [6,{C1:'Moto'},[]],[8,{},[end]]]
 const world={speed:8,mounts,traffic:{parked:[end]}}
 packet(8,1000,6,0,steps,world,source)
 const visited=[]
 let last,rows
 for(let t=1000;t<=2200;t+=10){
   rows=parkingAt(t)??rows
   const tag=m.person.riding||rows[0]?.x
   if(tag!==last)visited.push(tag)
   last=tag
   assert.equal(rows.length,m.person.riding?0:1)
   assert.equal(m.person.uid,source.uid)
   m.drawX=m.root.position.x;m.drawY=m.root.position.y
 }
 assert.deepEqual(visited,[0,'Moto',2.5,'Moto',5.5])
 assert.strictEqual(m.person,source)
 assert.equal(source.riding,undefined)
 assert.deepEqual(world.traffic.parked,[end])
 assert.deepEqual(position(),[6,0])
})
test('una bicicleta en tránsito no queda también dibujada en la bahía',()=>{
 const bike={uid:'C1',kind:'Bicicleta',x:1.5,y:0,bay:null}
 const begins={mounts:[[1,{C1:'Bicicleta'},[]],[3,{},[bike]]],traffic:{parked:[bike]}}
 packet(3,600,2,0,[[1,{C1:[.5,0]}],[2,{C1:[1.5,0]}]],begins)
 assert.deepEqual(parkingAt(600),[])
 assert.equal(m.person.riding,'Bicicleta')
 let last
 for(let now=616;now<=1390;now+=16)last=parkingAt(now)??last
 assert.deepEqual(last,[bike])
 assert.equal(m.person.riding,undefined)
})
test('pausar o saltar en el tiempo descarta el vehículo anterior y su turno pendiente',()=>{
 for(const flags of [{paused:true},{jumpTo:400},{tick:240}]){
   start()
   packet(3,100,2,0,[[1,{C1:[1,0]}],[2,{C1:[1.5,0]}]],{mounts:[[1,{C1:'Moto'},[]],[3,{},[]]]})
   parkingAt(100)
   assert.equal(m.person.riding,'Moto')
   const current=Object.freeze({uid:'C1'})
   packet(4,180,7,8,[],flags,current)
   assert.equal(parkingAt(220),null)
   assert.strictEqual(m.person,current)
   assert.deepEqual(position(),[7,8])
 }
})
