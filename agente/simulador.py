"""Herramienta 05 · Simulación y recuperación (Arquitectura de agentes DEMO-01, Fernando 18-dic).

Para cada dotación: recalcula cuándo termina la partida, empuja la cadena de tareas que dependen
de ella hasta el hito de entrega y compara el costo de ESPERAR (días de atraso del hito × tarifa
diaria) con el de INTERVENIR (movilización + prima por pareja y día). Devuelve fechas, días de
atraso, costo adicional y ahorro neto por alternativa, con los supuestos a la vista.

Entradas (en este orden de prioridad):
  1. Archivos de la carpeta soporte/ del paquete de Fernando, si existen:
     supuestos_ruta.csv, ofertas_refuerzo.csv, tarifas_extension.csv.
  2. Si no existen, SUPUESTOS explícitos (los publicados en la guía DEMO-01) y la salida lo indica.
El rendimiento por persona se deriva del APU (jornadas por unidad) cuando no viene dado.

No lee control/curva_s.csv, acciones_correctivas.csv, reprogramacion.csv ni hitos_contractuales.csv:
esos archivos solo se usan en verificar() para comprobar el resultado al final.
Solo biblioteca estándar.
"""
from __future__ import annotations

import csv
import os
from dataclasses import dataclass, field, asdict
from datetime import date, timedelta
from math import ceil
from pathlib import Path

DATA_DIR = Path(os.environ.get("OBRA_DATA_DIR", Path(__file__).resolve().parents[1] / "datos" / "obra_sintetica"))
RESERVADOS = {"curva_s.csv", "acciones_correctivas.csv", "reprogramacion.csv", "hitos_contractuales.csv"}


@dataclass(frozen=True)
class Tramo:
    nombre: str
    duracion_dias: int


@dataclass(frozen=True)
class Oferta:
    alternativa: str
    parejas_adicionales: int
    movilizacion_clp: float
    prima_pareja_dia_clp: float


@dataclass
class Escenario:
    partida_id: str
    corte: date
    saldo: float
    unidad: str
    personas_base: int
    rend_persona_dia: float
    ruta: list[Tramo]
    hito_id: str
    entrega_objetivo: date
    costo_diario_atraso: float
    ofertas: list[Oferta]
    origen: dict = field(default_factory=dict)   # de dónde salió cada dato


@dataclass
class Alternativa:
    alternativa: str
    personas: int
    produccion_dia: float
    dias_trabajo: int
    fin_partida: date
    hitos: list[tuple[str, date]]
    entrega: date
    dias_atraso: int
    costo_medida: float
    costo_extension: float
    costo_adicional: float
    ahorro_neto: float = 0.0


# ------------------------------------------------------------------ cálculo
def simular(e: Escenario, oferta: Oferta | None) -> Alternativa:
    parejas = oferta.parejas_adicionales if oferta else 0
    personas = e.personas_base + 2 * parejas
    prod = personas * e.rend_persona_dia
    dias = ceil(round(e.saldo / prod, 9))
    inicio = e.corte + timedelta(days=1)
    fin = inicio + timedelta(days=dias - 1)
    hitos, t = [], fin
    for tramo in e.ruta:                                   # cada tramo empieza al día siguiente
        t = t + timedelta(days=tramo.duracion_dias)
        hitos.append((tramo.nombre, t))
    entrega = t
    atraso = max(0, (entrega - e.entrega_objetivo).days)
    medida = (oferta.movilizacion_clp + oferta.prima_pareja_dia_clp * parejas * dias) if oferta else 0.0
    ext = atraso * e.costo_diario_atraso
    return Alternativa(oferta.alternativa if oferta else f"Mantener {personas} personas", personas, prod, dias,
                       fin, hitos, entrega, atraso, medida, ext, medida + ext)


def comparar(e: Escenario) -> list[Alternativa]:
    base = simular(e, None)
    alts = [base] + [simular(e, o) for o in e.ofertas]
    for a in alts:
        a.ahorro_neto = base.costo_adicional - a.costo_adicional
    return alts


