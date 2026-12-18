// Reloj exclusivo del visor. La red trae muestras irregulares y hasta ocho
// posiciones recientes. Cada tramo conserva el número de paso del servidor.
let batch
const limit=(n,min,max)=>Math.max(min,Math.min(n,max))

export function sample(w,now=performance.now(),space=null){
 const revision=space?.revision
 const prev=batch
 if(prev&&prev.space===space&&prev.revision===revision&&w.tick===prev.tick&&!w.paused&&!prev.paused&&w.jumpTo==null&&!prev.jump)return
 const tick=w.tick, gap=prev?tick-prev.tick:0
 const interval=prev?now-prev.time:0
 const reset=!prev||w.paused||prev.paused||prev.jump||w.jumpTo!=null||
   gap<=0||gap>32||interval<0||interval>3500
 // Una reserva breve absorbe la variación de red. Nunca extrapolar después
 // de la última muestra ni acumular una cola de varios segundos.
 const cadence=reset?0:prev.cadence?prev.cadence*.68+interval*.32:interval
 const duration=reset?0:limit(cadence*1.1,100,1800)
 const frames=duration?(w.steps||[]).filter(([t])=>t>prev.tick&&t<=tick):[]
 batch={tick,space,revision,previous:prev?.tick,paused:w.paused,jump:w.jumpTo!=null,time:now,duration,cadence,frames}
}

function plausible(a,b,ride){
 const dt=b[0]-a[0]
 const length=Math.hypot(b[1]-a[1],b[2]-a[2])
 return dt>0&&length<=Math.min(ride?12:6,dt*(ride?3.5:1.6))
}

// Conservar los giros pendientes si la respuesta llega antes de terminar el
// tramo. Cuando falta el comienzo de un lote, únicamente unir los extremos
// cercanos durante el tiempo que falta. Un hueco explícito significa que la
// persona no estaba en el exterior. No dibujar un trayecto a través de la casa.
function trajectory(m,person,raw){
 const {tick,previous,duration,frames,space,revision}=batch
 if(!duration||m.tick!==previous||!m.ready||person.indoors||
    person.uid!==m.person.uid||person.action==='En la huerta'||
    m.person.action==='En la huerta')return null
 const pos=m.root.position
 const here=[m.cursor??previous,m.baseX??pos.x,m.baseY??pos.y]
 // Una obra o un puesto que acaba de abrir obliga a comprobar de nuevo
 // los tramos pendientes. Los demás peatones pueden seguir caminando.
 const changed=space&&m.packet?.revision!==revision
 const origin=changed?space.point(...here):here
 if(!origin)return null
 const points=[origin]
 function append(p){
   if(!space){points.push(p);return true}
   const end=space.point(...p,points[points.length-1])
   return end&&space.append(points,end)
 }
 if(m.path)for(const p of m.path)if(p[0]>here[0]){
   if(!changed)points.push(p)
   else if(!append(p))return null
 }
 if(tick-points[0][0]>40||points.length>32)return null
 const riding=person.riding||m.person.riding
 let last=m.raw
 for(const [t,positions] of frames){
   const p=positions[person.uid]
   if(!p)return null
   if(t===tick)continue
   const next=[t,p[0],p[1]]
   if(!plausible(last,next,riding))return null
   if(!append(next))return null
   last=next
 }
 return plausible(last,raw,riding)&&append(raw)?points:null
}

export function trace(model,person,x,y){
 if(model.packet===batch&&model.person?.uid===person.uid&&model.ready===!person.indoors&&
    model.raw[1]===x&&model.raw[2]===y){
   model.person=person
   return
 }
 const raw=[batch.tick,x,y]
 const points=trajectory(model,person,raw)
 let target=points?points[points.length-1]:raw
 if(!points&&batch.space&&(!person.indoors||person.action==='En la huerta')){
   const same=model.ready&&model.person.uid===person.uid&&model.raw[1]===x&&model.raw[2]===y
   target=batch.space.point(...raw,same?[model.tick,model.endX,model.endY]:null)
 }
 const path=points?.some(p=>p[1]!==target[1]||p[2]!==target[2])?points:null
 model.raw=raw
 model.unplaced=!target
 model.packet=batch
 model.person=person
 model.ready=!person.indoors&&!!target
 model.endX=target?.[1]??x;model.endY=target?.[2]??y
 model.offset=Math.hypot(x-model.endX,y-model.endY)
 model.path=path
 model.segment=1
 model.tick=batch.tick
 model.cursor=path?path[0][0]:batch.tick
 if(!path){
   if(model.baseX!==model.endX||model.baseY!==model.endY||!batch.space){
     model.shiftX=model.shiftY=0
   }
   model.baseX=model.endX;model.baseY=model.endY
   model.root.position.set(model.endX,model.endY,.05)
 }
}

