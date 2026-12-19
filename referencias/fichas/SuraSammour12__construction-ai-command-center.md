# SuraSammour12/construction-ai-command-center

- URL: https://github.com/SuraSammour12/construction-ai-command-center
- Licencia: MIT → **copiar citando** (verificado con `gh api .../license`)
- Estrellas / actualizado: 2 / 2026-10-08 (revisado 2026-12-19)
- Categoría / tarea: agentes / T-V4
- Agregado por: vicente

## Qué hace
"Keystone": consola multiagente (LangGraph + Flask + React, LLM Groq a temperatura 0) sobre un SQLite con presupuestos, OC, facturas y programa. Todas las cifras las calcula `finance_core.py`; un verificador regex revisa que cada monto del texto exista en la base, y las acciones con plata (traspasos, correos) se detienen con `interrupt()` hasta que una persona aprueba.

## Qué tomamos
- **T-V4 (Crítico):** el patrón de `verify_report`: extraer cada cifra del texto con regex, comparar contra el conjunto de cifras "conocidas" de la obra (con tolerancia de redondeo) y devolver `ungrounded_figures`. En ODINA: conocidas = salidas de `simulador.py` (días de atraso, costo_medida, ahorro_neto de las alternativas 6/8/12 personas) + datos de P165. Adaptar regex a pesos chilenos (`$12.500.000`, "12,5 MM").
- **T-V4:** si hay cifra no anclada, se regenera el texto (no se muestra). Sirve para "no inventa cifras".
- **T-V3:** abstención del orquestador: si piden una partida que no existe, responder "no está en los registros" y listar las válidas.
- **T-I1 / T-V3:** aprobación humana con idempotencia: cada acción ejecutada se amarra a un `thread_id` y se audita (`audit_log`: actor, acción, detalle JSON); una segunda aprobación no duplica. Aplicar a "jefatura aprueba refuerzo P165" en el panel.
- **T-I1:** regla dura antes de pedir aprobación (aquí `check_transfer` bloquea si deja saldo negativo). Para nosotros: bloquear si la alternativa no llega al hito H05 o si la promesa del administrador está "contradicha".

## Archivos clave del repo
- `evaluators/grounding.py`: verificador determinista de cifras (regex + `known_figures`), ~70 líneas.
- `tools/finance_core.py`: núcleo de cálculo puro (presupuesto, varianzas, conciliación con tolerancia 2 %, solvencia).
- `services/ledger.py`: ejecución tras aprobación, `_already_done` (idempotencia) y `_audit`.
- `workflows/main_graph.py`: grafo LangGraph; nodos `transfer_approval_node` / `email_approval_node` con `interrupt()`, abstención en `orchestrator_node`.
- `frontend/src/components/ApprovalQueue.jsx`, `ActivityLog.jsx`: cola de aprobación y bitácora (React).
- `tests/test_finance.py`: prueba que el verificador rechaza un monto inventado.

## Cómo lo usamos en nuestro código
- Verificador de cifras → `agente/critico.py` (pendiente, T-V4), alimentado por `agente/simulador.py`.
- Auditoría/idempotencia de aprobación → pendiente (backend del panel, `front/`).

## Cuidado
- MIT: copiar citando repo y licencia en comentario.
- Dependencias pesadas que NO necesitamos: LangGraph, Groq, React; el verificador es Python puro y es lo único a copiar.
- El repo trae `.env` con `GROQ_API_KEY`, `.venv/` y `checkpoints.sqlite` subidos (miles de archivos en el árbol): no clonar a ciegas, no usar esa clave.
- La regex solo reconoce `$` con formato USD (coma de miles); hay que reescribirla para CLP con punto de miles.
