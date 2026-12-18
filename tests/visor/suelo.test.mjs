import {test} from 'node:test'
import assert from 'node:assert/strict'
import {footing,trailSurface} from '../../web/suelo.js'

test('apoya los pies en el nivel más alto sin prolongar el suelo más allá del borde',()=>{
 const floor=footing()
 floor.tile(0,0,12,1,-.072,Math.PI/2)
 floor.tile(-1,0,4,3,.0545)
 floor.tile(-1,1,1,1,.19)
 assert.equal(floor.height(4,3),-.128)
 assert.ok(Math.abs(floor.height(0,4)+.07)<1e-9)
 assert.equal(floor.height(0,0),.0565)
 assert.equal(floor.height(-1,1),.192)
 floor.plot({min:{x:-2,y:-6},max:{x:2,y:-3}},(x,y)=>x+y> -5)
 assert.equal(floor.height(0,-4),.002)
 assert.ok(Math.abs(floor.height(0,-5.5)+.07)<1e-9)
 const {points,uv,triangles}=trailSurface([[-2,-4,2,-4,6]],floor.height)
 assert.ok(points.length&&uv.length===points.length*2/3)
 assert.ok(triangles.length&&triangles.every(i=>i>=0&&i<points.length/3))
 for(let i=0;i<points.length;i+=3){
   const z=floor.height(points[i],points[i+1])
   assert.ok(Math.abs(z-points[i+2]-.001)<1e-9)
 }
 assert.equal(floor.height(.5,-4),.002)
})
