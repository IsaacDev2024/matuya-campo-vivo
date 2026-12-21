// Patronaje en el espacio del esqueleto. Cada prenda se apoya en el mismo
// perfil de hombro, pecho y cintura que la camisa, aun al inclinar el torso.
import * as T from 'three'
import {shape,fitLimb} from './cuerpo.js'

const cache=new Map()
const collar=shape([
 [.69,.092,.086,.001],[.695,.089,.085,.001],[.71,.078,.076,.002],
 [.714,.073,.07,.004],[.715,.062,.062,.005],[.709,.058,.059,.006]
],24,.012,true)
const round=shape([
 [.702,.091,.084],[.713,.085,.081],[.716,.078,.074],[.712,.059,.056]
],20,.018,true)

const band=shape([
 [.363,.163,.122],[.365,.171,.126],[.383,.17,.126],[.388,.165,.123]
],24,.007,true)
const sleeve=shape([
 [-.139,.055,.06],[-.132,.061,.067],[-.119,.059,.066],[-.115,.061,.068],
 [-.109,.058,.065],[-.075,.061,.071],[-.06,.062,.075],[-.042,.066,.079],
 [-.022,.069,.08],[.003,.064,.075],[.01,.059,.068],[.018,.044,.059],
 [.024,.024,.042],[.026,.001,.002]
],16,.035,true)
const shortSleeve=shape([
 [-.136,.06,.065],[-.102,.057,.068],[-.05,.066,.076],[-.02,.068,.078],
 [.01,.062,.07],[.024,.04,.054],[.031,.001,.003]
],10,.025,true)
const bag=shape([
 [-.09,.012,.015],[-.086,.064,.032,.006,.61],[-.069,.076,.042,.003,.52],
 [-.031,.087,.043,0,.58],[.039,.08,.044,0,.56],[.071,.072,.036,0,.57],
 [.083,.063,.024,0,.62],[.085,.001,.002]
],20,.024,true)
const bagTrim=shape([
 [.025,.081,.045,0,.56],[.038,.082,.046,0,.56],[.044,.082,.045,0,.56]
],20,.023,true)

function profile(fit){
 const belly=fit==='ancho'?.016:fit==='entallado'?-.012:0
 const bust=fit==='entallado'?.014:0
 return [
   [.364,.136,.100],[.376,.153,.111],[.391,.159,.118],
   [.398,.169,.122+belly*.23,-.004],[.411,.157,.114+belly*.45,-.002],
   [.424,.165+belly*.5,.118+belly*.7,-.003],[.441,.159+belly,.115+belly,-.002],
   [.483,.149+belly,.108+belly,.001],[.528,.157+belly*.4,.11+belly*.6+bust*.48,.002],
   [.574,.176,.122+bust,-bust*.4],[.61,.185,.124+bust*.62,-bust*.32],
   [.645,.198,.113,.003],[.665,.205,.101,.004],[.68,.187,.093,.004],
   [.688,.158,.085,.004],[.698,.119,.08,.002],[.71,.078,.068,.003],[.713,.008,.012]
 ]
}
const wrinkle=(a,z)=>1+.019*Math.sin(6*a+z*9)+.012*Math.cos(10*a-z*8)

