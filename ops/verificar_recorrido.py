"""Prueba de lectura en Chrome. Usar MATUYA_USER y MATUYA_PASS para acceso privado."""

from os import environ
from playwright.sync_api import sync_playwright


def physics_checks(page):
    return page.evaluate("""async()=>{
      const {collisionWorld}=await import('./colisiones.js')
      const {observer}=await import('./medidas.js')
      // El borde del cilindro debe quedar a un subpaso de la superficie y nunca dentro.
      function contact(center,edge){
        const free=edge-center-observer.radius
        return free>=-1e-6&&free<=.045001
      }
      const {buildFence}=await import('./estates.js')
      const {Vector2,Vector3}=await import('three')
      const {pointedPerson}=await import('./caminata.js')
      const f=collisionWorld(62),p={x:0,y:-4}
      const corners=[[-2,-2],[2,-2],[2,2],[-2,2]].map(x=>new Vector2(...x))
      const mesh=buildFence(corners)
      f.fence(0,mesh,true)
      const gate=!f.move(p,0,4,0)&&Math.abs(p.y)<.01
      p.x=1;p.y=-4
      const rail=f.move(p,0,5,0)==='Cerca P1'&&contact(p.y,-2-.055/2)
      const post=f.hit(-.4,-2,0)==='Cerca P1'
      const jump=f.move(p,0,2,observer.jump)==='Cerca P1'&&contact(p.y,-2-.055/2)
      const aboveRail=!f.move(p,0,2,.78)
      f.fence(0,mesh,false)
      const removed=!f.hit(-.4,-2,0)
      f.piece('pared',0,0,.13,4,0,3)
      p.x=-4;p.y=0
      const slide=f.move(p,10,1,0)==='pared'&&contact(p.x,-.13)&&Math.abs(p.y-1)<1e-6
      const high=f.move(p,10,0,observer.jump)==='pared'&&contact(p.x,-.13)
      f.piece('banco',3,1,1,.4,.1,.62)
      const landing=f.vertical(3,1,.73,.55)===.62
      f.piece('techo',4,5,1,1,.61,.76)
      const roof=Math.abs(f.vertical(4,5,0,observer.jump)+observer.body-.61)<1e-6
      const subject={position:new Vector3(3,4,0),userData:{uid:'R4'},scale:{x:.9,z:.6},visible:true}
      f.people([subject])
      const clearSight=!f.hit(3,4,0,null,subject)&&f.hit(3,4,0,null,{})==='R4'
      const eye=new Vector3(3,2.45,observer.eye),dir=new Vector3(0,1.55,.55*subject.scale.z-eye.z).normalize()
      const neighbor={position:new Vector3(3.4,3.5,0),scale:{x:1,z:1},visible:true}
      const aim=pointedPerson(eye,dir,[neighbor,subject])===subject&&
        pointedPerson(eye,dir,[neighbor,subject],f)===subject
      const partition=collisionWorld(62)
      partition.piece('Mostrador',3,3.2,1,.04,0,.46)
      const visibleHead=pointedPerson(eye,dir,[subject],partition)===subject
      partition.piece('Fachada',3,3.2,1,.04,0,2)
      const hidden=pointedPerson(eye,dir,[subject],partition)===null
      p.x=3;p.y=3
      const person=f.move(p,0,3,0)==='R4'&&contact(p.y,subject.position.y-.21*subject.scale.x)
      f.people([])
      const leaves=!f.move(p,0,1,0)
      f.sites([{x:10,y:10,stage:.4},{x:14,y:10}])
      const builds=f.hit(10,10,0)==='Obra'&&f.hit(14,10,0)==='Vivienda libre'
      f.sites([])
      const occupied=!f.hit(10,10,0)&&!f.hit(14,10,0)
      const {freight}=await import('./carga.js')
      const {Scene}=await import("three")
      const scene=new Scene(),fleet=freight(scene,f)
      const v={id:1,x:-6,y:6.5,angle:0,status:'En plaza'}
      fleet.update({shop:{fleet:[v]},minute:1010})
      fleet.frame(16)
      const truck=f.hit(-6,6.5,0)==='Camión 1'&&scene.children.find(o=>o.name==="Camión 1").children[2].count===8
      fleet.update({shop:{fleet:[{...v,x:-22}]},minute:1020})
      fleet.frame(16)
      const unloaded=!f.hit(-6,6.5,0)&&f.hit(-22,6.5,0)==='Camión 1'&&!scene.children.find(o=>o.name==="Camión 1").children[2].count
      fleet.update({})
      fleet.frame(16)
      const cleared=!f.hit(-22,6.5,0)&&!scene.children.some(o=>o.visible)
      fleet.update({bus:{x:7,y:6.5,back:false}})
      fleet.frame(16)
      const schoolBus=f.hit(8.4,6.5,0)==="Colectivo escolar"
      fleet.update({bus:{x:7,y:8.5,back:false}})
      fleet.frame(900)
      const busTurn=f.hit(7,8.5,0)==="Colectivo escolar"&&!f.hit(7,6.5,0)
      fleet.update({}); fleet.frame(20)
      const busGone=!f.hit(8.4,8.5,0)
      const traffic={cars:[{kind:"Mototaxi",driver:"C1",passengers:["C2"],x:6,y:6.5,start:-6,end:17},{kind:"Bus",x:11,y:6.5,start:17,end:-6}],alerts:[],parked:[{uid:"C2",kind:"Moto",x:7,y:4}]}
      fleet.update({traffic,lab:{flags:{traffic:true,mobility:true}}});fleet.frame(16)
      const taxi=f.hit(6,6.5,0)==="Mototaxi",publicBus=f.hit(11,6.5,0)==="Bus público",parked=f.hit(7,4,0)==="Moto estacionada"
      traffic.cars[0].x=8
      fleet.update({traffic,paused:true});fleet.frame(16)
      const stopped=f.hit(8,6.5,0)==="Mototaxi"&&!f.hit(6,6.5,0)
      fleet.update({});fleet.frame(16)
      const gone=!f.hit(8,6.5,0)&&!f.hit(7,4,0)&&!f.hit(11,6.5,0)
      return {aim,visibleHead,hidden,clearSight,stopped,busTurn,taxi,publicBus,parked,gone,schoolBus,busGone,truck,unloaded,cleared,gate,rail,post,jump,aboveRail,removed,slide,high,landing,roof,person,leaves,builds,occupied}
    }""")


