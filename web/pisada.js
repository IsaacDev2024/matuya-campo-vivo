import {cycleScale,walkCycle,cycleSize as dim,hipOnBike} from './medidas.js'

const TAU=2*Math.PI
const thigh=.238,calf=.227,ankle=.043
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x))
const resting=new Set(['Descansando','Recuperándose','Recuperándose de una caída','Descanso voluntario',
 'Pausa fisiológica','Siesta','Durmiendo','En reposo','Esperando auxilio','Esperando traslado','Inconsciente'])
export const atRest=action=>resting.has(action)

// Una vuelta representa dos apoyos. Se mide el avance en el suelo después
// de ceder el paso. A velocidades aceleradas se limita la cadencia visual.
export function pace(m,dt,paused){
 if(paused){m.strength??=0;return}
 const riding=m.person.riding
 const d=Math.hypot(m.vx||0,m.vy||0)
 const moving=dt>0&&d>.00004&&d<(riding&&m.packet?.fast?2.122:1.56)
 const length=walkCycle*m.root.scale.y*(m.person.gait==='Corriendo'?1.27:m.look?.elder?.76:1)
 const amount=moving?Math.min(1,1450*d/(dt*length)):0
 const weight=m.strength||0
 m.strength=weight+(amount-weight)*(1-Math.exp(-dt/(moving?48:88)))
 if(!moving)return
 if(riding){
   const roll=d/(dim.wheel*cycleScale(riding))
   m.roll=((m.roll||0)+roll)%TAU
   if(riding==='Bicicleta')m.crank=((m.crank||0)+Math.min(roll/2.35,dt*.016))%TAU
 }else{
   // Al andar despacio también se acorta el paso. Si se dividiera el
   // avance entre una zancada completa, la suela resbalaría sobre el piso.
   m.phase=((m.phase||0)+Math.min(d*TAU/(length*amount),dt*.014))%TAU
 }
}

// Cinemática inversa en el plano de la marcha. El tobillo es el objetivo de
// dos segmentos rígidos. La suela se mantiene horizontal durante el apoyo.
export function bendLeg(leg,knee,foot,hip,y,z,pitch=0){
 const h=hip-z
 const bend=Math.acos(clamp((h*h+y*y-thigh*thigh-calf*calf)/(2*thigh*calf),-1,1))
 const angle=Math.atan2(y,h)-Math.atan2(calf*Math.sin(bend),thigh+calf*Math.cos(bend))
 leg.position.z=hip
 leg.rotation.set(angle,0,0)
 knee.rotation.set(bend,0,0)
 foot.rotation.set(pitch-angle-bend,0,0)
}

// El mismo ciclo se usa en las figuras cercanas y en las del otro lado
// de la plaza. Cambiar de detalle no reinicia ni invierte la pisada.
export function ankleAt(out,t,stride,strength,running){
 if(t<.5||!strength){
   out.y=stride*(4*t-1)
   out.z=ankle
   out.pitch=0
   return out
 }
 // Al caminar, la transferencia del peso ocupa dos breves intervalos.
 // Se apoya la punta al despegar y el talón al aterrizar. Corregir la
 // altura por la forma de la suela evita enterrar la puntera al girar.
 const u=2*t-1,roll=running?0:.09
 const v=clamp((u-roll)/(1-2*roll),0,1)
 const pitch=strength*Math.sin(u*Math.PI)*(.18+.69*Math.cos(u*Math.PI))
 const c=Math.cos(pitch),s=Math.sin(pitch)
 const surface=s<0?ankle*c-.036*s:Math.max(ankle*c+.074*s,.042*c+.095*s,.038*c+.106*s)
 out.y=stride*(1+2*u-4*v*v*(3-2*v))+(s<0?.036:-.074)*(1-c)-ankle*s
 out.z=surface+(running?.132:.058)*strength*Math.sin(Math.PI*v)**2
 out.pitch=pitch
 return out
}

export function pelvisHeight(cycle,stride,running=false){
 // La pelvis baja justo antes del cambio de apoyo y sube al pasar sobre
 // el pie que soporta la carga, con velocidad continua en ambas cumbres.
 const turn=Math.cos(TAU*(cycle+(running?.018:.042)))
 const reach=running?.37+.77*turn*turn:.45+.99*turn*turn
 return ankle+Math.sqrt(.4643**2-reach*stride*stride)
}

