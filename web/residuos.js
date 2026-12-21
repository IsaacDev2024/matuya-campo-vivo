// La zona del servicio sigue centrada donde la sitúa el motor. Las bolsas
// se recogen al costado, dejando libre el puesto de quien hace el barrido.
import {bays,inLane} from './ruta-vial.js'
import {units} from './medidas.js'

const places={
 Plaza:[1.4,-.41],Colegio:[1.28,.49],Mercado:[1.42,.13],
 Cancha:[-1.05,-.75],Alcaldía:[1.17,-.25]
}

export function wasteSites(zones,floor,occupied=()=>false){
 const items=[]
 for(const [zone,{x,y,bags}] of Object.entries(zones||{})){
   if(!bags)continue
   const [du,dv]=places[zone]||[1,0]
   const goal=Math.min(80,items.length+Math.min(bags,16))
   let seed=Math.round(8131*x+15613*y)
   const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
   for(let i=0;i<96&&items.length<goal;i++){
     const theta=i*2.39996,r=.092*Math.sqrt(i)
     const u=x+du+1.19*r*Math.cos(theta),v=y+dv+.81*r*Math.sin(theta)
     const a=units(.17+rand()*.064),h=units(.363+rand()*.168)
     if(Math.hypot(u-x,v-y)<.65||inLane(u,v,a+.09,a+.09)||occupied(u,v))continue
     if(bays.some(p=>Math.abs(u-p.x)<.43&&Math.abs(v-p.y)<.44))continue
     if(items.some(p=>Math.hypot(u-p.x,v-p.y)<p.a+a+.023))continue
     const z=floor.height(u,v)
     if([[-a,0],[a,0],[0,-a],[0,a]].some(([dx,dy])=>Math.abs(z-floor.height(u+dx,v+dy))>.012))continue
     items.push({name:'Residuos',zone,x:u,y:v,a,b:a,bottom:z,top:z+h,round:true})
   }
 }
 return items
}
