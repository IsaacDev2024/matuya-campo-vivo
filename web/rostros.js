// Las plantillas de MakeHuman se leen sólo al entrar en una vista cercana.
// Un cambio de cámara, de casa o de actividad no cambia la identidad del actor.
import * as T from 'three'
import {loadModel} from './recursos.js'

let reading,templates
const cache=new Map()
const names=['Rostro','RostroMedio','Mano','ManoMedia']
const morphs=['rasgos','parpadeo','sonrisa','habla']
const empty=new T.Vector4(0,0,0,0)

function extract(scene,name){
 const mesh=scene.getObjectByName(name)
 const geometry=mesh?.geometry
 const names=name.startsWith('Mano')?['agarre']:['femenino','masculino','infancia','escolar','madurez',...morphs]
 if(!geometry?.index||!geometry.attributes.color||!names.every(key=>key in (mesh.morphTargetDictionary||{}))){
   throw Error('Falta una superficie de la plantilla de habitantes')
 }
 // Separamos los datos de la plantilla compartida antes de liberarla.
 const attr=geometry.attributes
 const result={index:geometry.index.clone(),position:attr.position.clone(),color:attr.color.clone()}
 for(const key of names){
   result[key]=geometry.morphAttributes.position[mesh.morphTargetDictionary[key]].clone()
 }
 return result
}
export const anatomyReady=()=>!!templates
export function requestAnatomy(){
 if(!reading)reading=loadModel('personas/rostros').then(({scene,release})=>{
   try{
     templates=Object.fromEntries(names.map(name=>[name,extract(scene,name)]))
   }finally{release()}
   window.dispatchEvent(new Event('matuya-recursos'))
   return true
 }).catch(error=>{
   // Un corte de red, archivo ausente o hash inválido conserva la figura local.
   // La promesa se comparte entre el campo, los retratos y toda la multitud.
   console.warn('No se pudo cargar la plantilla de habitantes. Matuya usará rostros y manos simplificados.',error)
   return false
 })
 return reading
}

const years=[2,6,12,18,35,46,56,65,75,Infinity]
export const stage=age=>years.findIndex(limit=>age<limit)
const growth=[
 // Infancia, escolaridad, madurez y desarrollo facial. Se mezclan las
 // superficies de MPFB sin variar edad, sexo ni datos familiares del censo.
 [1,0,0,.04],[.35,.65,0,.09],[0,1,0,.23],[0,.41,0,.62],
 [0,.04,0,.92],[0,0,.14,.91],[0,0,.36,.87],[0,0,.6,.83],
 [0,0,.81,.82],[0,0,.98,.8]
]

function transformed(src,scale,offset=empty){
 const out=new T.Float32BufferAttribute(new Float32Array(3*src.count),3)
 for(let i=0;i<src.count;i++){
   // glTF Y arriba → calle Z arriba, con el frente hacia −Y.
   out.setXYZ(i,src.getX(i)*scale.x+offset.x,-src.getZ(i)*scale.y+offset.y,src.getY(i)*scale.z+offset.z)
 }
 return out
}
function addDelta(to,delta,amount){
 if(amount)for(let i=0;i<to.length;i++)to[i]+=delta[i]*amount
}

// La pose de referencia tiene los dedos abiertos. Acercar las falanges
// distales y centrar el carpo al final del antebrazo, también al cerrar.
function relaxHand(source,points,offset){
 for(let i=0;i<points.count;i++){
   const depth=-source.position.getY(i)
   const palm=T.MathUtils.smoothstep(depth,0,.078)
   const fingers=T.MathUtils.smoothstep(depth,.058,.17)
   points.setX(i,points.getX(i)-offset.x*(1-palm))
   points.setY(i,points.getY(i)*(1-.054*palm-.29*fingers))
 }
}
// El borde de la mandíbula se recoge dentro del cuello. Sus normales
// deben continuar las de la garganta y no apuntar hacia el suelo.
function smoothJaw(geo){
 const {position,normal}=geo.attributes
 const v=new T.Vector3(),radial=new T.Vector3()
 for(let i=0;i<position.count;i++){
   const z=position.getZ(i)
   if(z>-.101)continue
   radial.set(position.getX(i)/.092,(position.getY(i)-.049)/.1,0)
   const influence=T.MathUtils.smoothstep(-z,.101,.159)*(1-T.MathUtils.smoothstep(radial.length(),.94,1.27))
   if(!influence)continue
   v.fromBufferAttribute(normal,i).lerp(radial.normalize(),influence).normalize()
   normal.setXYZ(i,v.x,v.y,v.z)
 }
}
function pigment(source,age,beard){
 const color=source.color.clone()
 const p=source.position
 const smooth=T.MathUtils.smoothstep
 for(let i=0;i<p.count;i++){
   const x=Math.abs(p.getX(i)),y=-p.getZ(i),z=p.getY(i)
   if(y>-.036)continue
   const jaw=smooth(-z+.68*x,.085,.104)
   const chin=smooth(-z,.076,.093)
   const whiskers=smooth(-z,.048,.054)*(1-smooth(-z,.055,.062))*(1-smooth(x,.015,.024))
   const patch=beard?Math.max(jaw,chin,whiskers*.82)*(.71-.33*age):0
   const fold=Math.exp(-(((x-.019+.32*(z+.056))/.0036)**2+((z+.057)/.023)**2))
   const bag=Math.exp(-(((x-.029)/.014)**2+((z+.011)/.0034)**2))
   const tone=1-age*(.16*fold+.14*bag)
   color.setXYZ(i,color.getX(i)*tone*(1-patch),color.getY(i)*tone*(1-.88*patch),color.getZ(i)*tone*(1-.78*patch))
 }
 return color
}

