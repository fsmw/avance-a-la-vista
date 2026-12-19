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
 if(!r)return pregunta+`<div class="notice warn">${esc(turno.error)} <button class="repetir small">Reintentar</button></div>`;
 return pregunta+`<article class="mensajeIA"><div class="between"><b>OdinIA · DeepSeek Flash</b>
 <small>v${r.version} · ${r.llamadas.length} llamadas · ${num(r.ms/1000,1)} s</small></div>
 <p>${esc(r.texto)}</p>
 ${o?`<div class="cuenta"><div class="between"><b>Beneficio neto proyectado</b>${tag('Cálculo coincidente')}</div>
 <strong>${money(o.deepseek)}</strong>
 <div>Extensión evitada (${money(o.extension)}) − refuerzo adicional (${money(o.refuerzo)})</div>
 <small>DeepSeek · ${money(o.deepseek)} &nbsp; / &nbsp; Motor de obra · ${money(o.motor)}</small></div>`:''}
 <div class="actions sp">${r.fuentes.map(k=>tag(esc(k+' · '+herramientas[k]))).join('')}</div>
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
 <div class="over sp">Historial del ensayo</div>
 ${lista.map((h,i)=>`<button class="hilo ${h===actual?'elegido':''}" data-hilo="${i}">${esc(h.turnos[0]?.pregunta||'Consulta en curso')}</button>`).join('')||'<small>Las conversaciones se guardan en este navegador.</small>'}
 </aside><section class="conversacion">
 <div class="between cabChat"><div><h2>OdinIA · Chat de obra</h2><small>DeepSeek Flash · DEMO-01 · v${data.version}</small></div>
 <div class="actions">${turnos.length?`<button id="exportarChat" class="small">Descargar JSON</button><button class="small" id="borrarChat">Eliminar</button>`:''}</div></div>
 <div id="mensajes" role="log" aria-live="polite">
 ${!turnos.length&&!trabajando?`<div class="bienvenida"><img src="/marca.svg" alt="" width="50">
 <h1>¿Qué investigamos en la obra?</h1>
 <p>Pide una comparación, consulta a los gemelos o revisa una decisión. Podrás inspeccionar las fuentes de cada respuesta.</p>
 ${ejemplos.map(q=>`<button class="ejemploChat">${q}</button>`).join('')}</div>`:''}
 ${turnos.map(burbuja).join('')}
 ${trabajando?`<div class="mensajeYo">${esc(espera.pregunta)}</div><div class="pensando">Consultando a Flash y verificando los resultados…</div>`:''}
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
  actual=hilo;espera={hilo,pregunta};
  hilos=[hilo,...hilos.filter(h=>h!==hilo)];
  const previas=hilo.turnos.filter(t=>t.respuesta).slice(-6).map(t=>t.pregunta);
  render();
  const turno={pregunta};
  try{turno.respuesta=await api('controller',{modo:'chat',pregunta,previas})}
  catch(e){turno.error=e.message}
  hilo.turnos.push(turno);espera=null;guardarChat();
  if(tab==='chat'){render();$('#escribir textarea').focus()}
 };
}
