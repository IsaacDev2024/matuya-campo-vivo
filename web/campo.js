import * as T from 'three'
import {OrbitControls} from './vendor/OrbitControls.js'
import {sow,random,inside} from './plantas.js'
const $=id=>document.getElementById(id)
const canvas=document.querySelector('canvas'),scene=new T.Scene()
const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true})
renderer.setPixelRatio(Math.min(1.6,devicePixelRatio))
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFSoftShadowMap
renderer.shadowMap.autoUpdate=false
const camera=new T.PerspectiveCamera(36,1,.1,180)
camera.up.set(0,0,1)
const controls=new OrbitControls(camera,canvas)
controls.minDistance=3;controls.maxDistance=54;controls.maxPolarAngle=1.39
const vec=(...v)=>new T.Vector3(...v)
function look(x,y,d){
 controls.target.set(x,y,.1)
 camera.position.set(.1,-.84,1).setLength(d).add(controls.target)
 controls.update()
}
function overview(){look(0,-1.6,Math.max(24,40/camera.aspect,canvas.clientHeight<410?34:0))}
function resize(){
 const w=canvas.clientWidth,h=canvas.clientHeight
 renderer.setSize(w,h,false)
 camera.aspect=w/h;camera.updateProjectionMatrix();overview()
}
new ResizeObserver(resize).observe(canvas)
resize()
const hemi=new T.HemisphereLight(0xfff9e5,0xdbdfbd,1.65);scene.add(hemi)
const sun=new T.DirectionalLight(0xffe3b4,2.13)
sun.position.set(-9,-6,13)
sun.castShadow=true
Object.assign(sun.shadow.camera,{left:-14,right:14,bottom:-14,top:14,near:1,far:36})
sun.shadow.mapSize.set(2048,2048)
sun.shadow.normalBias=.014;sun.shadow.bias=-.0002
scene.add(sun)
function mesh(geo,color,parent=scene,x=0,y=0,z=0){
 const o=new T.Mesh(geo,new T.MeshStandardMaterial({color,flatShading:true}))
 o.position.set(x,y,z);o.castShadow=o.receiveShadow=true
 parent.add(o);return o
}
const cube=(p,c,x,y,z,w,d,h)=>mesh(new T.BoxGeometry(w,d,h),c,p,x,y,z)
function cyl(p,c,x,y,z,a,b,h){
 const o=mesh(new T.CylinderGeometry(a,b,h,12),c,p,x,y,z)
 o.rotation.x=Math.PI/2;return o
}
function ball(p,c,x,y,z,r){return mesh(new T.IcosahedronGeometry(r,1),c,p,x,y,z)}
const {zones}=await (await fetch('matuya.json')).json()
const plots=zones.map(({polygon},i)=>{
 const pts=polygon.map(([x,y])=>new T.Vector2((x-y)/141.42,(x+y-2160)/141.42))
 const center=new T.Box2().setFromPoints(pts).getCenter(new T.Vector2())
 const ground=mesh(new T.ExtrudeGeometry(new T.Shape(pts),{depth:.52,bevelEnabled:false}),0xb37547,scene,0,0,-.54)
 ground.userData.plot=i
 const soil=mesh(new T.ShapeGeometry(new T.Shape(pts)),0x946137)
 soil.scale.set(.93,.9,1);soil.position.set(center.x*.07,center.y*.1,0)
 soil.userData.plot=i
 const rim=new T.LineLoop(new T.BufferGeometry().setFromPoints(pts),new T.LineBasicMaterial({color:0xf8d79a}))
 rim.position.z=.024;scene.add(rim)
 const flag=new T.Group();scene.add(flag)
 cyl(flag,0x744c2c,0,0,.88,.024,.024,1.76)
 cube(flag,0xff501f,.29,0,1.59,.58,.055,.38)
 cube(flag,0xfff5cc,.29,-.031,1.63,.048,.01,.17)
 cube(flag,0xfff5cc,.29,-.031,1.49,.048,.01,.04)
 return {pts,ground,soil,rim,flag}
})
// Líneas de siembra y pequeños terrones sobre la tierra.
const rand=random(43), rows=[],clods=[]
plots.forEach(({pts})=>{
 const box=new T.Box2().setFromPoints(pts)
 for(let x=box.min.x+.25;x<box.max.x;x+=.52){
   for(let y=box.min.y;y<box.max.y;y+=.1){
     if(inside(x,y,pts,.22))rows.push(x,y,.008,x,y+.099,.008)
   }
 }
 for(let i=0;i<130;i++){
   const x=box.min.x+rand()*(box.max.x-box.min.x),y=box.min.y+rand()*(box.max.y-box.min.y)
   if(inside(x,y,pts,.05))clods.push([x,y])
 }
})
const furrows=new T.BufferGeometry()
furrows.setAttribute('position',new T.Float32BufferAttribute(rows,3))
scene.add(new T.LineSegments(furrows,new T.LineBasicMaterial({color:0x70462a,transparent:true,opacity:.57})))
const earth=new T.InstancedMesh(new T.DodecahedronGeometry(.042),new T.MeshStandardMaterial(),clods.length)
clods.forEach(([x,y],i)=>{
 const m=new T.Matrix4().makeScale(1,rand()*1.6,.39)
 earth.setMatrixAt(i,m.setPosition(x,y,.005))
 earth.setColorAt(i,new T.Color(rand()>.45?0xa97948:0x674126))
})
scene.add(earth)
function tree(x,y,s){
 const g=new T.Group();scene.add(g);g.position.set(x,y,0);g.scale.setScalar(s)
 cyl(g,0x744527,0,0,.58,.075,.15,1.3)
 for(let j=0;j<9;j++){
   const a=j*2.4
   ball(g,[0x538330,0x396b38,0x729833,0x8aad40][j%4],.4*Math.cos(a),.4*Math.sin(a),1.1+j*.087,.43+rand()*.18)
 }
}
for(const [x,y,s] of [[-9.3,4.8,1.15],[-9.5,3.6,.73],[-9.9,-2.9,.8],[9.4,4.45,1.2],[8.4,4.7,.84],[9.55,.5,.74],[8.9,-5.1,.8],[-3.6,5.4,.85]])tree(x,y,s)
const windows=[]
function cottage(x,y){
 const g=new T.Group();scene.add(g);g.position.set(x,y,.01)
 cube(g,0xfbe3ad,0,0,.4,1.8,1.04,.8)
 for(const k of [-1,1]){
   cube(g,0xb34e29,0,k*.36,.97,2.12,.88,.1).rotation.x=-k*.5
   windows.push(cube(g,0x28685b,k*.57,-.53,.43,.32,.04,.32))
 }
 cube(g,0x643821,0,-.54,.31,.31,.04,.62)
}
cottage(-7.62,5.03)
const porch=new T.PointLight(0xffb853,0,5)
porch.position.set(-7.62,4.05,1.39);scene.add(porch)
const C=hex=>new T.Color(hex)
const change=(v,a,b)=>T.MathUtils.smoothstep(v,a,b)
const sky=$('sky')
function lighting(hour){
 const day=change(hour,5,7)*(1-change(hour,17,19))
 const dusk=4*day*(1-day)
 const angle=(hour-6)*Math.PI/12
 sun.position.set(-15*Math.cos(angle),-5,Math.max(3,17*Math.sin(angle)))
 sun.color.copy(C(0x92b8ff)).lerp(C(0xfff0ce),day).lerp(C(0xff974c),dusk)
 sun.intensity=.26+1.87*day+.8*dusk
 hemi.color.copy(C(0x83a7ff)).lerp(C(0xfff9e5),day)
 hemi.groundColor.copy(C(0x526289)).lerp(C(0xdbdfbd),day)
 hemi.intensity=.76+.89*day
 const inner=C(0x253f64).lerp(C(0xd2dbac),day).lerp(C(0xffbb7c),dusk)
 const outer=C(0x07142b).lerp(C(0x8bad8a),day).lerp(C(0x956479),dusk)
 sky.parentElement.style.background='radial-gradient(ellipse at 48% 46%,#'+inner.getHexString()+',#'+outer.getHexString()+')'
 sky.style.opacity=1-day
 const lit=change(hour,17.8,19)*(1-change(hour,20.8,21.1))+change(hour,5,5.25)*(1-change(hour,6,6.5))
 porch.intensity=lit*6
 windows.forEach(o=>{o.material.emissive.set(0xffaf42);o.material.emissiveIntensity=lit*2})
 renderer.shadowMap.needsUpdate=true
}
const pad=v=>String(v).padStart(2,'0')
const hm=t=>pad(Math.floor(t/60))+':'+pad(t%60)
const phase=t=>t<300?'Noche':t<420?'Amanecer':t<720?'Mañana':t<1020?'Tarde':t<1140?'Atardecer':'Noche'
const palette=['#0c87b3','#cb4162','#663fb4','#e58113','#105848','#b73098','#373e9d','#89391b']
const tint=id=>palette[(id-1)%palette.length]
const agents=new Map()
function farmer(id){
 const root=new T.Group(),body=new T.Group(),legs=[],arms=[]
 root.add(body);scene.add(root)
 const color=tint(id)
 cyl(body,color,0,0,.56,.19,.165,.39)
 ball(body,0x995536,0,-.025,.87,.164)
 for(const k of [-1,1]){
   const leg=new T.Group(),arm=new T.Group()
   leg.position.set(k*.087,0,.39);root.add(leg);legs.push(leg)
   cyl(leg,0x31475c,0,0,-.16,.073,.061,.32)
   cube(leg,0x432917,0,-.044,-.32,.13,.205,.13)
   arm.position.set(k*.206,0,.69);body.add(arm);arms.push(arm)
   cyl(arm,color,0,0,-.095,.071,.067,.19)
   cyl(arm,0x995536,0,0,-.25,.056,.046,.16)
   ball(body,0x241806,k*.067,-.165,.872,.018)
 }
 cyl(body,0xf4bc57,0,0,.98,.348,.36,.045)
 cyl(body,0xffd478,0,0,1.061,.133,.195,.15)
 cyl(body,0x854022,0,0,1.024,.19,.2,.04)
 const tag=document.createElement('span');tag.className='tag'
 tag.style.setProperty('--c',color);tag.textContent='C'+id;$('labels').append(tag)
 const card=document.createElement('div');card.className='agent'
 card.style.setProperty('--c',color)
 card.innerHTML='<button><b></b><br><small></small></button><button title="Retirar campesino" aria-label="Retirar C'+id+'">×</button>'
 card.firstChild.onclick=()=>look(root.position.x,root.position.y,6)
 card.lastChild.onclick=()=>edit({op:'remove',id})
 $('people').append(card)
 const a={root,body,legs,arms,tag,card}
 agents.set(id,a);return a
}
let state,selected=4,previous=''
const names={yam:'Ñame',rice:'Arroz',banana:'Plátano',corn:'Maíz',beans:'Fríjol',empty:'Sin cultivo'}
function show(){
 const w=state
 const overviewMode=w.speed>=144&&!w.paused
 const breaks=w.farmers.filter(f=>f.reason==='Pausa de mediodía')
 const lunch=breaks.length>0 && breaks.length===w.farmers.length
 const period=lunch?'Pausa hasta las 14:00':phase(w.minute)
 $('clock').textContent='Día '+w.day+' · '+hm(w.minute)+' · '+(overviewMode?'Luz fija':period)
 $('summary').textContent=w.inspections+' alertas revisadas · '+w.harvests+' cosechas'
 $('status').textContent=w.error?'⚠ BESA desconectado':w.paused?'Ⅱ En pausa':'● En vivo · BESA'
 $('pause').textContent=w.paused?'Continuar':'Pausar'
 if(!sliding)displayRate(w.speed)
 const current=w.plots[selected]
 $('weather').textContent='Lluvia '+w.weather.rain+' mm · ET '+w.weather.et+' mm · '+Math.round(w.yieldKg).toLocaleString('es-CO')+' kg cosechados'
 const home=w.farmers.filter(f=>f.indoors)
 $('home').hidden=overviewMode||!home.length
 $('home').textContent=home.filter(f=>f.action==='Durmiendo').length===home.length?'☾ '+home.length+' durmiendo hasta las 05:00':'⌂ '+home.length+' en casa'
 if(lastTick!==(overviewMode?-2:w.tick)){
   lastTick=overviewMode?-2:w.tick
   lighting(overviewMode?11:w.minute/60)
 }
 $('title').textContent='Parcela '+(selected+1)
 $('details').textContent=names[current.crop]+(current.crop==='empty'?'':' · '+current.stage+' · Día '+current.age+'/'+current.cycle+' · Agua '+Math.round(current.water)+'% · Fertilidad '+Math.round(current.fertility)+'% · Biomasa '+current.biomass.toFixed(1)+' kg'+(current.urgent?' · Alerta urgente':current.alert?' · Alerta':''))
 $('alert').textContent=current.alert?'Quitar alerta':'Crear alerta'
 $('alert').dataset.op=current.alert?'clear':'alert'
 document.querySelectorAll('[data-op]').forEach(b=>{
   const op=b.dataset.op
   b.classList.toggle('active',op===current.crop)
   b.disabled=op===current.crop||(current.crop==='empty'&&['dry','alert','clear','urgent'].includes(op))||(op==='add'&&w.farmers.length>=8)
 })
 plots.forEach((p,i)=>{
   const z=w.plots[i]
   if(p.kind!==z.crop){
     if(p.field){scene.remove(p.field);p.field.dispose();p.field.material.dispose();p.field=null}
     if(z.crop!=='empty'){p.field=sow(z.crop,p.pts,i);scene.add(p.field)}
     p.kind=z.crop
     renderer.shadowMap.needsUpdate=true
   }
   if(p.field){
     p.field.scale.z=.1+.9*z.growth/100
     p.field.material.color.set(z.dry?0xffbc6a:0xffffff)
   }
   p.soil.material.color.set(z.dry?0xd9a160:0x90572f)
   p.ground.material.color.set(i===selected?0xffde60:0xdcb478)
   p.rim.material.color.set(i===selected?0xfff380:0xc59a69)
   p.flag.position.set(z.x+.44,z.y,0);p.flag.visible=z.alert
 })
 for(const [id,a] of agents)if(!w.farmers.some(f=>f.id===id)){
   a.root.traverse(o=>{o.geometry?.dispose();o.material?.dispose()})
   scene.remove(a.root);a.card.remove();a.tag.remove();agents.delete(id)
 }
 w.farmers.forEach(f=>{
   const a=agents.get(f.id)||farmer(f.id)
   if(!a.target)a.root.position.set(f.x,f.y,.05)
   a.target=vec(f.x,f.y,.05)
   a.root.visible=!f.indoors&&(w.paused||w.speed<=2)
   a.inside=overviewMode||f.indoors
   a.resting=f.reason==='Pausa de mediodía'
   a.eating=f.action==='Almorzando'
   const label=a.resting?f.action+' · hasta las 14:00':f.action==='En espera'?'En espera':f.action==='Recuperándose'?'Recuperando energía':''
   a.tag.textContent='C'+f.id+(label?' · '+label:f.reason==='Alerta urgente'?' !':'')
   a.tag.style.whiteSpace='nowrap'
   if(w.speed>2)a.root.position.copy(a.target)
   a.working=f.progress>0
   a.card.querySelector('b').textContent='C'+f.id+' · '+(f.action||'Iniciando')+(f.focus>=0?' P'+(f.focus+1):'')
   a.card.querySelector('small').textContent=(f.reason||'Pendiente')+' · '+(f.visits||0)+' visitas · Energía '+Math.round(f.energy??90)+'% · Hambre '+Math.round(f.hunger??12)+'%'
   if(overviewMode){
     a.card.querySelector('b').textContent='C'+f.id+' · '+(f.visits||0)+' visitas'
     a.card.querySelector('small').textContent=(f.knowledge||0)+' parcelas conocidas'
   }
   a.card.firstChild.title='Fatiga '+Math.round(f.fatigue??10)+'% · Motivación '+Math.round(f.motivation??85)+'% · Riesgo '+(f.risk??0)+'% · Parcelas conocidas '+(f.knowledge??0)
 })
 if(overviewMode){
   const summary=Object.entries(w.yieldByCrop).map(([kind,kg])=>names[kind]+' '+Math.round(kg).toLocaleString('es-CO')+' kg').join(' · ')
   $('log').textContent=summary||'Simulación acelerada. Pausa para ver las últimas acciones.'
   previous=''
   return
 }
 const logs=JSON.stringify(w.log)
 if(previous!==logs){
   $('log').replaceChildren(...w.log.slice(0,6).map(e=>{
     const d=document.createElement('div');d.textContent=(e.day?'D'+e.day+' '+hm(e.minute):'Paso '+e.tick)+' · '+e.text;return d
   }))
   previous=logs
 }
}
let queue=Promise.resolve(),notice,lastTick=-1,sliding=false,dragCount=0
const rates=Array.from($('speed').options,o=>Number(o.value)).filter(Number.isFinite)
function displayRate(rate){
 const seconds=1440/rate
 const label=seconds>=60?Number((seconds/60).toFixed(2))+' min':Number(seconds.toFixed(2))+' s'
 const nearest=rates.reduce((a,b)=>Math.abs(a-rate)<Math.abs(b-rate)?a:b)
 $('duration').value=rates.indexOf(nearest)
 $('duration').setAttribute('aria-valuetext',label+' por día')
 $('rate').textContent=label+' por día'
 $('equiv').textContent=rate===1440?'7 s = 1 semana':rate>=48?'1 s = '+Number((rate/60).toFixed(2))+' h simuladas':'1 s = '+Number(rate.toFixed(2))+' min simulados'
 $('speed').value=rates.includes(rate)?String(rate):'custom'
}
function request(command){
 queue=queue.then(async()=>{
   const r=await fetch('/live',command?{method:'POST',headers:{'X-Campo':'1','Content-Type':'application/json'},body:JSON.stringify(command)}:{})
   const w=await r.json()
   if(!r.ok)throw Error(w.error)
   state=w;show()
 }).catch(e=>{
   $('message').hidden=false;$('message').textContent=e.message
   clearTimeout(notice);notice=setTimeout(()=>$('message').hidden=true,3000)
   if(!command)$('status').textContent='Sin conexión'
 })
 return queue
}
const edit=c=>request(c)
async function poll(){await request();setTimeout(poll,160)}
poll()
$('pause').onclick=()=>state&&edit({op:'pause',value:!state.paused})
$('speed').onchange=e=>edit({op:'speed',value:+e.target.value})
$('duration').oninput=e=>{
 const rate=rates[Number(e.target.value)]
 sliding=true;displayRate(rate)
 const token=++dragCount
 edit({op:'speed',value:rate}).then(()=>{if(token===dragCount)sliding=false})
}
$('until').onchange=async e=>{
 if(!e.target.value)return
 const value=Number(e.target.value)
 e.target.disabled=true
 await edit({op:'until',value})
 e.target.value='';e.target.disabled=false
}
$('map').onclick=overview
$('zoom').onclick=()=>{const z=state.plots[selected];look(z.x,z.y,8)}
document.querySelectorAll('[data-op]').forEach(b=>b.onclick=()=>edit({op:b.dataset.op,plot:selected}))
let start
canvas.addEventListener('pointerdown',e=>start=[e.clientX,e.clientY])
canvas.addEventListener('pointerup',e=>{
 if(!state||!start||Math.hypot(e.clientX-start[0],e.clientY-start[1])>5)return
 const box=canvas.getBoundingClientRect(),ray=new T.Raycaster()
 ray.setFromCamera({x:(e.clientX-box.left)*2/box.width-1,y:1-(e.clientY-box.top)*2/box.height},camera)
 const hit=ray.intersectObjects(plots.map(p=>p.ground))[0]
 if(hit){selected=hit.object.userData.plot;show()}
})
let last=0,shadow=0
renderer.setAnimationLoop(now=>{
 const dt=Math.min(100,now-last);last=now
 const home=vec(-7.62,5.03,1.6).project(camera)
 $('home').style.left=(1+home.x)*50+'%';$('home').style.top=(1-home.y)*50+'%'
 if(now-shadow>350){renderer.shadowMap.needsUpdate=true;shadow=now}
 for(const a of agents.values()){
   const delta=a.target.clone().sub(a.root.position)
   const moving=delta.length()>.025&&!state.paused
   if(moving)a.root.rotation.z=Math.atan2(delta.x,-delta.y)
   a.root.position.lerp(a.target,state.paused?1:Math.min(1,dt*.00076*state.speed/Math.max(.001,delta.length())))
   const swing=moving?Math.sin(now*.014)*.56:0
   const seated=a.resting&&!moving
   const breath=state.paused?0:Math.sin(now*.003+a.root.position.x)
   a.legs[0].rotation.x=seated?-1.36:swing;a.legs[1].rotation.x=seated?-1.36:-swing
   a.root.position.z=.05
   a.body.position.z=seated?-.23:0
   for(const leg of a.legs)leg.position.z=seated?.16:.39
   a.arms[0].rotation.x=-swing;a.arms[1].rotation.x=swing
   a.body.rotation.x=a.working?.42+(state.paused?0:Math.sin(now*.01)*.12):0
   if(seated){
     a.body.rotation.x=.12+.04*breath
     a.arms[0].rotation.x=a.eating?-1.75-.55*breath:-.55
     a.arms[1].rotation.x=-.65
   }
   const pos=a.root.position.clone().add(vec(0,0,seated?1.2:1.5)).project(camera)
   a.tag.hidden=a.inside||pos.z>1||pos.z< -1
   a.tag.style.left=(1+pos.x)*50+'%';a.tag.style.top=(1-pos.y)*50+'%'
 }
 renderer.render(scene,camera)
})
