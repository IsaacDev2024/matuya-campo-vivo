// Texturas locales, repetibles, sin descargas ni acceso al reloj del modelo.
import * as T from 'three'
import {random} from './plantas.js'

export function texture(width,height,paint){
 const canvas=document.createElement('canvas')
 canvas.width=width;canvas.height=height
 paint(canvas.getContext('2d'))
 const map=new T.CanvasTexture(canvas)
 map.wrapS=map.wrapT=T.RepeatWrapping
 map.colorSpace=T.SRGBColorSpace
 map.anisotropy=4
 return map
}

export const crops=['empty','rice','banana','yam','corn','beans']
// Cultivos sin celda propia en el atlas: la yuca se ve como el ñame desde lejos.
export const cell=k=>crops.indexOf(k==='cassava'?'yam':k)
export const tints=['#995f39','#abc44e','#41904a','#6c973d','#bcc347','#78ab42']

// Las filas lejanas se pintan una sola vez. Las seis celdas se filtran con
// mipmaps para que las hojas no parpadeen al mover la cámara.
export function cropAtlas(){
 const n=256,rng=random(214)
 return texture(n*3,n*2,ctx=>{
   crops.forEach((kind,i)=>{
     ctx.save()
     ctx.translate(i%3*n,(1-Math.floor(i/3))*n)
     ctx.beginPath();ctx.rect(0,0,n,n);ctx.clip()
     const rows=[7,9,4,6,7,7][i]
     const gap=n/rows
     ctx.fillStyle=['#996038','#918951','#726541','#807339','#977d38','#7c723b'][i]
     ctx.fillRect(0,0,n,n)
     for(let x=gap/2;x<n;x+=gap){
       const ridge=ctx.createLinearGradient(x-gap/2,0,x+gap/2,0)
       ridge.addColorStop(0,'#321e164d');ridge.addColorStop(.27,'#ffdd902e')
       ridge.addColorStop(.62,'#6b45151f');ridge.addColorStop(1,'#30180459')
       ctx.fillStyle=ridge;ctx.fillRect(x-gap/2,0,gap+.5,n)
     }
     if(i)for(let y=0;y<n+gap*.5;y+=gap*.85)for(let x=gap/2;x<n;x+=gap){
       ctx.save()
       ctx.translate(x+gap*.11*(rng()-.5),y+gap*.19*(rng()-.5))
       ctx.fillStyle='#221e0e99'
       ctx.beginPath();ctx.ellipse(gap*.09,gap*.08,gap*.48,gap*.62,0,0,Math.PI*2);ctx.fill()
       ctx.rotate(rng()*Math.PI)
       for(let j=0;j<11;j++){
         ctx.rotate(2.4)
         const length=(.28+.37*rng())*gap,width=gap*[0,.07,.165,.21,.091,.195][i]
         ctx.fillStyle=j<4?['','#526e23','#1e643c','#355e2a','#657414','#415f1a'][i]:
           j<8?tints[i]:['','#e7d759','#8abe51','#a7c564','#ffdc53','#b6ce68'][i]
         ctx.beginPath();ctx.ellipse(length*.54,0,length*.61,width*(.65+rng()*.45),0,0,Math.PI*2);ctx.fill()
       }
       ctx.restore()
     }
     ctx.restore()
   })
 })
}

// Un solo mapa de tierra para todas las parcelas, también para cortes antiguos.
export function soilDetail(){
 const rng=random(19)
 return texture(512,512,ctx=>{
   ctx.fillStyle='#f2eee9';ctx.fillRect(0,0,512,512)
   for(let i=0;i<10500;i++){
     const x=rng()*512,y=rng()*512,r=1+rng()**6*4
     ctx.fillStyle=i%3?'#6b301623':'#ffffffc0'
     ctx.fillRect(x,y,r*1.5,r)
     if(r>4){
       ctx.fillStyle='#602c1760';ctx.fillRect(x+2,y+1,r,r*.75)
       ctx.fillStyle='#ffe9c6a0';ctx.fillRect(x,y-1,r,r*.55)
     }
   }
 })
}
