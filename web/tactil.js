import * as T from 'three'

// En estratégica cada gesto se referencia al suelo. Cambiar el número de
// dedos renueva la referencia sin trasladar ni rotar la cámara.
export function mapTouch(canvas,camera,controls,cancel,zoom){
 const surface=canvas.parentElement,fingers=new Map(),ray=new T.Raycaster()
 const ground=new T.Plane(new T.Vector3(0,0,1),0)
 const active=()=>controls.enabled&&controls.object===camera
 const overMap=e=>e.target===canvas||e.target.closest('.pin,.familyPin')
 let origin,dragged=false,pinching=false,zoomDrag=null
 function point({x,y}){
   const rect=canvas.getBoundingClientRect()
   const view=controls.object
   view.updateMatrixWorld()
   ray.setFromCamera({x:2*(x-rect.left)/rect.width-1,y:1-2*(y-rect.top)/rect.height},view)
   if(ray.ray.direction.z>-.08)return null
   return ray.ray.intersectPlane(ground,new T.Vector3())
 }
 function anchor(before,after,factor=1,angle=0){
   const start=point(before)
   if(angle){
     const offset=camera.position.clone().sub(controls.target)
     offset.applyAxisAngle(camera.up,angle)
     camera.position.copy(controls.target).add(offset)
     camera.lookAt(controls.target)
   }
   if(factor!==1)zoom(factor)
   const end=point(after)
   if(!start||!end)return
   const shift=start.sub(end)
   controls.object.position.add(shift);controls.target.add(shift)
 }
 function gesture(){
   const [a,b]=fingers.values()
   if(!b)return {x:a.x,y:a.y,span:1,angle:0}
   return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,span:Math.max(16,a.distanceTo(b)),angle:Math.atan2(b.y-a.y,b.x-a.x)}
 }
 function down(e){
   if(!active()||!overMap(e)||e.button!==0||e.shiftKey||zoomDrag)return
   cancel()
   e.target.setPointerCapture(e.pointerId)
   // El arrastre con tecla permite usar también un ratón sin rueda. Mantener
   // fijo el punto inicial y consumir el clic para no abrir una parcela.
   if((e.metaKey||e.ctrlKey)&&e.pointerType==='mouse'&&!fingers.size){
     zoomDrag={id:e.pointerId,x:e.clientX,y:e.clientY,last:e.clientY}
     dragged=true
     e.preventDefault();e.stopPropagation()
     return
   }
   dragged=fingers.size>0
   fingers.set(e.pointerId,new T.Vector2(e.clientX,e.clientY))
   origin=gesture();pinching=false
 }
 function drag(e){
   if(zoomDrag?.id===e.pointerId){
     anchor(zoomDrag,zoomDrag,Math.exp((zoomDrag.last-e.clientY)*.006))
     zoomDrag.last=e.clientY
     e.stopPropagation()
     return
   }
   const p=fingers.get(e.pointerId)
   if(!p)return
   const before=gesture()
   p.set(e.clientX,e.clientY)
   const after=gesture()
   if(!dragged&&Math.hypot(after.x-origin.x,after.y-origin.y)<4)return
   const from=dragged?before:origin
   dragged=true
   let factor=1
   if(fingers.size===2&&(pinching||Math.abs(after.span-origin.span)>5)){
     factor=after.span/(pinching?before.span:origin.span)
     pinching=true
   }
   anchor(from,after,factor,e.pointerType==='touch'?after.angle-before.angle:0)
 }
 function end(e){
   if(zoomDrag?.id===e.pointerId){
     zoomDrag=null
     e.stopPropagation()
     return
   }
   if(!fingers.delete(e.pointerId))return
   if(fingers.size)origin=gesture()
   pinching=false
 }
 surface.addEventListener('pointerdown',down,true)
 surface.addEventListener('pointermove',drag,true)
 for(const type of ['pointerup','pointercancel','lostpointercapture'])
   surface.addEventListener(type,end,true)
 for(const type of ['click','dblclick'])surface.addEventListener(type,e=>{
   if(active()&&dragged&&overMap(e)&&e.detail>0){e.preventDefault();e.stopPropagation()}
 },true)
 // El navegador entrega el desplazamiento del trackpad como wheel.
 // La unidad y el tamaño de delta no identifican el dispositivo con certeza.
 const input=document.getElementById('mapInput'),key='campo.mapInput'
 input.value=/Mac/.test(navigator.platform)?'trackpad':'wheel'
 try{
   const saved=localStorage.getItem(key)
   if(['trackpad','reverse','wheel'].includes(saved))input.value=saved
 }catch{}
 input.onchange=()=>{try{localStorage.setItem(key,input.value)}catch{}}
 const capture={capture:true,passive:false}
 let scale=null
 surface.addEventListener('wheel',e=>{
   // Reservar ⌘/Ctrl para zoom sobre el mapa. Fuera del lienzo se
   // mantienen los atajos del navegador y el desplazamiento de los paneles.
   const modifier=e.metaKey||e.ctrlKey
   if(!controls.enabled||!overMap(e)||!active()&&!modifier)return
   e.preventDefault();e.stopPropagation();cancel()
   if(scale!==null)return
   const pos={x:e.clientX,y:e.clientY}
   const unit=e.deltaMode===1?16:e.deltaMode===2?canvas.clientHeight:1
   if(modifier||input.value==='wheel'||e.deltaMode!==0){
     anchor(pos,pos,Math.exp(T.MathUtils.clamp(-e.deltaY*unit*(e.ctrlKey?.01:.002),-.5,.5)))
   }else{
     const sign=input.value==='reverse'?1:-1
     anchor(pos,{x:pos.x+sign*e.deltaX,y:pos.y+sign*e.deltaY})
   }
 },capture)
 // Safari en macOS comunica el pellizco mediante GestureEvent.
 for(const type of ['gesturestart','gesturechange','gestureend']){
   surface.addEventListener(type,e=>{
     if(!active()||fingers.size||(!overMap(e)&&scale===null))return
     e.preventDefault();cancel()
     if(type==='gestureend'){scale=null;return}
     if(type==='gesturechange'&&scale&&e.scale>0){
       const pos={x:e.clientX,y:e.clientY}
       anchor(pos,pos,e.scale/scale)
     }
     scale=e.scale||1
   },capture)
 }
 return ()=>{fingers.clear();zoomDrag=null;dragged=false;scale=null}
}

export function walkStick(el,move){
 let id=null,x=0,y=0
 const thumb=el.firstElementChild
 function reset(){
   id=null;x=y=0;thumb.style.transform=''
 }
 function drag(e){
   if(e.pointerId!==id)return
   const box=el.getBoundingClientRect(),r=box.width*.34
   const dx=e.clientX-box.left-box.width/2,dy=e.clientY-box.top-box.height/2
   const dist=Math.hypot(dx,dy),scale=Math.min(1,r/(dist||1))
   thumb.style.transform='translate('+dx*scale+'px,'+dy*scale+'px)'
   const gain=T.MathUtils.clamp((dist/r-.12)/.88,0,1)/(dist||1)
   x=dx*gain;y=-dy*gain
 }
 el.onpointerdown=e=>{
   if(id!==null)return
   e.preventDefault();id=e.pointerId;el.setPointerCapture(id);drag(e)
 }
 el.onpointermove=drag
 el.onpointercancel=el.onpointerup=el.onlostpointercapture=e=>{if(e.pointerId===id)reset()}
 return {reset,frame(seconds){
   if(document.querySelector('dialog[open]'))reset()
   if(x||y)move(x,y,seconds*Math.hypot(x,y),1)
 }}
}
