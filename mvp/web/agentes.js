'use strict';
let expediente;
async function abrirAgentes(o,codigo=o.partidas[0].codigo){
 const v=await api('/agentes',{accion:'ver',id:o.id,revision:o.revision,partida:codigo});
 expediente={o,v};
 mostrarAgentes();
}
function turnoAgente(t,roles){
 return `<article class="turnoAgente stack"><div class="burbuja">${esc(t.pregunta)}</div>
 <div><div class="over">Controller · ${esc(t.proveedor)} · v${t.revision} · memoria #${t.cursor}</div>
 <p>${esc(t.conclusion)}</p>
 <details><summary>Indicadores consultados</summary>
 ${t.pasos.map(x=>`<p><b>${esc(roles[x.rol])}</b> · ${esc(x.dato)}</p>`).join('')}
 </details>
 <p><b>Próxima comprobación</b> · ${esc(t.siguiente)}</p></div>
 <details><summary>Ejecución · ${t.plan.length} fuentes · ${t.llamadas.length} llamadas externas</summary>
 <p>Plan inicial · ${t.plan.filter(r=>!t.complementos.includes(r)).map(r=>esc(roles[r])).join(' → ')}</p>
 ${t.complementos.length?`<p>Fuentes añadidas por el Controller · ${t.complementos.map(r=>esc(roles[r])).join(' y ')}</p>`:''}
 ${t.llamadas.map((x,i)=>`<small>${i?'Priorización':'Planificación'} · ${esc(x.modelo)} · ${esc(x.tokens)} tokens · ${esc(x.id)}</small>`).join('')}</details></article>`;
}
function registroAgente(r){
 let desc='';
 if(r.tipo==='acta'){
  desc=`<b>${esc(r.nombre)} · ${r.datos.corte}</b><p>${r.datos.hechos.length} datos comparables · ${r.datos.diferencias.length} diferencias</p>
  <details><summary>Ver citas originales</summary>${Object.entries(r.fragmentos).map(([k,f])=>`<p><b>${esc(k)} · ${esc(f.origen)}</b> ${esc(f.texto)}</p>`).join('')}</details>`;
 }else if(r.tipo==='promesa'){
  desc=`<b>${esc(r.responsable)} · meta ${r.datos.meta}</b><p>${esc(r.evidencia)}</p>`;
 }else if(r.tipo==='resultado'){
  desc=`<b>Promesa #${r.datos.promesa} · ${r.datos.estado} · ${r.datos.fecha}</b><p>${esc(r.evidencia)}</p>`;
 }else desc=`Programa · ${r.datos.partidas} partidas · Entrega ${r.datos.entrega||'pendiente'}`;
 return `<div class="ledger"><small>#${r.id} · v${r.revision} · ${esc(r.autor)} · ${r.verificada?'GRAIL verificada':'Local · pendiente'}</small>${desc}</div>`;
}
function documentosAgente(v){
 return `<details class="card"><summary>Registrar documento</summary><form data-agente="acta" class="stack sp">
 <small>El acta completa será visible para los usuarios de esta obra. Se extraen líneas explícitas de la partida seleccionada, por ejemplo «${esc(v.partida)}. Terreno confirma 8 personas.» y «${esc(v.partida)}. Despacho pendiente.»</small>
 ${campo('corte','Fecha del acta','','date')}
 <label>TXT, DOCX o PDF · hasta 2 MB<input name="archivo" type="file" required accept=".txt,.docx,.pdf"></label>
 <button class="primary">Archivar y contrastar</button></form></details>`;
}
function promesaAgente(v){
 const p=v.abierta;
 return `<details class="card"><summary>${p?'Verificar promesa #'+p.id:'Registrar promesa de término'}</summary>
 <form data-agente="${p?'resultado':'promesa'}" class="stack sp">
 ${p?`<p>${esc(p.responsable)} · Meta ${p.datos.meta}</p>
 <label>Resultado<select name="estado"><option value="cumplida">Cumplida</option><option value="incumplida">Incumplida</option></select></label>
 ${campo('fecha','Fecha de verificación','','date')}`:`
 ${campo('responsable','Responsable')}${campo('meta','Fecha comprometida','','date')}`}
 ${campo('evidencia','Respaldo','','text','required minlength="3" maxlength="300"')}
 <button class="primary">${p?'Registrar resultado':'Guardar compromiso'}</button></form></details>`;
}
function mostrarAgentes(){
 const {o,v}=expediente,solo=o.archivada||datos.yo.rol==='lector';
 const p=o.partidas.find(x=>x.codigo===v.partida);
 pantalla(`<div class="between title"><div><div class="over">Obra ${o.id} · v${o.revision} · ${esc(o.nombre)}</div>
 <h1>Controller de obra</h1></div><div class="line">${boton('obra:'+o.id,'Ficha de obra')}${boton('obras','Mis obras')}</div></div>
 <section class="card between alcance"><label>Partida activa<select id="frente">${o.partidas.map(x=>`<option value="${esc(x.codigo)}" ${p.codigo===x.codigo?'selected':''}>${esc(x.codigo+' · '+x.actividad)}</option>`).join('')}</select></label>
 <div><small>Avance</small><b>${p.avance} / ${p.cantidad} ${esc(p.unidad)}</b></div>
 <div><small>Fin programado</small><b>${p.fin}</b></div>
 <div><small>Memoria del frente</small><span class="tag ${v.pendientes?'warn':''}">${v.pendientes?'GRAIL · '+v.pendientes+' pendientes':'GRAIL · Verificada'}</span></div>
 <button type="button" id="sincronizar" class="small">Actualizar</button></section>
 <div class="split sp agentes"><div class="stack">
 <section class="card stack"><div class="between"><h2>Investigación automática</h2><span class="tag ${v.alertas.length?'warn':''}">${v.alertas.length} alertas</span></div>
 ${v.alertas.map(a=>`<div class="notice warn"><b>${esc(v.roles[a.rol])}</b><p>${esc(a.detalle)}</p><p>${esc(a.paso)}</p></div>`).join('')||'<p>Sin alertas con la evidencia disponible.</p>'}
 ${v.abierta?`<p>Compromiso de ${esc(v.abierta.responsable)} para ${v.abierta.datos.meta}</p>`:''}</section>
 <section class="card stack"><h2>Chat de la partida</h2><small>Historial privado · últimos 20 turnos de esta partida</small>
 <div id="turnos">${v.chat.map(t=>turnoAgente(t,v.roles)).join('')||'<p class="muted">Consulta el plazo, el avance, los costos o los respaldos de suministro.</p>'}</div>
 ${solo?'<small>Solo lectura</small>':`<form class="stack" data-agente="chat">
 <label>Pregunta al Controller<textarea name="pregunta" rows="2" minlength="2" maxlength="500" required placeholder="¿Qué pone en riesgo el término de esta partida?"></textarea></label>
 <div class="between"><label>Planificador<select name="proveedor"><option value="reglas">Reglas locales</option>${v.proveedores.map(x=>`<option value="${esc(x.id)}">${esc(x.modelo)}</option>`).join('')}</select></label>
 <button class="primary">Investigar</button></div>
 <div id="autorizar" hidden><label><input name="consentimiento" type="checkbox"> Autorizo enviar mi pregunta y los indicadores seleccionados a este proveedor en dos llamadas. Evitaré incluir información privada.</label></div>
 </form>`}</section></div>
 <aside class="stack"><section class="card stack"><h2>Gemelos digitales</h2>
 ${Object.entries(v.gemelos).map(([k,d])=>`<div><b>${esc(v.roles[k])}</b><p>${esc(d)}</p></div>`).join('')}</section>
 ${solo?'':documentosAgente(v)+promesaAgente(v)}
 <section class="card"><h2>Evidencia compartida</h2>${v.registros.map(registroAgente).join('')}</section></aside></div>`);
 const selector=$('#frente');
 selector.onchange=()=>ejecutar(async()=>{
  const elegido=selector.value;selector.value=p.codigo;
  await abrirAgentes(o,elegido);
 });
 $('#sincronizar').onclick=()=>ejecutar(()=>abrirAgentes(o,p.codigo));
 const proveedor=$('[name=proveedor]');
 if(proveedor)proveedor.onchange=()=>{
  $('#autorizar').hidden=proveedor.value==='reglas';
  const check=$('[name=consentimiento]');check.checked=false;check.required=!$('#autorizar').hidden;
 };
 $('#turnos').scrollTop=$('#turnos').scrollHeight;
}
async function enviarAgente(form){
 const {o,v}=expediente,boton=form.querySelector('button'),texto=boton.textContent;
 const b=Object.fromEntries(new FormData(form));
 const accion=form.dataset.agente;
 if(accion==='acta'){
  if(b.archivo.size>2000000)throw Error('El documento supera 2 MB.');
  const archivo=b.archivo,lector=new FileReader();
  const url=await new Promise((ok,error)=>{
   lector.onload=()=>ok(lector.result);lector.onerror=()=>error(Error('No se pudo leer el archivo.'));
   lector.readAsDataURL(archivo);
  });
  b.archivo={nombre:archivo.name,base64:url.split(',')[1]};
 }
 b.consentimiento=b.consentimiento==='on';
 if(accion==='resultado')b.promesa=v.abierta.id;
 boton.disabled=$('#frente').disabled=true;
 boton.textContent=accion==='chat'?'Consultando fuentes…':'Registrando…';
 try{
  expediente.v=await api('/agentes',{...b,accion,id:o.id,revision:o.revision,cursor:v.cursor,partida:v.partida});
  mostrarAgentes();
  if(accion==='chat')$('#turnos').scrollIntoView({block:'center'});
 }finally{
  boton.disabled=$('#frente').disabled=false;boton.textContent=texto;
 }
}
