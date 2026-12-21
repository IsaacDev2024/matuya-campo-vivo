// Superficies de sección variable en el espacio del esqueleto. El frente
// apunta a −Y. La silueta, el volumen y los pliegues comparten vértices.
import * as T from 'three'

function shape(rows,sides=16,fold=0,cloth=false){
 const pos=[],uv=[],index=[]
 for(let i=0;i<rows.length;i++){
   const [z,w,d,y=0,power=1]=rows[i]
   for(let j=0;j<sides;j++){
     const a=2*Math.PI*j/sides
     const r=1+fold*(.61*Math.sin(a*5+z*5)+.41*Math.cos(8*a-z*7))
     const axis=v=>Math.sign(v)*Math.abs(v)**power
     pos.push(w*r*axis(Math.cos(a)),y+d*r*axis(Math.sin(a)),z)
     uv.push(j/sides,z)
     const k=i*sides+j,l=i*sides+(j+1)%sides
     if(i)index.push(k-sides,l-sides,k,l-sides,l,k)
   }
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3))
 geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 geo.setIndex(index);geo.computeVertexNormals()
 geo.userData.woven=cloth
 return geo
}

export const face=shape([
 [-.184,.005,.007,-.059],[-.176,.049,.064,-.052],[-.151,.091,.101,-.033,.82],
 [-.111,.124,.131,-.015,.86],[-.077,.14,.144,-.008,.89],[-.041,.151,.152,-.001],
 [-.011,.15,.151,.004],[.022,.146,.153,.007],[.048,.148,.161,.006],
 [.096,.145,.155,.014],[.143,.115,.127,.017],[.176,.065,.076,.02],[.19,.001,.002,.023]
],24)
export const neck=shape([
 [.659,.087,.074,.009],[.692,.063,.062,.008],[.736,.05,.054,.009],
 [.779,.053,.057,.005],[.794,.05,.051,.004],[.796,.006,.006]
])
export const shirtBody=shape([
 [.348,.01,.01],[.35,.153,.105],[.36,.165,.119],[.383,.164,.117,-.003],
 [.397,.156,.109],[.413,.165,.114,-.004],[.429,.157,.114,.002],[.478,.148,.106,.004],
 [.543,.158,.114,.005],[.592,.175,.122,-.004],[.627,.185,.119,-.002],
 [.651,.202,.109,.004],[.675,.19,.104,.003],[.692,.142,.093,.003],
 [.712,.074,.071,.002],[.713,.004,.004]
],24,.032,true)
export const sleeve=shape([
 [-.142,.06,.065],[-.132,.064,.066],[-.116,.058,.064,.001],
 [-.094,.061,.07],[-.083,.064,.072,.003],[-.045,.069,.077],
 [-.017,.069,.079],[.004,.064,.073],[.02,.041,.061],[.026,.003,.003]
],14,.04,true)
export const shoe=shape([
 [-.032,.043,.083,-.031,.72],[-.024,.045,.087,-.033,.73],[-.012,.046,.084,-.032,.74],
 [.001,.045,.073,-.022,.8],[.013,.041,.064,-.013],[.029,.038,.046,-.003],
 [.044,.034,.038,.001],[.044,.01,.009]
])
export const sole=shape([
 [-.043,.039,.078,-.031,.74],[-.041,.048,.089,-.033,.73],
 [-.031,.048,.089,-.033,.73],[-.028,.045,.086,-.033,.73]
])
export const clothSkirt=shape([
 [-.955,.001,.001],[-.993,.942,.942],[-1,.994,.983],[-.96,1,1],[-.74,.936,.949],[-.41,.828,.846],
 [-.19,.735,.781],[-.07,.708,.767],[-.01,.671,.711],[0,.01,.01]
],32,.051,true)

// El cinturón gira con la cintura, la tela descansa sobre los muslos.
// Calcular la caída después de la tarea, cuando ya conocemos las dos
// rodillas. El bajo no puede bajar del piso al ponerse en cuclillas.
export function drape(hem,legs,riding){
 const hip=legs[0].position.z
 const a=legs[0].rotation.x,b=legs[1].rotation.x
 const pitch=T.MathUtils.clamp((a+b)*.46,-1.52,.24)
 const spread=Math.abs(Math.sin((a-b)*.5))
 const h=hip+.016
 const c=Math.cos(pitch),s=Math.abs(Math.sin(pitch))
 const width=riding?.195:.187
 const d=Math.min(riding?.136:.144+.195*spread,(h-.015)/Math.max(.01,s)*.76)
 const length=Math.min(riding?.19:.245,(h-.015-d*s)/Math.max(.01,c))
 hem.position.set(0,0,h)
 hem.rotation.x=pitch
 hem.scale.set(width,d,length)
}

