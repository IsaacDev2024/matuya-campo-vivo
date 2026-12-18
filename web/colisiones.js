// El observador ocupa un cilindro vertical. Los volúmenes se construyen al crear
// las piezas del mapa, sin depender del zoom, del encuadre o de la cámara.
const radius=.215,body=1.15
const key=(x,y)=>x*4096+y
const cell=x=>Math.floor(x/2)
function add(index,s){
 const reach=Math.hypot(s.a,s.b)+radius
 for(let i=cell(s.x-reach);i<=cell(s.x+reach);i++)
   for(let j=cell(s.y-reach);j<=cell(s.y+reach);j++){
     const k=key(i,j)
     if(!index.has(k))index.set(k,[])
     index.get(k).push(s)
   }
}
function gap(s,x,y){
 const dx=x-s.x,dy=y-s.y
 if(s.round)return Math.hypot(dx,dy)-s.a-radius
 const u=Math.abs(dx*s.cos+dy*s.sin)-s.a
 const v=Math.abs(dy*s.cos-dx*s.sin)-s.b
 return Math.hypot(Math.max(u,0),Math.max(v,0))+Math.min(0,Math.max(u,v))-radius
}
// Barrido de una cápsula por el plano XY. Una caja con esquinas redondeadas
// equivale a dos rectángulos y cuatro círculos. Se comprueba todo el segmento,
// también si la cámara salta varios fotogramas o el poste es muy delgado.
function touches(x,y,dx,dy,r){
 const t=Math.max(0,Math.min(1,-(x*dx+y*dy)/(dx*dx+dy*dy||1)))
 return (x+t*dx)**2+(y+t*dy)**2<r*r
}
function box(x,y,dx,dy,a,b){
 let low=0,high=1
 if(dx===0){
   if(Math.abs(x)>=a)return false
 }else{
   const t=(-a-x)/dx,u=(a-x)/dx
   low=Math.max(low,Math.min(t,u));high=Math.min(high,Math.max(t,u))
 }
 if(dy===0){
   if(Math.abs(y)>=b)return false
 }else{
   const t=(-b-y)/dy,u=(b-y)/dy
   low=Math.max(low,Math.min(t,u));high=Math.min(high,Math.max(t,u))
 }
 return high>low
}
function crosses(s,x,y,u,v){
 const dx=x-s.x,dy=y-s.y
 if(s.round)return touches(dx,dy,u,v,s.a+radius)
 const px=dx*s.cos+dy*s.sin,py=dy*s.cos-dx*s.sin
 const vx=u*s.cos+v*s.sin,vy=v*s.cos-u*s.sin
 const a=s.a,b=s.b
 if(Math.min(px,px+vx)>=a+radius||Math.max(px,px+vx)<=-a-radius||
    Math.min(py,py+vy)>=b+radius||Math.max(py,py+vy)<=-b-radius)return false
 return box(px,py,vx,vy,a+radius,b)||box(px,py,vx,vy,a,b+radius)||
   touches(px-a,py-b,vx,vy,radius)||touches(px-a,py+b,vx,vy,radius)||
   touches(px+a,py-b,vx,vy,radius)||touches(px+a,py+b,vx,vy,radius)
}

// El rayo de la mirada no tiene el grosor del cuerpo. Recortar primero
// a la altura del objeto permite ver por encima de un banco o bajo un techo.
function intercepts(s,eye,dx,dy,dz){
 let lo=0,hi=1
 if(dz===0){
   if(eye.z<=s.bottom||eye.z>=s.top)return false
 }else{
   const a=(s.bottom-eye.z)/dz,b=(s.top-eye.z)/dz
   lo=Math.max(lo,Math.min(a,b));hi=Math.min(hi,Math.max(a,b))
   if(hi<=lo)return false
 }
 const x=eye.x+dx*lo-s.x,y=eye.y+dy*lo-s.y
 const u=dx*(hi-lo),v=dy*(hi-lo)
 if(s.round)return touches(x,y,u,v,s.a)
 return box(x*s.cos+y*s.sin,y*s.cos-x*s.sin,u*s.cos+v*s.sin,v*s.cos-u*s.sin,s.a,s.b)
}

