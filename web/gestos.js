import * as T from 'three'

// Coordenadas locales del personaje. El frente es −Y y el suelo Z=0.
const hoop=new T.TorusGeometry(.085,.012,6,20)
const up=new T.Vector3(0,0,1)
const kinds=new Map([
 ['Regando','agua'],['Inspeccionando','lupa'],['Revisando','lupa'],
 ['Cosechando','cosecha'],['En la huerta','azada'],['Sembrando','siembra'],
 ['Juego compartido','pelota'],['En la cancha','pelota'],['Explorando','salto']
])
export function gestures({root,body,head,legs,knees,arms,elbows,part,globe,tube,box,n,age}){
 let props,kind,items
 const palm=new T.Vector3(),tip=new T.Vector3(),end=new T.Vector3()
 function setup(name){
   props?.removeFromParent()
   props=new T.Group()
   root.add(props)
   kind=name
   items=[]
   if(kind==='cometa'){
     const kite=new T.Group()
     props.add(kite)
     const colors=[0xe44c3b,0xf7cd41,0x3276af,0x39a586]
     for(let j=0;j<4;j++){
       part(kite,box,colors[j],(j%2?1:-1)*.102,0,(j<2?1:-1)*.102,.203,.016,.203)
     }
     kite.rotation.y=.785
     items.push(part(props,tube,0xe6e5cc,0,0,0,.005,.005,1))
     for(let j=0;j<7;j++)items.push(part(props,box,colors[j%4],0,0,0,.067,.02,.042))
   }else if(kind==='agua'){
     const can=new T.Group()
     props.add(can)
     part(can,tube,0x26897c,0,0,-.119,.093,.093,.148)
     part(can,hoop,0x82c6b1,0,0,-.051,1,1,1).rotation.y=Math.PI/2
     part(can,tube,0x55ada6,0,-.158,-.096,.017,.017,.232).rotation.x=1.12
     globe(can,0xb6d7d1,0,-.26,-.043,.038,.022,.038)
     for(let i=0;i<13;i++)items.push(globe(props,0x8edbff,0,0,0,.009,.01,.019))
   }else if(kind==='lupa'){
     part(props,tube,0x704426,0,0,.055,.014,.014,.13)
     part(props,hoop,0xd3a33d,0,0,.2,1,1,1).rotation.x=Math.PI/2
     globe(props,0x88cfda,0,0,.2,.068,.009,.068)
   }else if(kind==='pelota'){
     globe(props,0xffe6a1,0,0,0,.125)
     for(let i=0;i<6;i++)globe(props,0x24585b,.11*Math.cos(i*1.047),.11*Math.sin(i*1.047),0,.033)
     globe(props,0xc63b29,0,0,.11,.041)
   }else if(kind==='azada'){
     part(props,tube,0x9e622e,0,0,.04,.016,.016,.73)
     part(props,box,0x45565a,0,-.04,-.315,.136,.112,.026)
   }else if(kind==='cosecha'||kind==='siembra'){
     part(props,tube,0xb57132,.42,-.19,.096,.168,.168,.174)
     part(props,hoop,0xe4b873,.42,-.19,.18,2,2,1)
     for(let i=0;i<6;i++)globe(props,0xe8ac35,.42+.09*Math.cos(i),-.19+.09*Math.sin(i),.19,.041,.042,.067)
     items.push(globe(props,0xffce48,0,0,0,.038,.037,.068))
   }
 }
 function hand(){
   palm.set(0,0,-.15).applyMatrix4(elbows[0].matrix).applyMatrix4(arms[0].matrix).applyMatrix4(body.matrix)
 }
 return (clock,moving,action)=>{
   const name=action==='Explorando'&&age>=5?['cometa','pelota','salto'][n%3]:kinds.get(action)
   head.rotation.x=0
   if(props)props.visible=false
   if(!name||age<2||moving&&name!=='pelota'&&name!=='salto'&&name!=='cometa')return
   if(name!==kind)setup(name)
   props.visible=true
   const cycle=(clock/1750+n*.037)%1,phase=cycle*2*Math.PI
   const bend=(1-Math.cos(phase))*.5
   if(kind==='cometa'){
     arms[0].rotation.x=-1.74-.12*Math.sin(phase)
     elbows[0].rotation.x=-.49
     elbows[0].updateMatrix();arms[0].updateMatrix();body.updateMatrix();hand()
     const kite=props.children[0]
     kite.position.set(-.85+.28*Math.sin(phase*.5),-.64,2.04+.18*bend)
     kite.rotation.z=.3*Math.sin(phase)
     tip.copy(kite.position).sub(palm)
     const line=items[0]
     line.position.copy(palm).addScaledVector(tip,.5)
     line.scale.z=tip.length()
     line.quaternion.setFromUnitVectors(up,tip.normalize())
     for(let j=1;j<items.length;j++){
       items[j].position.copy(kite.position).add(end.set(-j*.041,.02*j,-.27-.067*j+.04*Math.sin(phase-j*.56)))
       items[j].rotation.y=.56*Math.sin(phase-j*.5)
     }
     return
   }
   if(kind==='pelota'){
     // Dos arcos de vuelo con contacto en el suelo a mitad de ciclo.
     const u=cycle*2%1
     props.position.set(.105,-.25-.62*bend,.127+4*u*(1-u)*(moving?.15:.34))
     props.rotation.x=phase*2
     if(!moving){
       legs[1].rotation.x=-.8*Math.max(0,Math.cos(phase))
       knees[1].rotation.x=.47*Math.max(0,-Math.sin(phase))
       arms[0].rotation.x=.32*Math.cos(phase)
       arms[1].rotation.x=-arms[0].rotation.x
     }
     return
   }
   if(kind==='salto'){
     if(!moving){
       const u=Math.max(0,(cycle-.22)/.78),jump=4*u*(1-u)
       body.position.z=.13*jump
       for(let i=0;i<2;i++){
         legs[i].position.z+=.13*jump
         knees[i].rotation.x=.55*jump
         legs[i].rotation.x=-.28*jump
         arms[i].rotation.x=-.25-1.18*jump
       }
     }
     return
   }
   const squat=kind==='agua'?.04:kind==='lupa'?.18:.33*bend
   body.position.z=-squat*.4
   body.rotation.x=.18+squat+.26*bend
   head.rotation.x=.13*bend
   body.rotation.z=kind==='cosecha'?.45*Math.sin(phase):.09*Math.sin(phase)
   for(let i=0;i<2;i++){
     legs[i].position.z-=squat*.4
     legs[i].rotation.x=-2.5*squat
     knees[i].rotation.x=5*squat
     arms[i].rotation.x=kind==='agua'?-.74:kind==='lupa'?-1.23:-.98+.56*bend
     elbows[i].rotation.x=kind==='lupa'?-.64:-.43+.31*bend
   }
   elbows[0].updateMatrix();arms[0].updateMatrix();body.updateMatrix();hand()
   if(kind==='agua'){
     const can=props.children[0]
     can.position.copy(palm);can.rotation.x=.22+bend*.62
     tip.set(0,-.26,-.043).applyQuaternion(can.quaternion).add(palm)
     items.forEach((drop,i)=>{
       const u=(cycle*4+i/13)%1
       drop.visible=bend>.21
       drop.position.set(tip.x+.042*u*Math.sin(i*3),tip.y-.26*u,tip.z*(1-u*u)+.014)
     })
   }else if(kind==='azada'){
     end.set(palm.x,-.7,.03+.33*(1-bend)).sub(palm)
     props.position.copy(palm)
     props.quaternion.setFromUnitVectors(up,end.clone().normalize().negate())
     props.scale.z=end.length()/.315
   }else if(kind==='lupa'){
     props.position.copy(palm);props.rotation.x=.3*Math.sin(phase)
   }else{
     const grain=items[0]
     grain.position.copy(palm)
     if(kind==='siembra'){
       const u=cycle*3%1
       grain.scale.setScalar(.018)
       grain.position.z*=1-u*u
       grain.position.y-=.18*u
     }else if(cycle>.5){
       const u=(cycle-.5)*2
       grain.position.lerp(end.set(.42,-.19,.22),u)
       grain.position.z+=.3*Math.sin(Math.PI*u)
     }else grain.visible=false
     if(kind==='cosecha')grain.visible=cycle>.5
   }
 }
}
