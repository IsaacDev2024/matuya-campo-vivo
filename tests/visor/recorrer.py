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
window.recorrer=async ({hz,ticks,intervals})=>{
  const world=grid.physics,prev=new WeakMap(),cells=new Map()
  const result={hz:hz||'irregular',cuadros:0,posiciones:0,sinLugar:0,obstaculos:0,cruces:0,
    objetosNuevos:0,vehiculos:0,superposiciones:0,saltosPeatonales:0,desfaseMaximo:0,detenidos:0,
    dobleVehiculo:0,sobreRuedas:0,pasoMaximo:0,transiciones:0,ejemplos:[]}
  // Repetir una demora como la de R88 en La Vega y variar el intervalo
  // entre respuestas. Con un ritmo fijo se conserva el ensayo original.
  const delays=[16.7,16.7,33.3,16.7,16.7,16.7,33.3,16.7,32,16.7,45,16.7,22,
    16.7,16.7,16.7,17,16.7,85,16.7,226,33,16.7,16.7,16.7,16.7,16.7]
  if(!hz)result.saltosMayoresDeUnaUnidad=0
  const frames=Math.round(450*hz/1000)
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
    result.desfaseMaximo=Math.max(result.desfaseMaximo,Math.hypot(m.shiftX||0,m.shiftY||0))
    if(m.person.riding){
      result.sobreRuedas++
      if(window.parkedHere?.has(uid))issue('dobleVehiculo',uid)
    }
    if(old&&old.riding!==!!m.person.riding)result.transiciones++
    const solid=world.blocked(x,y),car=world.vehicleAt(x,y)
    if(solid)issue('obstaculos',solid)
    if(car)issue('vehiculos',car)
    if(old&&(x!==old.x||y!==old.y)){
      const distance=Math.hypot(x-old.x,y-old.y)
      if(m.person.riding||old.riding)result.pasoMaximo=Math.max(result.pasoMaximo,distance)
      if(distance>1){
        if(!hz)result.saltosMayoresDeUnaUnidad++
        if(!old.riding&&!m.person.riding)result.saltosPeatonales++
      }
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
    // Distinguir una espera legítima del caso de una bicicleta que
    // quedó detenida junto a una cerca mientras su ruta seguía avanzando.
    const behind=Math.hypot(m.shiftX||0,m.shiftY||0)>1
    const stuck=behind&&old&&Math.hypot(x-old.x,y-old.y)<.005?old.stuck+1:0
    if(stuck===20)issue('detenidos',world.crossing(x,y,m.baseX,m.baseY))
    const point={x,y,r,uid,stuck,riding:!!m.person.riding}
    if(!cells.has(key))cells.set(key,[])
    cells.get(key).push(point)
    prev.set(m,point)
  }

  for(const [index,tick] of ticks.entries()){
    const res=await fetch('/paso/'+tick)
    const body=res.body.pipeThrough(new DecompressionStream('gzip'))
    state=await new Response(body).json()
    if(state.tick!==tick||state.error)throw Error('Estado inválido en '+tick)
    show()
    const interval=intervals?.[index]??(450+Math.sin(tick*.73)*110+Math.cos(tick*.13)*50)
    const groups=[riders,walkers,Array.from(residents.models())]
    for(let j=0,elapsed=0;hz?j<frames:elapsed<interval;j++){
      const delay=hz?1000/hz:delays[result.cuadros%delays.length]
      const dt=Math.min(100,delay)
      trucks.frame(dt)
      passers.begin()
      cells.clear()
      for(const list of groups)for(const m of list)step(m,now,passers,dt,floor,false)
      // El último en llegar puede acordar un ajuste con un vecino ya ubicado.
      for(const list of groups)for(const m of list)check(m)
      result.cuadros++
      elapsed+=delay
      now+=delay
    }
  }
  return result
}
"""


def run(browser, data, hz, intervals=None):
    def vehicles(name, source):
        if name == "transito.js":
            # Observar la lista realmente asignada al índice de colisiones.
            marker = b"standing=physics.parking(rows)"
            assert marker in source
            return source.replace(marker, marker + b";window.parkedHere=new Set(rows.map(p=>p.uid))")
        return source

    page, errors = prepare(browser, data, PROBE, transform=vehicles)
    page.wait_for_function("!!window.recorrer")
    result = page.evaluate("args=>recorrer(args)", {"hz": hz, "ticks": list(data), "intervals": intervals})
    page.close()
    assert not errors, errors
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canal", help="Canal de Chromium instalado")
    parser.add_argument("--hz", nargs="+", type=int, default=[15, 30, 60, 120])
    parser.add_argument("--irregular", action="store_true",
                        help="Añadir una jornada con demoras de red y dibujo variables")
    args = parser.parse_args()
    if not all(10 <= hz <= 240 for hz in args.hz):
        parser.error("La frecuencia debe estar entre 10 y 240 Hz")
    data = snapshots(678, 1440, 4, viewer=True)
    with sync_playwright() as pw:
        browser = chromium(pw, args.canal)
        results = [run(browser, data, hz) for hz in args.hz]
        if args.irregular:
            results.append(run(browser, data, 0))
        browser.close()
    print(json.dumps(results, indent=2, ensure_ascii=False))
    if any(row["ejemplos"] or not row["posiciones"] for row in results):
        raise SystemExit("Revisar la trayectoria en los pasos indicados")


if __name__ == "__main__":
    main()
