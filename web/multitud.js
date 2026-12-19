import {stature,cycleScale} from './medidas.js'
import {pace} from './pisada.js'
// El ancla conserva escala, orientación, selección y colisiones aunque cambie
// la representación. Solo se articulan en detalle las personas cercanas.
import * as T from 'three'
import {appearance,character,signature} from './personajes.js'
import {mount,wheelSupport} from './movilidad.js'
import {advance,playback} from './marchas.js'
import {texture} from './superficies.js'

export function anchor(person){
 const root=new T.Group(),look=appearance(person)
 root.scale.copy(stature(look.scale))
 root.userData.uid=person.uid
 return {root,look,signature:signature(person)}
}

export function step(m,now,space,dt,floor,stopped){
 const pos=m.root.position
 pos.x=m.baseX;pos.y=m.baseY
 if(m.transfer?.projected){
   m.moving=m.transfer.moving
   m.transfer.projected=false
 }else m.moving=!stopped&&advance(m,playback(m.packet,now))
 m.root.userData.absent=m.absent
 if(m.absent)return
 space.place(m,stopped?0:dt,floor)
 m.root.userData.bike=m.bike
 pos.z=m.bike?
   wheelSupport(floor,pos.x,pos.y,m.root.rotation.z,m.person.riding,m.bike).height:
   floor.height(pos.x,pos.y)
 if(!m.indoor&&!m.unplaced){
   // Al recuperar el paso tras ceder, la ruta puede haber terminado
   // antes de que los pies lleguen a su destino.
   if(!stopped&&(Math.abs(m.vx)>.001||Math.abs(m.vy)>.001))m.moving=true
   pace(m,dt,stopped)
 }
}

// Un lote por geometría. No se duplica la geometría de los retratos, ni se
// mantienen en el árbol de Three los esqueletos de toda la población.
function batches(scene,lights){
 const groups=new Map()
 const cloth=new T.MeshStandardMaterial({roughness:.92})
 // Las cuatro superficies de tela ya forman lotes independientes.
 // El entramado se atenúa antes de ser más fino que un píxel.
 const weave=new T.MeshStandardMaterial({roughness:.98})
 weave.onBeforeCompile=shader=>{
   shader.vertexShader='varying vec2 thread;\n'+shader.vertexShader.replace('#include <begin_vertex>',
     '#include <begin_vertex>\n thread=vec2(uv.x*38.,position.z*23.);')
   shader.fragmentShader='varying vec2 thread;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
     #include <color_fragment>
     vec2 area=fwidth(thread);
     float show=1.-smoothstep(.29,.73,max(area.x,area.y));
     vec2 line=cos(thread*6.283185);
     diffuseColor.rgb*=1.+show*(.043*line.x+.056*line.y+.026*line.x*line.y);
     float stripe=1.-smoothstep(.27,.48,abs(fract(thread.x*.1)-.5));
     diffuseColor.rgb*=1.+.04*(stripe-.67)*(1.-smoothstep(1.1,4.,area.x));
   `)
 }
 // Sumamos la luz tenue de las guirnaldas solo en los personajes. Se
 // calcula por vértice y se reutilizan los lotes tanto de día como de noche.
 if(lights)for(const m of [cloth,weave]){
   const before=m.onBeforeCompile
   m.customProgramCacheKey=()=>m===weave?'calle:tejido':'calle:base'
   m.onBeforeCompile=(shader,renderer)=>{
     before.call(m,shader,renderer)
     shader.uniforms.booths=lights
     shader.vertexShader='uniform vec3 booths[4];varying float glow;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
       #include <begin_vertex>
       glow=0.;
       if(booths[0].z>0.){
         vec3 point=(instanceMatrix*vec4(position,1.)).xyz;
         for(int j=0;j<4;j++){
           vec3 d=abs(vec3(booths[j].xy,.81)-point);
           d.x=max(0.,d.x-.89);
           glow+=booths[j].z*(1.-smoothstep(.16,1.47,length(d)));
         }
       }
     `)
     shader.fragmentShader='varying float glow;\n'+shader.fragmentShader.replace('#include <lights_fragment_end>',
       '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(.68,.32,.102)*glow;')
   }
 }
 function create(geo,material,capacity){
   const mesh=new T.InstancedMesh(geo,material,capacity)
   mesh.count=0
   mesh.frustumCulled=false // El visor ya descartó las personas fuera de cámara.
   mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
   mesh.receiveShadow=material===cloth||material===weave
   scene.add(mesh)
   return mesh
 }
 function add(geo,matrix,color,material=geo.userData.woven?weave:cloth){
   let mesh=groups.get(geo)
   if(!mesh){
     mesh=create(geo,material,64)
     groups.set(geo,mesh)
   }else if(mesh.count===mesh.instanceMatrix.count){
     const old=mesh
     mesh=create(geo,material,old.count*2)
     mesh.instanceMatrix.array.set(old.instanceMatrix.array)
     mesh.count=old.count
     if(old.instanceColor){
       mesh.setColorAt(0,color)
       mesh.instanceColor.array.set(old.instanceColor.array)
     }
     groups.set(geo,mesh)
     old.removeFromParent()
     old.dispose()
   }
   mesh.setMatrixAt(mesh.count,matrix)
   if(color)mesh.setColorAt(mesh.count,color)
   mesh.count++
 }
 function begin(){
   for(const mesh of groups.values())mesh.count=0
 }
 function finish(){
   for(const mesh of groups.values()){
     mesh.visible=!!mesh.count
     if(!mesh.visible)continue
     for(const attr of [mesh.instanceMatrix,mesh.instanceColor])if(attr){
       attr.clearUpdateRanges()
       attr.addUpdateRange(0,mesh.count*attr.itemSize)
       attr.needsUpdate=true
     }
   }
 }
 return {add,begin,finish}
}

