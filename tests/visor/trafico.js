// Se ejecuta al final de campo.js solo en el navegador de pruebas.
clearTimeout(timer)
renderer.setAnimationLoop(null)
window.checkTraffic=async ({ticks,networks,sequence,frames})=>{
 const world=grid.physics,install=world.vehicles
 let rows=[]
 world.vehicles=list=>{
   rows=list.map(v=>({...v,c:Math.cos(v.angle),s:Math.sin(v.angle)}))
   install(list)
 }
 // Oráculo independiente del simulador. Separación entre rectángulos
 // orientados y distancia a un círculo para troncos y peatones.
 function overlap(a,b){
   const dx=b.x-a.x,dy=b.y-a.y
   const x=Math.abs(dx*a.c+dy*a.s),y=Math.abs(dy*a.c-dx*a.s)
   if(b.round)return Math.max(0,x-a.a)**2+Math.max(0,y-a.b)**2 < (b.a-.0001)**2
   const cos=b.cos??b.c,sin=b.sin??b.s
   const u=Math.abs(a.c*cos+a.s*sin),v=Math.abs(a.c*sin-a.s*cos)
   return x<a.a+u*b.a+v*b.b-.0001&&y<a.b+u*b.b+v*b.a-.0001&&
     Math.abs(dx*cos+dy*sin)<b.a+u*a.a+v*a.b-.0001&&
     Math.abs(dx*sin-dy*cos)<b.b+u*a.b+v*a.a-.0001
 }
 const contacts={},first={},stats={}
 function note(a,b){
   const k=a.name+' / '+b.name
   contacts[k]=(contacts[k]||0)+1
   first[k]??=[state.tick,a.x,a.y,b.x,b.y]
 }
 function check(a,parked=false){
   stats[a.name]=(stats[a.name]||0)+1
   const collisions=new Set()
   for(const b of world.inspect(a.x,a.y,!parked)){
     if(b.bottom>=a.top||collisions.has(b.name)||!overlap(a,b))continue
     collisions.add(b.name)
     note(a,b)
   }
 }
 // Cada 1/8 de unidad. En cada intersección, giros de ambos sentidos.
 function sweep(lanes){
   const street=[]
   for(const [x,y,kind] of lanes){
     for(const j of kind===2?[1,2,3,5,6,7]:[0,1,2,3,4]){
       const angle=kind===2?j*Math.PI/8:kind*Math.PI/2
       street.push({name:'Vía de auxilio',x:x+(kind===0?j/8:0),y:y+(kind===1?j/8:0),
         a:.6,b:.32,top:.82,c:Math.cos(angle),s:Math.sin(angle)})
     }
   }
   return street
 }
 // Eje y dos rodadas, cada 1/16 de unidad. Un cambio brusco de
 // altura mayor de 10 cm delata un pedestal o una ladera sobre la vía.
 let surfaces=0,maxRise=0
 for(const network of networks)for(const [x,y,kind] of network){
   if(kind===2)continue
   for(const offset of [-.238,0,.238]){
     const a=x+(kind===1?offset:0),b=y+(kind===0?offset:0)
     let old=floor.height(a,b)
     for(let i=1;i<=8;i++){
       const u=a+(kind===0?i/16:0),v=b+(kind===1?i/16:0),z=floor.height(u,v)
       const slope=Math.abs(z-old)
       if(!Number.isFinite(slope)||slope>.1/3.2)throw Error('Escalón en '+u+','+v+' de '+slope)
       maxRise=Math.max(maxRise,slope);surfaces++;old=z
     }
   }
 }
 const layouts=networks.map(sweep)
 let now=0,revision,plan
 const seen=new Set()
 performance.now=()=>now
 for(const [index,tick] of ticks.entries()){
   const res=await fetch('/paso/'+tick)
   state=await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).json()
   if(state.tick!==tick||state.error)throw Error('Estado inválido en '+tick)
   show()
   for(const r of state.traffic?.alerts||[]){
     const f=state.farmers.find(p=>p.uid===r.uid)
     if(f?.action!=='Esperando auxilio'||f.x!==r.x||f.y!==r.y)continue
     const m=agents.get(f.id)
     if(!m?.ready||m.root.userData.indoors||m.unplaced||!m.resting||m.absent)
       throw Error('Falta la persona que espera auxilio en '+tick)
   }
   // Repetir el barrido si se instala una obra o cambia el mobiliario.
   const street=layouts[sequence[index]]
   if(world.revision!==revision||plan!==street){
     plan=street
     for(const part of street)check(part,true)
     revision=world.revision
   }
   const parked=world.parkedList()
   if(parked.size!==(state.traffic?.parked.length||0))throw Error('Faltan vehículos estacionados en '+tick)
   for(const p of parked){
     check({...p,c:p.cos,s:p.sin},true)
     const key=[sequence[index],p.x,p.y,p.a].join()
     if(seen.has(key))continue
     seen.add(key)
     for(const part of street){
       if(Math.abs(p.x-part.x)>1.2||Math.abs(p.y-part.y)>1.2)continue
       if(overlap(part,p)){note(part,p);break}
     }
   }
   const groups=[riders,walkers,Array.from(residents.models())]
   for(let j=0;j<frames;j++){
     const dt=450/frames
     trucks.frame(dt)
     for(const [i,a] of rows.entries()){
       check(a)
       for(const b of rows.slice(0,i))if(overlap(a,b))note(a,b)
     }
     passers.begin()
     const people=[],cycles=[]
     for(const list of groups)for(const m of list)step(m,now,passers,dt,floor,false)
     for(const list of groups)for(const m of list){
       if(!m.ready||m.indoor||m.absent||m.unplaced)continue
       const {x,y}=m.root.position,angle=m.root.rotation.z,scale=m.root.scale
       if(!m.person.riding){
         people.push({name:'A pie',x,y,a:Math.min(.235,.21*scale.x),round:true})
         continue
       }
       // Medidas exteriores del vehículo. La talla de quien conduce
       // solo modifica su postura sobre el asiento.
       const size=m.person.riding==='Moto'?.56:.504
       const rider={name:m.person.riding+' en marcha',x,y,c:Math.cos(angle),s:Math.sin(angle),
         a:.22*size,b:.58*size,top:.8}
       check(rider)
       for(const v of rows)if(overlap(rider,v))note(rider,v)
       for(const v of cycles)if(overlap(rider,v))note(rider,v)
       cycles.push(rider)
     }
     for(const a of rows)for(const b of people){
       if(Math.abs(a.x-b.x)<2&&Math.abs(a.y-b.y)<2&&overlap(a,b))note(a,b)
     }
     for(const a of cycles)for(const b of people){
       if(Math.abs(a.x-b.x)<1&&Math.abs(a.y-b.y)<1&&overlap(a,b))note(a,b)
     }
     now+=dt
   }
 }
 return {alturas:surfaces,desnivelMaximo:maxRise,muestras:ticks.length,cuadros:frames*ticks.length,posiciones:layouts.map(l=>l.length),
   estacionamientos:seen.size,volumenes:stats,contactos:contacts,primeros:first}
}
