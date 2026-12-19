"""Requisito explícito de las pruebas de integración del cierre DEMO-01."""
from unittest import SkipTest
from instalacion import faltantes

if faltantes():
    raise SkipTest("DEMO-01 incompleta. Instala el ZIP desde la pantalla de inicio para probar el motor.")
