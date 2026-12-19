# saltylvn/benchmark

- URL: https://github.com/saltylvn/benchmark
- Licencia: MIT → **copiar citando** (verificado)
- Estrellas / actualizado: 2 / 2026-12-17 (revisado 2026-12-19)
- Categoría / tarea: agentes / T-I1
- Agregado por: vicente

## Qué hace
Equipo de agentes para jefes de proyecto: cada mañana un "Coordinator" (función pura TypeScript, 11 chequeos) revisa todas las obras y deja borradores de seguimiento; un PM con nombre aprueba ("Approve"/"Later") antes de que algo salga. El LLM solo puede reescribir prosa y un guard rechaza la reescritura si cambia una fecha, monto o contacto. Servicio Flask lee un `snapshot.json` versionado.

## Qué tomamos
- **T-V4:** `guardRewrite(draft, rewrite)`: extrae hechos (montos, fechas, %, IDs, horas) del borrador determinista y del texto del LLM; si falta o sobra uno, se descarta la reescritura y queda el borrador. Complementa a Keystone: aquí se compara contra el borrador, no contra la BD. Ideal para el texto de ODINA "promesa del administrador: condicionada".
- **T-V4:** límite de crecimiento (`MAX_GROWTH = 1.6`): si el LLM alarga demasiado, se descarta.
- **T-I1:** tarjetas Aprobar / Después con borrador ya redactado, pensadas para teléfono; aprobación solo por persona nombrada y en lista blanca.
- **T-I2:** "qué cambió desde ayer" calculado por código (`diffSweeps`: riesgo nuevo/resuelto/escalado/aliviado, tono peor/mejor/noticia). En ODINA: diff del estado de la promesa (sin evaluar → contradicha, etc.) entre cortes.
- **T-V3:** contrato agente→panel como snapshot JSON con `schema: 1` y prueba de deriva; encaja con nuestro contrato `Alternativa` de TAREAS.md.
- **T-V1 (pruebas):** pruebas por invariantes sobre 300 carteras aleatorias ("nunca factura sobre contrato"). Aplicable: "ninguna alternativa con atraso mayor que esperar se recomienda".

## Archivos clave del repo
- `src/providers/guard.ts`: guard de hechos (patrones regex, `extractFacts`, `guardRewrite`, `guarded`).
- `src/agents/changes.ts`: diff día contra día de dos barridos.
- `src/agents/coordinator.ts`: los 11 chequeos como función pura.
- `src/agents/critic.ts`: crítico que rechaza planes contra reglas del PM.
- `tests/coordinator.properties.test.ts`: pruebas de propiedades.
- `dashboard/automation.py`: API con bearer token y webhooks firmados HMAC con reintentos.
- `dashboard/templates/_app.html`, `dashboard/static/dashboard.css`: UI de cola (Jinja, sin framework).

## Cómo lo usamos en nuestro código
- Guard de reescritura → portar a Python en `agente/critico.py` (pendiente, T-V4).
- Diff de estados y tarjetas → `front/` (pendiente, T-I1/T-I2).

## Cuidado
- Agentes en TypeScript/Node 20: hay que portar a Python, no importar.
- Regex de fechas en inglés ("Mar 12") y montos USD: reescribir para formato chileno.
- Slack, OAuth Google, n8n, Render: no los necesitamos para la demo.
