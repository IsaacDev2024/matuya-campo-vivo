"""Comprobación de desplazamiento y zoom en Chrome con eventos simulados."""
import os
from playwright.sync_api import sync_playwright
url=os.environ.get('MATUYA_URL','https://wps.jairoserrano.dev/').rstrip('/')+'/'
credentials=None
if os.environ.get('MATUYA_USER'):
 credentials=dict(username=os.environ['MATUYA_USER'],password=os.environ['MATUYA_PASS'])
with sync_playwright() as pw:
 b=pw.chromium.launch(channel="chrome",args=["--enable-unsafe-swiftshader"])
 p=b.new_page(viewport={"width":1024,"height":768},has_touch=False,is_mobile=False,http_credentials=credentials)
 errors=[]
 p.on('pageerror',lambda err:errors.append(str(err)))
 p.goto(url+"campo.html")
 p.wait_for_selector('#people .agent')
 p.click('#expand')
 p.wait_for_timeout(900)
 def pin():
  return [[float(x) for x in pair.split(',')] for pair in p.get_attribute('#viewport','points').split()]
 box=p.locator("#worldCanvas").bounding_box()
 def ground(points,x,y):
  a,b,_,d=points
  return [a[i]+(b[i]-a[i])*(x-box["x"])/box["width"]+(d[i]-a[i])*(y-box["y"])/box["height"] for i in range(2)]
 from math import dist
 base=pin()
 print('start',pin())
 if p.evaluate('/Mac/.test(navigator.platform)'):
  assert p.input_value('#mapInput')=='trackpad'
 else:
  p.select_option('#mapInput','trackpad',force=True)
 p.mouse.move(352,412);p.mouse.down();p.mouse.move(402,450,steps=3);p.mouse.up();p.wait_for_timeout(450)
 mouse=pin()
 print('drag',dist(ground(base,352,412),ground(mouse,402,450)))
 assert dist(ground(base,352,412),ground(mouse,402,450))<.01
 p.mouse.wheel(45,-40);p.wait_for_timeout(500)
 pan=pin()
 print('pan',dist(ground(mouse,402,450),ground(pan,357,490)))
 assert dist(ground(mouse,402,450),ground(pan,357,490))<.01
 assert abs(dist(*pan[:2])-dist(*mouse[:2]))<.01
 p.select_option('#mapInput','reverse',force=True)
 p.mouse.wheel(45,-40);p.wait_for_timeout(500)
 assert dist(mouse[0],pin()[0])<.01
 def shortcut(key,delta):
  p.keyboard.down(key)
  p.mouse.wheel(0,delta)
  p.keyboard.up(key)
  p.wait_for_timeout(180)

 for key in ('Control','Meta'):
  shortcut(key,-35)
  error=dist(ground(mouse,402,450),ground(pin(),402,450))
  print('zoom',key,dist(*mouse[:2])/dist(*pin()[:2]),error)
  assert dist(*mouse[:2])>dist(*pin()[:2])
  assert error<.01
  shortcut(key,35)
  assert dist(mouse[0],pin()[0])<.01

 # Arrastre hacia arriba con ⌘ y regreso al mismo punto. La tecla se
 # puede soltar antes del botón. No se debe activar la selección.
 title=p.inner_text('#title')
 p.keyboard.down('Meta')
 p.mouse.down();p.mouse.move(425,348,steps=5);p.wait_for_timeout(180)
 assert dist(*mouse[:2])>dist(*pin()[:2])
 assert dist(ground(mouse,402,450),ground(pin(),402,450))<.01
 p.keyboard.up('Meta')
 p.mouse.move(402,450,steps=5);p.mouse.up();p.wait_for_timeout(180)
 assert dist(mouse[0],pin()[0])<.01
 assert p.inner_text('#title')==title
 assert not p.locator('dialog[open]').count()
 assert not errors,errors
 b.close()
