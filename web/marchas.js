// Las posiciones del servidor se reproducen en el mismo intervalo para todo el grupo.
let start=0,period=0,tick=-1,frames=[]
export function sample(w){
 if(w.tick===tick){if(w.paused)period=0;return}
 const now=performance.now()
 frames=(w.steps||[]).filter(([i])=>i>tick)
 period=tick<0||w.paused||!frames.length||w.tick-tick>8?0:Math.min(1400,Math.max(180,now-start))
 start=now;tick=w.tick
}
export function trace(model,person,x,y){
 if(model.tick===tick)return
 const root=model.root,path=frames.map(([,pos])=>pos[person.uid])
 const from=[root.position.x,root.position.y]
 model.tick=tick;model.path=null;model.person=person
 if(period&&model.ready&&path.length&&path.every(Boolean)&&Math.hypot(path[0][0]-from[0],path[0][1]-from[1])<1.6)
    model.path=[from,...path]
 else root.position.set(x,y,.05)
 model.ready=!person.indoors
}
export function advance(model,now){
 const g=model.root,p=model.path
 if(!p||!period||now-start>=period){
   if(p)g.position.set(...p[p.length-1],.05)
   return false
 }
 const time=Math.max(0,now-start)/period*(p.length-1)
 const i=Math.floor(time),[x,y]=p[i],[u,v]=p[i+1],f=time-i
 g.position.set(x+(u-x)*f,y+(v-y)*f,.05)
 if(Math.hypot(u-x,v-y)<.013)return false
 g.rotation.z=Math.atan2(u-x,y-v)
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
