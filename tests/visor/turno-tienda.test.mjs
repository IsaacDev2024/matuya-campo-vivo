import {test} from 'node:test'
import assert from 'node:assert/strict'
import {storeHome,staffedStores} from '../../web/turno-tienda.js'

const own={id:17,x:-17,y:-22,store:{id:92,good:'oil'}}
const other={id:120,x:-42,y:47.6,store:{id:89,good:'eggs'}}
const worker={uid:'C23',home:17,action:'Atendiendo tienda',assignment:'Atendiendo tienda',
              destX:-42,destY:47.6,x:-42,y:47}
const w={homes:[own,other],farmers:[worker]}

test('la casa del empleado no sustituye al destino de un turno atendido',()=>{
 const original=structuredClone(w)
 for(const minute of [0,810,1230]){
   const next={...w,minute}
   assert.equal(storeHome(next,worker),other)
   assert.deepEqual([...staffedStores(next)],[120])
 }
 assert.deepEqual(w,original)
})
test('la asignación por sí sola, el viaje y la ausencia no abren el mostrador',()=>{
 for(const change of [{action:'En camino'},{action:'En casa'},{assignment:''},{absent:true}]){
   const p={...worker,...change}
   assert.equal(storeHome(w,p),null)
   assert.equal(staffedStores({...w,farmers:[p]}).size,0)
 }
})
test('la repetición y los destinos ambiguos conservan la presentación neutra',()=>{
 for(const farmers of [undefined,[],[{action:worker.action}], [{...worker,destX:undefined}]])
   assert.equal(staffedStores({...w,farmers}),null)
 for(const homes of [[own],[own,{...other,store:null}],[own,other,{...other,id:122}]]){
   assert.equal(storeHome({homes},worker),null)
   assert.equal(staffedStores({...w,homes}),null)
 }
})
