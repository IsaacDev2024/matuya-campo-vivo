import * as T from 'three'

// Los peinados se construyen en el espacio del cráneo de MPFB. El borde
// interior entra unos milímetros en el cuero cabelludo, incluso en las sienes.
const styles=new Map()
const TAU=2*Math.PI
const smooth=T.MathUtils.smoothstep
const ring=(a,c,width)=>Math.exp(-(((a-c)/width)**2))

function geometry(points,uv,indices){
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(points,3))
 g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 g.setIndex(indices);g.computeVertexNormals()
 g.userData.hair=true
 return g
}

function cap(style,medium){
 const key=style+medium
 if(styles.has(key))return styles.get(key)
 const points=[],uv=[],indices=[]
 const columns=medium?24:52,steps=medium?8:16
 const curl=style==='rizado',short=style==='corto',fine=style==='fino'
 const long=style==='suelto',waves=style==='ondas'
 const grey=style==='entradas'
 for(let i=0;i<=steps+1;i++){
   for(let j=0;j<columns;j++){
     const angle=TAU*j/columns
     const side=Math.cos(angle),front=-Math.sin(angle)
     const u=Math.max(0,(i-1)/steps)
     const back=smooth(-front,-.35,.58)
     const bangs=smooth(front,.18,.92)
     const temple=ring(front,.33,.155)*(fine?.011:.042)
     const hairline=.023+.082*bangs-.131*back-temple
       +.003*Math.cos(9*angle)+.004*Math.sin(5*angle)
       +(grey?.044*ring(front,.71,.245):fine?.028*bangs:0)
     const t=Math.acos((hairline-.017)/.193)*(1-u)+u*.001
     const crest=Math.sin(Math.PI*u)
     const comb=angle+(waves?-.34:curl?.13:.21)*Math.sin(t)
     const strand=Math.cos(14*comb+1.78*Math.sin(4*t))
     const clump=Math.sin(23*comb+.68*Math.sin(17*t))*Math.sin(21*t+2*Math.sin(3*comb))
     const volume=fine?.001:short||grey?.003:curl?.021+.011*clump:waves?.013:.008
     const swell=volume*(.31+.72*crest)+.0026*strand*(short||fine?.38:1)
     const thickness=(i?1:.78)
     const r=Math.sin(t)*thickness
     const tail=long&&i>0?back*(1-smooth(u,0,.45)):0
     let x=(.144+swell)*r*side
     let y=.007-(.169+swell)*r*front
     let z=.017+(.203+swell)*Math.cos(t)
     if(waves){
       x-=.018*crest*bangs
       z+=.018*crest*ring(front,.89,.29)
     }
     if(curl)z+=.011*clump*crest
     if(tail){
       x+=.046*side*tail
       y+=.042*tail
       z-=tail*(.179+.028*Math.sin(5*angle))
     }
     if(!i)z-=.007
     points.push(x,y,z)
     uv.push(j/columns,u)
     if(i){
       const a=i*columns+j,b=i*columns+(j+1)%columns
       indices.push(a-columns,b-columns,a,b-columns,b,a)
     }
   }
 }
 const g=geometry(points,uv,indices)
 styles.set(key,g)
 return g
}

function braid(medium){
 const key='trenza'+medium
 if(styles.has(key))return styles.get(key)
 const points=[],uv=[],indices=[]
 const steps=medium?14:32,sides=medium?5:8
 const center=new T.CatmullRomCurve3([
   new T.Vector3(.02,.131,.038),new T.Vector3(.066,.196,-.049),
   new T.Vector3(.104,.168,-.135),new T.Vector3(.114,.13,-.246),
   new T.Vector3(.14,.166,-.369)
 ])
 for(let n=0;n<3;n++){
   const offset=points.length/3
   for(let i=0;i<=steps;i++){
     const u=i/steps
     const pos=center.getPoint(u),angle=TAU*(n/3+u*2.83)
     const radius=.037*(1-.69*u)
     pos.x+=radius*.7*Math.sin(angle)
     pos.y+=radius*.54*Math.sin(2*angle)
     for(let j=0;j<sides;j++){
       const a=TAU*j/sides
       points.push(pos.x+radius*Math.cos(a),pos.y+radius*Math.sin(a),pos.z)
       uv.push(j/sides,1-u)
       if(i){
         const k=offset+i*sides+j,l=offset+i*sides+(j+1)%sides
         indices.push(k-sides,k,l-sides,l-sides,k,l)
       }
     }
   }
 }
 const g=geometry(points,uv,indices)
 styles.set(key,g)
 return g
}

function knot(medium){
 const key='moño'+medium
 if(styles.has(key))return styles.get(key)
 const g=new T.TorusGeometry(.056,.043,medium?6:12,medium?12:23)
 const p=g.attributes.position
 for(let i=0;i<p.count;i++){
   const z=p.getZ(i),a=Math.atan2(p.getY(i),p.getX(i))
   p.setZ(i,z+.008*Math.sin(7*a+z*39))
 }
 g.computeVertexNormals()
 g.rotateX(Math.PI/2)
 g.userData.hair=true
 styles.set(key,g)
 return g
}

export function hairStyle(look){
 const {baby,elder,f,curls,id,hat}=look
 if(baby)return 'fino'
 if(hat)return 'corto'
 if(f)return ['recogido','trenza','suelto',curls?'rizado':'ondas'][id%4]
 return elder&&id%2===0?'entradas':curls?'rizado':id%3===0?'ondas':'corto'
}
export function hairModel(look,head,part,medium){
 const style=hairStyle(look)
 const cut=part(head,cap(style,medium),look.hair,0,0,0,1,1,look.hat?.905:1)
 cut.name='cabello'
 if(style==='recogido')part(head,knot(medium),look.hair,0,.139,.082,.81,1,.83)
 if(style==='trenza')part(head,braid(medium),look.hair,0,0,0,1,1,1)
}