function surfaces(key,name,scale,offset,weights,channels,beard=false){
 if(cache.has(key))return cache.get(key)
 const source=templates[name],geo=new T.BufferGeometry()
 const points=transformed(source.position,scale,offset)
 if(name.startsWith('Mano'))relaxHand(source,points,offset)
 for(const [target,amount] of Object.entries(weights)){
   if(amount)addDelta(points.array,transformed(source[target],scale).array,amount)
 }
 geo.setAttribute('position',points)
 geo.setAttribute('color',beard||weights.madurez?pigment(source,weights.madurez,beard):source.color)
 geo.setIndex(source.index)
 if(scale.x<0){
   // Las matrices de InstancedMesh requieren un determinante positivo.
   const index=geo.index=geo.index.clone(),a=index.array
   for(let i=0;i<a.length;i+=3)[a[i+1],a[i+2]]=[a[i+2],a[i+1]]
 }
 geo.computeVertexNormals()
 if(name.startsWith('Rostro'))smoothJaw(geo)
 for(const [i,channel] of channels.entries()){
   const delta=transformed(source[channel],scale)
   geo.setAttribute('forma'+i,delta)
   if(i===0){
     const copy=new T.BufferGeometry()
     copy.setIndex(geo.index)
     const moved=points.clone()
     addDelta(moved.array,delta.array,1)
     copy.setAttribute('position',moved)
     copy.computeVertexNormals()
     if(name.startsWith('Rostro'))smoothJaw(copy)
     const normals=copy.attributes.normal
     addDelta(normals.array,geo.attributes.normal.array,-1)
     geo.setAttribute('normalForma',normals)
   }
 }
 geo.userData.pivot=0
 geo.userData.channels=channels.length
 cache.set(key,geo)
 return geo
}

// En campo, un vec4 por instancia transmite los pesos por el mismo búfer que
// articula las rodillas. La galería aplica idénticos desplazamientos en la CPU.
export function anatomyMaterial(base,hand=false){
 const material=base.clone(),previous=base.onBeforeCompile
 material.vertexColors=true
 material.roughness=.76
 material.customProgramCacheKey=()=>hand?'anatomia:mano':'anatomia:rostro'
 material.onBeforeCompile=(shader,renderer)=>{
   previous.call(material,shader,renderer)
   shader.vertexShader=`
     attribute vec4 jointRotation;
     attribute vec3 normalForma;
     attribute vec3 forma0;
     ${hand?'':'attribute vec3 forma1; attribute vec3 forma2; attribute vec3 forma3;'}
   `+shader.vertexShader.replace('#include <beginnormal_vertex>',`
     #include <beginnormal_vertex>
     objectNormal=normalize(objectNormal+jointRotation.x*normalForma);
   `).replace('#include <begin_vertex>',`
     #include <begin_vertex>
     transformed+=jointRotation.x*forma0;
     ${hand?'':'transformed+=jointRotation.y*forma1+jointRotation.z*forma2+jointRotation.w*forma3;'}
   `)
 }
 return material
}
function deform(mesh,batched){
 const src=mesh.geometry,count=src.userData.channels
 const q=new T.Vector4(0,0,0,0)
 if(batched){
   mesh.userData.joint={quaternion:q}
   return (x,y=0,z=0,w=0)=>q.set(x,y,z,w)
 }
 const geo=mesh.geometry=new T.BufferGeometry()
 geo.userData.privatePose=true
 // La galería desecha cada retrato de forma independiente. Three libera
 // todos los búferes de una geometría al destruirla, también los compartidos.
 geo.setIndex(src.index.clone())
 geo.setAttribute('color',src.attributes.color.clone())
 for(const key of ['position','normal'])geo.setAttribute(key,src.attributes[key].clone())
 const p=geo.attributes.position,n=geo.attributes.normal
 return (x,y=0,z=0,w=0)=>{
   if(q.x===x&&q.y===y&&q.z===z&&q.w===w)return
   q.set(x,y,z,w)
   p.array.set(src.attributes.position.array)
   n.array.set(src.attributes.normal.array)
   for(let i=0;i<count;i++)addDelta(p.array,src.attributes['forma'+i].array,q.getComponent(i))
   addDelta(n.array,src.attributes.normalForma.array,x)
   p.needsUpdate=n.needsUpdate=true
   geo.boundingSphere=null
 }
}

