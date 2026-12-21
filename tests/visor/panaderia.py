"""Horno, mostrador y señales con cortes locales del visor y fotogramas de repetición."""

import argparse
import gzip
import json
from pathlib import Path

from medir import PROBE, chromium, prepare, snapshots, sync_playwright


CHECK = PROBE + """
window.checkBakery=async frames=>{
 const {bakeryTargets}=await import('./panaderia.js')
 const {supply}=await import('./existencias.js')
 const {serviceGestures}=await import('/prueba-mostrador.js')
 const check=(test,why)=>{if(!test)throw Error(why)}
 const original=JSON.stringify(boot)
 const stall=()=>scene.getObjectByName('Turno horno')
 const place={key:'horno',name:'Tienda de pan',x:-8,y:8,staff:2,visitors:1}
 const stage=(minute,corn,price=1,commerce=true)=>{
   const stock={corn,rice:0,beans:0,yam:0,banana:0}
   return {minute,day:boot.day,night:{places:[place]},farmers:[],
     lab:{flags:{commerce}},shop:{stock,prices:{corn:price}}}
 }
 const examples={corte:boot}
 for(const [title,minute] of [['dia',810],['noche',108]]){
   examples[title+'-sin']=stage(minute,0)
   examples[title+'-con']=stage(minute,.08)
 }
 for(const f of frames){
   // Los campos que recibe film.night() en replay.js. No importar las
   // existencias de un corte posterior para rellenar el historial.
   examples['rep-'+f.tick]={minute:f.minute,day:f.day,night:{places:f.places},
     farmers:f.actors.map(a=>({home:a[3],indoors:a[4]==null,action:a[6]}))}
 }
 const blocked=()=>{
   const cells=[]
   for(let i=-28;i<=28;i++)for(let j=-43;j<=35;j++)
     cells.push(grid.physics.blocked(-7.8+.04*i,8.8+.04*j))
   return JSON.stringify(cells)
 }
 const before=blocked()
 const record=[]
 function status(w,expected){
   drawNight(w)
   const group=stall(),label='turno '+w.minute+' '+expected
   check(group?.visible,'Falta el '+label)
   const visible=name=>group.getObjectByName(name)?.visible
   check(visible('Horno y bandejas')&&visible('Panadería'),'Falta mobiliario en '+label)
   for(const [name,state] of [['Muestra de pan','ready'],['Brasas','ready'],
                              ['Sin insumos','empty'],['Sin datos','unknown']])
     check(visible(name)===(state===expected),name+' contradice el '+label)
   group.updateMatrixWorld(true)
   const ray=new T.Raycaster()
   function first(x,z){
     ray.set(new T.Vector3(x,7,z),new T.Vector3(0,1,0))
     return ray.intersectObjects(group.children).find(hit=>hit.object.visible)
   }
   const target=bakeryTargets.oven,opening=first(target.x,target.z)
   check(opening&&Math.abs(opening.point.y-target.y-.042)<.002,'La boca del horno ha quedado tapada')
   check(first(-7.8,.832)?.object.name==='Panadería','La guirnalda oculta el nombre')
   if(expected==='empty')check(first(bakeryTargets.trays.x,.469)?.object.name==='Sin insumos',
     'La placa de insumos quedó oculta')
   let draws=0,triangles=0
   group.traverseVisible(m=>{
     if(!m.isMesh)return
     draws++
     triangles+=(m.geometry.index||m.geometry.attributes.position).count*(m.count??1)/3
   })
   check(draws<=7&&triangles<5700,'Presupuesto de geometría excedido en '+label)
   record.push([w.minute,expected,draws,triangles])
 }
 status(examples['noche-con'],'ready')
 const booth=stall(),kiln=booth.getObjectByName('Horno y bandejas'),bread=booth.getObjectByName('Muestra de pan')
 const box=new T.Box3().setFromObject(kiln)
 check(box.min.x>=-8.418&&box.max.x<=-7.182&&box.min.y>=8.91&&box.max.y<9.875&&box.min.z>.096,
   'El horno o la pala invaden el paso')
 const v=kiln.geometry.attributes.position,idx=kiln.geometry.index
 for(let i=0;i<idx.count;i+=3){
   const p=j=>new T.Vector3().fromBufferAttribute(v,idx.getX(i+j))
   check(new T.Triangle(p(0),p(1),p(2)).getArea()>1e-9,'Triángulo degenerado en la bóveda')
 }
 const m=new T.Matrix4(),p=new T.Vector3(),ray=new T.Raycaster()
 const vertices=bread.geometry.attributes.position
 for(let i=0;i<bread.count;i++){
   bread.getMatrixAt(i,m)
   m.premultiply(bread.matrixWorld)
   let gap=1
   for(let j=0;j<vertices.count;j++){
     p.fromBufferAttribute(vertices,j).applyMatrix4(m);p.z+=.001
     ray.set(p,new T.Vector3(0,0,-1))
     const hit=ray.intersectObject(kiln)[0]
     check(hit&&hit.point.z>.55,'Un pan se sale de la bandeja')
     gap=Math.min(gap,hit.distance-.001)
   }
   check(Math.abs(gap)<1e-5,'La muestra de pan flota o atraviesa la bandeja')
 }
 for(const [name,w] of Object.entries(examples)){
   if(!w.night?.places.some(p=>p.key==='horno'&&p.staff))continue
   status(w,name.startsWith('rep-')?'unknown':name==='corte'?supply(w):name.endsWith('-con')?'ready':'empty')
 }
 status(stage(111,.079),'empty')
 status(stage(112,.08,0),'empty')
 status(stage(113,.08,1,false),'disabled')
 status({...stage(114,.08),shop:{}},'unknown')
 const stamp=bread.instanceMatrix.version
 for(const staff of [0,3,0,1,0]){
   const next={...examples['dia-con'],night:{places:[{...place,staff}]}}
   drawNight(next)
   check(stall()===booth&&stall().visible===!!staff,'El cambio de turno duplicó o dejó abierto el puesto')
   check(stamp===bread.instanceMatrix.version&&blocked()===before,'Se alteró el paso o se resubió el pan')
 }
 drawNight({farmers:[],minute:0})
 check(!booth.visible,'Quedó un horno sin turno')
 check(original===JSON.stringify(boot),'El dibujo cambió el estado del mundo')
 drawNight(boot)
 window.bakeryShot=(name,side)=>{
   const sample=examples[name]
   const commerce=sample.lab?.flags?.commerce
   drawShops({...boot,shop:sample.shop,lab:{...boot.lab,flags:{...boot.lab?.flags,commerce}}})
   drawNight(sample)
   lighting(sample.minute/60,sample.day)
   $('actors').checked=false
   const [x,y,yaw,pitch]=side?[-7.122,8.127,-.52,.126]:[-7.8,7.89,0,.042]
   view.restore({...view.snapshot(),mode:'walk',target:[x,y,0],yaw,pitch,fov:side?68:64})
   invalidate=true
 }
 const checks=serviceGestures([0,.079,.08,.45,0].map(qty=>{
   const w=stage(112,qty)
   w.night.places=['horno','mercado','cafe','plaza'].map(key=>({...place,key}))
   return w
 }).concat(Object.values(examples)))
 return {record,checks,names:Object.keys(examples)}
}
"""


