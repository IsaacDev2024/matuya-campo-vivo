// Los rótulos y las franjas de las fachadas comparten un único atlas.
// Son acabados de poco relieve. Las jambas, aleros, antepechos y soportes
// son sólidos independientes y se leen también de perfil.
import * as T from 'three'
import {texture} from './superficies.js'
import {random} from './plantas.js'

const names={
 market:['MERCADO','#82391c'],government:['ALCALDÍA','#224c52'],
 network:['CASA COMUNAL','#65412c'],school:['ESCUELA','#226258'],
 clinic:['PUESTO DE SALUD','#196c69'],loma:['LA LOMA','#145956'],vega:['LA VEGA','#624778']
}
const cells={}
Object.keys(names).forEach((name,i)=>cells[name]=[0,64*i,512,64])
Object.assign(cells,{
 screen:[512,0,512,64],slats:[512,64,512,64],base:[512,128,512,64],
 weave:[512,192,512,64],shutters:[512,256,256,256],window:[768,256,256,256]
})
function atlas(){
 return texture(1024,512,g=>{
   const rng=random(1153)
   function rect(c,x,y,w,h){g.fillStyle=c;g.fillRect(x,y,w,h)}
   function wash(x,y,w,h,colors,vertical=true){
     const gradient=g.createLinearGradient(x,y,x+(vertical?0:w),y+(vertical?h:0))
     colors.forEach((c,i)=>gradient.addColorStop(i/(colors.length-1),c))
     rect(gradient,x,y,w,h)
   }
   function tile(name,draw){
     const [x,y,w,h]=cells[name]
     g.save()
     g.translate(x,y)
     g.beginPath();g.rect(0,0,w,h);g.clip()
     draw()
     for(let j=0;j<w*h/16;j++)rect(j%3?'#48382012':'#ffeee511',rng()*w,rng()*h,1+rng()*1.5,1+rng()*2)
     g.restore()
   }
   rect('#73503d',0,0,1024,512)
   for(const [key,[text,ink]] of Object.entries(names))tile(key,()=>{
     rect(ink,0,0,512,64)
     g.strokeStyle='#f5daa0';g.lineWidth=1.6
     g.beginPath();g.roundRect(12,7,488,50,7);g.stroke()
     g.font='bold 39px Georgia,serif'
     g.textAlign='center';g.textBaseline='middle'
     g.fillStyle='#fff5db'
     g.fillText(text,256,34,394)
     for(const x of [28,484]){
       g.beginPath();g.arc(x,32,4,0,Math.PI*2);g.fillStyle='#ffc775';g.fill()
     }
   })
   tile('screen',()=>{
     // Celosía de bloque calado. Luces y sombras de la arista interior.
     rect('#402f26',0,0,512,64)
     for(let x=0;x<512;x+=32)for(const y of [0,32]){
       rect('#dccaab',x+1,y+1,31,31)
       for(const [r,dy,c] of [[13,0,'#fff0d6'],[12,1,'#9d795e'],[10,2,'#43332f'],[8,2,'#262529']]){
         g.fillStyle=c;g.beginPath()
         for(let i=0;i<4;i++)g.lineTo(x+16+r*Math.cos(i*Math.PI/2),y+16+dy+r*Math.sin(i*Math.PI/2))
         g.closePath();g.fill()
       }
     }
   })
   tile('slats',()=>{
     for(let j=0;j<8;j++)wash(0,j*8,512,8,['#141917','#393934','#ddcaa7','#9b8c6f'])
     for(let x=0;x<512;x+=64)wash(x,0,5,64,['#ad967c','#e6cda9','#514433'],false)
   })
   tile('base',()=>{
     wash(0,0,512,64,['#fffded','#fbf1e8','#faf5e2','#e8dcc5','#c6b8a5'])
     for(let i=0;i<230;i++)rect('#5f544008',rng()*512,48+rng()*16,1+rng()*10,-(rng()**2)*27)
     rect('#6353488c',0,8,512,2);rect('#fffcfa',0,10,512,2)
   })
   tile('weave',()=>{
     rect('#66402b',0,0,512,64)
     for(let i=0;i<128;i++)for(let j=0;j<4;j++){
       wash(i*4,j*16+(i%2)*8,3.6,16,['#714129','#c1844c','#f1c987','#a46936','#7b492f'])
     }
   })
   for(const key of ['shutters','window'])tile(key,()=>{
     rect('#72523c',0,0,256,256)
     rect('#feeccb',9,10,238,235)
     for(const x of [19,133]){
       wash(x,21,104,212,['#092a2d','#184244','#38706a','#234643'])
       if(key==='shutters'){
         for(let i=0;i<15;i++)wash(x,21+i*14,104,14,['#141f21','#153634','#55787b','#8eaba2','#40635c'])
       }else{
         for(const offset of [0,40]){
           g.fillStyle='#d7eee015';g.beginPath()
           g.moveTo(x+offset,21);g.lineTo(x+offset+22,21);g.lineTo(x+offset+60,231)
           g.lineTo(x+offset+38,231);g.closePath();g.fill()
         }
         for(const y of [86,155])wash(x,y,104,9,['#65574b','#fff0da','#f3dfb8'])
       }
       wash(x,17,104,29,['#00050983','#08111900'])
     }
     wash(4,232,248,12,['#fff4da','#e5d6b3','#bc956b'])
   })
 })
}

