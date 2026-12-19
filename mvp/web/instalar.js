'use strict';
const $=q=>document.querySelector(q);
const campo=$('#paquete'),boton=$('#instalar'),resultado=$('#resultado');
async function iniciar(){
 let pendiente=false;
 editarFicha($('#ficha'),await fichaAPI(),()=>{pendiente=false});
 $('#ficha').oninput=()=>{pendiente=true};
 const estado=await (await fetch('/api/instalacion')).json();
 if(estado.lista){location.replace('/#obra');return}
 $('#faltan').textContent='Archivos pendientes · '+estado.faltantes.length;
 for(const ruta of estado.faltantes){
  const item=document.createElement('li');item.textContent=ruta;$('#archivos').append(item);
 }
 campo.onchange=()=>{
  const f=campo.files[0];
  $('#archivo').textContent=f?.name||'Paquete original · máximo 4 MB';
  boton.disabled=!f||f.size>4000000;
  resultado.textContent=f&&boton.disabled?'El paquete supera los 4 MB.':'';
 };
 boton.onclick=async()=>{
  if(pendiente){resultado.textContent='Guarda los cambios de la ficha antes de continuar.';return}
  boton.disabled=campo.disabled=true;
  resultado.textContent='Validando tablas y ejemplos…';
  try{
   const lector=new FileReader();
   const url=await new Promise((ok,error)=>{
    lector.onload=()=>ok(lector.result);lector.onerror=()=>error(Error('No se pudo leer el archivo.'));
    lector.readAsDataURL(campo.files[0]);
   });
   const r=await fetch('/api/instalacion',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({paquete:url.split(',')[1]})});
   const x=await r.json();
   if(!r.ok)throw Error(x.error);
   location.hash='obra';location.reload();
  }catch(e){resultado.textContent=e.message;boton.disabled=campo.disabled=false}
 };
}
iniciar().catch(e=>{resultado.textContent=e.message});
