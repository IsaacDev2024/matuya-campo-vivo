// Un registro por patio, potrero o taller. Las poses lejanas y las fachadas
// se construyen una vez. Solo los animales en primer plano mueven articulaciones.
import * as T from 'three'
import {instances} from './instancias.js'
import {drawing,ruralMaterials,lawn,earth,tuft} from './piezas-rurales.js'
import {wheelbarrow,milking} from './medidas.js'
import {random} from './plantas.js'
import {herds} from './ganado.js'
import {cow,hen,coats} from './corral.js'
import {workshops,workshop,barrow,tyreRadius} from './talleres.js'

function sign(name){
 const canvas=document.createElement('canvas')
 canvas.width=384;canvas.height=96
 const g=canvas.getContext('2d')
 g.fillStyle='#193a30ed';g.beginPath();g.roundRect(4,6,376,84,18);g.fill()
 g.strokeStyle='#dbbd7e';g.lineWidth=3;g.stroke()
 g.fillStyle='#fff9e8';g.font='600 44px Georgia,serif';g.textAlign='center';g.textBaseline='middle'
 g.fillText(name,192,49,340)
 const map=new T.CanvasTexture(canvas)
 map.colorSpace=T.SRGBColorSpace
 return new T.SpriteMaterial({map,depthWrite:false,transparent:true})
}

function hens(h,n,floor,physics){
 const flock=[]
 const x=h.x+.9,y=h.y+1.1
 // Se reserva el centro para el cuidador. Se comprueba el patio real, con
 // los anexos y el árbol de la vivienda, antes de asignar cada posición.
 for(let i=0;i<n;i++){
   for(let j=0;j<96;j++){
     const a=h.id+(i+j)*2.4,r=.207+.097*((i*7+j)%4)+.035*Math.floor(j/12)
     const u=x+r*Math.cos(a),v=y+r*Math.sin(a)
     if(physics.blocked(u,v)||flock.some(t=>Math.hypot(t.x-u,t.y-v)<.196))continue
     flock.push({x:u,y:v,z:floor.height(u,v)+.005,id:h.id*13+i,a:a*1.77})
     break
   }
 }
 return flock
}
function decorate({part,origin},r){
 const {type,x,y,z,level}=r
 origin(x,y,z,r.heading)
 if(type==='taller')workshop(part,r.kind,level>0)
 if(type==='potrero'){
   part(lawn,0xa1c45c,0,0,.008,3.46,3.37,1)
   if(level>=2){
     const rng=random(Math.round(17*x+31*y))
     for(let i=0;i<164;i++){
       const u=rng()*3.33-1.665,v=rng()*3.18-1.59
       if(r.buildings.some(t=>Math.abs(x+u-t.x)<.70&&Math.abs(y+v-t.y)<.6||
          Math.abs(x+u-t.workX)<.35&&Math.abs(y+v-t.workY)<.32))continue
       const h=.042+rng()*.11
       part(tuft,i%3?0xb5cc63:0x93b653,u,v,.008,.091,.091,h,rng()*6)
     }
   }
 }
 for(const a of r.animals){
   origin(a.x,a.y,a.z,a.a)
   if(type==='patio'&&level>0)part(earth,0xcfa46e,0,0,-.003,.21,.174,1)
   if(level<2)r.pose(part,a.id,level,0)
 }
}

