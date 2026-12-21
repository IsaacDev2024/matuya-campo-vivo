// Un tronco, una copa y una rama compartidos. Las posiciones del mapa y el
// número de árboles no dependen de la semilla de los acabados.
import * as T from 'three'
import {random} from './plantas.js'
import {texture} from './superficies.js'

export function trunk(){
 const g=new T.CylinderGeometry(.65,1,1,10,5).rotateX(Math.PI/2)
 const p=g.attributes.position
 for(let i=0;i<p.count;i++){
   const t=p.getZ(i)+.5,a=Math.atan2(p.getY(i),p.getX(i))
   const r=1+.29*(1-t)**8+.08*Math.cos(a*6+1.5*t)
   p.setX(i,r*p.getX(i)+.18*t*Math.sin(5*t))
   p.setY(i,r*p.getY(i)+.09*Math.sin(2*t))
 }
 g.computeVertexNormals()
 g.userData.bark=true
 return g
}

// Mantener las normales suaves en los bordes compartidos. La variación de
// luz en la base imita la sombra de las capas superiores de hojas.
export function crown(level=1){
 const g=new T.IcosahedronGeometry(1,level)
 const p=g.attributes.position,normal=g.attributes.normal,colors=[]
 const n=new T.Vector3()
 for(let i=0;i<p.count;i++){
   const x=p.getX(i),y=p.getY(i),z=p.getZ(i)
   const q=Math.sin(5.53*x+6.7*y-4.12*z)*Math.cos(9.75*z+4.9*x)
   const l=.93+.17*q+.041*Math.sin(2*y+3.7*z)
   p.setXYZ(i,x*l,y*l,z*l)
   n.set(x+.28*q,y-.19*q,z+.13*q).normalize()
   normal.setXYZ(i,n.x,n.y,n.z)
   const value=.81+.29*z+.25*q
   colors.push(value*(1+.12*z),value,value*(.95-.21*z))
 }
 g.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 g.userData.foliage=true
 return g
}

// Racimo radial de hojas lanceoladas dobladas sobre su nervio central.
// Se añade al borde de las copas solo cuando el sector es legible.
export function spray(){
 const g=new T.BufferGeometry(),xyz=[],rgb=[],index=[],rng=random(4371)
 function point(x,y,z,c,green=1){
   xyz.push(x,y,z);rgb.push(c*green,c,c*.84)
 }
 // El pecíolo de cada racimo nace dentro de la copa, no sobre una
 // esfera hueca. Las hojas comparten ese eje y alternan de lado.
 for(let i=0;i<12;i++){
   const a=i*2.39996,h=1.67*(i+.5)/12-.68,r=Math.sqrt(1-h*h)
   const b=.46+.29*rng(),u=r*Math.cos(a)*b,v=r*Math.sin(a)*b,z=h*b
   const j=xyz.length/3,w=.022
   point(-.56,w,-.032,.32,1.24);point(-.56,-w,-.032,.33,1.22)
   point(u-w*Math.sin(a),v+w*Math.cos(a),z,.46)
   point(u+w*Math.sin(a),v-w*Math.cos(a),z,.48)
   index.push(j,j+1,j+2,j+1,j+3,j+2)
   for(let k=0;k<4;k++){
     const q=.495+.166*k,x=-.56+(u+.56)*q,y=v*q,base=-.032+(z+.032)*q
     const angle=a+(k===3?0:k%2?1.09:-.93)+rng()*.21
     const dx=Math.cos(angle),dy=Math.sin(angle)
     const l=.24+rng()*.19,wide=l*(.144+.097*rng()),lift=l*(.22+rng()*.54)
     const n=xyz.length/3,c=.69+.42*rng()+.18*h
     point(x,y,base,c*.59)
     point(x+dx*l*.43+dy*wide,y+dy*l*.43-dx*wide,base+lift*.42,c*.92)
     point(x+dx*l*.47,y+dy*l*.47,base+lift*.57,c*1.28,1.08)
     point(x+dx*l*.43-dy*wide,y+dy*l*.43+dx*wide,base+lift*.35,c*.99)
     point(x+dx*l,y+dy*l,base+lift*.5-l*.27,c*1.33,1.12)
     index.push(n,n+1,n+2,n,n+2,n+3,n+1,n+4,n+2,n+2,n+4,n+3)
   }
 }
 g.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
 g.setAttribute('color',new T.Float32BufferAttribute(rgb,3))
 g.setIndex(index);g.computeVertexNormals()
 g.userData.foliage=g.userData.leaf=true
 return g
}

