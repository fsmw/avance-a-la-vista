"""Pruebas de la regla esperar vs intervenir con la obra sintética (DEMO-01, corte 2030-04-15).
Uso: OBRA_DATA_DIR=<carpeta con los *.example.csv> python3 -m unittest -v"""
import unittest

from agente.esperar_vs_intervenir import Obra, comparar


class Regla(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obra = Obra.cargar()

    def test_gasto_general_diario(self):
        self.assertAlmostEqual(self.obra.gg_diario, 149_313_158 / 243, places=0)

    def test_p160_confirmar_pendiente_no_comprar(self):
        c = comparar("P160", self.obra, personas=2, dias_espera_material=3)
        self.assertEqual(c.tipo_problema, "atraso_material")
        self.assertIn("120", c.accion_para_aprobar)
        self.assertIn("OC-001", c.accion_para_aprobar)
        self.assertIn("no comprar de nuevo", c.recomendacion)
        self.assertTrue(any("no sirve" in d for a in c.intervenir for d in a.detalle))  # reforzar no ayuda

    def test_p160_brecha_y_bloqueo(self):
        c = comparar("P160", self.obra, personas=2)
        self.assertIn("brecha 20 m2 = $663,060", c.hechos[0])
        self.assertTrue(any("quedan 30 m2 bloqueados" in h for h in c.hechos))

    def test_p066_sobrecosto_hundido_sin_urgencia(self):
        c = comparar("P066", self.obra)
        self.assertEqual(c.tipo_problema, "sobrecosto_precio")
        self.assertIn("No hay urgencia", c.recomendacion)
        self.assertTrue(any("OC-012" in h for h in c.hechos))

    def test_p165_ejecucion_con_reposicion_de_merma(self):
        c = comparar("P165", self.obra)
        self.assertEqual(c.tipo_problema, "atraso_ejecucion")
        self.assertIn("reposición", c.accion_para_aprobar)
        self.assertIn("$6,600,321", c.hechos[0])

    def test_supuestos_siempre_visibles(self):
        for pid in ("P160", "P165", "P066"):
            self.assertIn("tasa_financiera_mensual", comparar(pid, self.obra).supuestos)


if __name__ == "__main__":
    unittest.main()
