"""Prueba de solo lectura en Chrome con emulación táctil de tableta."""
import os
from playwright.sync_api import sync_playwright
url=os.environ.get('MATUYA_URL','https://wps.jairoserrano.dev/').rstrip('/')+'/'
credentials=None
if os.environ.get('MATUYA_USER'):
 credentials=dict(username=os.environ['MATUYA_USER'],password=os.environ['MATUYA_PASS'])
with sync_playwright() as pw:
 b=pw.chromium.launch(channel="chrome",args=["--enable-unsafe-swiftshader"])
 p=b.new_page(viewport={"width":1024,"height":768},has_touch=True,is_mobile=True,http_credentials=credentials)
 errors=[]
 p.on('pageerror',lambda err:errors.append(str(err)))
 p.goto(url+"campo.html")
 p.wait_for_selector('#people .agent')
 p.click('#expand')
 p.wait_for_timeout(900)
 c=p.context.new_cdp_session(p)
 def touch(kind,*pts):
  c.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=[dict(x=x,y=y,id=i+1) for i,(x,y) in enumerate(pts)]))
  p.wait_for_timeout(150)
 def pos():
  return [float(v) for v in p.get_attribute('#worldCanvas','data-walk').split(',')]
 canvas=p.locator('#worldCanvas').bounding_box()
 print(canvas,p.evaluate('matchMedia("(any-pointer:coarse)").matches'))
 def pin():
  return [[float(x) for x in pair.split(',')] for pair in p.get_attribute('#viewport','points').split()]
 def ground(points,x,y):
  a,b,_,d=points
  u=(x-canvas["x"])/canvas["width"]
  v=(y-canvas["y"])/canvas["height"]
  return [a[i]+(b[i]-a[i])*u+(d[i]-a[i])*v for i in range(2)]
 from math import dist
 base=pin()
 print('start',pin())
 touch('Start',(395,325));touch('Move',(475,365));touch('End')
 mid=pin();print('drag error',dist(ground(base,395,325),ground(mid,475,365)))
 touch('Start',(280,350),(640,350));touch('Move',(100,350),(820,350));touch('End')
 end=pin();print('zoom ratio',dist(*mid[:2])/dist(*end[:2]),'offset',dist(ground(mid,460,350),ground(end,460,350)))
 p.select_option('#cameraMode','walk')
 p.wait_for_timeout(600)
 box=p.locator('#stick').bounding_box()
 print(box,errors)
 assert dist(ground(base,395,325),ground(mid,475,365))<.01
 assert abs(dist(*mid[:2])/dist(*end[:2])-2)<.01
 assert dist(ground(mid,460,350),ground(end,460,350))<.01
 x=box['x']+box['width']/2;y=box['y']+box['height']/2
 before=pos()
 touch('Start',(x,y));touch('Move',(x,y-45))
 p.wait_for_timeout(420)
 after=pos()
 print(before,after)
 touch('Start',(x,y-45),(650,345));touch('Move',(x,y-45),(855,350))
 p.wait_for_timeout(450)
 touch('End')
 print('turn',pos(),errors)
 stop=pos()
 p.wait_for_timeout(450)
 assert stop==pos() and before!=after and not errors
 b.close()
