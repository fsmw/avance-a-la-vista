"""Regla: antes de recomendar, comparar el costo de ESPERAR con el costo de INTERVENIR.

Pedido en "Curva S y decisiones de obra" (Fernando, 18-dic): "Comparar el costo adicional de
esperar con el de intervenir y asumir los días de demora restantes".

Python calcula; el agente solo explica. Todo dato que no viene de las tablas es un SUPUESTO
explícito (ver Supuestos) y aparece en la salida para que la jefatura lo revise o lo cambie.
Solo biblioteca estándar. Datos: carpeta Obra_sintetica_CSV (archivos *.example.csv).
"""
from __future__ import annotations

import csv
import os
from dataclasses import dataclass, field, asdict
from datetime import date, timedelta
from math import ceil
from pathlib import Path

DATA_DIR = Path(os.environ.get("OBRA_DATA_DIR", Path(__file__).resolve().parents[1] / "datos" / "obra_sintetica"))


@dataclass(frozen=True)
class Supuestos:
    """Valores que NO están en los datos. Se muestran siempre junto a la recomendación."""
    tasa_financiera_mensual: float = 0.01   # costo de cobrar más tarde lo atrasado
    recargo_refuerzo: float = 0.20          # horas extra/traslado al reforzar, sobre la mano de obra restante
    recargo_compra_urgente: float = 0.20    # sobreprecio de comprar el faltante a otro proveedor de inmediato
    gg_se_traspasan_al_atraso: bool = True  # si el atraso supera la holgura, se carga el gasto general diario


