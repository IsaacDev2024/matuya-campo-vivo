import {visit} from './visita.js?v=32b'
import {nightScene} from './noche.js'
import {mount} from './movilidad.js'
import {freight} from './carga.js'
import {publicWorks} from './obras.js'
import {sanitation} from './aseo.js'
import {sample,trace,advance,sightline,ground} from './marchas.js'
import {interaction} from './caminata.js'
import {character,signature} from './personajes.js'
import {portraits} from './retratos.js'
import {places} from './territory.js'
import {householdModels} from './household-models.js'
import {laboratory} from './laboratory.js'
import {titles,buildFence} from './estates.js'
import {marketPanel} from './trading.js'
import {lifePanel} from './vida.js'
import {vereda} from './vereda.js'
import {households} from './families.js'
import {territory} from './territory.js'
import {explore} from './explore.js'
import {initSociety,renderSociety,borders} from './society.js'
import * as T from 'three'
import {OrbitControls} from './vendor/OrbitControls.js'
import {sow,random,inside} from './plantas.js'
const $=id=>document.getElementById(id)
const canvas=$('worldCanvas'),scene=new T.Scene()
const drawWaste=sanitation(scene),drawWorks=publicWorks(scene)
const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true})
renderer.setPixelRatio(Math.min(1.6,devicePixelRatio))
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFSoftShadowMap
renderer.shadowMap.autoUpdate=false
let camera=new T.OrthographicCamera(-20,20,16,-16,.1,650)
camera.up.set(0,0,1)
const controls=new OrbitControls(camera,canvas)
controls.maxPolarAngle=1.18
controls.minPolarAngle=.05
controls.screenSpacePanning=false
controls.enablePan=true
controls.mouseButtons={LEFT:T.MOUSE.PAN,MIDDLE:T.MOUSE.DOLLY,RIGHT:T.MOUSE.ROTATE}
const vec=(...v)=>new T.Vector3(...v)

