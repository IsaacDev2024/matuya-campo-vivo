// Elementos que comparten las dos veredas. Las placas solo identifican
// lugares existentes. Las piezas de acabado no modifican las reservas.
const cream=0xf6e1b8,timber=0x875132,mahogany=0x5f3928

// Pliegues y caída desde la driza. Conservar las franjas de la tela
// aunque se vea desde el otro lado de la plaza.
function cloth(quad,x,y,z,width,height,bands){
 const point=(u,v)=>[x+u*width,y+.068*u*Math.sin(10*u+1.4*v),z-height*v-u*u*.083]
 for(let j=0;j<12;j++){
   const a=j/12,b=(j+1)/12
   for(const [lo,hi,c] of bands){
     const strip=[point(a,hi),point(b,hi),point(b,lo),point(a,lo)]
     quad('plain',strip,c);quad('plain',strip.reverse(),c)
   }
 }
}

// El quiosco conserva la base, la altura y los ocho apoyos. Cada curso de
// palma vuela ligeramente sobre el anterior. Desde abajo se ven el intradós
// y la madera que conduce la carga al anillo de los postes.
function kiosk({accent,pole},{edge,quad,sign,beam},x,y){
 const point=(i,r,z)=>[x+r*Math.cos(i*Math.PI/4),y+r*Math.sin(i*Math.PI/4),z]
 for(let i=0;i<8;i++){
   const sector=(r0,z0,r1,z1)=>[point(i,r0,z0),point(i+1,r0,z0),point(i+1,r1,z1),point(i,r1,z1)]
   quad('weave',sector(2.42,1.56,.17,2.73).reverse(),0xe4cba3)
   quad('plain',sector(2.42,1.56,2.42,1.604),0x805230)
   for(let n=0;n<9;n++){
     const r=2.42-n*.25,z=1.59+n*1.18/9
     const corner=sector(r,z+.014,r-.255,z+.137)
     quad('thatch',corner,n%2?0xfff8e6:0xf2e3cc)
     if(n)quad('plain',sector(r,z-.006,r,z+.014),0x83512e)
   }
   const [px,py]=point(i,1.69,0)
   accent(pole,mahogany,px,py,1.758,.086,.086,.331)
   accent(pole,timber,px,py,1.525,.105,.105,.079)
   accent(pole,timber,px,py,.226,.103,.103,.213)
   beam(mahogany,point(i,1.69,1.687),point(i+1,1.69,1.687),.097,.108)
   beam(mahogany,point(i,2.42,1.56),point(i,.1,2.729),.071,.105)
   beam(timber,point(i,1.69,1.363),point(i,2.218,1.64),.05,.083)
   beam(timber,point(i,1.69,1.3),point(i,1.148,2.17),.052,.071)
 }
 accent(pole,timber,x,y,2.745,.185,.185,.101)
 accent(pole,mahogany,x,y,2.817,.093,.093,.073)
 sign('network',x,y-2.173,1.402,1.36,.195)
 for(const k of [-1,1])edge(mahogany,x+.506*k,y-2.173,1.527,.026,.036,.139)

 // Mostrador octogonal y armarios comunales, dentro de los cuerpos actuales.
 for(const z of [.153,.647,.702])accent(pole,z<.2?mahogany:timber,x,y,z,.766,.766,.036)
 for(let i=0;i<8;i++){
   const [cx,cy]=point(i,.755,0)
   edge(timber,cx,cy,.397,.044,.043,.493,i*Math.PI/4)
 }
 for(const k of [-1,1]){
   const sx=x+k*1.3
   edge(mahogany,sx,y,.539,.395,1.704,.036)
   for(let j=-1;j<=1;j++){
     edge(timber,sx-k*.195,y+j*.541,.328,.022,.504,.302)
     edge(mahogany,sx-k*.212,y+j*.541,.328,.022,.436,.246)
     edge(0xc28f57,sx-k*.23,y+j*.541,.378,.028,.093,.022)
   }
 }
}

