// Posiciones de reposo deterministas, independientes del reloj de BESA.
// En primer plano se articulan cabeza, patas y cola dentro de cada espacio.
import * as T from 'three'
import {milking} from './medidas.js'
import {ball,rough,rod,tip,contact,profile} from './piezas-rurales.js'

const bovine=profile([
 [-.5,.01,.01,.04],[-.48,.34,.32,.06],[-.40,.46,.43,.05],[-.29,.49,.47,.01],
 [-.12,.47,.48,-.03],[.04,.49,.49,-.025],[.24,.48,.47],[.36,.44,.44,.03],
 [.46,.34,.37,.07],[.5,.01,.01,.08]
],16)
const bird=profile([
 [-.5,.01,.01,.31],[-.35,.34,.38,.10],[-.11,.50,.48,-.01],
 [.19,.48,.49],[.39,.38,.41,.03],[.5,.01,.01,.12]
],10)
const cows=[0x543525,0xfff7e9,0xac6033,0x37302b,0xdbb47d]
const hens=[0xe7dbbf,0xb1602c,0xfff7e4,0x653a26,0xf3d6a4,0xaf3e20,0x453c36]
const foot=0x342620,beak=0xf2a237,comb=0xb92b1a,eye=0x191510,white=0xfff4dc
const {sin,cos}=Math

// Manchas sobre el propio lomo. El patrón se conserva al girar la cámara
// y evita intersecciones entre dos superficies casi coincidentes.
export function coats(materials){
 const fur=new T.MeshStandardMaterial({roughness:.95})
 fur.onBeforeCompile=shader=>{
   shader.vertexShader='varying vec3 hidePoint;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
     #include <begin_vertex>
     hidePoint = position * vec3(2.4,1.,1.) + vec3(instanceMatrix[3].xy,0.);
   `)
   shader.fragmentShader='varying vec3 hidePoint;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
     #include <color_fragment>
     vec3 p = hidePoint;
     float patternValue = sin(5.*p.x+1.7*sin(3.*p.z+p.y))+.72*cos(7.3*p.z+3.1*p.y)
       +.29*sin(13.*p.x+7.*p.y+10.*p.z) + .116*cos(29.*p.z+13.*p.x);
     vec3 tint = diffuseColor.g>.65 ? vec3(.048,.034,.026) : vec3(.94,.86,.71);
     diffuseColor.rgb=mix(diffuseColor.rgb,tint,smoothstep(.58,.70,patternValue));
   `)
 }
 materials.set(bovine,fur)
}