export function collisionWorld(half){
 const trucks=new Map(),parked=new Map(),stalls=new Map()
 let revision=0,history='',presentation=''
 function displays(rows){
   const key=JSON.stringify(rows)
   if(presentation===key)return
   presentation=key;revision++;stalls.clear()
   for(const {name,x,y,a,b,top} of rows){
     add(stalls,{name,x,y,a,b,bottom:0,top,cos:1,sin:0})
   }
 }
 const works=new Map(),fixed=new Map(),fences=new Map(),actors=new Map(),installed=new Set()
 const limit=half?half-6:Infinity
 function piece(name,x,y,a,b,bottom,top,angle=0,round=false){
   if(top<=.205||bottom>2.28)return
   revision++
   add(fixed,{name,x,y,a,b,bottom,top,round,cos:Math.cos(angle),sin:Math.sin(angle)})
 }
 function fence(index,mesh,enabled){
   if(installed.has(index)===enabled)return
   revision++
   if(!enabled){installed.delete(index);return}
   installed.add(index)
   if(mesh.userData.solid)return
   mesh.userData.solid=true
   // Mismas matrices para la malla y para los postes y tramos de colisión.
   const data=mesh.instanceMatrix.array
   for(let k=0;k<mesh.count*16;k+=16){
     const length=Math.hypot(data[k],data[k+1])
     add(fences,{name:'Cerca P'+(index+1),index,x:data[k+12],y:data[k+13],
       a:length/2,b:Math.hypot(data[k+4],data[k+5])/2,cos:data[k]/length,
       sin:data[k+1]/length,bottom:0,top:data[k+14]+data[k+10]/2})
   }
 }
 function people(roots){
   actors.clear()
   for(const g of roots){
     if(g.userData.indoors||g.userData.absent)continue
     const {x,y}=g.position
     add(actors,{actor:g,name:g.userData.uid,x,y,a:.21*g.scale.x,b:0,round:true,bottom:0,top:2.6,mobile:true})
   }
 }
 function sites(rows){
   const key=JSON.stringify(rows.map(({x,y,stage})=>[x,y,stage<.2,stage<1]))
   if(history===key)return
   history=key;revision++
   works.clear()
   for(const {x,y,stage=1} of rows)add(works,{name:stage<1?'Obra':'Vivienda libre',x,y,a:1,b:.85,bottom:0,top:stage<.2?.84:1.95,cos:1,sin:0,mobile:true})
 }
 function vehicles(rows){
   trucks.clear()
   for(const {x,y,angle,name,a=1.04,b=.49,top=1.12} of rows)add(trucks,{x,y,name,a,b,bottom:0,top,cos:Math.cos(angle),sin:Math.sin(angle),mobile:true})
 }
 // Mantener libre la celda de descenso al aparcar. Buscar el borde más
 // próximo sin invadir fachadas ni cambiar las bahías asignadas por el motor.
 function parking(rows){
   parked.clear();parkingRevision++
   return rows.map(({x,y,kind,bay})=>{
     function fits(cx,cy,turn){
       const dx=turn ? .34 : 0,dy=turn?0:.34
       if(crossing(cx-dx,cy-dy,cx+dx,cy+dy))return false
       const a=turn ? .53 : .18,b=turn ? .18 : .53
       for(let i=cell(cx-a);i<=cell(cx+a);i++)for(let j=cell(cy-b);j<=cell(cy+b);j++){
         const nearby=parked.get(key(i,j))
         if(nearby?.some(s=>Math.abs(s.x-cx)<s.a+a&&Math.abs(s.y-cy)<s.b+b))return false
       }
       return true
     }
     let turn=false
     // null identifica el estacionamiento libre. Las grabaciones antiguas
     // sin campo bay y las plazas numeradas ya tienen una posición fija.
     if(bay===null){
       const side=crossing(x,y-.75,x,y+.75)&&!crossing(x-.75,y,x+.75,y)
       // Si la calle es tan estrecha que la moto tapa todo el ancho,
       // buscar una esquina libre dentro del radio de 1,3 de la parada.
       search:for(const [along,lateral] of [[0,.43],[.78,.76],[1.02,.79],[.79,1.02]]){
         for(const across of side?[true,false]:[false,true]){
           for(const d of [lateral,-lateral])for(const h of along?[along,-along]:[0]){
             const u=x+(across?h:d),v=y+(across?d:h)
             if(!fits(u,v,across))continue
             if(along&&crossing(x,y,u,v)&&
                (crossing(x,y,x,v)||crossing(x,v,u,v))&&
                (crossing(x,y,u,y)||crossing(u,y,u,v)))continue
             x=u;y=v;turn=across
             break search
           }
         }
       }
     }
     add(parked,{name:kind+' estacionada',x,y,a:turn ? .53 : .18,b:turn ? .18 : .53,bottom:0,top:.7,cos:1,sin:0,mobile:true})
     return {x,y,kind,turn}
   })
 }
 function vehicle(x,y){
   const k=key(cell(x),cell(y))
   const moving=trucks.get(k),still=parked.get(k)
   if(moving)for(const s of moving)if(gap(s,x,y)<0)return s
   if(still)for(const s of still)if(gap(s,x,y)<0)return s
 }
 function vehicleAt(x,y){return vehicle(x,y)?.name||''}
 function contacts(x,y,visit,includePeople=true){
   const k=key(cell(x),cell(y))
   for(const layer of [fixed,fences,works,stalls,actors,trucks,parked]){
     if(layer===actors&&!includePeople)continue
     const items=layer.get(k)
     if(!items)continue
     for(const s of items){
       if(layer===fences&&!installed.has(s.index))continue
       const d=gap(s,x,y)
       if(d<0)visit(s,d)
     }
   }
 }
 function hit(x,y,z,from,subject){
   if(Math.abs(x)>limit||Math.abs(y)>limit)return 'Límite del mapa'
   let name=''
   contacts(x,y,(s,d)=>{
     if(subject&&s.actor===subject)return
     if(z+1e-5>=s.top||z+body<=s.bottom)return
     // Un transeúnte puede aproximarse al observador. Permitir que se separen.
     if(from&&s.mobile&&gap(s,from.x,from.y)<=d)return
     name=s.name
   })
   return name
 }
 function vertical(x,y,old,next){
   let z=next
   contacts(x,y,s=>{
     if(old>=s.top-1e-5&&next<=s.top)z=Math.max(z,s.top)
     if(old+body<=s.bottom+1e-5&&next+body>=s.bottom)z=Math.min(z,s.bottom-body)
   },false)
   return Math.max(0,z)
 }
 function move(pos,dx,dy,z){
   const count=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.045))
   let obstacle=''
   for(let i=0;i<count;i++){
     for(const [axis,step] of [['x',dx/count],['y',dy/count]]){
       if(!step)continue
       const h=hit(pos.x+(axis==='x'?step:0),pos.y+(axis==='y'?step:0),z,pos)
       if(h)obstacle=h
       else pos[axis]+=step
     }
   }
   return obstacle
 }
 // Solo elementos inmóviles durante la muestra. Un vehículo o el propio
 // peatón no deben cortar el trayecto de los ocho pasos anteriores.
 const scenery=[fixed,fences,works,stalls]
 const screens=[...scenery,parked,trucks]
 const all=[...scenery,parked]
 let parkingRevision=0
 function occluded(eye,target,ignore){
   const dx=target.x-eye.x,dy=target.y-eye.y,dz=target.z-eye.z
   if(!Number.isFinite(dx+dy+dz))return true
   let i=cell(eye.x),j=cell(eye.y)
   const endX=cell(target.x),endY=cell(target.y)
   // Solo las celdas recorridas por el rayo, incluso al hacer clic en el
   // mapa general con una cámara muy alejada.
   const sx=Math.sign(dx),sy=Math.sign(dy)
   const tx=dx?2/Math.abs(dx):Infinity,ty=dy?2/Math.abs(dy):Infinity
   let nextX=dx?((i+(sx>0?1:0))*2-eye.x)/dx:Infinity
   let nextY=dy?((j+(sy>0?1:0))*2-eye.y)/dy:Infinity
   for(;;){
     const k=key(i,j)
     for(const layer of screens){
       const list=layer.get(k)
       if(!list)continue
       for(const s of list){
         if(s.name===ignore||layer===fences&&!installed.has(s.index))continue
         if(intercepts(s,eye,dx,dy,dz))return true
       }
     }
     if(i===endX&&j===endY)return false
     if(i!==endX&&(j===endY||nextX<nextY)){i+=sx;nextX+=tx}
     else{j+=sy;nextY+=ty}
   }
 }
 function blocked(x,y,layers=scenery){
   const k=key(cell(x),cell(y))
   for(const layer of layers){
     const group=layer.get(k)
     if(!group)continue
     for(const s of group){
       if(s.bottom>=body||layer===fences&&!installed.has(s.index))continue
       if(gap(s,x,y)<0)return s.name
     }
   }
   return ''
 }
 function crossing(x,y,u,v,layers=scenery){
   if(x===u&&y===v)return blocked(x,y,layers)
   const left=cell(Math.min(x,u)),right=cell(Math.max(x,u))
   const low=cell(Math.min(y,v)),high=cell(Math.max(y,v))
   for(let i=left;i<=right;i++)for(let j=low;j<=high;j++){
     const k=key(i,j)
     for(const layer of layers){
       const group=layer.get(k)
       if(!group)continue
       for(const s of group){
         if(s.bottom>=body||layer===fences&&!installed.has(s.index))continue
         if(crosses(s,x,y,u-x,v-y))return s.name
       }
     }
   }
   return ''
 }
 const routes={blocked:(x,y)=>blocked(x,y,all),crossing:(x,y,u,v)=>crossing(x,y,u,v,all),
   get revision(){return revision+parkingRevision}}
 return {routes,piece,fence,people,sites,displays,vehicles,parking,vehicle,vehicleAt,hit,vertical,move,
   blocked,crossing,occluded,get revision(){return revision}}
}
