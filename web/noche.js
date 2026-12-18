import * as T from 'three'
import {texture} from './superficies.js'
import {counter,serves} from './paso-libre.js'

// Las luminarias de cada puesto se hornean en su material. El número de
// focos que evalúan los edificios no depende de cuántas casetas estén abiertas.
function warm(){
 const m=new T.MeshStandardMaterial({roughness:.82})
 m.onBeforeCompile=shader=>{
   shader.vertexShader='varying vec3 standPosition;\n'+shader.vertexShader.replace('#include <begin_vertex>',
     '#include <begin_vertex>\n standPosition=(instanceMatrix*vec4(position,1.)).xyz;')
   shader.fragmentShader='varying vec3 standPosition;\n'+shader.fragmentShader.replace('#include <lights_fragment_end>',`
     #include <lights_fragment_end>
     float light=1.-smoothstep(.06,.92,length(standPosition.yz-vec2(-.21,.79)));
     reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(1.,.55,.19)*(.18+.85*light);
   `)
 }
 return m
}

function lettering(cafe){
 const map=texture(512,112,ctx=>{
   ctx.fillStyle=cafe?'#0a423c':'#862f20'
   ctx.fillRect(0,0,512,112)
   ctx.lineWidth=3;ctx.strokeStyle='#f9bc66'
   ctx.beginPath();ctx.roundRect(9,9,494,94,22);ctx.stroke()
   ctx.fillStyle='#fff1c6'
   ctx.textAlign='center';ctx.textBaseline='middle'
   ctx.font='bold 74px Georgia, serif';ctx.fillText(cafe?'Café':'Comidas',256,62,331)
   for(const x of [57,455]){
     ctx.save();ctx.translate(x,56);ctx.rotate(.79);ctx.fillRect(-7,-7,14,14);ctx.restore()
   }
 })
 const sign=new T.Mesh(new T.PlaneGeometry(.754,.165),new T.MeshBasicMaterial({map}))
 sign.rotation.x=Math.PI/2;sign.position.set(0,-.148,.203)
 return sign
}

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
 const booths=new Map(),options=new Map(),material=warm()
 const mugs=new T.CylinderGeometry(.5,.438,1,16).rotateX(Math.PI/2)
 const locations=Array.from({length:4},()=>new T.Vector3(0,0,0))
 function booth(key,x,y){
   const group=new T.Group()
   // El mercado ya tiene tres mostradores. Colgar la guirnalda del
   // toldo correspondiente en vez de superponer otro puesto de madrugada.
   const site=counter({key,x,y}),market=site.market
   const width=market?.79:1
   group.position.set(site.x,site.y,0)
   const pieces=[]
   function box(c,x,y,z,w,d,h,angle=0){
     const m=matrix(x,y,z,w,d,h)
     if(angle)m.makeRotationY(angle).scale(new T.Vector3(w,d,h)).setPosition(x,y,z)
     pieces.push([c,m])
   }
   if(!market){
     const cafe=key==='cafe',paint=cafe?0x257f76:0xd7683f
     for(const side of [-1,1]){
       box(0x774428,side,0,.554,.05,.05,1.015)
       box(0x432619,side*.76,0,.201,.061,.28,.303)
       box(0xe8bc75,side,0,.338,.064,.065,.046)
     }
     box(0x603821,0,0,.198,1.93,.265,.274)
     for(let i=-10;i<=10;i++)
       box(i%2?paint:new T.Color(paint).multiplyScalar(1.16),i*.09,-.135,.203,.086,.018,.228)
     box(0xab6132,0,0,.338,2.08,.32,.042)
     box(0xffca83,0,-.157,.339,2.08,.013,.027)
     box(0xc77a30,0,-.142,.092,1.93,.018,.021)
     for(let i=-6;i<=6;i++){
       box(i%2?paint:0xffeab8,i*.16,.073,1.04,.16,.846,.034)
       box(i%2?paint:0xffeab8,i*.16,-.35,.996,.16,.026,.079)
     }
     group.add(lettering(cafe))
     const round=[]
     const vessel=(color,x,y,z,d,h)=>round.push([color,matrix(x,y,z,d,d,h)])
     // El diámetro de la taza es 9 cm. Bandejas y vajilla son decorado.
     for(let i=-3;i<=3;i++){
       const x=i*.182,y=.011+.067*Math.sin(i*5)
       if(cafe){
         vessel(0xffead1,x,y,.362,.057,.006)
         vessel(i%2?0xe88b43:0xfff2d3,x,y,.381,.03,.033)
         vessel(0x4b2110,x,y,.397,.025,.003)
         box(0xffcf8c,x+.017,y,.381,.012,.006,.016)
       }else{
         vessel(0xffefd2,x,y,.367,.096,.016)
         vessel(i%2?0xbb652e:0xe8b342,x,y,.379,.063,.013)
         vessel(0x6d953a,x+.019,y,.387,.024,.013)
       }
     }
     for(const s of [-1,1]){
       const x=s*.78
       vessel(0x2c2929,x,0,.369,.153,.023)
       vessel(cafe?0x9b5032:0xc1b4a2,x,0,.445,.134,.133)
       vessel(0xebc283,x,0,.502,.137,.021)
       vessel(0x60554b,x,0,.523,.114,.021)
       vessel(0x282829,x,0,.546,.034,.028)
       for(const k of [-1,1])box(0x342c21,x+.081*k,0,.48,.037,.042,.016)
     }
     const dishes=new T.InstancedMesh(mugs,material,round.length)
     round.forEach(([c,m],i)=>{dishes.setMatrixAt(i,m);dishes.setColorAt(i,new T.Color(c))})
     group.add(dishes)
   }
   const bulbs=new T.InstancedMesh(bulb,new T.MeshBasicMaterial(),13)
   const line=t=>market?.836+.069*t*t:.801+.15*t*t
   const front=market?-.065:-.347
   for(let i=0;i<13;i++){
     const t=i/6-1,h=line(t)
     bulbs.setMatrixAt(i,matrix(t*width,front,h,.027,.027,.035))
     bulbs.setColorAt(i,new T.Color([0xffe596,0xffaf74,0xfff9d7,0x8bdfc8][i%4]))
     if(i){
       const dz=h-line(t-1/6)
       box(0x322921,(t-1/12)*width,front,h+.039-dz/2,Math.hypot(width/6,dz),.008,.008,-Math.atan2(dz,width/6))
     }
     box(0x594831,t*width,front,h+.036,.026,.026,.018)
   }
   const stand=new T.InstancedMesh(cube,material,pieces.length)
   pieces.forEach(([c,m],i)=>{stand.setMatrixAt(i,m);stand.setColorAt(i,new T.Color(c))})
   group.add(stand)
   // Dibujar el reflejo del puesto y las trece aureolas de la hilera
   // con la misma llamada. Los planos pequeños siempre miran a la cámara.
   const pool=new T.InstancedMesh(new T.PlaneGeometry(),new T.ShaderMaterial({
     transparent:true,depthWrite:false,blending:T.AdditiveBlending,
     vertexShader:`varying vec2 v;varying vec2 lamp;
       void main(){
         v=uv;
         float side=instanceMatrix[0].x;
         lamp=vec2(step(side,.8),mod(float(gl_InstanceID),2.));
         if(lamp.x<.5)gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
         else{
           vec4 p=modelViewMatrix*instanceMatrix[3];
           p.xy+=position.xy*side;
           gl_Position=projectionMatrix*p;
         }
       }`,
     fragmentShader:`varying vec2 v;varying vec2 lamp;
       void main(){
         float d=length(v-.5);
         float a=1.-smoothstep(0.,.5,d);
         vec3 tint=mix(vec3(.99,.59,.18),vec3(1.,.75,.4),lamp.x*lamp.y);
         gl_FragColor=vec4(tint,mix(.42*a,.21*a*a,lamp.x));
       }`
   }),14)
   pool.setMatrixAt(0,matrix(0,-.73,market?.1:.06,width*3.22,3.78,1))
   for(let i=0;i<13;i++){
     const t=i/6-1
     pool.setMatrixAt(i+1,matrix(t*width,front,line(t),.39,.39,.39))
   }
   group.add(bulbs,pool)
   scene.add(group)
   return group
 }
 menu.addEventListener('change',()=>{
   const p=options.get(menu.value)
   if(p)focus(p.x,p.y,8)
 })
 function update(w,ready){
   let lit=0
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
     if(serves(p,ready)){
       if(!booths.has(id))booths.set(id,booth(p.key,p.x,p.y))
       const stand=booths.get(id)
       stand.visible=true
       if(lit<locations.length)locations[lit++].set(stand.position.x,stand.position.y,1)
     }
   }
   for(let i=lit;i<locations.length;i++)locations[i].z=0
   for(const [id,p] of options)if(!active.has(id)){
     if(menu.value===id)menu.value=''
     p.option.remove()
     options.delete(id)
   }
 }
 update.lights={value:locations}
 return update
}
