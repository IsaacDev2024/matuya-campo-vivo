import {test} from 'node:test'
import assert from 'node:assert/strict'
import {resolution,cadence} from '../../web/resolucion.js'

test('compensa carga sostenida y recupera definición sin oscilar en cada cuadro',()=>{
 const sizes=[]
 const r=resolution(value=>sizes.push(value))
 let time=0
 function run(count,dt){for(let i=0;i<count;i++)r.frame(time+=dt)}
 r.resize(1200,800,2)
 assert.deepEqual(sizes,[1.6])
 run(120,33.34);run(1,125);run(1,4500)
 assert.deepEqual(sizes,[1.6])
 run(90,50)
 assert.ok(sizes.at(-1)<1.6)
 run(300,60)
 assert.equal(sizes.at(-1),.8)
 const n=sizes.length
 run(140,16.67)
 assert.equal(sizes.length,n)
 run(3100,16.67)
 assert.equal(sizes.at(-1),1.6)
 r.resize(3840,2160,2)
 assert.equal(sizes.at(-1),1)
 r.resize(1300,800,1)
 run(600,16)
 assert.equal(sizes.at(-1),1)
})

test('presenta los intervalos reales sin perder un cuadro lento',()=>{
 const clock=cadence()
 for(let i=0;i<100;i++)assert.equal(clock.frame(i*20),undefined)
 assert.deepEqual(clock.frame(2000),{fps:50,max:20})
 for(let i=1;i<=90;i++)clock.frame(2000+i*20)
 assert.deepEqual(clock.frame(4000),{fps:46,max:200})
})

test('la pausa o el cambio de pestaña no contamina la medición siguiente',()=>{
 const clock=cadence()
 clock.frame(0)
 clock.frame(500)
 clock.reset()
 for(let i=0;i<80;i++)assert.equal(clock.frame(50000+i*25),undefined)
 assert.deepEqual(clock.frame(52000),{fps:40,max:25})
})