// Las filas que atraviesan una articulación reciben un peso continuo.
// La rotación interpolada conserva el grosor en lugar de encoger el codo.
function limb(rows,z,radius,sides=12){
 const geo=shape(rows,sides)
 const pos=geo.attributes.position,weight=new Float32Array(pos.count)
 for(let i=0;i<pos.count;i++)weight[i]=T.MathUtils.smoothstep(z-pos.getZ(i),-radius,radius)
 geo.setAttribute('influence',new T.BufferAttribute(weight,1))
 geo.setAttribute('pivotZ',new T.BufferAttribute(new Float32Array(pos.count).fill(z),1))
 geo.userData.pivot=z
 return geo
}
export const armSkin=limb([
 [-.323,.029,.032],[-.3,.028,.03],[-.277,.029,.032],[-.25,.032,.037],
 [-.223,.039,.044,.003],[-.205,.042,.045,.003],[-.185,.041,.043,.002],
 [-.166,.039,.042,.003],[-.15,.042,.043,.003],[-.129,.045,.044],
 [-.103,.047,.052],[-.09,.041,.038]
],-.166,.05)
export const legSkin=limb([
 [-.46,.029,.033],[-.431,.031,.036],[-.396,.032,.036,.004],
 [-.371,.036,.041,.009],[-.338,.042,.046,.011],[-.311,.044,.048,.009],
 [-.287,.042,.044,.006],[-.263,.041,.043,.002],[-.238,.043,.049,-.003],
 [-.217,.044,.048,-.003],[-.193,.046,.05,-.002],[-.154,.049,.058],
 [-.107,.057,.064,.002],[-.062,.062,.069,.003],[-.015,.064,.071,.004],
 [.017,.049,.048,.003],[.026,.028,.032],[.03,.001,.001]
],-.238,.065)
// Siluetas intermedias. La rodilla continúa flexionando sobre el mismo
// eje con 72 triángulos en vez de las 408 caras de la pierna cercana.
export const legSmall=limb([
 [-.46,.033,.037],[-.333,.043,.047,.01],[-.27,.042,.043],
 [-.238,.044,.048,-.003],[-.20,.045,.05],[-.064,.065,.071],
 [.024,.045,.044]
],-.238,.065,6)
export const tunicSmall=shape([
 [-.024,.115,.088],[.058,.109,.076],[.173,.112,.084],
 [.272,.143,.081],[.31,.068,.066],[.34,.041,.046]
],8)
export const boot=shape([
 [-.206,.037,.04],[-.197,.041,.043],[-.167,.037,.041,.004],
 [-.11,.046,.051,.008],[-.076,.049,.052,.007],[-.052,.048,.05,.005]
],12)

export function jointMaterial(base){
 const material=base.clone()
 const previous=base.onBeforeCompile
 material.customProgramCacheKey=()=>'cuerpo:articulado'
 material.onBeforeCompile=(shader,renderer)=>{
   previous.call(material,shader,renderer)
   shader.vertexShader=`
     attribute float influence;
     attribute vec4 jointRotation;
     attribute float pivotZ;
     vec3 rotateJoint(vec4 q,vec3 p){return p+2.*cross(q.xyz,cross(q.xyz,p)+q.w*p);}
   `+shader.vertexShader.replace('#include <beginnormal_vertex>',`
     #include <beginnormal_vertex>
     vec4 hinge=normalize(mix(vec4(0.,0.,0.,1.),jointRotation,influence));
     objectNormal=rotateJoint(hinge,objectNormal);
   `).replace('#include <begin_vertex>',`
     #include <begin_vertex>
     vec3 center=vec3(0.,0.,pivotZ);
     transformed=center+rotateJoint(hinge,transformed-center);
   `)
 }
 return material
}

// Los retratos y pasajeros estáticos no usan el lote articulado del mapa.
// Fijar su única pose con la misma interpolación, antes de agrupar el vehículo.
export function fitLimb(mesh,hinge,live){
 if(live){mesh.userData.joint=hinge;return}
 const src=mesh.geometry,geo=mesh.geometry=src.clone()
 const {position,normal,influence}=src.attributes,z=src.userData.pivot
 const q=new T.Quaternion(),v=new T.Vector3()
 geo.userData.privatePose=true
 return ()=>{
   const r=hinge.quaternion,s=r.w<0?-1:1
   for(let i=0;i<position.count;i++){
     const a=influence.getX(i)
     q.set(s*a*r.x,s*a*r.y,s*a*r.z,1-a+s*a*r.w).normalize()
     v.fromBufferAttribute(position,i);v.z-=z;v.applyQuaternion(q)
     geo.attributes.position.setXYZ(i,v.x,v.y,v.z+z)
     v.fromBufferAttribute(normal,i).applyQuaternion(q)
     geo.attributes.normal.setXYZ(i,v.x,v.y,v.z)
   }
   geo.attributes.position.needsUpdate=geo.attributes.normal.needsUpdate=true
   geo.boundingSphere=null
 }
}

