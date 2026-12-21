import * as T from 'three'
import {shape} from './cuerpo.js'
import {profile} from './piezas-rurales.js'
import {loafGeometry,bakeryMouth} from './panaderia.js'
import {units,metresPerUnit} from './medidas.js'

// Medidas en metros. El puesto y la bandeja comparten la misma pieza de pan.
// La bolsa y la lista se traen de casa. Solo el recibo permite mostrar el pan.
const bag=shape([
 [-.408,.012,.007],[-.402,.126,.061,0,.43],[-.381,.144,.063,0,.42],
 [-.308,.158,.07,0,.42],[-.171,.153,.063,0,.38],[-.138,.15,.06,0,.43],
 [-.131,.153,.06,0,.42],[-.131,.146,.054,0,.42],[-.171,.144,.053,0,.38],
 [-.35,.14,.06,0,.46],[-.392,0,0]
],16,.052,true)
const rag=shape([
 [-.053,.005,.004],[-.051,.062,.038,.006,.66],[-.03,.068,.043,0,.5],
 [-.005,.052,.031,0,.51],[.007,.027,.026],[.014,.002,.002]
],12,.14,true)
const glove=shape([
 [-.043,0,0],[-.04,.046,.049,0,.77],[-.01,.061,.069,-.004,.75],
 [.021,.053,.064,0,.78],[.042,.039,.041],[.044,0,0]
],12,.022,true)
const foil=0x918b84,lip=0xc7c6bc,cream=0xffecba,cloth=0xe4e1c7
const steel=0x404c4c

// Algunos gestos siguen en oficios.js. Cuando no hay ingredientes
// las manos se ocupan de la vajilla, sin servir café o comida inexistentes.
export function serviceProp(s){
 if(!s)return
 const task=s.settled&&s.seat?.task
 if(task==='pala'&&s.open)return 'pala'
 if(task==='despacho')return 'lata'
 if(task==='rodillo'||task==='lata')return task
 if(task==='balanza')return 'romana'
 if(task==='registro'||task==='caja')return
 switch(s.job){
 case 'horno':return s.variant===1?'rodillo':'lata'
 case 'compra':case 'pedido':return 'bolsa'
 case 'venta':return s.variant===1?'romana':undefined
 case 'café':case 'comidas':if(s.state!=='ready'||!s.open)return 'vajilla'
 }
}

