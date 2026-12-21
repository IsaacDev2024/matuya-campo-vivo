import * as T from 'three'

// Geometría compartida por especie. Cada hoja se curva a lo largo de su nervio.
export function random(seed){
  return ()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
}
const V=(x,y,z)=>new T.Vector3(x,y,z)
function model(kind){
 const pos=[],colors=[],rng=random(71)
 function triangle(a,b,c,color){
   pos.push(...a,...b,...c)
   for(let i=0;i<3;i++)colors.push(color.r,color.g,color.b)
 }
 function stem(a,b,r,t,hex){
   const n=b.clone().sub(a).normalize(),u=V(1,0,0).cross(n).normalize(),v=n.clone().cross(u)
   const at=(p,d,i)=>p.clone().addScaledVector(u,d*Math.cos(i*Math.PI/3)).addScaledVector(v,d*Math.sin(i*Math.PI/3))
   for(let i=0;i<6;i++){
     const col=new T.Color(hex).multiplyScalar(.75+i*.05)
     triangle(at(a,r,i),at(a,r,i+1),at(b,t,i),col)
     triangle(at(b,t,i),at(a,r,i+1),at(b,t,i+1),col)
   }
 }
 function leaf(p,a,len,w,rise,bend,hex,n=6){
   const f=V(Math.cos(a),Math.sin(a),0), side=V(-f.y,f.x,0)
   let last
   for(let i=0;i<=n;i++){
     const u=i/n,wide=w*Math.pow(Math.sin(Math.PI*u),.69)
     const mid=p.clone().addScaledVector(f,len*u)
     mid.z+=rise*u+bend*4*u*(1-u)
     const row=[-1,0,1].map(k=>{
       const q=mid.clone().addScaledVector(side,k*wide*(.92+rng()*.14))
       q.z+=Math.abs(k)*wide*.24+wide*k*(u-.5)*.6
       return q
     })
     if(last)for(let k=0;k<2;k++){
       const col=new T.Color(hex).multiplyScalar((k?.92:1.08)*(.68+.43*u))
       triangle(last[k],row[k],last[k+1],col)
       triangle(last[k+1],row[k],row[k+1],col)
     }
     last=row
   }
 }
 if(kind==='banana'){
   stem(V(0,0,0),V(0,0,.77),.079,.048,0x97a141)
   for(let i=0;i<10;i++){
     const a=2.4*i
     leaf(V(0,0,.49+.029*i),a,.62-i*.018,.115,.07*i-.17,.18,[0x31854a,0x60a632,0x378b35,0x79b944][i%4],9)
   }
 }else if(kind==='rice'){
   for(let i=0;i<11;i++){
     const a=i*2.4
     leaf(V(0,0,0),a,.15,.016,.45+rng()*.28,.12,i%2?0xacc044:0x659c36,4)
     if(i%4===0)stem(V(0,0,.46),V(.16*Math.cos(a),.16*Math.sin(a),.63),.021,.009,0xffcd58)
   }
 }else if(kind==='yam'){
   stem(V(0,0,0),V(0,0,1.03),.018,.018,0x805829)
   for(let i=0;i<14;i++){
     const a=i*2.4
     leaf(V(0,0,.12+i*.058),a,.25,.111,-.096,.088,i%2?0x44824d:0x76a543,5)
   }
 }else if(kind==='corn'){
   stem(V(0,0,0),V(0,0,.88),.024,.009,0x919c29)
   for(let i=0;i<8;i++)leaf(V(0,0,.09+i*.086),i*2.96,.36-i*.018,.045,.043*i-.06,.13,i%2?0xa6c13d:0x6c9e26,5)
   for(let i=-2;i<=2;i++)stem(V(0,0,.78),V(i*.045,i*.018,.99-Math.abs(i)*.034),.014,.003,0xffcf52)
   stem(V(0,0,.32),V(.08,0,.54),.052,.018,0xffb933)
 }else{
   for(let i=0;i<7;i++){
     const a=i*2.4,p=V(.13*Math.cos(a),.13*Math.sin(a),.12+i*.028)
     stem(V(0,0,0),p,.012,.007,0x4b7026)
     for(let j=-1;j<=1;j++)leaf(p,a+j*1.3,.15,.069,-.02,.07,[0x488937,0x6da638,0x87b84a][i%3],4)
   }
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3))
 geo.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 geo.computeVertexNormals()
 return geo
}
const models=Object.fromEntries(['corn','banana','beans','rice','yam'].map(k=>[k,model(k)]))
export function inside(x,y,points,margin){
 let ok=false
 for(let i=0;i<points.length;i++){
   const a=points[i],b=points[(i+1)%points.length],dx=b.x-a.x,dy=b.y-a.y
   if((a.y>y)!=(b.y>y)&&x<dx*(y-a.y)/dy+a.x)ok=!ok
   const u=Math.min(1,Math.max(0,((x-a.x)*dx+(y-a.y)*dy)/(dx*dx+dy*dy||1)))
   if((x-a.x-dx*u)**2+(y-a.y-dy*u)**2<margin**2)return false
 }
 return ok
}
export function planting(kind,pts,index,centered=false,buildings=[]){
 const rng=random(29+index),gap={rice:.39,yam:.61,corn:.52,banana:1.03,beans:.49}[kind]
 const box=new T.Box2().setFromPoints(pts),locations=[]
 for(let x=box.min.x+.25;x<box.max.x;x+=gap){
   for(let y=box.min.y+.28;y<box.max.y;y+=gap*.88){
     if(inside(x,y,pts,gap*.48))locations.push([x,y])
   }
 }
 // En polígonos regulares centrar el conjunto sin cambiar la cantidad de
 // plantas ni permitir que una fila salga de los límites de la parcela.
 if(centered&&locations.length){
   const planted=new T.Box2()
   for(const [x,y] of locations)planted.expandByPoint(new T.Vector2(x,y))
   const shift=box.getCenter(new T.Vector2()).sub(planted.getCenter(new T.Vector2()))
   if(locations.every(([x,y])=>inside(x+shift.x,y+shift.y,pts,gap*.46))){
     for(const p of locations){p[0]+=shift.x;p[1]+=shift.y}
   }
 }
 const matrix=new Float32Array(locations.length*16),colors=new Float32Array(locations.length*3)
 const shade=new T.Color()
 const obj=new T.Object3D()
 let count=0
 locations.forEach(([x,y])=>{
   obj.position.set(x+.04*rng(),y+.05*rng(),0)
   obj.rotation.z=rng()*(kind==='corn'?.62:6.28)
   obj.scale.setScalar(.72+rng()*.31)
   shade.setRGB(1,.82+rng()*.18,.66+rng()*.33).multiplyScalar(.76+.38*rng())
   // Retirar solo los ejemplares que invaden un muro o el acceso del
   // trabajador. Consumir antes los aleatorios conserva el resto de la fila.
   if(buildings.length){
     const margin=kind==='banana'?.59:kind==='rice'?.19:.32
     const {x:u,y:v}=obj.position
     if(buildings.some(b=>Math.abs(u-b.x)<(b.halfWidth??.62)+margin&&Math.abs(v-b.y)<(b.halfDepth??.5)+margin||
       Math.abs(u-b.workX)<.31+margin&&Math.abs(v-b.workY)<.29+margin))return
   }
   obj.updateMatrix()
   obj.matrix.toArray(matrix,count*16)
   shade.toArray(colors,count*3)
   count++
 })
 return {matrix:matrix.subarray(0,count*16),colors:colors.subarray(0,count*3),count}
}

