# OdinIA · MVP 0.2

El dueño puede comprobar cuánto cambia la utilidad si se rectifican el avance, los costos o la duración de una partida. La interfaz y el motor operan en el mismo equipo. Se usa una obra sintética, DEMO-01, con fecha de corte 15 de abril de 2030.

## Abrir en el notebook del equipo

1. Desde el ZIP privado `Cerebro_Obra_MVP.zip`, copiar solo `Cerebro_Obra/datos/` y `Cerebro_Obra/ejemplos/` dentro de `mvp/`. Ambas carpetas quedan fuera de Git. Se requiere Python 3.10 o posterior con SQLite y un navegador moderno.
2. Desde la carpeta que contiene `iniciar.py`, ejecutar `python3 iniciar.py` en Linux o macOS. En Windows usar `py -3 iniciar.py` o abrir `iniciar.bat`.
3. Abrir http://127.0.0.1:8765/ si el navegador no se abre. Mantener la terminal abierta. Con otro proceso en ese puerto usar `python3 iniciar.py --puerto 8766`.
4. Verificar que aparece la versión inicial con 8 personas, entrega el 4 de septiembre y $43.926.426 de utilidad. Si hay un ensayo anterior, pulsar **Nuevo ensayo**. Para salir, Ctrl+C en la terminal.

La modalidad local funciona sin internet, sin pip y sin claves. Las tipografías están incluidas. Los datos y ejemplos proceden del ZIP privado. No abrir el HTML con doble clic. El navegador necesita la API local. Usar únicamente información sintética. No exponer este servidor a internet ni cargar documentos confidenciales.

## Verificar la instalación

Desde `mvp/`, ejecuta `python3 -m unittest -v test_mvp`. Las 11 pruebas usan bases temporales. Con el servidor activo, comprueba en `/api/estado` que el escenario A1 tiene ocho personas, entrega el 2030-09-04 y utilidad de 43.926.426 CLP en un ensayo nuevo.

## Ensayo técnico en tres minutos

- **0–30 s.** Abrir Resumen. Mostrar el corte, el 4 de septiembre y el costo de extensión. En Decisión comparar 8 con 12. Volver a 8. El beneficio de 12 depende del cuello de botella.
- **30–80 s.** Importar en conjunto los archivos 01, 02 y 03 de `ejemplos/`. Leer el cambio previo, confirmar y revisar la bitácora. El avance gana $397.836 de valor presupuestado. El costo directo final sube $1.200.000. Tres días adicionales de obra suman $1.350.000. La utilidad queda en $41.376.426 y la fecha en 7 de septiembre.
- **80–120 s.** Pulsar Nuevo ensayo. Importar 04, confirmar y abrir Decisión. P040 determina la fecha. Las tres dotaciones de P165 entregan el 16 de septiembre. El refuerzo de 8 cuesta $920.000 más que mantener 6 y ya no recupera días. Preguntar qué frente se debe destrabar.
- **120–180 s.** Nuevo ensayo. Invitar al jurado a elegir una partida en ejecución. Descargar su plantilla, editar el costo pendiente y subirla, o ingresar el nuevo valor en su ficha. Predecir el efecto antes de calcular. Si suman $500.000 solo al costo pendiente, la utilidad baja $500.000 y el plazo se mantiene. Probar 99 si interesa el control de errores.

Para una decisión alternativa, en un ensayo limpio cargar 06. P123 pasa de 27 a 23 días y el costo pendiente aumenta $600.000. El modelo evita $1.800.000 de extensión y recupera $1.200.000 netos. Con 8 personas la utilidad prevista es $45.126.426. Es un supuesto de oferta para la demo, sujeto a validación.

## Casos de prueba desde un ensayo limpio con 8 personas

| Archivo | Cambio sintético | Entrega de 2030 | Utilidad CLP |
| --- | --- | --- | --- |
| Sin carga | A1 inicial | 04 sep | 43.926.426 |
| 01_avance.csv | P160, 60 a 72 m² con traspaso de $400.000 de costo pendiente a real | 04 sep | 43.926.426 |
| 02_costo.xlsx | P138, pendiente sube $1.200.000 | 04 sep | 42.726.426 |
| 03_plazo.csv | P123, 27 a 30 días | 07 sep | 42.576.426 |
| 04_ruta.xlsx | P040, restricción extrema a 151 días | 16 sep | 38.526.426 |
| 05_cierre.xlsx | Equivalente a 01 + 02 + 03 juntos | 07 sep | 41.376.426 |
| 06_recuperar.xlsx | P123, 23 días y $600.000 extra | 31 ago | 45.126.426 |
| 99_errores.csv | Cuatro errores y una fila válida. Ninguna fila se aplica | 04 sep | 43.926.426 |

## Contrato del archivo

El catálogo y la línea base se cargan desde `datos/`. Los archivos de **Importar** corrigen el mismo corte. Una partida por fila y una única aparición en todo el lote. Cada valor escrito sustituye al vigente. Dejar en blanco conserva el dato anterior. Repetir un mismo lote sobre el mismo estado no vuelve a sumar importes. No mezclar 05 con 01, 02 o 03.