def recomendar(e: Escenario, alts: list[Alternativa]) -> dict:
    mejor = max(alts, key=lambda a: (a.ahorro_neto, -a.costo_medida))
    base = alts[0]
    holgura = (e.entrega_objetivo - base.hitos[-1][1]).days if base.dias_atraso == 0 else None
    if len(alts) == 1:
        texto = (f"Sin refuerzo la entrega se atrasa {base.dias_atraso} días (${base.costo_adicional:,.0f}). "
                 f"Faltan ofertas de refuerzo para comparar.")
        accion = f"Pedir a la administración cotización de 1 y 3 parejas adicionales para {e.partida_id}."
    elif mejor is base:
        texto = (f"Mantener la dotación: ninguna alternativa ahorra frente a esperar "
                 f"(atraso de entrega {base.dias_atraso} días).")
        accion = f"Registrar la decisión de no reforzar {e.partida_id} y revisar en el próximo corte."
    else:
        texto = (f"{mejor.alternativa}: entrega {mejor.entrega:%d-%m} ({mejor.dias_atraso} días de atraso) "
                 f"con costo adicional ${mejor.costo_adicional:,.0f}; ahorra ${mejor.ahorro_neto:,.0f} "
                 f"frente a mantener {base.personas} personas (entrega {base.entrega:%d-%m}, "
                 f"{base.dias_atraso} días × ${e.costo_diario_atraso:,.0f}).")
        accion = (f"Propuesta a la administración: {mejor.alternativa.lower()} en {e.partida_id} desde el "
                  f"{(e.corte + timedelta(days=1)):%d-%m}. Meta: terminar {mejor.fin_partida:%d-%m}. "
                  f"Responsable: administrador de obra. Decidir antes del inicio del turno.")
    return {"recomendacion": texto, "accion_para_aprobar": accion, "mejor": mejor.alternativa,
            "holgura_base_dias": holgura}


# ------------------------------------------------------------------ carga de datos
def _leer(p: Path) -> list[dict]:
    if p.name in RESERVADOS:
        raise PermissionError(f"{p.name} está reservado para verificar, no para calcular")
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _buscar(nombre: str) -> Path | None:
    for c in (DATA_DIR / "soporte" / nombre, DATA_DIR / nombre):
        if c.exists():
            return c
    return None


SUPUESTOS_GUIA = {
    # Publicados en "Guía de datos y agente DEMO-01" (Fernando): ruta P165 → entrega H05.
    "ruta": [("Fabricación", 90), ("P123 montaje", 27), ("Pruebas", 10), ("Recepción H05", 3)],
    "hito_id": "H05", "entrega_objetivo": "2030-08-31", "costo_diario_atraso": 450_000,
    "personas_base": 6,
}


