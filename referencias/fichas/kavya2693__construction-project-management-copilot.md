# kavya2693/construction-project-management-copilot

- URL: https://github.com/kavya2693/construction-project-management-copilot
- Licencia: MIT → **copiar citando** (verificado)
- Estrellas / actualizado: 0 / 2026-12-18 (revisado 2026-12-19)
- Categoría / tarea: agentes / T-V1
- Agregado por: vicente

## Qué hace
Copiloto para recuperar un programa atrasado: CPM + análisis "but-for" de causas de atraso, optimizador OR-Tools CP-SAT que busca el plan más barato para recuperar N días con presupuesto X (o prueba que no existe), validador independiente, y un equipo CrewAI (coordinador + 6 especialistas) que solo selecciona y explica. La aprobación la hace un director y queda amarrada al hash del escenario y la revisión de datos.

## Qué tomamos
- **T-V1 / T-I1:** la tabla de salida "plan → atraso final → costo incremental" (sin acción / máximo dentro de presupuesto / mínimo costo para la meta). Es exactamente nuestra comparación P165 6/8/12 personas vs esperar: columnas días de atraso al H05 y costo en pesos.
- **T-V1:** cuando la meta no se alcanza, decirlo ("no alcanzable") y ofrecer la mejor alternativa factible, nunca "logrado". Y si el cálculo no termina, estado `unknown`, no "infactible".
- **T-V3:** formato de salida del agente (`Finding`): summary, controlling_constraints, recommended_scenario_ref, evidence_ids, assumptions, uncertainties, required_decisions, escalate. Mapea a: estado de la promesa, supuestos, confirmaciones por rol pendientes, decisión para jefatura.
- **T-V3 (prompt):** reglas del coordinador: "números solo de herramientas; citar evidence ids tal como vienen; no decir que una inspección/aprobación ocurrió si no está 'passed'; nunca prometer que se cumplirá la meta; no dar instrucciones de terreno".
- **T-V4:** `check_finding`: revisión posterior que valida que los evidence_ids existen, que la recomendación es una alternativa validada y detecta por regex "aprobación no verificada" y "garantizado".
- **T-I1:** aprobación ligada a la revisión de datos: si cambian los datos (p. ej. llega `ofertas_refuerzo.csv`), las aprobaciones abiertas quedan "stale" y se rechazan.
- **T-V1:** `delay.py`: impactos de cada desviación se reportan por separado y nunca se suman (atrasos en paralelo se traslapan).

## Archivos clave del repo
- `backend/src/pmcopilot/agents.py`: especialistas, `COORDINATOR_GOAL`, `RULES`, modelo `Finding`, `check_finding`.
- `backend/src/pmcopilot/delay.py`: atraso but-for sobre programa reconstruido.
- `backend/src/pmcopilot/optimizer.py` / `validator.py`: CP-SAT y validador que no comparte código.
- `backend/src/pmcopilot/service.py`: roles (`ROLE_PERMS`), revisiones, `_invalidate_reviews`, auditoría.
- `backend/src/pmcopilot/gateway.py`, `ledger.py`: tope de llamadas/tokens/USD por corrida.
- `frontend/src/pages/Simulator.tsx`, `Reviews.tsx`: pantalla de escenarios y de aprobaciones.
- `evaluation/answer_keys/keys.json`: claves de respuesta independientes del sistema.

## Cómo lo usamos en nuestro código
- Formato `Finding` + reglas del prompt + `check_finding` → `agente/director.py` y `agente/critico.py` (pendiente, T-V3/T-V4).
- Tabla de alternativas → ya existe en `agente/simulador.py` (`comparar`, `recomendar`); falta columna "meta alcanzable sí/no".

## Cuidado
- Stack pesado (PostgreSQL, CP-SAT, CrewAI, OpenAI, Docker; 60-120 s por análisis): NO lo adoptamos; nuestro P165 tiene 3-4 alternativas y se resuelve con aritmética.
- Monedas en AED y datos sintéticos de EAU.