| Columna | Significado y regla |
| --- | --- |
| partida_id | Obligatorio. Un código del catálogo P001 a P200. |
| corte | Opcional. 2030-04-15. Usar ISO como texto o fecha de Excel. |
| unidad | Opcional. Debe coincidir con el maestro. Ejemplos `m2` o `un`. |
| avance | Cantidad acumulada validada en la unidad de la partida, entre el cierre anterior y el total. Al terminar, escribir 0 en etc_clp y anular una duración manual con 0. |
| ac_clp | Costo real directo acumulado a la fecha. Como mínimo, el del cierre anterior. |
| etc_clp | Costo directo estimado para terminar. Mayor que cero mientras quede obra. |
| dias_restantes | Duración restante total en días corridos, de 1 a 730. El 0 recupera el cálculo automático. Para P165 se usa exclusivamente la dotación. |
| respaldo | Referencia breve a la evidencia o supuesto, máximo 160 caracteres. No se adjuntan documentos ni se certifica su autenticidad. |

Indicar al menos una medida. Usar enteros sin símbolos de moneda, signos, porcentajes ni separadores de miles. CSV UTF-8 con coma o punto y coma. XLSX sencillo de una hoja con encabezados y valores, sin celdas combinadas, macros, vínculos externos ni fórmulas. Las fórmulas se deben pegar como valores. Hasta cinco archivos, 2 MB por archivo, 4 MB en total y 200 filas de datos por lote. Se rechazan columnas desconocidas. Un error bloquea el lote completo.

Las ediciones en pantalla crean una fila CSV en memoria que sigue la misma validación. Confirmar la carga cambia el ensayo. Aprobar o rechazar una medida es otra operación y cierra la decisión de ese ensayo.

## Criterios y límites del cálculo

- El valor planificado y el ganado multiplican cantidades por precio unitario directo. La curva S tiene nueve fechas de plan y cuatro cortes con mediciones. Se rectifica solo el último. El costo actual proviene del cierre directo. Una mayor medición por sí sola no reduce la estimación pendiente.
- Costo final proyectado = costo directo acumulado + pendiente + gastos generales base + refuerzo + extensión. Utilidad proyectada = venta neta fija menos costo final. La extensión cuesta $450.000 por día posterior al 31 de agosto. La diferencia monetaria de avance no mide días.
- Red de 203 actividades y 319 vínculos fin-inicio, calendario corrido, sin nivelación entre frentes. La programación respeta el inicio mínimo. La duración pendiente automática mantiene el rendimiento de diseño, salvo P160 y P165, que usan recursos. Las hipótesis e importes están en `datos/soporte/`.
- Cada carga recalcula toda la red y las opciones de 6, 8 y 12 personas en P165. La cifra superior corresponde a la opción seleccionada. La recomendación minimiza costo entre las opciones que caben en esa dotación. Una restricción de otro frente puede cambiar la recomendación. La prueba de rendimiento a 8,5 h/m² se calcula aparte.
- El controller usa reglas explicables y preguntas de control. Las confirmaciones son simuladas. La etiqueta de respaldo expresa cobertura de evidencias y plazo. No es una probabilidad de cumplimiento ni un modelo entrenado. Las horas históricas y el inventario de placa son referencias del corte original. Se pide conciliación si cambia el avance de P165.
- La carga actualiza el ensayo, sin alterar los 22 CSV de base. No es un importador de ERP, de cronogramas arbitrarios, de otras obras ni de nuevos cortes. No incluye conexiones reales a WhatsApp, BIM, MCP, Odoo ni un proveedor de IA. Los permisos demostrativos no autentican identidades.

## Revisión de jefatura

Con un ensayo limpio ir a Decisión, elegir 12 y revisar la hipótesis de 270 m² frente a 268,62 m² al ritmo observado. Validar las cuatro condiciones de prueba y seleccionar Jefatura. Escribir un motivo y aprobar. Comprobar ADM-01, recargar y avanzar sin acta. La alerta aparece sin realizar pagos ni enviar mensajes. Repetir en ensayos separados para probar vencimiento o rechazo. Cambiar dotación o cargar un lote nuevo invalida confirmaciones. **Nuevo ensayo** restaura el caso base y conserva la bitácora. El historial persiste en `ensayos.sqlite3`. Para una demo sin registros previos usar otra copia recién extraída.

## Pruebas y código

Ejecutar `python3 -m unittest -v` en esta carpeta. Las pruebas crean una base temporal independiente. `base.py` lee y concilia los datos, `motor.py` recalcula costos, avance y red, `formatos.py` lee y escribe CSV y Excel, `ingesta.py` valida, `servicio.py` guarda y controla las versiones. La interfaz está en `web/`. Para conectar React ver `INTEGRACION.md`. Las tipografías DM Sans y DM Mono se distribuyen con sus licencias en `web/`.
