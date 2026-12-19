"""Catálogo compartido de repos de referencia (Vicente + Ignacio, rama vicente-ignacio).

Una sola fuente de verdad: referencias/catalogo.csv. Cada repo tiene además una ficha en
referencias/fichas/<owner>__<repo>.md donde anotamos qué tomamos y para qué tarea.

Uso (cualquier persona o IA del equipo):
  python3 referencias/catalogo.py agregar OWNER/REPO --categoria front --tarea T-I1 --quien ignacio \
          --tomar "tarjetas Aprobar/Después" [--estado por_revisar]
  python3 referencias/catalogo.py estado OWNER/REPO usado --tomar "..."     # cambia estado / nota
  python3 referencias/catalogo.py listar [--categoria front] [--tarea T-V1]
  python3 referencias/catalogo.py indice                                    # regenera INDICE.md

'agregar' consulta GitHub con `gh` (estrellas, licencia, última actualización) para que los datos
no se escriban a mano. Solo biblioteca estándar + gh CLI.
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CSV = AQUI / "catalogo.csv"
FICHAS = AQUI / "fichas"
CAMPOS = ["repo", "url", "categoria", "licencia", "uso_licencia", "estrellas", "actualizado",
          "revisado", "quien", "tarea", "estado", "que_tomar"]
CATEGORIAS = {"agentes", "front", "datos", "vision", "bim", "planificacion", "costos", "canal", "otro"}
ESTADOS = ["por_revisar", "revisado", "usado", "descartado"]
LIBRES = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "MPL-2.0", "Unlicense"}
RESTRICTIVAS = {"GPL-2.0", "GPL-3.0", "AGPL-3.0", "LGPL-2.1", "LGPL-3.0"}


SPDX = {"mit": "MIT", "apache-2.0": "Apache-2.0", "bsd-2-clause": "BSD-2-Clause", "bsd-3-clause": "BSD-3-Clause",
        "isc": "ISC", "mpl-2.0": "MPL-2.0", "unlicense": "Unlicense", "gpl-2.0": "GPL-2.0", "gpl-3.0": "GPL-3.0",
        "agpl-3.0": "AGPL-3.0", "lgpl-2.1": "LGPL-2.1", "lgpl-3.0": "LGPL-3.0", "other": "otra (revisar)"}


def normalizar(lic: str) -> str:
    return SPDX.get(lic.lower(), lic) if lic else "sin licencia"


def uso_licencia(lic: str) -> str:
    lic = normalizar(lic)
    if lic in LIBRES:
        return "copiar citando"
    if lic in RESTRICTIVAS:
        return "solo inspirarse" if lic.startswith(("GPL", "AGPL")) else "usar como librería"
    return "solo mirar"                      # sin licencia, NOASSERTION, no comercial, etc.


def leer() -> list[dict]:
    if not CSV.exists():
        return []
    with open(CSV, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def guardar(filas: list[dict]) -> None:
    filas.sort(key=lambda r: (r["categoria"], -int(r["estrellas"] or 0)))
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows(filas)


def gh_info(repo: str) -> dict:
    out = subprocess.run(["gh", "repo", "view", repo, "--json",
                          "url,stargazerCount,licenseInfo,pushedAt,description"],
                         capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"No pude leer {repo} en GitHub: {out.stderr.strip()}")
    d = json.loads(out.stdout)
    return {"url": d["url"], "estrellas": str(d["stargazerCount"]),
            "licencia": normalizar((d.get("licenseInfo") or {}).get("key") or ""),
            "actualizado": (d.get("pushedAt") or "")[:10], "descripcion": d.get("description") or ""}


def ficha(repo: str, info: dict, a) -> Path:
    FICHAS.mkdir(exist_ok=True)
    p = FICHAS / (repo.replace("/", "__") + ".md")
    if not p.exists():
        p.write_text(f"""# {repo}

- URL: {info['url']}
- Licencia: {info['licencia']} → **{uso_licencia(info['licencia'])}**
- Estrellas / actualizado: {info['estrellas']} / {info['actualizado']} (revisado {date.today()})
- Categoría / tarea: {a.categoria} / {a.tarea or '-'}
- Agregado por: {a.quien}

## Qué hace
{info['descripcion'] or '(completar)'}

