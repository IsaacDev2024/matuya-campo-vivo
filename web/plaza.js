// El mobiliario se fabrica con los lotes del terreno. Las piezas pequeñas
// solo se envían al dibujar sectores cercanos. Las bases fijan el paso.
import {finishId as surface} from './materiales.js'
import {display} from './bodega.js'

const oak=0x975631,walnut=0x683d26,cream=0xffedcd,iron=0x274849

export function parkBench({box,accent,physics,clad,block},x,y,side,z,width=1.6,column=null){
 const at=(c,u,v,h,w,d,t,r=0)=>accent(box,c,x+u,y+v*side,z+h,w,d,t,0,r*side)
 const l=width*.397
 // Cortar el asiento y el respaldo a ambos lados del pilar de la escuela.
 // La base del pilar ocupa el hueco del banco dentro del contorno original.
 const full=[[-width/2,width/2]]
 const spans=column===null?full:[[-width/2,column-.09],[column+.09,width/2]]
 const center=column===null?0:-column*.43
 for(const dx of [-l,center,l]){
   if(dx===center)at(iron,dx,0,.071,.045,.15,.142)
   else block(iron,x+dx,y,z+.071,.045,.15,.142)
   at(iron,dx,.09,.202,.034,.025,.193,-.12)
   at(iron,dx,-.02,.112,.034,.184,.022)
   if(dx!==center){
     at(iron,dx,-.02,.201,.03,.197,.019)
     at(iron,dx,-.079,.165,.024,.028,.073)
   }
   at(iron,dx,0,.011,.084,.166,.022)
 }
 if(column!==null)for(const k of [-1,1])at(iron,column+.125*k,.085,.201,.028,.026,.194,-.12)
 for(const k of [-1,0,1]){
   const wood=k?oak:0xb6753c
   for(const [a,b] of spans)clad(surface.wood,wood,x+(a+b)/2,y+side*k*.056,z+.135,b-a,.05,.021)
   for(const [a,b] of spans)clad(surface.wood,wood,x+(a+b)/2,y+side*(.086+.006*k),z+.234+.049*k,b-a,.025,.044,-.124*side)
 }
 // Un único contorno de paso cubre también los espacios entre listones.
 physics.piece('Banco',x,y,width/2,.106,z,z+.303)
}

// El vidrio comparte lote con la base y el remate. Solo la luz interior
// requiere un color sin sombrear al anochecer.
export function lamppost({box,pole,post,accent},x,y,high){
 const c=high?iron:0x564336,z=high?1.73:1.294,r=high?.1:.077
 const h=1.12*r
 post(c,x,y,(z-h-.1)*.5,high?.039:.033,z-h+.1)
 post(c,x,y,.116,high?.093:.073,.282)
 post(0xae7945,x,y,.232,high?.095:.075,.03)
 post(0xae7945,x,y,z-h-.137,r*.55,.039)
 post(c,x,y,z-h-.03,r*1.13,.065)
 post(0xffdf9b,x,y,z,r,h*2)
 post(c,x,y,z+h+.016,1.29*r,.041)
 post(c,x,y,z+h+.052,.73*r,.042)
 accent(pole,0xd29851,x,y,z+h+.092,.018,.018,.055)
 for(const s of [-1,1])for(const t of [-1,1])
   accent(box,c,x+.74*r*s,y+.74*r*t,z,.016,.016,h*2)
 return {z,r,h}
}

export function flowerBed({rock,accent,lump},rng,x,y){
 for(let i=0;i<6;i++){
   const u=x+(i-2.5)*.189,v=y+(rng()-.5)*.136
   // Una extracción del generador del territorio por mata.
   lump(i%2?0x517a31:0x3b7041,u,v,.223,.134,.139,.083)
   for(let j=0;j<4;j++){
     const a=(i*5+j)*1.59,h=.268+.043*Math.abs(Math.sin(a*3))
     const dx=.064*Math.cos(a),dy=.074*Math.sin(a)
     accent(rock,0x689137,u+dx,v+dy,.247,.071,.039,.066,a)
     accent(rock,[0xef6945,0xffb12e,0xffe09b,0xe6573c][(i+j)%4],u+dx,v+dy,h,.033,.029,.026,a)
   }
 }
}

