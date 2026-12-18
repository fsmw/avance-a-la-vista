# Cerebro Digital de Obra

Prototipo para la hackatón CChC 2026. Ayuda a la jefatura de obra a comparar el avance validado en terreno con lo programado, revisar restricciones y decidir qué acción tomar.

## Primera demo técnica

1. Abrir una partida y revisar la evidencia de terreno a la fecha de corte.
2. Validar el avance y calcular la diferencia con el plan.
3. Cambiar la disponibilidad de un recurso y explicar cómo afecta la recomendación del agente.
4. Aprobar o rechazar la acción y recuperar la decisión con su responsable y su fuente.

## Tecnologías propuestas

| Componente | Tecnología |
| --- | --- |
| Aplicación y API | Python 3.12, FastAPI y Pydantic 2 |
| Interfaz web | Jinja2, Bootstrap y Alpine.js |
| Gráficos y plano | Chart.js y SVG según el caso |
| Estado de la obra y decisiones | SQLite |
| Memoria del agente | GRAIL mediante el SDK de Python (`graphgrail==0.1.7`) |

FastAPI sirve la pantalla y la API en una sola aplicación. Python calcula las desviaciones, el agente explica las alternativas y una persona autoriza la acción.

## Estado inicial

El equipo llega con una propuesta técnica, contratos de integración y pruebas aisladas de memoria. Este repositorio parte solo con la documentación y las reglas de Git. La aplicación y la demo integrada quedan por construir.

## Datos de prueba

Usar datos sintéticos o sanitizados y revisados. Identificar los valores simulados en la demo. Mantener los originales fuera del repositorio y las credenciales en `.env`. Revisar los archivos preparados con `git diff --cached` antes de confirmar cambios.
