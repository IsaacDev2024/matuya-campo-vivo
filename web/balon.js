import * as T from 'three'
import {units,arcHeight,flightTime,ballRadius} from './medidas.js'

// Circunferencia de 68,49 cm en la escala de calle. Las proporciones
// individuales del jugador nunca se transmiten al balón.
export const radius=ballRadius
let shared
export function football(){
 if(shared)return shared
 // Truncar cada arista del icosaedro en tercios genera veinte paños de
 // seis lados y doce de cinco. Todos comparten exactamente la costura.
 const seed=new T.IcosahedronGeometry(1,0)
 const attr=seed.attributes.position
 const vertices=[],rings=[],panels=[]
 function vertex(i){
   const p=new T.Vector3().fromBufferAttribute(attr,i).normalize()
   let j=vertices.findIndex(q=>q.distanceToSquared(p)<1e-8)
   if(j<0){j=vertices.length;vertices.push(p);rings.push(new Set())}
   return j
 }
 const cut=(a,b)=>vertices[a].clone().lerp(vertices[b],1/3).normalize()
 for(let i=0;i<attr.count;i+=3){
   const face=[vertex(i),vertex(i+1),vertex(i+2)]
   const hex=[]
   for(let j=0;j<3;j++){
     const a=face[j],b=face[(j+1)%3]
     rings[a].add(b);rings[b].add(a)
     hex.push(cut(a,b),cut(b,a))
   }
   panels.push(hex)
 }
 seed.dispose()
 rings.forEach((set,i)=>{
   const corners=Array.from(set,j=>cut(i,j))
   const n=vertices[i],v=new T.Vector3().crossVectors(n,corners[0]).normalize()
   const u=new T.Vector3().crossVectors(v,n)
   const angle=p=>Math.atan2(p.dot(v),p.dot(u))
   panels.push(corners.sort((a,b)=>angle(a)-angle(b)))
 })
 const xyz=[],normals=[],colors=[],index=[]
 for(const corners of panels){
   const center=corners.reduce((sum,p)=>sum.add(p),new T.Vector3()).normalize()
   const c=new T.Color(corners.length===5?0x18232c:0xf4f0e4)
   function sample(v,inset,r,dim){
     const p=v.clone().lerp(center,inset).normalize()
     xyz.push(p.x*r,p.y*r,p.z*r)
     const n=p.lerp(center,inset<.025?.21:.03).normalize()
     normals.push(n.x,n.y,n.z)
     colors.push(c.r*dim,c.g*dim,c.b*dim)
   }
   const base=xyz.length/3
   sample(center,1,1,1)
   const total=corners.length*3
   for(let i=0;i<total;i++){
     const k=Math.floor(i/3)
     const v=corners[k].clone().lerp(corners[(k+1)%corners.length],i%3/3).normalize()
     sample(v,.41,1,1)
     sample(v,.044,.997,.955)
     sample(v,0,.984,.082)
     const a=base+1+i*3,b=base+1+((i+1)%total)*3
     index.push(base,a,b,a,a+1,b,b,a+1,b+1,a+1,a+2,b+1,b+1,a+2,b+2)
   }
 }
 const g=shared=new T.BufferGeometry()
 g.name='Balón de fútbol'
 g.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
 g.setAttribute('normal',new T.Float32BufferAttribute(normals,3))
 g.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 g.setIndex(index)
 g.userData.ball=true
 return g
}

// Con el jugador quieto, el impulso alterna entre ambos empeines. En
// marcha, el giro depende de la distancia recorrida y se detiene con él.
export function ballMotion(){
 const point=new T.Vector3(),last=new T.Vector3()
 let rolling=false,spin=0,previous
 return (props,root,stance,clock,moving,n,floor)=>{
   const {scale}=root,ball=props.children[0],p=props.position
   props.scale.setScalar(radius).divide(scale)
   const peak=units(.35+.034*(n%5))
   const turn=(clock*.001/(2*flightTime(peak))+n*.013)%1
   const u=turn*2%1
   if(moving)p.set(0,-.335-props.scale.y,props.scale.z)
   else{
     stance?.kick(turn)
     const side=turn<.5?-1:1
     p.set(side*.061*(1-2*u),-.2075,props.scale.z+.088+arcHeight(u,peak)/scale.z)
   }
   point.copy(p).multiply(scale).applyQuaternion(root.quaternion).add(root.position)
   if(floor)p.z+=(floor.height(point.x,point.y)-root.position.z)/scale.z
   if(moving&&rolling&&clock>previous&&clock-previous<250){
     spin+=Math.hypot(point.x-last.x,point.y-last.y)/radius
   }
   if(!moving)spin=turn*Math.PI*2
   ball.rotation.set(spin,moving?0:.46*Math.sin(2*Math.PI*turn),n*.57)
   last.copy(point);previous=clock;rolling=moving
 }
}
