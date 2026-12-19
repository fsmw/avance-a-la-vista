# Front del jefe de obra (Ignacio + Vicente)

Panel en **Jinja2 + Bootstrap (Tabler) + Alpine.js + Chart.js**, servido por la app FastAPI de Fernando. Esta carpeta es el espacio de trabajo en la rama `vicente-ignacio`; no se toca `main`.

## Pantallas propuestas

1. **Pulso de obra**: SPI, CPI, plata en riesgo, curva S (PV, EV, AC) con línea de "hoy" y las 3 alertas más caras.
2. **Decisiones**: tarjetas ordenadas por pesos en juego; costo de esperar vs intervenir; evidencia; Aprobar / Rechazar con motivo.
3. **Partidas**: las 200 partidas por capítulo (Tabulator), avance, desvío en pesos, semáforo.
4. **Detalle de partida** (P160, P165): mini curva, material en bodega vs requerido, OC, acción propuesta.
5. **Plan diario**: Gantt día (Frappe Gantt), compromisos de la semana, % cumplido y causas.

Las pantallas 2 y 4 son las que muestran que "el agente trabaja"; la 1 siempre debe llevar a una decisión.

## Datos que consume

- Curva S y costos: `GET /costos` (Fernando).
- Alternativas de recuperación: salida de `agente/simulador.py` (Vicente), por ejemplo P165 con 6, 8 y 12 personas.
- Decisiones: `POST /decisiones` (Fernando).

Ver `referencias/README.md` para las librerías y repos de referencia.