// Medio torso y manga forman una única superficie. El hueco de la sisa
// conecta las filas de la camisa con anillos cada vez más próximos al brazo.
// Su rotación parte de cero en el trapecio y llega al 100 % en el puño.
function shoulder(rows,k,medium){
 const width=medium?10:16,span=medium?2:3
 const center=width/2,lo=center-span,hi=center+span
 const bottom=9,top=14,cols=width+1
 const pts=[],uv=[],influence=[],idx=[]
 const vertex=(x,y,z,u,weight)=>{
   pts.push(k*(x-.18)*.705,y*.706,z-.654)
   uv.push(u,z);influence.push(weight)
 }
 const quad=(a,b,c,d)=>{
   if(k>0)idx.push(a,b,c,c,b,d)
   else idx.push(a,c,b,c,d,b)
 }
 for(const [j,[z,w,d,offset=0]] of rows.entries()){
   for(let i=0;i<=width;i++){
     const a=(i/width-.5)*Math.PI
     const fold=wrinkle(a,z)
     vertex(w*Math.cos(a)*fold,offset+d*Math.sin(a)*fold,z,(i/width-.5)*.5*k,0)
     if(!j||!i||j>bottom&&j<=top&&i>lo&&i<=hi)continue
     const v=j*cols+i
     quad(v-cols-1,v-cols,v-1,v)
   }
 }
 const ring=[]
 for(let i=lo;i<hi;i++)ring.push(bottom*cols+i)
 for(let j=bottom;j<top;j++)ring.push(j*cols+hi)
 for(let i=hi;i>lo;i--)ring.push(top*cols+i)
 for(let j=top;j>bottom;j--)ring.push(j*cols+lo)
 const transitions=[
   // x, z, radio X, radio Y, elevación de la costura, peso del brazo.
   [.162,.632,.031,.076,.047,.08],
   [.171,.625,.04,.077,.045,.22],
   [.178,.617,.049,.078,.038,.34],
   [.182,.607,.054,.078,.029,.52],
   [.183,.589,.062,.072,.013,.8],
   [.18,.565,.061,.069,.002,1],
   [.18,.549,.058,.067,0,1],
   [.18,.529,.061,.068,0,1],
   [.18,.517,.06,.066,0,1],
   [.18,.516,.054,.061,0,1],
   // El dobladillo regresa hacia el bíceps. Con el codo flexionado
   // también debe cerrar la cara interior de la manga.
   [.18,.519,.031,.032,0,1],
   [.18,.525,.027,.028,0,1]
 ]
 for(const [j,[x,z,w,d,r,weight]] of transitions.entries()){
   if(medium&&(j===0||j===2||j===5||j===6||j===9||j===11))continue
   const start=pts.length/3
   for(let i=0;i<ring.length;i++){
     const t=2*Math.PI*(i-span)/ring.length
     const pleat=1+.022*Math.sin(t*5+z*6)+.015*Math.cos(t*7-z*4)
     vertex(x-w*Math.cos(t)*pleat,d*Math.sin(t)*pleat,z-r*Math.cos(t),i/ring.length,weight)
     const next=(i+1)%ring.length
     quad(ring[i],ring[next],start+i,start+next)
   }
   for(let i=0;i<ring.length;i++)ring[i]=start+i
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(pts,3))
 g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 g.setAttribute('influence',new T.Float32BufferAttribute(influence,1))
 g.setAttribute('pivotZ',new T.Float32BufferAttribute(new Float32Array(influence.length),1))
 g.setIndex(idx)
 g.computeVertexNormals()
 // Compartir la normal en la costura central de las dos mitades.
 for(let row=0;row<rows.length;row++){
   for(const i of [row*cols,row*cols+width])g.attributes.normal.setX(i,0)
 }
 g.userData.pivot=0
 g.userData.woven=true
 return g
}

