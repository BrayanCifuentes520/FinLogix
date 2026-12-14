const el=s=>document.querySelector(s), f=el('form'), list=el('#list'), out=el('#out');
let timer;
function reset(){clearTimeout(timer);list.replaceChildren();out.hidden=true;f.hidden=false;f.reset()}
out.onclick=reset;
fetch('/health').then(r=>r.json()).then(d=>el('#status').textContent='API disponible · '+d.node).catch(()=>el('#status').textContent='API sin respuesta');
f.onsubmit=async e=>{
 e.preventDefault(); el('#msg').textContent='Consultando…'; f.querySelector('button').disabled=true;
 try{
 const r=await fetch('/api/v1/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(f)))});
 if(!r.ok)throw Error(r.status===401?'Revisa el usuario y la contraseña.':'No se pudo iniciar sesión.');
 const {token,expires_in}=await r.json();
 const res=await fetch('/api/v1/liquidaciones',{headers:{Authorization:'Bearer '+token}});
 if(!res.ok)throw Error('Consulta rechazada.');
 reset();
 for(const item of await res.json()){
 const a=document.createElement('article');
 a.textContent=[item.guia,item.ruta,'$'+item.clp.toLocaleString('es-CL'),item.estado].join(' · ');list.append(a)}
 f.hidden=true;out.hidden=false;timer=setTimeout(reset,expires_in*1000);el('#msg').textContent='';
 }catch(err){el('#msg').textContent=err.message}
 finally{f.elements.password.value='';f.querySelector('button').disabled=false}
}
