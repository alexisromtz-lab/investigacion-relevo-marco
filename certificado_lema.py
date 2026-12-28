#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Certificado del lema `arco -> fuente/sumidero unicos` (corte M1).

Lema (MARCO.md §1). Sea `L` fuertemente conexo y `e = (u,v)` uno cualquiera de
sus arcos. Entonces la condensacion de `L-e` tiene exactamente una fuente, el
bloque de `v`, y exactamente un sumidero, el bloque de `u`. El caso que mide P3
es el de los puentes (`u` sin alcanzar `v` en `L-e`), pero el enunciado no
necesita esa hipotesis: se certifican TODOS los arcos y ademas se cuenta
cuantos son puentes.

Este script lo verifica de dos formas independientes:

  1. Exhaustivo, `n = 2..5`: TODOS los digrafos fuertemente conexos sobre `n`
     vertices, con una implementacion propia (clausura transitiva por mascaras
     de bits, sin Tarjan, sin diccionarios, sin el codigo de la medida). Cuenta
     arcos y compara identidades de bloque (los puentes se cuentan aparte).
  2. `T3`, 408 cortes: los mismos bucles pero con `geometria.scc_ids` y
     `geometria.condensacion`, que es el codigo real de la medida. Si el lema
     fallara en el instrumento, aqui se veria.

Salida: `certificado_lema.json`. Sin red, sin float, sin reloj.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))


# ------------------------------------------------------- implementacion propia
def clausura(out, n):
    """Clausura transitiva por mascaras de bits (sin recursion, sin dicts)."""
    R = list(out)
    for _ in range(n):
        nuevo = list(R)
        for i in range(n):
            m, acc = R[i], R[i]
            while m:
                b = m & -m
                acc |= R[b.bit_length() - 1]
                m ^= b
            nuevo[i] = acc
        if nuevo == R:
            break
        R = nuevo
    # cierre reflexivo: un vertice siempre se alcanza a si mismo (longitud 0).
    # Sin esto, los bloques unitarios de L-e no entrarian en ninguna clase.
    return [R[i] | (1 << i) for i in range(n)]


def particion(R, n):
    """SCC a partir de alcanzabilidad mutua: comp[i] = indice del bloque."""
    comp = [-1] * n
    n_bloques = 0
    for i in range(n):
        if comp[i] >= 0:
            continue
        for j in range(n):
            if (R[i] >> j) & 1 and (R[j] >> i) & 1:
                comp[j] = n_bloques
        assert comp[i] == n_bloques      # R es reflexiva
        n_bloques += 1
    return comp, n_bloques


def revisar_n(n):
    """Todos los digrafos fuertemente conexos sobre n vertices."""
    arcos = [(a, b) for a in range(n) for b in range(n) if a != b]
    m_arcos = len(arcos)
    fuertes = puentes = arcos_revisados = 0
    fallos = Counter()
    for mask in range(1 << m_arcos):
        out = [0] * n
        m, k = mask, 0
        while m:
            if m & 1:
                a, b = arcos[k]
                out[a] |= 1 << b
            m >>= 1
            k += 1
        R = clausura(out, n)
        lleno = (1 << n) - 1
        if any(r != lleno for r in R):
            continue
        fuertes += 1
        for (u, v) in arcos:
            if not (out[u] >> v) & 1:
                continue
            out2 = list(out)
            out2[u] &= ~(1 << v)
            R2 = clausura(out2, n)
            arcos_revisados += 1
            if not (R2[u] >> v) & 1:      # v ya no alcanzable: e es puente
                puentes += 1
            comp, nb = particion(R2, n)
            salida = [set() for _ in range(nb)]
            grado = [0] * nb
            for a in range(n):
                m = out2[a]
                while m:
                    b = m & -m
                    w = b.bit_length() - 1
                    m ^= b
                    ca, cw = comp[a], comp[w]
                    if ca != cw and cw not in salida[ca]:
                        salida[ca].add(cw)
                        grado[cw] += 1
            fuentes = [c for c in range(nb) if grado[c] == 0]
            sumideros = [c for c in range(nb) if not salida[c]]
            if len(fuentes) != 1:
                fallos["fuentes_multiples"] += 1
            elif fuentes[0] != comp[v]:
                fallos["fuente_no_es_cabeza"] += 1
            if len(sumideros) != 1:
                fallos["sumideros_multiples"] += 1
            elif sumideros[0] != comp[u]:
                fallos["sumidero_no_es_cola"] += 1
    return {"n": n, "digrafos": 1 << m_arcos, "fuertes": fuertes,
            "arcos": arcos_revisados, "puentes": puentes,
            "fallos": {k: v for k, v in fallos.items() if v} or "NINGUNO"}


