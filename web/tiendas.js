// Una tienda es parte de la vivienda. Se sustituye el vano de la ventana
// derecha por un mostrador hacia el interior. No ocupa ni reserva el patio.
import * as T from 'three'
import {texture} from './superficies.js'

const products={
 oil:{row:0,name:'ACEITE',ink:'#23513a',trim:0x41652e},
 milk:{row:1,name:'LECHE',ink:'#205077',trim:0x3179a4},
 eggs:{row:2,name:'HUEVOS',ink:'#91451e',trim:0xc26424}
}
function signs(){
 return texture(512,512,ctx=>{
   ctx.fillStyle='#fff';ctx.fillRect(0,0,512,512)
   for(const {row,name,ink} of Object.values(products)){
     ctx.save();ctx.translate(0,row*128)
     ctx.fillStyle=ink;ctx.fillRect(0,0,512,128)
     ctx.strokeStyle='#ffdb8b';ctx.lineWidth=4
     ctx.beginPath();ctx.roundRect(12,11,488,106,16);ctx.stroke()
     ctx.font='bold 78px Georgia,serif'
     ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#fff0c7'
     ctx.fillText(name,256,69,380)
     for(const x of [39,473]){
       ctx.beginPath();ctx.arc(x,64,7,0,Math.PI*2);ctx.fill()
     }
     ctx.restore()
   }
 })
}

// Una geometría para todos los locales, sus rótulos y la mercancía.
// Solo se reconstruye al cambiar de producto o abrir o cerrar una tienda.
function batch(){
 const box=new T.BoxGeometry().toNonIndexed()
 const egg=new T.SphereGeometry(.5,8,5).toNonIndexed()
 const bottle=new T.CylinderGeometry(.5,.5,1,8).rotateX(Math.PI/2).toNonIndexed()
 const shoulder=new T.CylinderGeometry(.27,.5,1,8,1,true).rotateX(Math.PI/2).toNonIndexed()
 const panel=new T.PlaneGeometry().rotateX(Math.PI/2).toNonIndexed()
 const position=[],color=[],uv=[],details=[],tint=new T.Color()
 function add(geo,c,x,y,z,w,d,h,row){
   tint.set(c)
   const p=geo.attributes.position,t=geo.attributes.uv
   for(let i=0;i<p.count;i++){
     position.push(x+w*p.getX(i),y+d*p.getY(i),z+h*p.getZ(i))
     color.push(tint.r,tint.g,tint.b)
     if(row==null)uv.push(.5,.125)
     else uv.push(t.getX(i),(3-row+t.getY(i))/4)
   }
 }
 function build(){
   // Los objetos pequeños van al final del mismo buffer. Desde el mapa
   // se dibuja el mueble sin procesar cada botella o cada huevo.
   const g=new T.BufferGeometry()
   g.userData.distant=position.length/3
   for(const draw of details)draw()
   g.setAttribute('position',new T.Float32BufferAttribute(position,3))
   g.setAttribute('color',new T.Float32BufferAttribute(color,3))
   g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
   g.computeVertexNormals()
   return g
 }
 return {add,build,box,bottle,shoulder,egg,panel,details}
}

function openBay(f,b,undo){
 const {left,right,back,top}=f
 const color=new T.Color()
 // Conservar los paños laterales, el fondo y el piso de arriba. Nunca
 // se recorta la puerta. El original se restaura al cerrar el negocio.
 function piece(x,u,y,v,z,w){
   if(u-x>.0001&&v-y>.0001&&w-z>.0001)
     b.add(b.box,color,(x+u)/2,(y+v)/2,(z+w)/2,u-x,v-y,w-z)
 }
 for(const {mesh,i} of f.parts){
   const m=new T.Matrix4()
   mesh.getMatrixAt(i,m);mesh.getColorAt(i,color)
   const e=m.elements,x=e[12]-e[0]/2,u=x+e[0],y=e[13]-e[5]/2,v=y+e[5],z=e[14]-e[10]/2,w=z+e[10]
   const l=Math.max(x,left),r=Math.min(u,right)
   piece(x,l,y,v,z,w)
   piece(r,u,y,v,z,w)
   piece(l,r,back,v,z,w)
   piece(l,r,y,Math.min(v,back),top,w)
   undo.push({mesh,i,m})
   mesh.setMatrixAt(i,new T.Matrix4().makeScale(.0001,.0001,.0001).setPosition(f.x,f.y,0))
   mesh.instanceMatrix.needsUpdate=true
 }
}

