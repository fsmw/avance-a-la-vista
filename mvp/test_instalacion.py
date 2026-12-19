import base64
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch
import zipfile

import instalacion as app


class Instalacion(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.raiz = Path(tmp.name)
        for parche in (patch.multiple(app, ROOT=self.raiz, DESTINO=self.raiz/".local/demo-02",
                                      _servicio=None, _al_abrir=None),
                       patch.dict(os.environ,OBRA_DB=str(self.raiz/"estado.db"))):
            parche.start()
            self.addCleanup(parche.stop)

    def api(self, ruta, datos=None, codigo=200):
        estado,_,body,_ = app.responder("GET" if datos is None else "POST","/api/"+ruta,json.dumps(datos).encode())
        self.assertEqual(estado,codigo,body[:120])
        return json.loads(body)

    def test_sin_csv(self):
        app.preparar()
        with patch.object(app,"ROOT",Path(__file__).resolve().parent):
            estado,_,pagina,_=app.responder("GET","/")
            self.assertEqual(estado,200)
            self.assertIn(b"Configura tu obra",pagina)
        self.assertIn("datos/obras.example.csv",self.api("instalacion")["faltantes"])
        self.api("estado",codigo=503)
        self.api("instalacion",dict(paquete="xxx"),422)
        self.assertFalse(app.DESTINO.exists())

    def test_editar_ficha(self):
        ficha = self.api("ficha")
        ficha.update(nombre=" Proyecto uno ",ubicacion="Santiago")
        self.assertEqual(self.api("ficha",ficha)["revision"],1)
        self.api("ficha",ficha,422)
        self.assertEqual(self.api("ficha")["nombre"],"Proyecto uno")
        self.api("ficha",dict(ficha,revision=1,nombre=" "),422)
        self.api("ficha",dict(ficha,revision=1,corte="2030-01-01"),422)

    def test_paquete(self):
        b=io.BytesIO()
        with zipfile.ZipFile(b,"w") as z:
            z.writestr("Cerebro_Obra/datos/obras.csv","prueba")
            z.writestr("../../archivo.py","omitir")
        paquete=base64.b64encode(b.getvalue()).decode()
        self.api("instalacion",dict(paquete=paquete),422)
        self.assertFalse(app.DESTINO.exists())
        with patch.object(app,"ARCHIVOS",{"datos/obras.csv":"incompatible"}):
            self.api("instalacion",dict(paquete=paquete),422)
        self.assertFalse(app.DESTINO.exists())
        with patch.object(app,"ARCHIVOS",{"datos/obras.csv":hashlib.sha256(b"prueba").hexdigest()}):
            app.instalar(paquete)
            self.assertEqual(app.faltantes(),[])
            self.assertEqual([p.name for p in app.DESTINO.rglob("*") if p.is_file()],["obras.csv"])
        with patch.object(app,"_servicio",object()):
            self.api("instalacion",dict(paquete=paquete),409)
