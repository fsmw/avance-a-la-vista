# Instrucciones para las IAs que trabajan en la rama `vicente-ignacio`

(Claude Code lee `CLAUDE.md`; otras herramientas leen este archivo. Mismo contenido para todos.)

Proyecto: Cerebro Digital de Obra, Hack CChC 2026. Obra sintética DEMO-01, corte 15-abr-2030.

## Reglas
1. **No tocar `main`** ni hacer merge ni abrir pull requests hacia `main`. Trabajar solo en `vicente-ignacio` (o ramas que salgan de ella).
2. **No subir datos** de la obra (`*.csv` de Fernando) ni credenciales. Los datos se leen desde `OBRA_DATA_DIR`.
3. **No usar los archivos reservados para verificar** como entrada: `curva_s.csv`, `acciones_correctivas.csv`, `reprogramacion.csv`, `hitos_contractuales.csv`, `resultados_prueba.example.csv`, `00_guia.example.csv`.
4. **Python calcula, el LLM explica.** Ninguna cifra en un texto que no salga de un cálculo o de los datos.
5. **Datos simulados siempre rotulados** en pantallas y textos.

## Repos de referencia
- Catálogo: `referencias/catalogo.csv` (fuente) e `referencias/INDICE.md` (generado).
- Agregar un repo: `python3 referencias/catalogo.py agregar OWNER/REPO --categoria <agentes|front|datos|vision|bim|planificacion|costos|canal|otro> --quien <vicente|ignacio> --tarea <T-..> --tomar "<qué tomamos>"`.
- Marcar uso: `python3 referencias/catalogo.py estado OWNER/REPO usado --tomar "..."`.
- Respetar la columna `uso_licencia`: "copiar citando" (MIT/Apache/BSD), "usar como librería" (LGPL), "solo mirar" (sin licencia), "solo inspirarse" (GPL/AGPL). Al copiar código, citar el repo y la licencia en un comentario.

## Tareas
`TAREAS.md`: marcar avance y dejar evidencia (archivo o commit).
