import {test} from 'node:test'
import assert from 'node:assert/strict'
import {resolution} from '../../web/resolucion.js'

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
