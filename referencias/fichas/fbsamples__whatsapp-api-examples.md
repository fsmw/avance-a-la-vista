# fbsamples/whatsapp-api-examples

- URL: https://github.com/fbsamples/whatsapp-api-examples
- Licencia: propia de Meta ("Meta Platform Policy", SPDX NOASSERTION) → **copiar citando, solo para uso con APIs de Meta** (ver Cuidado)
- Estrellas / actualizado: 301 / 2026-07-23 (revisado 2026-12-19)
- Categoría / tarea: canal / T-V6
- Agregado por: vicente

## Qué hace
Ejemplos oficiales de Meta para WhatsApp Cloud API: webhook básico, mensajes interactivos (lista y botones), plantillas, multimedia, QR, y apps de muestra en Node, Python (Flask) y Java. Son ejemplos cortos, no una librería.

## Qué tomamos
- **T-V6:** forma exacta del JSON de mensaje interactivo tipo `list` (secciones con filas `id/title/description`, hasta 10 filas) para cuando una pregunta por rol tenga más de 3 opciones (botones admiten máx. 3). Ej.: "¿qué dotación hay hoy en P165? 6 / 8 / 12 / otra".
- **T-V6:** JSON de mensaje con plantilla (`type: template`) para el primer contacto fuera de la ventana de 24 h (avisos a jefatura).
- **T-V6:** subida/descarga de multimedia (`media-messages-js`) para recibir fotos como evidencia de terreno (Ignacio: eventos de terreno).
- **T-V6:** verificación GET del webhook (`hub.mode`, `hub.verify_token`, `hub.challenge`) — ya está en nuestro código.

## Archivos clave del repo
- `interactive-messages-js/list-and-button-basic/index.js`: objetos `list` y `button` completos.
- `send-messages-flight-app-python/message_helper.py`: envío a `graph.facebook.com/{VERSION}/{PHONE_NUMBER_ID}/messages`, texto y plantilla (Python).
- `media-messages-js/complete-app/controller/media.js`: subir y obtener medios.
- `message-templates-js/complete-app/controller/messageTemplates.js`: crear/listar plantillas.
- `signature-validation-with-webhooks-payloads/app.py`: validación `X-Hub-Signature-256` (con errores, ver abajo).
- `receive-webhook-js/handler.js`: recepción de webhook (serverless).

## Cómo lo usamos en nuestro código
- `whatsapp/odina_whatsapp.py`: ya tiene `payload_botones`, `payload_plantilla`, `firma_valida` y lectura de `button_reply`. Falta agregar `payload_lista` y lectura de `list_reply`, y descarga de medios (pendiente).

## Cuidado
- Licencia: permite usar, copiar, modificar y distribuir "para uso en conexión con los servicios y APIs de Facebook", sujeto a la Platform Policy y conservando el aviso de copyright. Nuestro uso (Cloud API) calza; citar "Copyright (c) Meta Platforms" si copiamos. El catálogo la marca "solo mirar" por ser SPDX desconocida; en la práctica se puede copiar para este fin.
- `signature-validation-with-webhooks-payloads/app.py` tiene bugs: usa el verify token como clave HMAC (debe ser el App Secret), compara sin tiempo constante y el `return 403` está fuera del `if`, así que rechaza todo. NO copiarlo; lo nuestro (`hmac.compare_digest` con app secret) está bien.
- Varios ejemplos usan API versions antiguas y dependencias Node (axios, express): solo tomamos la forma de los JSON.
