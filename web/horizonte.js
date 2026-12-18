// Fondo escénico fuera de la zona de juego. No añade lugares al mapa, rutas
// ni colisiones. Los vértices del primer anillo coinciden con el borde real.
import * as T from 'three'
import {random} from './plantas.js'
const smooth=T.MathUtils.smoothstep
const C=hex=>new T.Color(hex)

export function horizon(scene,land){
 const {ground,channel}=land
 const {width,height,widthSegments:nx,heightSegments:ny}=ground.geometry.parameters
 const rx=width/2,ry=height/2
 const rng=random(1472),outer=new T.Group()
 scene.add(outer)
 const green=C(0x387849),ridge=C(0x285c51),haze=C(0x59877c)
 function stream(x){
   const u=Math.max(0,Math.abs(x)-rx)
   return channel(x)+smooth(u,0,22)*(3.6*Math.sin(x*.097)+2.5*Math.sin(x*.18))
 }
 function elevation(x,y){
   const d=Math.max(Math.abs(x)-rx,Math.abs(y)-ry,0)
   const rough=Math.sin(.38*x)+Math.cos(.47*y)+Math.sin(.2*(x+y))
   const wave=.5+.21*Math.cos(.033*x-.045*y)+.15*Math.sin(.09*y+.075*x)+.063*Math.cos(.26*x+.31*y)+.027*Math.sin(y*.93+x*.54)
   const slope=smooth(d,0,16)
   const mountain=smooth(d,14,108)
   const hill=(3.4+rough)*(1-slope*.56)+wave*(5*slope+29*mountain)+mountain*8
   const bank=2.95+Math.min(22,d*.38)
   const valley=smooth(Math.abs(y-stream(x)),bank,bank+5+slope*3)
   return -.13+hill*valley
 }
 const vertices=[],shades=[],indices=[]
 // Conservar el relieve de los bordes. El interior es una planicie.
 const samples=n=>Array.from({length:n+1},(_,i)=>i).filter(i=>i<12||i>n-12||i%4===0)
 const xs=samples(nx),ys=samples(ny),cells=[]
 for(let j=1;j<ys.length;j++)for(let i=1;i<xs.length;i++){
   const a=ys[j-1]*(nx+1),b=ys[j]*(nx+1)
   const u=xs[i-1],v=xs[i]
   cells.push(a+u,b+u,a+v,b+u,b+v,a+v)
 }
 ground.geometry.setIndex(cells)
 const p=ground.geometry.attributes.position
 const edge=ground.geometry.attributes.color
 for(let side=0;side<4;side++){
   const samples=side<2?xs:ys
   const sign=side%2?1:-1
   let prev
   for(const d of [0,1.1,2.6,4.4,6.5,9,12,16,21,28,37,49,65,85,112,150,220,320]){
     const start=vertices.length/3
     for(let j=0;j<samples.length;j++){
       const i=samples[j]
       const k=side<2?(sign>0?i:i+ny*(nx+1)):i*(nx+1)+(sign>0?nx:0)
       const x=p.getX(k)*(1+d/rx),y=p.getY(k)*(1+d/ry)
       const z=d?elevation(x,y):p.getZ(k)
       const tone=d?green.clone().lerp(ridge,smooth(d,1,25)).lerp(haze,smooth(d,28,105)):
         new T.Color().fromBufferAttribute(edge,k)
       if(d)tone.multiplyScalar(.86+rng()*.19+.06*Math.sin(x*.58)+.07*Math.cos(y*.54))
       vertices.push(x,y,z);shades.push(tone.r,tone.g,tone.b)
       if(!d||!i)continue
       const a=prev+j,b=start+j
       if(sign>0)indices.push(a-1,a,b,a-1,b,b-1)
       else indices.push(a-1,b,a,a-1,b-1,b)
     }
     prev=start
   }
 }
 const geometry=new T.BufferGeometry()
 geometry.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
 geometry.setAttribute('color',new T.Float32BufferAttribute(shades,3))
 geometry.setIndex(indices);geometry.computeVertexNormals()
 const hills=new T.Mesh(geometry,new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}))
 hills.receiveShadow=true;outer.add(hills)
 // Continuación decorativa del río hasta el horizonte de la cámara.
 const banks=[],faces=[],paint=[]
 for(const sign of [-1,1]){
   for(let i=0;i<=310;i++){
     const x=sign*(rx+i*.5),y=stream(x),w=1+smooth(i,0,75)*.67
     for(const [j,c] of [[-1.65,0xd9c07b],[-1.3,0x66c6b2],[-.8,0x3597aa],[0,0x2489a6],[.8,0x3597aa],[1.3,0x66c6b2],[1.65,0xd9c07b]]){
       banks.push(x,y+w*j,-.08)
       paint.push(...C(c))
       if(!i||j===-1.65)continue
       const a=banks.length/3-1
       faces.push(a-8,a-7,a,a-8,a,a-1)
     }
   }
 }
 const water=new T.BufferGeometry()
 water.setAttribute('position',new T.Float32BufferAttribute(banks,3))
 water.setAttribute('color',new T.Float32BufferAttribute(paint,3))
 water.setIndex(faces);water.computeVertexNormals()
 outer.add(new T.Mesh(water,new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})))
 // Copas agrupadas con diferentes alturas. Una sola llamada de dibujo.
 const leaves=[]
 const palette=[0x275e3e,0x287250,0x4e883a,0x4d873f,0x639b4c,0x296845,0x337546,0x2e744f]
 const matrix=new T.Matrix4(),scale=new T.Vector3()
 function crown(x,y,z,r,hex){
   matrix.makeRotationZ(rng()*6.28).scale(scale.set(r,r*(.79+rng()*.3),r*(.92+rng()*.4))).setPosition(x,y,z)
   leaves.push([matrix.clone(),C(hex).multiplyScalar(.7+.45*rng())])
 }
 for(let i=0;i<1210;i++){
   const side=i%4,d=1.05+Math.pow(rng(),1.7)*44,sign=i%2?1:-1
   const x=side<2?(rng()-.5)*(width+2*d):sign*(rx+d)
   const y=side<2?sign*(ry+d):(rng()-.5)*(height+2*d)
   if(Math.abs(y-stream(x))<3.1)continue
   const angle=Math.sin(x*.32)+Math.cos(y*.21)
   if(angle<-.6&&rng()>.13)continue
   const s=(.95+rng()**2*1.95)*(1+d*.035)
   const z=elevation(x,y)+s*.31
   const color=palette[Math.floor(rng()*palette.length)]
   crown(x,y,z,s,color)
   if(d<17){
     crown(x+s*.48,y-s*.51,z-s*.24,s*.64,color)
     crown(x-s*.2,y+s*.24,z+s*.76,s*.66,color)
   }
 }
 const forest=new T.InstancedMesh(new T.IcosahedronGeometry(1),new T.MeshLambertMaterial(),leaves.length)
 leaves.forEach(([pose,tint],i)=>{forest.setMatrixAt(i,pose);forest.setColorAt(i,tint)})
 forest.castShadow=forest.receiveShadow=true
 outer.add(forest)
 return outer
}