// Piezas de tela cortadas sobre una curva, con el borde apoyado en el torso.
function panel(rows,n=10){
 const xyz=[],uv=[],idx=[]
 for(const [z,width,front,rise,offset=0] of rows){
   for(let i=0;i<=n;i++){
     const k=xyz.length/3,s=2*i/n-1
     xyz.push(offset+s*width,front+s*s*rise,z)
     uv.push(i/n,z)
     if(i&&k>n)idx.push(k-n-2,k-n-1,k-1,k-1,k-n-1,k)
   }
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
 geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 geo.setIndex(idx);geo.computeVertexNormals();geo.userData.woven=true
 return geo
}
export const placket=panel([
 [.399,.012,-.125,.002],[.422,.013,-.124,.002],[.479,.012,-.111,.002],
 [.541,.012,-.115,.002],[.593,.012,-.13,.002],[.631,.012,-.127,.002],
 [.652,.012,-.117,.002],[.684,.012,-.100,.002]
],4)
export const pocket=panel([
 [.512,.04,-.117,.008],[.525,.045,-.122,.008],[.594,.045,-.134,.009]
],6)
export const bib=panel([
 [.367,.139,-.133,.043],[.419,.123,-.134,.036],[.474,.113,-.127,.026],
 [.545,.114,-.125,.026],[.602,.109,-.137,.024],[.639,.112,-.133,.022]
])
export const ruana=shape([
 [.392,.322,.22],[.407,.321,.218],[.443,.316,.211],[.526,.294,.186],
 [.601,.27,.166],[.643,.258,.144],[.675,.228,.129],[.696,.17,.103],
 [.712,.085,.084],[.716,.069,.066]
],32,.056,true)
export const wovenBand=shape([
 [.397,.325,.224],[.413,.324,.222],[.413,.30,.187],
 [.430,.293,.184],[.43,.322,.221],[.439,.321,.216]
],32,.056,true)
export const waistband=shape([
 [.343,.187,.136],[.354,.192,.142],[.386,.187,.137],[.399,.169,.123]
],24,.008,true)

// El borde del cabello sigue sienes y nuca. Los mechones son variaciones
// de una superficie continua, con una densidad fija de vértices por estilo.
function hairCap(curly){
 const n=36,m=11,xyz=[],uv=[],idx=[]
 for(let i=0;i<=m+1;i++){
   for(let j=0;j<n;j++){
     const a=2*Math.PI*j/n,v=Math.max(0,(i-1)/m)
     const back=(Math.sin(a)+1)/2
     const hairline=.955+1.3*back+.073*Math.sin(3*a)+.04*Math.cos(9*a)
     const t=hairline*(1-v)+.001*v
     const wave=Math.sin(a*12+t*2.8)*Math.sin(t*8)+.43*Math.cos(a*8-t*10)
     const r=Math.sin(t)*(1+(curly?.079:.025)*wave)*(i?1:.57)
     const swell=curly?1.115:1
     xyz.push(.163*r*Math.cos(a)*swell,.017+.178*r*Math.sin(a)*swell,
       .011+.198*swell*Math.cos(t)+.011*wave*(curly?1:.3)+(i?0:-.017))
     uv.push(j/n,v)
     const k=i*n+j,l=i*n+(j+1)%n
     if(i)idx.push(k-n,l-n,k,l-n,l,k)
   }
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
 geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 geo.setIndex(idx);geo.computeVertexNormals()
 geo.userData.hair=true
 return geo
}
export const cutHair=hairCap(false),curlyHair=hairCap(true)
export function threads(material,hair=false){
 material.customProgramCacheKey=()=>hair?'cabello':'tejido'
 material.onBeforeCompile=shader=>{
   const thread=hair?'vec2(uv.x*66.+.47*sin(uv.y*7.+uv.x*28.),uv.y*5.)':'vec2(uv.x*46.,position.z*57.)'
   shader.vertexShader='varying vec2 thread;\n'+shader.vertexShader.replace('#include <begin_vertex>',
     '#include <begin_vertex>\n thread='+thread+';')
   const finish=hair?`
     float strands=cos(thread.x*6.283185);
     diffuseColor.rgb*=.91+.18*thread.y*.2+.26*show*strands;
   `:`
     vec2 line=cos(thread*6.283185);
     diffuseColor.rgb*=1.+show*(.076*line.x+.072*line.y+.038*line.x*line.y);
     vec2 seam=1.-smoothstep(vec2(.36),vec2(.475),abs(fract(thread*.083333)-.5));
     float fade=1.-smoothstep(1.1,5.,max(area.x,area.y));
     float pattern=step(.11,diffuseColor.g);
     diffuseColor.rgb*=1.+fade*(.054*pattern*(seam.x-.72)+.049*step(.07,diffuseColor.r)*(seam.y-.72));
   `
   shader.fragmentShader='varying vec2 thread;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
     #include <color_fragment>
     vec2 area=fwidth(thread);
     float show=1.-smoothstep(.29,.73,max(area.x,area.y));
     ${finish}
   `)
 }
 return material
}
