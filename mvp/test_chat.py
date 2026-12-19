import json
import unittest
from unittest.mock import patch

import gateway
import test_mvp


def simulacion(n):
    return dict(consultar=["S05"], personas=n, partida="P165")


def conclusion(n):
    return dict(texto="Cambio proyectado de {S05.neto}.", neto=n, fuentes=["S05"])


class Chat(unittest.TestCase):
    def setUp(self):
        self.app = test_mvp.Pruebas()
        self.app.setUp()
        self.addCleanup(self.app.doCleanups)

    def enviar(self, **kw):
        return self.app.req("controller", modo="chat", pregunta="¿Y si cambio el equipo?",
                            previas=["Revisa P165"], **kw)

    def test_comparacion(self):
        antes = self.app.req("estado")
        for n, neto in [(6,-880000), (12,800000), (8,0)]:
            with patch.object(gateway, "solicitar", side_effect=[simulacion(n), conclusion(neto)]) as llamar:
                r = self.enviar()
                self.assertEqual(r["operacion"]["motor"], neto)
                self.assertEqual(r["operacion"]["deepseek"], neto)
                contexto = json.loads(llamar.call_args.args[2])
                self.assertNotIn("neto", contexto["resultados"]["S05"])
                self.assertEqual(contexto["preguntas_anteriores"], ["Revisa P165"])
        self.assertEqual(antes,self.app.req("estado"))

    def test_cambio_de_ruta(self):
        self.app.aplicar("04_ruta.xlsx")
        with patch.object(gateway, "solicitar", side_effect=[simulacion(12)]+[conclusion(800000)]*4):
            self.enviar(code=422)

    def test_rechaza(self):
        for plan in [conclusion(900000), conclusion(True), dict(conclusion(800000),texto="Ahorras 99999"),
                     dict(conclusion(800000),fuentes=["inventado"]), dict(conclusion(800000),aprobar=True)]:
            with patch.object(gateway, "solicitar", side_effect=[simulacion(12)]+[plan]*4):
                self.enviar(code=422)
        with patch.object(gateway, "solicitar", side_effect=gateway.NoDisponible):
            self.enviar(code=422)

    def test_gemelos(self):
        self.app.accion("responder_gemelo", gemelo="bodega", partida="P165", clave="material",
                        respuesta="no", referencia="Folio-privado")
        roles = ["B03","R04","P02","T06","GRAIL"]
        planes = [dict(consultar=roles, partida="P165"), dict(texto="{B03.estado}", fuentes=roles, neto=None)]
        with patch.object(gateway,"solicitar",side_effect=planes) as llamar:
            r = self.enviar()
            self.assertEqual(r["texto"], "Bloqueado")
            self.assertNotIn("Folio-privado",str(llamar.call_args_list))

    def test_version(self):
        def cambio(*a,**kw):
            self.app.accion("dotacion",personas=12)
            return simulacion(12)
        with patch.object(gateway,"solicitar",side_effect=cambio) as llamar:
            self.enviar(version=0,code=409)
            llamar.assert_not_called()
            self.enviar(code=409)
            self.assertEqual(llamar.call_count,1)
