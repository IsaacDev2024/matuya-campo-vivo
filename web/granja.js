// Granja, potreros y fábricas campesinas (bandera sinMagia). Todo en coordenadas
// del servidor, plano XY con Z hacia arriba. Solo se dibuja lo que el estado trae:
// potreros convertidos por los hogares, sus vacas, las gallinas en el patio, las
// fábricas en la parcela de su dueño y la carretilla de quien lleva una carga.
import * as T from 'three'

const box=new T.BoxGeometry()
const mats=new Map()
const mat=c=>{if(!mats.has(c))mats.set(c,new T.MeshStandardMaterial({color:c,roughness:.86}));return mats.get(c)}
const KIND={
 bloquera:{name:'Bloquera',wall:0xb9b1a4,roof:0x6d6a64},
 compostera:{name:'Compostera',wall:0x8a6b45,roof:0x4f5d35},
 quesera:{name:'Quesera',wall:0xf2ead6,roof:0x3d6f96},
 molino:{name:'Molino',wall:0xd9c08c,roof:0x8e4b2c},
 trapiche:{name:'Trapiche',wall:0xc98f3d,roof:0x5b3b22}
}
const PILE={bloquera:0xa8a39a,compostera:0x4a3a26,quesera:0xf6e7a6,molino:0xf4ecd8,trapiche:0xd99a1d}
const LOAD={bloques:0x9c968c,compost:0x4a3a26,harina:0xf4ecd8,aceite:0xd99a1d,abono:0x6a7f3a}

function part(parent,color,x,y,z,a,b,c){
 const m=new T.Mesh(box,mat(color));m.position.set(x,y,z);m.scale.set(a,b,c)
 m.castShadow=true;m.receiveShadow=true;parent.add(m);return m
}
function label(text){
 const c=document.createElement('canvas');c.width=256;c.height=64
 const g=c.getContext('2d')
 g.fillStyle='#fffbecdd';g.beginPath();g.roundRect(2,6,252,52,14);g.fill()
 g.fillStyle='#2f3b2b';g.font='bold 30px system-ui,sans-serif';g.textAlign='center';g.textBaseline='middle'
 g.fillText(text,128,33,236)
 const s=new T.Sprite(new T.SpriteMaterial({map:new T.CanvasTexture(c),depthWrite:false,transparent:true}))
 s.scale.set(1.3,.33,1);return s
}
function cow(i){
 const g=new T.Group(),hide=i%3===0?0x3b2a22:i%3===1?0xf3efe6:0x8a5a35,patch=i%3===1?0x2b2622:0xf3efe6
 part(g,hide,0,0,.55,1.05,.42,.42)
 part(g,patch,.12,0,.62,.32,.43,.25)
 part(g,hide,.62,0,.7,.32,.26,.28)
 part(g,0xe2b6a4,.8,0,.63,.1,.2,.14)
 for(const [x,y] of [[.38,.14],[.38,-.14],[-.38,.14],[-.38,-.14]])part(g,0x2a2420,x,y,.18,.1,.1,.36)
 part(g,0x2a2420,-.55,0,.6,.06,.05,.36).rotation.y=.4
 g.scale.setScalar(.85);return g
}
function hen(i){
 const g=new T.Group()
 part(g,i%4?0xf7f2e8:0x9a5a2b,0,0,.1,.18,.12,.12)
 part(g,0xc93a2a,.09,0,.19,.05,.05,.06)
 part(g,0xe2a23b,.12,0,.16,.04,.03,.02)
 return g
}
function shed(kind){
 const k=KIND[kind]||KIND.bloquera,g=new T.Group()
 part(g,k.wall,0,0,.45,1.4,1.1,.9)
 const roof=part(g,k.roof,0,0,.98,1.6,1.3,.12);roof.rotation.x=.12
 part(g,0x3a2c20,.71,0,.33,.03,.42,.66)
 if(kind==='trapiche')part(g,0x6b6b6b,-.55,.45,1.2,.16,.16,.9)
 if(kind==='molino')part(g,0x8e8a80,.85,.45,.18,.36,.36,.36)
 if(kind==='compostera'){for(let i=0;i<3;i++)part(g,0x4a3a26,-.3+i*.32,-.85,.1,.28,.4,.2)}
 if(kind==='bloquera'){for(let i=0;i<4;i++)part(g,0xa8a39a,.2*i-.3,-.82,.07+(i%2)*.14,.18,.3,.12)}
 const tag=label(k.name);tag.position.set(0,0,1.55);tag.renderOrder=5;g.add(tag)
 return g
}
function barrow(){
 const g=new T.Group()
 part(g,0x4c6a7a,.0,0,.24,.42,.3,.12)
 const load=part(g,0x9c968c,0,0,.33,.34,.24,.1);g.userData.load=load
 part(g,0x2a2a2a,.25,0,.1,.16,.05,.16)
 part(g,0x6a4a2c,-.28,.1,.22,.32,.03,.03);part(g,0x6a4a2c,-.28,-.1,.22,.32,.03,.03)
 return g
}

