import * as T from 'three'
import {OrbitControls} from './vendor/OrbitControls.js'
import {territory} from './territory.js'
import {character,signature} from './personajes.js'
import {ground} from './marchas.js'
import {nightScene} from './noche.js'
import {sow} from './plantas.js'

const $=id=>document.getElementById(id)
document.title='Matuya · Repetición'
document.querySelectorAll('style,link[rel=stylesheet]:not([href^="selectores.css"])').forEach(x=>x.remove())
const style=document.createElement('link')
style.rel='stylesheet';style.href='replay.css?v=31';document.head.append(style)
document.body.innerHTML=`
<header><b>Matuya · Repetición</b><span>Solo lectura · reloj independiente</span>
<a href="campo.html">En vivo ↗</a><a href="estudio.html?view=community">Comunidad ↗</a>
<label class="file">Abrir archivo<input id="open" type="file" accept=".json" hidden></label><button disabled id="save">Guardar episodio</button></header>
<main><section><canvas id="scene"></canvas><b id="stamp">Consultando el archivo…</b><div id="hint">Arrastra para girar · Pellizca para acercar · Dos dedos para desplazar</div></section>
<aside><h2>Explorar fenómenos</h2>
<div id="error" role="alert"></div>
<select id="events" aria-label="Fenómenos recientes"></select>
<div class="line"><button id="recent">Última hora</button><button id="example" hidden>Plaza · día 385</button><button id="center">Plaza</button><button id="wide">Pueblo</button></div>
<h3>Seguir a una persona</h3><select id="who" aria-label="Persona"></select>
<div id="reason">Selecciona un habitante para ver su actividad.</div>
<p id="notes"></p>
<h3>Historia del pueblo</h3>
<select id="site" aria-label="Lugar"></select>
<small>Máximo simultáneo · minutos-persona por día. Elige una barra para ver el pico disponible.</small>
<div id="trend"></div>
<h3>Recortar episodio</h3>
<div class="line"><label>Desde el paso<input id="from" type="number"></label><label>Hasta el paso<input id="to" type="number"></label></div>
<p><button id="apply">Abrir intervalo</button> <button id="copy">Copiar enlace</button></p>
<small id="available"></small><h3>Registro</h3><p id="range"></p><small>Posiciones por minuto. Los gestos y movimientos intermedios se ilustran en 3D. El archivo incluye identidades simuladas y sus motivos.</small>
<p><small>SHA-256 del episodio</small></p><code id="digest"></code></aside></main>
<footer><button id="prev" aria-label="Minuto anterior">−1 min</button><button id="play">▶ Reproducir</button><button id="next" aria-label="Minuto siguiente">+1 min</button>
<input type="range" id="rail" min="0" max="1" value="0" step="1" aria-label="Minuto del episodio">
<select id="rate" aria-label="Velocidad"><option value=".1">0,1×</option><option value=".25" selected>0,25×</option><option value=".5">0,5×</option><option value="1">1×</option><option value="2">2×</option><option value="8">8×</option></select>
<label><input type="checkbox" id="loop"> Repetir</label><small>1× = 1 min/s</small></footer>`
const names={mercado:'Mercado',plaza:'Plaza',horno:'Panadería',cafe:'Café bar',escuela:'Escuela'}
const hm=m=>[Math.floor(m/60),m%60].map(v=>String(v).padStart(2,'0')).join(':')
const date=f=>'Día '+f.day+' · '+hm(f.minute)
const label=(tick,d,t,name)=>'D'+d+' · '+hm(t)+' · '+name
const params=new URLSearchParams(location.search)
let catalog,doc,raw,position=0,playing=false,previous=-1,last=0,sequence=0,follow='',local=false
const canvas=$('scene'),renderer=new T.WebGLRenderer({canvas,antialias:true})
renderer.setPixelRatio(Math.min(devicePixelRatio,1.6))
const camera=new T.PerspectiveCamera(42,1,.08,600)
camera.up.set(0,0,1)
const orbit=new OrbitControls(camera,canvas)
orbit.maxPolarAngle=1.5;orbit.minDistance=1.4;orbit.maxDistance=235
const v=(...args)=>new T.Vector3(...args)
function focus(x,y,d=12){
 orbit.target.set(x,y,.48)
 camera.position.set(x+d*.23,y-d*.79,.5+d*.62)
 orbit.update()
}
focus(0,0,32)
new ResizeObserver(()=>{
 const w=canvas.clientWidth,h=canvas.clientHeight
 if(w&&h){camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h,false)}
}).observe(canvas)
let scene,grid,sun,sky,night,layout,fields=[],models=new Map()
function landscape(key){
 if(key===layout)return
 if(scene){
   for(const m of models.values())m.root.removeFromParent()
   scene.traverse(o=>{if(o.isInstancedMesh)o.dispose();o.geometry?.dispose();o.material?.dispose()})
 }
 layout=key
 const map=doc.layouts[key]
 scene=new T.Scene();scene.background=new T.Color(0xb3d9da)
 grid=territory(scene,map)
 sky=new T.HemisphereLight(0xfffdeb,0x969278,1.65);scene.add(sky)
 sun=new T.DirectionalLight(0xffedc4,1.8);sun.position.set(10,-15,22);scene.add(sun)
 night=nightScene(scene,grid.panes,document.createElement('select'),focus)
 models=new Map()
 fields=map.plots.map(({x,y})=>{
   const pts=[[-2,-1.85],[1.85,-1.85],[2,1.85],[-1.9,1.85]].map(([u,v])=>new T.Vector2(x+u,y+v))
   const base=new T.Mesh(new T.ShapeGeometry(new T.Shape(pts)),new T.MeshStandardMaterial({color:0x895832}))
   base.position.z=.006;scene.add(base)
   return {pts,x,y,base}
 })
}
function track(reset=false){
 const f=doc.frames[Math.floor(position)]
 const a=f.actors.find(a=>a[0]===follow)
 if(!a){$('reason').textContent='Elige una persona para ver su actividad y su motivo.';return}
 const h=doc.layouts[f.layout].homes[a[3]-1]
 const x=a[4]??h?.x,y=a[5]??h?.y
 if(reset&&Number.isFinite(x))focus(x,y,5)
 $('reason').textContent=[a[0]+' · '+a[1]+' años · H'+a[3],a[6]||'Sin actividad',a[7],a[9],a[11]>=0?'Parcela '+(a[11]+1):'', 'Energía '+a[8].toFixed(1),a[4]==null?'Sin posición exterior · referencia del hogar':''].filter(Boolean).join('\n')
}
function renderFrame(){
 const i=Math.floor(position),u=position-i,f=doc.frames[i],g=doc.frames[i+1]||f
 landscape(f.layout)
 if(i!==previous){
   const day=Math.min(1,Math.max(0,Math.min(f.minute-300,1140-f.minute)/100))
   sun.intensity=.31+day*1.62;sky.intensity=1+day*.65
   sky.color.set(day>.4?0xfff9e9:0x91b9ff)
   scene.background.set(day>.4?0xb3d9da:0x132740)
   grid.lamps.forEach(m=>m.intensity=7*(1-day))
   night({minute:f.minute,night:{places:f.places},farmers:f.actors.map(a=>({home:a[3],indoors:a[4]==null,action:a[6]}))})
   $('stamp').textContent=date(f)+' · Paso '+f.tick
   $('rail').value=i
   $('notes').textContent=[...f.events.map(e=>e.kind+' · '+e.text),...Object.entries(f.counts).filter(([,n])=>n).map(([k,n])=>names[k]+' · '+n)].join(' · ')
   for(const m of models.values())m.root.visible=false
   const next=new Map(g.actors.map(a=>[a[0],a]))
   f.visible=f.actors.map(a=>{
     if(a[6]!=='En la huerta')return a
     const h=doc.layouts[f.layout].homes[a[3]-1]
     if(!h)return a
     const garden=a.slice()
     garden[4]=h.x+.54;garden[5]=h.y-1.16
     return garden
   }).filter(a=>a[4]!=null&&a[5]!=null).map(a=>{
     const b=next.get(a[0]),dx=(b?.[4]??a[4])-a[4],dy=(b?.[5]??a[5])-a[5]
     const move=Math.hypot(dx,dy)
     return {a,dx,dy,moving:move>.002&&move<1.6}
   })
   track()
   previous=i
 }
 const clock=(f.tick+u)*1000
 for(const {a,dx,dy,moving} of f.visible){
   const x=a[4]+(moving?dx*u:0),y=a[5]+(moving?dy*u:0)
   if(a[0]===follow){
     const delta=v(x,y,.48).sub(orbit.target)
     camera.position.add(delta);orbit.target.add(delta)
   }
 }
 orbit.update()
 const scale=canvas.clientHeight/(2*Math.tan(camera.fov*Math.PI/360))
 const span=orbit.getDistance()
 for(const o of grid.closeups)o.visible=span<48
 for(const {a,dx,dy,moving} of f.visible){
   const x=a[4]+(moving?dx*u:0),y=a[5]+(moving?dy*u:0)
   const point=v(x,y,.5),size=scale/camera.position.distanceTo(point),screen=point.project(camera)
   let m=models.get(a[0])
   if(Math.abs(screen.x)>1.25||Math.abs(screen.y)>1.35||screen.z>1||size<3){if(m)m.root.visible=false;continue}
   const r={uid:a[0],age:a[1],sex:a[2]}
   if(m?.signature!==signature(r)){
     m?.root.removeFromParent()
     m=character(r,true);models.set(a[0],m);scene.add(m.root)
   }
   m.root.visible=true;m.root.position.set(x,y,ground(x,y))
   m.root.rotation.z=moving?Math.atan2(dx,-dy):0
   m.detail(size)
   if(size>=24)m.animate(clock,moving,a[10]==='Corriendo',false,false,false,a[12]==='harvest'?'Sembrando':a[6])
 }
 fields.forEach((p,j)=>{
   const [kind,growth,dry]=f.crops[j]
   const active=kind!=='empty'&&span<38&&Math.hypot(p.x-orbit.target.x,p.y-orbit.target.y)<span+5
   if(p.field&&p.kind!==kind){scene.remove(p.field);p.field.dispose();p.field.material.dispose();p.field=null}
   if(active&&!p.field){p.field=sow(kind,p.pts,j);p.kind=kind;scene.add(p.field)}
   if(p.field)p.field.visible=active
   if(active){p.field.scale.z=.1+.009*growth;p.field.userData.breeze.value=clock/1000;p.field.material.color.set(dry?0xffbc6a:0xffffff)}
 })
 renderer.render(scene,camera)
}
function play(on){playing=on;last=performance.now();$('play').textContent=playing?'Ⅱ Pausar':'▶ Reproducir'}
function step(delta){
 if(!doc)return
 play(false);position=Math.max(0,Math.min(doc.frames.length-1,Math.floor(position)+delta))
}
$('play').onclick=()=>{if(!doc)return;if(position>=doc.frames.length-1)position=0;play(!playing)}
$('next').onclick=()=>step(1);$('prev').onclick=()=>step(-1)
$('rail').oninput=()=>{play(false);position=+$('rail').value}
$('who').onchange=()=>{follow=$('who').value;track(true)}
function center(x,y,d){follow='';$('who').value='';focus(x,y,d);if(doc)track()}
$('center').onclick=()=>center(0,0,24)
$('wide').onclick=()=>center(0,0,165)
renderer.setAnimationLoop(now=>{
 if(!doc||document.hidden)return
 if(playing){
   position+=Math.max(0,Math.min(250,now-last))*Number($('rate').value)/1000
   if(position>=doc.frames.length-1){
     if($('loop').checked)position=0
     else{position=doc.frames.length-1;play(false)}
   }
 }
 last=now
 renderFrame()
})
function error(e){$('error').textContent=e.message}
async function parse(text){
 const json=JSON.parse(text)
 const start=text.indexOf(',"data":')+8
 const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text.slice(start,-1)))
 const hex=Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join('')
 if(text!=='{"sha256":"'+hex+'","data":'+text.slice(start,-1)+'}'||hex!==json.sha256)throw Error('La huella del episodio no coincide.')
 const d=json.data
 const invalid=()=>{throw Error('Formato de episodio no admitido.')}
 if(d.version!==1||!d.frames?.length||d.frames.length>121)invalid()
 const finite=x=>typeof x==='number'&&Number.isFinite(x)&&Math.abs(x)<10000
 for(const map of Object.values(d.layouts)){
   if(!(map.town.rings>0&&map.town.rings<=50&&map.town.pitch>0&&map.town.core>0&&map.town.half<=300)||map.homes.length>2000||map.plots.length>2500)invalid()
   if(![map.town.core,map.town.pitch,map.town.half,map.town.rings].every(finite))invalid()
   for(const p of [...map.homes,...map.plots])if(!finite(p.x)||!finite(p.y))invalid()
 }
 for(const [i,f] of d.frames.entries()){
   if(!Number.isSafeInteger(f.tick)||!Number.isSafeInteger(f.minute))invalid()
   if(f.tick!==d.frames[0].tick+i||!Object.hasOwn(d.layouts,f.layout)||f.actors.length>2500||f.crops.length!==d.layouts[f.layout].plots.length)invalid()
   for(const [k,g] of f.crops)if(!['empty','rice','corn','yam','beans','banana'].includes(k)||!finite(g))invalid()
   for(const a of f.actors)if(!/^[A-Za-z]\d+$/.test(a[0])||!finite(a[8])||!finite(a[1])||a[4]!=null&&(!finite(a[4])||!finite(a[5])))invalid()
   if(!Array.isArray(f.events)||!Array.isArray(f.places)||!f.counts)invalid()
 }
 return json
}
async function load(text,anchor,place,seq,file=false){
 const parsed=await parse(text)
 if(seq!==sequence)return
 play(false);raw=text;doc=parsed.data;local=file
 const first=doc.frames[0],end=doc.frames.at(-1)
 position=Math.min(doc.frames.length-1,Math.max(0,(anchor??first.tick)-first.tick))
 previous=-1;layout=null
 $('rail').max=doc.frames.length-1
 $('rail').value=position
 $('save').disabled=false
 $('from').value=first.tick;$('to').value=end.tick
 $('copy').disabled=local
 $('apply').disabled=!catalog
 $('copy').textContent='Copiar enlace'
 $('play').disabled=first===end
 $('error').textContent=''
 $('digest').textContent=parsed.sha256
 $('range').textContent=(local?'Archivo local · ':'')+date(first)+' → '+date(end)+' · '+doc.frames.length+' muestras'
 const roster=[...new Set(doc.frames.flatMap(f=>f.actors.map(a=>a[0])))].sort((a,b)=>a.localeCompare(b,'es',{numeric:true}))
 $('who').replaceChildren(new Option('Cámara libre',''),...roster.map(u=>new Option(u,u)))
 follow=place?.startsWith('@')?place.slice(1):''
 if(!roster.includes(follow))follow=''
 $('who').value=follow
 if(follow)track(true)
 else if(Object.hasOwn(names,place)){const [x,y]=doc.sites[place];focus(x,y,13)}
 else focus(0,0,32)
 if(file==='example'){
   history.replaceState(null,'','?replay=plaza')
   $('range').textContent='Ejemplo guardado · '+date(first)+' → '+date(end)
 }else if(!file){
   const url=new URLSearchParams({replay:anchor,start:first.tick,end:end.tick,place:place||''})
   history.replaceState(null,'','?'+url)
 }else history.replaceState(null,'','?replay=last')
}
async function show(anchor,place='',start,end){
 if(!catalog?.last&&catalog?.last!==0)return
 const id=++sequence
 play(false)
 start=start??Math.max(catalog.first,anchor-20)
 end=end??Math.min(catalog.last,anchor+40)
 $('error').textContent='Cargando episodio…'
 try{
   const r=await fetch('replay?'+new URLSearchParams({start,end}))
   if(!r.ok)throw Error((await r.json()).error)
   await load(await r.text(),anchor,place,id)
 }catch(e){if(id===sequence)error(e)}
}
function trend(){
 const key=$('site').value
 const rows=catalog.days.filter(r=>r[1]===key),max=Math.max(1,...rows.map(r=>r[2]))
 $('trend').replaceChildren(...rows.map(([d,k,n,t,sum])=>{
   const btn=document.createElement('button')
   btn.textContent='Día '+d+' · '+n+' personas · '+sum+' min-persona'
   btn.style.setProperty('--v',100*n/max+'%')
   btn.disabled=t<catalog.first
   btn.onclick=()=>show(t,k)
   return btn
 }))
 if(!rows.length)$('trend').textContent='Sin actividad registrada.'
}
$('site').replaceChildren(...Object.entries(names).map(([k,name])=>new Option(name,k)))
$('site').onchange=trend
$('events').onchange=()=>{
 if(!$('events').value)return
 const [k,,,title,place]=catalog.marks[+$('events').value]
 if(Object.hasOwn(names,place)){$('site').value=place;trend()}
 show(k,place)
}
$('save').onclick=()=>{
 const a=document.createElement('a')
 a.download='Matuya-'+doc.frames[0].tick+'-'+doc.frames.at(-1).tick+'.json'
 a.href=URL.createObjectURL(new Blob([raw],{type:'application/json'}))
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
$('open').onchange=async e=>{
 const file=e.target.files[0]
 if(!file)return
 const id=++sequence
 try{
   if(file.size>32*1024*1024)throw Error('El archivo supera 32 MiB.')
   await load(await file.text(),null,'',id,true)
 }catch(e){error(e)}
 e.target.value=''
}
async function index(initial=false){
 try{
   const r=await fetch('replay')
   if(!r.ok)throw Error('No se pudo consultar el registro.')
   catalog=await r.json()
   $('example').hidden=!catalog.example
   if(catalog.error)throw Error('El registro informa de un error. Revisa el servidor.')
   if(catalog.first==null)throw Error('Aún no hay minutos registrados. Activa las series horarias del Laboratorio.')
   $('available').textContent='Pasos '+catalog.first+' a '+catalog.last+' · Hasta 121 muestras consecutivas.'
   $('events').replaceChildren(new Option('Elegir momento…',''),...catalog.marks.map((m,i)=>new Option(label(...m),i)))
   if(catalog.days.length)$('site').value=catalog.days[0][1]
   trend()
   if(initial&&params.get('replay')==='plaza')return example()
   if(initial&&local)return
   if(initial&&/^\d+$/.test(params.get('replay'))){
     const k=Number(params.get('replay'))
     if(k<catalog.first||k>catalog.last)throw Error('Este minuto no está disponible. Abre un archivo guardado o la última hora.')
     return show(k,params.get('place'),params.has('start')?+params.get('start'):undefined,params.has('end')?+params.get('end'):undefined)
   }
   const start=Math.max(catalog.first,catalog.last-60)
   const mark=catalog.marks.find(m=>m[0]>=start&&m[4])
   return show(start,mark?.[4],start,catalog.last)
 }catch(e){error(e);$('stamp').textContent='Archivo de Matuya'}
}
$('recent').onclick=()=>index()
$('apply').onclick=()=>{
 const a=$('from').valueAsNumber,b=$('to').valueAsNumber
 if(!catalog||![a,b].every(Number.isSafeInteger)||a<catalog.first||b>catalog.last||b<a||b-a>120)return error(Error('Elige hasta 121 muestras dentro del intervalo disponible.'))
 show(a,follow?'@'+follow:'',a,b)
}
$('copy').onclick=async()=>{
 if(!doc||local)return
 const q=new URLSearchParams({replay:doc.frames[Math.floor(position)].tick,start:doc.frames[0].tick,end:doc.frames.at(-1).tick,place:follow?'@'+follow:'',rate:$('rate').value})
 history.replaceState(null,'','?'+q)
 try{await navigator.clipboard.writeText(location.href);$('copy').textContent='Enlace copiado'}
 catch{error(Error('Copia la dirección actual desde el navegador.'))}
}
if([...$('rate').options].some(o=>o.value===params.get('rate')))$('rate').value=params.get('rate')
async function example(){
 const seq=++sequence
 try{
   const response=await fetch('replay/example')
   if(!response.ok)throw Error('Ejemplo no instalado.')
   await load(await response.text(),null,'plaza',seq,'example')
 }catch(e){error(e)}
}
$('example').onclick=example

index(true)
