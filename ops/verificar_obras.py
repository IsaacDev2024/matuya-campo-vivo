"""Prueba aislada de las fases de obra y liberación de andamios en Chrome."""

from playwright.sync_api import sync_playwright


def verify():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page()

        def serve(route):
            name = route.request.url.rsplit("/", 1)[-1]
            if name == "index":
                route.fulfill(
                    content_type="text/html",
                    body='<script type="importmap">{"imports":{"three":"./three.js"}}</script>',
                )
            elif name == "three.js":
                route.fulfill(path="web/vendor/three.js")
            elif name == "obras.js":
                route.fulfill(path="web/obras.js")
            else:
                route.abort()

        page.route("**/*", serve)
        page.goto("https://prueba.invalid/index")
        result = page.evaluate("""async()=>{
         const {Scene}=await import("three")
         const {publicWorks}=await import("./obras.js")
         const scene=new Scene(),draw=publicWorks(scene)
         const w={lab:{flags:{infrastructure:true},shifts:[]},day:1,minute:510,
                  village:{tasks:{},vacant:[]},homes:Array.from({length:141},(_,i)=>({id:i+1,x:i,y:5,buildPlan:{minutes:1,target:90}}))}
         function count(){draw(w);if(scene.children.length!==1)throw Error("Malla duplicada")
           const m=scene.children[0];if(m.count>m.instanceMatrix.count)throw Error("Capacidad")
           return m.count}
         const start=count()
         w.homes[0].buildPlan.minutes=89
         const progress=count()
         for(const h of w.homes)delete h.buildPlan
         w.lab.shifts=[{site:3,day:1,minutes:30}]
         const repair=count()
         w.lab.shifts[0].minutes=90
         const empty=count()
         for(const [i,good] of ['eggs','milk','oil'].entries())w.homes[i].store={id:i+1,good}
         const shops=count()
         delete w.homes[1].store
         return [start,progress,repair,empty,shops,count()]
        }""")
        assert result == [846, 850, 6, 0, 75, 50], result
        print(result)
        browser.close()


if __name__ == "__main__":
    verify()