export function marketStalls({box,pole,block,clad,post,roof,accent,lump},{panel,sign}){
 const trays=[]
 block(0xc9a172,-6,10,.001,6.4,4.9,.19)
 // Dos peldaños en el acceso entre suelo y losa.
 for(let i=0;i<2;i++)block(i?0xe5c28e:0xcaa577,-6,7.3+i*.17,-.09+i*.036,6.22,.175,.101+i*.072)
 for(const y of [10.38,12]){
   // Apoyar ambas vertientes de la galera sobre las vigas de carga.
   const soffit=1.57+2.65*.115+(.6625-Math.abs(y-11))*Math.tan(.44)-.053/Math.cos(.44)
   accent(box,walnut,-6,y,soffit-.046,5.42,.118,.112)
   for(const x of [-8.48,-6,-3.52]){
     post(walnut,x,y,.83,.064,1.56)
     accent(box,walnut,x,y,1.595+(soffit-1.595)/2,.127,.125,soffit-1.595)
   }
 }
 roof(-6,11,1.57,5.65,2.65,0xc4572e)
 for(let i=0;i<3;i++){
   const x=-7.8+1.8*i,c=[0xc64126,0x187965,0xe69b25][i]
   // Dejar paso real entre cajones. Los antiguos 0,232 apenas
   // permitían caminar y atrapaban a dos vecinos al cruzarse.
   const sx=.812,sy=.82,depth=y=>8.95+(y-8.95)*sy
   const trim=(color,u,y,z,w,d,h)=>accent(box,color,x+u*sx,depth(y),z,w*sx,d*sy,h)
   clad(surface.plank,oak,x,depth(9.53),.228,1.52*sx,1.12*sy,.268)
   clad(surface.wood,0xd79b5c,x,depth(9.525),.38,1.568*sx,1.16*sy,.038)
   for(const z of [.155,.312])trim(walnut,0,8.961,z,1.53,.031,.023)
   for(const side of [-1,1]){
     const u=side*.717
     post(walnut,x+u*sx,8.948,.573,.025,.956)
     trim(0xffd595,u,8.948,.36,.059,.06,.044)
     // El soporte llega a la cara inferior de la lona. El tirante comparte
     // el eje del pie derecho y termina en la correa, sin volar en el aire.
     const rear=depth(9.965),top=1.155+(rear-9.43)*Math.tan(.21)
     accent(box,walnut,x+u*sx,rear,(.399+top)/2,.041,.041,top-.399)
     accent(box,walnut,x+u*sx,9.43,1.125,.04,1.219,.036,0,.21)
     accent(box,oak,x+u*sx,9.069,.93,.037,.04,.36,0,-.761)
   }
   // Lona inclinada con cenefa festoneada, listón y dos soportes.
   block(walnut,x,8.936,1.023,1.7,.048,.05)
   for(let j=0;j<10;j++){
     const tone=j%2?cream:c,u=(j-4.5)*.18
     block(tone,x+u,9.43,1.155,.18,1.25,.031,.21)
     accent(box,tone,x+u,8.825,.998,.18,.03,.092)
     accent(pole,tone,x+u,8.824,.956,.09,.038,.03,0,Math.PI/2)
   }
   // La báscula ocupa un hueco del propio puesto central, sin salir al paso.
   if(i===1){
     trim(iron,0,9.349,.428,.398,.586,.058)
     trim(0x40685f,0,9.311,.526,.267,.328,.145)
     trim(iron,0,9.084,.549,.251,.122,.204)
     panel('scale',x,depth(9.019),.55,.192,.192)
     accent(pole,iron,x,depth(9.297),.643,.051,.051,.096)
     trim(0x9aaba7,0,9.283,.694,.411,.422,.026)
     for(const k of [-1,1])trim(0xb4c3b7,k*.203,9.283,.714,.025,.422,.025)
   }
   const labels=i===0?['banana','corn']:i===1?['yam']:['beans','rice']
   labels.forEach((key,j)=>sign(key,x+(labels.length===1?0:j?.298:-.298),8.946,.236,.391,.116))
   for(let j=0;j<6;j++){
     const u=(j-2.5)*.244,key=labels[j<3?0:1]||labels[0]
     for(const k of [0,1,2]){
       const y=9.16+k*.317,height=.415+k*.051
       // Un remache por cajón conserva el consumo del generador del
       // territorio. Los detalles del producto tienen su propia semilla.
       if(i===1&&(j===2||j===3)){
         lump(0x959d86,x+u*sx*1.26,depth(9.158+.181*k),.458,.006,.006,.005)
         continue
       }
       lump(0x674330,x+u*sx,depth(y-.16),height+.012,.006,.005,.006)
       trim(0x854e2b,u,y,(height+.399)/2,.221,.293,height-.395)
       for(const r of [-1,0,1])trim(r?0xac7548:0xbe8651,u+.069*r,y,height+.009,.064,.292,.019)
       for(const sign of [-1,1]){
         trim(0xc18548,u+sign*.111,y,height+.018,.014,.307,.055)
         trim(0xe0a259,u,y+sign*.151,height+.012,.236,.014,.044)
       }
       trays.push({key,x:x+u*sx,y:depth(y),z:height+.018,rank:k})
     }
   }
 }
 return display(trays.sort((a,b)=>a.rank-b.rank))
}

export function sportsGround({box,rock,block,clad,post,accent,lump,physics}){
 const green=0x458952,white=0xfff8de
 clad(surface.grass,green,-13,-16,.02,5.75,3.25,.18)
 const mark=(u,v,w,d,a=0)=>accent(box,white,-13+u,-16+v,.114,w,d,.006,a)
 const line=(u,v,w,d)=>block(white,-13+u,-16+v,.114,w,d,.006)
 line(0,0,.026,2.91)
 for(let i=0;i<36;i++){
   const t=i*Math.PI/18
   mark(.493*Math.cos(t),.493*Math.sin(t),.029,.09,t)
 }
 for(const k of [-1,1]){
   line(0,k*1.45,5.265,.026)
   line(k*2.62,0,.026,2.926)
   mark(k*1.975,0,.027,1.764)
   for(const sign of [-1,1]){
     mark(k*2.295,sign*.875,.657,.027)
     post(white,-13+k*2.62,-16+sign*.501,.434,.018,.641)
   }
   block(white,-13+k*2.62,-16,.758,.04,1.04,.041)
   const x=-13+k*2.82
   for(let n=-8;n<=8;n++)accent(box,cream,x,-16+n*.062,.43,.006,.006,.646)
   for(let h=0;h<=10;h++){
     accent(box,cream,x,-16,.114+h*.064,.006,1,.006)
     for(const side of [-1,1])accent(box,cream,x-k*.1,-16+side*.5,.114+h*.064,.204,.006,.006)
   }
   physics.piece('Red',x,-16,.004,.502,.111,.756)
   for(const s of [-1,1])physics.piece('Red',x-k*.1,-16+s*.5,.1,.004,.111,.756)
 }
 lump(white,-13.34,-16,.146,.036,.036,.036)
 for(let j=0;j<5;j++)accent(rock,0x315157,-13.34+.03*Math.cos(j*1.257),-16+.03*Math.sin(j*1.257),.153,.009,.009,.011)
}
