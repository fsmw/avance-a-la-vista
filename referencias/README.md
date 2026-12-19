# Referencias: agentes de obra y front (rama `vicente-ignacio`)

Rama de trabajo de Vicente e Ignacio. **No se toca `main`.** Aquí centralizamos los repos públicos que vamos encontrando y lo que tomamos de cada uno.

**Cómo se usa (personas o IAs):**
- Fuente única: `catalogo.csv`. Vista ordenada: `INDICE.md` (se regenera solo). Cada repo tiene su ficha en `fichas/` para anotar qué tomamos, archivos clave y dónde lo usamos.
- Agregar (consulta GitHub y verifica licencia y estrellas): `python3 referencias/catalogo.py agregar OWNER/REPO --categoria front --quien ignacio --tarea T-I1 --tomar "..."`
- Actualizar estado (`por_revisar`, `revisado`, `usado`, `descartado`): `python3 referencias/catalogo.py estado OWNER/REPO usado --tomar "..."`
- Ver lo de una tarea: `python3 referencias/catalogo.py listar --tarea T-I1`
- Tareas y su avance: `TAREAS.md` en la raíz de la rama. Reglas para las IAs: `AGENTS.md` / `CLAUDE.md`.

Las tablas de abajo son el resumen inicial; lo vigente está en `INDICE.md`.

Regla de licencias:
- **MIT / Apache / BSD:** se puede usar código citando la licencia.
- **Sin licencia:** solo mirar.
- **GPL / AGPL / no comercial:** solo inspirarse; no copiar código.

Revisado con `gh repo view` el 18-dic-2026 (estrellas y fechas cambian).

## 1. Leer primero (se parecen a lo nuestro, MIT)

| Repo | Qué tomar |
|---|---|
| [Keystone](https://github.com/SuraSammour12/construction-ai-command-center) | El LLM propone, Python calcula y escribe. Un control verifica que cada monto del texto exista en SQLite. Pausa para aprobar; `audit_log`. |
| [Benchmark](https://github.com/saltylvn/benchmark) | Barrido cada mañana, "qué cambió desde ayer", **tarjetas Aprobar / Después** con borradores listos. Referencia para la pantalla de decisiones. |
| [PM Copilot](https://github.com/kavya2693/construction-project-management-copilot) | Recuperar cronograma: días recuperados contra costo. Mismo stack (Python 3.12 + FastAPI). La aprobación vence si cambian los datos. |

## 2. Agentes y lógica

| Repo | Para qué | Licencia |
|---|---|---|
| [lean-planning-mcp](https://github.com/jeffersonbim/lean-planning-mcp) | Last Planner: restricciones, compromisos semanales, PPC; lee MS Project/P6 | MIT |
| [project-controls-dashboard](https://github.com/alexc-hue/project-controls-dashboard) | Fórmulas de valor ganado (SPI, CPI, EAC, VAC) | MIT |
| [construction-project-records](https://github.com/constructelligence-lab/construction-project-records) | Esquemas de RFI, cambios, reporte diario (para Pydantic) | MIT |
| [DDC Skills](https://github.com/datadrivenconstruction/DDC_Skills_for_AI_Agents_in_Construction) | 238 instrucciones de tareas de construcción para agentes | MIT |
| [MIQYAS](https://github.com/AsylkhanKali/miqyas) | Avance real con video 360° vs BIM y P6; modo demo rotulado `[SIMULATED]` | sin licencia (mirar) |
| [ConstructAI-oss](https://github.com/A-SHOJAEI/ConstructAI-oss) | 11 agentes LangGraph; solo arquitectura | PolyForm No Comercial |

## 3. Front (compatibles con Jinja2 + Bootstrap + Alpine.js + Chart.js)

| Pieza | Repo | Licencia | Uso |
|---|---|---|---|
| Plantilla base | [Tabler](https://github.com/tabler/tabler) | MIT | Tarjetas de indicadores, tablas, estados, íconos. HTML puro. |
| Alternativa | [AdminLTE](https://github.com/ColorlibHQ/AdminLTE) | MIT | Sidebar, timeline para historial de decisiones. |
| Tabla 200 partidas | [Tabulator](https://github.com/tabulator-tables/tabulator) | MIT | Agrupar por capítulo, filtros, barras de avance; lee JSON de FastAPI. |
| Gantt diario | [Frappe Gantt](https://github.com/frappe/gantt) | MIT | Vista día y dependencias, para el plan Last Planner. |
| Curva S | [chartjs-plugin-annotation](https://github.com/chartjs/chartjs-plugin-annotation) | MIT | Línea de "hoy" y bandas de alerta sobre PV/EV/AC. |
| Visor IFC (opcional) | [ThatOpen engine_components](https://github.com/ThatOpen/engine_components) | MIT | Colorear elementos por estado. Solo si sobra tiempo. |
| Evitar | [xeokit](https://github.com/xeokit/xeokit-sdk) | AGPL | Muy bueno, pero AGPL. |

Referencias de pantallas (solo inspiración, GPL/AGPL): [OpenProject](https://github.com/opf/openproject), [ERPNext](https://github.com/frappe/erpnext) (flujo pedido → OC → bodega), [OpenConstructionERP](https://github.com/datadrivenconstruction/OpenConstructionERP), [Leantime](https://github.com/Leantime/leantime).

## 4. Proyectos y datos relacionados

| Repo | Para qué | Licencia |
|---|---|---|
| [massing](https://github.com/ibuilder/massing) | Plataforma IFC de constructora: costos, compras, estados de pago | MIT |
| [supervision](https://github.com/roboflow/supervision) | Contar elementos en una foto (visión) | MIT |
| [MPXJ](https://github.com/joniles/mpxj) | Leer cronogramas MS Project / Primavera | LGPL |
| [construction-cost-control](https://github.com/enricobernardes/construction-cost-control) | 8 obras: el total cuadra, las partidas no (argumento de pitch) | sin licencia |
| [OpenConstruction-Datasets](https://github.com/ruoxinx/OpenConstruction-Datasets) | Catálogo de datasets de fotos de obra (licencia por dataset) | MIT (catálogo) |
| [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) | Detección en fotos; AGPL obliga a publicar el código | AGPL |

## Hallazgo para el pitch

No encontramos ningún repo público de agente de obra que **perciba, decida y actúe** sobre costo y plazo con aprobación humana, ni una herramienta abierta de **Last Planner con buena pantalla**. Ese es nuestro espacio.