export function cropMaterial(breeze){
 const material=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide})
 // Flexión proporcional a la altura. Las raíces permanecen en el suelo.
 material.onBeforeCompile=shader=>{
   shader.uniforms.breeze=breeze
   shader.vertexShader='uniform float breeze;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
     #include <begin_vertex>
     float wave = dot(instanceMatrix[3].xy,vec2(.73,.37));
     float sway = (.017*sin(1.73*breeze+wave)+.008*sin(3.5*breeze+1.7*wave));
     transformed.xy += vec2(1.,.36)*sway*position.z*position.z;
   `)
 }
 return material
}

export function sow(kind,pts,index,centered=false){
 const {matrix,colors,count}=planting(kind,pts,index,centered)
 const breeze={value:0}
 const field=new T.InstancedMesh(models[kind],cropMaterial(breeze),count)
 field.userData.breeze=breeze
 field.instanceMatrix.array.set(matrix)
 field.instanceColor=new T.InstancedBufferAttribute(colors,3)
 field.castShadow=field.receiveShadow=true
 return field
}

// El mismo patrón de siembra con hojas simplificadas a media distancia.
const medium=new Map()
export function foliage(kind,close){
 if(close)return models[kind]
 if(medium.has(kind))return medium.get(kind)
 const pos=[],colors=[]
 const [h,w,c1,c2,count]={
   banana:[1.12,.52,0x308648,0x9ac449,8],rice:[.66,.18,0x87a833,0xffd75c,7],
   corn:[.96,.3,0x76a12d,0xffcd44,8],beans:[.33,.26,0x45813a,0x96b541,9],
   yam:[.99,.26,0x44824d,0x95ba4e,10]
 }[kind]
 const base=new T.Color(c1),tip=new T.Color(c2)
 function tri(a,b,c,t){
   pos.push(...a,...b,...c)
   const shade=base.clone().lerp(tip,t)
   for(let i=0;i<3;i++)colors.push(shade.r,shade.g,shade.b)
 }
 const top=[0,0,h]
 for(const [x,y] of [[.026,0],[0,.026]])tri([-x,-y,0],[x,y,0],top,.42)
 for(let i=0;i<count;i++){
   const f=i/count,a=i*2.4,x=w*Math.cos(a),y=w*Math.sin(a)
   const start=[0,0,kind==='rice'?0:h*(kind==='banana'?.61:.08+.7*f)]
   const side=kind==='rice'||kind==='corn'?.16:.31
   const end=[x,y,h*(kind==='rice'?.8+.2*f:.49+.44*f)]
   const mid=(start[2]+end[2])*.5+h*.16
   const left=[x*.55+y*side,y*.55-x*side,mid],right=[x*.55-y*side,y*.55+x*side,mid]
   tri(start,left,right,f*.34)
   tri(right,left,end,f*.8)
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3))
 geo.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 geo.computeVertexNormals()
 medium.set(kind,geo)
 return geo
}