// Una corona pinnada por palma. El raquis se arquea desde el mismo punto
// que remata el tronco. Las pinnas comparten los vértices de esa espina.
export function palmCrown(fine){
 const xyz=[],colors=[],indices=[],rng=random(108)
 const count=fine?11:8,steps=fine?8:3
 for(let i=0;i<count;i++){
   const a=i*2.39996,r=.71+.26*rng(),high=.54+1.22*rng()
   const c=Math.cos(a),s=Math.sin(a)
   function point(d,w,z,v){
     xyz.push((c*d-s*w)*r,(s*d+c*w)*r,z)
     colors.push(v*1.06,v,v*.76)
     return colors.length/3-1
   }
   const height=t=>t*(high*2.9-4.44*t)
   for(let j=0;j<=steps;j++){
     const t=j/steps,h=height(t),m=.63+.38*t
     const w=fine?.014:.124*Math.sin((.03+.95*t)*Math.PI)
     const k=point(t,-w,h,m*.9)
     point(t,w,h,m*1.22)
     const stride=fine&&j>1?6:2
     if(j)indices.push(k-stride,k-stride+1,k,k,k-stride+1,k+1)
     if(!fine||j===0)continue
     for(const sign of [-1,1]){
       const span=(.07+.12*Math.sin(t*3.14))*(.74+.32*rng())
       const u=t-.06+.84*span
       const tip=point(u,sign*span,h-.28-.18*t,m*(sign>0?1.18:1))
       point(u-.073,sign*span*.88,h-.21,m*.91)
       const edge=k+(sign>0?1:0)
       const prev=edge-stride
       indices.push(prev,edge,tip,prev,tip,tip+1)
     }
   }
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
 g.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 g.setIndex(indices)
 g.computeVertexNormals()
 return g
}

// Atlas de follaje y corteza, en coordenadas de cada pieza. El filtrado
// por mipmaps mantiene estable la textura cuando se balancea la rama.
export function forestMaps(){
 const rng=random(434)
 const bark=texture(128,256,ctx=>{
   ctx.fillStyle='#d7cebd';ctx.fillRect(0,0,128,256)
   for(let i=0;i<660;i++){
     const x=rng()*128,y=rng()*256,d=9+66*rng(),bend=7*rng()-3
     ctx.strokeStyle=i%3?'#38251356':'#fff7e279'
     ctx.lineWidth=.6+2.9*rng()
     for(const v of [y,y-256]){
       ctx.beginPath();ctx.moveTo(x,v)
       ctx.bezierCurveTo(x+bend,v+d*.38,x-bend,v+d*.67,x,v+d)
       ctx.stroke()
     }
   }
 })
 const leaves=texture(512,256,ctx=>{
   ctx.fillStyle='#919b95';ctx.fillRect(0,0,512,256)
   for(let i=0;i<4380;i++){
     const x=rng()*512,y=rng()*256,w=4+7*rng(),d=w*(.36+.22*rng()),a=rng()*Math.PI
     const light=51+Math.floor(47*rng())
     for(const u of x<w?[x,x+512]:x>512-w?[x,x-512]:[x])
       for(const v of y<w?[y,y+256]:y>256-w?[y,y-256]:[y]){
         ctx.save();ctx.translate(u,v);ctx.rotate(a)
         ctx.fillStyle='hsl(80,8%,'+light+'%)'
         ctx.beginPath();ctx.moveTo(-w,0);ctx.quadraticCurveTo(-w*.16,-d*1.7,w,0)
         ctx.quadraticCurveTo(0,d*1.9,-w,0);ctx.fill()
         ctx.fillStyle='#ffffff6c';ctx.fillRect(-.69*w,0,1.32*w,.76)
         ctx.restore()
       }
   }
 })
 return {bark,leaves}
}
