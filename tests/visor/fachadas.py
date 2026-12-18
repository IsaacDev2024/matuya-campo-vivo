"""Comprobar fachadas, solares y mostradores sin modificar la partida."""

from playwright.sync_api import sync_playwright
from medir import chromium, prepare, snapshots
from campo.dynamics import SITES

PROBE = """
window.probarTiendas=sites=>{
 const base={...boot,homes:boot.homes.map(({store,...h})=>h)}
 const check=(ok,label)=>{if(!ok)throw Error(label)}
 const {counters,physics,fronts,panes}=grid
 for(const [x,y,name] of [[-15.4,1.9,'La Loma'],[15.3,1.9,'La Vega'],[9.3,10.5,'Casa comunal']]){
   check(physics.blocked(x,y)===name,'Identificación de la construcción en '+name)
 }
 drawShops(base)
 const model=JSON.stringify(boot)
 // Comprobar también lotes que todavía no tienen una casa en esta semilla.
 for(const {x,y,s} of grid.land.trees)for(const [u,v] of sites){
   check(Math.abs(x-u)>=1+.1*s||Math.abs(y-v)>=.77+.1*s,'Tronco en el lote '+[u,v])
 }
 const [x,y]=sites[0]
 const construction=tasks=>drawWorks({...base,
   lab:{...base.lab,shifts:[],flags:{...base.lab.flags,infrastructure:true}},
   village:{...base.village,tasks,vacant:[]}},physics,panes)
 construction({})
 check(!physics.blocked(x,y),'Lote ocupado antes de reservar')
 for(const work of [0,1,100]){
   construction({'Construcción':{x,y:y-1.5,work}})
   check(physics.blocked(x,y)==='Obra','No se reservó el lote al asignar el trabajo')
 }
 construction({})
 check(!physics.blocked(x,y),'Quedó una obra tras cancelar la reserva')
 drawWorks(boot,physics,panes)
 const revision=physics.revision
 const saved=new Map([...grid.structures,...grid.closeups].map(m=>[m,m.instanceMatrix.array.slice()]))
 let cases=0
 for(const good of ['eggs','oil','milk']){
   for(let i=0;i<base.homes.length;i+=6){
     const homes=base.homes.map((h,j)=>j<i||j>=i+6?h:{...h,store:{id:j+1,good}})
     const w={...base,homes}
     drawShops(w)
     const g=counters.geometry
     check(counters.visible&&g.userData.distant>0,'Mostrador ausente')
     check(g.userData.distant<g.attributes.position.count,'Falta detalle cercano')
     check(g.attributes.position.array.every(Number.isFinite),'Pieza no finita')
     drawShops(w)
     check(g===counters.geometry,'Se reconstruyó un mostrador sin cambios')
     for(const h of homes.slice(i,i+6)){
       const f=fronts.get(h.id)
       check(f.parts.length>0&&panes.some(p=>p.id===h.id&&p.shop),'Sin ventana H'+h.id)
       // Todo el mueble se encuentra dentro de la huella anterior de la casa.
       for(const x of [f.left,(f.left+f.right)/2,f.right])for(const y of [f.face,f.back]){
         check(physics.blocked(x,y)==='Vivienda H'+h.id,'Mostrador fuera de H'+h.id)
       }
       for(const {mesh,i:k} of f.parts){
         const a=saved.get(mesh),j=k*16
         check(a[j+12]+a[j]/2>f.left-.00001&&a[j+12]-a[j]/2<f.right+.00001&&
           a[j+13]-a[j+5]/2<f.back+.00001&&a[j+14]-a[j+10]/2<f.top+.00001,
           'Índice de la fachada equivocado en H'+h.id)
       }
       cases++
     }
     check(physics.revision===revision,'Se modificó el paso')
   }
 }
 drawShops(base)
 check(!counters.visible&&panes.every(p=>!p.shop),'Quedó una tienda tras el cierre')
 for(const [mesh,before] of saved){
   check(mesh.instanceMatrix.array.every((v,i)=>v===before[i]),'Cambió una pieza tras el cierre')
 }
 check(JSON.stringify(boot)===model,'Cambió el estado')
 return cases
}
"""

if __name__ == "__main__":
    data = snapshots(381, 80, 80)
    with sync_playwright() as pw:
        browser = chromium(pw, None)
        page, errors = prepare(browser, data, PROBE)
        page.wait_for_function("!!window.probarTiendas")
        examples = page.evaluate("sites=>probarTiendas(sites)", SITES)
        assert examples > 0 and not errors, errors
        browser.close()
    print(f"{examples} combinaciones de fachada y producto verificadas")
