// Solo afecta al búfer WebGL. La cámara, el ratón, los textos y la simulación
// siempre usan las mismas dimensiones CSS y el mismo reloj.
export function resolution(apply){
 let ceiling=1,ratio=0,last=0,elapsed=0,frames=0,healthy=0,slow=0
 function reset(){
   last=elapsed=frames=healthy=slow=0
 }
 function resize(width,height,device){
   const pixels=Math.max(1,width*height)
   ceiling=Math.min(device,1.6,Math.max(1,Math.sqrt(3800000/pixels)))
   reset()
   adjust(ceiling)
 }
 function adjust(value){
   const next=Math.min(ceiling,Math.max(.8,value))
   if(next===ratio)return
   ratio=next
   apply(next)
 }
 function frame(now){
   const dt=now-last
   last=now
   if(dt<=0||dt>160)return
   elapsed+=dt;frames++
   if(elapsed<1100)return
   const average=elapsed/frames
   elapsed=frames=0
   // Ignorar el arranque, un salto aislado y los paneles estables de 30 Hz.
   // Recuperar nitidez más despacio para evitar cambios de escala repetidos.
   slow=average>37?slow+1:0
   healthy=average<21?healthy+1:0
   if(slow>=2){adjust(ratio-.16);slow=0}
   else if(healthy>=5){adjust(ratio+.1);healthy=0}
 }
 return {resize,frame,reset}
}