export function farmyard(scene,floor,{physics,coating}){
 const root=new T.Group();root.name='Granja y fábricas';scene.add(root)
 const signs=new Map(),materials=ruralMaterials(coating)
 coats(materials)
 workshop.materials?.(materials)
 const plain=new T.MeshStandardMaterial({roughness:.91})
 const color=new T.Color(),point=new T.Vector3()
 const fixed=instances(root),moving=instances(root),carts=instances(root)
 const brushes=batch=>drawing((g,m,c)=>batch.add(g,m,color.setHex(c),materials.get(g)||plain))
 const dynamic=brushes(moving),cart=brushes(carts)
 const records=new Map(),near=[],loads=new Map()
 let changed=true,revision=0,last=-1,time=0,previousCarts=false,layout=-1
 let pieces=[]
 const bake=drawing((g,m,c)=>pieces.push([g,m.clone(),c]))
 function put(key,type,x,y,stamp,make){
   const old=records.get(key)
   if(old&&old.x===x&&old.y===y&&old.stamp===stamp&&
      (type!=='patio'||layout===physics.revision||!old.animals.some(a=>physics.blocked(a.x,a.y)))){
     old.seen=revision;return
   }
   old?.sign?.removeFromParent()
   const z=floor.height(x,y)
   const row={x,y,z,type,stamp,seen:revision,level:-1,animals:[],...make()}
   const radius=type==='potrero'?2.72:type==='patio'?1.12:1.49
   row.sphere=new T.Sphere(new T.Vector3(x,y,z+(type==='taller'?.63:.16)),radius)
   if(type==='taller'){
     const name=workshops[row.kind]?.name||'Taller'
     if(!signs.has(name))signs.set(name,sign(name))
     const sprite=row.sign=new T.Sprite(signs.get(name))
     sprite.scale.set(1.06,.265,1);sprite.position.set(x,y,z+1.37)
     sprite.renderOrder=5
     root.add(sprite)
   }
   records.set(key,row);changed=true
 }
 function draw(w,groups=herds(w)){
   revision++
   root.visible=!!w.lab?.flags?.sinMagia
   loads.clear()
   if(!root.visible){changed=true;return}
   const plants=Object.entries(w.fabricas?.plants||{}).filter(([,p])=>p.x!=null)
   const byField=new Map()
   for(const [key,p] of plants){
     put('t'+key,'taller',p.x,p.y,p.kind+'/'+p.workX,()=>({
       kind:p.kind,heading:p.workX<p.x?Math.PI:0
     }))
     if(p.plot!=null){
       if(!byField.has(p.plot))byField.set(p.plot,[])
       byField.get(p.plot).push(p)
     }
   }
   for(const h of w.homes||[]){
     const n=h.animals?.gallinas
     if(n)put('h'+h.id,'patio',h.x+.9,h.y+1.1,n,()=>({animals:hens(h,n,floor,physics),pose:hen}))
   }
   for(let i=0;i<w.plots.length;i++){
     const p=w.plots[i]
     if(p.use!=='potrero')continue
     const group=groups.get(i)||[],buildings=byField.get(i)||[]
     const stamp=[...group.map(a=>a.id+','+a.x+','+a.y),...buildings.map(b=>b.x+','+b.y)].join('/')
     put('p'+i,'potrero',p.x,p.y,stamp,()=>({
       animals:group.map(a=>({...a,z:floor.height(a.x,a.y)+milking.ground})),pose:cow,buildings
     }))
   }
   for(const [key,r] of records)if(r.seen!==revision){
     r.sign?.removeFromParent();records.delete(key);changed=true
   }
   layout=physics.revision
   for(const f of w.farmers){
     if(f.riding||f.indoors||f.absent)continue
     const action=f.action==='En camino'?f.assignment:f.action
     if(action?.startsWith('Llevando '))loads.set(f.uid||'C'+f.id,action.split(' ')[1])
   }
 }
 function select(view,camera,frustum){
   let dirty=changed
   for(const r of records.values()){
     const at=r.sphere.center
     const visible=frustum.intersectsSphere(r.sphere)&&view.centered(point.copy(at).project(camera))
     const size=visible?view.pixels(at):0
     const level=!visible?-1:r.type==='patio'?(size<57?0:size<132?1:2):
       r.type==='potrero'?(size<16?0:size<76?1:2):Number(size>=32)
     if(r.sign)r.sign.visible=size>=39&&view.textVisible(point.copy(r.sign.position).project(camera))
     if(level===r.level)continue
     r.level=level;dirty=true
     if(level>=0&&r.baked!==level){
       pieces=[]
       decorate(bake,r)
       r.pieces=pieces;r.baked=level
     }
   }
   if(!dirty)return
   fixed.begin();near.length=0
   for(const r of records.values())if(r.level>=0){
     for(const [g,m,c] of r.pieces)fixed.add(g,m,color.setHex(c),materials.get(g)||plain)
     if(r.level===2&&r.animals.length)near.push(r)
   }
   fixed.finish();changed=false;last=-1
 }
 function push(roots,view,freeze){
   if(!loads.size&&!previousCarts)return
   carts.begin()
   for(const actor of roots){
     const item=loads.get(actor.userData.uid)
     if(!item||!actor.visible||actor.userData.indoors)continue
     const {x,y,z}=actor.position
     const original=actor.rotation.z
     let a=original
     // El ancho barrido por una persona ya incluye 0,10 u de radio.
     // Si el morro no cabe, girar juntos el porteador y la carretilla.
     for(const offset of [0,.28,-.28,.55,-.55,.89,-.89,1.32,-1.32,1.65,-1.65,2.24,-2.24,Math.PI]){
       const test=original+offset
       if(!physics.routes.crossing(x,y,x+.49*Math.sin(test),y-.49*Math.cos(test))){
         a=test;break
       }
     }
     actor.rotation.z=a
     const wheel=actor.userData.barrow??={x,y,angle:0}
     if(!freeze)wheel.angle+=((x-wheel.x)*Math.sin(a)-(y-wheel.y)*Math.cos(a))/tyreRadius
     wheel.x=x;wheel.y=y
     const ground=floor.height(x+.463*Math.sin(a),y-.463*Math.cos(a))
     cart.origin(x,y,ground,a-Math.PI/2)
     barrow(cart.part,item,wheel.angle,wheelbarrow.gripReach*actor.scale.y,wheelbarrow.gripHeight*actor.scale.z+z-ground,view.pixels(actor.position)>54)
   }
   carts.finish();previousCarts=!!loads.size
 }
 function frame(roots,view,camera,frustum,ms,freeze,moved){
   if(!root.visible)return
   if(changed||moved)select(view,camera,frustum)
   if(!freeze)time=ms*.001
   if(last<0||near.length&&time-last>=1/30){
     moving.begin();last=time
     for(const r of near)for(const a of r.animals){
       dynamic.origin(a.x,a.y,a.z,a.a)
       r.pose(dynamic.part,a.id,2,time)
     }
     moving.finish()
   }
   push(roots,view,freeze)
 }
 return {draw,frame}
}