export function crowd(scene,sun,floor,lights){
 const {add,begin,finish}=batches(scene,lights)
 const globe=new T.SphereGeometry(1,8,5).rotateX(Math.PI/2)
 const coat=new T.CylinderGeometry(.91,1,1,8).rotateX(Math.PI/2)
 const low=new T.IcosahedronGeometry(1)
 const pixel=new T.OctahedronGeometry(1)
 const circle=new T.CircleGeometry(1,12)
 const falloff=texture(64,64,ctx=>{
   const gradient=ctx.createRadialGradient(32,32,0,32,32,32)
   gradient.addColorStop(0,'#fff')
   gradient.addColorStop(.34,'#ffffffc0')
   gradient.addColorStop(1,'#ffffff00')
   ctx.fillStyle=gradient;ctx.fillRect(0,0,64,64)
 })
 const shade=new T.MeshBasicMaterial({color:0x151910,map:falloff,transparent:true,opacity:.49,depthWrite:false})
 const direction=new T.Vector3()
 const contact=new T.Vector3()
 const part=new T.Object3D(),matrix=new T.Matrix4(),tint=new T.Color()
 const full=new Set(),candidates=[]
 let base
 function piece(geometry,color,x,y,z,w,d,h,angle=0){
   part.position.set(x,y,z);part.scale.set(w,d,h);part.rotation.x=angle
   part.updateMatrix()
   matrix.multiplyMatrices(base,part.matrix)
   if(geometry===circle)add(circle,matrix,null,shade)
   else add(geometry,matrix,tint.setHex(color))
 }
 function silhouette(m){
   const {n,skin,hair,shirt,trim,hat,pants,baby,skirt,elder}=m.look
   const {strength,seated,size}=m
   const near=size>=13
   const stride=seated?0:strength*Math.cos(n+(m.phase||0))*(elder?.28:.46)
   const lift=-.047*Math.abs(stride)-(seated&&!m.person.riding?.37:0)
   const ball=near?globe:low
   if(baby){
     piece(ball,trim,0,0,.051,.32,.62,.07)
     piece(ball,0xffebc9,0,-.02,.32,.25,.26,.38,-.55)
     piece(ball,skin,0,.18,.73,.23,.22,.24)
     piece(ball,hair,0,.25,.85,.23,.21,.15)
     return
   }
   if(m.person.riding){
     // Las ruedas y el cuadro comparten los lotes del resto de la multitud.
     // También se distingue al conductor cuando el mapa usa siluetas.
     const ratio=cycleScale(m.person.riding)
     const y=ratio/m.root.scale.y,z=ratio/m.root.scale.z
     for(const sign of [-1,1])piece(ball,0x252e34,0,sign*.38*y,.19*z,.065,.19*y,.19*z)
     piece(low,m.person.riding==='Moto'?0xb53829:0x258799,0,0,.315*z,.12,.385*y,.145*z)
   }
   if(size<8){
     // Silueta de dos piezas. Solo bajo seis píxeles se refuerza el color
     // del torso para que las personas sigan siendo localizables en el mapa.
     const w=size<6?.27:.21
     piece(low,shirt,0,0,.43+lift*.5,w,.17,.45+lift*.5)
     piece(pixel,hat===1?0xffdb80:hat===2?trim:hat===3?0xe9dbab:hair,0,0,.918+lift,w*.92,.19,.18)
     return
   }
   if(!near)piece(low,pants,0,0,.26+lift*.5,.126,.109,.261+lift*.5)
   else for(const side of [-1,1]){
     const swing=side*stride
     piece(ball,skirt?skin:pants,.062*side,.216*swing,.25,.051,.057,.254,seated?-.96:swing)
     piece(ball,0x423327,.062*side,.43*swing-.034,.044+Math.abs(swing)*.06,.052,.085,.043)
     piece(ball,shirt,.137*side,-.066*swing,.686+lift,.049,.061,.1,-swing)
     piece(ball,skin,.151*side,-.19*swing-.022,.534+lift,.037,.039,.118,-swing-.09)
   }
   if(skirt)piece(coat,trim,0,0,.421+lift,.154,.133,.22)
   piece(coat,shirt,0,0,.646+lift,near?.129:.165,.107,.328)
   piece(ball,skin,0,-.009,.905+lift,.087,.09,.099)
   piece(ball,hair,0,.018,.952+lift,.088,.087,.062)
   if(m.person.riding==='Moto')piece(ball,0x2b4c58,0,0,.965+lift,.103,.114,.082)
   else if(hat){
     const c=hat===2?shirt:hat===1?0xf5c374:0xe9dbab
     piece(coat,c,0,hat===2?-.043:0,.985+lift,hat===2?.081:.159,.135,.018)
     piece(coat,hat===3?0x5a402b:c,0,0,1.019+lift,.087,.087,.063)
   }
 }
 function shadeAt(x,y,w,d,angle=0){
   const z=floor.height(x,y)
   matrix.makeRotationZ(angle).scale(part.scale.set(w,d,1)).setPosition(x,y,z+.003)
   add(circle,matrix,null,shade)
 }
 function copyPart(o){
   if(!o.isMesh||o.material.transparent)return
   add(o.geometry,o.matrixWorld,o.material.color)
   if(!floor||!(o.userData.sole||o.userData.ball))return
   const {x,y,z}=contact.setFromMatrixPosition(o.matrixWorld)
   const ball=!!o.userData.ball
   const h=z-floor.height(x,y)
   if(h>(ball?.22:.062))return
   const v=o.matrixWorld.elements
   shadeAt(x,y,ball?.048+.12*h:.044,ball?.048+.12*h:.071,Math.atan2(v[1],v[0]))
 }
 function detailed(m,clock){
   if(!m.rig){
     m.rig=character({...m.person,uid:m.root.userData.uid},true,true)
     full.add(m)
   }
   const rig=m.rig
   rig.root.position.copy(m.root.position)
   rig.root.quaternion.copy(m.root.quaternion)
   if(m.bike?.pitch)rig.root.rotateX(m.bike.pitch)
   const p=m.person
   const riding=p.riding
   if(rig.vehicle&&riding&&riding!==rig.kind){
     rig.vehicle.removeFromParent()
     rig.vehicle=null
   }
   if(riding)rig.kind=riding
   mount(rig,riding,m.roll||0,m.crank||0)
   rig.animate(clock,m.moving,p.gait==='Corriendo',m.seated,m.working,riding,
     p.effect==='harvest'?'Sembrando':p.action,m.phase||0,m.strength,m.crank||0,floor)
   rig.root.updateMatrixWorld()
   rig.root.traverseVisible(copyPart)
 }
 function collect(m,size,tracked){
   size*=m.root.scale.z
   m.size=size
   m.seated=!!m.person.riding||m.resting&&!m.moving
   m.priority=m===tracked?Infinity:m.person.riding?size*1.55:size
   candidates.push(m)
 }
 function draw(clock,budget=32,threshold=44){
   begin()
   candidates.sort((a,b)=>b.priority-a.priority)
   const limit=Math.min(candidates.length,budget)
   direction.subVectors(sun.target.position,sun.position)
   const length=Math.min(1.32,Math.hypot(direction.x,direction.y)/Math.max(1,-direction.z))
   const angle=Math.atan2(direction.y,direction.x)
   const dx=.38*length*Math.cos(angle),dy=.38*length*Math.sin(angle)
   let count=0
   for(const m of candidates){
     const root=m.root
     root.updateMatrix()
     base=root.matrix
     piece(circle,null,0,0,.006,.36,.27,1)
     if(floor&&m.bike&&m.size>14){
       const r=.38*cycleScale(m.person.riding),a=root.rotation.z
       const {x,y}=root.position
       for(const k of [-1,1])shadeAt(x-r*k*Math.sin(a),y+r*k*Math.cos(a),.052,.096,a)
     }
     if(m.size>=11&&sun.intensity>.9){
       // Proyección suave sobre el suelo, sin volver a generar el mapa
       // de sombras del pueblo cada vez que un habitante da un paso.
       const s=root.scale.z,p=root.position
       matrix.makeRotationZ(angle).scale(part.scale.set(s*(.24+.43*length),s*.22,1))
       matrix.setPosition(p.x+dx*s,p.y+dy*s,p.z+.005)
       add(circle,matrix,null,shade)
     }
     const close=count<limit&&(m.priority>=(m.rig?threshold*.88:threshold)||m.person.riding&&m.size>=24)
     if(close){
       count++
       detailed(m,clock)
       m.close=true
     }else{
       m.close=false
       silhouette(m)
     }
   }
   // También soltar referencias cuando desaparece una familia de la vista.
   for(const m of full){
     if(!m.close||!m.root.parent||!m.root.visible){
       m.rig=null
       full.delete(m)
     }
   }
   candidates.length=0
   finish()
 }
 return {collect,draw}
}

// Prueba de selección contra el cuerpo, independiente del nivel de detalle.
export function hitPerson(ray,roots,view,physics,tracked){
 const a=new T.Vector3(),b=new T.Vector3(),point=new T.Vector3()
 let best=Infinity,uid
 for(const root of roots){
   if(!root.visible||view.pixels(root.position)<6)continue
   a.copy(root.position);b.copy(a)
   const radius=Math.max(root.scale.x*.24,3.5/Math.max(1,view.pixels(root.position)))
   a.z+=.17*root.scale.z;b.z+=.94*root.scale.z
   if(ray.distanceSqToSegment(a,b,point)>radius*radius)continue
   const distance=point.distanceToSquared(ray.origin)
   if(distance>=best||root!==tracked?.root&&physics.occluded(ray.origin,point))continue
   best=distance;uid=root.userData.uid
 }
 return uid
}
