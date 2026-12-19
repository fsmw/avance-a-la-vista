'use strict';
const archivoChat='odinia.chat.v1';
let hilos=[],actual=null,espera=null;
try{hilos=JSON.parse(localStorage.getItem(archivoChat)||'[]')}catch{}
const herramientas={C01:'Costos',P02:'Dirección',R04:'Terreno',B03:'Bodega',T06:'Administración',S05:'Simulador',GRAIL:'Memoria'};
function guardarChat(){
 try{localStorage.setItem(archivoChat,JSON.stringify(hilos))}
 catch{aviso('El historial solo está disponible en esta pestaña.',true)}
}
function burbuja(turno){
 const r=turno.respuesta,o=r?.operacion;
 const pregunta=`<div class="mensajeYo">${esc(turno.pregunta)}</div>`;
 if(!r)return pregunta+`<div class="notice warn">${esc(turno.error)} <button class="repetir small">Reintentar</button></div>${actividad(turno.eventos)}`;
 return pregunta+`<article class="mensajeIA"><div class="between"><b>OdinIA · DeepSeek Flash</b>
 <small>v${r.version} · ${r.llamadas.length} llamadas · ${num(r.ms/1000,1)} s</small></div>
 <p>${esc(r.texto)}</p>
 ${o?`<div class="cuenta"><div class="between"><b>Beneficio neto proyectado</b>${tag('Cálculo coincidente')}</div>
 <strong>${money(o.deepseek)}</strong>
 <div>Extensión evitada (${money(o.extension)}) − refuerzo adicional (${money(o.refuerzo)})</div>
 <small>DeepSeek · ${money(o.deepseek)} &nbsp; / &nbsp; Motor de obra · ${money(o.motor)}</small></div>`:''}
 <div class="actions sp">${r.fuentes.map(k=>tag(esc(k+' · '+herramientas[k]))).join('')}</div>
 ${actividad(turno.eventos)}
 <details class="traza"><summary>Ver ejecución y fuentes</summary>
 ${r.pasos.map(t=>`<div class="sp"><b>Ronda ${t.ronda} · ${esc(t.solicitud.partida)}</b>
 ${Object.entries(t.datos).map(([k,v])=>`<details><summary>${esc(k+' · '+herramientas[k])}</summary>
 ${Object.entries(v).map(([a,b])=>row(esc(a.replaceAll('_',' ')),esc(b))).join('')}</details>`).join('')}</div>`).join('')}
 <details><summary>Salida estructurada de Flash</summary><p>${esc(JSON.stringify(r.salida_modelo,null,2))}</p></details>
 <details><summary>Registro del proveedor</summary>${r.llamadas.map(l=>`<p>${esc(l.modelo)} · ${esc(l.tokens)} tokens<br>${esc(l.id)}</p>`).join('')}</details>
 </details></article>`;
}
function chat(){
 const lista=hilos.filter(h=>h.ensayo===s.ronda);
 if(actual?.ensayo!==s.ronda)actual=lista[0]||null;
 const turnos=actual?.turnos||[],trabajando=espera&&espera.hilo===actual;
 const ejemplos=['¿Conviene pasar de 8 a 12 personas en P165? Calcula el beneficio neto y revisa riesgos.',
 'Consulta los cuatro gemelos y GRAIL. ¿Qué falta confirmar?', '¿Qué partidas controlan la entrega de H05?'];
 return `<div class="dialogo"><aside><button id="nuevoChat" class="primary">＋ Nueva conversación</button>
 <div class="atajosChat"><div class="over">Obra en curso</div>
 ${btn('resumen','Resumen del cierre')}${btn('controller','Investigación de H05')}${btn('gemelos','Gemelos digitales')}</div>
 <div class="over sp">Historial del ensayo</div>
 ${lista.map((h,i)=>`<button class="hilo ${h===actual?'elegido':''}" data-hilo="${i}">${esc(h.turnos[0]?.pregunta||'Consulta en curso')}</button>`).join('')||'<small>Las conversaciones se guardan en este navegador.</small>'}
 </aside><section class="conversacion">
 <div class="between cabChat"><div><h2>OdinIA · Chat de obra</h2><small>DeepSeek Flash · DEMO-01 · v${data.version}</small></div>
 <div class="actions">${turnos.length?`<button id="exportarChat" class="small">Descargar JSON</button><button class="small" id="borrarChat">Eliminar</button>`:''}</div></div>
 <div id="mensajes" role="log" aria-live="polite">
 ${!turnos.length&&!trabajando?`<div class="bienvenida"><img src="/marca.svg" alt="" width="50">
 <h1>¿Qué investigamos en la obra?</h1>
 <p>Elige una consulta o escribe la tuya. Verás las herramientas que utiliza Flash y los datos que recibe mientras investiga.</p>
 ${ejemplos.map(q=>`<button class="ejemploChat">${q}</button>`).join('')}</div>`:''}
 ${turnos.map(burbuja).join('')}
 ${trabajando?`<div class="mensajeYo">${esc(espera.pregunta)}</div><div id="actividadViva">${actividad(espera.eventos,true)||'Conectando con el controller…'}</div>`:''}
 </div>
 <form id="escribir"><textarea aria-label="Mensaje para OdinIA" placeholder="Pregunta por la obra…" rows="2" maxlength="800" required></textarea>
 <button class="primary" type="submit" ${espera?'disabled':''}>Enviar ↑</button></form>
 <small class="pieChat">Solo datos sintéticos. Flash recibe tu pregunta, hasta seis preguntas previas y datos de herramientas. Solo lectura.</small>
 </section></div>`;
}
function prepararChat(){
 const log=$('#mensajes'),form=$('#escribir'),campo=form.querySelector('textarea');
 log.scrollTop=log.scrollHeight;
 $('#nuevoChat').onclick=()=>{actual={ensayo:s.ronda,turnos:[]};render()};
 document.querySelectorAll('[data-hilo]').forEach(el=>el.onclick=()=>{
  actual=hilos.filter(h=>h.ensayo===s.ronda)[Number(el.dataset.hilo)];render();
 });
 if($('#borrarChat')){
  $('#borrarChat').disabled=espera?.hilo===actual;
  $('#borrarChat').onclick=()=>{
   if(confirm('¿Eliminar esta conversación del navegador?')){
    hilos=hilos.filter(h=>h!==actual);actual=null;guardarChat();render();
   }
  };
  $('#exportarChat').onclick=()=>{
   const a=document.createElement('a');
   a.href=URL.createObjectURL(new Blob([JSON.stringify(actual,null,2)],{type:'application/json'}));
   a.download='odinia-ensayo-'+s.ronda+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
 }
 document.querySelectorAll('.ejemploChat').forEach(el=>el.onclick=()=>{campo.value=el.textContent;campo.focus()});
 document.querySelectorAll('.repetir').forEach(el=>el.onclick=()=>{
  campo.value=el.parentElement.previousElementSibling.textContent;campo.focus();
 });
 campo.onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();form.requestSubmit()}};
 form.onsubmit=async e=>{
  e.preventDefault();
  const pregunta=campo.value.trim();
  if(!pregunta||espera)return;
  const hilo=actual||{ensayo:s.ronda,turnos:[]};
  actual=hilo;espera={hilo,pregunta,version:data.version,eventos:[]};
  hilos=[hilo,...hilos.filter(h=>h!==hilo)];
  const previas=hilo.turnos.filter(t=>t.respuesta).slice(-6).map(t=>t.pregunta);
  render();
  const turno={pregunta,eventos:espera.eventos};
  try{turno.respuesta=await recibirEventos(espera,previas)}
  catch(e){turno.error=e.message}
  hilo.turnos.push(turno);espera=null;guardarChat();
  if(tab==='chat'){
   if(actual===hilo){
    const borrador=$('#escribir textarea').value;
    render();$('#escribir textarea').value=borrador;$('#escribir textarea').focus();
   }
   else $('#escribir button').disabled=false;
  }
 };
}
function destacado(e){
 const d=e.datos;
 switch(e.codigo){
  case 'S05':return d.personas+' personas · entrega '+d.entrega;
  case 'P02':return 'Sin holgura · '+(d.criticas||'ninguna partida');
  case 'R04':return d.d0;
  case 'T06':return d.fase;
  case 'B03':return Object.values(d).find(v=>String(v).includes('faltante al corte')&&!/ · 0[.]000 /.test(v))||d.estado;
  case 'C01':return 'Utilidad '+money(d.utilidad);
  case 'GRAIL':return d.estado;
  default:return '';
 }
}
function actividad(eventos,abierta=false){
 if(!eventos?.length)return '';
 const items=eventos.map(e=>{
  const nombres={
   cierre:'Cierre v'+e.version+' · ensayo '+e.ensayo,
   consulta:'Consultando a DeepSeek Flash · ronda '+e.ronda,
   proveedor:'Flash respondió'+(e.tokens?' · '+num(e.tokens)+' tokens':''),
   plan:'Herramientas elegidas para '+e.partida+' · '+e.herramientas?.join(', '),
   herramienta:e.codigo+' · '+herramientas[e.codigo],
   verificacion:'Comprobando fuentes y cifras',
   correccion:'Respuesta descartada · se pide una corrección',
   fin:'Respuesta verificada'
  };
  const texto=esc(nombres[e.tipo]);
  const contenido=e.datos?`<details><summary>${texto} <small>${esc(destacado(e))}</small></summary>
   ${Object.entries(e.datos).map(([k,v])=>row(esc(k.replaceAll('_',' ')),esc(v))).join('')}</details>`:texto;
  return `<li><div>${contenido}</div><time>+${num(e.ms/1000,2)} s</time></li>`;
 });
 return `<details class="actividad" ${abierta?'open':''}><summary>${abierta?'Ejecución en vivo':'Cronología de la ejecución'}</summary>
 <ol>${items.join('')}</ol></details>`;
}