# ------------------------------------------------------- mismo lema, instrumento T3
def revisar_t3():
    """408 cortes con `geometria`, el codigo real de la medida."""
    import geometria as geo
    import marco
    datos = json.loads((marco.T3 / "datos" / "grafos_t3.json").read_text())
    total = 0
    fallos = Counter()
    for pkg, p in sorted(datos["paquetes"].items()):
        nodos, aristas = p["nodos"], marco.aristas_de(p)
        g, aL = marco.preparar(nodos, aristas)
        for x in sorted(g["ln"]):
            for y, k_e in sorted(aL.get(x, ())):
                if geo.alcanza(aL, x, y, k_e):
                    continue
                total += 1
                comp2, n2 = geo.scc_ids(g["ln"], aL, salto=k_e)
                salida, grado = geo.condensacion(g["ln"], aL, comp2, n2, k_e)
                fuentes = [c for c in range(n2) if grado[c] == 0]
                sumideros = [c for c in range(n2) if not salida[c]]
                if fuentes != [comp2[y]]:
                    fallos["fuente"] += 1
                if sumideros != [comp2[x]]:
                    fallos["sumidero"] += 1
    return {"cortes": total,
            "fallos": {k: v for k, v in fallos.items() if v} or "NINGUNO"}


def main() -> int:
    n_max = 5
    if "--n" in sys.argv:
        n_max = int(sys.argv[sys.argv.index("--n") + 1])

    filas = []
    for n in range(2, n_max + 1):
        r = revisar_n(n)
        filas.append(r)
        print(f"n={n}: grafos={r['digrafos']:9d} fuertes={r['fuertes']:9d} "
              f"arcos={r['arcos']:9d} puentes={r['puentes']:9d} "
              f"fallos={r['fallos']}", flush=True)

    t3 = {"cortes": 0, "fallos": "NO_EJECUTADO"}
    if "--sin-t3" not in sys.argv:
        t3 = revisar_t3()
        print(f"T3: cortes={t3['cortes']} fallos={t3['fallos']}", flush=True)

    def _n(d):
        return sum(d.values()) if isinstance(d, dict) else 0

    fallos = sum(_n(r["fallos"]) for r in filas) + _n(t3["fallos"])
    salida = {
        "lema": ("L fuertemente conexo, e=(u,v) con u sin alcanzar v en L-e => "
                 "Cond(L-e) tiene una sola fuente, bloque(v), y un solo "
                 "sumidero, bloque(u)"),
        "exhaustivo": {f"n={r['n']}": r for r in filas},
        "totales": {"digrafos": sum(r["digrafos"] for r in filas),
                    "fuertes": sum(r["fuertes"] for r in filas),
                    "arcos": sum(r["arcos"] for r in filas),
                    "puentes": sum(r["puentes"] for r in filas)},
        "t3_408": t3,
        "sha256_script": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "veredicto": "VERDE" if fallos == 0 else "ROJO",
    }
    (AQUI / "certificado_lema.json").write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print(f"\nTOTAL arcos={salida['totales']['arcos']} "
          f"puentes={salida['totales']['puentes']} "
          f"veredicto={salida['veredicto']} -> certificado_lema.json")
    return 0 if fallos == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
