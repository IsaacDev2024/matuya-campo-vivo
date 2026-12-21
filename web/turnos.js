import {supply} from './existencias.js'
import {bakeryTargets} from './panaderia.js'
import {counter,serves} from './paso-libre.js'
import {storeHome} from './turno-tienda.js'

// Distinguir la presencia en el turno de una compra completada. /live
// no lleva el recibo individual ni el saldo de cada comercio familiar.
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
 disabled:'Comercio desactivado',ready:'Insumos disponibles'
}

export function serviceNote(context){
 if(!context)return ''
 const {job,state,attended}=context
 if(job==='registro'||job==='mostrador')return ''
 if(!attended)return 'Sin personal confirmado en el puesto'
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

export function shifts(w,fronts,ready){
 const sites=w.night?.places||[]
 const snack=supply(w),order=supply(w,true)
 return p=>{
   const duty=duties.get(p.action)
   if(!duty||p.indoors||p.riding||p.absent)return null
   const [key,job]=duty
   if(key==='tienda')return {job,target:facade(w,p,fronts),state:'unknown'}
   if(key==='día')return {job,target:market,state:'unknown'}
   const site=sites.find(s=>s.key===key)
   const attended=!!site?.staff
   const open=attended&&serves(site,ready)
   const state=key==='mercado'?order:snack
   const target=key==='horno'?(job==='horno'?bakeryTargets.oven:bakeryTargets.trays)
     :site?counter(site):null
   // Los turnos de café y comidas están en fila, detrás del mostrador.
   const line=key==='plaza'||key==='cafe'
   // Alternar utilería dentro de la misma tarea. No asignar a otra
   // persona el turno o el equipo cuando gira la cámara.
   const id=Number(String(p.uid??p.id).replace(/^C/,''))
   const variant=Number.isInteger(id)?id%3:0
   return {job,target,state,attended,open,line,variant}
 }
}

export function facing(m){
 const {service:s,root}=m
 if(!s||!s.target||m.moving)return
 if(s.line)return 0
 const dx=s.target.x-root.position.x,dy=s.target.y-root.position.y
 return dx*dx+dy*dy<.003?undefined:Math.atan2(dx,-dy)
}
