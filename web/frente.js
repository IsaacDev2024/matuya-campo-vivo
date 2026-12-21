// Despeje de objetos que giran con el usuario. Las muestras cubren todo el
// barrido de la herramienta. No cambian ni el destino ni la posición BESA.
import {units} from './medidas.js'

// Coordenadas locales de la figura, radio de prueba y desnivel máximo
// admitido en las piezas que descansan en el suelo.
const hoe=[[-.17,-.251,.107],[-.292,-.429,.125],[-.18,-.51,.126,.038],[.07,-.302,.106]]
const harvest=[[-.322,-.229,.174,.029],[-.137,-.346,.11],[.116,-.242,.082]]
const sweep=[[-.373,-.317,.115,.039],[-.195,-.326,.111,.039],[.042,-.325,.112,.039]]
const pour=[[-.105,-.251,.148],[-.153,-.456,.103],[.075,-.258,.099]]
const kit=[[-.132,-.235,.106],[.082,-.229,.11]]
const bag=[[-.216,-.142,.132],[.087,-.217,.095]]
// El caballete tiene medidas fijas en metros, independientes del operario.
const bench=[[-.24,-.49,.133,.018],[.24,-.49,.133,.018],[0,-.47,.165,.018]]
const footprints=new Map()
for(const [layout,tasks] of [
 [hoe,['Preparando terreno','Tumbando monte','En la huerta','Volteando compost','Manteniendo vía']],
 [harvest,['Cosechando','Sembrando']],
 [sweep,['Barriendo']],
 [pour,['Regando']],
 [kit,['Reparando equipos','Reparando red','Inspeccionando','Revisando']],
 [bag,['Clasificando residuos','Recogiendo residuos']],
 [bench,['Construyendo','Reparando vivienda','Autoconstrucción','Reparación concertada',
          'Reparación por encargo','Conservando la vivienda']]
])for(const action of tasks)footprints.set(action,layout)
const offsets=[0,-1,1,-2,2,-3,3,4].map(i=>i*Math.PI/4)

// undefined deja que la actividad oriente al personaje. null pide recoger
// el útil hasta que quepa. occupied excluye al operario y usa unidades 3D.
export function workAngle(m,physics,floor,preferred=m.root.rotation.z,occupied){
 const layout=footprints.get(m.person?.action)
 if(!layout||m.moving||m.person.riding||m.indoor||m.absent)return
 const route=physics?.routes||physics
 const {position:p,scale}=m.root
 const sx=layout===bench?units(1):scale.x,sy=layout===bench?sx:scale.y
 const sr=Math.max(sx,sy),level=floor?.height(p.x,p.y)
 outer:for(const delta of offsets){
   const angle=preferred+delta,c=Math.cos(angle),s=Math.sin(angle)
   for(const probe of layout){
     const x=p.x+c*probe[0]*sx-s*probe[1]*sy,y=p.y+s*probe[0]*sx+c*probe[1]*sy
     if(route?.blocked(x,y)||probe[3]&&floor&&Math.abs(floor.height(x,y)-level)>probe[3]||
        occupied?.(x,y,probe[2]*sr))continue outer
   }
   return angle
 }
 return null
}
