#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Renderiza las tablas Markdown de los dos certificados, sin copiar cifras a mano.

Lee `umbral_relativo.json` y `certificado_lema.json` y escribe en stdout:

  1. la tabla del certificado exhaustivo del lema,
  2. la tabla del experimento de compuertas sobre T2 (las tres familias juntas),
  3. el desglose por familia de las compuertas que deciden,
  4. la misma tabla para T1 (doblar sólo `L`),
  5. el diagnostico de promocion.

Uso: `python3.14 -B informe_umbral.py` y pegar la salida en los .md.
Sin red, sin float: los porcentajes salen de `exacto.d2` sobre `Fraction`.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from exacto import d2  # noqa: E402

VERDE, ROJO = "VERDE", "ROJO"


def pct(n, d):
    return "—" if not d else d2(Fraction(100 * n, d)).replace(".", ",") + " %"


def esc(t):
    """Escapa las barras de las etiquetas para que no rompan la tabla Markdown."""
    return t.replace("|", "\\|")


def cargar(nombre):
    return json.loads((AQUI / nombre).read_text(encoding="utf-8"))


# ------------------------------------------------------------------ lema
def tabla_lema(cert):
    out = ["| `n` | digrafos | fuertemente conexos | arcos revisados | puentes "
           "| fuente ≠ `[v]` | sumidero ≠ `[u]` | fuentes ≠ 1 | sumideros ≠ 1 |",
           "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k in sorted(cert["exhaustivo"], key=lambda s: int(s.split("=")[1])):
        r = cert["exhaustivo"][k]
        f = r["fallos"] if isinstance(r["fallos"], dict) else {}
        out.append(f"| {r['n']} | {r['digrafos']:,} | {r['fuertes']:,} "
                   f"| {r['arcos']:,} | {r['puentes']:,} "
                   f"| {f.get('fuente_no_es_cabeza', 0)} "
                   f"| {f.get('sumidero_no_es_cola', 0)} "
                   f"| {f.get('fuentes_multiples', 0)} "
                   f"| {f.get('sumideros_multiples', 0)} |")
    t = cert["totales"]
    out.append(f"| **total** | **{t['digrafos']:,}** | **{t['fuertes']:,}** "
               f"| **{t['arcos']:,}** | **{t['puentes']:,}** | 0 | 0 | 0 | 0 |")
    out.append("")
    out.append(f"Cortes T3 re-medidos con `geometria.py`: "
               f"{cert['t3_408']['cortes']} — fallos: `{cert['t3_408']['fallos']}`. "
               f"Veredicto: **{cert['veredicto']}**. "
               f"`sha256` del script: `{cert['sha256_script']}`.")
    return "\n".join(out)


# ------------------------------------------------------------------ umbral
def tabla_t2(sal):
    out = ["| compuerta | homogénea | filas rotas | `relay` | `regimen` | `lado` "
           "| `λ` | `cadena` | `fuentes` | `sumideros` | doblado roto "
           "| `M`≠2`M₀` | `dc`≠2`dc₀` | `C2`≠2`C₂₀` |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for f in sal["compuertas"]:
        t = f["total"]
        i, e = t["invariantes"], t["escala"]
        out.append(f"| `{esc(f['compuerta'])}` | {'sí' if f['homogenea'] else 'no'} "
                   f"| {t['firma_invariante']:,} "
                   f"({pct(t['firma_invariante'], t['cortes'])}) "
                   f"| {i['relay']:,} | {i['regimen']:,} | {i['lado']:,} "
                   f"| {i['lam']} | {i['cadena']} | {i['fuentes']} "
                   f"| {i['sumideros']} | {t['firma_escala']:,} "
                   f"| {e['M']:,} | {e['dc']:,} | {e['C2']:,} |")
    return "\n".join(out)


DECIDEN = ("|C|>=1", "|C|>=2", "|C|>=3", "|C|>=1/100|L|", "|C|>=1/20|L|",
           "|C|>=1/10|L|", "|C|>=1/4|L|", "|C|>=1/3|L|")


def tabla_por_familia(sal):
    familias = ("T3", "wheels_29", "pypi_90")
    out = ["| compuerta | " + " | ".join(fam for fam in familias) + " |",
           "|---|" + "---:|" * len(familias)]
    for f in sal["compuertas"]:
        if f["compuerta"] not in DECIDEN:
            continue
        celdas = []
        for fam in familias:
            r = f["por_familia"][fam]
            celdas.append(f"{r['firma_invariante']:,}/{r['cortes']:,} "
                          f"({pct(r['firma_invariante'], r['cortes'])})")
        out.append(f"| `{esc(f['compuerta'])}` | " + " | ".join(celdas) + " |")
    return "\n".join(out)


def tabla_t1(sal):
    out = ["| compuerta | cortes | filas rotas | `relay` cambia | `regimen` "
           "| `lado` | `M`≠2`M₀` | `dc`≠2`dc₀` | `C2`≠2`C₂₀` |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for f in sal["T1_bajo_compuerta"]:
        i, e = f["invariantes"], f["escala"]
        out.append(f"| `{esc(f['compuerta'])}` | {f['cortes']:,} "
                   f"| {f['firma_invariante']:,} | {i['relay']:,} "
                   f"| {i['regimen']:,} | {i['lado']:,} "
                   f"| {e['M']:,} | {e['dc']:,} | {e['C2']:,} |")
    return "\n".join(out)


def tabla_promocion(sal):
    out = ["| familia | cortes | con bloque unitario | interno | externo | rotas "
           "| rotas sin promoción |", "|---|---:|---:|---:|---:|---:|---:|"]
    for fam, d in sal["diagnostico_Abs2"].items():
        out.append(f"| {fam} | {d['cortes']:,} | {d['con_bloque_unitario']:,} "
                   f"| {d['con_bloque_unitario_interno']:,} "
                   f"| {d['con_bloque_unitario_externo']:,} "
                   f"| {d['rotas']:,} | {d['rotas_sin_promocion']} |")
    return "\n".join(out)


def tabla_testigos(sal):
    d = sal["diagnostico_Abs2"]["T3"]
    out = ["| campo | transición | cortes |", "|---|---|---:|"]
    for k, n in sorted(d["relay"].items()):
        out.append(f"| `relay` | `{k}` | {n:,} |")
    for k, n in sorted(d["regimen"].items()):
        out.append(f"| `regimen` | `{k}` | {n:,} |")
    for k, n in sorted(d["lado"].items()):
        out.append(f"| `lado` | `{k}` | {n:,} |")
    return "\n".join(out)


def tabla_t1_testigos(t1):
    out = ["| compuerta | filas rotas | `regimen` | `lado` | campos | escala |",
           "|---|---:|---|---|---|---|"]

    def fmt(d):
        return " · ".join(f"`{k}` {v}" for k, v in sorted(d.items())) or "—"

    for g, r in t1["resumen"].items():
        out.append(f"| `{esc(g)}` | {r['filas']} | {fmt(r['regimen'])} "
                   f"| {fmt(r['lado'])} | {fmt(r['campos'])} | {fmt(r['escala'])} |")
    return "\n".join(out)


def tabla_tasa(sal):
    familias = ("T3", "wheels_29", "pypi_90")
    out = ["| compuerta | " + " | ".join(f"relay {f}" for f in familias)
           + " | relay total | abanico | cadena |",
           "|---|" + "---:|" * (len(familias) + 3)]
    for f in sal["compuertas"]:
        celdas = [f"{f['por_familia'][fam]['relay']}/"
                  f"{f['por_familia'][fam]['cortes']}" for fam in familias]
        out.append(f"| `{esc(f['compuerta'])}` | " + " | ".join(celdas)
                   + f" | {f['relay']}/{f['cortes']} "
                     f"({pct(f['relay'], f['cortes'])}) "
                     f"| {pct(f['abanico'], f['cortes'])} "
                     f"| {pct(f['cadena'], f['cortes'])} |")
    return "\n".join(out)


def main():
    solo = sys.argv[sys.argv.index("--solo") + 1] if "--solo" in sys.argv else None
    cert = cargar("certificado_lema.json")
    bloques = {"LEMA": tabla_lema(cert)}
    if solo != "LEMA":
        umbral = cargar("umbral_relativo.json")
        e = umbral["estructura"]
        bloques["EQUIVARIANZA"] = (
            f"paquetes `{e['paquetes']}` · nodos `{e['nodos']:,}` · "
            f"SCC `{e['scc']:,}` · fallos `{e['fallos']}` · "
            f"veredicto **{e['veredicto']}**")
        bloques["T2"] = tabla_t2(umbral)
        bloques["POR_FAMILIA"] = tabla_por_familia(umbral)
        bloques["T1"] = tabla_t1(umbral)
        bloques["PROMOCION"] = tabla_promocion(umbral)
        bloques["TESTIGOS"] = tabla_testigos(umbral)
        if (AQUI / "t1_fugas.json").exists():
            bloques["T1_TESTIGOS"] = tabla_t1_testigos(cargar("t1_fugas.json"))
    if solo in (None, "TASA") and (AQUI / "tasa_relay.json").exists():
        bloques["TASA"] = tabla_tasa(cargar("tasa_relay.json"))
    for k, v in bloques.items():
        print(f"<!-- {k} -->")
        print(v)
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
