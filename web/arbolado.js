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

// La copa no tiene un casco opaco. Cada rama es un abanico con volumen,
// orientado en el árbol y nunca a la cámara. Las puntas emergen por encima
// del centro más oscuro. Las mismas ramas maestras permanecen en los tres
// niveles para que la silueta no dé saltos al recorrer un lindero.
export function crown(level=1){
 const rng=random(8173),pos=[],uv=[],normals=[],color=[],indices=[]
 const normal=new T.Vector3()
 function branch(angle,r,z,tip,wide,lean,tile,roll,shade){
   const c=Math.cos(angle),s=Math.sin(angle)
   const cs=Math.cos(roll),sn=Math.sin(roll)
   const fine=tile>1
   const start=pos.length/3
   const segments=fine?2:1
   for(let i=0;i<=segments;i++){
     const t=i/segments
     for(const k of [-1,1]){
       const dx=k*wide*(fine?.41+.56*Math.sin(t*2.38):1)
       const spread=dx*cs
       const depth=r+t*lean-Math.abs(dx)*.11
       const x=depth*c-spread*s,y=depth*s+spread*c
       const h=z+(tip-z)*t+dx*sn+(fine?.124:0)*Math.sin(t*Math.PI)
       pos.push(x,y,h)
       // Normales de conjunto. Sin planos negros al mirar la rama desde
       // abajo ni salto de intensidad al atravesar un plano de hojas.
       normal.set(.74*x+.19*c,.74*y+.19*s,.48+h*.86).normalize()
       normals.push(normal.x,normal.y,normal.z)
       const light=shade*(.65+.35*t+.15*h+.06*k)
       color.push(light*(.93+.17*t),light,light*(.9-.17*t))
       uv.push(.5*((tile&1)+(k<0?.004:.996)),.5*((tile>>1)+.004+.992*t))
       if(i&&k===1){
         const b=start+(i-1)*2
         indices.push(b,b+1,b+2,b+1,b+3,b+2)
       }
     }
   }
 }
 for(let i=0;i<4;i++){
   const a=i*1.58+.19*rng()
   branch(a,.046,-.91+.084*rng(),.94+.09*rng(),.97,.49+.08*rng(),i%2,(rng()-.5)*.44,.89+.14*rng())
 }
 // Estratos superiores vistos desde la cámara estratégica y entre ramas.
 for(let i=0;i<2;i++){
   const a=i*3.142+.45
   branch(a,-.41,.03-.13*i,.48+.09*i,.96,1.58,i,(i-.5)*.32,1.14)
 }
 const n=level===1?23:level===2?18:0
 for(let i=0;i<n;i++){
   const a=i*2.399963+rng()*.32
   const h=(i+.38*rng())/n
   const top=-.38+1.53*h
   const extent=Math.sqrt(1-Math.min(.99,top*top*.76))
   const depth=(.92+.29*rng())*extent
   const width=(.32+.25*rng())*(1.08-.27*h)
   const twist=(rng()-.5)*1.64
   const z=-.48+.8*h
   branch(a,.12+.13*rng(),z,top,width,depth-.19,2+i%2,twist,.86+.35*rng()+.23*h)
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(pos,3))
 g.setAttribute('normal',new T.Float32BufferAttribute(normals,3))
 g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 g.setAttribute('color',new T.Float32BufferAttribute(color,3))
 g.setIndex(indices)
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
 // Dos bases densas y dos remates de hoja más larga. Sólo la vegetación
 // ocupa el búfer de profundidad. Los huecos conservan cielo y sombras.
 const leaves=texture(1024,1024,ctx=>{
   const n=512
   function stem(x,y,u,v,width){
     ctx.strokeStyle='#928463'
     ctx.lineWidth=width;ctx.beginPath();ctx.moveTo(x,y)
     ctx.quadraticCurveTo((x+u)*.5,(v+y)*.5+8,u,v);ctx.stroke()
   }
   function leaf(x,y,a,l,w,c){
     ctx.save();ctx.translate(x,y);ctx.rotate(a)
     const bend=l*(rng()-.47)*.29
     const hue=74+Math.floor(rng()*42),sat=5+Math.floor(rng()*28)
     ctx.beginPath();ctx.moveTo(0,0)
     ctx.bezierCurveTo(l*.29,-w*.73,l*.59,-w+bend,l,bend)
     ctx.bezierCurveTo(l*.67,w*.89+bend,l*.36,w*.81,0,0)
     ctx.fillStyle='hsl('+hue+','+sat+'%,'+Math.min(99,c)+'%)';ctx.fill()
     ctx.beginPath();ctx.moveTo(0,0)
     ctx.bezierCurveTo(l*.29,-w*.68,l*.59,-w+bend,l,bend)
     ctx.quadraticCurveTo(l*.55,bend*.55-w*.21,0,0)
     ctx.fillStyle='rgba(46,64,35,.23)';ctx.fill()
     ctx.strokeStyle='rgba(255,253,192,.3)';ctx.lineWidth=.87
     ctx.beginPath();ctx.moveTo(0,0);ctx.quadraticCurveTo(.39*l,bend*.4-.09*w,.9*l,.91*bend);ctx.stroke()
     ctx.restore()
   }
   for(let tile=0;tile<4;tile++){
     ctx.save();ctx.translate((tile&1)*n,(1-(tile>>1))*n)
     const tip=tile>=2, count=tip?17:59
     const trunk=tile&1?-.046:.058
     const x=t=>n*(.5+trunk*Math.sin(t*3.83))
     stem(256,498,x(1),78,tip?5:9)
     for(let j=0;j<count;j++){
       const along=tip?.08+.91*j/(count-1):.045+.93*rng()
       const cx=x(along),cy=472-along*334
       const side=j%2?-1:1
       const spread=Math.sin(along*3.15)**.7
       const u=cx+side*(tip?52+109*spread:189*spread)*(.57+.42*rng())
       const v=cy-(tip?44:20)-32*rng()
       stem(cx,cy,u,v,tip?2:3.1)
       const length=tip?71:38
       const steps=tip?12:21
       const value=45+rng()*19+13*along
       for(let k=0;k<steps;k++){
         const f=(k+.7)/steps
         const px=cx+(u-cx)*f,py=cy+(v-cy)*f+12*Math.sin(f*Math.PI)
         const theta=Math.atan2(v-cy,u-cx)
         const a=theta+((k%2?1:-1)*(.36+1.22*rng()))*(k===steps-1?.22:1)
         const l=length*(.52+.44*rng())
         leaf(px,py,a,l,l*(.21+.24*rng()),value+18*rng()+11*f)
       }
     }
     ctx.restore()
   }
 })
 leaves.wrapS=leaves.wrapT=T.ClampToEdgeWrapping
 leaves.anisotropy=2
 return {bark,leaves}
}