export function farmyard(scene,floor){
 const root=new T.Group();root.name='Granja y fábricas';scene.add(root)
 const grass=new T.MeshStandardMaterial({color:0x7fa64a,roughness:.95})
 const yard=new T.MeshStandardMaterial({color:0xb79a6a,roughness:1})
 const barrows=[];let last=''
 const z=(x,y)=>floor.height?floor.height(x,y):0
 function draw(w){
   const on=!!w.lab?.flags?.sinMagia
   const pastures=on?w.plots.map((p,i)=>[p,i]).filter(([p])=>p.use==='potrero'):[]
   const homes=on?w.homes.filter(h=>h.animals&&(h.animals.gallinas||h.animals.vacas)):[]
   const plants=on?Object.entries(w.fabricas?.plants||{}).filter(([,p])=>p.x!=null):[]
   const key=JSON.stringify([pastures.map(([,i])=>i),homes.map(h=>[h.id,h.animals.gallinas,h.animals.vacas,h.pasture]),plants.map(([k,p])=>[k,p.x,p.y,Math.round(Math.log2(1+(p.stock||0)))])])
   if(key===last)return
   last=key
   for(const c of [...root.children])if(!c.userData.keep){root.remove(c)}
   root.visible=on
   if(!on)return
   for(const [p] of pastures){
     const g=new T.Mesh(new T.PlaneGeometry(3.5,3.4),grass);g.position.set(p.x,p.y,z(p.x,p.y)+.035);g.receiveShadow=true;root.add(g)
     for(const [dx,dy,a,b] of [[0,1.75,3.6,.05],[0,-1.75,3.6,.05],[1.8,0,.05,3.5],[-1.8,0,.05,3.5]])part(root,0x7a5a3a,p.x+dx,p.y+dy,z(p.x,p.y)+.28,a,b,.05)
   }
   for(const h of homes){
     const cows=h.animals.vacas||0
     if(cows&&h.pasture!=null){
       const p=w.plots[h.pasture]
       for(let i=0;i<cows;i++){
         const c=cow(h.id+i);const x=p.x+(i%2?.8:-.7),y=p.y+(i>1?-.9:.6)
         c.position.set(x,y,z(x,y));c.rotation.z=((h.id*37+i*91)%360)*Math.PI/180;root.add(c)
       }
     }
     const hens=Math.min(8,h.animals.gallinas||0)
     if(hens){
       const cx=h.x+.9,cy=h.y+1.1
       const pen=new T.Mesh(new T.CircleGeometry(.62,20),yard);pen.position.set(cx,cy,z(cx,cy)+.02);root.add(pen)
       for(let i=0;i<hens;i++){
         const a=i*2.4+h.id,r=.18+.32*((i*7)%5)/5
         const g=hen(i);g.position.set(cx+Math.cos(a)*r,cy+Math.sin(a)*r,z(cx,cy)+.02);g.rotation.z=a*1.7;root.add(g)
       }
     }
   }
   for(const [,p] of plants){
     const s=shed(p.kind);s.position.set(p.x,p.y,z(p.x,p.y));s.scale.setScalar(1.15);root.add(s)
     // Pila de lo producido que espera venta: crece con la bodega (escala logarítmica).
     const pile=Math.log2(1+(p.stock||0))/8
     if(pile>.02)part(s,PILE[p.kind]||0x9c968c,-.95,-.2,pile*.35,.5,.8,pile*.7)
   }
 }
 // Una carretilla delante de cada persona que lleva carga (acción «Llevando …»).
 function frame(roots,w){
   if(!w?.lab?.flags?.sinMagia||!roots.length){for(const b of barrows)b.visible=false;return}
   const actions=new Map(w.farmers.map(f=>[f.uid,f.action||'']))
   let n=0
   for(const r of roots){
     const act=actions.get(r.userData.uid)
     if(!act||!act.startsWith('Llevando')||r.userData.indoors||!r.visible)continue
     if(!barrows[n]){const b=barrow();b.userData.keep=true;root.add(b);barrows[n]=b}
     const b=barrows[n++],h=r.rotation.z
     const item=act.split(' ')[1]
     b.userData.load.material=mat(LOAD[item]||0x9c968c)
     b.position.set(r.position.x+Math.sin(h)*.42,r.position.y-Math.cos(h)*.42,r.position.z)
     b.rotation.z=h-Math.PI/2;b.visible=true
   }
   for(let i=n;i<barrows.length;i++)barrows[i].visible=false
 }
 return {draw,frame}
}
