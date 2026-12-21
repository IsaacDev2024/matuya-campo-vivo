import {ball,block,rod,tip,wheel,halfTurn,contact,plaster,clay,timber} from './piezas-rurales.js'

import {doorSize,wheelbarrow} from './medidas.js'

export const workshops={
 bloquera:{name:'Bloquera',wall:0xdbccb0,roof:0x4c6564,trim:0x9e4b2e},
 compostera:{name:'Compostera',wall:0xb68451,roof:0x496448,trim:0x464c31},
 quesera:{name:'Quesera',wall:0xfff3d5,roof:0x407693,trim:0x1b5169},
 molino:{name:'Molino',wall:0xf5d092,roof:0xb44c28,trim:0x7a3926},
 trapiche:{name:'Trapiche',wall:0xe4b055,roof:0x7a3e2f,trim:0x336a58}
}
const wood=0x784325,iron=0x354343,steel=0xb2c5c6,linen=0xf4e5ba

// El plano de la fachada está a 0,62 del centro. El eje local +X de la
// construcción se orienta hacia workX. El alero queda por encima del paso.
export function workshop(p,kind,detail){
 const {wall,roof,trim}=workshops[kind]||workshops.bloquera
 const base=.076,h=doorSize.height,w=doorSize.workWidth,center=base+h/2,top=base+h+.11
 p(block,0x968168,0,0,.038,1.24,1,.076)
 p(plaster,wall,-.105,0,(top+base)/2,1.03,1,top-base)
 p(block,trim,-.105,0,.137,1.04,1.01,.135)
 p(block,0x382b1b,.413,0,center,.016,w+.03,h)
 for(const s of [-1,1]){
   p(timber,wood,.581,s*.459,(top+base)/2,.069,.069,top-base)
   p(clay,roof,0,s*.273,top+.088,1.355,.594,.054,0,0,-s*.337)
 }
 if(kind==='trapiche')p(rod,iron,-.396,.273,top+.278,.128,.128,.665)
 if(!detail)return
 p(contact,0xffffff,.075,0,.014,2.32,1.74,1)
 p(plaster,0xcdaf87,.926,0,.011,.604,.545,.018)
 p(block,0xad9071,.699,0,.036,.16,.506,.049)
 for(let j=0;j<6;j++)p(timber,wall,-.104,0,top+.01+j*.029,1.024,1-j*.157,.031)
 p(block,trim,0,0,top+.196,1.39,.097,.05)
 p(block,trim,.58,0,top-.05,.063,.97,.10)
 p(block,0x543821,.423,0,center,.023,w,h)
 for(let j=-3;j<=3;j++)p(timber,wood,.44,j*w/7,center,.018,w/7-.004,h)
 p(ball,0xecaf49,.457,.122,base+doorSize.handle,.03,.03,.03)
 for(const side of [-1,1]){
   // Correas del techo, tablas de fachada y ventanas con dintel y alféizar.
   p(block,wood,0,side*.481,top-.025,1.28,.043,.076)
   p(block,trim,.419,side*(w/2+.027),center,.071,.054,h)
   for(let j=0;j<16;j++)p(block,roof,-.644+j*.086,side*.273,top+.118,.018,.59,.016,0,0,-side*.337)
   p(block,trim,.409,side*.463,(top+base)/2,.042,.073,top-base)
   p(block,trim,-.597,side*.48,(top+base)/2,.055,.066,top-base)
   p(block,trim,-.11,side*.507,.459,.494,.032,.352)
   p(block,0x294746,-.11,side*.528,.46,.436,.021,.285)
   p(block,linen,-.11,side*.545,.46,.021,.021,.29)
   p(block,linen,-.11,side*.545,.462,.433,.021,.025)
   p(block,wood,-.11,side*.54,.27,.544,.085,.044)
 }
 if(kind==='bloquera'){
   for(let i=0;i<3;i++)for(let j=0;j<3-i;j++){
     const y=-.406+j*.065+i*.035,z=.11+i*.069
     p(block,i===1?0xbaab94:0xa19a8a,.505,y,z,.162,.063,.067)
     for(const s of [-1,1])p(block,0x615f55,.505+s*.038,y,z+.034,.051,.034,.003)
   }
 }else if(kind==='compostera'){
   for(const s of [-1,1]){
     p(ball,0x674427,.5,s*.332,.186,.176,.238,.205)
     for(let i=0;i<3;i++)p(block,wood,.597,s*.333,.102+.058*i,.032,.235,.044)
     for(const j of [-1,1])p(block,trim,.61,s*.333+j*.101,.18,.041,.032,.225)
   }
 }else if(kind==='quesera'){
   for(const s of [-1,1]){
     p(rod,steel,.517,s*.322,.201,.168,.168,.238)
     p(rod,iron,.517,s*.322,.112,.175,.175,.017)
     p(ball,steel,.517,s*.322,.31,.17,.17,.088)
     p(rod,steel,.517,s*.322,.353,.102,.102,.073)
     p(rod,trim,.517,s*.322,.391,.116,.116,.017)
     p(wheel,steel,.517,s*.322,.412,.081,.093,.096,0,0,halfTurn)
   }
 }else if(kind==='molino'){
   for(let i=0;i<3;i++)p(ball,i===1?0xd5ab65:linen,.504,-.329,.122+i*.077,.186,.225,.124)
   p(rod,steel,.515,.315,.276,.129,.129,.316)
   p(tip,iron,.515,.315,.475,.191,.191,.218,0,Math.PI)
   p(rod,0xeab45c,.515,.315,.585,.183,.183,.01)
 }else if(kind==='trapiche'){
   p(rod,steel,-.396,.273,top+.6,.148,.148,.045)
   p(wheel,trim,.499,-.315,.378,.31,.31,.31,0,halfTurn)
   p(rod,iron,.519,-.315,.378,.056,.056,.167,0,halfTurn)
   for(let i=0;i<3;i++)p(block,wood,.503,-.315,.378,.02,.025,.259,0,0,i*Math.PI/3)
   p(rod,0x9f6126,.513,.33,.217,.165,.165,.28)
   for(const z of [.126,.313])p(rod,iron,.513,.33,z,.172,.172,.023)
 }
}