async function recibirEventos(solicitud,previas){
 const {pregunta,version,eventos}=solicitud;
 const res=await fetch('/api/chat/eventos',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({modo:'chat',version,pregunta,previas})});
 if(!res.ok||!res.body)throw Error('No se pudo iniciar la consulta. Revisa el servidor.');
 const lector=res.body.getReader(),decoder=new TextDecoder();
 let buffer='';
 try{
  while(true){
   const {value,done}=await lector.read();
   if(done)throw Error('La conexión terminó sin una respuesta verificada.');
   buffer+=decoder.decode(value,{stream:true});
   const filas=buffer.split('\n');
   buffer=filas.pop();
   for(const fila of filas){
    const e=JSON.parse(fila);
    if(e.tipo==='error'){
     if(e.codigo===409)await cargar();
     throw Error(e.error);
    }
    if(data.version!==version)throw Error('El cierre cambió. Vuelve a consultar.');
    if(e.tipo==='resultado'){
     if(e.version!==version||e.ensayo!==solicitud.hilo.ensayo)throw Error('La respuesta pertenece a otro cierre.');
     eventos.push({tipo:'fin',ms:e.ms});
     return e;
    }
    eventos.push(e);
    const panel=$('#actividadViva');
    if(panel&&actual===solicitud.hilo){
     const log=$('#mensajes'),seguir=log.scrollHeight-log.clientHeight-log.scrollTop<50;
     const abierto=panel.querySelector('.actividad')?.open??true;
     const abiertos=[...panel.querySelectorAll('li details')].map(d=>d.open);
     panel.innerHTML=actividad(eventos,true);
     panel.querySelector('.actividad').open=abierto;
     panel.querySelectorAll('li details').forEach((d,i)=>d.open=!!abiertos[i]);
     if(seguir)log.scrollTop=log.scrollHeight;
    }
   }
  }
 }finally{await lector.cancel().catch(()=>{})}
}
