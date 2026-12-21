"""Render real, recursos de GPU y pausa. Usa un corte privado de /live con granja."""
import argparse
import gzip
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from medir import PROBE, chromium, prepare


def expose(filename, source):
    if filename == "granja.js":
        return source.replace(b"return {draw,frame}", b"return {draw,frame,records,root}")
    return source


INSPECT = """
window.inspectFarm=async()=>{
  const frame=()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
  const find=type=>Array.from(yard.records.values()).find(r=>r.type===type&&r.animals.length)
  const count=type=>Array.from(yard.records.values()).reduce((n,r)=>n+(r.type===type?r.animals.length:0),0)
  const cow=find('potrero'),hen=find('patio')
  const mem=()=>[renderer.info.memory.geometries,renderer.info.memory.textures]
  const viewAt=async r=>{
    controls.target.set(r.x,r.y,0)
    camera.position.copy(controls.target).add(new T.Vector3(.41,-1,.71).setLength(300))
    camera.zoom=11
    camera.updateProjectionMatrix()
    controls.update()
    invalidate=true
    await frame()
  }
  const cows=count('potrero'),hens=count('patio')
  const trees=grid.land.trees
  for(const road of grid.land.streets)for(const t of trees){
    const gap=Math.hypot(Math.max(0,Math.abs(t.x-road.x)-road.a),Math.max(0,Math.abs(t.y-road.y)-road.b))
    if(gap<t.s*.13||gap<t.s&&t.lift-.25*t.s<road.top)throw Error('Vía obstruida en '+[t.x,t.y])
  }
  for(const p of Object.values(state.fabricas.plants)){
    if(p.x==null)continue
    for(const t of trees){
      const gap=Math.hypot(Math.max(0,Math.abs(t.x-p.x)-.69),Math.max(0,Math.abs(t.y-p.y)-.59))
      if(gap<t.s*.13)throw Error('Tronco en '+p.kind)
      if(gap<t.s&&t.lift-.25*t.s<(p.kind==='trapiche'?1.57:1.22))throw Error('Copa en '+p.kind)
      if(Math.hypot(t.x-p.workX,t.y-p.workY)<.27+.13*t.s)throw Error('Acceso ocupado en '+p.kind)
    }
  }
  const house=state.homes.find(h=>h.animals?.gallinas>1)
  const n=house.animals.gallinas
  const bad=Array.from(yard.records.values()).flatMap(r=>r.animals)
    .filter(a=>grid.physics.blocked(a.x,a.y)!==(a.bounds?'Vaca':'')).length
  const matrices=()=>yard.root.children.filter(o=>o.visible&&o.isInstancedMesh)
    .map(o=>Array.from(o.instanceMatrix.array.subarray(0,o.count*16)))
  await viewAt(cow)
  const initial=JSON.stringify(matrices())
  await new Promise(r=>setTimeout(r,190))
  const moving=initial!==JSON.stringify(matrices())
  state.paused=true
  await frame()
  const pose=JSON.stringify(matrices())
  for(let i=0;i<5;i++){invalidate=true;await frame()}
  const frozen=pose===JSON.stringify(matrices())
  state.paused=false;invalidate=true
  for(const r of yard.records.values())if(r.type==='taller')await viewAt(r)
  const plants=fields.plots.flatMap(p=>{
    if(!p.buildings||!p.field)return []
    const a=p.field.matrix
    const crossings=[]
    for(let j=0;j<a.length;j+=16){
      for(const b of p.buildings)if(Math.abs(a[j+12]-b.x)<b.halfWidth&&
        Math.abs(a[j+13]-b.y)<b.halfDepth)crossings.push(j)
    }
    return crossings
  })
  await viewAt(hen)
  await viewAt({x:house.x+.9,y:house.y+1.1})
  await frame()
  const before=mem()
  for(let i=0;i<100;i++){
    house.animals.gallinas=i%2?n:n-1
    yard.draw(state)
    await frame()
    if(count('patio')!==hens+(i%2?0:-1))throw Error('Recuento incorrecto')
  }
  return {cows,hens,bad,moving,frozen,before,after:mem(),crossings:plants.length,trees:trees.length}
}
"""


def run(browser, path):
    data = {int(path.stem): path.read_bytes()}
    world = json.loads(gzip.decompress(next(iter(data.values()))))
    assert world["lab"]["flags"]["sinMagia"] and not world["paused"]
    page, errors = prepare(browser, data, PROBE + INSPECT, transform=expose, motion="no-preference")
    try:
        page.wait_for_function("window.bench?.samples.length>3")
        row = page.evaluate("inspectFarm()")
        assert not errors, errors
        print(row)
        assert not row["bad"] and not row["crossings"]
        assert row["moving"] and row["frozen"]
        assert row["before"] == row["after"]
        for field, animal in (("cows", "vacas"), ("hens", "gallinas")):
            assert row[field] == sum(h.get("animals", {}).get(animal, 0) for h in world["homes"])
    finally:
        page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("muestra", type=Path, help="Respuesta de /live nombrada como PASO.gz")
    parser.add_argument("--webkit", action="store_true")
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.webkit.launch() if args.webkit else chromium(pw, None)
        try:
            run(browser, args.muestra)
        finally:
            browser.close()
