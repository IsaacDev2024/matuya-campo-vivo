import test from 'node:test'
import assert from 'node:assert/strict'
import {collisionWorld} from '../../web/colisiones.js'
import {outdoorFurniture} from '../../web/paso-libre.js'

test('el acceso a la selva termina en los lotes asignados por el motor',()=>{
 const scene=collisionWorld(62,[{x:58.8,y:2.8,home:1},{x:58.8,y:-2.8}])
 for(const x of [56,56.1,58.8,61.58])assert.equal(scene.hit(x,2.8,0),'')
 assert.match(scene.hit(58.8,-2.8,0),/Selva/)
 assert.match(scene.hit(61.7,2.8,0),/Selva/)
})

test('el centro del molino bloquea al visitante y las rutas, la puerta queda libre',()=>{
 const scene=collisionWorld(62)
 const w={lab:{flags:{sinMagia:true}},homes:[],fabricas:{plants:{
   m:{x:4,y:8,workX:5,workY:8,kind:'molino',halfWidth:.62,halfDepth:.50}
 }}}
 scene.displays(outdoorFurniture(w,[]))
 assert.match(scene.hit(4,8,0),/molino/)
 assert.match(scene.routes.crossing(3,8,5,8),/molino/)
 assert.equal(scene.hit(5,8,0),'')
 w.lab.flags.sinMagia=false
 scene.displays(outdoorFurniture(w,[]))
 assert.equal(scene.routes.blocked(4,8),'')
})