export function serveHands({root,part,box,tube,head,body,arms,elbows,legs,n,stance}){
 const scale=new T.Vector3().setScalar(units(1)).divide(root.scale)
 const tools=new Map(),position=new T.Vector3(),aim=new T.Vector3(),q=new T.Quaternion()
 const wrists=elbows.map(elbow=>elbow.children.find(o=>o.name?.startsWith('mano ')))
 let visible=null,previousPeel,stroke=0
 function place(i,x,y,z,up=false){
   // El codo se abre al cruzar la mano hacia el otro lado de la bandeja.
   const cross=T.MathUtils.clamp(1-(i?1:-1)*x/.122,0,1.25)
   stance.grasp(i,x,y,z,.66+.256*cross,-.023-.23*cross,-.953+.15*cross)
   elbows[i].updateMatrix();arms[i].updateMatrix();body.updateMatrix()
   if(wrists[i]){
     q.copy(body.quaternion).multiply(arms[i].quaternion).multiply(elbows[i].quaternion).invert()
     aim.set(i?.27:-.27,0,up?-1:1).multiplyScalar(i?1:-1).applyQuaternion(q)
     wrists[i].rotation.z=T.MathUtils.clamp(Math.atan2(aim.y,aim.x),-1.74,1.74)
   }
   return position.set(0,0,-.151).applyMatrix4(elbows[i].matrix).applyMatrix4(arms[i].matrix)
     .applyMatrix4(body.matrix).divide(scale)
 }
 function build(kind){
   const g=new T.Group(),left=new T.Group(),right=new T.Group()
   g.name=kind
   g.scale.copy(scale)
   g.add(left,right)
   left.userData.handIndex=0
   right.userData.handIndex=1
   root.add(g)
   const cube=(group,color,x,y,z,w,d,h)=>part(group,box,color,x,y,z,w,d,h)
   const rod=(group,color,x,y,z,r,h)=>part(group,tube,color,x,y,z,r,r,h)
   const t={g,left,right}
   tools.set(kind,t)
   if(kind==='pala'){
     // Pala corta de mango transversal. Centrar la pieza en el eje que
     // une las dos palmas evita que la tabla se deslice entre los dedos.
     const plate=new T.Group(),buns=new T.Group()
     plate.name='Pala de horno'
     buns.name='Pan en la pala'
     plate.add(buns);g.add(plate)
     t.plate=plate;t.buns=buns
     rod(plate,0x8d4623,0,0,0,.02,.351).rotation.y=Math.PI/2
     rod(plate,0xa56130,0,-.197,0,.018,.394).rotation.x=Math.PI/2
     rod(plate,steel,0,-.336,0,.02,.139).rotation.x=Math.PI/2
     const board=cube(plate,foil,0,-.500,-.003,.346,.272,.012)
     board.name='Hoja de la pala'
     cube(plate,lip,0,-.633,-.002,.34,.008,.011)
     for(const [i,paw] of [left,right].entries()){
       part(paw,glove,0x995b36,0,0,0,1,1,1)
       rod(plate,0x6b311e,(i?1:-1)*.166,0,0,.022,.012).rotation.y=Math.PI/2
     }
     const loaf=loafGeometry(T,profile)
     loaf.userData.crust=true
     for(const x of [-.079,.079])for(const y of [-.055,.055])
       part(buns,loaf,0xfff1d7,x,-.500+y,.003+.48*.041,.069,.041,.041).rotation.z=x*.74
   }else if(kind==='lata'){
     // Bandeja estampada con reborde y cobertores térmicos en ambas asas.
     const plate=new T.Group(),buns=new T.Group()
     plate.name='Bandeja del horno'
     buns.name='Pan en bandeja'
     plate.add(buns);g.add(plate)
     t.plate=plate;t.buns=buns
     cube(plate,foil,0,0,-.023,.416,.266,.006)
     for(const d of [-1,1]){
       cube(plate,lip,d*.205,0,-.009,.006,.266,.028)
       cube(plate,lip,0,d*.13,-.009,.404,.006,.028)
       const paw=d<0?left:right
       part(paw,glove,0x9b4027,0,0,0,1,1,1)
       cube(paw,0xeeb160,0,-.065,0,.073,.009,.015)
     }
     const loaf=loafGeometry(T,profile)
     loaf.userData.crust=true
     for(const x of [-.089,.089])for(const y of [-.055,.055]){
       part(buns,loaf,0xfff4dc,x,y,-.02+.48*.041,.075,.041,.041).rotation.z=x*.65
     }
   }else if(kind==='rodillo'){
     // Retirar restos del rodillo con un paño. El cilindro nace en
     // el mango y gira en la muñeca. No se representa masa si falta grano.
     const handle=(x,r,length,color)=>rod(left,color,x,0,0,r,length).rotation.y=Math.PI/2
     handle(.157,.018,.417,0x8e4725)
     handle(.157,.046,.265,0xd49a59)
     for(const z of [.032,.282])handle(z,.047,.011,0xc08347)
     for(const z of [-.043,.357])handle(z,.022,.014,0x713b22)
     part(right,rag,cloth,0,0,0,1,1,1)
   }else if(kind==='bolsa'){
     part(left,bag,n%2?0x478b85:0xdab875,0,0,0,1,1,1)
     for(const j of [-1,1]){
       const end=cube(left,cream,j*.039,0,-.067,.026,.021,.173)
       end.rotation.y=-.48*j
       cube(left,cream,j*.077,-.061,-.177,.022,.01,.063)
       cube(left,0x944125,0,-.073,-.32+.026*j,.274,.009,.012)
     }
     const list=t.list=new T.Group(),parcel=t.parcel=new T.Group()
     right.add(list,parcel)
     const paper=cube(list,0xfff6dd,.045,0,.064,.105,.004,.149)
     paper.name='Lista'
     for(let i=0;i<5;i++){
       cube(list,i===0?0x31584a:0x817150,.041,.003,.115-i*.02,i===0?.068:.052,.003,.004)
     }
     parcel.name='Pan comprado'
     const loaf=loafGeometry(T,profile)
     loaf.userData.crust=true
     part(parcel,loaf,0xffedcc,-.035,-.027,.039,.074,.041,.041)
     cube(parcel,0xf3cd94,-.035,-.025,.016,.157,.091,.005)
     for(const side of [-1,1]){
       cube(parcel,0xe2b67a,-.035,-.024+side*.042,.029,.154,.006,.028).rotation.x=-.23*side
     }
   }else if(kind==='romana'){
     // Balanza portátil vacía. Revisar la aguja no registra una venta.
     const dial=new T.Group()
     left.add(dial);dial.position.z=-.138
     for(const side of [-1,1])rod(left,steel,side*.038,0,-.035,.006,.08)
     rod(left,steel,0,0,0,.012,.091).rotation.y=Math.PI/2
     rod(dial,0x235251,0,0,0,.09,.044).rotation.x=Math.PI/2
     rod(dial,cream,0,-.023,0,.077,.005).rotation.x=Math.PI/2
     for(let i=-5;i<=5;i++){
       const a=i*.45
       cube(dial,0x263332,.063*Math.sin(a),-.027,.063*Math.cos(a),.003,.003,.013).rotation.y=a
     }
     cube(dial,0xae3625,0,-.029,.023,.006,.003,.057)
     rod(dial,steel,0,-.032,0,.009,.007).rotation.x=Math.PI/2
     for(const d of [-1,1])rod(dial,steel,d*.068,0,-.174,.004,.249).rotation.y=-d*.37
     rod(dial,foil,0,0,-.286,.136,.012)
     rod(dial,lip,0,0,-.274,.141,.016)
   }else{
     // Plato vacío sujeto por el borde y paño en la otra mano.
     rod(left,0xe0ae7d,.089,0,0,.105,.016)
     rod(left,0xfff3de,.089,0,.009,.093,.009)
     part(right,rag,cloth,0,0,0,1,1,1)
   }
   return t
 }
 function reset(){
   if(!visible)return
   visible.visible=false;visible=null
   for(const w of wrists)if(w){
     w.rotation.z=0
     w.visible=true
   }
 }
 function animate(kind,clock,s){
   const {g,left,right,plate,buns,list,parcel}=tools.get(kind)||build(kind)
   visible=g;g.visible=true
   // El mitón ya contiene la forma de los dedos. Ocultar solo la piel
   // bajo la protección térmica y descubrirla al cambiar de utensilio.
   if(kind==='lata'||kind==='pala')for(const w of wrists)if(w)w.visible=false
   const time=clock*.001+n*.717
   const wave=Math.sin(time*(1.23+.067*(n%7))),lift=.5+.5*wave
   const hip=legs[0].position.z
   const deal=s.exchange
   const passed=deal?Math.max(0,clock-(deal.start??=clock)):0
   const take=T.MathUtils.smoothstep(passed,270,1190)
   if(kind==='pala'){
     const oven=s.oven
     const inOven=oven?.phase==='baking'
     const loaded=oven?inOven&&(oven.elapsed<6||oven.elapsed>=16):s.state==='ready'&&s.open
     buns.visible=loaded
     if(loaded)for(let i=0;i<buns.children.length;i++)buns.children[i].visible=i<(oven?.count??4)
     // Empujar, comprobar la cocción, retirar y examinar. Sin insumos se
     // limpia la solera vacía. La puerta es fija incluso si cambia la talla.
     const phase=(time/(loaded?7.6:9.8))%1
     const aim=oven?(inOven&&loaded?(oven.elapsed===5||oven.elapsed===16?.988:.47):
       .029+.019*wave):
       T.MathUtils.smoothstep(phase,.06,.32)-T.MathUtils.smoothstep(phase,.62,.88)
     // El minuto de la tanda determina el sentido, no la velocidad del brazo.
     // Entre lecturas conservar el recorrido y detenerlo al pausar.
     const dt=clock-previousPeel
     stroke=oven&&dt>=0&&dt<=250?stroke+T.MathUtils.clamp(aim-stroke,-dt*.0021,dt*.0021):aim
     previousPeel=clock
     const push=stroke
     const check=Math.sin(Math.PI*push)
     const dist=.179+.291*push
     const z=(bakeryMouth.z-root.position.z)*metresPerUnit+.033+.023*(1-push)+.011*check
     body.rotation.set(.022+.144*push,0,0)
     body.position.set(0,0,-.375*body.scale.z).applyQuaternion(body.quaternion)
     body.position.z+=hip
     for(const [i,paw] of [left,right].entries()){
       paw.position.copy(place(i,(i?1:-1)*.119*scale.x,-dist*scale.y,z*scale.z,true))
     }
     plate.position.lerpVectors(left.position,right.position,.5)
     head.rotation.set(.155+.081*(1-push)-body.rotation.x,.042*check,.051*wave)
   }else if(kind==='lata'){
     const cashier=s.seat?.task==='despacho'
     const ready=s.state==='ready'&&s.open
     buns.visible=ready&&!s.oven
     const attend=cashier&&s.customers&&(ready||s.serving)
     const offer=attend?(deal?1-take:T.MathUtils.smoothstep(Math.sin(clock*.00118-.63),-.32,.87)):0
     const height=T.MathUtils.lerp(hip+.124+(ready?.065:.044)*lift,1.036*scale.z,offer)
     const y=T.MathUtils.lerp(-.201+.024*(1-lift),-.424*scale.y,offer)
     const roll=ready?.008*wave:.057*Math.sin(time*1.89)
     const half=.211*scale.x
     left.position.copy(place(0,-half,y,height+roll*half,true))
     right.position.copy(place(1,half,y,height-roll*half,true))
     plate.position.lerpVectors(left.position,right.position,.5)
     plate.quaternion.setFromUnitVectors(aim.set(1,0,0),position.subVectors(right.position,left.position).normalize())
     plate.rotateX(ready||attend?.017*wave:-.28+.18*wave)
     head.rotation.x=attend?.092-.071*offer:.225-.149*lift
     head.rotation.z=.092*Math.sin(time*.91)
   }else if(kind==='rodillo'){
     left.position.copy(place(0,-.151*scale.x,-.217,hip+.127,true))
     left.rotation.x=wave*.91
     const anchor=left.position
     right.position.copy(place(1,(anchor.x+.193+.067*Math.sin(time*4.9))*scale.x,
       anchor.y*scale.y,(anchor.z+.088)*scale.z))
     head.rotation.x=.235+.037*wave
     head.rotation.z=.097*Math.sin(time*4.9)
   }else if(kind==='bolsa'){
     left.position.copy(place(0,-.196,-.105-.035*lift,hip+.046+.032*lift))
     left.rotation.z=.82+.07*wave
     const received=s.order==='served'||s.order==='collected'
     parcel.visible=received&&s.job==='pedido'
     list.visible=!parcel.visible
     if(parcel.visible){
       const back=s.order==='collected'?1:take
       right.position.copy(place(1,(.056+.142*back)*scale.x,(-.577+.295*back)*scale.y,
         (1.062+.128*Math.sin(back*Math.PI)-.036*back)*scale.z,true))
       right.rotation.set(.08*back,.015*wave,-.51*back)
       head.rotation.x=.135+.145*back
       head.rotation.z=.162*back
       return
     }
     const task=s.seat?.task
     const order=task==='pedir'&&s.attended
     const ask=order?T.MathUtils.smoothstep(Math.sin(clock*.00118),-.37,.92):0
     const read=order?1-ask:T.MathUtils.smoothstep(Math.sin(time*.79),.44,.89)
     // Esperar con el brazo abajo, consultar la lista y darle la vuelta
     // para enseñarla. La presencia de un cliente no garantiza un pago.
     right.position.copy(place(1,.109+.046*(1-read)-.073*ask,
       -.137-.079*read-.13*ask,hip+.074+.127*read+.157*ask))
     right.rotation.set(-.45-.36*(1-read)+.56*ask,.075*wave,-.38+.37*ask)
     head.rotation.x=.206*read+.028*Math.sin(time*4)*ask
     head.rotation.z=.27*read+.067*wave
   }else if(kind==='romana'){
     const y=-.215-.012*wave,z=hip+.256+.022*lift
     left.position.copy(place(0,-.04,y,z))
     right.position.copy(place(1,.057,y,z-.138*scale.z-.059*lift))
     head.rotation.x=.203+.08*lift
     head.rotation.z=-.13+.115*wave
   }else{
     left.position.copy(place(0,-.076*scale.x,-.211,hip+.115+.01*lift,true))
     const target=left.position
     const x=target.x+.105+.039*Math.sin(time*5.4),y=target.y+.035*Math.cos(time*5.4)
     right.position.copy(place(1,x*scale.x,y*scale.y,(target.z+.064)*scale.z))
     head.rotation.x=.258
     head.rotation.z=-.162+.041*wave
   }
 }
 return {reset,animate}
}
