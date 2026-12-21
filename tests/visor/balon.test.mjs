import test from 'node:test'
import assert from 'node:assert/strict'
import {register} from 'node:module'

register('../../ops/agricultura/three.mjs',import.meta.url)
const T=await import('three')
const {football,radius,ballMotion}=await import('../../web/balon.js')
const {metresPerUnit,flightTime,units}=await import('../../web/medidas.js')
const {practice}=await import('../../web/recreo.js')

function participant(uid,x,y,action='En la cancha'){
 const root=new T.Group()
 root.position.set(x,y,0)
 root.scale.setScalar(.5)
 return {root,person:{uid,action,age:18},look:{n:0}}
}

test('un balón por cancha, estable al girar y al cambiar el orden de las personas',()=>{
 const a=participant('C1',-13.25,-16),b=participant('C2',-12.75,-16)
 const child=participant('C3',-14,-16,'Juego compartido')
 const group={games:[b,a,child],occupied:()=>false},play=practice(group)
 assert.equal(play(100),a)
 assert.deepEqual([a.watch,b.watch,child.watch],[false,true,true])
 group.games.reverse()
 a.root.visible=false
 assert.equal(play(116),a)
 const heading=b.root.rotation.z
 assert.equal(play(116),a)
 assert.equal(b.root.rotation.z,heading)
 a.person.riding='Moto'
 assert.equal(play(132),b)
 b.moving=true
 assert.equal(play(148),null)
 group.games.length=0
 assert.equal(play(164),null)
})

test('no se patea fuera de las líneas ni si falta espacio, ni se vuela cometa bajo techo',()=>{
 const corner=participant('C9',-15.60,-17.43)
 const child=participant('C12',1,2,'Explorando')
 const group={games:[corner,child],occupied:()=>false}
 const play=practice(group,{blocked:()=>false,occluded:()=>true})
 assert.equal(play(100),corner)
 assert.ok(Math.sin(corner.ballAngle)>0&&Math.cos(corner.ballAngle)<0)
 assert.ok(child.watch)
 group.occupied=()=>true
 assert.equal(play(116),null)
 group.occupied=()=>false
 corner.root.position.x=-15.9
 assert.equal(play(132),null)
})

test('las 32 piezas comparten costuras y las caras apuntan hacia afuera',()=>{
 const g=football()
 assert.equal(football(),g)
 const circumference=2*Math.PI*metresPerUnit*radius
 assert.ok(circumference>=.68&&circumference<=.70)
 const p=g.attributes.position
 const edge=new Map()
 const key=i=>[p.getX(i),p.getY(i),p.getZ(i)].map(k=>k.toFixed(5)).join(',')
 let white=0,black=0,faces=0
 for(let i=0;i<p.count;i++){
   const r=new T.Vector3().fromBufferAttribute(p,i).length()
   assert.ok(r>=.98399&&r<=1.00001)
   if(r<.985)edge.set(key(i),(edge.get(key(i))||0)+1)
 }
 for(let i=0;i<g.index.count;i+=3){
   const [a,b,c]=[0,1,2].map(j=>new T.Vector3().fromBufferAttribute(p,g.index.array[i+j]))
   assert.ok(b.sub(a).cross(c.sub(a)).dot(a)>1e-8)
 }
 for(let i=0;i<p.count;){
   if(g.attributes.color.getX(i)>.5){white++;i+=55}
   else{black++;i+=46}
   faces++
 }
 assert.deepEqual([faces,white,black],[32,20,12])
 // Noventa costuras subdivididas en tres, más sesenta esquinas triples.
 assert.equal([...edge.values()].filter(n=>n===2).length,180)
 assert.equal([...edge.values()].filter(n=>n===3).length,60)
})

test('el tamaño del balón, el arco y la rodadura son independientes de la escala del jugador',()=>{
 for(const h of [.24,.46,.53,.64]){
   const root=new T.Group(),props=new T.Group(),ball=new T.Mesh(football())
   root.scale.set(.82*h,.98*h,h)
   props.add(ball);root.add(props)
   const run=ballMotion(),floor={height:()=>.02}
   root.position.z=.02
   const duration=1000*flightTime(units(.35))
   let peak=0
   for(let i=0;i<=60;i++){
     run(props,root,null,duration*i/60,false,0,floor)
     const v=ball.getWorldScale(new T.Vector3())
     assert.ok(v.toArray().every(q=>Math.abs(q-radius)<1e-7))
     peak=Math.max(peak,props.position.z*h-radius-.088*h)
   }
   assert.ok(Math.abs(peak-units(.35))<1e-7)
   run(props,root,null,2000,true,0,floor)
   const a=ball.rotation.x
   root.position.y-=radius*.4
   run(props,root,null,2016,true,0,floor)
   assert.ok(Math.abs(ball.rotation.x-a-.4)<1e-7)
   assert.ok(Math.abs(props.position.z*h-radius)<1e-7)
 }
})
