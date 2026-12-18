"""Reproduce un día en el navegador con reloj controlado. No mide los FPS del equipo."""

import argparse
import json
from playwright.sync_api import sync_playwright
from medir import chromium, prepare, snapshots

# No se escribe en /live. Todas las respuestas proceden del mismo mundo
# temporal. Se evalúa la posición de cada persona exterior, incluso fuera
# de cámara, después de mover el transporte y antes de dibujar el cuadro.
PROBE = """
clearTimeout(timer)
renderer.setAnimationLoop(null)
window.recorrer=async ({hz,ticks})=>{
  const world=grid.physics,prev=new WeakMap(),cells=new Map()
  const result={hz,cuadros:0,posiciones:0,sinLugar:0,obstaculos:0,cruces:0,
    objetosNuevos:0,vehiculos:0,superposiciones:0,ejemplos:[]}
  const dt=1000/hz,frames=Math.round(450/dt)
  let now=0
  performance.now=()=>now
  state={...state,paused:true}
  show()

  function check(m){
    if(m.indoor||m.absent||m.person.action==='Ambulancia en camino'){
      prev.delete(m)
      return
    }
    const {x,y}=m.root.position,uid=m.person.uid
    function issue(kind,item){
      result[kind]++
      if(result.ejemplos.length<5)result.ejemplos.push({tick:state.tick,uid,x,y,kind,item})
    }
    if(m.unplaced){issue('sinLugar');return}
    result.posiciones++
    const old=prev.get(m)
    const solid=world.blocked(x,y),car=world.vehicleAt(x,y)
    if(solid)issue('obstaculos',solid)
    if(car)issue('vehiculos',car)
    if(old&&(x!==old.x||y!==old.y)){
      const hit=world.crossing(old.x,old.y,x,y)
      if(hit)issue(world.blocked(old.x,old.y)?'objetosNuevos':'cruces',hit)
    }
    const r=Math.min(.235,m.root.scale.x*.21)
    for(let i=Math.floor(x-.5);i<=Math.floor(x+.5);i++){
      for(let j=Math.floor(y-.5);j<=Math.floor(y+.5);j++){
        const list=cells.get(i*4096+j)
        if(list)for(const p of list){
          if((p.x-x)**2+(p.y-y)**2<(p.r+r)**2-1e-7)issue('superposiciones',p.uid)
        }
      }
    }
    const key=Math.floor(x)*4096+Math.floor(y)
    const point={x,y,r,uid}
    if(!cells.has(key))cells.set(key,[])
    cells.get(key).push(point)
    prev.set(m,point)
  }

  for(const tick of ticks){
    const res=await fetch('/paso/'+tick)
    const body=res.body.pipeThrough(new DecompressionStream('gzip'))
    state=await new Response(body).json()
    if(state.tick!==tick||state.error)throw Error('Estado inválido en '+tick)
    show()
    for(let j=0;j<frames;j++){
      trucks.frame(dt)
      passers.begin()
      cells.clear()
      for(const list of [agents.values(),residents.models()])for(const m of list){
        step(m,now,passers,dt,floor,false)
        check(m)
      }
      result.cuadros++
      now+=dt
    }
  }
  return result
}
"""


def run(browser, data, hz):
    page, errors = prepare(browser, data, PROBE)
    page.wait_for_function("!!window.recorrer")
    result = page.evaluate("args=>recorrer(args)", {"hz": hz, "ticks": list(data)})
    page.close()
    assert not errors, errors
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canal", help="Canal de Chromium instalado")
    parser.add_argument("--hz", nargs="+", type=int, default=[15, 30, 60, 120])
    args = parser.parse_args()
    if not all(10 <= hz <= 240 for hz in args.hz):
        parser.error("La frecuencia debe estar entre 10 y 240 Hz")
    data = snapshots(678, 1440, 4)
    with sync_playwright() as pw:
        browser = chromium(pw, args.canal)
        results = [run(browser, data, hz) for hz in args.hz]
        browser.close()
    print(json.dumps(results, indent=2, ensure_ascii=False))
    if any(row["ejemplos"] or not row["posiciones"] for row in results):
        raise SystemExit("Revisar la trayectoria en los pasos indicados")


if __name__ == "__main__":
    main()
