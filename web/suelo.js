// Altura visual de pavimentos, caminos, jardines y parcelas. Una celda
// contiene solo las superficies cercanas. La altura nunca altera una ruta.
const cell=x=>Math.floor(x/3)
const key=(i,j)=>i*4096+j
function add(index,s){
 const dx=Math.abs(s.cos)*s.a+Math.abs(s.sin)*s.b
 const dy=Math.abs(s.sin)*s.a+Math.abs(s.cos)*s.b
 for(let i=cell(s.x-dx);i<=cell(s.x+dx);i++)for(let j=cell(s.y-dy);j<=cell(s.y+dy);j++){
   const id=key(i,j)
   if(!index.has(id))index.set(id,[])
   index.get(id).push(s)
 }
}
function rectangle(x,y,w,d,z,angle=0){
 return {x,y,z,a:w/2,b:d/2,cos:Math.cos(angle),sin:Math.sin(angle)}
}
function level(bucket,x,y,z){
 if(bucket)for(const s of bucket){
   if(s.z<=z)continue
   const dx=x-s.x,dy=y-s.y
   if(Math.abs(dx*s.cos+dy*s.sin)>s.a||Math.abs(dy*s.cos-dx*s.sin)>s.b)continue
   if(!s.contains||s.contains(x,y))z=s.z
 }
 return z
}

export function footing(){
 const fixed=new Map(),paths=new Map()
 function tile(x,y,w,d,z,angle){
   add(fixed,rectangle(x,y,w,d,z,angle))
 }
 function plot({min,max},contains){
   const s=rectangle((min.x+max.x)/2,(min.y+max.y)/2,max.x-min.x,max.y-min.y,0)
   s.contains=contains
   add(fixed,s)
 }
 function trails(rows){
   paths.clear()
   for(const [x,y,a,b,n] of rows){
     add(paths,rectangle((x+a)/2,(y+b)/2,Math.hypot(a-x,b-y)+.2,
       Math.min(.68,.12+.02*n),.026,Math.atan2(b-y,a-x)))
   }
 }
 function height(x,y){
   const k=key(cell(x),cell(y))
   return .002+level(paths.get(k),x,y,level(fixed.get(k),x,y,-.13))
 }
 return {tile,plot,trails,height}
}
