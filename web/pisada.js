import {cycleScale,walkCycle,cycleSize as dim,hipOnBike} from './medidas.js'

const TAU=2*Math.PI
const thigh=.238,calf=.227,ankle=.043
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x))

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
 }else m.phase=((m.phase||0)+Math.min(d*TAU/length,dt*.014))%TAU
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
 const u=2*t-1
 const lift=u>0?Math.sin(u*Math.PI)*strength:0
 out.y=t<.5?stride*(4*t-1):stride*(1-2*u*u*(3-2*u))
 out.z=ankle+(running?.137:.072)*lift
 out.pitch=.19*lift*Math.cos(u*Math.PI)
 return out
}

export function pelvisHeight(cycle,stride){
 const step=((cycle*2)%1*2-1)*stride
 return ankle+Math.sqrt(.46**2-step*step)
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
   axis.copy(target).normalize()
   bend.set(x,y,z)
   bend.addScaledVector(axis,-bend.dot(axis)).normalize()
   const along=(length*length-width*width+d*d)/(2*d)
   bend.multiplyScalar(Math.sqrt(Math.max(0,length*length-along*along))).addScaledVector(axis,along)
   end.copy(axis).multiplyScalar(d).sub(bend)
   a.quaternion.setFromUnitVectors(down,bend.normalize())
   q.setFromUnitVectors(down,end.normalize())
   b.quaternion.copy(a.quaternion).invert().multiply(q)
   return q
 }
}

export function fieldPose({root,body,head,legs,knees,feet,arms,elbows,elder,child,id,n,caneStick,usesHands}){
 const from=elder?.76:1
 const reach=joints(root),goal=root.position.clone(),inverse=root.quaternion.clone()
 function grasp(i,x,y,z){
   const arm=arms[i]
   goal.set(x,y,z).sub(body.position).applyQuaternion(inverse.copy(body.quaternion).invert())
   goal.divide(body.scale).sub(arm.position)
   reach(arm,elbows[i],.166,.151,goal,i?.38:-.38,.08,-1)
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
   target.y=y
   target.step=surface(i?.061:-.061,y-.026)
   target.z=z+target.step
   target.pitch=pitch
 }
 function stand(height,adjust){
   // Si un pie baja del andén, flexionar la rodilla que queda arriba.
   // Limitar la altura de la pelvis a la longitud de la pierna extendida.
   if(adjust&&ground){
     height+=(ankleTargets[0].step+ankleTargets[1].step)*.5
     for(const {y,z} of ankleTargets)height=Math.min(height,z+Math.sqrt((thigh+calf-.001)**2-y*y))
   }
   pelvis(body,height)
   for(let i=0;i<2;i++){
     const {y,z,pitch}=ankleTargets[i]
     bendLeg(legs[i],knees[i],feet[i],height,y,z,pitch)
   }
 }
 function plant(height){
   for(let i=0;i<2;i++)support(i,i?.048:-.048,ankle)
   stand(height,true)
 }
 function pose(clock,running,seated,work,riding,action,phase,strength,crank,floor){
   ground=floor
   const cycle=((phase+n)%TAU)/TAU
   const stride=walkCycle*(running?1.27:from)*.25*strength
   const calm=Math.sin(clock*.0029+n)
   const crouch=action==='Atendiendo accidente'&&strength<.1
   const pushing=action?.startsWith('Llevando ')
   const factor=riding?cycleScale(riding):0
   const seat=riding?factor*hipOnBike(riding,root.scale.z)/root.scale.z:seated?.057:crouch?.307:0
   const hip=seat||pelvisHeight(cycle,stride)
   const swing=Math.cos(cycle*TAU)*strength
   body.scale.z=.938+(!riding&&!work&&!crouch?.006*calm*(1-strength):0)
   body.rotation.x=riding?Math.min(.736,.51*factor/root.scale.y):seated?.19:crouch?.43:pushing?.209:work?.28:elder?.092:.015+strength*(running?.15:.046)
   body.rotation.z=seat?0:(pushing?.038:.102)*swing
   body.rotation.y=seat?0:.024*Math.sin(cycle*TAU)*strength+.006*calm*(1-strength)
   if(riding)pelvis(body,hip)
   head.rotation.z=clock?Math.sin(clock*.0014+n)*.087-.56*body.rotation.z:0
   head.rotation.x=-(riding?.24:seated?.14:.55*body.rotation.x)
   head.rotation.y=-.7*body.rotation.y
   for(let i=0;i<2;i++){
     const t=(cycle+i*.5)%1,k=i?1:-1,arm=arms[i],elbow=elbows[i]
     const cane=elder&&id%3!==0&&i===1
     arm.rotation.set(0,-k*.105,0)
     elbow.rotation.set(0,0,0)
     legs[i].position.x=k*.061
     let y,z,pitch=0
     if(riding){
       ride(i,hip,riding,crank,factor,action==='Pasajero')
       continue
     }else if(seated){
       y=child?-.316:-.371;z=ankle
     }else if(crouch){
       y=i?-.297:.23;z=ankle
     }else{
       // Primer medio ciclo en el piso. En el segundo el pie vuelve por
       // delante con una curva suave y algo de flexión en la punta.
       const target=ankleAt(ankleTargets[i],t,stride,strength,running)
       y=target.y;z=target.z;pitch=target.pitch
     }
     support(i,y,z,pitch)
     arm.rotation.x=crouch?-1.16:seated?-.62:cane?-.075:
       -.02-k*swing*(running?.77:.53)+.023*calm
     elbow.rotation.x=crouch?-.3:seated?-.79:cane?-.13:
       -.13-strength*(running?.98:.32)-.061*Math.abs(swing)
   }
   if(!riding)stand(hip,!seated&&!crouch)
   if(caneStick){
     caneStick.visible=!riding&&!seated&&!crouch&&!work&&!usesHands(action)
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
 return {pose,plant,grasp,kick}
}