## Qué tomamos
{a.tomar or '(completar: patrón, pantalla, archivo o fórmula concreta)'}

## Archivos clave del repo
- (rutas que vale la pena leer)

## Cómo lo usamos en nuestro código
- (archivo nuestro donde se aplicó, o "pendiente")
""", encoding="utf-8")
    return p


def cmd_agregar(a) -> None:
    if a.categoria not in CATEGORIAS:
        sys.exit(f"Categoría inválida. Usa una de: {', '.join(sorted(CATEGORIAS))}")
    filas = leer()
    if any(r["repo"].lower() == a.repo.lower() for r in filas):
        sys.exit(f"{a.repo} ya está en el catálogo; usa 'estado' para actualizarlo.")
    info = gh_info(a.repo)
    filas.append({"repo": a.repo, "url": info["url"], "categoria": a.categoria, "licencia": info["licencia"],
                  "uso_licencia": uso_licencia(info["licencia"]), "estrellas": info["estrellas"],
                  "actualizado": info["actualizado"], "revisado": date.today().isoformat(), "quien": a.quien,
                  "tarea": a.tarea or "", "estado": a.estado, "que_tomar": a.tomar or ""})
    guardar(filas)
    p = ficha(a.repo, info, a)
    cmd_indice(None)
    print(f"Agregado {a.repo} ({info['licencia']} → {uso_licencia(info['licencia'])}). Ficha: {p.relative_to(AQUI.parent)}")


def cmd_estado(a) -> None:
    filas = leer()
    r = next((r for r in filas if r["repo"].lower() == a.repo.lower()), None)
    if not r:
        sys.exit(f"{a.repo} no está en el catálogo.")
    if a.estado not in ESTADOS:
        sys.exit(f"Estado inválido. Usa: {', '.join(ESTADOS)}")
    r["estado"] = a.estado
    if a.tomar:
        r["que_tomar"] = a.tomar
    if a.tarea:
        r["tarea"] = a.tarea
    guardar(filas)
    cmd_indice(None)
    print(f"{a.repo} → {a.estado}")


def cmd_listar(a) -> None:
    for r in leer():
        if (a.categoria and r["categoria"] != a.categoria) or (a.tarea and a.tarea not in r["tarea"]):
            continue
        print(f"[{r['estado']:<11}] {r['categoria']:<13} {r['repo']:<55} {r['licencia']:<12} {r['tarea']:<8} {r['que_tomar']}")


def cmd_indice(_a) -> None:
    filas = leer()
    l = ["# Índice del catálogo (generado por `catalogo.py indice`, no editar a mano)", "",
         f"{len(filas)} repos · " + " · ".join(f"{e}: {sum(r['estado'] == e for r in filas)}" for e in ESTADOS), ""]
    for cat in sorted({r["categoria"] for r in filas}):
        l += [f"## {cat}", "", "| Repo | Licencia | Uso | ★ | Tarea | Estado | Qué tomamos |", "|---|---|---|---|---|---|---|"]
        for r in (x for x in filas if x["categoria"] == cat):
            fich = "fichas/" + r["repo"].replace("/", "__") + ".md"
            l.append(f"| [{r['repo']}]({r['url']}) ([ficha]({fich})) | {r['licencia']} | {r['uso_licencia']} | "
                     f"{r['estrellas']} | {r['tarea']} | {r['estado']} | {r['que_tomar']} |")
        l.append("")
    (AQUI / "INDICE.md").write_text("\n".join(l), encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    ag = sp.add_parser("agregar")
    ag.add_argument("repo"); ag.add_argument("--categoria", required=True)
    ag.add_argument("--quien", required=True); ag.add_argument("--tarea", default="")
    ag.add_argument("--tomar", default=""); ag.add_argument("--estado", default="por_revisar", choices=ESTADOS)
    es = sp.add_parser("estado")
    es.add_argument("repo"); es.add_argument("estado"); es.add_argument("--tomar", default=""); es.add_argument("--tarea", default="")
    li = sp.add_parser("listar"); li.add_argument("--categoria"); li.add_argument("--tarea")
    sp.add_parser("indice")
    a = p.parse_args()
    {"agregar": cmd_agregar, "estado": cmd_estado, "listar": cmd_listar, "indice": cmd_indice}[a.cmd](a)


if __name__ == "__main__":
    main()
