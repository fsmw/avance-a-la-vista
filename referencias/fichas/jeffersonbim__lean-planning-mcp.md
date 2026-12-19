# jeffersonbim/lean-planning-mcp

- URL: https://github.com/jeffersonbim/lean-planning-mcp
- Licencia: MIT → **copiar citando** (verificado)
- Estrellas / actualizado: 11 / 2026-07-13 (revisado 2026-12-19)
- Categoría / tarea: planificacion / T-I5
- Agregado por: vicente

## Qué hace
Servidor MCP (FastMCP, Python 3.11) de solo lectura que carga programas de MS Project (MSPDI XML sin dependencias; .mpp/.xer/.pmxml vía mpxj+JVM) y expone 49 herramientas: ruta crítica, holgura, variación contra línea base, datos para Gantt, y capas AWP y Last Planner System (restricciones, compromisos semanales, PPC) guardadas en JSON al lado del archivo.

## Qué tomamos
- **T-V3 (MCP):** el esqueleto `FastMCP("...")` + estado en memoria + `_serialize` a JSON: modelo para exponer nuestras herramientas 01-06 (incluido el simulador P165) como servidor MCP que el Director (o Claude Desktop) llama.
- **T-V6 / T-V3:** la regla LPS "solo entra al plan semanal lo que no tiene restricciones abiertas" (`lps_add_commitment` bloquea; un override queda registrado como riesgo). Equivale a evaluar la promesa del administrador: si hay restricción abierta (material, mano de obra, permiso) la promesa queda "condicionada"; si un dato la desmiente, "contradicha".
- **T-V6:** catálogo de tipos de restricción (material, document, information, design, labor, equipment, access, permit, prerequisite) y de causas de no cumplimiento: usarlo para las preguntas por rol en WhatsApp ("¿llegó el material?", "¿está la cuadrilla?").
- **T-I2:** PPC (porcentaje de promesas cumplidas) como indicador de confiabilidad del administrador en el Pulso de obra.
- **T-I5:** `get_gantt_data` como formato de tareas para Frappe Gantt (no verificado el formato exacto de salida).

## Archivos clave del repo
- `src/lean_planning_mcp/server.py`: definición de las 49 herramientas MCP.
- `src/lean_planning_mcp/lps.py`: restricciones, lookahead, compromisos, `calculate_ppc`, TA/TMR.
- `src/lean_planning_mcp/mspdi.py`: lector MSPDI XML (stdlib).
- `src/lean_planning_mcp/sidecar.py`: persistencia JSON con `updated_at`.
- `skills/lean-planning/SKILL.md`: skill que ordena el uso de las herramientas (modo operación / asesor).

## Cómo lo usamos en nuestro código
- Patrón de servidor MCP → pendiente (`agente/mcp_odina.py`, T-V3).
- Restricciones y PPC → pendiente; vocabulario de restricciones → `whatsapp/odina_whatsapp.py` (preguntas por rol).

## Cuidado
- Formatos distintos de MSPDI XML requieren Java (mpxj): evitar.
- DEMO-01 viene en CSV, no en MS Project: solo sirve el patrón, no el lector.
- Generación de Power BI (`pbip_writer.py`) no nos sirve.
