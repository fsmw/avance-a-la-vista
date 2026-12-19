import unittest
from dataclasses import replace
from datetime import timedelta

from experimento import separar, simular


class Pruebas(unittest.TestCase):
    def test_etiqueta_y_fuga(self):
        p = next(simular())
        puntual = replace(p, aceptacion=p.meta)
        tarde = replace(p, aceptacion=p.meta + timedelta(days=1))
        self.assertEqual((puntual.cumplida(), tarde.cumplida()), (1, 0))
        self.assertEqual(puntual.entradas(), tarde.entradas())

    def test_cortes(self):
        grupos = separar(list(simular()))
        vistas = set()
        for grupo in grupos:
            obras = {p.obra for p in grupo}
            self.assertTrue(vistas.isdisjoint(obras))
            vistas.update(obras)
            self.assertEqual({p.cumplida() for p in grupo}, {0, 1})
        for a, b in zip(grupos, grupos[1:]):
            self.assertLess(max(p.meta for p in a), min(p.emision for p in b))

    def test_repetible(self):
        self.assertEqual(list(simular()), list(simular()))
