import test from 'node:test'
import assert from 'node:assert/strict'
import {collisionWorld} from '../../web/colisiones.js'

test('el árbol de adorno cede el suelo al taller y levanta las ramas sobre los aleros',()=>{
 const scene=collisionWorld(62)
 const sites=[{x:15.5,y:22,a:.69,b:.59,top:1.22},{x:16.5,y:22,a:.27,b:.27,top:.63}]
 assert.equal(scene.treeClearance(15.8,22.135,.77,sites),-1)
 assert.equal(scene.treeClearance(16.61,22.142,.63,sites),-1)
 assert.ok(scene.treeClearance(14.45,21.804,.71,sites)>1.4)
 assert.ok(scene.treeClearance(18.6,22,1,sites)<.3)
})

test('también se evita un muro girado y se respeta el volumen de otro tronco',()=>{
 const scene=collisionWorld(62)
 scene.piece('Techo',1.8,-1.8,2,.55,1.4,2,Math.PI/4)
 assert.equal(scene.treeClearance(2.8,-.8,.47),-1)
 assert.ok(scene.treeClearance(3.31,-1.26,1)>2.2)
 scene.piece('Árbol',-7,8,.13,.13,-.06,1.37,0,true)
 assert.equal(scene.treeClearance(-7.2,8,1),-1)
 assert.ok(scene.treeClearance(-7.37,8,1)<.3)
})
