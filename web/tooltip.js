// Al pasar el cursor por el mapa, un rótulo dice qué es cada cosa: persona, casa, fábrica,
// gallinero, potrero, parcela, lugar del pueblo o bosque. Solo lee el estado que ya trae /live.
import * as T from 'three'
import {places} from './territory.js'
import {hitPerson} from './multitud.js'
import {hitPlot} from './parcelas.js'

const CROP={yam:'Ñame',rice:'Arroz',banana:'Plátano',corn:'Maíz',beans:'Fríjol',cassava:'Yuca',empty:'Sin cultivo'}
const SIDE=['La Loma','La Vega']
const PLANT={
 bloquera:['Bloquera','Hace bloques de cemento para reparar casas; los vende a la ferretería o directo a los hogares','bloques'],
 compostera:['Compostera','Hace compost con residuos de cosecha; sustituye al abono químico','bultos de compost'],
 quesera:['Quesera','Compra leche a los hogares y hace queso','kg de queso'],
 molino:['Molino','Muele maíz de los hogares para la tienda','kg de harina'],
 trapiche:['Trapiche','Prensa palma y saca aceite para la tienda','kg de aceite']
}
const ground=new T.Plane(new T.Vector3(0,0,1),0)
const n=(v,d=0)=>Number(v||0).toLocaleString('es-CO',{maximumFractionDigits:d})

export function hover(canvas,{camera,state,plots,roots,view,physics,tracked,walking}){
 const tip=document.createElement('div')
 tip.id='hoverTip';tip.setAttribute('role','tooltip');tip.hidden=true
 tip.style.cssText='position:fixed;z-index:30;pointer-events:none;max-width:300px;padding:7px 10px;border-radius:8px;background:rgba(18,38,33,.94);color:#f4efe2;font:12.5px/1.4 system-ui,sans-serif;white-space:pre-line;box-shadow:0 4px 14px rgba(0,0,0,.35)'
 document.body.append(tip)
 const ray=new T.Raycaster(),point=new T.Vector3()
 let pending=null,last=''
 function hide(){tip.hidden=true;last=''}
 function person(w,uid){
   const f=w.farmers.find(f=>f.uid===uid||f.id===uid)
   if(!f)return ''
   const h=w.homes[f.home-1]
   return 'C'+f.id+(h?' · '+h.name:'')+(f.age?' · '+f.age+' años':'')+'\n'+(f.action||'Sin acción')+(f.cash!=null?'\n'+n(f.cash,1)+' UM':'')
 }
 function plant(w,p){
   const [name,what,unit]=PLANT[p.kind]||[p.kind,'','']
   const owner=w.farmers.find(f=>f.id===p.owner)
   const idle=p.workDay!=null&&w.day-p.workDay>2?'\nSin trabajar desde el día '+p.workDay:''
   return name+' de C'+p.owner+(owner?' · '+w.homes[owner.home-1]?.name:'')+' · '+(SIDE[p.side]||'')+'\n'+what+'\nEn bodega: '+n(p.stock,1)+' '+unit+' · vendidos '+n(p.sold,1)+idle
 }
 function home(w,h){
   const b=h.bodega||{}
   const stored=['abono','compost','materiales','herramientas'].filter(k=>b[k]>0).map(k=>n(b[k],1)+' '+k).join(', ')
   const a=h.animals||{}
   const animals=[a.vacas?a.vacas+' vacas':'',a.gallinas?a.gallinas+' gallinas':''].filter(Boolean).join(', ')
   return 'Casa '+h.name+' · '+(SIDE[h.side]||'')+'\n'+(h.members?.length||0)+' personas · vivienda '+n(h.condition)+' %'+(h.tools!=null?' · '+h.tools+' herramientas':'')+(animals?'\n'+animals:'')+(stored?'\nGuardado: '+stored:'')
 }
 function plot(w,i){
   const z=w.plots[i]
   const who=z.tenant?'arrienda C'+z.tenant:z.owner?'de C'+z.owner:'tierra comunal'
   if(z.use==='potrero'){
     const h=w.homes.find(h=>h.pasture===i)
     return 'P'+(i+1)+' · Potrero'+(h?' de '+h.name+' · '+((h.animals||{}).vacas||0)+' vacas':'')+'\nPasto para el ganado · '+who
   }
   return 'P'+(i+1)+' · '+(CROP[z.crop]||z.crop)+(z.stage&&z.crop!=='empty'?' · '+z.stage:'')+'\n'+who+' · suelo '+z.soil+'\nFertilidad '+n(z.fertility)+' % · agua '+n(z.water)+' %'+(z.pest?' · plaga':'')+(z.dry?' · seca':'')
 }
 function describe(e){
   const w=state()
   if(!w||walking())return ''
   const box=canvas.getBoundingClientRect()
   ray.setFromCamera({x:(e.clientX-box.left)*2/box.width-1,y:1-(e.clientY-box.top)*2/box.height},camera())
   const uid=hitPerson(ray.ray,roots(),view,physics,tracked())
   if(uid)return person(w,uid)
   if(!ray.ray.intersectPlane(ground,point))return ''
   const near=(x,y,r)=>Math.hypot(point.x-x,point.y-y)<r
   for(const p of Object.values(w.fabricas?.plants||{}))if(p.x!=null&&near(p.x,p.y,1.1))return plant(w,p)
   for(const h of w.homes){
     if(h.animals?.gallinas&&near(h.x+.9,h.y+1.1,.65))return 'Gallinero de '+h.name+'\n'+h.animals.gallinas+' gallinas · huevos para la casa'
     if(near(h.x,h.y,1.05))return home(w,h)
   }
   for(const p of places)if(near(p.x,p.y,2.4))return p.name
   const i=hitPlot(ray.ray,plots)
   if(i>=0)return plot(w,i)
   const half=w.town?.half
   if(half&&Math.max(Math.abs(point.x),Math.abs(point.y))>half-1)return 'Bosque · monte que se tala para abrir tierra'
   return ''
 }
 function show(){
   const e=pending;pending=null
   const text=describe(e)
   if(!text){hide();return}
   if(text!==last){tip.textContent=text;last=text}
   tip.hidden=false
   const x=Math.min(e.clientX+14,innerWidth-tip.offsetWidth-6),y=Math.min(e.clientY+16,innerHeight-tip.offsetHeight-6)
   tip.style.left=x+'px';tip.style.top=y+'px'
 }
 canvas.addEventListener('pointermove',e=>{
   if(e.pointerType!=='mouse'||e.buttons){hide();return}
   if(!pending)requestAnimationFrame(show)
   pending=e
 })
 canvas.addEventListener('pointerleave',hide)
 canvas.addEventListener('pointerdown',hide)
 canvas.addEventListener('wheel',hide,{passive:true})
}