def _leer(nombre: str) -> list[dict]:
    with open(DATA_DIR / f"{nombre}.example.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _d(s: str) -> date:
    return date.fromisoformat(s)


@dataclass
class Obra:
    corte: date
    termino: date
    gg_diario: float
    partidas: dict
    programa: dict
    control: dict
    apu_det: list
    cuadrillas: dict
    reposicion: list
    oc_det: list
    ocs: dict

    @classmethod
    def cargar(cls) -> "Obra":
        o = _leer("obras")[0]
        inicio, termino = _d(o["fecha_inicio"]), _d(o["termino_plan"])
        dias = (termino - inicio).days + 1
        return cls(
            corte=_d(o["corte"]), termino=termino,
            gg_diario=float(o["gg_clp"]) / dias,
            partidas={r["partida_id"]: r for r in _leer("partidas")},
            programa={r["partida_id"]: r for r in _leer("programa")},
            control={r["partida_id"]: r for r in _leer("control_partidas")},
            apu_det=_leer("apu_detalle"),
            cuadrillas={r["equipo_id"]: r for r in _leer("cuadrillas")},
            reposicion=_leer("reposicion"),
            oc_det=_leer("oc_detalle"),
            ocs={r["orden_id"]: r for r in _leer("ordenes_compra")},
        )

    def sucesoras(self, pid: str) -> list[dict]:
        return [p for p in self.programa.values() if p["predecesora_id"] == pid]


@dataclass
class Alternativa:
    nombre: str
    dias_para_terminar: float | None
    costo_clp: float
    detalle: list[str]


@dataclass
class Comparacion:
    partida_id: str
    actividad: str
    tipo_problema: str                  # atraso_material | atraso_ejecucion | sobrecosto_precio | sin_problema
    hechos: list[str]
    esperar: Alternativa
    intervenir: list[Alternativa]
    recomendacion: str
    accion_para_aprobar: str
    supuestos: dict = field(default_factory=dict)


def _mano_de_obra(obra: Obra, pid: str) -> tuple[float, float]:
    """(jornadas por unidad, costo por jornada promedio) desde el APU."""
    mo = [r for r in obra.apu_det if r["partida_id"] == pid and r["tipo"] == "mano_obra"]
    jornadas = sum(float(r["coeficiente"]) for r in mo)
    costo = sum(float(r["parcial_clp"]) for r in mo)
    return jornadas, (costo / jornadas if jornadas else 0.0)


def _holgura(obra: Obra, pid: str, fin_estimado: date) -> tuple[int, str]:
    """Días entre el término estimado y el inicio de la sucesora (o el término de obra si no hay)."""
    suc = obra.sucesoras(pid)
    if suc:
        primera = min(suc, key=lambda p: p["inicio"])
        return (_d(primera["inicio"]) - fin_estimado).days - 1, f"{primera['partida_id']} (inicia {primera['inicio']})"
    return (obra.termino - fin_estimado).days, f"término de obra ({obra.termino.isoformat()})"


def _costo_atraso(obra: Obra, s: Supuestos, valor_pendiente: float, dias: float, holgura: int) -> tuple[float, list[str]]:
    fin = valor_pendiente * s.tasa_financiera_mensual * dias / 30
    det = [f"cobro diferido de ${valor_pendiente:,.0f} por {dias:.1f} días = ${fin:,.0f} (SUPUESTO tasa {s.tasa_financiera_mensual:.0%}/mes)"]
    exceso = max(0.0, dias - max(holgura, 0))
    gg = exceso * obra.gg_diario if s.gg_se_traspasan_al_atraso else 0.0
    det.append(f"supera la holgura en {exceso:.1f} días → gasto general ${gg:,.0f}" if exceso
               else f"no supera la holgura ({holgura} días) → sin gasto general adicional")
    return fin + gg, det


def _plazo_tipico_oc(obra: Obra) -> int:
    """Días típicos entre emisión y fecha prometida de una OC (mediana de los datos)."""
    d = sorted((_d(o["fecha_prometida"]) - _d(o["fecha"])).days for o in obra.ocs.values())
    return d[len(d) // 2] if d else 7


def comparar(pid: str, obra: Obra | None = None, s: Supuestos | None = None,
             personas: int | None = None, dias_espera_material: int = 0) -> Comparacion:
    obra, s = obra or Obra.cargar(), s or Supuestos()
    p, ctl, prog = obra.partidas[pid], obra.control[pid], obra.programa[pid]
    unidad = p["unidad"]
    total, plan, val = float(ctl["cantidad_total"]), float(ctl["plan_acumulado"]), float(ctl["avance_validado"])
    restante, brecha = total - val, max(plan - val, 0.0)
    costo_u = float(next(a for a in _leer("apu") if a["partida_id"] == pid)["costo_directo_unitario_clp"])
    jor_u, costo_jor = _mano_de_obra(obra, pid)
    dot = int(obra.cuadrillas[prog["equipo_id"]]["dotacion"])
    pers = personas or dot
    rend = pers / jor_u if jor_u else 0.0                         # unidades por día
    hechos = [f"{pid} {p['actividad']}: {val:g}/{total:g} {unidad} validados; plan al corte {plan:g}; "
              f"brecha {brecha:g} {unidad} = ${brecha * costo_u:,.0f} a costo directo",
              f"Cuadrilla {prog['equipo_id']} ({dot} personas); se asignan {pers}; rendimiento {rend:.2f} {unidad}/día "
              f"({jor_u:g} jornadas/{unidad} según APU)"]
    sup = asdict(s)

    # --- Sobrecosto de precio (partida terminada o sin brecha física) ---
    sobre = []
    for l in obra.oc_det:
        if l["partida_id"] != pid:
            continue
        apu = next((a for a in obra.apu_det if a["recurso_id"] == l["recurso_id"]), None)
        if apu and float(l["precio_clp"]) > float(apu["precio_unitario_clp"]):
            dif = (float(l["precio_clp"]) - float(apu["precio_unitario_clp"])) * float(l["cantidad"])
            futuras = sum(float(a["cantidad_teorica"]) for a in obra.apu_det
                          if a["producto_id"] == l["producto_id"] and a["partida_id"] != pid)
            sobre.append((l, apu, dif, futuras))
    if restante <= 0:
        incurrido = sum(x[2] for x in sobre)
        futuras = sum(x[3] for x in sobre)
        if not sobre:
            return Comparacion(pid, p["actividad"], "sin_problema", hechos,
                               Alternativa("esperar", 0, 0, []), [], "Sin acción: partida terminada y sin sobrecosto.", "", sup)
        l, apu = sobre[0][0], sobre[0][1]
        hechos.append(f"{l['orden_id']}: {apu['nombre']} a ${float(l['precio_clp']):,.0f} vs APU ${float(apu['precio_unitario_clp']):,.0f} "
                      f"→ sobrecosto ya pagado ${incurrido:,.0f}")
        esperar = Alternativa("no hacer nada", 0, futuras * 0, [
            f"el sobrecosto de ${incurrido:,.0f} ya ocurrió (costo hundido)",
            f"compras futuras del mismo producto en otras partidas: {futuras:g} → exposición adicional $0" if not futuras
            else f"compras futuras: {futuras:g} unidades expuestas al mismo sobreprecio"])
        intervenir = [Alternativa("pedir cotización alternativa antes de la próxima compra", 0, 0,
                                  ["costo de cotizar ≈ $0; protege compras futuras"])]
        rec = ("No hay urgencia: el sobrecosto ya está pagado y este producto no se vuelve a comprar en la obra. "
               "Registrar la desviación y exigir cotización alternativa al proveedor en la próxima compra.")
        return Comparacion(pid, p["actividad"], "sobrecosto_precio", hechos, esperar, intervenir, rec,
                           f"Nota a administración: revisar precio de {l['orden_id']} y vale asociado antes de la siguiente compra.", sup)

    # --- Restricción de material ---
    falt = [r for r in obra.reposicion if r["partida_id"] == pid and float(r["faltante_al_corte"]) > 0]
    falt_mat = []
    for r in falt:
        apu = next(a for a in obra.apu_det if a["recurso_id"] == r["recurso_id"])
        disp = float(r["saldo_bodega"]) + float(r["saldo_terreno"])
        unidades_posibles = disp / float(apu["coeficiente"])
        if unidades_posibles < restante:
            falt_mat.append((r, apu, unidades_posibles))

    valor_restante = restante * costo_u
    dias_trabajo = restante / rend if rend else float("inf")

    # Faltantes sin nada pendiente de recepción (p.ej. merma): si un pedido normal llega antes
    # de que se acabe el material, no bloquea hoy; se deja el pedido de reposición y se sigue.
    lead = _plazo_tipico_oc(obra)
    reposiciones = []
    for r, apu, posibles in list(falt_mat):
        if float(r["pendiente_de_recepcion"]) == 0:
            dias_hasta_quiebre = posibles / rend if rend else 0
            if lead <= dias_hasta_quiebre:
                cant = float(apu["coeficiente"]) * (restante - posibles)
                reposiciones.append(f"pedido de reposición de {cant:.2f} {apu['unidad']} de {apu['nombre'].lower()} "
                                    f"(alcanza {dias_hasta_quiebre:.1f} días; una OC tarda ~{lead} días)")
                hechos.append(f"Faltante de {apu['nombre']} sin pedido ({cant:.2f} {apu['unidad']}, probable merma): "
                              f"no bloquea hoy porque el disponible alcanza {dias_hasta_quiebre:.1f} días y una OC tarda ~{lead}.")
                falt_mat.remove((r, apu, posibles))

    if falt_mat:
        r, apu, posibles = min(falt_mat, key=lambda x: x[2])
        bloqueado = restante - posibles
        pend = float(r["pendiente_de_recepcion"])
        linea = next((l for l in obra.oc_det if l["recurso_id"] == r["recurso_id"]), None)
        oc = obra.ocs.get(linea["orden_id"]) if linea else None
        hechos.append(f"Material limitante: {apu['nombre']} ({r['recurso_id']}). Disponible alcanza para {posibles:g} {unidad}; "
                      f"quedan {bloqueado:g} {unidad} bloqueados (${bloqueado * costo_u:,.0f}). "
                      f"Pendiente de recepción: {pend:g} {apu['unidad']}"
                      + (f" en {oc['orden_id']} (prometida {oc['fecha_prometida']}, estado {oc['estado']})" if oc else ""))
        dias_esp = dias_espera_material
        fin_esperar = obra.corte + timedelta(days=ceil(dias_esp + dias_trabajo))
        hol, contra = _holgura(obra, pid, fin_esperar)
        c_esp, det_esp = _costo_atraso(obra, s, bloqueado * costo_u, dias_esp, hol)
        esperar = Alternativa(f"esperar el despacho pendiente ({dias_esp} días)", dias_esp + dias_trabajo, c_esp,
                              det_esp + [f"holgura contra {contra}: {hol} días"])
        faltante_valor = (float(apu["coeficiente"]) * bloqueado) * float(apu["precio_unitario_clp"])
        urg = faltante_valor * s.recargo_compra_urgente
        intervenir = [
            Alternativa("comprar el faltante a otro proveedor hoy", dias_trabajo, urg,
                        [f"sobreprecio {s.recargo_compra_urgente:.0%} sobre ${faltante_valor:,.0f} = ${urg:,.0f} (SUPUESTO)",
                         f"riesgo: duplicar la compra si {pend:g} {apu['unidad']} siguen pendientes en la OC"]),
            Alternativa("reforzar la cuadrilla", None, float("nan"),
                        ["no sirve: la restricción es el material, no la gente"]),
        ]
        mejor = min([esperar, intervenir[0]], key=lambda a: a.costo_clp)
        if mejor is esperar:
            rec = (f"Esperar el despacho cuesta ${c_esp:,.0f} frente a ${urg:,.0f} de comprar de urgencia: conviene "
                   f"confirmar los {pend:g} pendientes con el proveedor y no comprar de nuevo. Usar ahora el material disponible.")
        else:
            rec = (f"Comprar de urgencia (${urg:,.0f}) sale más barato que esperar (${c_esp:,.0f}): "
                   f"pedir aprobación para comprar el faltante y cancelar el saldo de la OC.")
        accion = (f"Borrador a proveedor de {oc['orden_id'] if oc else 'la OC'}: confirmar fecha de despacho de "
                  f"{pend:g} {apu['unidad']} de {apu['nombre'].lower()}. Responsable: compras. Revisar en 24 h.")
        return Comparacion(pid, p["actividad"], "atraso_material", hechos, esperar, intervenir, rec, accion, sup)

    # --- Restricción de ejecución (hay material, falta avance) ---
    fin_actual = obra.corte + timedelta(days=ceil(dias_trabajo))
    hol, contra = _holgura(obra, pid, fin_actual)
    atraso_vs_plan = max(0, (fin_actual - _d(prog["fin"])).days)
    c_esp, det_esp = _costo_atraso(obra, s, brecha * costo_u, dias_trabajo, hol)
    esperar = Alternativa(f"seguir con {pers} personas", dias_trabajo, c_esp,
                          det_esp + [f"termina ~{fin_actual.isoformat()} ({atraso_vs_plan} días después del fin programado {prog['fin']})",
                                     f"holgura contra {contra}: {hol} días"])
    pers2 = pers * 2
    dias2 = restante / (pers2 / jor_u)
    c_mo_rest = restante * jor_u * costo_jor
    recargo = c_mo_rest * s.recargo_refuerzo
    fin2 = obra.corte + timedelta(days=ceil(dias2))
    hol2, _ = _holgura(obra, pid, fin2)
    c_fin2, det2 = _costo_atraso(obra, s, brecha * costo_u, dias2, hol2)
    refuerzo = Alternativa(f"reforzar a {pers2} personas", dias2, recargo + c_fin2,
                           [f"recargo {s.recargo_refuerzo:.0%} sobre mano de obra restante ${c_mo_rest:,.0f} = ${recargo:,.0f} (SUPUESTO)"] + det2)
    mejor = min([esperar, refuerzo], key=lambda a: a.costo_clp)
    if mejor is esperar:
        rec = (f"Seguir sin reforzar: esperar cuesta ${c_esp:,.0f} y reforzar ${refuerzo.costo_clp:,.0f}. "
               f"La brecha es grande en pesos, pero {'no traba otras partidas ni el término de la obra' if hol >= 0 else 'ya compromete lo que viene después'}; "
               f"priorizar la cuadrilla donde el atraso sí traba a otros.")
    else:
        rec = (f"Reforzar: cuesta ${refuerzo.costo_clp:,.0f} y evita ${c_esp:,.0f} de esperar "
               f"(ahorro ${c_esp - refuerzo.costo_clp:,.0f}).")
    accion = (f"Tarea a {prog['equipo_id']}: {'mantener dotación y fijar meta diaria de ' + format(rend, '.1f') + ' ' + unidad if mejor is esperar else 'sumar ' + str(pers2 - pers) + ' personas'} "
              f"en {pid}. Responsable: jefe de obra. Revisar avance en 48 h.")
    if reposiciones:
        accion += " Además: " + "; ".join(reposiciones) + ". Responsable: bodega."
    return Comparacion(pid, p["actividad"], "atraso_ejecucion", hechos, esperar, [refuerzo], rec, accion, sup)


def informe(c: Comparacion) -> str:
    f = lambda a: (f"   - {a.nombre}: " + (f"{a.dias_para_terminar:.1f} días, " if a.dias_para_terminar is not None else "")
                   + (f"${a.costo_clp:,.0f}" if a.costo_clp == a.costo_clp else "no aplica")
                   + "".join(f"\n       · {d}" for d in a.detalle))
    out = [f"[{c.partida_id}] {c.actividad} — {c.tipo_problema}"] + [f"  {h}" for h in c.hechos]
    out += ["  ESPERAR:", f(c.esperar), "  INTERVENIR:"] + [f(a) for a in c.intervenir]
    out += [f"  RECOMENDACIÓN: {c.recomendacion}", f"  ACCIÓN PARA APROBAR: {c.accion_para_aprobar}"]
    return "\n".join(out)


if __name__ == "__main__":
    obra = Obra.cargar()
    print(f"Corte {obra.corte} · gasto general diario ${obra.gg_diario:,.0f} · DATOS SINTÉTICOS\n")
    for pid, kw in (("P165", {}), ("P066", {}), ("P160", {"personas": 2, "dias_espera_material": 3})):
        print(informe(comparar(pid, obra, **kw)), "\n")
    print("Supuestos:", asdict(Supuestos()))
