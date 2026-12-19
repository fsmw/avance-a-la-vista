# Agente · herramientas de Vicente (rama de trabajo, no tocar main)

Datos: no se suben al repo. Apuntar `OBRA_DATA_DIR` a la carpeta con los `*.example.csv` de la obra sintética DEMO-01.

```bash
OBRA_DATA_DIR=/ruta/a/obra_sintetica python3 agente/simulador.py
OBRA_DATA_DIR=/ruta/a/obra_sintetica python3 -m unittest -v
```

| Archivo | Qué hace |
|---|---|
| `simulador.py` | Herramienta 05 (Simulación y recuperación). Para P165 recalcula fin de partida, empuja la cadena fabricación → P123 → pruebas → recepción H05 y compara esperar (días de atraso × tarifa) con reforzar (movilización + prima por pareja y día). Lee `soporte/supuestos_ruta.csv`, `ofertas_refuerzo.csv` y `tarifas_extension.csv` si existen; si no, usa los supuestos publicados en la guía DEMO-01 y lo indica. No lee los archivos reservados para verificar. |
| `esperar_vs_intervenir.py` | Versión anterior para cualquier partida usando solo la holgura del programa (sin cadena hasta el hito). Sirve para partidas sin ruta definida; para P165 manda `simulador.py`. |

Estado: el caso base de P165 reproduce la guía (16 días, fin 01-05, entrega 08-09, 8 días, $3.600.000). Las fechas con 8 y 12 personas también coinciden (04-09 y 31-08). Faltan las ofertas reales de refuerzo (`ofertas_refuerzo.csv`) para los costos.
