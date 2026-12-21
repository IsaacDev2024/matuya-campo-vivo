// Superficies de sección variable en el espacio del esqueleto. El frente
// apunta a −Y. La silueta, el volumen y los pliegues comparten vértices.
import * as T from 'three'

export function shape(rows,sides=16,fold=0,cloth=false){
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
 [.676,.099,.074],[.693,.089,.07],[.704,.074,.064,.001],
 [.719,.058,.057,.002],[.734,.053,.054,.003],[.753,.052,.055,.004],
 [.769,.054,.059,.005],[.793,.056,.061,.005],[.798,.006,.006]
],20)
export const neckSmall=shape([
 [.68,.098,.076],[.715,.061,.061,.002],[.756,.052,.056,.004],[.788,.055,.059,.004]
],10)
// Horma por secciones desde la puntera al talón. La base se conserva en
// z=−.043, la misma cota que usa la cinemática de apoyo, estribo y pedal.
function last(rows,n=16){
 const pos=[],idx=[]
 for(let j=0;j<rows.length;j++){
   const [y,w,bottom,top]=rows[j]
   for(let i=0;i<n;i++){
     const a=i*Math.PI*2/n
     const v=Math.sin(a),t=Math.sign(v)*Math.abs(v)**.72
     pos.push(w*Math.cos(a),y,(bottom+top-(top-bottom)*t)/2)
     if(j){
       const k=j*n+i,l=j*n+(i+1)%n
       idx.push(k-n,l-n,k,l-n,l,k)
     }
   }
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(pos,3))
 g.setIndex(idx);g.computeVertexNormals()
 return g
}
export const shoe=last([
 [-.109,.001,-.026,-.024],[-.103,.023,-.033,-.013],[-.092,.034,-.034,-.006],
 [-.071,.038,-.034,-.003],[-.056,.037,-.034,.002],[-.041,.035,-.034,.012],
 [-.028,.034,-.034,.023],[-.012,.033,-.034,.034],
 [.009,.033,-.034,.037],[.024,.03,-.034,.033],[.035,.022,-.033,.028],[.039,.001,-.026,.013]
])
export const sole=last([
 [-.112,.001,-.033,-.032],[-.106,.023,-.038,-.027],[-.095,.035,-.042,-.028],
 [-.074,.04,-.043,-.028],[-.039,.038,-.043,-.03],[-.019,.034,-.043,-.031],
 [.009,.035,-.043,-.031],[.026,.032,-.043,-.031],[.036,.023,-.043,-.03],[.041,.001,-.037,-.031]
])
export const shoeSmall=last([
 [-.108,.013,-.034,-.017],[-.077,.039,-.034,-.002],
 [-.047,.036,-.034,.008],[-.014,.033,-.034,.036],[.027,.029,-.034,.032],
 [.039,.005,-.031,.012]
],8)
export const soleSmall=last([
 [-.112,.006,-.033,-.031],[-.106,.024,-.038,-.027],[-.095,.035,-.042,-.028],
 [-.074,.04,-.043,-.029],[-.03,.036,-.043,-.03],[.036,.025,-.043,-.03],[.041,.006,-.037,-.032]
],8)
export const lace=new T.TubeGeometry(new T.QuadraticBezierCurve3(
 new T.Vector3(-.018,0,-.004),new T.Vector3(0,0,.006),new T.Vector3(.018,0,-.004)),5,.0019,4,false)
export const clothSkirt=shape([
 [-.71,.62,.63],[-.86,.914,.92],[-.975,.981,.982],[-.997,.989,.99],
 [-1,.997,.997],[-.986,1,1],[-.97,.999,.996],[-.951,1,.998],
 [-.86,.976,.975],[-.68,.918,.912],[-.48,.872,.861],[-.33,.818,.792],
 [-.17,.768,.726],[-.08,.726,.705],[-.04,.73,.708],[-.01,.7,.69],[0,.06,.07]
],36,.032,true)