const hemi=new T.HemisphereLight(0xfff9e5,0xdbdfbd,1.65);scene.add(hemi)
const sun=new T.DirectionalLight(0xffe3b4,2.13)
sun.position.set(-9,-6,13)
sun.castShadow=true
Object.assign(sun.shadow.camera,{left:-30,right:30,bottom:-30,top:30,near:.25,far:140})
sun.shadow.mapSize.set(2048,2048)
sun.shadow.normalBias=.014;sun.shadow.bias=-.0002
scene.add(sun,sun.target)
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
const cut=new URLSearchParams(location.search).get('tick')
const startResponse=await fetch(cut?'frozen?tick='+encodeURIComponent(cut):'live')
if(!startResponse.ok){
 document.body.innerHTML='<p>El corte solicitado no está disponible. <a href="generaciones.html">Volver al archivo</a></p>'
 throw Error('Corte no disponible')
}
const boot=await startResponse.json()
if(boot.lab){
 const link=document.createElement('a')
 link.href='generaciones.html'+(cut?'?tick='+boot.tick:'')
 link.textContent=cut?'Archivo ↗':'Generaciones'
 link.style.display='inline-block'
 $('observerLink').before(link)
}
if(cut){
 $('observerLink').href='campo.html'
 $('observerLink').textContent='Volver al vivo'
 for(const id of ['timebar','pause','speed'])$(id).style.display='none'
}
const grid=territory(scene,boot)
const drawNight=nightScene(scene,grid.panes,$('destinations'),look)
const trucks=freight(scene,grid.physics)
const focusDepth=sightline(scene)
// Enfoque en coordenadas de cámara, con el suelo continuo como referencia.
const cuts=Array.from({length:4},()=>new T.Plane())
renderer.localClippingEnabled=true
const scenery=scene.children.filter(o=>o.userData.detail)
let lastFocus=false
function clipScenery(isolated){
 if(isolated!==lastFocus){
   for(const o of scenery){
     o.material.clippingPlanes=isolated?cuts:null
     o.material.clipShadows=isolated
     o.material.needsUpdate=true
   }
   lastFocus=isolated
 }
 if(!isolated)return
 for(let i=0;i<4;i++){
   const sign=i%2?1:-1
   if(camera.isPerspectiveCamera){
     const axis=i<2?'x':'y'
     const normal=vec(0,0,-.76*Math.tan(camera.fov*Math.PI/360)*(i<2?camera.aspect:1))
     normal[axis]=sign
     cuts[i].setFromNormalAndCoplanarPoint(normal.normalize().applyQuaternion(camera.quaternion),camera.position)
     continue
   }
   cuts[i].normal.setFromMatrixColumn(camera.matrixWorld,i>>1).multiplyScalar(sign)
   cuts[i].constant=.76*(i<2?camera.right:camera.top)/camera.zoom-cuts[i].normal.dot(controls.target)
 }
}
if(boot.town)zones.length=0
for(const z of boot.plots.slice(zones.length)){
 zones.push({region:[[ -2,-1.85],[1.85,-1.85],[2,1.85],[-1.9,1.85]].map(([dx,dy])=>new T.Vector2(z.x+dx,z.y+dy))})
}
const plots=zones.map(({polygon,region},i)=>{
 const pts=region||polygon.map(([x,y])=>new T.Vector2((x-y)/141.42,(x+y-2160)/141.42))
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
 return {pts,ground,soil,rim,flag,center,district:boot.plots[i].district||0}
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
const beds=new T.LineSegments(furrows,new T.LineBasicMaterial({color:0x70462a,transparent:true,opacity:.57}))
scene.add(beds)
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
if(!boot.town)for(const [x,y,s] of [[-9.3,4.8,1.15],[-9.5,3.6,.73],[-9.9,-2.9,.8],[9.4,4.45,1.2],[8.4,4.7,.84],[9.55,.5,.74],[8.9,-5.1,.8],[-3.6,5.4,.85]])tree(x,y,s)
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
if(!boot.town)cottage(-7.62,5.03)
const porch=new T.PointLight(0xffb853,0,5)
porch.position.set(-7.62,4.05,1.39);if(!boot.town)scene.add(porch)
const C=hex=>new T.Color(hex)
const change=(v,a,b)=>T.MathUtils.smoothstep(v,a,b)
const sky=$('sky')
function lighting(hour){
 const day=change(hour,5,7)*(1-change(hour,17,19))
 const dusk=4*day*(1-day)
 const angle=(hour-6)*Math.PI/12
 sun.position.set(-15*Math.cos(angle),-5,Math.max(3,17*Math.sin(angle))).setLength(65).add(sun.target.position)
 sun.color.copy(C(0x92b8ff)).lerp(C(0xfff0ce),day).lerp(C(0xff974c),dusk)
 sun.intensity=.26+1.87*day+.8*dusk
 hemi.color.copy(C(0x83a7ff)).lerp(C(0xfff9e5),day)
 hemi.groundColor.copy(C(0x526289)).lerp(C(0xdbdfbd),day)
 hemi.intensity=1.15+.5*day
 grid.lamps.forEach(l=>l.intensity=(1-day)*7)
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
const residents=householdModels(scene)
const agents=new Map()
function farmer(f){
 const id=f.id,color=tint(id)
 const model=character({...f,uid:f.uid||'C'+id},true)
 const {root}=model
 scene.add(root)
 const tag=document.createElement('span');tag.className='tag'
 tag.style.setProperty('--c',color);tag.textContent='C'+id;$('labels').append(tag)
 const card=document.createElement('div');card.className='agent'
 card.style.setProperty('--c',color)
 card.innerHTML='<button><b></b><br><small></small></button><button title="Retirar campesino" aria-label="Retirar C'+id+'">×</button>'
 card.firstChild.onclick=()=>look(root.position.x,root.position.y,6)
 card.lastChild.onclick=()=>edit({op:'remove',id})
 if(boot.lab)card.lastChild.insertAdjacentHTML('beforebegin','<a style="font-size:12px;color:#086548" href="vida-red.html?id='+id+(cut?'&day='+boot.day+'&minute='+boot.minute:'')+'">Vida ↗</a>')
 $('people').append(card)
 const a={...model,tag,card}
 agents.set(id,a);return a
}
let state,selected=4,previous=''
const names={yam:'Ñame',rice:'Arroz',banana:'Plátano',corn:'Maíz',beans:'Fríjol',empty:'Sin cultivo'}
function job(f){
 return f.titles?f.titles+' en propiedad':f.employer?'Jornal con C'+f.employer:'Sin tierra · comunal'
}
function registry(w){
 $('deed').hidden=$('landPanel').hidden=!w.land
 if(!w.land)return
 const ids=w.farmers.map(f=>f.id).join(',')
 const owner=$('owner')
 if(owner.dataset.ids!==ids){
   owner.dataset.ids=ids
   const previous=owner.value
   owner.replaceChildren(...w.farmers.map(f=>new Option('C'+f.id+' · H'+f.home,f.id)))
   owner.value=previous
   $('ledger').replaceChildren(...w.farmers.map(f=>{
     const b=document.createElement('button')
     b.onclick=()=>{
       const a=state.farmers.find(a=>a.id===f.id)
       const i=state.plots.findIndex(z=>z.owner===a.id)
       if(i>=0)selected=i
       const dest=i>=0?state.plots[i]:a
       $('farmTab').click();look(dest.x,dest.y,10)
     }
     return b
   }))
 }
 drawDeed(w,selected)
 if($('socialPanel').hidden)return
 const n=w.farmers.filter(f=>f.titles).length
 const hired=w.farmers.filter(f=>f.employer).length
 $('census').textContent=w.plots.length+' parcelas · '+w.plots.filter(z=>!z.owner).length+' comunales · '+n+' propietarios · '+(w.farmers.length-n)+' sin tierra'
 $('income').textContent=hired+' contratos · '+w.land.wages+' UM en jornales · '+w.land.dividends.toFixed(1)+' UM repartidas por ventas'
 w.farmers.forEach((f,i)=>{
   const ids=w.plots.flatMap((z,k)=>z.owner===f.id?['P'+(k+1)]:[])
   $('ledger').children[i].textContent='C'+f.id+' · '+(ids.join(', ')||job(f))+' · '+f.cash.toFixed(1)+' UM'+(f.paidDay===w.day?' · cobró hoy':'')
 })
}
const senderos=new T.InstancedMesh(new T.PlaneGeometry(),new T.MeshBasicMaterial({color:0xb99359,transparent:true,opacity:.52,depthWrite:false}),96)
senderos.count=0
senderos.frustumCulled=false
scene.add(senderos)
let trailKey=''
function drawTrails(w){
 const paths=w.footpaths||[],key=JSON.stringify(paths)
 if(key===trailKey)return
 trailKey=key
 senderos.count=paths.length
 paths.forEach(([x,y,a,b,n],i)=>{
  const transform=new T.Matrix4().makeRotationZ(Math.atan2(b-y,a-x))
  transform.scale(new T.Vector3(Math.hypot(a-x,b-y)+.2,Math.min(.68,.12+.02*n),1))
  senderos.setMatrixAt(i,transform.setPosition((x+a)/2,(y+b)/2,.026))
 })
 senderos.instanceMatrix.needsUpdate=true
}
function show(){
 const w=state
 if(!w)return
 drawTrails(w)
 drawNight(w)
 lab.update(w,selected)
 drawShop(w)
 drawLife(w)
 drawWaste(w.municipal)
 drawWorks(w,grid.physics)
 trucks.update(w)
 drawRural(w)
 families.display(w)
 sample(w)
 residents.update(w)
 registry(w)
 renderSociety(w.society,names)
 view.update(w.society)
 const socialView=!$('socialPanel').hidden&&w.society
 const overviewMode=w.speed>=144&&!w.paused
 const breaks=w.farmers.filter(f=>f.reason==='Pausa de mediodía')
 const lunch=breaks.length>0 && breaks.length===w.farmers.length
 const period=lunch?'Pausa hasta las 14:00':phase(w.minute)
 $('clock').textContent='Día '+w.day+' · '+hm(w.minute)+' · '+(overviewMode?'Luz fija':period)
 $('summary').textContent=[
   w.farmers.length+(w.farmers.length===1?' campesino':' campesinos'),
   w.inspections+(w.inspections===1?' alerta revisada':' alertas revisadas'),
   w.harvests+(w.harvests===1?' cosecha':' cosechas')
 ].join(' · ')
 $('status').textContent=w.error?'⚠ BESA desconectado':w.paused?'Ⅱ En pausa':'● En vivo · BESA'
 if(cut)$('status').textContent='Archivo · Día '+w.day+' · '+hm(w.minute)
 else if(w.jumpTo)$('status').textContent='Avanzando a '+hm(w.jumpTo)
 $('pause').textContent=w.jumpTo?'Detener salto':w.paused?'Continuar':'Pausar'
 if(!sliding)displayRate(w.speed)
 const current=w.plots[selected]
 $('weather').textContent='Lluvia '+w.weather.rain+' mm · ET '+w.weather.et+' mm · '+Math.round(w.yieldKg).toLocaleString('es-CO')+' kg cosechados'
 const home=w.farmers.filter(f=>f.indoors)
 $('home').hidden=!!w.homes||overviewMode||!home.length
 $('home').textContent=home.filter(f=>f.action==='Durmiendo').length===home.length?'☾ '+home.length+' durmiendo':'⌂ '+home.length+' en casa'
 if(lastTick!==(overviewMode?-2:w.tick)){
   lastTick=overviewMode?-2:w.tick
   lighting(overviewMode?11:w.minute/60)
 }
 $('title').textContent='Parcela '+(selected+1)
 const parish=w.society?.groups[current.community]?.name
 $('details').textContent=names[current.crop]+(current.crop==='empty'?'':' · '+current.stage+' · Día '+current.age+'/'+current.cycle+' · Agua '+Math.round(current.water)+'% · Fertilidad '+Math.round(current.fertility)+'% · Biomasa '+current.biomass.toFixed(1)+' kg'+(current.urgent?' · Alerta urgente':current.alert&&lab.visible(selected)?' · Alerta':''))
 if(current.blocked)$('details').textContent+=' · Espera turno de riego'
 if(parish)$('details').textContent=parish+' · '+$('details').textContent
 $('alert').textContent=current.alert?'Quitar alerta':'Crear alerta'
 $('alert').dataset.op=current.alert?'clear':'alert'
 document.querySelectorAll('[data-op]').forEach(b=>{
   const op=b.dataset.op
   b.classList.toggle('active',op===current.crop)
   b.disabled=op===current.crop||(current.crop==='empty'&&['dry','alert','clear','urgent'].includes(op))||(op==='add'&&w.farmers.length>=(w.capacity??50))
 })
 plots.forEach((p,i)=>{
   const z=w.plots[i]
   if(p.kind!==z.crop){
     if(p.field){scene.remove(p.field);p.field.dispose();p.field.material.dispose();p.field=null}

     p.kind=z.crop
     renderer.shadowMap.needsUpdate=true
   }
   if(p.field){
     p.field.scale.z=.1+.9*z.growth/100
     p.field.material.color.set(z.dry?0xffbc6a:0xffffff)
   }
   p.soil.material.color.set(z.dry?0xd9a160:0x90572f)
   p.ground.material.color.set(socialView?borders[z.community]:i===selected?0xffde60:0xdcb478)
   p.rim.material.color.set(socialView?borders[z.community]:i===selected?0xfff380:0xc59a69)
   p.flag.position.set(z.x+.44,z.y,0);p.flag.visible=z.alert
 })
 for(const [id,a] of agents)if(!w.farmers.some(f=>f.id===id)){

   scene.remove(a.root);a.card.remove();a.tag.remove();agents.delete(id)
 }
 w.farmers.forEach(f=>{
   let a=agents.get(f.id)
   if(a&&f.uid&&a.signature!==signature(f)){
     scene.remove(a.root);a.card.remove();a.tag.remove();agents.delete(f.id);a=null
   }
   if(!a)a=farmer(f)
   const garden=f.action==='En la huerta'?w.homes?.[f.home-1]:null
   trace(a,f,garden?garden.x+.54:f.x,garden?garden.y-1.16:f.y)
   const next=vec(f.x,f.y,.05)
   a.walking=!!a.target&&a.target.distanceTo(next)>.025
   if(a.walking)a.root.rotation.z=Math.atan2(next.x-a.target.x,a.target.y-next.y)
   a.target=next
   a.root.visible=!f.indoors&&(w.paused||w.speed<=2)
   a.root.userData.indoors=a.indoor=f.indoors&&!garden
   a.inside=overviewMode||f.indoors
   a.resting=f.reason==='Pausa de mediodía'
   a.gathering=boot.town&&f.action==='En encuentro vecinal'
   a.eating=f.action==='Almorzando'
   const label=a.resting?f.action+' · hasta las 14:00':f.action==='En espera'?'En espera':f.action==='Recuperándose'?'Recuperando energía':''
   a.tag.textContent='C'+f.id+(label?' · '+label:f.reason==='Alerta urgente'?' !':'')
   a.tag.style.whiteSpace='nowrap'

   a.working=f.progress>0
   a.card.querySelector('b').textContent='C'+f.id+' · '+(f.action||'Iniciando')+(f.focus>=0?' P'+(f.focus+1):'')
   a.card.querySelector('small').textContent=(f.reason||'Pendiente')+' · '+(f.visits||0)+' visitas · Energía '+Math.round(f.energy??90)+'% · Hambre '+Math.round(f.hunger??12)+'%'
   if(overviewMode){
     a.card.querySelector('b').textContent='C'+f.id+' · '+(f.visits||0)+' visitas'
     a.card.querySelector('small').textContent=(f.knowledge||0)+' parcelas conocidas'
   }
   if(w.land)a.card.querySelector('small').textContent+=' · '+w.homes[f.home-1].name+' · '+[f.category,f.role,f.age+' años'].filter(Boolean).join(' · ')+' · '+job(f)+' · '+f.cash.toFixed(1)+' UM'
   if(f.emotion)a.card.querySelector('small').textContent+=' · '+f.emotion+' ('+f.trigger+')'
   a.card.firstChild.title='Fatiga '+Math.round(f.fatigue??10)+'% · Motivación '+Math.round(f.motivation??85)+'% · Riesgo '+(f.risk??0)+'% · Parcelas conocidas '+(f.knowledge??0)
 })
 if(overviewMode){
   const summary=Object.entries(w.yieldByCrop).map(([kind,kg])=>names[kind]+' '+Math.round(kg).toLocaleString('es-CO')+' kg').join(' · ')
   $('log').textContent=summary||'Simulación acelerada. Pausa para ver las últimas acciones.'
   previous=''
   return
 }
 if(lab.individual){$('log').textContent='';previous='';return}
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
 $('rate').textContent=label+' por día'+(boot.regions&&rate>16?' · objetivo':'')
 $('equiv').textContent=rate===1440?'7 s = 1 semana':rate>=48?'1 s = '+Number((rate/60).toFixed(2))+' h simuladas':'1 s = '+Number(rate.toFixed(2))+' min simulados'
 $('speed').value=rates.includes(rate)?String(rate):'custom'
}
let version=""
function request(command){
 if(cut){
   if(command){
     $('message').hidden=false;$('message').textContent='Corte histórico de solo lectura'
     setTimeout(()=>$('message').hidden=true,2500)
   }
   state=boot;show();focusLink()
   return Promise.resolve()
 }
 queue=queue.then(async()=>{
   const r=await fetch('live',command?{method:'POST',headers:{'X-Campo':'1','Content-Type':'application/json'},body:JSON.stringify(command)}:{headers:version?{'X-Matuya-Version':version}:{}})
   if(r.status===204)return
   version=r.headers.get('X-Matuya-Version')||""
   const w=await r.json()
   if(!r.ok)throw Error(w.error)
   if((w.townRevision||0)!==(boot.townRevision||0)){location.reload();return}
   state=w;show();focusLink()
 }).catch(e=>{
   $('message').hidden=false;$('message').textContent=e.message
   clearTimeout(notice);notice=setTimeout(()=>$('message').hidden=true,3000)
   version=""
   if(!command)$('status').textContent='Sin conexión'
 })
 return queue
}
const edit=c=>request(c)
const lab=laboratory(boot,edit,show,look,canvas)
const drawDeed=titles(edit,show)
initSociety(edit,show)
const drawShop=marketPanel(boot,edit,look)
const drawLife=lifePanel(boot,edit)
const drawRural=vereda(boot,edit)
const families=households(boot,look,edit)
function choose(i){
 selected=i;$('farmTab').click();show()
}
const view=explore(camera,controls,canvas,grid,plots,boot,choose,c=>{camera=c})
function resize(){
 renderer.setSize(canvas.clientWidth,canvas.clientHeight,false)
 view.resize()
}
new ResizeObserver(resize).observe(canvas)
resize()
function look(x,y,d){release();view.focus(x,y,d)}
let portrait
const dialog=$('portraitDialog')
dialog.addEventListener('close',()=>{if($('cameraMode').value==='walk')canvas.focus({preventScroll:true})})
$('closePortrait').onclick=()=>dialog.close()
$('characters').hidden=!boot.lab
$('characters').onclick=()=>inspect()
if(boot.lab){
 const btn=document.createElement('button')
 btn.textContent='Ver familia en 3D'
 btn.onclick=()=>inspect(null,Number($('familySelect').value))
 $('visitHome').after(btn)
}
function locate(p){
 if(dialog.open)dialog.close()
 $('actors').checked=true
 const worker=state.farmers.find(f=>f.uid===p.uid)
 const member=residents.roots().find(g=>g.userData.uid===p.uid)
 const inClass=p.action==='En la escuela'&&state.life?.schoolPolicy
 const pos=inClass?{x:17,y:11}:member?.position||(worker&&!worker.indoors?worker:state.homes.find(h=>h.id===p.home))
 const figure=member||(worker&&!worker.indoors?agents.get(worker.id)?.root:null)
 if(pos&&(!figure||!view.face(pos.x,pos.y,.05+figure.scale.x*.55)))look(pos.x,pos.y,4.8)
 if(!member&&(!worker||worker.indoors)){
   $('message').textContent=p.uid+(inClass?' está en el colegio · ':' está en casa · ')+(p.action||'En interior')
   $('message').hidden=false;clearTimeout(notice);notice=setTimeout(()=>$('message').hidden=true,3500)
 }
}
function inspect(uid,house){
 if(!boot.lab||!state)return
 if(document.pointerLockElement)document.exitPointerLock()
 const all=state.farmers.map(f=>({...f,uid:f.uid||'C'+f.id}))
 for(const h of state.homes)for(const r of h.relatives)if(r.uid)all.push({...r,home:h.id})
 const p=all.find(p=>p.uid===uid)||all.find(p=>p.home===house)||all[0]
 if(!dialog.open)dialog.showModal()
 portrait??=portraits($('portraits'),null,locate)
 portrait({residents:all,tick:state.tick},p,cut,uid?'single':house?'home':'sample')
}

let tracked=null,restSince=0
const follow=$('follow'),caption=$('followText')
follow.hidden=!boot.lab
function release(){
 tracked=null;view.untrack()
 follow.value='';caption.hidden=true
 document.body.classList.remove('tracking')
}
function followPerson(group,next=false){
 if(!group||!state)return release()
 restSince=0
 const choices=[...residents.models(),...agents.values()].filter(m=>{
   const r=m.person
   if(!r||r.indoors||r.action==='Durmiendo')return false
   switch(group){
     case 'carrera':return r.age>=4&&r.age<15&&r.gait==='Corriendo'
     case 'ninas':return r.sex==='F'&&r.age>=2&&r.age<12
     case 'ninos':return r.sex==='M'&&r.age>=2&&r.age<12
     case 'mayores':return r.role==='Abuela'||r.role==='Abuelo'
     case 'mujeres':return r.sex==='F'&&r.age>=18&&r.age<60
     case 'hombres':return r.sex==='M'&&r.age>=18&&r.age<60
     default:return false
   }
 })
 const score=m=>(m.person.role==='Abuela'? -14:0)+Math.hypot(m.root.position.x,m.root.position.y)+(m.person.gait==='Paseando'||m.person.gait==='Corriendo'||m.walking?0:15)
 choices.sort((a,b)=>score(a)-score(b))
 const index=choices.indexOf(tracked)
 tracked=choices[next&&index>=0?(index+1)%choices.length:0]
 caption.hidden=false
 if(!tracked){
   view.untrack()
   document.body.classList.remove('tracking')
   $('followBio').hidden=true
   $('followName').textContent='Sin actividad exterior en este grupo · '+(cut?'Corte histórico':'Esperando')
   return
 }
 document.body.classList.add('tracking')
 $('actors').checked=true
 $('isolate').checked=false
 view.track(tracked.root)
 describe()
}
function describe(){
 if(!follow.value)return
 if(!tracked||tracked.person.indoors||!tracked.root.parent){
   followPerson(follow.value)
   return
 }
 const p=tracked.person
 if(follow.value==='carrera'&&p.gait!=='Corriendo'&&!cut&&!state.paused){
   if(!restSince)restSince=performance.now()
   if(performance.now()-restSince>5500){followPerson(follow.value);return}
 }else restSince=0
 $('followName').textContent=[p.uid,p.role,p.age+' años',p.gait,p.action,p.passage].filter(Boolean).join(' · ')
 $('followBio').hidden=false
 $('followBio').href='generaciones.html?uid='+p.uid+(cut?'&tick='+state.tick:'')
}
follow.onchange=()=>followPerson(follow.value)
$('nextPerson').onclick=()=>followPerson(follow.value,true)
$('stopFollow').onclick=release
for(const id of ['cameraMode','destinations','sector','parcel','actors'])$(id).addEventListener('change',release,true)
$('map').addEventListener('click',release,true)
window.addEventListener('keydown',e=>{if(tracked&&['Escape','w','a','s','d'].includes(e.key)&&!dialog.open)release()})

let requested=new URLSearchParams(location.search).get('seguir')
let destination=new URLSearchParams(location.search).get('uid')
let address=Number(new URLSearchParams(location.search).get('home'))
function focusLink(){
 if(requested){
   follow.value=requested;requested=null;followPerson(follow.value)
 }else describe()
 if(!destination&&address){
   const h=state.homes?.find(h=>h.id===address)
   address=0
   if(h)look(h.x,h.y,Math.max(9,9*canvas.clientHeight/canvas.clientWidth))
 }
 if(!destination)return
 const p=state.farmers.find(a=>a.uid===destination)
 const h=state.homes?.find(h=>h.relatives.some(a=>a.uid===destination))
 if(p||h)locate(p||{...h.relatives.find(a=>a.uid===destination),home:h.id})
 destination=null
}
if(new URLSearchParams(location.search).get('camera')==='walk'){
 $('cameraMode').value='walk'
 $('cameraMode').dispatchEvent(new Event('change'))
}
async function poll(){
 if(cut){await request();return}
 if(!document.hidden)await request()
 setTimeout(poll,document.hidden?2500:state?.paused?1200:state?.farmers.length>13?Math.max(450,Math.min(1100,900/state.speed)):160)
}
document.addEventListener('visibilitychange',()=>{if(!document.hidden)request()})
poll()

$('pause').onclick=()=>state&&edit({op:'pause',value:state.jumpTo?true:!state.paused})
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
$('zoom').onclick=()=>{const z=state.plots[selected];look(z.x,z.y,8)}
document.querySelectorAll('[data-op]').forEach(b=>b.onclick=()=>edit({op:b.dataset.op,plot:selected}))
let start
canvas.addEventListener('pointerdown',e=>start=e.isPrimary&&e.button===0?[e.clientX,e.clientY]:null)
canvas.addEventListener('pointercancel',()=>{start=null})
canvas.parentElement.addEventListener('pointerdown',e=>{if(!e.isPrimary)start=null},true)
canvas.addEventListener('pointermove',e=>{
 if(start&&Math.hypot(e.clientX-start[0],e.clientY-start[1])>4)start=null
})
canvas.addEventListener('pointerup',e=>{
 if(!state||!start||Math.hypot(e.clientX-start[0],e.clientY-start[1])>5)return
 const box=canvas.getBoundingClientRect(),ray=new T.Raycaster()
 ray.setFromCamera({x:(e.clientX-box.left)*2/box.width-1,y:1-(e.clientY-box.top)*2/box.height},camera)
 if($('cameraMode').value==='walk')return
 if(boot.lab){
   const hit=ray.intersectObjects(humanRoots().filter(g=>g.visible),true)[0]
   if(hit){
     let g=hit.object
     while(!g.userData.uid&&g.parent)g=g.parent
     if(g.userData.uid){inspect(g.userData.uid);return}
   }
 }
 if(view.hit(ray.ray))return
 const hit=ray.intersectObjects(plots.filter(p=>p.ground.visible).map(p=>p.ground))[0]
 if(hit){choose(hit.object.userData.plot)}
})
canvas.addEventListener('dblclick',e=>{
 if($('cameraMode').value==='walk')return
 const rect=canvas.getBoundingClientRect(),ray=new T.Raycaster()
 ray.setFromCamera({x:2*(e.clientX-rect.left)/rect.width-1,y:1-2*(e.clientY-rect.top)/rect.height},camera)
 const point=ray.ray.intersectPlane(new T.Plane(vec(0,0,1),0),vec())
 if(point)look(point.x,point.y,Math.max(4,Math.min(28,12/camera.zoom)))
})
const humanRoots=()=>[...Array.from(agents.values(),a=>a.root),...residents.roots()]
const contextual=interaction(canvas,view,inspect,choose)
const tourFrame=visit(canvas,controls,()=>state,release,!cut&&boot.town&&boot.shop)
// Primera entrada de cada cuenta: la visita guiada arranca sola, una vez.
window.matuyaSesion?.then(s=>{
 if(!s||s.visita||$('visit').hidden)return
 const wait=setInterval(()=>{
  if(!state)return
  clearInterval(wait)
  $('visit').click()
  fetch('cuenta/visita',{method:'POST',headers:{'X-Campo':'1'}})
 },500)
})
let last=0,shadow=0
renderer.setAnimationLoop(now=>{
 const dt=Math.min(100,now-last);last=now
 if(!$('foot').hidden)grid.physics.people(humanRoots())
 trucks.frame(dt)
 tourFrame(dt)
 view.frame(now,dt)
 families.frame(camera,view)
 const size=view.pixels(),detail=size>=20
 const visible=q=>Math.abs(q.x)<1.1&&Math.abs(q.y)<1.15&&Math.abs(q.z)<1&&view.centered(q)
 const vegetation=$('crops').checked
 const people=$('actors').checked
 const isolated=$('isolate').checked
 clipScenery(isolated)
 earth.visible=beds.visible=detail&&!isolated
 sun.position.sub(sun.target.position)
 sun.target.position.copy(controls.target)
 sun.position.add(sun.target.position)
 sun.castShadow=detail
 for(const o of grid.closeups)o.visible=view.pixels(o.boundingSphere.center)>27
 const frustum=new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
 if(state)plots.forEach((p,i)=>{
   const z=state.plots[i]
   const q=vec(p.center.x,p.center.y,.4).project(camera)
   const scale=view.pixels(p.center)
   if(!p.bounds)p.bounds=new T.Sphere(vec(p.center.x,p.center.y,1),4)
   const active=frustum.intersectsSphere(p.bounds)&&view.centered(q)
   p.ground.visible=active
   p.soil.visible=active
   p.rim.visible=active&&scale>=7
   if(z.fenced&&!p.fence){p.fence=buildFence(p.pts);scene.add(p.fence)}
   if(p.fence&&p.wasFenced!==!!z.fenced){
     p.wasFenced=!!z.fenced
     grid.physics.fence(i,p.fence,p.wasFenced)
     if(p.wasFenced)view.recover()
   }
   if(p.fence)p.fence.visible=!!z.fenced&&active&&scale>=7
   p.flag.visible=active&&scale>=6&&z.alert&&lab.visible(i)
   const draw=active&&scale>=20&&vegetation&&z.crop!=='empty'
   if(draw&&!p.field){
     p.field=sow(z.crop,p.pts,i);scene.add(p.field)
     p.field.scale.z=.1+.9*z.growth/100
     p.field.material.color.set(z.dry?0xffbc6a:0xffffff)
   }
   if(p.field)p.field.visible=draw
   if(draw&&!state.paused)p.field.userData.breeze.value=now*.001
   if(!active) return
   if(!draw&&z.crop!=='empty')p.soil.material.color.set(z.dry?0xe1ad62:({corn:0xb6b74d,banana:0x578431,rice:0xa9c968,beans:0x719149,yam:0x779f45})[z.crop])
   else p.soil.material.color.set(z.dry?0xd9a160:0x90572f)
 })
 const home=(state?.land?vec(0,5.03,1.6):vec(-7.62,5.03,1.6)).project(camera)
 $('home').style.left=(1+home.x)*50+'%';$('home').style.top=(1-home.y)*50+'%'
 if(now-shadow>350){renderer.shadowMap.needsUpdate=true;shadow=now}
 residents.frame(view,camera,visible,people,now)
 const labels=[]
 for(const a of agents.values()){
   const moving=advance(a,now)
   a.root.position.z=ground(a.root.position.x,a.root.position.y)
   const agentSize=view.pixels(a.root.position)
   a.detail(agentSize)
   a.root.visible=a.person.action!=='Ambulancia en camino'&&people&&agentSize>=6&&!a.indoor&&visible(a.root.position.clone().add(vec(0,0,.57)).project(camera))
   if(!a.root.visible){a.tag.hidden=true;continue}
   if(!moving&&a.gathering)a.root.rotation.z=Math.atan2(-a.target.x,a.target.y)
   const riding=agentSize>=24&&a.person.riding
   mount(a,riding)
   const seated=!!riding||a.resting&&!moving
   if(agentSize>=24)a.animate(state.paused?0:now,moving,false,seated,a.working,riding,a.person.effect==="harvest"?"Sembrando":a.person.action)
   const pos=a.root.position.clone().add(vec(0,0,seated?1.2:1.5)).project(camera)
   a.tag.hidden=agentSize<25||!view.textVisible(pos)||a.inside||pos.z>1||pos.z< -1
   if(!a.tag.hidden && agents.size>13){
     const x=pos.x*canvas.clientWidth/2,y=pos.y*canvas.clientHeight/2
     a.tag.hidden=labels.some(([u,v])=>Math.abs(x-u)<52&&Math.abs(y-v)<24)
     if(!a.tag.hidden)labels.push([x,y])
   }
   a.tag.style.left=(1+pos.x)*50+'%';a.tag.style.top=(1-pos.y)*50+'%'
 }
 lab.frame(camera)
 focusDepth.value=tracked?camera.position.distanceTo(controls.target):0
 contextual(camera,state,humanRoots,plots)
 renderer.render(scene,camera)
})