def verify():
    url = environ.get("MATUYA_URL", "https://wps.jairoserrano.dev/").rstrip("/") + "/"
    credentials = None
    if environ.get("MATUYA_USER"):
        credentials = dict(
            username=environ["MATUYA_USER"], password=environ["MATUYA_PASS"]
        )
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome", args=["--enable-unsafe-swiftshader"]
        )
        page = browser.new_page(
            http_credentials=credentials, viewport={"width": 1440, "height": 900}
        )
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url + "generaciones.html")
        page.wait_for_selector("#portraits canvas")
        options = page.locator(".porStage button")
        options.first.click()
        page.locator(".porControls button").nth(1).click()
        page.wait_for_selector(".porStage button[aria-pressed=true]")
        page.goto(url + "campo.html?camera=walk")
        page.wait_for_selector("#people .agent")
        assert page.input_value("#cameraMode") == "walk"
        checks = physics_checks(page)
        print(checks)
        assert all(checks.values()), checks
        assert page.is_checked("#invertTravel") and page.is_checked("#invertLook")
        page.keyboard.down("w")
        page.wait_for_function("!document.querySelector('#contact').hidden")
        pos = page.locator("#worldCanvas").get_attribute("data-walk")
        print("Obstáculo", page.inner_text("#contact"), pos)
        # Radio de la fuente en territory.js y del visitante en la escala de calle.
        radius = page.evaluate("async () => (await import('./medidas.js')).observer.radius")
        gap = -float(pos.split(",")[1]) - 1.67 - radius
        assert gap >= -0.0005, pos  # data-walk conserva tres decimales.
        if "Fuente" in page.inner_text("#contact"):
            assert gap <= 0.0455, pos
        page.keyboard.up("w")
        page.keyboard.down("s")
        page.wait_for_function(
            "Number(document.querySelector('#worldCanvas').dataset.walk.split(',')[1])< -2.15"
        )
        page.keyboard.up("s")
        for key, sign in (("a", -1), ("d", 1)):
            x = float(
                page.locator("#worldCanvas").get_attribute("data-walk").split(",")[0]
            )
            page.keyboard.down(key)
            page.wait_for_function(
                "([x,sign])=>sign*(Number(document.querySelector('#worldCanvas').dataset.walk.split(',')[0])-x)>.09",
                arg=[x, sign],
            )
            page.keyboard.up(key)
        page.click("#worldCanvas", position={"x": 460, "y": 370})
        page.keyboard.press("Space")
        page.evaluate("document.exitPointerLock()")
        # Un vecino frente al edificio tiene prioridad sobre el punto de interés.
        page.evaluate("document.querySelector('#lens').open=true")
        page.uncheck("#actors")
        page.select_option("#destinations", "government")
        page.click("#farmTab")
        page.wait_for_function(
            "document.querySelector('#use').textContent.includes('Alcaldía')"
        )
        page.keyboard.press("e")
        page.wait_for_selector("#socialTab[aria-pressed=true]")
        assert page.inner_text("#siteTitle") == "Alcaldía"
        page.evaluate("document.querySelector('#lens').open=true")
        page.check("#actors")
        page.evaluate("document.querySelector('#lens').open=false")
        page.click("#characters")
        page.locator(".porStage button").first.click()
        uid = page.locator("#portraits select").input_value()
        page.locator("#portraits .porControls button").last.click()
        page.wait_for_timeout(700)
        print("Enfoque", uid, page.inner_text("#use"))
        page.select_option("#cameraMode", "plan")
        page.wait_for_selector("#timebar", state="attached")
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    verify()