export const skirtSmall=shape([
 [-.87,.918,.916],[-1,.997,.997],[-.937,.992,.992],
 [-.58,.892,.878],[-.17,.768,.726],[-.01,.7,.69],[0,.06,.07]
],16,.026,true)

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
 const width=riding?.179:.166
 const d=Math.max(.061,Math.min(riding?.136:.144+.195*spread,(h-.015)/Math.max(.01,s)*.76))
 const length=Math.max(.061,Math.min(riding?.215:.275,(h-.015-d*s)/Math.max(.01,c)))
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
// Ajustar la sección del antebrazo antes de girar el codo. Una escala de
// malla posterior al giro desplazaría la muñeca respecto a la palma.
export const armSkin=limb([
 [-.29,.011,.014],[-.281,.018,.022],[-.274,.021,.025],[-.25,.026,.03],
 [-.223,.039,.044,.003],[-.205,.042,.045,.003],[-.185,.041,.043,.002],
 [-.166,.039,.042,.003],[-.15,.042,.043,.003],[-.129,.045,.044],
 [-.103,.047,.052],[-.09,.041,.038]
],-.166,.05).scale(.705,.706,1)
export const legSkin=limb([
 [-.46,.029,.033],[-.431,.031,.036],[-.396,.032,.036,.004],
 [-.371,.036,.041,.009],[-.338,.042,.046,.011],[-.311,.044,.048,.009],
 [-.287,.042,.044,.006],[-.263,.041,.043,.002],[-.238,.043,.049,-.003],
 [-.217,.044,.048,-.003],[-.193,.046,.05,-.002],[-.154,.049,.058],
 [-.107,.057,.064,.002],[-.062,.062,.069,.003],[-.015,.064,.071,.004],
 [.017,.049,.048,.003],[.026,.028,.032],[.03,.001,.001]
],-.238,.065)
export const legMedium=limb([
 [-.46,.029,.033],[-.397,.032,.036,.004],[-.318,.044,.048,.009],
 [-.273,.04,.045],[-.238,.043,.049,-.003],[-.195,.046,.052],
 [-.108,.057,.064,.002],[-.022,.064,.071,.004],[.026,.038,.037]
],-.238,.065,8)
export const armMedium=limb([
 [-.291,.012,.015],[-.273,.021,.025],[-.223,.039,.044,.003],
 [-.196,.042,.045,.003],[-.166,.039,.042,.003],[-.12,.045,.05],[-.09,.041,.038]
],-.166,.05,8).scale(.705,.706,1)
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

export function threads(material,hair=false){
 material.customProgramCacheKey=()=>hair?'cabello':'tejido'
 material.onBeforeCompile=shader=>{
   const thread=hair?'vec2(uv.x*88.+.18*sin(uv.y*7.+uv.x*32.),uv.y*5.)':'vec2(uv.x*99.,position.z*118.)'
   shader.vertexShader='varying vec2 thread;\n'+shader.vertexShader.replace('#include <begin_vertex>',
     '#include <begin_vertex>\n thread='+thread+';')
   const finish=hair?`
     float strands=cos(thread.x*6.283185);
     diffuseColor.rgb*=.88+.21*thread.y*.2+.14*show*strands;
   `:`
     vec2 line=cos(thread*6.283185);
     diffuseColor.rgb*=1.+show*(.061*line.x+.059*line.y+.043*line.x*line.y);
     vec2 seam=1.-smoothstep(vec2(.36),vec2(.475),abs(fract(thread*.068)-.5));
     float fade=1.-smoothstep(1.15,5.1,max(area.x,area.y));
     float pattern=step(.18,diffuseColor.g)*step(diffuseColor.b,.42);
     diffuseColor.rgb*=1.+fade*(pattern*.095*(seam.x-.72)+.079*pattern*(seam.y-.72));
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