const loads={bloques:0x969082,compost:0x553a24,harina:linen,aceite:0xe69e22,abono:0x676335}
export const tyreRadius=wheelbarrow.radius
// Desplazamiento desde los pies del porteador. El centro del eje y el
// ángulo de la rueda se calculan a partir del avance real de la persona.
export function barrow(p,item,angle,grip,height,detail){
 const color=loads[item]||0x97836c
 p(contact,0xffffff,.31,0,.004,.54,.32,1)
 p(block,iron,.32,0,.177,.241,.173,.031)
 p(wheel,0x2a2621,.463,0,tyreRadius,tyreRadius*2,tyreRadius*2,.17,0,0,halfTurn)
 p(rod,steel,.463,0,tyreRadius,.044,.044,.065,0,0,halfTurn)
 p(block,0x527d82,.312,0,.211,.263,.186,.063)
 if(!detail){p(block,color,.312,0,.252,.214,.164,.048);return}
 for(let i=0;i<4;i++)p(block,steel,.463,0,tyreRadius,.092,.008,.007,0,angle+i*Math.PI/4)
 for(const s of [-1,1]){
   const reach=.39-grip
   p(block,wood,.39-reach*.5,s*wheelbarrow.halfGrip,(height+.169)/2,Math.hypot(reach,height-.169),.019,.022,0,Math.atan2(height-.169,reach))
   p(block,iron,grip,s*wheelbarrow.halfGrip,height,.068,.022,.021,0,.14)
   p(block,iron,.421,s*.032,.107,.154,.013,.016,0,.834)
   p(block,0x366672,.326,s*.094,.231,.292,.018,.082,0,0,-s*.22)
   p(block,steel,.326,s*.103,.272,.301,.016,.014)
   p(block,0x427578,.325+s*.134,0,.236,.018,.188,.085,0,s*.314)
 }
 if(item==='bloques'){
   for(const s of [-1,1])p(block,color,.321,s*.039,.28,.205,.074,.073)
 }else if(item==='aceite'){
   for(const s of [-1,1]){
     p(rod,color,.321+s*.051,0,.289,.098,.098,.101)
     p(rod,iron,.321+s*.051,0,.347,.049,.049,.026)
   }
 }else p(ball,color,.314,0,.255,.25,.176,.114)
}