function tailored(fit,medium){
 if(medium)fit='recto'
 const key=fit+medium
 if(cache.has(key))return cache.get(key)
 const rows=profile(fit)
 const shirt=shape(medium?rows.filter((_,i)=>![1,4,6,8,11,14].includes(i)):rows,medium?15:28,.025,true)
 const width=medium?10:16
 // Muestrear las aristas reales, incluidos sus pliegues. Una elipse
 // ideal dejaría tirantes y botones suspendidos al mirarlos de perfil.
 const seam=rows.map(([z,w,d,offset=0])=>Array.from({length:width/2+1},(_,i)=>{
   const a=(i/width-.5)*Math.PI,r=wrinkle(a,z)
   return [w*Math.cos(a)*r,offset+d*Math.sin(a)*r]
 }))
 const at=(row,x)=>{
   const points=seam[row]
   for(let i=1;i<points.length;i++){
     const [left,y]=points[i-1],[right,end]=points[i]
     if(x<=right)return T.MathUtils.lerp(y,end,(x-left)/(right-left))
   }
   return points[points.length-1][1]
 }
 const front=(x,z)=>{
   const index=Math.max(1,rows.findIndex(([a])=>a>=z))
   const a=rows[index-1],b=rows[index]
   const t=T.MathUtils.clamp((z-a[0])/(b[0]-a[0]),0,1)
   return T.MathUtils.lerp(at(index-1,Math.abs(x)),at(index,Math.abs(x)),t)
 }
 // [alto, centro, semiancho, separación]. La costura se pliega en los
 // extremos. Ambos lados de cada patrón comparten una sola geometría.
 function pattern(pieces,sides=[1],divisions=6){
   const positions=[],uv=[],indices=[]
   for(const side of sides)for(const strips of pieces){
     for(let j=0;j<strips.length;j++){
       const [z,center,width,gap=.003]=strips[j]
       for(let i=0;i<=divisions;i++){
         const u=i/divisions
         const x=center*side+width*(2*u-1)
         const y=front(x,z)-gap*(.49+.31*Math.sin(Math.PI*u))
         const k=positions.length/3
         positions.push(x,y,z)
         uv.push(Math.atan2(y,x)/(Math.PI*2),z)
         if(i&&j)indices.push(k-divisions-2,k-divisions-1,k-1,k-1,k-divisions-1,k)
       }
     }
   }
   const geo=new T.BufferGeometry()
   geo.setAttribute('position',new T.Float32BufferAttribute(positions,3))
   geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
   geo.setIndex(indices);geo.computeVertexNormals();geo.userData.woven=true
   return geo
 }
 const both=[-1,1]
 const placket=pattern([rows.slice(2,16).map(([z])=>[z,0,.009])],[1],3)
 const flap=pattern([[
   [.656,.056,.001,.009],[.665,.052,.015,.011],
   [.683,.045,.034,.011],[.696,.05,.033,.013],[.706,.052,.022,.013]
 ]],both)
 const pocket=pattern([[
   [.502,.078,.005,.009],[.516,.078,.043,.01],[.551,.078,.044,.009],
   [.582,.078,.045,.009],[.585,.078,.043,.006]
 ]])
 const bib=pattern([[
   [.377,0,.134,.03],[.389,0,.134,.026],[.398,0,.134,.019],
   [.411,0,.133,.016],[.424,0,.131,.015],[.441,0,.126,.013],
   [.483,0,.112,.012],[.528,0,.107,.014],[.574,0,.104,.014],
   [.61,0,.106,.013],[.62,0,.106,.013]
 ]],[1],medium?8:14)
 const straps=pattern([[
   [.59,.083,.014,.015],[.621,.082,.014,.014],[.653,.088,.015,.012],
   [.675,.089,.015,.009],[.691,.094,.014,.007],[.699,.094,.012,.006]
 ]],both)
 const apronPocket=pattern([[
   [.454,0,.05,.023],[.472,0,.077,.022],[.534,0,.077,.022],[.541,0,.075,.024]
 ]],[1],9)
 const vest=pattern([[
   [.405,.08,.049,.011],[.415,.076,.063,.012],[.441,.08,.066,.013],
   [.481,.08,.059,.015],[.526,.08,.063,.015],[.574,.08,.071,.013],
   [.6,.079,.07,.016],[.628,.094,.061,.016],[.655,.108,.05,.015],
   [.678,.114,.036,.011],[.692,.105,.028,.008]
 ]],both,medium?5:9)
 const pockets=pattern([[
   [.424,.079,.035,.025],[.438,.08,.044,.026],[.479,.082,.046,.024],
   [.49,.082,.045,.026]
 ]],both)
 const sling=pattern([[
   [.398,.129,.011,.014],[.423,.109,.014,.023],[.442,.09,.015,.018],
   [.483,.052,.015,.017],[.528,.013,.015,.016],[.57,-.023,.016,.015],
   [.612,-.058,.015,.014],[.653,-.091,.015,.014],[.68,-.112,.015,.011],
   [.694,-.113,.012,.007]
 ]])
 const school=pattern([[
   [.448,.112,.008,.006],[.48,.101,.018,.006],[.53,.094,.018,.012],
   [.577,.09,.019,.011],[.627,.092,.019,.012],[.655,.099,.019,.015],
   [.68,.113,.018,.014],[.693,.113,.014,.008]
 ]],both)
 const shoulders=[shoulder(rows,-1,medium),shoulder(rows,1,medium)]
 const result={shirt,shoulders,front,flap,placket,pocket,bib,straps,apronPocket,vest,pockets,sling,school}
 cache.set(key,result)
 return result
}

