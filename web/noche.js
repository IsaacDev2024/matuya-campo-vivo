import * as T from 'three'

// Un lote de ventanas y otro de luces por puesto. No se añaden luces dinámicas.
export function nightScene(scene,panes,menu,focus){
 const cube=new T.BoxGeometry(),bulb=new T.SphereGeometry(1,10,6)
 const matrix=(x,y,z,w,d,h)=>new T.Matrix4().makeScale(w,d,h).setPosition(x,y,z)
 const windows=new T.InstancedMesh(cube,new T.MeshBasicMaterial({color:0xffc676}),Math.max(1,panes.length))
 windows.frustumCulled=false
 windows.count=0
 // La luz del umbral usa las mismas ventanas y horarios que el modelo.
 const porches=new T.InstancedMesh(new T.PlaneGeometry(),new T.ShaderMaterial({
   transparent:true,depthWrite:false,blending:T.AdditiveBlending,
   vertexShader:`varying vec2 uvDoor;
     void main(){
       uvDoor=uv;
       gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
     }`,
   fragmentShader:`varying vec2 uvDoor;
     void main(){
       float falloff=1.-smoothstep(.02,.50,length(uvDoor-.5));
       gl_FragColor=vec4(1.,.53,.16,.34*falloff);
     }`
 }),Math.max(1,panes.length))
 porches.frustumCulled=false
 porches.count=0
 scene.add(windows,porches)
 const booths=new Map(),options=new Map()
 function booth(key,x,y){
   const group=new T.Group()
   // El mercado ya tiene tres mostradores. Colgar la guirnalda del
   // toldo correspondiente en vez de superponer otro puesto de madrugada.
   const market=key==='mercado'||key==='horno'
   const width=market?.79:1
   group.position.set(market?(key==='horno'?-7.8:-4.2):x,market?8.84:y+1.32,0)
   if(!market){
     const paint=key==='plaza'?0xee8251:0x279e95
     const pieces=[]
     function box(c,x,y,z,w,d,h){pieces.push([c,matrix(x,y,z,w,d,h)])}
     for(const side of [-1,1]){
       box(0x774428,side,0,1.12,.073,.073,2.24)
       box(0x432619,side*.76,0,.35,.08,.39,.7)
     }
     box(paint,0,0,.4,1.93,.36,.54)
     box(0xc48449,0,0,.71,2.08,.48,.09)
     for(let i=-6;i<=6;i++)box(i%2?paint:0xffeab8,i*.16,-.02,1.77,.161,.68,.09)
     for(let i=-4;i<=4;i++)box(0xf7ddaf,i*.2,-.08,.84,.12,.12,.17)
     const stand=new T.InstancedMesh(cube,new T.MeshStandardMaterial(),pieces.length)
     pieces.forEach(([c,m],i)=>{stand.setMatrixAt(i,m);stand.setColorAt(i,new T.Color(c))})
     group.add(stand)
   }
   const bulbs=new T.InstancedMesh(bulb,new T.MeshBasicMaterial(),13)
   for(let i=0;i<13;i++){
     const t=i/6-1
     bulbs.setMatrixAt(i,matrix(t*width,-.06,market?1.26+.12*t*t:1.95+.3*t*t,.065,.065,.082))
     bulbs.setColorAt(i,new T.Color([0xffdf85,0xff9775,0xfff9dd,0x79ded6][i%4]))
   }
   const pool=new T.Mesh(new T.PlaneGeometry(width*3,3.5),new T.ShaderMaterial({
     transparent:true,depthWrite:false,blending:T.AdditiveBlending,
     vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
     fragmentShader:'varying vec2 v;void main(){float a=1.-smoothstep(.0,.5,length(v-.5));gl_FragColor=vec4(.98,.58,.18,a*.35);}'
   }))
   pool.position.set(0,-.9,.09)
   group.add(bulbs,pool)
   scene.add(group)
   return group
 }
 menu.addEventListener('change',()=>{
   const p=options.get(menu.value)
   if(p)focus(p.x,p.y,8)
 })
 return w=>{
   windows.count=porches.count=0
   if(w.night&&(w.minute>=1080||w.minute<360)){
     const awake=new Set(w.farmers.filter(a=>a.indoors&&a.action!=='Durmiendo').map(a=>a.home))
     for(const {id,x,y,z,width,height,shop} of panes){
       if(shop||!awake.has(id))continue
       windows.setMatrixAt(windows.count++,matrix(x,y,z,width,.009,height))
       if(z<.9)porches.setMatrixAt(porches.count++,matrix(x,y-.09,.075,1.26+width,1.65,1))
     }
     windows.instanceMatrix.needsUpdate=porches.instanceMatrix.needsUpdate=true
   }
   for(const g of booths.values())g.visible=false
   const active=new Set()
   for(const p of w.night?.places||[]){
     const id='night-'+p.key
     active.add(id)
     if(!options.has(id)){
       const option=new Option('',id)
       menu.add(option,1)
       options.set(id,{...p,option})
     }
     const o=options.get(id).option
     const label='☾ '+p.name+' · '+(p.staff+p.visitors)
     if(o.text!==label)o.text=label
     if(p.staff&&!['ronda','relevo'].includes(p.key)){
       if(!booths.has(id))booths.set(id,booth(p.key,p.x,p.y))
       booths.get(id).visible=true
     }
   }
   for(const [id,p] of options)if(!active.has(id)){
     if(menu.value===id)menu.value=''
     p.option.remove()
     options.delete(id)
   }
 }
}
