import * as T from 'three'
import {OrbitControls} from './vendor/OrbitControls.js'
const $=id=>document.getElementById(id)
const canvas=document.querySelector('canvas')
const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true})
renderer.setPixelRatio(Math.min(devicePixelRatio,2))
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFSoftShadowMap
const scene=new T.Scene(), camera=new T.PerspectiveCamera(38,1,.1,180)
camera.up.set(0,0,1)
const controls=new OrbitControls(camera,canvas)
controls.maxPolarAngle=1.47
controls.enablePan=false
let topView=false
function resize(){
  const w=canvas.clientWidth,h=canvas.clientHeight
  renderer.setSize(w,h,false)
  camera.aspect=w/h
  camera.updateProjectionMatrix()
  camera.position.set(...(topView?[0,-.001,1]:[.38,-.83,1.15]))
  camera.position.setLength(Math.max(topView?26:34,37/camera.aspect))
  controls.update()
}
window.onresize=resize
resize()
$('view').onclick=()=>{topView=!topView;resize();$('view').textContent=topView?'Perspectiva':'Vista superior'}
scene.add(new T.HemisphereLight(0xffffff,0xc4dbff,1.85))
const light=new T.DirectionalLight(0xffefda,2.25)
light.position.set(-6,-8,16)
light.castShadow=true
Object.assign(light.shadow.camera,{left:-14,right:14,top:14,bottom:-14})
light.shadow.mapSize.set(2048,2048)
light.shadow.bias=-.00025
scene.add(light)
const world=new T.Group()
scene.add(world)
function mesh(geometry,color,pos,parent=world){
  const m=new T.Mesh(geometry,new T.MeshStandardMaterial({color}))
  m.position.set(...pos)
  m.castShadow=m.receiveShadow=true
  parent.add(m)
  return m
}
const box=(dimensions,...args)=>mesh(new T.BoxGeometry(...dimensions),...args)
const colors=[0x00bfea,0xff5038]
let bots,boxes,lines,data,t=0,playing=true
function build(d){
  if(d.version!==1||!d.frames?.length||!d.layout)throw Error('Se requiere una repetición v1')
  world.traverse(o=>{o.geometry?.dispose();o.material?.dispose()})
  world.clear()
  data=d
  box([18.55,14.55,.55],0x46596e,[0,0,-.29])
  box([18,14,.06],0xc1cfd0,[0,0,-.03])
  const grid=new T.GridHelper(18,18,0x97aeb6,0x97aeb6)
  grid.rotation.x=Math.PI/2
  grid.scale.z=14/18
  grid.position.z=.006
  world.add(grid)
  d.layout.walls.forEach(([x,y,z,w,l,h],i)=>{
    box([w,l,h],i<4?0x63768a:0x43556b,[x,y,z])
    box([w,l,.035],0x8399ad,[x,y,z+h/2])
  })
  for(const [x,y,k] of d.layout.ramps){
    const shape=new T.Shape()
    shape.moveTo(-1.6,0);shape.lineTo(1.6,0);shape.lineTo(1.6,1.45)
    const ramp=mesh(new T.ExtrudeGeometry(shape,{depth:2,bevelEnabled:false}),0x7c96a7,[x,y+k,0])
    ramp.rotation.set(Math.PI/2,0,k<0?Math.PI:0,'ZXY')
    for(let i=-1;i<=1;i+=.5)box([.07,1.85,.04],0xd5e6e5,[x+i*k,y,(i+1.6)*1.45/3.2])
  }
  boxes=d.frames[0].b.map(()=>{
    const b=box([1.3,1.3,1.3],0xf8ac41,[0,0,0])
    for(const x of [-.4,.4])box([.1,1.32,1.32],0x98572e,[x,0,0],b)
    return b
  })
  bots=d.agents.map((a,i)=>{
    const color=colors[i>>1]
    const bot=mesh(new T.SphereGeometry(.38,32,24),color,[0,0,0])
    box([.18,.54,.23],0x112238,[.31,0,.07],bot)
    for(const y of [-.14,.14])box([.02,.07,.09],0xffffff,[.41,y,.08],bot)
    mesh(new T.TorusGeometry(.48,.035,8,40),color,[0,0,-.31],bot)
    mesh(new T.ConeGeometry(.14,.32,4),color,[.64,0,-.26],bot).rotation.z=-Math.PI/2
    return bot
  })
  lines=Array.from({length:8},()=>mesh(new T.CylinderGeometry(.028,.028,1),0xff4222,[0,0,0]))
  $('seed').textContent='Semilla '+d.seed
  $('time').max=d.frames.length-1
  seek(0,true)
}
function seek(value,auto=false){
  if(!data)return
  t=Math.max(0,Math.min(value,data.frames.length-1))
  playing=auto&&t<data.frames.length-1
  $('play').textContent=playing?'Pausa':t===data.frames.length-1?'Repetir':'Reproducir'
}
function draw(){
  const n=Math.floor(t),f=data.frames[n],g=data.frames[n+1]||f
  const mix=(a,b)=>a+(b-a)*(t-n)
  bots.forEach((b,i)=>{
    b.position.set(...f.p[i].map((x,j)=>mix(x,g.p[i][j])))
    b.rotation.z=mix(f.yaw[i],g.yaw[i])
  })
  boxes.forEach((b,i)=>{
    b.position.set(...f.b[i].map((x,j)=>mix(x,g.b[i][j])),.65)
    b.material.color.set(f.lock[i]?colors[Number(f.lock[i]<0)]:0xf8ac41)
  })
  lines.forEach(l=>l.visible=false)
  function link(i,a,b,color){
    const l=lines[i],v=b.clone().sub(a)
    l.visible=true;l.material.color.set(color)
    l.position.addVectors(a,b).multiplyScalar(.5)
    l.scale.y=v.length()
    l.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),v.normalize())
  }
  f.sight.forEach(([a,b],i)=>link(i,bots[a].position,bots[b].position,0xff4222))
  f.held.forEach((j,i)=>{if(j>=0)link(i+4,bots[i].position,boxes[j].position,0xffdd44)})
  $('phase').textContent=f.prep?'Preparación':f.sight.length?'Contacto visual':'Búsqueda'
  $('metric').textContent='Detección total · '+data.metrics.seen+' / '+data.metrics.rounds
  $('tick').textContent=n+' / '+$('time').max
  $('time').value=n
}
$('play').onclick=()=>seek(t===+$('time').max?0:t,!playing)
$('step').onclick=()=>seek(Math.floor(t)+1)
$('back').onclick=()=>seek(Math.floor(t)-1)
$('time').oninput=e=>seek(+e.target.value)
async function load(source){
  try{
    const response=await source
    if(response.ok===false)throw Error('Usa serve.py para generar episodios')
    build(JSON.parse(await response.text()))
  }catch(e){alert(e.message)}
}
$('file').onchange=e=>load(e.target.files[0])
$('next').onclick=()=>load(fetch('/episode/'+((data.seed+1)%100000000)))
load(fetch('./demo/5.json'))
let last=performance.now()
renderer.setAnimationLoop(now=>{
  if(data){
    if(playing)seek(t+Math.min(100,now-last)*$('speed').value/(1000*data.dt),true)
    draw()
  }
  last=now
  renderer.render(scene,camera)
})
