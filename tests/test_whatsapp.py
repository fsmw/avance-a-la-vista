"""Pruebas del canal WhatsApp en modo simulado (sin red, sin credenciales)."""
import hashlib
import hmac
import importlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "whatsapp"))
os.environ.pop("WA_TOKEN", None)
import odina_whatsapp as w  # noqa: E402


def evento(msg):
    return {"entry": [{"changes": [{"value": {"messages": [msg]}}]}]}


class Canal(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        w.REGISTRO = Path(self.tmp.name) / "respuestas.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def test_firma(self):
        cuerpo = b'{"a":1}'
        f = "sha256=" + hmac.new(b"secreto", cuerpo, hashlib.sha256).hexdigest()
        self.assertTrue(w.firma_valida(cuerpo, f, "secreto"))
        self.assertFalse(w.firma_valida(cuerpo, "sha256=malo", "secreto"))

    def test_botones_tienen_id_de_pregunta(self):
        p = w.payload_botones("56911111111", "Q-TER-01", "¿Puede?")
        ids = [b["reply"]["id"] for b in p["interactive"]["action"]["buttons"]]
        self.assertEqual(ids, ["Q-TER-01|si", "Q-TER-01|no", "Q-TER-01|nose"])
        self.assertLessEqual(len(p["interactive"]["action"]["buttons"]), 3)   # límite de Meta

    def test_respuesta_boton_se_registra_una_vez(self):
        m = {"id": "wamid.1", "from": "56911111111", "type": "interactive", "timestamp": "1",
             "interactive": {"type": "button_reply", "button_reply": {"id": "Q-BOD-01|si", "title": "Sí"}}}
        out = w.procesar_evento(evento(m))
        self.assertEqual(len(out), 1)
        self.assertIn("Q-BOD-01", out[0]["text"]["body"])
        self.assertEqual(w.procesar_evento(evento(m)), [])                      # reintento de Meta: no duplica
        fila = json.loads(w.REGISTRO.read_text().splitlines()[0])
        self.assertEqual((fila["pregunta_id"], fila["respuesta"]), ("Q-BOD-01", "si"))

    def test_hola_responde_sin_cifras(self):
        m = {"id": "wamid.2", "from": "56922222222", "type": "text", "timestamp": "1", "text": {"body": "hola"}}
        out = w.procesar_evento(evento(m))
        self.assertIn("ODINA", out[0]["text"]["body"])


    def test_foto_se_extrae_y_responde(self):
        m = {"id": "wamid.3", "from": "56933333333", "type": "image", "timestamp": "1",
             "image": {"id": "MEDIA1", "mime_type": "image/jpeg", "caption": "losa piso 3"}}
        extr = w.extraer_mensajes(evento(m))[0]
        self.assertEqual((extr["media_id"], extr["mime"], extr["texto"]), ("MEDIA1", "image/jpeg", "losa piso 3"))
        avisos = []
        out = w.procesar_evento(evento(m), enviar=avisos.append)
        self.assertIn("analizando", avisos[0]["text"]["body"])
        self.assertEqual(len(out), 1)                                           # en modo simulado no llama a la red

    def test_foto_formato_no_soportado(self):
        self.assertIn("solo puedo analizar", w.analizar_foto(b"x", "application/pdf"))


    def test_motor_por_defecto(self):
        os.environ.pop("ANTHROPIC_API_KEY", None)
        self.assertIn(w.motor_fotos(), ("claude_code", "api"))
        os.environ["ANTHROPIC_API_KEY"] = "x"
        try:
            self.assertEqual(w.motor_fotos(), "api")
        finally:
            os.environ.pop("ANTHROPIC_API_KEY")

    def test_foto_de_numero_no_autorizado(self):
        original = w.roles
        w.roles = lambda: {"terreno": "56911111111"}
        try:
            m = {"id": "wamid.9", "from": "56999999999", "type": "image", "timestamp": "1",
                 "image": {"id": "M9", "mime_type": "image/jpeg"}}
            out = w.procesar_evento(evento(m))
            self.assertIn("autorizados", out[0]["text"]["body"])
        finally:
            w.roles = original


    def test_kapso_firma_hex_sin_prefijo(self):
        cuerpo = b'{"message":{}}'
        f = hmac.new(b"sk", cuerpo, hashlib.sha256).hexdigest()
        self.assertTrue(w.firma_kapso_valida(cuerpo, f, "sk"))
        self.assertFalse(w.firma_kapso_valida(cuerpo, "sha256=" + f, "sk"))

    def test_kapso_texto_e_imagen(self):
        texto = {"message": {"id": "wamid.K1", "type": "text", "from": "56911111111", "text": {"body": "hola"},
                             "kapso": {"direction": "inbound"}}, "conversation": {}, "phone_number_id": "1"}
        img = {"message": {"id": "wamid.K2", "type": "image", "image": {"id": "M", "caption": "muro"},
                           "kapso": {"direction": "inbound", "media_url": "https://api.kapso.ai/media/x",
                                     "media_data": {"content_type": "image/png"}}},
               "conversation": {"phone_number": "+56922222222"}}
        a = w.extraer_mensajes(texto)[0]
        self.assertEqual((a["de"], a["texto"]), ("56911111111", "hola"))
        b = w.extraer_mensajes(img)[0]
        self.assertEqual((b["de"], b["mime"], b["texto"], b["media_url"]),
                         ("56922222222", "image/png", "muro", "https://api.kapso.ai/media/x"))

    def test_kapso_lote(self):
        lote = {"type": "whatsapp.message.received", "batch": True, "data": [
            {"message": {"id": "a", "type": "text", "from": "1", "text": {"body": "x"}}},
            {"message": {"id": "b", "type": "text", "from": "1", "text": {"body": "y"}, "kapso": {"direction": "outbound"}}}]}
        self.assertEqual([m["id"] for m in w.extraer_mensajes(lote)], ["a"])


if __name__ == "__main__":
    unittest.main()