// Ángulo de cabeza alrededor de la cruz. Incluso en el extremo bajo, el
// hocico queda sobre el pasto. Las cuatro pezuñas conservan sus apoyos.
export function cow(part,id,level,time){
 const skin=cows[id%cows.length],spot=id%5===1?0x382921:white
 if(level===0){
   part(rough,skin,0,0,.29,.63,.28,.30)
   part(rough,skin,.32,0,.34,.22,.155,.18)
   return
 }
 const phase=id*2.399+time*.91
 const low=(.5+.5*sin(phase))**1.6
 const pitch=-.36+1.47*low,nod=.73+.59*low
 const x=.205+.177*cos(pitch),z=.345-.177*sin(pitch)
 part(contact,0xffffff,0,0,.003,.88,.38,1)
 part(level===1?rough:bovine,skin,0,0,.299,.55,.225,.277)
 if(level===1)part(rough,spot,-.085,.001,.31,.17,.24,.231,0,.14)
 part(ball,skin,(.205+x)*.5,0,(.345+z)*.5,.257,.13,.17,0,pitch)
 part(ball,skin,x+.044*cos(nod),0,z-.044*sin(nod),.192,.129,.138,0,nod)
 const mx=x+.128*cos(nod),mz=z-.128*sin(nod)
 part(ball,0xd6a38b,mx,0,mz,.084,.126,.076,0,nod)
 for(const side of [-1,1]){
   for(const rear of [-1,1]){
     const u=.188*rear+side*(rear===1?.019:-.013),v=side*.067
     if(level===1){
       part(rough,skin,u,v,.127,.064,.06,.306)
       continue
     }
     // Grupa, corvejón y caña. Menor diámetro hacia la pezuña.
     part(ball,skin,u,v,.227,rear===1?.084:.13,.079,.21,0,rear*.16)
     part(ball,skin,u+rear*.009,v,.134,.049,.045,.122,0,rear*.085)
     part(rod,spot,u+rear*.012,v,.067,.033,.032,.087,0,-rear*.09)
     part(ball,foot,u+rear*.013+.007,v,.018,.057,.043,.036,0,-.1)
   }
   if(level===1)continue
   const flick=.12*sin(phase*4+side)
   part(ball,skin,x-.018,side*.082,z+.018,.056,.082,.031,side*.37,.12,side*(.24+flick))
   part(ball,0xda9980,x+.004,side*.092,z+.024,.018,.053,.018,side*.37,.12,side*.21)
   part(tip,0xdfc697,x-.034,side*.061,z+.064,.029,.026,.084,0,-.42,-side*.65)
   part(ball,eye,x+.038*cos(nod),side*.061,z-.031*sin(nod)+.016,.018,.014,.018)
   part(ball,white,x+.038*cos(nod)+.003,side*.067,z-.031*sin(nod)+.019,.005,.003,.005)
   part(ball,0x673d35,mx+.034*cos(nod),side*.029,mz-.034*sin(nod),.013,.014,.014)
 }
 if(level<2)return
 part(ball,spot,x+.024,0,z+.037,.059,.061,.032,0,nod*.56)
 part(ball,0xdca78c,-milking.back,0,.179,.134,.152,.076)
 for(const side of [-1,1])for(const s of [-1,1])
   part(rod,0xc78a76,-milking.back+s*milking.halfGrip,side*milking.side,
     milking.height-milking.ground,.013,.013,.042)
 const swing=.30*sin(phase*2.1)+.10*sin(phase*4.2)
 part(rod,skin,-.28,.12*sin(swing),.262,.019,.019,.243,0,.15,swing)
 part(ball,foot,-.30,.24*sin(swing),.262-.127*cos(swing),.035,.034,.101,0,.17,swing)
}

// El pico baja al suelo en pulsos cortos. Los dedos se apoyan en la
// misma superficie del patio y las alas conservan el color del plumaje.
export function hen(part,id,level,time){
 const plumage=hens[id%hens.length],dark=id%3===0?0x573b2c:plumage
 if(level===0){
   part(rough,plumage,0,0,.081,.159,.10,.116)
   return
 }
 const phase=id*2.399+time*(2.4+(id%5)*.15)
 const peck=Math.max(0,sin(phase))**5
 const a=-1.24+2.20*peck,x=.032+.063*cos(a),z=.086-.063*sin(a)
 part(contact,0xffffff,0,0,.002,.21,.139,1)
 part(level===1?rough:bird,plumage,0,0,.081,.132,.084,.094,0,.13*peck)
 part(ball,dark,-.063,0,.111,.081,.059,.047,0,.71)
 part(ball,plumage,(x+.032)/2,0,(z+.086)/2,.096,.048,.053,0,a)
 part(ball,plumage,x,0,z,.053,.046,.052)
 part(ball,comb,x-.004,0,z+.025,.038,.014,.026,0,-.23)
 part(tip,beak,x+.029,0,z-.006-.012*peck,.019,.017,.037,0,1.76+.53*peck)
 if(level===1)return
 part(ball,comb,x+.012,0,z-.021,.018,.016,.023)
 for(const s of [-1,1]){
   part(ball,dark,-.009,s*.034,.085,.096,.021,.059,0,.21)
   part(ball,plumage,-.012,s*.039,.091,.075,.017,.045,0,.16)
   part(ball,eye,x+.012,s*.020,z+.005,.009,.007,.009)
   const dx=s*.009
   part(rod,beak,dx,s*.017,.024,.006,.006,.043,0,.12)
   part(ball,beak,dx+.008,s*.017,.004,.032,.011,.007)
 }
}
