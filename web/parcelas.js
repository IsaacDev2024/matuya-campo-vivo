import * as T from 'three'
import {buildFence} from './estates.js'
import {planting,foliage,inside,cropMaterial} from './plantas.js'
import {cropAtlas,crops,soilDetail} from './superficies.js'
import {finishId} from './materiales.js'

const color=new T.Color()
const smooth=T.MathUtils.smoothstep
const soilPlane=new T.Plane(new T.Vector3(0,0,1),.02)
const point=new T.Vector3()

export function hitPlot(ray,plots){
 if(!ray.intersectPlane(soilPlane,point))return -1
 return plots.findIndex(p=>p.active&&inside(point.x,point.y,p.pts,0))
}

// Bordes, laterales y tierra comparten una geometría. El índice contiene solo
// parcelas dentro de la vista y el atributo cultivo cambia sin recrear mallas.
function terrain(scene,plots){
 const xyz=[],uv=[],tint=[],state=[]
 for(const p of plots){
   const {pts,center,box}=p
   const size=box.getSize(new T.Vector2())
   p.start=xyz.length/3
   p.faces=[]
   for(const v of pts){
     const x=v.x-center.x,y=v.y-center.y
     const sx=center.x+x*.93,sy=center.y+y*.9
     xyz.push(v.x,v.y,-.54,v.x,v.y,-.02,sx,sy,0,sx,sy,0)
     uv.push(0,0,0,0,0,0,.5+x/size.x,.5+y/size.y)
     tint.push(1,1,1,1,1,1,1,1,1,1,1,1)
     state.push(-1,0,0,0,-1,0,0,0,-1,0,0,0,0,0,0,0)
   }
   for(const [a,b,c] of T.ShapeUtils.triangulateShape(pts.slice(),[])){
     p.faces.push(p.start+a*4+3,p.start+b*4+3,p.start+c*4+3)
   }
   const ccw=!T.ShapeUtils.isClockWise(pts)
   for(let i=0;i<pts.length;i++){
     const j=(i+1)%pts.length
     const a=p.start+(ccw?i:j)*4,b=p.start+(ccw?j:i)*4
     p.faces.push(a,b,b+1,a,b+1,a+1,a+1,b+1,b+2,a+1,b+2,a+2)
   }
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
 geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 geo.setAttribute('color',new T.Float32BufferAttribute(tint,3))
 geo.setAttribute('crop',new T.Float32BufferAttribute(state,4))
 geo.setIndex(plots.flatMap(p=>p.faces))
 geo.index.setUsage(T.DynamicDrawUsage)
 geo.computeVertexNormals()
 const material=new T.MeshStandardMaterial({vertexColors:true,roughness:1,flatShading:true})
 const atlas=cropAtlas(),grain=soilDetail()
 material.onBeforeCompile=shader=>{
   shader.uniforms.harvest={value:atlas}
   shader.uniforms.grain={value:grain}
   const varyings='varying vec4 bed; varying vec2 st; varying vec2 field;\n'
   shader.vertexShader='attribute vec4 crop;\n'+varyings+shader.vertexShader.replace('#include <begin_vertex>',`
     #include <begin_vertex>
     bed=crop; st=uv; field=position.xy;
   `)
   shader.fragmentShader='uniform sampler2D harvest, grain;\n'+varyings+shader.fragmentShader.replace('#include <color_fragment>',`
     #include <color_fragment>
     if (bed.x>=-.5){
       vec2 uvBed=.024+st*.952;
       float kind=floor(bed.x+.5);
       vec2 cell=vec2(mod(kind,3.),floor(kind/3.));
       vec3 leaves=texture2D(harvest,(uvBed+cell)/vec2(3.,2.)).rgb;
       vec3 soil=texture2D(harvest,uvBed/vec2(3.,2.)).rgb;
       float coverage=smoothstep(.0,.56,bed.y)*.7+.30;
       vec3 fieldColor=mix(soil,leaves,coverage*(1.-bed.w));
       vec3 dry=fieldColor*vec3(1.32,.82,.45)+vec3(.155,.062,.016);
       vec3 noise=texture2D(grain,field*.61).rgb;
       diffuseColor.rgb=mix(fieldColor,dry,bed.z)*noise*1.17;
     }
   `)
 }
 const mesh=new T.Mesh(geo,material)
 mesh.receiveShadow=true
 scene.add(mesh)
 const {crop,color:tints}=geo.attributes
 function paint(p,z,border,coverage){
   if(p.border!==border){
     p.border=border
     color.set(border)
     for(let i=0;i<p.pts.length;i++){
       const k=p.start+i*4
       tints.setXYZ(k,color.r*.59,color.g*.54,color.b*.48)
       tints.setXYZ(k+1,color.r,color.g,color.b)
       tints.setXYZ(k+2,color.r*.8,color.g*.8,color.b*.8)
     }
     tints.needsUpdate=true
   }
   if(p.phase===z.growth&&p.dry===z.dry&&p.coverage===coverage&&p.kind===z.crop)return
   p.phase=z.growth;p.dry=z.dry;p.coverage=coverage;p.kind=z.crop
   const id=Math.max(0,crops.indexOf(z.crop))
   for(let i=0;i<p.pts.length;i++)crop.setXYZW(p.start+i*4+3,id,(z.growth||0)/100,z.dry?1:0,coverage)
   crop.needsUpdate=true
 }
 function filter(){
   let count=0
   for(const p of plots)if(p.active){
     geo.index.array.set(p.faces,count)
     count+=p.faces.length
   }
   geo.setDrawRange(0,count)
   geo.index.needsUpdate=true
 }
 return {paint,filter,dispose(){atlas.dispose();grain.dispose()}}
}

function flags(scene,count){
 const geo=new T.BoxGeometry()
 const mesh=new T.InstancedMesh(geo,new T.MeshStandardMaterial(),count*4)
 mesh.frustumCulled=false
 scene.add(mesh)
 const transform=new T.Matrix4()
 function block(hex,x,y,z,w,d,h){
   transform.makeScale(w,d,h).setPosition(x,y,z)
   mesh.setMatrixAt(mesh.count,transform);mesh.setColorAt(mesh.count++,color.set(hex))
 }
 function add(x,y){
   block(0x744c2c,x,y,.88,.048,.048,1.76)
   block(0xff501f,x+.29,y,1.59,.58,.055,.38)
   block(0xfff5cc,x+.29,y-.031,1.63,.048,.01,.17)
   block(0xfff5cc,x+.29,y-.031,1.49,.048,.01,.04)
 }
 function finish(){
   mesh.visible=mesh.count>0
   if(mesh.visible)mesh.instanceMatrix.needsUpdate=mesh.instanceColor.needsUpdate=true
 }
 return {add,begin:()=>mesh.count=0,finish}
}

// Sembrar una vez por parcela y reutilizar sus posiciones. Una llamada
// por especie y nivel de detalle visible. Al cambiar de hora o de cámara
// solo se copian al búfer los grupos en los que cambió alguna planta.
function plantBatches(scene){
 const groups=new Map(),breeze={value:0},material=cropMaterial(breeze)
 function begin(now){
   breeze.value=now*.001
   for(const b of groups.values()){b.num=0;b.count=0;b.dirty=false}
 }
 function include(field,geometry,shade,height,dry){
   if(!field.count)return
   const key=2*geometry.id+Number(shade)
   let b=groups.get(key)
   if(!b){
     b={geometry,shade,fields:[],num:0,count:0}
     groups.set(key,b)
   }
   if(b.fields[b.num]!==field||field.height!==height||field.dry!==dry||field.key!==key)b.dirty=true
   field.height=height;field.dry=dry;field.key=key
   b.fields[b.num++]=field
   b.count+=field.count
 }
 function finish(){
   for(const b of groups.values()){
     b.fields.length=b.num
     if(!b.count){if(b.mesh)b.mesh.visible=false;continue}
     let mesh=b.mesh
     if(!mesh||mesh.instanceMatrix.count<b.count){
       if(mesh){mesh.removeFromParent();mesh.dispose()}
       const capacity=Math.max(256,Math.ceil(b.count*1.35))
       mesh=b.mesh=new T.InstancedMesh(b.geometry,material,capacity)
       mesh.instanceColor=new T.InstancedBufferAttribute(new Float32Array(capacity*3),3)
       mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
       mesh.instanceColor.setUsage(T.DynamicDrawUsage)
       mesh.frustumCulled=false;mesh.receiveShadow=true;mesh.castShadow=b.shade
       scene.add(mesh);b.dirty=true
     }
     mesh.visible=true
     if(!b.dirty&&mesh.count===b.count)continue
     mesh.count=b.count
     const matrices=mesh.instanceMatrix.array,tints=mesh.instanceColor.array
     let offset=0
     for(const f of b.fields){
       const end=offset+f.count
       matrices.set(f.matrix,offset*16)
       tints.set(f.colors,offset*3)
       for(let i=offset;i<end;i++)matrices[i*16+10]*=f.height
       if(f.dry){
         color.setHex(0xffbc6a)
         for(let i=offset;i<end;i++){
           tints[3*i+1]*=color.g;tints[3*i+2]*=color.b
         }
       }
       offset=end
     }
     for(const a of [mesh.instanceMatrix,mesh.instanceColor]){
       a.clearUpdateRanges()
       a.addUpdateRange(0,b.count*a.itemSize)
       a.needsUpdate=true
     }
   }
 }
 return {begin,include,finish}
}

export function parcels(scene,zones,boot,grid){
 const plots=zones.map(({polygon,region},i)=>{
   const pts=region||polygon.map(([x,y])=>new T.Vector2((x-y)/141.42,(x+y-2160)/141.42))
   const box=new T.Box2().setFromPoints(pts),center=box.getCenter(new T.Vector2())
   const bounds=new T.Sphere(new T.Vector3(center.x,center.y,.65),Math.hypot(box.min.distanceTo(center),1.25))
   return {pts,box,center,bounds,district:boot.plots[i].district||0}
 })
 const base=terrain(scene,plots),alerts=flags(scene,plots.length)
 const label=new T.LineLoop(new T.BufferGeometry(),new T.LineBasicMaterial({color:0xfff8b1}))
 scene.add(label)
 const cache=new Set(),beds=plantBatches(scene)
 let current,selection
 function discard(p){
   p.field=null;cache.delete(p)
 }
 function update(w,index,communities){
   if(index!==selection){
     selection=index
     label.geometry.dispose()
     if(index>=0)label.geometry=new T.BufferGeometry().setFromPoints(plots[index].pts)
     label.position.z=.026
   }
   current=w
   const occupied=new Map()
   if(w.lab?.flags?.sinMagia)for(const b of Object.values(w.fabricas?.plants||{})){
     if(b.x==null||b.plot==null)continue
     if(!occupied.has(b.plot))occupied.set(b.plot,[])
     occupied.get(b.plot).push(b)
   }
   for(const [i,p] of plots.entries()){
     const z=w.plots[i]
     p.buildings=occupied.get(i)
     const plan=p.buildings?.map(b=>[b.x,b.y,b.workX,b.workY,b.halfWidth,b.halfDepth].join(',')).join('/')
     if(p.field&&(p.kind!==z.crop||plan!==p.plan))discard(p)
     p.plan=plan
     p.rim=communities?communities[z.community]:i===selection?0xffda55:0xd4ac70
     if(z.fenced&&!p.fence){p.fence=buildFence(p.pts,grid.coating?.(finishId.wood));scene.add(p.fence)}
     // La misma cerca física se conserva aunque se oculte su dibujo.
     if(p.fence&&p.wasFenced!==!!z.fenced){
       p.wasFenced=!!z.fenced
       grid.physics.fence(i,p.fence,p.wasFenced)
       p.recover=p.wasFenced
     }
   }
 }
 function frame(view,camera,frustum,lab,now,vegetation,threshold=39){
   if(!current)return
   let changed=false
   alerts.begin()
   beds.begin(now)
   for(let i=0;i<plots.length;i++){
     const p=plots[i],z=current.plots[i]
     if(p.recover){p.recover=false;view.recover()}
     const active=frustum.intersectsSphere(p.bounds)&&view.centered(point.copy(p.bounds.center).project(camera))
     if(active!==p.active){p.active=active;changed=true}
     if(!active){
       if(p.field)p.field.visible=false
       if(p.fence)p.fence.visible=false
       continue
     }
     const scale=view.pixels(p.center)
     if(p.fence)p.fence.visible=p.wasFenced&&scale>=7
     if(z.alert&&lab.visible(i))alerts.add(z.x+.44,z.y)
     const planted=z.crop!=='empty'&&z.cycle>0&&!z.waitingSeed&&!z.prep
     const layer=vegetation&&planted&&scale>=15
     const amount=layer?smooth(scale,15,27):vegetation&&planted?0:1
     base.paint(p,z,p.rim,amount)
     if(layer&&!p.field){
       p.field=planting(z.crop,p.pts,i,true,p.buildings)
       cache.add(p)
     }
     if(p.field)p.field.visible=layer
     if(!layer)continue
     const height=(.1+.9*z.growth/100)*(.28+.72*amount)
     beds.include(p.field,foliage(z.crop,scale>=threshold),scale>=22,height,z.dry)
   }
   beds.finish()
   if(changed)base.filter()
   label.visible=selection>=0&&plots[selection].active
   alerts.finish()
   if(cache.size>64)for(const p of cache){
     if(!p.field.visible)discard(p)
     if(cache.size<=64)break
   }
 }
 return {plots,frame,update,dispose:base.dispose}
}
