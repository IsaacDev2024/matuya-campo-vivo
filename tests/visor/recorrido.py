"""Medir recorridos de cámara sin enviar comandos ni consultar un servidor.

Ejemplo desde la raíz:
python tests/visor/recorrido.py corte.gz --base HEAD~1 --rondas 3 --salida paseo.json
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
from statistics import median

from playwright.sync_api import sync_playwright

import medir
from fluidez import local_clock, percentile
from rendimiento_agricola import PROBE as TIMER

# Misma altura del lienzo, campo de visión vertical y secuencia de posiciones.
# Solo «teclado» mide la respuesta a tiempo real, con colisiones y balanceo.
ROUTES = {
    'mercado': [-9.6, 6.35, -4.2, 6.35, .26, .01],
    'camino': [-51.5, -.18, -46, -.18, 1.52, -.05],
    'pradera': [-46, -18, -40, -18, 1.29, -.17],
    'plaza': [-3.35, 1.5, -3.35, 4.7, .62, .03],
    'fuente': [-1.6, -2.15, 1.6, -2.15, 0, .13],
    'cancha': [-14.9, -18.35, -11.2, -18.35, .07, -.17],
    'aerea': [0, 0, 10, 69, 0, 0],
    'global': [0, 0, 146, 146, 0, 0],
    'teclado': [-51.5, -.18, -46, -.18, 1.57, -.02],
}

PROBE = TIMER + """
let visits=null
const moveFrame=view.frame
view.frame=(now,dt)=>{
 if(!visits)return moveFrame(now,dt)
 const {cameraPath,frames,byKey,report}=visits
 const k=report.length
 if(!byKey)cameraPath(k/frames)
 const changed=moveFrame(now,byKey?dt:1000/60)
 report.push([now,performance.now()-window.startCPU,canvas.width,canvas.height])
 return changed
}
const drawRoute=renderer.render.bind(renderer)
renderer.render=(...args)=>{
 if(!visits)return drawRoute(...args)
 const {report,poses}=visits
 const k=report.length-1,r=report[k]
 r.push(performance.now()-window.startCPU)
 drawRoute(...args)
 r.push(performance.now()-window.startCPU)
 if(k%15===0||k===visits.frames){
   const p=camera.position
   let visible=0,bodies=0,faces=0,farthest=0
   for(const a of agents.values()){
     if(!a.root.visible)continue
     visible++
     if(!a.close||!a.rig)continue
     bodies++
     if(!a.rig.medium)faces++
     if(camera.isPerspectiveCamera)farthest=Math.max(farthest,p.distanceTo(a.root.position)*3.2)
   }
   const fieldsAt=[0,0,0,0]
   if(typeof fields!=='undefined'&&fields.plots)for(const f of fields.plots){
     if(f.active&&f.level>=0&&f.level<4)fieldsAt[f.level]++
   }
   poses.push({camera:[...p.toArray(),...camera.quaternion.toArray(),camera.zoom],
     visible,bodies,faces,farthest,fieldsAt,k})
 }
}
const waitW=type=>canvas.dispatchEvent(new KeyboardEvent(type,{key:'w',code:'KeyW',bubbles:true}))
window.probeRoute=async ([name,path,count,warm])=>{
 const [x,y,u,v,yaw,pitch]=path
 const air=name==='global'||name==='aerea',byKey=name==='teclado'
 const position=new T.Vector3(x,y,0).add(new T.Vector3(.16,-.63,1).setLength(300))
 view.restore({mode:air?'plan':'walk',target:[x,y,0],position:position.toArray(),
   zoom:air?32/u:1,yaw,pitch,fov:72})
 const cameraPath=q=>{
   if(air){
     camera.zoom=32/(u+q*(v-u))
     camera.updateProjectionMatrix()
   }else controls.target.set(x+(u-x)*q,y+(v-y)*q,0)
 }
 invalidate=true
 await new Promise(r=>setTimeout(r,warm))
 const report=[],poses=[]
 try{
   if(byKey){canvas.focus();waitW('keydown')}
   const row=await new Promise((finish,fail)=>{
     visits={report,poses,frames:count,cameraPath,byKey}
     bench.samples.length=0
     series={times:[],jobs:[],gpu:[],frames:count,finish}
     setTimeout(()=>{if(series?.finish===finish)fail(Error('Faltan cuadros en '+name))},count*300)
   })
   return {...row,report,poses,settings:typeof graphics==='undefined'?{}:graphics.value,
     memory:{...renderer.info.memory},actors:agents.size,total:roots.length,
     texture:typeof grid==='undefined'?null:grid.landscape?.size,
     heap:performance.memory?.usedJSHeapSize}
 }finally{
   visits=null
   if(byKey)waitW('keyup')
 }
}
"""


def instrument(name, source):
    source = local_clock(name, source)
    if name == 'campo.js':
        marker = b"renderer.setAnimationLoop(now=>{"
        if marker not in source:
            raise ValueError("Revisar el bucle de dibujo de la referencia")
        return source.replace(marker, marker + b"\n window.startCPU=performance.now()\n", 1)
    return source


def metrics(result, name, count):
    report, poses = result.pop("report"), result.pop("poses")
    samples, times, gpu = result.pop("samples"), result.pop("times"), result.pop("gpu")
    assert len(samples) == len(times) == len(report) == count + 1
    dims = sorted({tuple(pair[2:4]) for pair in report})
    assert len(dims) == 1, "Resolución cambiante. Repetir con perfil fijo"
    dt = [b[0] - a[0] for a, b in zip(report, report[1:])]
    duration = times[-1] - times[0]
    assert duration > 0 and min(dt) >= 0
    for key, vals in (('cuadro', dt), ('cpu', [r[-1] for r in report]),
                      ('escena', [r[-2] for r in report]), ('envio', [s[2] for s in samples]), ('gpu', gpu)):
        result[key + '_ms'] = {f'p{q}': percentile(vals, q/100) for q in (50, 95, 99)} if vals else None
    result.update(ruta=name, fps=round(count * 1000 / duration, 2), intervalos=count,
                  gpu_muestras=len(gpu), mayores_25=sum(x > 25 for x in dt),
                  mayores_34=sum(x > 34 for x in dt), max_ms=round(max(dt), 2),
                  llamadas=median(v[0] for v in samples), triangulos=median(v[1] for v in samples),
                  detalle_max=max(v['bodies'] for v in poses), caras_max=max(v['faces'] for v in poses),
                  distancia_max=None if name in ('aerea','global') else round(max(v['farthest'] for v in poses), 2),
                  proyecciones=poses, buffer=dims[0])
    return result


def run(browser, payload, revision, args):
    p, errors = medir.prepare(browser, payload, PROBE, revision, transform=instrument, motion='no-preference')
    try:
        p.wait_for_function("window.bench?.samples.length>4")
        if p.locator('#quality').count():
            p.select_option('#quality', str(args.calidad), force=True)
        p.add_style_tag(content="main>section{width:1200px!important;height:786px!important}")
        p.wait_for_timeout(1600)
        rows = []
        for name in args.rutas:
            report = p.evaluate("opts=>probeRoute(opts)", [name, ROUTES[name], args.cuadros, args.calentar])
            assert not errors, errors
            row = metrics(report, name, args.cuadros)
            row["version"] = revision or 'local'
            print(row["version"], name, row["buffer"], row["fps"], row["cuadro_ms"],
                  row["cpu_ms"]["p95"], (row["gpu_ms"] or {}).get("p50"), row["llamadas"],
                  row["triangulos"], row["detalle_max"], row["distancia_max"], flush=True)
            rows.append(row)
        return rows
    finally:
        p.close()


def compare(rows):
    for name in {row['ruta'] for row in rows}:
        current = [row for row in rows if row['ruta'] == name]
        base = current[0]
        for row in current[1:]:
            assert (row['buffer'], row['total'], row['actors']) == (base['buffer'], base['total'], base['actors'])
            if name == 'teclado':
                continue
            delta = max(abs(a - b) for q, r in zip(base['proyecciones'], row['proyecciones'], strict=True)
                        for a, b in zip(q['camera'], r['camera'], strict=True))
            assert delta < .001, (name, 'Cámaras distintas', delta)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('corte', type=Path, help="Respuesta /live completa, local, comprimida con gzip")
    cli.add_argument('--base')
    cli.add_argument('--revision')
    cli.add_argument('--webkit', action='store_true')
    cli.add_argument('--calidad', type=int, choices=range(4), default=2)
    cli.add_argument('--cuadros', type=int, default=180)
    cli.add_argument('--calentar', type=int, default=1000, help="Milisegundos por cámara")
    cli.add_argument('--rondas', type=int, default=3)
    cli.add_argument('--salida', type=Path, required=True)
    cli.add_argument('--rutas', nargs='+', choices=list(ROUTES), default=list(ROUTES))
    args = cli.parse_args()
    if args.rondas < 1 or args.cuadros < 2 or args.calentar < 0:
        cli.error("Usa una o más rondas y al menos dos cuadros")
    data = args.corte.read_bytes()
    raw = gzip.decompress(data)
    w = json.loads(raw)
    if w.get('paused') or w.get('error'):
        cli.error("Se requiere un corte activo")
    payload = {w['tick']: data}
    rows, revisions = [], [args.revision]
    if args.base:
        revisions.insert(0, args.base)
    with sync_playwright() as pw:
        browser = pw.webkit.launch() if args.webkit else medir.chromium(pw, None)
        result = dict(motor=browser.browser_type.name, navegador=browser.version, tick=w['tick'],
                      sha256=hashlib.sha256(raw).hexdigest(), hogares=len(w.get('homes', [])), rondas=rows)
        try:
            for turn in range(args.rondas):
                for revision in revisions:
                    batch = run(browser, payload, revision, args)
                    for row in batch:
                        row['ronda'] = turn + 1
                    rows.extend(batch)
                    compare(rows)
                    args.salida.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
                revisions.reverse()
        finally:
            browser.close()


if __name__ == "__main__":
    main()
