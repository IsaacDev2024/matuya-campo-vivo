// Orden de prioridad en el mapa: controles, lugares, rostros, hogares y nombres.
// Las cajas de la interfaz solo se leen cuando cambia su tamaño o visibilidad.
export function labels(canvas){
 const hud=[...canvas.parentElement.querySelectorAll('nav,#tools,#navigation,#lens,#mini,#timebar,#scale,#followText,#tour,#routeLegend,#pad,#message,#home')]
 const boxes=[]
 let dirty=true,base=0,pins=0,width,height
 const invalidate=()=>{dirty=true}
 const observer=new ResizeObserver(invalidate)
 for(const element of [canvas,...hud])observer.observe(element)
 function reserve(x,y,w,h=23){
   const left=x-w/2,right=x+w/2,top=y-h,bottom=y
   if(left<3||right>width-3||top<3||bottom>height-3)return false
   for(const box of boxes)if(left<box.right+4&&right>box.left-4&&top<box.bottom+4&&bottom>box.top-4)return false
   boxes.push({left,right,top,bottom})
   return true
 }
 function protect(x,y,r){
   if(x+r>0&&x-r<width&&y+r>0&&y-r<height)
     boxes.push({left:x-r,right:x+r,top:y-r,bottom:y+r*2.4})
 }
 function begin(){
   if(dirty){
     dirty=false
     const bounds=canvas.getBoundingClientRect()
     width=bounds.width;height=bounds.height
     boxes.length=0
     for(const element of hud){
       const b=element.getBoundingClientRect()
       if(!b.width||!b.height)continue
       boxes.push({left:b.left-bounds.left,right:b.right-bounds.left,top:b.top-bounds.top,bottom:b.bottom-bounds.top})
     }
     base=boxes.length
   }
   boxes.length=base
 }
 function people(redraw){
   if(redraw)pins=boxes.length
   boxes.length=pins
 }
 return {reserve,protect,begin,people,invalidate,get dirty(){return dirty}}
}