def escenario_p165(ofertas: list[Oferta] | None = None) -> Escenario:
    """Arma el escenario de P165 desde los CSV; lo que falte se toma de SUPUESTOS_GUIA y se marca."""
    origen = {}
    obra = _leer(DATA_DIR / "obras.example.csv")[0]
    corte = date.fromisoformat(obra["corte"])
    ctl = next(r for r in _leer(DATA_DIR / "control_partidas.example.csv") if r["partida_id"] == "P165")
    part = next(r for r in _leer(DATA_DIR / "partidas.example.csv") if r["partida_id"] == "P165")
    saldo = float(ctl["cantidad_total"]) - float(ctl["avance_validado"])
    origen["saldo"] = "control_partidas.example.csv"
    mo = [r for r in _leer(DATA_DIR / "apu_detalle.example.csv") if r["partida_id"] == "P165" and r["tipo"] == "mano_obra"]
    jornadas_u = sum(float(r["coeficiente"]) for r in mo)
    rend = 1 / jornadas_u                      # unidades por persona-día
    origen["rendimiento"] = f"apu_detalle.example.csv ({jornadas_u:g} jornadas/{part['unidad']})"

    ruta_f, tarifas_f, ofertas_f = _buscar("supuestos_ruta.csv"), _buscar("tarifas_extension.csv"), _buscar("ofertas_refuerzo.csv")
    if ruta_f:
        ruta = [Tramo(r["tramo"], int(r["duracion_dias"])) for r in _leer(ruta_f)]
        origen["ruta"] = str(ruta_f.name)
    else:
        ruta = [Tramo(n, d) for n, d in SUPUESTOS_GUIA["ruta"]]
        origen["ruta"] = "SUPUESTO (guía DEMO-01)"
    if tarifas_f:
        t = _leer(tarifas_f)[0]
        hito, objetivo, tarifa = t["hito_id"], date.fromisoformat(t["entrega_objetivo"]), float(t["costo_diario_evitable_clp"])
        origen["tarifa"] = str(tarifas_f.name)
    else:
        hito, objetivo, tarifa = SUPUESTOS_GUIA["hito_id"], date.fromisoformat(SUPUESTOS_GUIA["entrega_objetivo"]), SUPUESTOS_GUIA["costo_diario_atraso"]
        origen["tarifa"] = "SUPUESTO (guía DEMO-01)"
    if ofertas is None:
        if ofertas_f:
            ofertas = [Oferta(r["alternativa"], int(r["parejas_adicionales"]), float(r["movilizacion_clp"]),
                              float(r["prima_pareja_dia_clp"])) for r in _leer(ofertas_f)]
            origen["ofertas"] = str(ofertas_f.name)
        else:
            ofertas = []
            origen["ofertas"] = "FALTA ofertas_refuerzo.csv: solo se calcula la alternativa sin refuerzo"
    else:
        origen["ofertas"] = "entregadas por quien llama"
    return Escenario("P165", corte, saldo, part["unidad"], SUPUESTOS_GUIA["personas_base"], rend, ruta,
                     hito, objetivo, tarifa, ofertas, origen)


# ------------------------------------------------------------------ verificación (solo al final)
def verificar(alts: list[Alternativa], ruta_resultados: Path) -> list[str]:
    """Compara con acciones_correctivas.csv de Fernando. Nunca se usa para calcular."""
    with open(ruta_resultados, encoding="utf-8") as f:
        esperado = list(csv.DictReader(f))
    dif = []
    for a, r in zip(alts, esperado):
        for campo, nuestro, suyo in (("entrega", a.entrega.isoformat(), r["entrega_proyectada"]),
                                     ("dias_atraso", a.dias_atraso, int(r["dias_atraso"])),
                                     ("costo_adicional", round(a.costo_adicional), round(float(r["costo_incremental_clp"]))),
                                     ("ahorro_neto", round(a.ahorro_neto), round(float(r["ahorro_neto_vs_sin_refuerzo_clp"])))):
            if nuestro != suyo:
                dif.append(f"{r['accion_id']} {campo}: nuestro {nuestro} vs esperado {suyo}")
    return dif


def informe(e: Escenario, alts: list[Alternativa]) -> str:
    r = recomendar(e, alts)
    l = [f"{e.partida_id} · saldo {e.saldo:g} {e.unidad} · corte {e.corte} · hito {e.hito_id} objetivo {e.entrega_objetivo}",
         "  Origen de los datos: " + "; ".join(f"{k}: {v}" for k, v in e.origen.items()),
         f"  {'Alternativa':<26}{'Pers.':>6}{'Días':>6}{'Fin':>8}{'Entrega':>9}{'Atraso':>8}{'Medida':>12}{'Adicional':>13}{'Ahorro':>12}"]
    for a in alts:
        l.append(f"  {a.alternativa:<26}{a.personas:>6}{a.dias_trabajo:>6}{format(a.fin_partida, '%d-%m'):>8}"
                 f"{format(a.entrega, '%d-%m'):>9}{a.dias_atraso:>8}{a.costo_medida:>12,.0f}{a.costo_adicional:>13,.0f}{a.ahorro_neto:>12,.0f}")
    l += [f"  RECOMENDACIÓN: {r['recomendacion']}", f"  ACCIÓN PARA APROBAR: {r['accion_para_aprobar']}"]
    return "\n".join(l)


if __name__ == "__main__":
    e = escenario_p165()
    print(informe(e, comparar(e)))
