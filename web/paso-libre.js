import {parkingPosts} from './ruta-vial.js'

// Ajustes exclusivamente visuales. Nunca escribe en /live ni modifica una
// posición recibida. La cuadrícula fina existe solo alrededor de un obstáculo.
const offsets=[]
for(let ring=1;ring<=52;ring++){
 const r=ring<=16?ring*.04:.64+(ring-16)*.09
 const count=ring<=6?16:32
 for(let i=0;i<count;i++){
   const angle=i*2*Math.PI/count
   offsets.push([r*Math.sin(angle),-r*Math.cos(angle),r,i*32/count])
 }
}
const distance=(a,b)=>Math.hypot(b[1]-a[1],b[2]-a[2])

// A* local y acotado. Nunca se usa para elegir destino, tarea o velocidad
// de la simulación. Las aristas diagonales también pasan el barrido completo.
function around(world,a,b,step){
 const goal=(x,y)=>Math.hypot(x-b[1],y-b[2])
 const span=distance(a,b),max=span+7.5
 const open=[{i:0,j:0,x:a[1],y:a[2],cost:0,score:0}]
 const costs=new Map([[0,0]])
 for(let visit=0;visit<480&&open.length;visit++){
   let best=0
   for(let k=1;k<open.length;k++)if(open[k].score<open[best].score)best=k
   const p=open[best],tail=open.pop()
   if(best<open.length)open[best]=tail
   if(costs.get(p.i*512+p.j)<p.cost)continue
   if(p.parent&&!world.crossing(p.x,p.y,b[1],b[2])){
     const path=[b]
     for(let q=p;q;q=q.parent){
       const end=path[path.length-1]
       if(q.parent&&!world.crossing(q.parent.x,q.parent.y,end[1],end[2]))continue
       path.push([0,q.x,q.y])
     }
     return path.reverse()
   }
   for(let dx=-1;dx<=1;dx++)for(let dy=-1;dy<=1;dy++){
     if(!dx&&!dy)continue
     const i=p.i+dx,j=p.j+dy,key=i*512+j
     const cost=p.cost+step*(dx&&dy?Math.SQRT2:1)
     if(cost>=(costs.get(key)??Infinity)-1e-6)continue
     const x=a[1]+i*step,y=a[2]+j*step,left=goal(x,y)
     if(cost+left>max||world.crossing(p.x,p.y,x,y))continue
     // Tras una demora larga, priorizar el destino para no agotar la
     // búsqueda en la primera manzana del desvío.
     const score=cost+left*(span>5?1.35:1)
     costs.set(key,cost)
     open.push({i,j,x,y,cost,score,parent:p})
   }
 }
 return null
}

export function walkingSpace(world){
 const traffic=world.routes&&walkingSpace(world.routes)
 const cache=new Map()
 let revision=-1
 // En medio de un puesto puede haber dos salidas igual de cercanas.
 // Favorecer el lado por el que llegaba la persona, sin mover nunca una
 // muestra válida. Recordar una alternativa por dirección solo si se necesita.
 function point(t,x,y,from){
   if(revision!==world.revision){cache.clear();revision=world.revision}
   if(!world.blocked(x,y))return [t,x,y]
   const key=x+','+y
   if(!cache.has(key)){
     let found=null
     for(const [dx,dy,r] of offsets){
       if(world.blocked(x+dx,y+dy))continue
       found={x:x+dx,y:y+dy,r}
       break
     }
     if(cache.size>=2048)cache.clear()
     cache.set(key,found)
   }
   const p=cache.get(key)
   if(!p)return null
   if(!from||!world.crossing(from[1],from[2],p.x,p.y))return [t,p.x,p.y]
   if(!p.options){
     p.options=new Map()
     for(const [dx,dy,r,angle] of offsets){
       if(r>p.r+.36)break
       if(r<p.r||p.options.has(angle)||world.blocked(x+dx,y+dy))continue
       p.options.set(angle,{x:x+dx,y:y+dy,r})
     }
   }
   let out=p,best=Infinity
   for(const q of p.options.values()){
     const score=q.r+.65*Math.hypot(q.x-from[1],q.y-from[2])
     if(score>=best||world.crossing(from[1],from[2],q.x,q.y))continue
     best=score;out=q
   }
   return [t,out.x,out.y]
 }
 function append(path,b,raw=b){
   if(traffic){
     const a=path[path.length-1]
     if(!world.routes.blocked(a[1],a[2])){
       const target=traffic.point(...raw,a)
       if(target&&traffic.append(path,target))return true
     }
   }
   const a=path[path.length-1]
   if(a[1]!==b[1]||a[2]!==b[2]){
     if(world.crossing(a[1],a[2],b[1],b[2])){
       // Una segunda pasada más fina resuelve callejones estrechos.
       const route=around(world,a,b,.25)||around(world,a,b,.08)
       if(!route)return false
       // Repartir el intervalo original entre los vértices del rodeo.
       let length=0
       for(let i=1;i<route.length;i++)length+=distance(route[i-1],route[i])
       let done=0
       for(let i=1;i<route.length-1;i++){
         const p=route[i]
         done+=distance(route[i-1],p)
         p[0]=a[0]+(b[0]-a[0])*done/length
         path.push(p)
       }
     }
   }
   path.push(b)
   return true
 }
 return {point,append,crossing:world.crossing,get revision(){return world.revision}}
}

// Geometría activa de transito.js, obras.js y noche.js.
export function outdoorFurniture(w){
 const rows=[]
 if(w.traffic&&w.lab?.flags?.traffic&&w.lab.flags.mobility)rows.push(...parkingPosts)
 if(w.lab?.flags?.infrastructure&&w.village){
   for(const {x,y,buildPlan} of w.homes){
     if(buildPlan)rows.push({name:'Andamio',x:x+1.04,y,a:.07,b:.56,top:1.12})
   }
   for(const s of w.lab.shifts||[]){
     if(!s.site||s.day!==w.day||s.minutes>=90||w.minute>=720)continue
     const h=w.homes[s.site-1]
     rows.push({name:'Taller',x:h.x,y:h.y-.765,a:.76,b:.08,top:1.1})
   }
   for(const {x,y} of Object.values(w.village.tasks)){
     rows.push({name:'Barrera',x,y,a:.57,b:.06,top:.53})
   }
 }
 for(const {x,y,key,staff} of w.night?.places||[]){
   if(!staff||key!=='cafe'&&key!=='plaza')continue
   rows.push({name:'Puesto nocturno',x,y:y+1.32,a:1.04,b:.24,top:.94})
   for(const sign of [-1,1])rows.push({name:'Poste',x:x+sign,y:y+1.32,a:.04,b:.04,top:2.24})
 }
 return rows
}