export function advance(model,now){
 const path=model.path
 if(!path)return false
 const {time,duration,tick}=model.packet
 const g=model.root
 const f=limit((now-time)/duration,0,1)
 const cursor=Math.max(model.cursor,path[0][0]+(tick-path[0][0])*f)
 while(model.segment<path.length-1&&path[model.segment][0]<cursor)model.segment++
 const a=path[model.segment-1],b=path[model.segment]
 const t=(cursor-a[0])/(b[0]-a[0])
 const dx=b[1]-a[1],dy=b[2]-a[2]
 const px=g.position.x,py=g.position.y
 model.cursor=cursor
 if(f===1){
   g.position.set(model.endX,model.endY,.05)
   model.path=null
 }else g.position.set(a[1]+dx*t,a[2]+dy*t,.05)
 model.baseX=g.position.x;model.baseY=g.position.y
 const distance=Math.hypot(g.position.x-px,g.position.y-py)
 if(distance<.00001)return false
 // La zancada sigue al suelo a velocidad de paseo. Al acelerar los días,
 // limitar la frecuencia evita el parpadeo de brazos y piernas.
 const dt=limit(now-(model.lastMove??now-200),0,200)
 const stride=distance/Math.max(.45,g.scale?.z||1)
 model.phase=(model.phase||0)+Math.min(stride*7.7,dt*.019)
 model.lastMove=now
 if(dx||dy){
   const turn=Math.atan2(dx,-dy)-g.rotation.z
   g.rotation.z+=Math.atan2(Math.sin(turn),Math.cos(turn))*(1-Math.exp(-dt/55))
 }
 return true
}

// Al seguir a alguien, despejar un óvalo en la escenografía que tapa su cuerpo.
// El material no se modifica fuera del seguimiento y el suelo conserva su profundidad.
export function sightline(scene){
 const range={value:0}
 for(const m of new Set(scene.children.filter(o=>o.userData.detail).map(o=>o.material))){
   m.onBeforeCompile=shader=>{
     shader.uniforms.personDepth=range
     shader.vertexShader='varying float sceneryHeight;\n'+shader.vertexShader.replace('#include <project_vertex>',`
       #include <project_vertex>
       #ifdef USE_INSTANCING
         sceneryHeight=(modelMatrix*instanceMatrix*vec4(transformed,1.0)).z;
       #else
         sceneryHeight=(modelMatrix*vec4(transformed,1.0)).z;
       #endif
     `)
     shader.fragmentShader='varying float sceneryHeight; uniform float personDepth;\n'+shader.fragmentShader.replace('#include <clipping_planes_fragment>',`
       #include <clipping_planes_fragment>
       if(sceneryHeight>.19 && personDepth>0.0 && vViewPosition.z < personDepth-.14){
         vec2 delta=vViewPosition.xy*personDepth/max(.01,vViewPosition.z);
         float ring=length(delta*vec2(1.28,.90));
         if(ring < .88 || (ring<1.10 && fract(sin(dot(floor(gl_FragCoord.xy),vec2(12.9898,78.233)))*43758.545)>((ring-.88)/.22)))discard;
       }
     `)
   }
 }
 return range
}
export function ground(x,y){
 if(Math.abs(x)<8.58&&Math.abs(y)<5.82){
   if(Math.abs(Math.abs(x)-5)<2.63&&Math.abs(Math.abs(y)-3.12)<1.57)return .197
   return .059
 }
 return .01
}
