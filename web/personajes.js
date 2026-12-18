import {stature} from './medidas.js'
import {fieldPose} from './pisada.js'
import {gestures,usesHands} from './gestos.js'
import * as T from 'three'

// Geometrías compartidas. El uid mantiene la paleta al cambiar de hogar u ocupación.
const ball=new T.SphereGeometry(1,16,12),box=new T.BoxGeometry()
const bead=new T.SphereGeometry(1,9,6)
const curve=(points,segments=24)=>new T.LatheGeometry(points.map(([x,z])=>new T.Vector2(x,z)),segments).rotateX(Math.PI/2)
const tube=curve([[0,-.5],[.92,-.5],[1,-.44],[1,.44],[.92,.5],[0,.5]])
const dress=curve([[0,-.5],[1,-.5],[.98,-.44],[.87,-.21],[.68,.2],[.58,.46],[.54,.5],[0,.5]],32)
const crown=curve([[0,-.5],[1,-.5],[.94,-.16],[.8,.4],[.71,.49],[.22,.4],[0,.37]])
const jacket=curve([[0,-.5],[.94,-.5],[1,-.43],[.93,-.19],[.99,.17],[1,.31],[.94,.39],[.74,.47],[.5,.5],[0,.5]])
const brim=curve([[0,-.35],[.44,-.37],[.76,-.29],[.97,.17],[1,.4],[.96,.47],[.75,.04],[.44,-.02],[0,0]],40)
for(const g of [jacket,dress,crown,brim])g.userData.woven=true
const visor=curve([[0,.055],[.88,.03],[1,.09],[.96,.51],[.74,.83],[.44,1],[0,1.06]])
const smile=new T.TubeGeometry(new T.QuadraticBezierCurve3(
 new T.Vector3(-.042,-.135,-.064),new T.Vector3(0,-.156,-.089),new T.Vector3(.042,-.135,-.064)),12,.005,6,false)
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
export function character(r,portrait=false,field=false){
 const {n,id,age,baby,child,teen,elder,f,skin,hair,shirt,trim,pants,style,hat,curls,build,weave,skirt,scale}=appearance(r)
 const root=new T.Group(),body=new T.Group(),legs=[],arms=[],knees=[],elbows=[],feet=[]
 const shadow=new T.Mesh(circle,shade)
 shadow.scale.set(.285,.162,1);shadow.position.z=.006;root.add(shadow)
 root.add(body);root.userData.uid=r.uid
 const part=(parent,g,c,x,y,z,w,d,h)=>{
   if(!materials.has(c))materials.set(c,new T.MeshStandardMaterial({color:c,flatShading:false,roughness:.9}))
   const o=new T.Mesh(g,materials.get(c))
   o.position.set(x,y,z);o.scale.set(w,d,h);parent.add(o);return o
 }
 const globe=(parent,c,x,y,z,s,w=s,h=s)=>part(parent,field&&s<=.079?bead:ball,c,x,y,z,s,w,h)
 let caneStick,helmet
 const hems=[]
 const head=new T.Group()
 head.position.set(0,-.013,.873)
 head.scale.setScalar(baby?1.46:age<6?1.19:child?1.04:teen?.93:.885)
 body.add(head)
 globe(head,skin,0,0,0,.164,.156,.184)
 const hairStart=head.children.length
 globe(head,hair,0,.022,baby?.126:.079,.18,.158,baby?.086:.145)
 if(curls){
   for(let i=0;i<10;i++){
     const a=i*.628
     globe(head,hair,.142*Math.sin(a),.129*Math.cos(a)+.018,.111+.025*Math.cos(3*a),.074)
   }
   globe(head,hair,0,.025,.158,.157,.153,.108)
 }else if(!baby&&!hat&&!elder){
   globe(head,hair,-.063,-.073,.121,.132,.079,.065).rotation.y=-.24
 }
 if(f&&!baby){
   globe(head,hair,0,.12,.008,.165,.085,.18)
   if(!child&&id%3===0)globe(head,hair,0,.187,.111,.103)
   else if(!child&&id%3===1)for(let j=0;j<5;j++)
     globe(head,hair,.12+j*.014,.123-j*.044,.046-.056*j,.075-j*.006)
   else globe(head,hair,0,.116,-.056,.18,.105,.172)
 }
 const hairdo=head.children.slice(hairStart)
 const eyes=new T.Group()
 head.add(eyes)
 for(const k of [-1,1]){
   globe(head,skin,k*.154,0,-.012,.035,.034,.047)
   globe(eyes,0xfff3e5,k*.061,-.144,.002,.029,.011,.022)
   globe(eyes,0x38211a,k*.061,-.153,.002,.014,.007,.018)
   globe(eyes,0xfffaf6,k*.061-.004,-.161,.009,.004)
   if(f&&!baby)globe(head,0xecbb5e,k*.167,-.022,-.045,.012,.013,.021)
   if(f&&child&&!baby){
     globe(head,hair,k*.161,.06,.035,.077)
     globe(head,trim,k*.136,.029,.081,.039)
   }
   if(portrait){
     globe(head,hair,k*.063,-.144,.044,.036,.009,.008).rotation.y=k*.12
     if(elder){
       for(const z of [.072,.085])globe(head,0x885536,k*.041,-.137,z,.044,.003,.002)
     }
   }
 }
 if(portrait){
   globe(head,skin,0,-.155,-.025,.025,.022,.028)
   part(head,smile,0x753b2d,0,0,0,1,1,1)
   if(elder&&!f)globe(head,hair,0,-.153,-.054,.07,.014,.015)
 }
 if(!teen&&!f&&style%3===0){
   globe(head,elder?0xb1a99e:hair,0,-.066,-.109,.139,.103,.099)
   globe(head,skin,0,-.133,-.057,.074,.025,.039)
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
   part(body,tube,skin,0,0,.735,.077,.075,.13)
   part(body,jacket,shirt,0,0,.54,.172,.132,.374)
   for(const k of [-1,1])globe(body,shirt,k*.149,0,.661,.088,.103,.057)
   part(body,tube,0xf8ebce,0,0,.709,.123,.14,.048)
   if(field)globe(body,skirt?trim:pants,0,.003,.371,.174,.122,.058)
   if(skirt)hems.push(part(body,dress,trim,0,0,.334,.256,.191,.263))
   else part(body,tube,0x654432,0,0,.375,.184,.138,.046)
   if(!teen&&style===1){
     // Ruana de lana con caída sobre los hombros y franjas tejidas.
     part(body,dress,0x66483d,0,0,.556,.332,.217,.346)
     for(const z of [.402,.435]){
       const factor=1-(z-.383)*1.16
       part(body,tube,weave,0,0,z,.335*factor,.219*factor,.015)
     }
     part(body,crown,0xbf9d6a,0,0,.711,.153,.146,.08)
   }else if(!teen&&(style===3||style===6)){
     // Delantal o peto con tirantas y bolsillo frontal.
     const fabric=style===3?0x325779:weave
     part(body,box,fabric,0,-.14,.521,.235,.038,.238)
     for(const k of [-1,1])part(body,box,fabric,k*.095,-.119,.656,.042,.044,.119)
     part(body,box,trim,0,-.168,.491,.141,.026,.089)
     if(style===6)hems.push(part(body,dress,fabric,0,0,.316,.241,.191,.241))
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
     for(const z of [.48,.55,.62])globe(body,0xffeac4,0,-.135,z,.012)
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
       globe(leg,skirt?trim:cloth,0,0,-.099,.056,.060,.161)
       globe(knee,cloth,0,0,0,.047,.049,.059)
       globe(knee,boots?0x324638:cloth,0,0,-.111,.041,.045,.134)
       if(boots)part(knee,tube,0xac8c53,0,0,-.061,.047,.049,.016)
       globe(foot,boots?0x3c4b3b:0x614634,0,-.026,-.005,.049,.084,.032)
       globe(foot,0x2c2521,0,-.027,-.032,.05,.087,.011).userData.sole=true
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
     arm.position.set(k*.185,0,.654);body.add(arm);arms.push(arm)
     arm.rotation.y=-k*.105
     globe(arm,shirt,0,0,-.057,.064,.077,.119)
     part(arm,tube,shirt,0,0,-.115,.062,.066,.051)
     globe(elbow,skin,0,0,0,.048)
     globe(elbow,skin,0,0,-.063,.044,.048,.096)
     if(field){
       globe(elbow,skin,0,0,-.139,.033,.048,.042)
       for(let j=0;j<4;j++){
         const y=(j-1.5)*.021
         globe(elbow,skin,-k*.007,y,-.174,.022,.014,.034-.004*Math.abs(j-1.2)).rotation.y=k*.36
       }
       globe(elbow,skin,-k*.029,-.033,-.141,.019,.018,.033).rotation.y=k*.42
       part(arm,tube,trim,0,0,-.135,.063,.069,.01)
     }else{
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
   body.scale.set(.705,.706,.938)
   head.position.z=.818
   const size=age<6?1.42:child?1.19:teen?1.07:1
   head.scale.set(.603*size,.66*size,.423*size)
 }
 for(const hem of hems)hem.userData.restZ=hem.position.z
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
     eyes.scale.z=blink<152?.08+.92*Math.abs(1-blink/76):1
     for(const hem of hems){
       const rest=seated&&!riding
       // La falda se abre al andar. En sillín se recoge sobre la cadera.
       hem.rotation.x=rest?-1.36:riding?-.95:-.09*strength
       hem.scale.y=riding?.143:rest?.178:.191+.061*strength
       hem.scale.z=riding?.143:hem.userData.restZ>.33?.263:.241
       hem.position.set(0,rest?-.121:riding?-.079:-.014*strength,rest?.397:riding?.415:hem.userData.restZ)
     }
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
 }
 return {root,body,legs,arms,feet,detail,animate,signature:signature(r)}
}
