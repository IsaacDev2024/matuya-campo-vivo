import test from 'node:test'
import assert from 'node:assert/strict'
import {wasteSites} from '../../web/residuos.js'
import {collisionWorld} from '../../web/colisiones.js'
import {metresPerUnit as metre,observer} from '../../web/medidas.js'
import {bays,inLane} from '../../web/ruta-vial.js'

const floor={height:()=>.038}
const sites={'Mercado':[-6,8],Plaza:[0,5.5],Colegio:[17,7],Cancha:[-13,-14],'Alcaldía':[1.5,8]}
const zones=Object.fromEntries(Object.entries(sites).map(([k,[x,y]])=>[k,{x,y,bags:238,loose:53}]))

test('las cinco zonas conservan su inventario, el barrido, las bahías y el paso de auxilio',()=>{
 const copy=structuredClone(zones),items=wasteSites(zones,floor)
 assert.deepEqual(items,wasteSites(zones,floor))
 assert.deepEqual(copy,zones)
 assert.equal(items.length,80)
 const scene=collisionWorld(62)
 scene.displays(items)
 for(const [x,y] of Object.values(sites))assert.equal(scene.blocked(x,y),'')
 for(const [i,p] of items.entries()){
   assert.equal(p.bottom,floor.height(p.x,p.y))
   assert.ok(p.a*metre>=.17&&p.a*metre<.234)
   assert.ok((p.top-p.bottom)*metre>=.363&&(p.top-p.bottom)*metre<.531)
   assert.equal(scene.hit(p.x,p.y,p.bottom),'Residuos')
   const touched=items.filter(q=>Math.hypot(q.x-p.x,q.y-p.y)<observer.radius+q.a)
   assert.equal(scene.vertical(p.x,p.y,1,0),Math.max(...touched.map(q=>q.top)))
   assert.equal(inLane(p.x,p.y,p.a,p.a),false)
   assert.ok(bays.every(b=>Math.hypot(p.x-b.x,p.y-b.y)>.42))
   for(const q of items.slice(0,i))assert.ok(Math.hypot(p.x-q.x,p.y-q.y)>p.a+q.a)
 }
})

test('recoger libera el paso, construir invalida la posición y los escalones no dejan bolsas flotando',()=>{
 const scene=collisionWorld(62)
 const plaza={Plaza:{...zones.Plaza,bags:1}}
 const [first]=wasteSites(plaza,floor)
 const {x,y}=first
 const revision=scene.buildingRevision
 scene.displays([first])
 assert.equal(scene.ridingSpace(x,y,1,0,.5),false)
 assert.equal(scene.builtAt(x,y),'')
 assert.equal(scene.buildingRevision,revision)
 const before=scene.routes.revision
 scene.displays(wasteSites({Plaza:{...zones.Plaza,bags:0}},floor))
 assert.ok(before<scene.routes.revision)
 assert.ok(scene.ridingSpace(x,y,1,0,.5))
 assert.equal(scene.routes.crossing(x-.2,y,x+.2,y),'')
 const [other]=wasteSites(plaza,{height:u=>u>x?.2:0})
 assert.ok(Math.abs(other.x-x)>other.a)
 scene.sites([{x,y,stage:.5}])
 assert.ok(scene.buildingRevision>revision)
 assert.equal(scene.builtAt(x,y),'Obra')
 assert.notDeepEqual(wasteSites(plaza,floor,scene.builtAt),[first])
 assert.deepEqual(wasteSites(plaza,floor,()=>true),[])
})