export function civicBuildings(craft,carver,places,minute){
 const {accent,pole}=craft
 const {edge,sign,beam,panel,closeRoof,dial,quad}=carver
 const site=id=>places.find(p=>p.id===id)

 const {x:hall}=site('government')
 closeRoof(hall,11.2,2.06,4.85,3.94,mahogany)
 closeRoof(hall,11.2,3.62,1.53,1.83,mahogany)
 edge(cream,hall,11.6,1.975,4.9,2.62,.079)
 edge(0xdbb97c,hall,9.378,2.078,5.14,.071,.092)
 panel('screen',hall,10.294,1.787,4.45,.132)
 for(let i=-2;i<=2;i++){
   const x=hall+i*.92
   accent(pole,cream,x,9.64,1.801,.164,.164,.092)
   accent(pole,0xe0c897,x,9.64,1.739,.148,.148,.042)
   accent(pole,cream,x,9.64,.635,.16,.16,.041)
 }
 for(const k of [-1,1]){
   panel('slats',hall+k*.772,11.2,3.143,.81,.38,k*Math.PI/2)
   panel('screen',hall+k*2.433,11.6,1.519,2.02,.218,k*Math.PI/2)
   for(const u of [.51,1.57])panel('window',hall+k*u,12.908,.987,.682,.792,Math.PI)
 }
 panel('screen',hall,12.909,1.621,4.48,.193,Math.PI)
 sign('government',hall,9.18,1.897,1.36,.202)
 for(const k of [-1,1])edge(mahogany,hall+.555*k,9.297,1.922,.044,.21,.047)
 cloth(quad,hall+2.71,9.41,3.19,1,.6,[[0,.5,0xf9cf2d],[.5,.75,0x2353a6],[.75,1,0xc33b32]])
 const clock=dial(hall,10.334,3.13,minute)

 const {x,y}=site('network')
 kiosk(craft,carver,x,y)
 sign('market',-6,9.614,1.521,1.529,.219)
 for(const k of [-1,1])beam(timber,[-6+2.48*k,10.38,1.243],[-6+2.48*k,9.74,1.555],.073)

 for(const {id,x,y,group} of places.filter(p=>p.group!=null)){
   const color=group?0x704584:0x246b62
   closeRoof(x-.42,y,1.68,3.2,2.78,mahogany)
   sign(id,x-.42,y-1.196,1.545,1.205,.172)
   panel('slats',x-.42,y+1.166,1.279,2.492,.298,Math.PI)
   for(const k of [-1,1]){
     const u=x-.42+k*1.127
     panel('screen',u,y-1.166,1.282,.65,.234)
     edge(color,u,y-1.171,.239,.94,.033,.231)
     edge(mahogany,x-.42+k*.725,y-1.207,.806,.087,.074,1.353)
   }
   panel('slats',x-2.027,y,1.338,1.824,.242,-Math.PI/2)
   for(let i=0;i<5;i++){
     const z=.28+.32*Math.floor(i/3),v=y-.57+i%3*.44
     for(const k of [-1,1])edge(timber,x-2.22,v,z+k*.105,.332,.375,.046)
     edge(mahogany,x-2.22,v-.184,z+.057,.118,.014,.041)
   }
   // Registros de la escalera exterior del silo.
   for(const s of [-1,1])edge(mahogany,x+1.65+s*.115,y-.678,1.045,.029,.039,1.919)
   for(let j=1;j<20;j++)edge(cream,x+1.65,y-.682,.032+j*.099,.25,.035,.018)
 }

 for(const id of ['school','clinic']){
   const {x}=site(id),school=id==='school',color=school?0x316c62:0x2a766d
   for(const k of [-1,1]){
     panel('screen',x+k*1.329,9.842,1.519,1.527,.153)
     panel('screen',x+k*2.258,11,1.412,1.847,.227,k*Math.PI/2)
     panel('screen',x+k*1.085,12.158,1.4,1.898,.234,Math.PI)
     for(const v of [10.553,11.447])panel('shutters',x+k*2.258,v,.828,.591,.554,k*Math.PI/2)
     for(const u of [.94,1.7]){
       panel('slats',x+k*u,9.781,.535,.538,.213)
       edge(color,x+k*u,9.783,.409,.582,.062,.039)
     }
     for(const u of [.624,1.658])panel('window',x+k*u,12.158,.819,.716,.561,Math.PI)
   }
   if(school){
     closeRoof(x,11,1.68,4.5,2.86,mahogany)
     closeRoof(x,9.426,1.69,1.097,1.76,0xc3763d,Math.PI/2)
     edge(0xb2693c,x,9.218,1.628,1.678,.688,.127)
     sign('school',x,8.852,1.675,1.205,.187)
     panel('slats',x,8.87,1.878,.467,.106)
     for(const k of [-1,1]){
       edge(cream,x+.723*k,9.075,.263,.159,.158,.288)
       beam(mahogany,[x+.723*k,9.074,1.193],[x+.401*k,9.074,1.574],.065)
     }
     cloth(quad,19.2,9,2.67,.78,.38,[[0,1,0xf2c540]])
   }else{
     sign('clinic',x,8.753,1.461,1.706,.186)
     for(const k of [-1,1]){
       accent(pole,color,x+.928*k,8.86,.22,.083,.083,.21)
       accent(pole,color,x+.928*k,8.86,1.387,.089,.089,.088)
     }
     panel('slats',x+1.31,10.694,2.134,.899,.285)
     panel('slats',x+1.851,11.1,2.134,.626,.285,Math.PI/2)
     edge(0x487f79,x+1.31,11.1,2.363,1.118,.857,.053)
   }
 }
 const {x:chapel}=site('faith')
 closeRoof(chapel,-16,1.86,3.2,3,timber)
 closeRoof(chapel,-16.8,2.93,1,1.37,timber)
 for(const k of [-1,1]){
   const x=chapel+.967*k
   panel('shutters',x,-17.307,1.074,.418,.812)
   edge(cream,x,-17.332,.638,.526,.099,.079)
   edge(cream,x,-17.332,1.515,.526,.099,.079)
   panel('screen',chapel+k*1.608,-16,1.594,1.992,.226,k*Math.PI/2)
 }
 panel('slats',chapel,-14.692,1.519,2.28,.235,Math.PI)
 edge(0x6e503c,chapel,-17.386,2.855,.704,.052,.059)
 accent(pole,0xc18c42,chapel,-17.415,2.467,.227,.078,.059)
 return clock
}
