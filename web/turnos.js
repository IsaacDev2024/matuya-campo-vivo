import {supply} from './existencias.js'
import {bakeryTargets} from './panaderia.js'
import {counter,serves} from './paso-libre.js'
import {storeHome} from './turno-tienda.js'
import {seating} from './filas.js'

// El rótulo de BESA identifica el compromiso. El parte de cada local
// distingue trabajo, espera y recibo. Los archivos antiguos carecen de él.
const duties=new Map([
 ['Horneando pan',['horno','horno']],
 ['Comprando pan',['horno','pedido']],
 ['Vendiendo en la madrugada',['mercado','venta']],
 ['Mercando temprano',['mercado','compra']],
 ['Administrando mercado',['día','registro']],
 ['Comercio',['día','registro']],
 ['Atendiendo tienda',['tienda','mostrador']],
 ['Atendiendo el café',['cafe','café']],
 ['Sirviendo comidas',['plaza','comidas']]
])
const market={x:-6,y:9.3}
const captions={
 unknown:'Sin datos de insumos',empty:'Sin insumos para la ración',
 disabled:'Comercio desactivado',ready:'Insumos disponibles',
 preparing:'Preparando la masa',baking:'Pan en el horno',cooling:'Enfriando la tanda',
 closed:'Fuera del horario de venta',funds:'Saldo insuficiente',staff:'Sin personal en la caja',
 unpriced:'Precio de venta no disponible',supplier:'Pendiente de liquidación al proveedor',
 waiting:'Esperando turno',approaching:'Acercándose al mostrador',
 served:'Pago registrado',collected:'Compra completada'
}

export function serviceTitle(s,fallback){
 if(!s)return fallback
 const {job,order,oven,state}=s
 if(job==='pedido'||job==='compra'){
   const bread=job==='pedido'
   if(order==='served')return bread?'Recibiendo el pan':'Recibiendo la compra'
   if(order==='collected')return bread?'Con el pan comprado':'Con la compra'
   if(order==='approaching')return 'Acercándose a la caja'
   if(order==='closed')return 'Esperando la apertura'
   if(order==='funds')return 'Consultando el precio'
   if(s.seat?.task==='fila')return bread?'En la fila del pan':'En la fila del mercado'
   return bread?state==='ready'?'Pidiendo pan':'Esperando pan':'Haciendo el pedido'
 }
 if(job==='horno'){
   const task=s.seat?.task
   if(task==='despacho')return s.serving?'Entregando pan':state==='ready'?'Atendiendo la panadería':'Preparando el despacho'
   if(task==='rodillo')return 'Limpiando el rodillo'
   if(task==='lata')return 'Preparando las bandejas'
   if(oven?.phase==='preparing')return 'Preparando la tanda'
   if(oven?.phase==='cooling')return 'Enfriando el pan'
   if(oven?.phase==='baking')return 'Horneando pan'
   return state==='ready'?(oven?'Vigilando el horno':fallback):'Preparando el horno'
 }
 if(job==='venta'&&state==='empty')return 'Revisando existencias'
 if((job==='café'||job==='comidas')&&state!=='ready')return 'Preparando la vajilla'
 return fallback
}

export function serviceNote(context){
 if(!context)return ''
 const {job,state,attended,order,oven}=context
 if(job==='registro'||job==='mostrador')return ''
 if(order==='served'||order==='collected'||order==='funds'||order==='closed')return captions[order]
 if(!attended)return 'Sin personal confirmado en el puesto'
 if(oven){
   const info=oven.phase==='empty'?(oven.flour===0?'Sin insumos':'Sin pan listo'):
     oven.phase==='ready'?'Tanda lista':captions[oven.phase]
   const available=oven.ready===1?'1 pan listo':oven.ready+' panes listos'
   return [order&&order!==oven.phase?captions[order]:null,info,oven.ready?available:null].filter(Boolean).join(' · ')
 }
 if(order&&captions[order])return captions[order]
 const status=state==='empty'&&(job==='venta'||job==='compra')?
   'Sin existencias suficientes para la compra':captions[state]
 if(job==='pedido'||job==='compra')return status+' · La visita no confirma un pago'
 return status
}

// El trabajador puede atender una vivienda ajena. La casa propia y el
// inventario de la plaza no permiten identificar su mostrador.
function facade(w,p,fronts){
 const h=storeHome(w,p)
 if(!h)return null
 const f=fronts?.get(h.id)
 return f?{x:(f.left+f.right)/2,y:f.face}:h
}

export function shifts(w,fronts,ready,previous){
 const sites=w.night?.places||[]
 const snack=supply(w),order=supply(w,true)
 const exchange=new Map()
 // Los dos lados del mostrador comparten el instante del traspaso.
 // Conservarlo al recibir otra muestra del mismo recibo.
 for(const {key,service} of sites){
   const uid=service?.line?.find(u=>service.orders?.[u]==='served')
   if(!uid)continue
   const prior=previous?.exchange?.get(key)
   exchange.set(key,prior?.uid===uid&&previous.tick<=w.tick?prior:{uid})
 }
 if(previous)previous.exchange=exchange
 const slot=seating(w,duties,previous)
 return p=>{
   const duty=duties.get(p.action)
   if(!duty||p.indoors||p.riding||p.absent)return null
   const [key,job]=duty
   if(key==='tienda')return {job,target:facade(w,p,fronts),state:'unknown'}
   if(key==='día')return {job,target:market,state:'unknown'}
   const site=sites.find(s=>s.key===key)
   const attended=!!site?.staff
   const open=attended&&serves(site,ready)
   const detail=site?.service,oven=detail?.oven
   const status=detail?.orders?.[p.uid||'C'+p.id]
   const state=oven?oven.ready?'ready':oven.phase:key==='mercado'?order:snack
   const target=key==='horno'?(job==='horno'?bakeryTargets.oven:bakeryTargets.trays)
     :site?counter(site):null
   // Los turnos de café y comidas están en fila, detrás del mostrador.
   const line=key==='plaza'||key==='cafe'
   // Alternar utilería dentro de la misma tarea. No asignar a otra
   // persona el turno o el equipo cuando gira la cámara.
   const id=Number(String(p.uid??p.id).replace(/^C/,''))
   const variant=Number.isInteger(id)?id%3:0
   const seat=line&&!open?null:slot(p,job)
   const handing=exchange.get(key)
   return {job,target,state,attended,open,line,variant,seat,oven,order:status,exchange:handing,serving:!!handing,
     customers:detail?!!detail.line?.length:!!site?.visitors}
 }
}

export function facing(m){
 const {service:s,root}=m
 if(!s||!s.target||m.moving)return
 if(s.settled&&s.seat)return s.seat.yaw
 if(s.line)return 0
 const dx=s.target.x-root.position.x,dy=s.target.y-root.position.y
 return dx*dx+dy*dy<.003?undefined:Math.atan2(dx,-dy)
}