// Una superficie por ojo con pupila, iris, limbo y esclerótica. Los ojos
// rotan dentro de la órbita y los párpados se deforman junto al rostro.
function eye(medium){
 const points=[],colors=[],index=[],color=new T.Color()
 const sides=medium?8:18
 const rings=medium?[[0,0x211916],[.32,0x51362a],[.45,0xd7c9b6],[.99,0xe1d9c6],[1.63,0xab7861]]:
   [[.001,0x181617],[.13,0x171412],[.164,0x281917],[.24,0x715036],[.33,0x4a3225],
    [.37,0x332823],[.413,0x5b4032],[.44,0xe9e1cf],[.62,0xe4daca],[.86,0xd3bfb1],
    [1.11,0xbd9a8b],[1.68,0xa18570]]
 for(const [row,[angle,tint]] of rings.entries()){
   for(let i=0;i<sides;i++){
     const a=2*Math.PI*i/sides
     const x=Math.cos(a)*Math.sin(angle),z=Math.sin(a)*Math.sin(angle)
     points.push(x,-Math.cos(angle),z)
     color.setHex(tint)
     if(row>=2&&row<=6&&!medium)color.multiplyScalar(.92+.14*Math.sin(7*a+angle*3))
     if(!medium&&i===6&&row===2)color.setHex(0xe2d9ce)
     colors.push(color.r,color.g,color.b)
     const k=row*sides+i,l=row*sides+(i+1)%sides
     if(row)index.push(k-sides,k,l-sides,l-sides,k,l)
   }
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(points,3))
 geo.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 geo.setIndex(index)
 geo.computeVertexNormals()
 geo.userData.eye=true
 return geo
}
const wideEye=eye(false),smallEye=eye(true)

const headScale=new T.Vector3(1/.546,1/.645,.19/.106)
const eyeDepth=.07*headScale.y,eyeX=.029*headScale.x
const glasses=new T.TorusGeometry(.041,.0027,5,20).rotateX(Math.PI/2)
const bridge=new T.TubeGeometry(new T.QuadraticBezierCurve3(
 new T.Vector3(-.016,-.154,.007),new T.Vector3(0,-.17,.022),new T.Vector3(.016,-.154,.007)),5,.0029,5,false)

export function features(look,head,part,globe,box,batched,medium){
 const {age,baby,child,elder,skin,id,f,style,shape,eyes,beard}=look
 const group=medium?(baby?0:child?2:elder?8:4):stage(age),name=medium?'RostroMedio':'Rostro'
 const [infancia,escolar,madurez,growthSex]=growth[group]
 const weights={infancia,escolar,madurez,[f?'femenino':'masculino']:growthSex}
 const geo=surfaces(name+group+f+beard,name,headScale,empty,weights,morphs,beard)
 const face=part(head,geo,skin,0,0,0,1,1,1)
 face.name='rostro'
 const expression=deform(face,batched)
 const pair=[]
 for(const k of [-1,1]){
   pair.push(part(head,medium?smallEye:wideEye,eyes,k*eyeX,-eyeDepth,0,.0268,.0235,.025))
   if(f&&!baby)globe(head,0xdaae5b,k*.136,.001,-.079,.0063,.007,.011)
 }
 if((elder&&id%2===0)||style===5&&!child){
   for(const k of [-1,1]){
     part(head,glasses,0x47352b,k*.055,-.154,0,1,1,.78)
     part(head,box,0x47352b,k*.112,-.07,.01,.004,.174,.004).rotation.z=-k*.179
   }
   part(head,bridge,0x47352b,0,0,0,1,1,1)
 }
 return (blink,lookX,lookZ,smile,speech)=>{
   expression(shape,blink,smile,speech)
   for(const eye of pair){
     eye.visible=blink<.975
     eye.rotation.set(-lookZ*35,0,lookX*38)
   }
 }
}

export function handModel(look,elbow,part,k,batched,medium){
 const name=medium?'ManoMedia':'Mano'
 const scale=new T.Vector3(k/.985,.83/1.19,.96/1.604)
 const geo=surfaces(name+k,name,scale,new T.Vector3(k*.012,0,.046),{},['agarre'])
 const hand=part(elbow,geo,look.skin,0,0,-.151,1,1,1)
 hand.name=k<0?'mano derecha':'mano izquierda'
 return deform(hand,batched)
}