function fitFor({teen,build,f}){return teen?'recto':build>=6?'ancho':f?'entallado':'recto'}
export function outfit(look,body,part,globe,box,medium,field){
 const {id,shirt,trim,pants,style,f,skirt,teen,build}=look
 const cut=tailored(fitFor(look),medium)
 const apply=(geo,color)=>part(body,geo,color,0,0,0,1,1,1)
 const denim=0x35516b,linen=0xd9c79e
 const tee=teen||style===1||style===4
 const edging=tee?shirt:new T.Color(shirt).lerp(new T.Color(0xede1c1),.054).getHex()
 const jacket=!teen&&style===0
 const apron=!teen&&(style===3||style===6)
 const pouch=!teen&&style===4
 if(!field)apply(cut.shirt,shirt).name='camisa'
 apply(tee?round:collar,edging)
 if(!tee)apply(cut.flap,edging)
 apply(band,skirt?trim:0x583d2d)
 if(!skirt&&!medium)part(body,box,0xb79461,0,-.129,.373,.035,.008,.018)
 if(apron){
   const color=style===3?denim:linen
   apply(cut.bib,color)
   apply(cut.straps,color)
   if(!medium){
     apply(cut.apronPocket,style===3?0x406281:0xb4a47b)
     for(const k of [-1,1])globe(body,0xc6a765,k*.083,cut.front(.083,.609)-.019,.609,.0056)
   }
 }else if(jacket){
   const color=build%2?0x48624e:denim
   apply(cut.vest,color)
   if(!medium)apply(cut.pockets,build%2?0x566d54:0x405f7d)
 }else if(!tee&&!medium)apply(cut.pocket,shirt)
 if(!tee&&!apron&&!medium){
   apply(cut.placket,shirt)
   for(const z of [.425,.48,.532,.586,.638]){
     globe(body,0xdbcaa2,0,cut.front(0,z)-.0036,z,.0055,.003,.004)
   }
 }
 if(pouch||teen&&id%3!==1){
   const school=teen
   apply(school?cut.school:cut.sling,school?trim:0xd1b079)
   for(const g of [bag,bagTrim]){
     const color=g===bag?(school?trim:0x855431):(school?pants:linen)
     const item=school?part(body,g,color,0,.145,.548,1.72,1.54,1.59):
       part(body,g,color,.145,-.084,.362,1,1,1)
     item.rotation.z=school?0:.66
   }
 }
}

export function shirtSleeve(look,body,arm,k,part,medium,field,batched){
 if(field){
   const geo=tailored(fitFor(look),medium).shoulders[k>0?1:0]
   const shirt=part(body,geo,look.shirt,.18*k,0,.654,1,1,1)
   shirt.name='camisa'
   return fitLimb(shirt,arm,batched)
 }
 part(arm,medium?shortSleeve:sleeve,look.shirt,0,0,0,1,1,1)
}

