"""Comprueba en el navegador una alerta clásica, la atención y el regreso a casa."""

import argparse
import gzip
import json

from playwright.sync_api import sync_playwright

from medir import chromium, prepare, snapshots

PROBE = """
clearTimeout(timer)
window.emergencyTest={
  focus(){locate(state.farmers[0])},
  async next(t){
    const res=await fetch('/paso/'+t)
    state=await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).json()
    show()
    invalidate=true
  },
  check(){
    const [patient,medic]=state.farmers.map(f=>agents.get(f.id))
    const vehicles=scene.children.filter(o=>o.name==='Ambulancia'&&o.visible)
    if(vehicles.length){
      const size=new T.Box3().setFromObject(vehicles[0]).getSize(new T.Vector3())
      if(size.x>1.201||size.y>.641||size.z>.821)throw Error('Chasis fuera de la huella')
    }
    const p=patient.root.position,m=medic.root.position
    const direction=Math.atan2(p.x-m.x,m.y-p.y)
    return {
      facing:Math.cos(direction-medic.root.rotation.z),
      parts:vehicles[0]?.children.length,
      flag:state.farmers[0].indoors,visible:patient.root.visible,
      resting:patient.resting,medic:medic.root.visible,vehicles:vehicles.length,
      gap:patient.root.position.distanceTo(medic.root.position)
    }
  }
}
"""


def packets():
    # Tres cortes de presentación sobre un pueblo de prueba, sin escribir en el motor.
    w = json.loads(gzip.decompress(snapshots(381, 1, 1)[1]))
    a, b = w["farmers"][:2]
    w["paused"] = True
    w["lab"]["flags"].update(traffic=True, auxilio=False)
    road = [[-6.5, -6.5], [-6, -6.5], [-5.5, -6.5]]
    trip = dict(phase="parked", route=road, index=2)
    alert = dict(uid=a["uid"], medic=b["uid"], x=-4, y=-7.5, since=1, care=0, ambulance=trip)
    w["traffic"] = dict(cars=[], alerts=[alert], parked=[])
    a.update(x=-4, y=-7.5, action="Esperando auxilio", indoors=True, riding=None)
    b.update(x=-5.5, y=-6.5, action="Ambulancia en camino", indoors=False, riding=None)
    data = {}

    def save(t):
        w.update(tick=t, minute=720+t)
        data[t] = gzip.compress(json.dumps(w).encode())

    save(2)
    b.update(x=-4, y=-7.5, action="Atendiendo accidente")
    alert["care"] = 1
    save(6)
    w["traffic"]["alerts"] = []
    a.update(x=-3.5, y=-7.5, action="Volviendo a casa", indoors=False)
    b.update(x=-5, y=-7, action="Caminando")
    save(11)
    return data, a["uid"]


def check(browser, data, uid):
    page, errors = prepare(browser, data, PROBE)
    try:
        page.wait_for_function("!!window.emergencyTest")
        page.select_option("#cameraMode", "walk")
        page.evaluate("emergencyTest.focus()")
        page.wait_for_function("uid=>document.querySelector('#use').textContent.endsWith('Ver '+uid)", arg=uid)
        result = page.evaluate("emergencyTest.check()")
        assert result["visible"] and result["flag"] and result["resting"], result
        assert not result["medic"] and result["vehicles"] == 1, result
        page.keyboard.press("e")
        page.wait_for_function("document.getElementById('portraitDialog').open")
        assert uid in page.locator("#portraitDialog").inner_text()
        page.locator("#closePortrait").click()
        page.select_option("#cameraMode", "plan")
        for tick in (6, 11):
            page.evaluate("t=>emergencyTest.next(t)", tick)
            page.evaluate("()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))")
            result = page.evaluate("emergencyTest.check()")
            assert result["visible"] and result["medic"] and result["gap"] > .32, result
            assert result["resting"] == result["flag"] == (tick == 6), result
            assert result["vehicles"] == int(tick == 6), result
            if tick == 6:
                assert result["facing"] > .999 and result["parts"] == 2, result
        assert not errors, errors
    finally:
        page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--webkit", action="store_true")
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.webkit.launch() if args.webkit else chromium(pw, None)
        check(browser, *packets())
        browser.close()
    print("Espera visible, ficha con E, atención y salida verificadas")
