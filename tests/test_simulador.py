"""Pruebas del simulador (herramienta 05) con la obra sintética DEMO-01.
Las ofertas de refuerzo de estas pruebas son INVENTADAS para probar la lógica; las reales
vendrán de soporte/ofertas_refuerzo.csv. Uso: OBRA_DATA_DIR=<carpeta> python3 -m unittest -v"""
import unittest
from datetime import date
from pathlib import Path

from agente import simulador as s

OFERTAS_PRUEBA = [s.Oferta("Sumar 1 pareja", 1, 500_000, 50_000),
                  s.Oferta("Sumar 3 parejas", 3, 700_000, 60_000)]


class Simulador(unittest.TestCase):
    def setUp(self):
        self.e = s.escenario_p165(OFERTAS_PRUEBA)
        self.alts = s.comparar(self.e)

    def test_base_coincide_con_guia(self):
        b = self.alts[0]
        self.assertEqual((b.personas, b.dias_trabajo, b.fin_partida), (6, 16, date(2030, 5, 1)))
        self.assertEqual((b.entrega, b.dias_atraso, b.costo_adicional), (date(2030, 9, 8), 8, 3_600_000))

    def test_cadena_hasta_la_entrega(self):
        b = self.alts[0]
        self.assertEqual(b.hitos[0], ("Fabricación", date(2030, 7, 30)))
        self.assertEqual(b.hitos[-1][1], b.entrega)

    def test_refuerzos_mueven_la_entrega(self):
        _, a8, a12 = self.alts
        self.assertEqual((a8.personas, a8.dias_trabajo, a8.entrega, a8.dias_atraso), (8, 12, date(2030, 9, 4), 4))
        self.assertEqual((a12.personas, a12.dias_trabajo, a12.entrega, a12.dias_atraso), (12, 8, date(2030, 8, 31), 0))

    def test_costos_y_ahorro(self):
        _, a8, a12 = self.alts
        self.assertEqual(a8.costo_medida, 500_000 + 50_000 * 1 * 12)
        self.assertEqual(a12.costo_adicional, 700_000 + 60_000 * 3 * 8)
        self.assertEqual(a12.ahorro_neto, 3_600_000 - a12.costo_adicional)

    def test_recomienda_la_de_mayor_ahorro(self):
        r = s.recomendar(self.e, self.alts)
        self.assertEqual(r["mejor"], "Sumar 3 parejas")
        self.assertIn("P165", r["accion_para_aprobar"])

    def test_sin_ofertas_pide_cotizar(self):
        e = s.escenario_p165([])
        r = s.recomendar(e, s.comparar(e))
        self.assertIn("cotización", r["accion_para_aprobar"])

    def test_no_lee_archivos_reservados(self):
        with self.assertRaises(PermissionError):
            s._leer(Path("acciones_correctivas.csv"))


if __name__ == "__main__":
    unittest.main()