// Medidas locales de sombreros y gorra. Tejido de paja y cintas de dos tonos,
// con el ala fina, una caída delantera y dos costados ligeramente levantados.
function hatPieces(medium){
 const key='sombreros'+medium
 if(cache.has(key))return cache.get(key)
 const n=medium?20:42
 const brim=shape([
   [.087,.139,.16],[.082,.213,.222],[.079,.282,.27],
   [.085,.317,.304],[.091,.318,.305],[.088,.284,.271],
   [.09,.212,.221],[.095,.137,.155]
 ],n,0,true)
 const p=brim.attributes.position
 for(let i=0;i<p.count;i++){
   const x=p.getX(i),y=p.getY(i)
   p.setZ(i,p.getZ(i)+.36*x*x+.057*y-.067*y*y)
 }
 brim.computeVertexNormals()
 const crown=shape([
   [.086,.16,.177],[.116,.162,.178],[.151,.156,.174],
   [.183,.15,.168],[.211,.14,.158],[.228,.137,.153],
   [.242,.118,.14],[.237,.081,.104],[.233,0,0]
 ],n,.008,true)
 const ribbon=shape([
   [.093,.163,.18],[.102,.164,.182],[.126,.163,.18],[.132,.161,.178]
 ],n,.006,true)
 const accent=shape([
   [.147,.159,.176],[.154,.157,.175],[.154,.143,.162],
   [.167,.141,.161],[.167,.155,.173],[.172,.154,.172]
 ],n,.006,true)
 const cap=shape([
   [.076,.148,.169],[.085,.156,.174],[.105,.155,.173],
   [.143,.139,.161,.008],[.181,.112,.13,.009],[.208,.072,.09,.008],
   [.231,.0,.0,.008]
 ],n,.014,true)
 const points=[],uv=[],idx=[]
 for(let j=0;j<=4;j++){
   for(let i=0;i<=n;i++){
     const u=i/n,v=j/4,t=2*u-1
     const x=.147*t
     const y=-.105+.026*t*t-v*Math.sqrt(1-t*t)*.163
     const z=.098-.03*v-.033*t*t-.008*v*v
     points.push(x,y,z);uv.push(.27*u,z)
     const k=points.length/3
     if(i&&j){
       const a=k-n-3,b=k-n-2,c=k-2,d=k-1
       idx.push(a,c,b,c,d,b)
     }
   }
 }
 const peak=new T.BufferGeometry()
 peak.setAttribute('position',new T.Float32BufferAttribute(points,3))
 peak.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 peak.setIndex(idx);peak.computeVertexNormals();peak.userData.woven=true
 const underside=peak.clone()
 const index=underside.index.array
 for(let i=0;i<index.length;i+=3)[index[i],index[i+1]]=[index[i+1],index[i]]
 underside.computeVertexNormals()
 const result={brim,crown,ribbon,accent,cap,peak,underside}
 cache.set(key,result)
 return result
}

export function hatModel(look,head,part,globe,medium){
 const {hat,shirt,trim,id}=look
 if(!hat)return
 const h=hatPieces(medium)
 const bright=hat===1?[0xd8ae68,0xd7bd8b,0xc2945d][id%3]:0xead3a3
 const band=hat===1?(id%2?0x544432:0x593425):0x302a24
 const place=(g,color,z=0)=>part(head,g,color,0,.003,z,1,1,1)
 if(hat===2){
   place(h.cap,trim)
   place(h.peak,trim)
   place(h.underside,0x343c36,-.003)
   if(!medium)globe(head,shirt,0,.009,.23,.011,.01,.008)
 }else{
   const brim=place(h.brim,bright)
   const width=hat===3?1.08:id%2?.91:1.07
   brim.scale.set(width,width,1)
   brim.rotation.x=(id%3-1)*.044
   place(h.crown,bright)
   place(h.ribbon,band)
   if(!medium&&(hat===3||id%2===0))place(h.accent,band)
 }
}

// El bebé reposa sobre un cojín con la cabeza apoyada. El tejido cubre el
// tronco y los pies sin recurrir a las proporciones o al andar del adulto.
const wrap=shape([
 [.105,.004,.002],[.112,.104,.092],[.154,.134,.104],[.205,.143,.106],
 [.318,.131,.104],[.415,.138,.102],[.484,.149,.114],[.534,.123,.095],
 [.564,.096,.078],[.573,.052,.06],[.574,.005,.006]
],22,.024,true)
const folds=shape([
 [.274,.135,.107],[.301,.138,.109],[.368,.142,.109],[.381,.139,.106]
],22,.026,true)
const cushion=shape([
 [-.071,.122,.269,0,.64],[-.064,.203,.353,0,.66],
 [-.039,.215,.365,0,.62],[.02,.204,.342,0,.65],
 [.057,.169,.311,0,.74],[.065,.12,.239,0,.79],[.066,.001,.001]
],24,.012,true)
export function swaddle(look,root,body,head,part){
 const scale=look.age===0?.86:1
 head.position.set(0,-.012,.622)
 head.scale.set(.622,.651,.585)
 body.scale.setScalar(scale)
 body.rotation.x=-1.17
 body.position.set(0,-.363*scale,.157)
 part(body,wrap,0xefe4ca,0,0,0,1,1,1)
 part(body,folds,look.shirt,0,0,0,1,1,1)
 const pad=part(root,cushion,look.trim,0,-.015,.112,scale,scale,1)
 pad.rotation.x=.203
}
