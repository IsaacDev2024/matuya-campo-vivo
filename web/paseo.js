import * as T from 'three'
import {OrbitControls} from './vendor/OrbitControls.js'
import {territory} from './territory.js'
import {character} from './personajes.js'
import {sightline,ground} from './marchas.js'
const $=id=>document.getElementById(id),canvas=document.querySelector('canvas')
const data=await (await fetch('paseo.json')).json()
const renderer=new T.WebGLRenderer({canvas,antialias:true})
renderer.setPixelRatio(Math.min(devicePixelRatio,1.7))
const scene=new T.Scene(),camera=new T.PerspectiveCamera(46,1,.04,220)
scene.background=new T.Color(0xb6deeb)
scene.fog=new T.FogExp2(0xf0e2bf,.036)
camera.up.set(0,0,1)
const controls=new OrbitControls(camera,canvas)
Object.assign(controls,{enablePan:false,minDistance:1.25,maxDistance:20,maxPolarAngle:1.48})
const grid=territory(scene,data),depth=sightline(scene)
const sun=new T.DirectionalLight(0xffeed0,2.02)
sun.position.set(-10,-6,12)
scene.add(sun,new T.HemisphereLight(0xfffcef,0xe1c598,1.75))
function resize(){
 const w=canvas.clientWidth,h=canvas.clientHeight
 renderer.setSize(w,h,false)
 camera.aspect=w/Math.max(h,1);camera.updateProjectionMatrix()
}
new ResizeObserver(resize).observe(canvas);resize()
// Fragmentos de la misma corrida. Cada botón inicia la ventana del participante.
const scenes=[['Niño','R67',61,74,-1],['Niña','R8',3,22,.85],['Madre','C14',27,49,1],['Abuela','R14',42,62,-.7],['Abuelo','C273',53,74,.8],['Padre','C286',55,71,1]]
const models=new Map(),slider=document.querySelector('input'),buttons=[]
let index,uid,lo,hi,t,paused=false,last=0
const v=(...xyz)=>new T.Vector3(...xyz)
function select(i){
 index=i
 const [name,key,from,to,side]=scenes[i]
 uid=key;lo=t=from;hi=to
 const p=data.people[key],[x,y]=data.frames[t][uid]
 const small=p.age<12
 $('who').textContent=name+' · '+p.age+' años · '+uid
 controls.target.set(x,y,small?.39:.55)
 camera.position.copy(controls.target).add(v(side,-1,.55).setLength(small?1.94:2.65))
 controls.update()
 slider.min=lo;slider.max=hi;slider.value=t
 buttons.forEach((button,j)=>button.setAttribute('aria-pressed',i===j))
}
scenes.forEach(([name],i)=>{
 const b=document.createElement('button');b.textContent=name;b.onclick=()=>select(i)
 document.querySelector('nav').append(b);buttons.push(b)
})
function pause(value){paused=value;$('play').textContent=paused?'Reproducir':'Pausar'}
$('play').onclick=()=>pause(!paused)
$('repeat').onclick=()=>{t=lo;pause(false)}
slider.oninput=()=>{pause(true);t=+slider.value}
select(0)
renderer.setAnimationLoop(now=>{
 if(last&&!paused)t+=Math.min(120,now-last)*.0024
 last=now
 if(t>hi)select((index+1)%scenes.length)
 slider.value=t
 const i=Math.floor(t),from=data.frames[i],to=data.frames[i+1],fraction=t-i
 const [cx,cy]=from[uid]
 for(const [id,m] of models)m.root.visible=false
 for(const id in from){
   const [x,y]=from[id]
   if(Math.hypot(cx-x,cy-y)>15)continue
   const [u,w,gait]=to[id]||from[id]
   let m=models.get(id)
   if(!m){m=character(data.people[id],true);models.set(id,m);scene.add(m.root)}
   m.root.visible=true
   const p=m.root.position
   p.set(x+(u-x)*fraction,y+(w-y)*fraction,0);p.z=ground(p.x,p.y)
   const moving=x!==u||y!==w
   if(moving)m.root.rotation.z=Math.atan2(u-x,y-w)
   m.animate(t*415,moving,gait==='Corriendo')
   if(id===uid){
     const delta=p.clone().add(v(0,0,.49*m.root.scale.z)).sub(controls.target)
     camera.position.add(delta);controls.target.add(delta)
     $('activity').textContent=gait||(moving?'Caminando':'En pausa')
   }
 }
 const minute=data.minute+i
 $('minute').textContent='Día '+data.day+' · '+Math.floor(minute/60)+':'+String(minute%60).padStart(2,'0')
 controls.update()
 depth.value=camera.position.distanceTo(controls.target)
 for(const o of grid.closeups)o.visible=o.boundingSphere.center.distanceTo(camera.position)<22
 renderer.render(scene,camera)
})
