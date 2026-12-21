// Sesión: muestra quién está conectado, permite salir y lleva a la entrada si la sesión vence.
(()=>{
  const go=()=>{location.href='login.html?next='+encodeURIComponent(location.pathname+location.search)}
  const native=window.fetch.bind(window)
  window.fetch=async(...args)=>{
    const r=await native(...args)
    if(r.status===401&&!String(args[0]).includes('login'))go()
    return r
  }
  window.matuyaSesion=native('sesion',{headers:{Accept:'application/json'}}).then(r=>r.ok?r.json():null).catch(()=>null)
  window.matuyaSesion.then(s=>{
    if(!s)return
    document.documentElement.dataset.rol=s.rol
    const slot=document.getElementById('sesionSlot')
    const box=slot||document.createElement('div')
    if(!slot){
      box.id='sesionBox'
      box.style.cssText='position:fixed;right:10px;top:10px;z-index:9999;font:12px/1.4 system-ui;background:rgba(23,40,33,.9);color:#eef5e6;border-radius:8px;padding:4px 10px;display:flex;gap:9px;align-items:center'
    }
    const link=(text,href)=>{const a=document.createElement('a');a.textContent=text;a.href=href;a.style.color='#cfe8a8';return a}
    const who=document.createElement('span');who.textContent=`${s.usuario} · ${s.rol}`
    box.replaceChildren(who)
    box.append(link('Parámetros','parametros.html'))
    if(s.rol==='admin')box.append(link('Administrar','admin.html'))
    box.append(link('Mi cuenta','cuenta.html'))
    const out=link('Salir','#')
    out.onclick=e=>{e.preventDefault();native('logout',{method:'POST',headers:{'X-Campo':'1'}}).finally(()=>location.href='login.html')}
    box.append(out)
    if(!slot)document.body.append(box)
  })
})()
