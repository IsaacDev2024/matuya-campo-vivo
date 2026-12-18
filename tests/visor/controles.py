"""Comprueba los selectores y el espacio para caminar sin acceder al servidor."""

import argparse
from playwright.sync_api import sync_playwright
from medir import chromium, prepare, snapshots

SIZES = [(320, 568), (375, 667), (390, 844), (568, 320), (811, 1024),
         (966, 660), (1024, 768), (1440, 900)]

CHECK = """
async () => {
  await new Promise(requestAnimationFrame)
  const problems=[]
  const rect=id=>document.getElementById(id).getBoundingClientRect()
  for(const [left,right] of [['cameraMode','follow'],['destinations','map']]){
    if(rect(right).width && rect(right).left-rect(left).right<8)problems.push(left+' / '+right)
  }
  for(const el of document.querySelectorAll('select:not([multiple]):not([size])')){
    const css=getComputedStyle(el)
    const space=parseFloat(css.getPropertyValue('--arrow-inset'))
    const width=parseFloat(css.getPropertyValue('--arrow-width'))
    if(!(space>=8 && parseFloat(css.paddingRight)>=space+width+8)
      ||css.appearance!=='none'||css.backgroundImage==='none'||css.backgroundRepeat!=='no-repeat')
      problems.push('Flecha '+el.id)
  }
  const panel=rect('footActions'),jump=rect('jump'),use=rect('use')
  if(Math.max(use.left-jump.right,use.top-jump.bottom)<8)problems.push('Separación')
  if(Math.min(jump.top-panel.top,jump.left-panel.left,panel.right-use.right,panel.bottom-use.bottom)<8)
    problems.push('Margen')
  const keys=document.querySelector('#footActions small').getBoundingClientRect()
  if(keys.height && keys.top-use.bottom<8)problems.push('Atajos')
  for(const id of ['mini','pad','scale','stick']){
    const box=rect(id)
    if(box.width && box.right>panel.left && box.left<panel.right &&
       box.top<panel.bottom && box.bottom>panel.top)problems.push(id)
  }
  return problems
}
"""


def verify(browser, data, touch):
    probe = """
    clearTimeout(timer)
    window.pauseTest = value=>{ state.paused=value;invalidate=true }
    """
    page, errors = prepare(browser, data, probe, touch=touch)
    page.wait_for_selector("#people .agent", state="attached")
    assert page.locator("#cameraMode option").count() == 3
    page.select_option("#cameraMode", "walk")
    page.wait_for_selector("#footActions")
    for pad in [False, True]:
        page.eval_on_selector("#showPad", "(e,on)=>{if(e.checked!==on)e.click()}", pad)
        assert page.is_visible("#pad") == pad
        for width, height in SIZES:
            page.set_viewport_size({"width": width, "height": height})
            problems = page.evaluate(CHECK)
            assert not problems, (touch, pad, width, height, problems)
    # El panel de rendimiento no depende de que el servidor tenga monitor.
    page.set_viewport_size({"width": 375 if touch else 1440, "height": 752})
    page.evaluate("pauseTest(false)")
    page.click("#resourceButton")
    page.wait_for_function("document.getElementById('visorFPS').textContent.includes('FPS')")
    assert page.eval_on_selector("#resources", "e=>e.scrollWidth<=e.clientWidth")
    page.evaluate("pauseTest(true)")
    page.wait_for_function("document.getElementById('visorFPS').textContent==='En reposo'")
    page.click("#resources button")
    page.emulate_media(forced_colors="active")
    if page.evaluate("matchMedia('(forced-colors:active)').matches"):
        assert page.eval_on_selector("#cameraMode", "e=>getComputedStyle(e).appearance!=='none'")
    page.close()
    assert not errors, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--webkit", action="store_true", help="Usar WebKit en lugar de Chromium")
    args = parser.parse_args()
    data = snapshots(381, 80, 80)
    with sync_playwright() as pw:
        browser = pw.webkit.launch() if args.webkit else chromium(pw, None)
        for touch in [False, True]:
            verify(browser, data, touch)
        browser.close()
    print(f"{len(SIZES) * 4} combinaciones verificadas")