// El pivote de los gestos es la pelvis. Mantenerla en el mismo punto al
// inclinar el torso impide que el pecho se separe de las piernas.
function pelvis(body,z){
 body.position.set(0,0,-.375*body.scale.z).applyQuaternion(body.quaternion)
 body.position.z+=z
}

// Triángulo de dos segmentos rígidos en 3D. El polo indica de qué lado
// se flexiona la articulación. Rodillas hacia delante, codos hacia abajo.
// Se reutilizan los vectores mientras esté activo el esqueleto cercano.
function joints(root){
 const vec=()=>root.position.clone()
 const axis=vec(),bend=vec(),end=vec(),down=vec().set(0,0,-1)
 const q=root.quaternion.clone()
 return (a,b,length,width,target,x,y,z)=>{
   const d=clamp(target.length(),Math.abs(length-width)+.0001,length+width)
   if(target.lengthSq()<1e-14)axis.copy(down)
   else axis.copy(target).normalize()
   bend.set(x,y,z)
   bend.addScaledVector(axis,-bend.dot(axis))
   if(bend.lengthSq()<1e-12){
     if(Math.abs(axis.z)<.8)bend.set(-axis.y,axis.x,0)
     else bend.set(0,-axis.z,axis.y)
   }
   bend.normalize()
   const along=(length*length-width*width+d*d)/(2*d)
   bend.multiplyScalar(Math.sqrt(Math.max(0,length*length-along*along))).addScaledVector(axis,along)
   end.copy(axis).multiplyScalar(d).sub(bend)
   a.quaternion.setFromUnitVectors(down,bend.normalize())
   q.setFromUnitVectors(down,end.normalize())
   b.quaternion.copy(a.quaternion).invert().multiply(q)
   return q
 }
}

// Las mezclas actúan sólo sobre articulaciones libres. Pies, herramientas,
// pasamanos y bastón conservan el contacto que resolvió la cinemática inversa.
function transition(head,arms,elbows,cane){
 const bones=[head,arms[0],arms[1],elbows[0],elbows[1]]
 const last=bones.map(b=>b.quaternion.clone())
 const from=last.map(q=>q.clone())
 let time,mode,start
 return (clock,current,holding)=>{
   const changed=mode!==current
   if(!clock||time==null||clock<time||clock-time>180||changed&&time===clock){
     start=null
   }else if(changed){
     start=time
     for(let i=0;i<bones.length;i++)from[i].copy(last[i])
   }
   if(start!=null&&clock-start>=220)start=null
   const u=start==null?1:(clock-start)/220
   const weight=1-u*u*(3-2*u)
   for(let i=0;i<bones.length;i++){
     const q=bones[i].quaternion
     if(weight&&(!i||!holding&&(i%2||!cane?.visible)))q.slerp(from[i],weight)
     last[i].copy(q)
   }
   mode=current
   time=clock
 }
}