// Una sola llamada para todas las caras. Las coordenadas usan metros de
// calle ya convertidos a unidades de la escena. Las bandas sobre el repello
// cambian de tono con la conservación registrada por el motor.
export function panels(){
 const points=[],uv=[],colors=[],indices=[]
 let ink
 function add(name,x,y,z,width,height,angle=0,tint=0xffffff){
   const [u,v,w,h]=cells[name],start=points.length/3
   const du=Math.cos(angle)*width,dv=Math.sin(angle)*width,c=new T.Color(tint)
   for(const [l,t] of [[0,0],[1,0],[1,1],[0,1]]){
     points.push(x+du*(l-.5),y+dv*(l-.5),z+(t-.5)*height)
     uv.push((u+3+l*(w-6))/1024,1-(v+3+(1-t)*(h-6))/512)
     colors.push(c.r,c.g,c.b)
   }
   indices.push(start,start+1,start+2,start,start+2,start+3)
 }
 function skirting(f,owner,paint,width,depth,middle,top){
   const {x,y,s}=f,start=colors.length/3,base=new T.Color(paint),c=new T.Color()
   const dust=new T.Color(0xb89172)
   let last=-1
   function tone(level){return c.copy(base).lerp(dust,.27*(1-level/20))}
   const grade=value=>Number.isFinite(value)?Math.max(0,Math.min(20,Math.round(value/5))):20
   last=grade(owner.condition)
   const shade=tone(last),z=top*s/2
   add('base',x,y+s*(middle+depth/2)+.004,z,s*width,2*z,Math.PI,shade)
   for(const k of [-1,1])add('base',x+k*(width*s/2+.004),y+s*middle,z,s*depth,2*z,k*Math.PI/2,shade)
   f.maintain=condition=>{
     const level=grade(condition)
     if(last===level||!ink)return
     last=level;tone(level)
     for(let i=start;i<start+12;i++)ink.setXYZ(i,c.r,c.g,c.b)
     ink.needsUpdate=true
   }
 }
 function install(scene){
   const geometry=new T.BufferGeometry()
   ink=new T.Float32BufferAttribute(colors,3).setUsage(T.DynamicDrawUsage)
   geometry.setAttribute('position',new T.Float32BufferAttribute(points,3))
   geometry.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
   geometry.setAttribute('color',ink)
   geometry.setIndex(indices)
   geometry.computeVertexNormals()
   points.length=uv.length=colors.length=indices.length=0
   const mesh=new T.Mesh(geometry,new T.MeshStandardMaterial({map:atlas(),vertexColors:true,roughness:.86}))
   mesh.name='Carpintería y rótulos'
   mesh.userData.detail=true;mesh.receiveShadow=true
   scene.add(mesh)
 }
 return {add,skirting,install}
}
