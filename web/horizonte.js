// Fondo escénico exterior y restos de tala dentro del anillo accesible.
// Solo los claros activos aportan obstáculos de paso. Los vértices del primer anillo coinciden con el borde real.
// Alrededor del pueblo hay selva tropical densa; la única salida es la
// carretera del oeste (y = 0), la misma por la que entran los camiones.
import * as T from 'three'
import {random} from './plantas.js'
import {roads} from './medidas.js'
import {timberLayout} from './claros.js'
import {sectors} from './escala.js'
import {crown as canopy,palmCrown} from './arbolado.js'
const smooth=T.MathUtils.smoothstep
const C=hex=>new T.Color(hex)

export function horizon(scene,land,physics,floor){
 const {ground,channel}=land
 const {width,height,widthSegments:nx,heightSegments:ny}=ground.geometry.parameters
 const rx=width/2,ry=height/2,ring=land.edge??rx-6
 // El primer tramo prolonga exactamente la salida del oeste. La curva
 // empieza al otro lado del límite del mundo y queda fuera de toda ruta.
 function bend(x){
   const t=Math.max(0,-x-rx-3)
   return smooth(t,0,24)*(3.2*Math.sin(t*.091)+.11*t)
 }
 function lane(x,y){
   if(x>=0)return 0
   const d=Math.max(0,-x-rx)
   return 1-smooth(Math.abs(y-bend(x)),1.7+.032*d,8+.49*d)
 }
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
   const slope=smooth(d,0,26)
   const mountain=smooth(d,30,164)
   const hill=(3.4+rough)*(.062+.19*slope)+wave*(2.75*slope+16*mountain)+mountain*2.8
   const bank=2.95+Math.min(22,d*.38)
   const valley=smooth(Math.abs(y-stream(x)),bank,bank+5+slope*3)
   return -.13+(.045+hill*(1-lane(x,y)))*valley
 }
 const vertices=[],shades=[],indices=[]
 // Conservar el relieve de los bordes. El interior es una planicie.
 const samples=n=>Array.from({length:n+1},(_,i)=>i).filter(i=>i<12||i>n-12||i%4===0||Math.abs(i-n/2)<7)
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
 // Carretera de salida al oeste, sobre el corte llano, hasta el horizonte.
 const track=[],cut=[]
 for(let i=0;i<=170;i++){
   const x=-rx-i*2,w=roads.rural/2,y=bend(x)
   track.push(x,y-w,-.058,x,y+w,-.058)
   if(i){const k=2*i;cut.push(k-2,k-1,k,k-1,k+1,k)}
 }
 const road=new T.BufferGeometry()
 road.setAttribute('position',new T.Float32BufferAttribute(track,3))
 road.setIndex(cut);road.computeVertexNormals()
 const asphalt=new T.Mesh(road,new T.MeshLambertMaterial({color:0xb59a64,side:T.DoubleSide}))
 asphalt.receiveShadow=true;outer.add(asphalt)
 // Altura del suelo: dentro del terreno real se toma del vértice más cercano.
 function floorZ(x,y){
   if(Math.abs(x)>rx||Math.abs(y)>ry)return elevation(x,y)
   const i=Math.round((x+rx)/width*nx),j=Math.round((ry-y)/height*ny)
   return p.getZ(j*(nx+1)+i)
 }
 // Selva tropical: sotobosque, dosel cerrado, árboles emergentes y palmas.
 // Empieza justo después del último camino de fincas y no deja claros.
 const leaves=[],stems=[],fronds=[],stands=[]
 const palette=[0x1f5a35,0x24683c,0x2f7a3e,0x3d8a3a,0x1c4f33,0x4f9440,0x2a6b48,0x356f2f]
 const matrix=new T.Matrix4(),scale=new T.Vector3()
 function crown(x,y,z,r,hex){
   matrix.makeRotationZ(rng()*6.28).scale(scale.set(r,r*(.79+rng()*.3),r*(.92+rng()*.4))).setPosition(x,y,z)
   leaves.push([matrix.clone(),C(hex).multiplyScalar(.7+.45*rng())])
 }
 function trunk(x,y,z,h,r){
   matrix.makeRotationX(Math.PI/2).scale(scale.set(r,h,r)).setPosition(x,y,z+h/2)
   stems.push(matrix.clone())
 }
 function palm(x,y,z){
   const h=3+rng()*1.8
   trunk(x,y,z,h,.11)
   matrix.makeRotationZ(rng()*6.28).scale(scale.set(1.5+rng()*.4,1.5+rng()*.4,.34)).setPosition(x,y,z+h)
   fronds.push([matrix.clone(),C(0x4f9a3c).multiplyScalar(.75+.4*rng())])
 }
 const inner=ring+1.5-rx
 for(let i=0;i<3400;i++){
   const side=i%4,d=inner+Math.pow(rng(),1.45)*(52-inner),sign=i%2?1:-1
   const x=side<2?(rng()-.5)*(width+2*Math.max(d,0)):sign*(rx+d)
   const y=side<2?sign*(ry+d):(rng()-.5)*(height+2*Math.max(d,0))
   if(Math.max(Math.abs(x),Math.abs(y))<ring+1.5)continue
   if(Math.abs(y-stream(x))<3.1)continue
   const near=d<18,kind=rng()
   const size=(kind<.3?.8+rng()*.5:1.5+rng()**2*1.4)*(1+Math.max(d,0)*.03)
   const s=d<6?size*.72:size
   // Las copas no tapan la carretera: se deja libre su ancho más la copa.
   const reach=near&&kind<.12?1.9:near&&kind>.9?3.3:s*1.35
   if(x<-ring+1&&Math.abs(y-bend(x))<1.56+reach)continue
   if(land.felled?.(x,y)||land.passage?.(x,y))continue
   // Las copas vecinas no se meten sobre un lote ya tumbado.
   if((land.lots||[]).some(l=>l.cut>.99&&Math.abs(x-l.x)<2.8+s*.9&&Math.abs(y-l.y)<2.8+s*.9))continue
   const lot=Math.max(Math.abs(x),Math.abs(y))<=ring+5.6&&
     land.lots?.find(l=>Math.abs(x-l.x)<=2.8&&Math.abs(y-l.y)<=2.8)
   if(lot?.home&&lot.stage==='abierto')continue
   const base=floor&&Math.abs(x)<=rx&&Math.abs(y)<=ry?floor.height(x,y)-.002:floorZ(x,y)
   if(lot){
     const radius=kind<.12?.11:kind>.9?.17:.082
     stands.push({x,y,radius})
     if(lot.home)physics?.solid('Árbol',x,y,radius,radius,base,base+1.64,0,true)
   }
   if(near&&kind<.12){palm(x,y,base);continue}
   const z=base+s*(kind<.3?.63:1.15)+(lot?.home?.67:0)
   const color=palette[Math.floor(rng()*palette.length)]
   crown(x,y,z,s,color)
   if(near){
     if(kind<=.9)trunk(x,y,base-.09,z-base+.18,.082)
     crown(x+s*.48,y-s*.51,z-s*.24,s*.64,color)
     crown(x-s*.2,y+s*.24,z+s*.76,s*.66,color)
     if(kind>.9){
       // Emergente: tronco alto y copa ancha por encima del dosel.
       const h=4.6+rng()*2.2
       trunk(x,y,base,h,.17)
       crown(x,y,base+h+.6,(lot?.home?1.48:2.4)+rng()*.8,palette[2])
     }
   }
 }
 // Los cortes claros comparten material con la corteza. Las
 // orientaciones de las trozas y de los sólidos proceden del mismo registro.
 const logs=[]
 const occupied=(x,y)=>physics?.blocked(x,y)||stands.some(s=>Math.hypot(s.x-x,s.y-y)<s.radius+.16)
 for(const lot of land.lots||[]){
   for(const {x,y,yaw,radius,length,tx,ty,high,stump} of timberLayout(lot,channel,occupied)){
     const z=floor?floor.height(x,y)-.002:floorZ(x,y)
     const base=floor?floor.height(tx,ty)-.002:floorZ(tx,ty)
     matrix.makeRotationZ(yaw-Math.PI/2).scale(scale.set(radius,length,radius)).setPosition(x,y,z+radius)
     logs.push(matrix.clone())
     matrix.makeRotationX(Math.PI/2).scale(scale.set(stump,high,stump)).setPosition(tx,ty,base+high/2)
     logs.push(matrix.clone())
     if(lot.home){
       physics?.solid('Troza',x,y,length/2,radius,z,z+2*radius,yaw)
       physics?.solid('Tocón',tx,ty,stump,stump,base,base+high,0,true)
     }
   }
 }
 const logShape=new T.CylinderGeometry(.94,1,1,10),colors=[]
 const normals=logShape.attributes.normal
 for(let i=0;i<normals.count;i++){
   const c=Math.abs(normals.getY(i))>.9?0xd8a86b:i%3?0x795538:0x593c2b
   colors.push(...C(c))
 }
 logShape.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 const timber=new T.InstancedMesh(logShape,new T.MeshLambertMaterial({vertexColors:true}),logs.length)
 logs.forEach((pose,i)=>timber.setMatrixAt(i,pose))
 timber.name='Tala y secado'
 timber.castShadow=timber.receiveShadow=true;outer.add(timber)
 const forest=new T.InstancedMesh(canopy(0),new T.MeshLambertMaterial({vertexColors:true}),leaves.length)
 leaves.forEach(([pose,tint],i)=>{forest.setMatrixAt(i,pose);forest.setColorAt(i,tint)})
 forest.castShadow=forest.receiveShadow=true
 outer.add(forest)
 const wood=new T.InstancedMesh(new T.CylinderGeometry(.8,1,1,6,1,true),new T.MeshLambertMaterial({color:0x8d7053}),stems.length)
 stems.forEach((pose,i)=>wood.setMatrixAt(i,pose))
 wood.castShadow=true;outer.add(wood)
 const tops=new T.InstancedMesh(palmCrown(false),new T.MeshLambertMaterial({side:T.DoubleSide,vertexColors:true}),fronds.length)
 fronds.forEach(([pose,tint],i)=>{tops.setMatrixAt(i,pose);tops.setColorAt(i,tint)})
 tops.castShadow=true;outer.add(tops)
 land.forest=[]
 land.grove={leaves:forest.material,bark:wood.material}
 for(const mesh of [forest,wood,tops,timber]){
   if(!mesh.count)continue
   mesh.userData.forest=true
   const near=mesh===forest?canopy(2):mesh===tops?palmCrown(true):null
   land.forest.push(sectors(mesh,near))
 }
 return outer
}