export function fieldPose({root,body,head,legs,knees,feet,arms,elbows,elder,child,id,n,caneStick,usesHands}){
 const from=elder?.76:1
 const finish=transition(head,arms,elbows,caneStick)
 const restStep=.023*Math.sin(.9*n),restLean=.018*Math.cos(1.3*n)
 const breath=(elder?.00152:.00174)+.00015*(n%5)
 let previous,sitting=0
 const reach=joints(root),goal=root.position.clone(),inverse=root.quaternion.clone()
 function grasp(i,x,y,z){
   const arm=arms[i]
   goal.set(x,y,z).sub(body.position).applyQuaternion(inverse.copy(body.quaternion).invert())
   goal.divide(body.scale).sub(arm.position)
   // Llevar el codo por fuera de la caja torácica incluso si la mano
   // cruza la línea media. El polo también adelanta el antebrazo.
   reach(arm,elbows[i],.166,.151,goal,i?.86:-.86,-.205,-.77)
 }
 function ride(i,hip,kind,crank,factor,passenger){
   const k=i?1:-1,pedals=kind==='Bicicleta'
   const x=pedals?dim.pedal:dim.peg
   const y=pedals?-k*dim.crank*Math.sin(crank):passenger?-.024:dim.pegY
   const z=pedals?dim.wheel+k*dim.crank*Math.cos(crank)+.0085:dim.pegZ
   const leg=legs[i]
   leg.position.set(k*(pedals?.064:.08),0,hip)
   goal.set(k*x,y,z).multiplyScalar(factor).divide(root.scale)
   goal.y+=.026;goal.z+=ankle
   goal.sub(leg.position)
   const q=reach(leg,knees[i],thigh,calf,goal,k*(pedals?.17:.44),-1,0)
   feet[i].quaternion.copy(q).invert()
   if(passenger)grasp(i,k*.181,-.155,.704)
   else grasp(i,k*dim.grip*factor/root.scale.x,dim.handle*factor/root.scale.y,dim.bar*factor/root.scale.z)
 }
 // La altura de la raíz describe el centro de la persona. En un bordillo
 // el suelo puede ser distinto bajo cada suela. Consultar únicamente para
 // los esqueletos cercanos. Nunca mover la raíz que interviene en colisiones.
 const ankleTargets=legs.map(()=>({y:0,z:0,pitch:0,step:0}))
 const point=root.position.clone()
 let ground=null
 function surface(x,y){
   if(!ground)return 0
   point.set(x*root.scale.x,y*root.scale.y,0).applyQuaternion(root.quaternion).add(root.position)
   return (ground.height(point.x,point.y)-root.position.z)/root.scale.z
 }
 function support(i,y,z,pitch=0){
   const target=ankleTargets[i]
   const x=i?.061:-.061
   target.y=y
   target.step=surface(x,y-.026)
   if(ground){
     // La puntera puede pisar el andén antes de que lo alcance el centro
     // del zapato. La suela rígida se apoya sobre la cota más alta.
     const s=Math.sin(pitch),c=Math.cos(pitch)
     target.step=Math.max(target.step,surface(x,y-.112*c+.033*s),surface(x,y+.041*c+.037*s))
   }
   target.z=z+target.step
   target.pitch=pitch
 }
 function stand(height,adjust){
   // Si un pie baja del andén, flexionar la rodilla que queda arriba.
   // Limitar la altura de la pelvis a la longitud de la pierna extendida.
   if(adjust){
     height+=(ankleTargets[0].step+ankleTargets[1].step)*.5
     for(const {y,z} of ankleTargets)height=Math.min(height,z+Math.sqrt((thigh+calf-.0005)**2-y*y))
   }
   pelvis(body,height)
   for(let i=0;i<2;i++){
     const {y,z,pitch}=ankleTargets[i]
     bendLeg(legs[i],knees[i],feet[i],height,y,z,pitch)
   }
 }
 function plant(height,kneeling=false){
   // En cuclillas el pie trasero se acerca hasta dejar la rodilla justo
   // por encima del piso. No alargar el muslo ni atravesar el pavimento.
   const back=height>=thigh+.05?.048:Math.min(.048,
     Math.sqrt(calf**2-(.05-ankle)**2)-Math.sqrt(thigh**2-(height-.05)**2))
   support(0,kneeling?back:-.048,ankle,kneeling?2.595:0)
   support(1,back,ankle,kneeling?2.595:0)
   stand(height,true)
 }
 function pose(clock,running,seated,work,riding,action,phase,strength,crank,floor){
   ground=floor
   const cycle=((phase+n)%TAU)/TAU
   const stride=walkCycle*(running?1.27:from)*.25*strength
   const calm=Math.sin(clock*breath+n)
   const crouch=(action==='Atendiendo accidente'||action==='Dando primeros auxilios'||action==='Ayudando a un herido')&&strength<.1
   const pushing=action?.startsWith('Llevando ')
   const sleep=action==='Siesta'||action==='Durmiendo'||action==='Inconsciente'
   const dt=clock-previous
   const target=seated&&!riding?1:0
   if(!clock||!(dt>=0&&dt<=180)||riding||crouch||work||!seated&&(strength>.03||usesHands(action)))sitting=target
   else sitting=clamp(sitting+clamp(target-sitting,-dt/520,dt/620),0,1)
   previous=clock
   const sit=sitting*sitting*(3-2*sitting)
   const factor=riding?cycleScale(riding):0
   const seat=riding?factor*hipOnBike(riding,root.scale.z)/root.scale.z:crouch?.307:0
   const hip=seat||(.057*sit+(1-sit)*pelvisHeight(cycle,stride,running))
   const swing=Math.cos(cycle*TAU)*strength
   const idle=seat||work||pushing?0:(1-strength)*(1-sit)
   body.scale.z=.938+(!riding&&!work&&!crouch?.006*calm*(1-strength):0)
   const upright=elder?.092:.015+strength*(running?.15:.046)
   body.rotation.x=riding?Math.min(.736,.51*factor/root.scale.y):crouch?.43:pushing?.209:work?.28:
     upright*(1-sit)+(sleep?.31:.19)*sit+.65*sit*(1-sit)
   body.rotation.z=seat?0:(pushing?.038:.102)*swing
   body.rotation.y=seat?0:.024*Math.sin(cycle*TAU)*strength+(.006*calm+restLean)*idle
   if(riding)pelvis(body,hip)
   const scan=clock*.00087+n
   head.rotation.z=clock&&!sleep?.083*Math.sin(scan)+.143*idle*Math.tanh(2.6*Math.sin(scan*.71+.62*Math.cos(scan*2)))-.56*body.rotation.z:0
   head.rotation.x=sleep?.19:-(riding?.24:seated?.14:.55*body.rotation.x)+.012*calm
   head.rotation.y=sleep?.125*Math.cos(n):-.7*body.rotation.y
   for(let i=0;i<2;i++){
     const t=(cycle+i*.5)%1,k=i?1:-1,arm=arms[i],elbow=elbows[i]
     const cane=elder&&id%3!==0&&i===1
     arm.rotation.set(0,-k*(.215+.119*sit),0)
     elbow.rotation.set(0,0,0)
     legs[i].position.x=k*.061
     let y,z,pitch=0
     if(riding){
       ride(i,hip,riding,crank,factor,action==='Pasajero')
       continue
     }else if(sit){
       y=(child?-.316:-.371)*sit+k*restStep*idle;z=ankle
     }else if(crouch){
       y=i?-.297:.23;z=ankle
     }else{
       const target=ankleAt(ankleTargets[i],t,stride,strength,running)
       y=target.y+k*restStep*idle;z=target.z;pitch=target.pitch
     }
     support(i,y,z,pitch)
     arm.rotation.x=crouch?-1.16:cane&&!sit?-.075:
       (-.016-k*swing*(running?.77:.49)+.023*calm+k*restStep*idle)*(1-sit)-.62*sit
     elbow.rotation.x=crouch?-.3:cane&&!sit?-.13:
       (-.14-strength*(running?.98:.28)-.061*Math.abs(swing))*(1-sit)-.79*sit
   }
   if(!riding)stand(hip,!crouch)
   if(sit&&!usesHands(action)){
     // Al relajarse, los antebrazos descansan a los lados de las rodillas.
     for(let i=0;i<2;i++){
       const k=i?1:-1
       grasp(i,k*.145,-.086-.143*sit,hip+.018+.122*sit)
     }
   }
   if(caneStick){
     caneStick.visible=!riding&&!sit&&!seated&&!crouch&&!work&&!usesHands(action)
     if(caneStick.visible){
       const lift=Math.max(0,-Math.sin(cycle*TAU))*strength
       const u=.18,v=-.097-.052*swing,lean=.107*swing
       const y=v+.545*Math.sin(lean),z=surface(u,y)+.04*lift
       grasp(1,u,v,z+.545*Math.cos(lean))
       caneStick.position.set(u,y,z)
       caneStick.rotation.x=lean
     }
   }
 }
 function kick(u){
   for(let i=0;i<2;i++){
     const t=(u+i*.5)%1
     const push=Math.max(0,Math.cos(TAU*t))**5
     support(i,-.137*push,ankle+.035*push,-.09*push)
     arms[i].rotation.x=.28*Math.cos(TAU*t)
     elbows[i].rotation.x=-.36
   }
   stand(.503,true)
 }
 return {pose,plant,grasp,kick,finish}
}
