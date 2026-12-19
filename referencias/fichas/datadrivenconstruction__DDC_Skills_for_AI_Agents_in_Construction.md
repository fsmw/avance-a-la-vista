# datadrivenconstruction/DDC_Skills_for_AI_Agents_in_Construction

- URL: https://github.com/datadrivenconstruction/DDC_Skills_for_AI_Agents_in_Construction
- Licencia: MIT (skills y herramientas) → **copiar citando** (verificado); base CWICR aparte: CC BY-NC 4.0
- Estrellas / actualizado: 507 / 2026-10-19 (revisado 2026-12-19)
- Categoría / tarea: agentes / T-V3
- Agregado por: vicente

## Qué hace
Colección de 238 `SKILL.md` (el README de la ficha anterior decía 221) para asistentes de código, en 6 carpetas: Toolkit (CWICR, conversores CAD/BIM, analítica), Book, Insights (n8n, bots de terreno, optimización de programa), Curated, Innovative y OpenConstructionERP. Cada skill trae caso de negocio y un bloque de Python de ejemplo (dataclasses), no un paquete instalable.

## Qué tomamos
- **T-V1:** `schedule-compression`: modelo `Activity` con duración normal/crash y costo normal/crash, `crash_slope` = costo por día ganado. Vocabulario útil para presentar P165: "costo por día recuperado" de 8 y 12 personas vs 6 (calculado en `simulador.py`, no copiado de la skill).
- **T-V1:** `cwicr-crew-optimizer`: estructura de cuadrilla (tipos de trabajador, rendimiento, costo hora, producción diaria). Solo como referencia de campos; nuestras tarifas vienen de `soporte/` de Fernando (T-V2).
- **T-V3:** `delay-analysis`: catálogo de tipos y causas de atraso (enums `DelayType`, `DelayCause`) y análisis por ventanas; sirve para clasificar la causa del atraso P165 en el texto del Director.
- **T-V6 / Ignacio:** `telegram-field-bot`: comandos de terreno (/report, /photo, /issue, /progress, /safety) y flujo foto → LLM describe → registro. Idea trasladable al canal WhatsApp y a eventos de terreno.
- **T-V3:** formato SKILL.md con frontmatter (`name`, `description`) para empaquetar instrucciones de ODINA para Claude Code.

## Archivos clave del repo
- `3_DDC_Insights/Schedule-Optimization/schedule-compression/SKILL.md`: crashing / fast-tracking con pendiente de costo.
- `3_DDC_Insights/Schedule-Optimization/delay-analysis/SKILL.md`: clase `DelayAnalyzer` (as-planned vs as-built, TIA, ventanas, daños).
- `1_DDC_Toolkit/CWICR-Database/cwicr-crew-optimizer/SKILL.md`: composición de cuadrillas.
- `3_DDC_Insights/Field-Automation/telegram-field-bot/SKILL.md`: bot de terreno con n8n.
- `3_DDC_Insights/Schedule-Optimization/look-ahead-scheduler/SKILL.md`: programación a semanas vista (no leído en detalle).
- `1_DDC_Toolkit/Analytics/daily-progress-report/SKILL.md`: reporte diario (no leído en detalle).

## Cómo lo usamos en nuestro código
- Solo vocabulario y estructuras de referencia; nada copiado aún. Destino posible: `agente/simulador.py` (columna costo por día recuperado) — pendiente.

## Cuidado
- Código de ejemplo generado, sin pruebas ni datos reales; frases como "recupera 20 % con 10 % de costo" son citas de marketing, NO usarlas como cifra.
- La base CWICR es CC BY-NC 4.0 (no comercial): no incorporarla.
- Dependencias sugeridas (pandas, ifcopenshell, n8n, Telegram) no las necesitamos.
