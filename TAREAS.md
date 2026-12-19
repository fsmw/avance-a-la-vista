# Tareas de Vicente e Ignacio (rama `vicente-ignacio`)

Cada uno marca su tarea al avanzar (`[ ]` → `[x]`) y anota en "Evidencia" el archivo o commit.
Los repos de referencia de cada tarea se ven con `python3 referencias/catalogo.py listar --tarea T-V1`.

## Vicente: agente y herramientas (Arquitectura de agentes DEMO-01, herramienta 05 + integración)

| ID | Tarea | Estado | Evidencia |
|---|---|---|---|
| T-V1 | Simulador de recuperación P165 (esperar vs reforzar hasta el hito H05) | [x] fechas y atrasos; falta `ofertas_refuerzo.csv` | `agente/simulador.py`, 13 pruebas |
| T-V2 | Leer `soporte/` de Fernando cuando esté (ruta, ofertas, tarifas) y verificar contra resultados reservados al final | [ ] | |
| T-V3 | Director de Obra Digital: el LLM llama a las herramientas 01–06, ordena por plata en juego y redacta la acción con fuentes | [ ] | |
| T-V4 | Crítico: verificar que cada cifra del texto exista en los datos antes de mostrarla (patrón Keystone) | [ ] | |
| T-V5 | Conectar GRAIL (antecedentes de la partida) | [ ] | |
| T-V6 | Canal WhatsApp de ODINA (Meta Cloud API): preguntas por rol, evidencia, avisos, consulta de estado | [x] código y pruebas; falta app en Meta, .env y túnel | `whatsapp/odina_whatsapp.py`, `tests/test_whatsapp.py` |

## Ignacio: panel del jefe de obra (Jinja2 + Bootstrap/Tabler + Alpine + Chart.js)

> Ojo: el Charter 2.0 (19-dic, por ratificar) propone que el panel lo haga Francisco e Ignacio tome B03 (bodega, eventos de terreno, WhatsApp simulado). Ajustar estas tareas cuando se confirme.

| ID | Tarea | Estado | Evidencia |
|---|---|---|---|
| T-I1 | Pantalla Decisiones: tarjetas esperar vs intervenir, Aprobar / Rechazar con motivo | [ ] | |
| T-I2 | Pulso de obra: indicadores + curva S (PV, EV, AC) con línea de "hoy" | [ ] | |
| T-I3 | Detalle de partida (P160, P165): material, OC, alternativas | [ ] | |
| T-I4 | Tabla de 200 partidas (Tabulator) | [ ] | |
| T-I5 | Plan diario / Gantt (Frappe Gantt) | [ ] opcional | |

## Contrato entre agente y panel

El panel consume la salida del simulador tal como la entrega `agente/simulador.py` (`Alternativa`: alternativa, personas, dias_trabajo, fin_partida, entrega, dias_atraso, costo_medida, costo_adicional, ahorro_neto) más `recomendar()` (recomendacion, accion_para_aprobar). Si cambia un nombre, avisar en este archivo.
