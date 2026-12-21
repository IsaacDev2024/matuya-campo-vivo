import {curlyHair,cutHair,threads,placket,pocket,bib,ruana,wovenBand,waistband,face,neck,shirtBody,sleeve,shoe,sole,clothSkirt,armSkin,legSkin,boot,fitLimb,drape} from './cuerpo.js'
import {stature} from './medidas.js'
import {fieldPose} from './pisada.js'
import {gestures,usesHands} from './gestos.js'
import * as T from 'three'

// Geometrías compartidas. El uid mantiene la paleta al cambiar de hogar u ocupación.
const ball=new T.SphereGeometry(1,16,12),box=new T.BoxGeometry()
const bead=new T.SphereGeometry(1,9,5)
const curve=(points,segments=16)=>new T.LatheGeometry(points.map(([x,z])=>new T.Vector2(x,z)),segments).rotateX(Math.PI/2)
const tube=curve([[0,-.5],[.92,-.5],[1,-.44],[1,.44],[.92,.5],[0,.5]])
const crown=curve([[0,-.5],[1,-.5],[.94,-.16],[.8,.4],[.71,.49],[.22,.4],[0,.37]])
const brim=curve([[0,-.35],[.44,-.37],[.76,-.29],[.97,.17],[1,.4],[.96,.47],[.75,.04],[.44,-.02],[0,0]],40)
for(const g of [crown,brim])g.userData.woven=true
const visor=curve([[0,.055],[.88,.03],[1,.09],[.96,.51],[.74,.83],[.44,1],[0,1.06]])
const smile=new T.TubeGeometry(new T.QuadraticBezierCurve3(
 new T.Vector3(-.043,-.148,-.075),new T.Vector3(0,-.161,-.091),new T.Vector3(.043,-.148,-.075)),10,.0047,5,false)