function furniture(f,b,good){
 const {s,left,right,face,back}=f
 const x=(left+right)/2,w=right-left,d=back-face
 const {trim,row}=products[good]
 const dark=0x56301f,oak=0xac632e,honey=0xf0ae5d
 function part(c,u,v,z,a,l,h,geo=b.box,label){
   b.add(geo,c,x+u*w,face+v*d,z*s,a*w,l*d,h*s,label)
 }
 part(0x412b24,0,.975,.43,1,.048,.86)
 for(const side of [-1,1]){
   part(dark,side*.47,.5,.43,.06,1,.86)
   part(honey,side*.47,.027,.43,.019,.046,.86)
 }
 part(oak,0,.50,.836,.91,1,.048)
 part(dark,0,.29,.217,.91,.45,.41)
 for(let i=-4;i<=4;i++)part(i%2?0xb86b36:0xc68345,i*.099,.057,.22,.094,.046,.34)
 part(dark,0,.055,.068,.94,.088,.065)
 part(trim,0,.055,.351,.93,.097,.048)
 part(honey,0,.032,.337,.92,.054,.012)
 part(0xd8994b,0,.326,.415,.88,.59,.063)
 part(0xffc374,0,.027,.419,.89,.054,.052)
 part(dark,0,.039,.383,.89,.045,.018)
 part(0xffffff,0,.026,.21,.80,1,Math.min(.18,.23*w/s),b.panel,row)
 // Estante al fondo y mercancía en primer plano. Las piezas identifican
 // el tipo de tienda, sin representar cantidades de inventario o ventas.
 b.details.push(()=>{
   part(oak,0,.817,.622,.91,.34,.042)
   part(honey,0,.645,.632,.91,.034,.025)
   for(let i=-2;i<=2;i++){
     part(i%2?trim:0xf0c582,i*.159,.819,.704,.104,.151,.121)
     part(0xffe7a5,i*.159,.814,.773,.09,.130,.021)
   }
   if(good==='eggs'){
     part(0xab7842,0,.323,.47,.82,.51,.052)
     part(0xf7bd70,0,.089,.487,.84,.04,.05)
     for(let i=0;i<10;i++)part(i%3?0xffebc2:0xe4a563,(i%5-2)*.151,i<5?.218:.424,.528,.119,.19,.103,b.egg)
   }else{
     for(let i=-2;i<=2;i++){
       const u=i*.153,v=i%2?.376:.233,z=.446
       const body=good==='oil'?0xd59c21:0xfffae4
       part(0x885428,u,v,.448,.143,.198,.004,b.bottle)
       part(body,u,v,z+.064,.118,.175,.128,b.bottle)
       part(body,u,v,z+.145,.118,.175,.034,b.shoulder)
       part(trim,u,v,z+.072,.12,.18,.057,b.bottle)
       part(body,u,v,z+.176,.064,.094,.034,b.bottle)
       part(good==='milk'?0x3573ac:0x4b702e,u,v,z+.201,.076,.108,.022,b.bottle)
     }
   }
 })
}

export function shopfronts(scene,grid){
 const mesh=new T.Mesh(new T.BufferGeometry(),new T.MeshStandardMaterial({vertexColors:true,roughness:.84}))
 mesh.userData.detail=true;mesh.receiveShadow=true;mesh.visible=false
 grid.counters=mesh
 scene.add(mesh)
 let last=''
 const undo=[]
 return w=>{
   const homes=w.lab?.flags?.infrastructure&&w.village?w.homes.filter(h=>h.store&&products[h.store.good]&&grid.fronts.has(h.id)):[]
   const key=homes.map(h=>h.id+h.store.good).join(',')
   if(key===last)return
   last=key
   for(const {mesh,i,m} of undo){mesh.setMatrixAt(i,m);mesh.instanceMatrix.needsUpdate=true}
   undo.length=0
   for(const pane of grid.panes)pane.shop=false
   mesh.visible=!!homes.length
   mesh.geometry.dispose()
   if(!mesh.visible){mesh.geometry=new T.BufferGeometry();return}
   const b=batch()
   for(const {id,store,x} of homes){
     const f=grid.fronts.get(id)
     const pane=grid.panes.find(p=>p.id===id&&p.x>=x&&p.z<.9)
     if(pane)pane.shop=true
     openBay(f,b,undo)
     furniture(f,b,store.good)
   }
   mesh.material.map??=signs()
   mesh.geometry=b.build()
 }
}
