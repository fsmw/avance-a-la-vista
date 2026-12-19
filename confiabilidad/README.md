# Índice de confiabilidad · Experimento sintético

OdinIA usará aprendizaje supervisado para estimar el cumplimiento de una promesa de obra. Este experimento prueba el proceso con un simulador ficticio independiente de DEMO-01. No ofrece estimaciones utilizables en una obra real.

## Reproducción local

Con Python 3.12 y uv, desde la carpeta `confiabilidad/`:

```bash
uv run --python 3.12 --with-requirements requirements.txt python -m unittest
uv run --python 3.12 --with-requirements requirements.txt python experimento.py
```

El generador crea en memoria 60 obras ficticias con 30 compromisos cada una. La semilla 1701 permite repetir el ensayo. No se guardan planillas ni modelos en Git.

## Qué aprende

Cada fila representa un alcance fijo, con una fecha de emisión y una fecha prometida. La etiqueta vale 1 si se acepta el alcance completo a tiempo, incluido el último día, y 0 si se acepta después. El simulador tiene seguimiento completo. En datos reales solo se asigna 0 si existe evidencia de incumplimiento. Un cierre desconocido se excluye hasta verificarlo.

Las variables son la capacidad prevista con dotación completa dividida por el ritmo requerido, la fracción de dotación confirmada, la confirmación del suministro y la presencia de un bloqueo. La simulación añade diferencias entre obras, variación de productividad y esperas. Los rangos son supuestos de desarrollo. Ni la identidad de obra ni el resultado posterior son variables predictoras.

Una regresión logística aprende de las primeras 36 obras. Otra regresión ajusta la escala de sus puntuaciones en las 12 siguientes. Las últimas 12 se reservan para evaluar. En cada transición se excluyen las metas aún abiertas al inicio del período siguiente. El índice experimental corresponde a 100 veces la probabilidad ajustada.

## Resultado de referencia

Con scikit-learn 1.8.0, 999 ejemplos entraron al entrenamiento, 280 a calibración y 360 a evaluación. Se excluyeron 161 por las fechas de corte. El error de Brier fue 0,1084 frente a 0,2176 al asignar la frecuencia de entrenamiento a todos los casos. Un valor menor indica menos error cuadrático de probabilidad.

La tabla impresa también permite detectar discrepancias. En el tramo 20–40, el promedio previsto fue 28,2 % y se cumplió el 36,8 % de 38 casos. El modelo aprende regularidades del generador. Este resultado no prueba calibración ni precisión en terreno.

Antes de un piloto se necesitan promesas históricas fechadas, versiones de alcance, evidencia de aceptación y seguimiento de intervenciones. Mantener juntas las revisiones de cada promesa. Comparar con reglas y pronósticos humanos por horizonte, con incertidumbre calculada por obra. Nunca usar esta simulación para calificar personas o autorizar gastos.