const shade=new T.MeshBasicMaterial({color:0x28201b,transparent:true,opacity:.19,depthWrite:false})
const circle=new T.CircleGeometry(1,22)
const glasses=new T.TorusGeometry(.048,.005,6,24).rotateX(Math.PI/2)
const materials=new Map()
const shirts=[0xb94835,0x226e75,0xe99a21,0x3562a0,0x875587,0x48835b,0xbb5670,0xede4ce]
export const signature=r=>[r.uid,r.sex,r.age<18?r.age:r.age>=60?'mayor':'adulto'].join('/')
export function appearance(r){
 const n=Number((r.uid||'C0').slice(1))*37+(r.uid?.startsWith('R')?7:0)
 const age=r.age??35,baby=age<2,child=age<12,teen=age<18,elder=age>=60,f=r.sex==='F'
 const skin=[0xa15d3b,0xc28052,0xdf9f70,0x874d34,0xc9875d][n%5]
 const hair=elder?[0xe2dacc,0x9c9894,0xc4b8a3][n%3]:[0x2b211e,0x4f3022,0x372420][n%3]
 const shirt=shirts[n%8],trim=shirts[(n+3)%7],pants=[0x25425c,0x394336,0x433749][n%3]
 const id=Number(r.uid?.slice(1)||0)
 const style=(id+Math.floor(n/19)+(r.uid?.startsWith('R')?1:0))%7
 const build=(n*13+Math.floor(id/5))%9
 const hat=baby?0:child?(id%4===0?2:0):[0,1,2,0,3,0,1][style]
 const curls=(style===0||style===5)&&!baby
 const width=.87+.036*build
 const weave=0xefe1bc
 const skirt=f&&!baby&&n%3!==1
 const scale=new T.Vector3()
 scale.setScalar(baby?.56:age<6?.46+.036*age:child?.63+.017*(age-6):teen?.82+.022*(age-12):elder?.92:f?.966:1.02)
 if(!baby){
   scale.x*=width
   scale.y*=.92+.022*build
   scale.z*=.94+.021*((n+1)%7)
 }
 return {n,id,age,baby,child,teen,elder,f,skin,hair,shirt,trim,pants,style,hat,curls,build,weave,skirt,scale}
}
export function character(r,portrait=false,field=false,batched=false){
 const flex=[]
 const {n,id,age,baby,child,teen,elder,f,skin,hair,shirt,trim,pants,style,hat,curls,build,weave,skirt,scale}=appearance(r)
 const root=new T.Group(),body=new T.Group(),legs=[],arms=[],knees=[],elbows=[],feet=[]
 const shadow=new T.Mesh(circle,shade)
 shadow.scale.set(.285,.162,1);shadow.position.z=.006;root.add(shadow)
 root.add(body);root.userData.uid=r.uid
 const part=(parent,g,c,x,y,z,w,d,h)=>{
   const key=c+(g.userData.woven?0x1000000:g.userData.hair?0x2000000:0)
   if(!materials.has(key)){
     const m=new T.MeshStandardMaterial({color:c,roughness:g.userData.hair?.67:.9})
     if(g.userData.woven||g.userData.hair)threads(m,!!g.userData.hair)
     materials.set(key,m)
   }
   const o=new T.Mesh(g,materials.get(key))
   o.position.set(x,y,z);o.scale.set(w,d,h);parent.add(o);return o
 }
 const globe=(parent,c,x,y,z,s,w=s,h=s)=>part(parent,field&&s<=.079?bead:ball,c,x,y,z,s,w,h)
 let caneStick,helmet
 let hem,throat
 const shawl=!teen&&style===1
 const head=new T.Group()
 head.position.set(0,-.013,.873)
 head.scale.setScalar(baby?1.46:age<6?1.19:child?1.04:teen?.93:.885)
 body.add(head)
 part(head,face,skin,0,0,0,1,1,1).name='rostro'
 const hairStart=head.children.length
 if(baby)globe(head,hair,0,.027,.135,.145,.137,.067)
 else part(head,curls?curlyHair:cutHair,hair,0,0,0,1,1,1)
 if(f&&!baby){
   globe(head,hair,0,.12,.008,.165,.085,.18)
   if(!child&&id%3===0)globe(head,hair,0,.187,.111,.103)
   else if(!child&&id%3===1)for(let j=0;j<5;j++)
     globe(head,hair,.12+j*.014,.123-j*.044,.046-.056*j,.075-j*.006)
   else globe(head,hair,0,.116,-.056,.18,.105,.172)
 }
 const hairdo=head.children.slice(hairStart)
 const eyes=new T.Group(),iris=new T.Group()
 eyes.add(iris)
 head.add(eyes)
 for(const k of [-1,1]){
   globe(head,skin,k*.145,.001,-.012,.024,.031,.044)
   if(portrait)globe(head,0x974b36,k*.159,-.014,-.011,.009,.014,.028)
   globe(eyes,0xfff0df,k*.059,-.135,.002,.031,.011,.016)
   globe(iris,0x37221b,k*.059,-.145,.002,.013,.006,.015)
   globe(iris,0xfffaf6,k*.059-.004,-.151,.008,.004)
   if(f&&!baby)globe(head,0xecbb5e,k*.167,-.022,-.045,.012,.013,.021)
   if(f&&child&&!baby){
     globe(head,hair,k*.161,.06,.035,.077)
     globe(head,trim,k*.136,.029,.081,.039)
   }
   if(portrait){
     globe(head,hair,k*.06,-.143,.042,.038,.011,.0075).rotation.y=k*.11
     if(elder){
       for(const z of [.072,.085])globe(head,0x885536,k*.041,-.137,z,.044,.003,.002)
     }
   }
 }
 if(portrait){
   globe(head,skin,0,-.151,-.006,.017,.016,.045).rotation.x=-.16
   globe(head,skin,0,-.165,-.034,.022,.025,.019)
   globe(head,skin,0,-.146,-.092,.028,.008,.007)
   part(head,smile,0x753b2d,0,0,0,1,1,1)
   if(elder&&!f)globe(head,hair,0,-.153,-.054,.07,.014,.015)
 }
 if(!teen&&!f&&style%3===0){
   globe(head,elder?0xb1a99e:hair,0,-.052,-.119,.125,.106,.077)
   globe(head,skin,0,-.132,-.067,.072,.022,.036)
 }
 if((elder&&id%2===0)||style===5&&!child){
   for(const k of [-1,1]){
     part(head,glasses,0x3a2822,k*.062,-.165,0,1,1,.84)
   }
   part(head,box,0x433a30,0,-.16,.013,.044,.019,.012)
 }
 const hatStart=head.children.length
 if(hat===2){
   globe(head,trim,0,-.004,.117,.183,.173,.128)
   globe(head,shirt,0,-.17,.091,.146,.127,.018)
   globe(head,shirt,0,0,.239,.026)
 }else if(hat===3){
   part(head,tube,0xdcc99c,0,0,.147,.252,.265,.031)
   part(head,tube,0x443827,0,0,.195,.164,.168,.102)
   for(const z of [.163,.214,.248])part(head,tube,weave,0,0,z,.166,.17,.018)
 }else if(hat===1){
   part(head,brim,0xe8b75f,0,.01,.15,.359,.32,.068)
   part(head,crown,0xf5ce80,0,.01,.22,.188,.186,.14)
   part(head,tube,0x69432a,0,.01,.183,.192,.187,.036)
 }
 const hats=head.children.slice(hatStart)
 function protection(riding){
   const on=riding==='Moto'
   if(!on&&!helmet)return
   if(on&&!helmet){
     helmet=new T.Group();helmet.name="casco";head.add(helmet)
     const coat=n%2?0x214853:0x923c28
     globe(helmet,hair,0,.094,.007,.17,.089,.133)
     part(helmet,visor,coat,0,.009,.041,.207,.203,.209)
     part(helmet,tube,0x20272d,0,.009,.066,.211,.205,.025)
     part(helmet,tube,0xf7c055,0,.009,.086,.208,.206,.017)
     globe(helmet,0x25323c,0,-.173,.079,.187,.089,.018)
     for(const k of [-1,1]){
       globe(helmet,coat,k*.171,.025,.001,.041,.131,.116)
       globe(helmet,0xfbd676,k*.209,-.007,.028,.008,.044,.041)
       part(helmet,box,0x292a2b,k*.123,-.068,-.119,.022,.052,.166).rotation.y=k*.52
     }
     globe(helmet,0x25262b,0,-.08,-.174,.103,.024,.022)
   }
   helmet.visible=on
   for(const h of hats)h.visible=!on
   for(const h of hairdo)h.visible=!on
 }
 if(baby){
   // Bebé arropado sobre una colchoneta, sin marcha ni postura adulta.
   globe(body,0xf5ebcc,0,.01,.48,.246,.197,.35)
   for(const k of [-1,1]){
     part(body,box,shirt,0,-.166,.51+k*.07,.389,.05,.107).rotation.y=k*.34
     globe(body,skin,k*.151,-.129,.695,.052)
   }
   body.rotation.x=-.55;body.position.set(0,-.27,.002)
   part(root,tube,trim,0,0,.038,.31,.63,.074)
 }else{
   throat=part(body,neck,skin,0,0,0,1,1,1)
   part(body,shirtBody,shirt,0,0,0,1,1,1)
   part(body,tube,0xeadcc0,0,.001,.703,.085,.079,.023)
   for(const k of [-1,1]){
     part(body,box,0xf4e8ce,k*.037,-.086,.687,.077,.022,.034).rotation.y=-k*.51
   }
   if(field)globe(body,skirt?trim:pants,0,.003,.368,.165,.116,.044)
   if(skirt){
     hem=part(field?root:body,clothSkirt,trim,0,0,field?.52:.387,field?.187:.269,field?.144:.183,.236)
     hem.name='falda'
     part(body,waistband,trim,0,0,0,1,1,1)
   }
   else{
     part(body,waistband,0x573a28,0,0,0,1,1,1)
     part(body,box,0xc19958,0,-.143,.37,.046,.012,.028)
   }
   if(shawl){
     // Ruana de lana con caída sobre los hombros y franjas tejidas.
     part(body,ruana,0x704737,0,0,0,1,1,1)
     part(body,wovenBand,weave,0,0,0,1,1,1)
     part(body,crown,0xbf9d6a,0,0,.703,.112,.101,.047)
   }else if(!teen&&(style===3||style===6)){
     // Delantal o peto con tirantas y bolsillo frontal.
     const fabric=style===3?0x325779:weave
     part(body,bib,fabric,0,-.009,0,1,1,1)
     for(const k of [-1,1])part(body,box,fabric,k*.09,-.108,.65,.033,.025,.106).rotation.x=-.38
     part(body,pocket,trim,0,-.029,-.072,1.49,1,1)
     for(const k of [-1,1])globe(body,0xe0b469,k*.089,-.138,.625,.009)
   }else if(!teen&&style===4){
     part(body,box,0x6e4027,.188,-.035,.397,.161,.19,.166)
     part(body,box,weave,0,-.151,.549,.045,.026,.454).rotation.y=-.737
     part(body,box,0xa36834,.189,-.134,.42,.16,.018,.065)
   }else if(!teen&&style===0){
     for(const k of [-1,1])part(body,box,trim,k*.108,-.107,.548,.109,.079,.324)
     part(body,tube,0x993729,0,0,.707,.143,.157,.054)
   }else if(teen){
     part(body,box,trim,0,.142,.523,.288,.162,.321)
     for(const k of [-1,1])part(body,box,trim,k*.103,-.11,.599,.036,.033,.241)
   }else if(elder){
     part(body,crown,trim,0,0,.64,.244,.184,.143)
     part(body,tube,0xffe4a2,0,0,.576,.246,.186,.022)
   }else if(portrait){
     part(body,placket,shirt,0,-.001,0,1,1,1)
     for(const [z,y] of [[.441,.122],[.51,.116],[.585,.131],[.646,.123]])globe(body,0xffeac4,0,-y,z,.008,.006,.008)
     part(body,pocket,shirt,.08,.013,.005,1,1,1).rotation.z=.36
     part(body,box,trim,.081,-.118,.60,.09,.008,.007).rotation.z=.36
   }
   for(const k of [-1,1]){
     const leg=new T.Group(),arm=new T.Group()
     leg.position.set(k*(field?.061:.087),0,field?.5:.39);root.add(leg);legs.push(leg)
     const knee=new T.Group(),elbow=new T.Group()
     knee.position.z=field?-.238:-.175;leg.add(knee);knees.push(knee)
     elbow.position.z=-.166;arm.add(elbow);elbows.push(elbow)
     const cloth=skirt?skin:pants,boots=!child&&[3,1,4].includes(style)
     if(field){
       const foot=new T.Group()
       foot.position.z=-.227;knee.add(foot);feet.push(foot)
       const trousers=part(leg,legSkin,cloth,0,0,0,1,1,1)
       trousers.name='pierna'
       if(skirt)trousers.scale.x=.912
       flex.push(fitLimb(trousers,knee,batched))
       if(boots){
         part(knee,boot,0x364b3e,0,0,0,1,1,1)
         part(knee,tube,0x967140,0,.005,-.058,.05,.054,.014)
       }
       part(foot,shoe,boots?0x394b3a:0x654733,0,0,0,1,1,1)
       part(foot,sole,0x29231f,0,0,0,1,1,1).userData.sole=true
       if(!boots)for(let j=0;j<2;j++)
         part(foot,box,0xb19a77,0,-.053+j*.022,.021+j*.002,.05,.009,.009)
     }else{
       globe(leg,cloth,0,0,-.078,.071,.072,.129)
       globe(knee,cloth,0,0,0,.058,.064,.061)
       globe(knee,boots?0x324638:cloth,0,.004,-.077,.058,.061,.116)
       if(boots)part(knee,tube,0xac8c53,0,0,-.025,.066,.069,.026)
       globe(knee,0x503427,0,-.031,-.155,.071,.111,.056)
       globe(knee,0x2c201b,0,-.031,-.196,.072,.112,.018)
     }
     arm.position.set(k*.18,0,.654);body.add(arm);arms.push(arm)
     arm.rotation.y=-k*.105
     part(arm,sleeve,shawl?0x704737:shirt,0,0,0,1,1,1)
     if(field){
       const armSurface=part(arm,armSkin,skin,0,0,0,1,1,1)
       armSurface.name='antebrazo'
       flex.push(fitLimb(armSurface,elbow,batched))
       globe(elbow,skin,0,0,-.139,.033,.048,.042)
       for(let j=0;j<4;j++){
         const y=(j-1.5)*.021
         globe(elbow,skin,-k*.007,y,-.174,.022,.014,.034-.004*Math.abs(j-1.2)).rotation.y=k*.36
       }
       globe(elbow,skin,-k*.029,-.033,-.141,.019,.018,.033).rotation.y=k*.42
       part(arm,tube,shawl?weave:trim,0,0,-.135,.063,.069,.01)
     }else{
       globe(elbow,skin,0,0,-.053,.043,.047,.105)
       globe(elbow,skin,0,-.006,-.151,.047,.052,.061)
       globe(elbow,skin,-k*.033,-.034,-.14,.02,.019,.031)
     }
     elbow.rotation.x=-.18
     if(elder&&id%3!==0&&k===1&&field){
       caneStick=new T.Group();caneStick.name="apoyo";root.add(caneStick)
       part(caneStick,tube,0x734427,0,0,.286,.014,.014,.525)
       part(caneStick,tube,0x2d3026,0,0,.017,.019,.019,.034)
       globe(caneStick,0x85512b,0,0,.545,.026,.077,.02)
     }else if(elder&&id%3!==0&&k===1){
       part(elbow,tube,0x6e4228,0,-.011,-.328,.014,.014,.356).rotation.x=.18
       globe(elbow,0x755132,0,-.025,-.156,.023,.082,.022)
     }
   }
 }
 if(field&&!baby){
   body.scale.set(1,1,.938)
   head.position.set(0,-.025,.818)
   const size=age<6?1.42:child?1.19:teen?1.07:1
   head.scale.set(.574*size,.604*size,.415*size)
   // El ancho de la camisa se aplica a la tela y a las inserciones de
   // los hombros. No debe acortar los brazos al extenderlos al frente.
   const fit=new T.Vector3(.705,.706,1)
   for(const o of body.children){
     o.position.multiply(fit)
     if(arms.includes(o)){
       for(const child of o.children)if(child.isMesh)child.scale.multiply(fit)
       for(const child of elbows[arms.indexOf(o)].children){
         child.position.multiply(fit);child.scale.multiply(fit)
       }
     }else o.scale.multiply(fit)
   }
 }
 root.scale.copy(field?stature(scale):scale)
 if(!baby){
   head.scale.x*=1.04-.015*build
   head.scale.z*=.96+.011*build
 }
 // A escala intermedia se dibuja una silueta de dos piezas.
 const miniature=new T.Group()
 part(miniature,tube,shirt,0,0,.37,.19,.17,.72)
 globe(miniature,hair,0,0,.87,.18)
 root.add(miniature);miniature.visible=false
 const stance=field&&!baby?fieldPose({root,body,head,legs,knees,feet,arms,elbows,elder,child,id,n,caneStick,usesHands}):null
 let pose
 function detail(size){
   const close=size>=24||baby
   if(!close&&pose)pose(0,false,null)
   shadow.visible=close;body.visible=close
   for(const leg of legs)leg.visible=close
   miniature.visible=!close
 }
 function animate(clock,moving,running=false,seated=false,working=false,riding=false,action=null,step=null,strength=moving?1:0,crank=0,floor=null){
   if(baby)return
   if(stance){
     protection(riding)
     const blink=(clock+n*191)%(3150+id%7*237)
     const look=clock*.00089+n
     iris.position.x=.006*Math.sin(look*2+.6*Math.sin(look*4))*(riding?.38:1)
     iris.position.z=working?-.003:.0014*Math.sin(look)
     eyes.scale.z=blink<152?.08+.92*Math.abs(1-blink/76):1
     const lean=action==='Ordeñando'&&!moving&&!riding?-.31:0
     throat.rotation.x=lean
     throat.position.set(0,.705*Math.sin(lean),.705*(1-Math.cos(lean)))
     head.position.y=-.025*.706-.126*Math.sin(lean)
     stance.pose(clock,running,seated,working,riding,action,step??0,strength,crank,floor)
   }
   else{
     const phase=(step??clock*(running?.016:elder?.0055:.009))+n
     const stride=strength*Math.sin(phase)*(running?.85:elder?.26:.5)
     const bounce=strength*Math.abs(Math.sin(phase))*(running?.053:.017)
     body.position.z=riding?.12:seated?-.23:bounce
     body.rotation.x=riding?.23:working?.38:seated?.1:running&&moving?.14:elder?.071:.012
     body.rotation.z=stride*.15
     head.rotation.z=clock?Math.sin(clock*.0014+n)*.13:0
     for(let i=0;i<2;i++){
       const cane=elder&&id%3!==0&&i===1
       const f=i===0?stride:-stride
       const lift=strength*Math.max(0,Math.cos(phase)*(i===0?1:-1))
       legs[i].position.z=riding?.51:seated?.16:.39+bounce
       legs[i].rotation.x=riding?-.99+(riding==="Bicicleta"?Math.sin(phase)*(i?1:-1)*.32:0):seated?-1.36:f-lift*(running?.48:.24)
       knees[i].rotation.x=seated?1.38:lift*(running?1.29:.61)
       arms[i].rotation.x=riding?-.95:cane?-.08:seated?-.66:-f*.82
       elbows[i].rotation.x=cane?-.12:running&&moving?-1.15:-.18-Math.abs(f)*.34
     }
   }
   if(action&&!pose)pose=gestures({root,body,head,legs,knees,arms,elbows,part,globe,tube,box,n,age,stance})
   pose?.(clock,moving,riding?null:action)
   if(stance&&hem)drape(hem,legs,riding)
   if(!batched)for(const update of flex)update()
 }
 return {root,body,legs,arms,feet,detail,animate,signature:signature(r)}
}
