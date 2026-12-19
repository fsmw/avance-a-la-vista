# constructelligence-lab/construction-project-records

- URL: https://github.com/constructelligence-lab/construction-project-records
- Licencia: MIT (código) + CC BY 4.0 (guía, esquema, plantillas, muestras) → **copiar citando** (verificado)
- Estrellas / actualizado: 2 / 2026-12-18 (revisado 2026-12-19)
- Categoría / tarea: agentes / T-V3
- Agregado por: vicente

## Qué hace
Esquemas abiertos (CSV + JSON Schema), plantillas y un verificador en Python estándar (sin dependencias ni red) para los cinco registros de obra: RFI, submittals, eventos de cambio, reportes diarios y punch list. `python3 -m cpr check carpeta --as-of FECHA` entrega la revisión semanal: vencidos, compras en riesgo por plazo de entrega, avisos de cambio fuera de plazo y registros incompletos (13 chequeos Q01-Q13).

## Qué tomamos
- **T-V3:** las reglas de `AGENTS.md` para el agente: "no decidir temas contractuales, solo derivar"; "no editar registros para borrar un hallazgo"; "no inventar fechas: un dato faltante es un hallazgo"; "informar la fecha de corte y lo que no se revisó". Copiables casi literal al prompt del Director (corte 15-abr-2030).
- **T-V3 / T-V4:** usar siempre `--as-of` (fecha de corte), no la fecha de hoy: igual que nuestro corte DEMO-01.
- **T-V2 / bodega (Ignacio):** chequeo Q11 "submittal no se aprobará a tiempo dado lead time y fecha requerida en obra" = lógica de OC/material atrasado para P160/P165 (fecha necesaria − plazo de entrega).
- **Ignacio (eventos de terreno):** esquema de `daily_reports` (clima, trabajo por área, `manpower_total`, `delays`, inspecciones, seguridad, autor) como modelo del evento de terreno que llega por WhatsApp. Q09 "día hábil sin reporte" como alerta.
- **T-V6:** campo RFI `ball_in_court` + `date_needed` + `reason_needed`: modelo para cada pregunta por rol de ODINA (a quién se le preguntó, para cuándo y qué bloquea).
- **T-I2:** salida `--json` / `--markdown` para tablero y acta semanal.

## Archivos clave del repo
- `AGENTS.md`: reglas para agentes que hacen la revisión semanal.
- `schema/fields.csv`: los cinco tipos de registro, campo por campo, con enums.
- `cpr/checks.py`: diccionario `CHECKS` (Q01-Q13) y funciones `_rfis`, `_submittals`, etc.
- `cpr/report.py`: salida texto/markdown/JSON.
- `GUIDE.md`: qué debe contener un buen registro y la revisión semanal de 15 minutos.
- `samples/library-renovation/*.csv`: datos sintéticos con errores típicos.

## Cómo lo usamos en nuestro código
- Reglas → prompt del Director, `agente/director.py` (pendiente, T-V3).
- Esquema `daily_reports` / `rfis` → registro de mensajes de `whatsapp/odina_whatsapp.py` y bodega de Ignacio (pendiente).

## Cuidado
- Contenido CC BY 4.0: citar autoría (Constructelligence) si copiamos guía/esquema.
- Terminología de contrato anglosajón (notice, change order); adaptar a Chile.