def run(browser, data, frames, out):
    page, errors = prepare(browser, data, CHECK)
    gestures = Path(__file__).with_name("mostrador.js").read_text(encoding="utf-8")
    page.route("http://127.0.0.1/prueba-mostrador.js", lambda r: r.fulfill(
        body=gestures.replace("../../web/", "./"), content_type="text/javascript"))
    page.wait_for_function("window.checkBakery && bench.samples.length>2")
    report = page.evaluate("frames=>checkBakery(frames)", frames)
    print(report["record"], report["checks"], "cambios de gesto")
    if out:
        out.mkdir(exist_ok=True, parents=True)
        page.add_style_tag(content="main>section{width:1200px!important;height:786px!important}"
                          "main>section>*:not(canvas),aside,header{visibility:hidden!important}")
        for name in report["names"]:
            for side, title in [(False, "frente"), (True, "lateral")]:
                page.evaluate("([n,s])=>bakeryShot(n,s)", [name, side])
                page.wait_for_timeout(210)
                page.locator("#worldCanvas").screenshot(path=out / f"{name}-{title}.jpg", quality=95, scale="css")
    page.close()
    assert not errors, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corte", type=Path, help="Corte del visor comprimido con gzip")
    parser.add_argument("--fotograma", type=Path, action="append", default=[], help="JSON gzip de una repetición")
    parser.add_argument("--imagenes", type=Path)
    parser.add_argument("--webkit", action="store_true")
    args = parser.parse_args()
    data = {0: args.corte.read_bytes()} if args.corte else snapshots(381, 80, 80)
    frames = [json.loads(gzip.decompress(path.read_bytes())) for path in args.fotograma]
    with sync_playwright() as pw:
        browser = pw.webkit.launch() if args.webkit else chromium(pw, None)
        run(browser, data, frames, args.imagenes)
        browser.close()
