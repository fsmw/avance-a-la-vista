"""Chat de terminal contra la misma API local que usa el navegador."""
import http.client
import json
import sys


def pedir(datos=None):
    con = http.client.HTTPConnection("127.0.0.1", 8765, timeout=150)
    try:
        if datos is None:
            con.request("GET", "/api/estado")
        else:
            con.request("POST", "/api/controller", json.dumps(datos),
                        {"Content-Type": "application/json"})
        res = con.getresponse()
        objeto = json.loads(res.read())
        if res.status != 200:
            raise ValueError(objeto["error"])
        return objeto
    finally:
        con.close()


def main():
    previas, ensayo = [], None
    print("OdinIA · Flash recibe las preguntas y datos sintéticos. Escribe /salir para terminar.")
    while True:
        try:
            pregunta = input("Tú > ").strip()
            if pregunta == "/salir":
                return
            if not pregunta:
                continue
            panel = pedir()
            if ensayo != panel["estado"]["ronda"]:
                previas = []
                ensayo = panel["estado"]["ronda"]
            r = pedir(dict(modo="chat", pregunta=pregunta, previas=previas[-6:], version=panel["version"]))
            previas.append(pregunta)
            for paso in r["pasos"]:
                print("Herramientas", json.dumps(paso, ensure_ascii=False))
            print("OdinIA >", r["texto"])
            print("Cálculo", r["operacion"], "· Cierre", r["version"])
            print("Proveedor", r["llamadas"])
        except (KeyboardInterrupt, EOFError):
            return
        except (ValueError, OSError, http.client.HTTPException) as error:
            print(error, file=sys.stderr)


if __name__ == "__main__":
    main()
