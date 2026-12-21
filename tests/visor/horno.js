// Geometría mundial de la hoja de la pala, los panes y los dos agarres.
import {Vector3,Matrix4} from 'three'
import {character} from '../../web/personajes.js'
import {metresPerUnit} from '../../web/medidas.js'
import {bakeryMouth as lip} from '../../web/panaderia.js'
import {shirtEnvelope} from './contactos.js'

export function loadOven(people){
 const point=new Vector3(),inv=new Matrix4()
 const report={frames:0,low:Infinity,high:0,side:Infinity,grip:0,shirt:Infinity,
   inside:Infinity,back:Infinity,retract:-Infinity,skew:0}
 for(const medium of [true,false])for(const p of people){
   const {root,arms,body,animate}=character(p,true,true,false,medium)
   const sleeve=shirtEnvelope(body)
   const service=root.userData.service={job:'horno',open:true,settled:true,seat:{task:'pala'}}
   root.position.set(lip.x,8.68,.096)
   root.rotation.z=Math.PI
   const forearms=arms.map(arm=>arm.getObjectByName('antebrazo'))
   for(const state of ['empty','ready']){
     service.state=state
     let innermost=0,outermost=Infinity
     for(let i=0;i<45;i++){
       animate(i*249.6,false,false,false,false,false,'Horneando pan')
       root.updateMatrixWorld()
       const blade=root.getObjectByName('Pala de horno')
       const loaves=blade.getObjectByName('Pan en la pala')
       if(loaves.visible!==(state==='ready'))throw Error('Pan en la pala sin insumos')
       const handle=blade.getWorldPosition(new Vector3())
       inv.copy(body.matrixWorld).invert()
       for(let j=0;j<2;j++){
         const arm=forearms[j],pos=arm.geometry.attributes.position
         for(let k=0;k<pos.count;k++){
           point.fromBufferAttribute(pos,k).applyMatrix4(arm.matrixWorld).applyMatrix4(inv)
           report.shirt=Math.min(report.shirt,sleeve(point)*root.scale.z*metresPerUnit)
         }
         point.set(0,0,-.151).applyMatrix4(arms[j].children[0].matrixWorld)
         const dx=Math.max(0,Math.abs(handle.x-point.x)-.157/metresPerUnit)
         report.grip=Math.max(report.grip,Math.hypot(dx,handle.y-point.y,handle.z-point.z)*metresPerUnit)
       }
       const metal=blade.getObjectByName('Hoja de la pala')
       point.set(0,-.5,0).applyMatrix4(metal.matrixWorld)
       innermost=Math.max(innermost,point.y-lip.y)
       outermost=Math.min(outermost,point.y-lip.y)
       blade.traverseVisible(mesh=>{
         if(!mesh.isMesh)return
         const pos=mesh.geometry.attributes.position
         for(let k=0;k<pos.count;k++){
           point.fromBufferAttribute(pos,k).applyMatrix4(mesh.matrixWorld)
           if(point.y<lip.y-.012)continue
           report.low=Math.min(report.low,point.z-lip.z)
           report.high=Math.max(report.high,point.z)
           report.side=Math.min(report.side,lip.halfWidth-Math.abs(point.x-lip.x))
           report.back=Math.min(report.back,lip.y+lip.depth-point.y)
         }
       })
       report.frames++
     }
     report.inside=Math.min(report.inside,innermost)
     report.retract=Math.max(report.retract,outermost)
   }
 }
 if(!(report.frames>0&&report.low>0&&report.high<lip.z+.08&&report.side>0&&report.back>0&&
   report.grip<.001&&report.shirt>0&&report.inside>.072&&report.retract<0))
   throw Error('La pala debe entrar y salir sin cruzar la camisa ni el horno '+JSON.stringify(report))
 return report
}
