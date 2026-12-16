import * as T from 'three'
import {OrbitControls} from './vendor/OrbitControls.js'
const $=id=>document.getElementById(id)
const {zones,runs}=await (await fetch('campo.json')).json()
const canvas=document.querySelector('canvas')
const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true})
renderer.setPixelRatio(Math.min(2,devicePixelRatio))
const scene=new T.Scene(), camera=new T.PerspectiveCamera(38,1,.1,200)
camera.up.set(0,0,1)
const controls=new OrbitControls(camera,canvas)
controls.maxPolarAngle=1.42
controls.enablePan=false
function resize(){
 const w=canvas.clientWidth,h=canvas.clientHeight
 renderer.setSize(w,h,false)
 camera.aspect=w/h
 camera.position.set(-.65,-.6,1).setLength(Math.max(33,42/camera.aspect))
 camera.updateProjectionMatrix()
 controls.update()
}
window.onresize=resize
resize()
scene.add(new T.HemisphereLight(0xfffdeb,0xc5d3ee,1.65))
const sun=new T.DirectionalLight(0xffeac4,2.1)
sun.position.set(-10,-15,20)
scene.add(sun)
function mesh(geo,color,x,y,z,parent=scene){
 const m=new T.Mesh(geo,new T.MeshStandardMaterial({color}))
 m.position.set(x,y,z)
 parent.add(m)
 return m
}
const plots=zones.map(({polygon},i)=>{
 const pts=polygon.map(([x,y])=>new T.Vector2(x/100-10.8,y/100-10.8))
 const center=pts.reduce((a,p)=>a.add(p),new T.Vector2()).divideScalar(pts.length)
 const shape=new T.Shape(pts)
 const tile=mesh(new T.ExtrudeGeometry(shape,{depth:.45,bevelEnabled:false}),0x63864b,0,0,-.45)
 const line=new T.LineLoop(new T.BufferGeometry().setFromPoints(pts),new T.LineBasicMaterial({color:0x243c29}))
 line.position.z=.03
 scene.add(line)
 const flag=mesh(new T.OctahedronGeometry(.38),0xffcd30,center.x,center.y,1.4)
 // Solo decoración. Se recortan los surcos al polígono de cada zona.
 for(let x=-11;x<11;x+=.68)for(let y=-11;y<11;y+=.84){
   let inside=false
   pts.forEach((a,k)=>{
     const b=pts[(k+1)%pts.length]
     if((a.y>y)!=(b.y>y)&&x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x)inside=!inside
   })
   if(inside)mesh(new T.ConeGeometry(.18,.46,5),i%2?0x41682b:0x74943d,x,y,.23).rotation.x=Math.PI/2
 }
 return {tile,center,flag}
})
const colors=[0x28adff,0xc178ff]
const people=colors.map(color=>{
 const g=new T.Group()
 scene.add(g)
 mesh(new T.CylinderGeometry(.27,.4,.75,12),color,0,0,.55,g).rotation.x=Math.PI/2
 mesh(new T.SphereGeometry(.25),0xad6949,0,0,1,g)
 mesh(new T.CylinderGeometry(.53,.53,.08,24),0xffcf74,0,0,1.18,g).rotation.x=Math.PI/2
 mesh(new T.CylinderGeometry(.21,.32,.28,24),0xf1ac4a,0,0,1.33,g).rotation.x=Math.PI/2
 mesh(new T.TorusGeometry(.57,.08,8,32),color,0,0,.4,g)
 return g
})
const trails=colors.map(c=>{
 const l=new T.Line(new T.BufferGeometry(),new T.LineBasicMaterial({color:c}))
 scene.add(l)
 return l
})
let n=0,playing=true,last=0
function draw(){
 const pair=runs[Math.max(0,Math.min(99,Math.trunc(+$('seed').value)||0))]
 const r=pair[+$('mode').value], path=r.path.slice(0,n),f=path.at(-1)
 plots.forEach(({tile,flag},j)=>{
   const visit=path.find(s=>s.zone===j)
   tile.material.color.set(visit?(visit.hit?0xf3803a:0x8dcf72):j%2?0x688350:0x809754)
   flag.visible=!visit&&r.alerts[j]
 })
 people.forEach((p,i)=>{
   const track=[i?plots.length-1:0,...path.filter(s=>s.agent===i).map(s=>s.zone)]
   const points=track.map(j=>new T.Vector3(plots[j].center.x+(i ? .4 : -.4),plots[j].center.y,.51))
   p.position.copy(points.at(-1)).setZ(.1)
   trails[i].geometry.dispose()
   trails[i].geometry=new T.BufferGeometry().setFromPoints(points)
 })
 $('stats').textContent=(f?.found||0)+' / 3 focos · '+(f?.coverage||0)+' / 13 zonas · '+(f?.distance||0)+' m simulados'
 $('result').textContent=n===10?'Sin coordinación '+pair[0].found+' · Con coordinación '+pair[1].found:''
 $('step').textContent='Visita '+n+' / 10'
 $('time').value=n
 $('run').textContent=playing?'Pausa':n===10?'Repetir':'Continuar'
}
$('run').onclick=()=>{if(n===10)n=0;playing=!playing;last=performance.now();draw()}
$('time').oninput=e=>{n=+e.target.value;playing=false;draw()}
$('mode').onchange=draw
$('seed').onchange=()=>{$('seed').value=Math.max(0,Math.min(99,Math.trunc(+$('seed').value)));draw()}
draw()
renderer.setAnimationLoop(now=>{
 if(playing&&now-last>1350){last=now;n++;if(n===10)playing=false;draw()}
 renderer.render(scene,camera)
})
