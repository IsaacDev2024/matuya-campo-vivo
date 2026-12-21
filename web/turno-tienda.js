// empresas.prepare fija el destino de la tienda, que puede estar en
// una casa distinta de la del trabajador contratado. Live.java conserva
// la acción «En camino» hasta que llega. empresas.observe exige ambas.
const serving='Atendiendo tienda'
export function storeHome(w,p){
 if(!p||p.absent||p.action!==serving||p.assignment!==serving)return null
 if(!Number.isFinite(p.destX)||!Number.isFinite(p.destY))return null
 let home=null
 for(const h of w.homes||[]){
   if(!h.store||h.x!==p.destX||h.y!==p.destY)continue
   if(home)return null
   home=h
 }
 return home
}

// Sin censo completo se conserva la presentación original del local.
export function staffedStores(w){
 if(!Array.isArray(w.farmers)||!w.farmers.length)return null
 const ids=new Set()
 for(const p of w.farmers){
   if(typeof p?.action!=='string'||typeof p.assignment!=='string')return null
   if(p.action!==serving||p.assignment!==serving||p.absent)continue
   const h=storeHome(w,p)
   if(!h)return null
   ids.add(h.id)
 }
 return ids
}
