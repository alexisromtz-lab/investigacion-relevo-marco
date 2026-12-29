#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M1.8: residuo doble de M1.7 (prerregistro M1.8).

Prerregistro congelado en `PREREGISTRO_M1_8.md` antes de este script. Orden
fijo de contraste:

  1. H_PURE2_M14        extension de H6 a los 39 paquetes libres de M1.4
  2. H_RESIDUO_LAM2_M14 los 10 cortes lambda=2 sin bloque unitario vs nulo
  3. H_RESIDUO_PURE2    estadistico conjunto J y solape de paquetes

El nulo de grados es el mismo protocolo M1.4 (Maslov-Sneppen, R=64, semilla
20261228), reutilizado tras validar la reproduccion exacta de `nulo_grados.json`
y de los resumenes por paquete de H6 en `hipotesis_m1_7.json`. Sin red, sin
reloj, sin float en logica ni artefactos (solo int y Fraction).
Salida: `hipotesis_m1_8.json`.
"""
import hashlib
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from marco import (Abs, _rel, aristas_de, cargar_familia, cortes_de_paquete,  # noqa: E402
                   familias)
from nulo_grados import (ENTREMEZCLA, FAM_ORDEN, REPLICAS, RNG,  # noqa: E402
                         autotest_rapido, exacta, puentes_fuertes, rewire,
                         semilla_de)

RESIDUO = AQUI / "residuo_lam2_dc.json"
NULO = AQUI / "nulo_grados.json"
H7 = AQUI / "hipotesis_m1_7.json"
PREREG = AQUI / "PREREGISTRO_M1_8.md"
SALIDA = AQUI / "hipotesis_m1_8.json"

FAMILIAS = ("T3", "wheels_29", "pypi_90")
FAM_ORDEN = list(FAMILIAS)
H6_PKGS_EN_M14 = ("cohere", "dagster", "mlflow")


# ------------------------------------------------------------------ utilidades
def d6(x):
    """Trunca a 6 decimales un Fraction (con signo), sin float."""
    signo = "-" if x < 0 else ""
    a = -x if x < 0 else x
    q, _ = divmod(a.numerator * 10 ** 6, a.denominator)
    return f"{signo}{q // 10 ** 6}.{q % 10 ** 6:06d}"


def cargar_json(p):
    """Carga JSON con parse_float=str para que ningun float entre en logica."""
    return json.loads(p.read_text(encoding="utf-8"), parse_float=str)


def sha256_archivo(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fuente(p):
    return {"ruta": _rel(p), "sha256": sha256_archivo(p)}


def resumen_frac(obs, vals, R=None):
    """Resumen exacto de una serie de Fractions frente a obs."""
    vals = [v for v in vals if v is not None]
    R = len(vals) if R is None else R
    if not vals or R == 0:
        return {"no_definida": True, "R_eff": 0}
    orden = sorted(vals)
    media = sum(vals, Fraction(0)) / R
    ge = sum(1 for v in vals if v >= obs)
    le = sum(1 for v in vals if v <= obs)
    return {
        "real": d6(obs), "real_exacta": exacta(obs),
        "nulo_media": d6(media), "nulo_media_exacta": exacta(media),
        "nulo_min": d6(orden[0]), "nulo_max": d6(orden[-1]),
        "nulo_mediana_inferior": d6(orden[(R - 1) // 2]),
        "nulo_mediana_inferior_exacta": exacta(orden[(R - 1) // 2]),
        "p_ge": d6(Fraction(1 + ge, R + 1)),
        "p_ge_exacta": exacta(Fraction(1 + ge, R + 1)),
        "p_le": d6(Fraction(1 + le, R + 1)),
        "p_le_exacta": exacta(Fraction(1 + le, R + 1)),
        "R_eff": R,
    }


def resumen_entero(obs, vals, R=REPLICAS):
    return resumen_frac(Fraction(obs), [Fraction(v) for v in vals], R)


def hiper_p_ge(N, A, B, obs):
    """P(O >= obs) hipergeometrica exacta: N universo, A exito, B extraidos."""
    den = math.comb(N, B)
    num = 0
    for k in range(obs, min(A, B) + 1):
        if 0 <= B - k <= N - A:
            num += math.comb(A, k) * math.comb(N - A, B - k)
    return Fraction(num, den)


# ------------------------------------------- medicion rapida extendida M1.8
def medir_puentes_extra(n, adj, edges, puentes):
    """Por cada puente: (lam, cadena, unit_int, nodo_singleton_si_dc1)."""
    res = []
    for u, v in sorted(puentes):
        index = [-1] * n
        low = [0] * n
        on = bytearray(n)
        S = []
        comp = [-1] * n
        it = [0] * n
        timer = 0
        nc = 0
        unit_count = 0
        singleton = -1
        for root in range(n):
            if index[root] != -1:
                continue
            index[root] = low[root] = timer
            timer += 1
            S.append(root)
            on[root] = 1
            dfs = [root]
            while dfs:
                x = dfs[-1]
                nb = adj[x]
                i = it[x]
                if i < len(nb):
                    y = nb[i]
                    it[x] = i + 1
                    if x == u and y == v:
                        continue
                    if index[y] == -1:
                        index[y] = low[y] = timer
                        timer += 1
                        S.append(y)
                        on[y] = 1
                        dfs.append(y)
                    elif on[y]:
                        iy = index[y]
                        if iy < low[x]:
                            low[x] = iy
                else:
                    dfs.pop()
                    lx = low[x]
                    ix = index[x]
                    if lx == ix:
                        sz = 0
                        while True:
                            w = S.pop()
                            on[w] = 0
                            comp[w] = nc
                            sz += 1
                            if w == x:
                                break
                        if sz == 1:
                            unit_count += 1
                            if unit_count == 1:
                                singleton = x
                        nc += 1
                    if dfs:
                        p = dfs[-1]
                        if lx < low[p]:
                            low[p] = lx
        if nc <= 1:
            res.append((nc, True, unit_count > 0, None))
            continue
        ok = bytearray(nc - 1)
        for a, b in edges:
            if a == u and b == v:
                continue
            ca = comp[a]
            cb = comp[b]
            if ca == cb + 1:
                ok[cb] = 1
        cadena = all(ok)
        nodo_dc1 = (singleton if (nc == 2 and n >= 3 and unit_count == 1)
                    else None)
        res.append((nc, cadena, unit_count > 0, nodo_dc1))
    return res


def _fuerte_sin(n, adj, radj, skip):
    if n - 1 < 2:
        return False
    start = 1 if skip == 0 else 0
    visto = bytearray(n)
    visto[skip] = 1
    visto[start] = 1
    pila = [start]
    c = 1
    while pila:
        x = pila.pop()
        for y in adj[x]:
            if not visto[y]:
                visto[y] = 1
                c += 1
                pila.append(y)
    if c != n - 1:
        return False
    visto = bytearray(n)
    visto[skip] = 1
    visto[start] = 1
    pila = [start]
    c = 1
    while pila:
        x = pila.pop()
        for y in radj[x]:
            if not visto[y]:
                visto[y] = 1
                c += 1
                pila.append(y)
    return c == n - 1


def medir_grafo(n, edges, con_pure2=False):
    """Metricas de un digrafo fuertemente conexo (L), extendidas M1.8."""
    if n < 2:
        base = {"cortes": 0, "sin_cadena": 0, "lam4_sin_cadena": 0,
                "lam4_con_cadena": 0, "lam2": 0, "sin_lam_lt4": 0,
                "unit_int": 0, "lam2_sin_unit": 0}
        if con_pure2:
            base["pure2"] = 0
        return base
    adj = [[] for _ in range(n)]
    radj = [[] for _ in range(n)]
    indeg = [0] * n
    outdeg = [0] * n
    for a, b in edges:
        adj[a].append(b)
        radj[b].append(a)
        outdeg[a] += 1
        indeg[b] += 1
    for a in range(n):
        adj[a].sort()
        radj[a].sort()
    br = puentes_fuertes(n, adj, radj)
    lista = medir_puentes_extra(n, adj, edges, br)
    met = {
        "cortes": len(lista),
        "sin_cadena": sum(1 for l, c, _u, _w in lista if not c),
        "lam4_sin_cadena": sum(
            1 for l, c, _u, _w in lista if l == 4 and not c),
        "lam4_con_cadena": sum(
            1 for l, c, _u, _w in lista if l == 4 and c),
        "lam2": sum(1 for l, _c, _u, _w in lista if l == 2),
        "sin_lam_lt4": sum(
            1 for l, c, _u, _w in lista if not c and l < 4),
        "unit_int": sum(1 for _l, _c, u, _w in lista if u),
        "lam2_sin_unit": sum(
            1 for l, _c, u, _w in lista if l == 2 and not u),
    }
    if con_pure2:
        pred = [-1] * n
        succ = [-1] * n
        for a, b in edges:
            if outdeg[a] == 1:
                succ[a] = b
            if indeg[b] == 1:
                pred[b] = a
        pure2_nodes = []
        for w in range(n):
            if indeg[w] == 1 and outdeg[w] == 1 and pred[w] == succ[w]:
                if _fuerte_sin(n, adj, radj, w):
                    pure2_nodes.append(w)
        met["pure2"] = len(pure2_nodes)
    return met


# ------------------------------------------------------- worker del nulo
_DATOS = None


def _init_worker(datos):
    global _DATOS
    _DATOS = datos


def _tarea(arg):
    idx, rep = arg
    rec = _DATOS[idx]
    n = rec["n"]
    edges0 = rec["edges"]
    m = len(edges0)
    rng = RNG(semilla_de(rec["familia"], rec["paquete"], rep))
    batch = 16 if n < 100 else (64 if n < 500 else 256)
    objetivo = ENTREMEZCLA * m
    edges, acc, att, rs, br = rewire(n, edges0, rng, objetivo, batch)
    met = medir_grafo(n, edges, con_pure2=True)
    return (idx, rep, acc, att, rs, br, met)


def correr_nulo(registros):
    tareas = [(idx, rep) for idx in range(len(registros))
              for rep in range(REPLICAS)]
    max_workers = min(8, os.cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=max_workers,
                             initializer=_init_worker,
                             initargs=(registros,)) as pool:
        return list(pool.map(_tarea, tareas, chunksize=1))


# ------------------------------------------------- validacion real M1.4
def construir_y_validar_real(muestra_json, brutos, res, nulo_json, h7):
    """Construye registros M1.4 y valida el camino rapido contra lo sellado."""
    registros = []
    fallos = []
    campos = ("cortes", "sin_cadena", "lam4_sin_cadena",
              "lam4_con_cadena", "lam2", "sin_lam_lt4", "unit_int")
    fijos = {fam: set(nulo_json["paquetes_fijos"][fam])
             for fam in FAM_ORDEN}
    reales_fam = {fam: {k: 0 for k in campos + ("pure2", "lam2_sin_unit")}
                  for fam in FAM_ORDEN}
    reales_tot = {k: 0 for k in campos + ("pure2", "lam2_sin_unit")}
    pure2_libres = 0
    resid_libres = 0
    paquetes_por_fam = {fam: 0 for fam in FAM_ORDEN}
    for fam in FAM_ORDEN:
        for item in muestra_json[fam]["paquetes"]:
            pkg = item["paquete"]
            est = item["estrato"]
            n_esp = item["n"]
            m_esp = item["m"]
            p = brutos[fam]["paquetes"][pkg]
            aristas = aristas_de(p)
            filas, g, aL = cortes_de_paquete(p["nodos"], aristas, Abs(2))
            ln = sorted(g["ln"])
            idx = {v: i for i, v in enumerate(ln)}
            n = len(ln)
            edges = tuple(sorted((idx[u], idx[v])
                                 for u in ln for v, _ in aL.get(u, ())))
            if n != n_esp or len(edges) != m_esp:
                fallos.append(f"tamano {fam}:{pkg}: {n},{len(edges)} != "
                              f"{n_esp},{m_esp}")
            if len(edges) != len(set(edges)) or any(a == b for a, b in edges):
                fallos.append(f"grafo no simple {fam}:{pkg}")
            if isinstance(p["nodos"], list):
                pass
            # metricas exactas del instrumento sellado
            filas_m = {
                "cortes": len(filas),
                "sin_cadena": sum(1 for f in filas if not f["cadena"]),
                "lam4_sin_cadena": sum(
                    1 for f in filas if f["lam"] == 4 and not f["cadena"]),
                "lam4_con_cadena": sum(
                    1 for f in filas if f["lam"] == 4 and f["cadena"]),
                "lam2": sum(1 for f in filas if f["lam"] == 2),
                "unit_int": sum(
                    1 for f in filas if any(t == 1 for t in f["perfil"])),
                "lam2_sin_unit": sum(
                    1 for f in filas
                    if f["lam"] == 2
                    and not any(t == 1 for t in f["perfil"])),
            }
            real = medir_grafo(n, edges, con_pure2=True)
            for k, v in filas_m.items():
                if real.get(k) != v:
                    fallos.append(
                        f"instrumento {fam}:{pkg}.{k}: {real.get(k)}!={v}")
            # contra nulo_grados.json (reales por paquete)
            ref_nulo = {
                "cortes": item["cortes_reales"],
                "sin_cadena": item["sin_cadena_reales"],
                "lam4_sin_cadena": item["lam4_sin_cadena_reales"],
                "lam4_con_cadena": item["lam4_con_cadena_reales"],
                "lam2": item["lam2_reales"],
            }
            for k, v in ref_nulo.items():
                if real[k] != v:
                    fallos.append(
                        f"nulo_grados {fam}:{pkg}.{k}: {real[k]}!={v}")
            # contra residuo_lam2_dc.json (pure2 y residual no unitario)
            res_pkg = res["familias"][fam]["paquetes"][pkg]
            if real["cortes"] != res_pkg["cortes"]:
                fallos.append(
                    f"residuo {fam}:{pkg}.cortes: "
                    f"{real['cortes']}!={res_pkg['cortes']}")
            if real["lam2"] != res_pkg["lam2"]:
                fallos.append(
                    f"residuo {fam}:{pkg}.lam2: "
                    f"{real['lam2']}!={res_pkg['lam2']}")
            pure2_sell = res_pkg["nodos_1_1_2_ciclo"]
            if real["pure2"] != pure2_sell:
                fallos.append(
                    f"residuo {fam}:{pkg}.pure2: "
                    f"{real['pure2']}!={pure2_sell}")
            if 2 * real["pure2"] != res_pkg["cortes_1_1_2_ciclo"]:
                fallos.append(
                    f"residuo {fam}:{pkg}: 2*pure2 != cortes_1_1_2_ciclo")
            resid_sell = sum(1 for d in res_pkg["dc_ge2_detalle"]
                             if d["M"] >= 2)
            if real["lam2_sin_unit"] != resid_sell:
                fallos.append(
                    f"residuo {fam}:{pkg}.lam2_sin_unit: "
                    f"{real['lam2_sin_unit']}!={resid_sell}")
            if len(filas) != real["cortes"]:
                fallos.append(f"cortes {fam}:{pkg}")
            # acumulados
            for k in campos + ("pure2", "lam2_sin_unit"):
                reales_fam[fam][k] += real[k]
                reales_tot[k] += real[k]
            if pkg in fijos[fam]:
                pass
            else:
                pure2_libres += real["pure2"]
                resid_libres += real["lam2_sin_unit"]
            paquetes_por_fam[fam] += 1
            registros.append({
                "familia": fam, "paquete": pkg, "estrato": est,
                "n": n, "m": len(edges), "edges": edges,
                "real": real,
            })
    # totales sellados de M1.7 / M1.6 / prerregistro
    if reales_tot["cortes"] != 4183 or reales_tot["lam2"] != 3735 or \
            reales_tot["unit_int"] != 4173:
        fallos.append(
            f"totales reales M1.4: cortes={reales_tot['cortes']} "
            f"lam2={reales_tot['lam2']} unit_int={reales_tot['unit_int']}")
    if reales_tot["pure2"] != 22:
        fallos.append(f"pure2 total {reales_tot['pure2']} != 22")
    if pure2_libres != 9:
        fallos.append(f"pure2 libres {pure2_libres} != 9")
    if reales_tot["lam2_sin_unit"] != 10:
        fallos.append(
            f"residuo total {reales_tot['lam2_sin_unit']} != 10")
    if resid_libres != 10:
        fallos.append(f"residuo libres {resid_libres} != 10")
    # totales H_ABS2 M1.7
    h4 = h7["H_ABS2_NULO"]
    if h4["total_real"] != {"cortes": reales_tot["cortes"],
                            "unit_int": reales_tot["unit_int"]}:
        fallos.append(f"H_ABS2 total_real {h4['total_real']} != "
                      f"{ {'cortes': reales_tot['cortes'], 'unit_int': reales_tot['unit_int']} }")
    tasa_real = exacta(Fraction(reales_tot["unit_int"],
                                reales_tot["cortes"]))
    if h4["tasa_real"] != tasa_real:
        fallos.append(f"H_ABS2 tasa_real {h4['tasa_real']} != {tasa_real}")
    for fam in FAM_ORDEN:
        ref_f = h4["por_familia"][fam]["reales"]
        if ref_f["cortes"] != reales_fam[fam]["cortes"] or \
                ref_f["unit_int"] != reales_fam[fam]["unit_int"]:
            fallos.append(
                f"H_ABS2 {fam}.reales: {ref_f} != "
                f"{ {'cortes': reales_fam[fam]['cortes'], 'unit_int': reales_fam[fam]['unit_int']} }")
    # reales agregados en nulo_grados.json
    real_agr = {k: reales_tot[k] for k in
                ("cortes", "sin_cadena", "lam4_sin_cadena",
                 "lam4_con_cadena", "lam2")}
    ref_agr = nulo_json["ambitos"]["agregado"]["real_muestra"]
    if len(registros) != ref_agr["paquetes"]:
        fallos.append(f"paquetes {len(registros)} != {ref_agr['paquetes']}")
    for k, v in real_agr.items():
        if v != ref_agr[k]:
            fallos.append(f"real agregado {k}: {v} != {ref_agr[k]}")
    for fam in FAM_ORDEN:
        ref = nulo_json["ambitos"][fam]["real_muestra"]
        if paquetes_por_fam[fam] != ref["paquetes"]:
            fallos.append(f"real {fam}.paquetes: "
                          f"{paquetes_por_fam[fam]} != {ref['paquetes']}")
        for k in real_agr:
            if reales_fam[fam][k] != ref[k]:
                fallos.append(
                    f"real {fam}.{k}: {reales_fam[fam][k]} != {ref[k]}")
    # desglose de residuos y pure2 por paquete/familia (control de lectura)
    pure2_pkgs = [
        {"familia": rec["familia"], "paquete": rec["paquete"],
         "pure2": rec["real"]["pure2"],
         "fijo": rec["paquete"] in fijos[rec["familia"]]}
        for rec in registros if rec["real"]["pure2"] > 0
    ]
    resid_pkgs = [
        {"familia": rec["familia"], "paquete": rec["paquete"],
         "lam2_sin_unit": rec["real"]["lam2_sin_unit"],
         "fijo": rec["paquete"] in fijos[rec["familia"]]}
        for rec in registros if rec["real"]["lam2_sin_unit"] > 0
    ]
    validacion = {
        "paquetes": len(registros),
        "paquetes_por_familia": paquetes_por_fam,
        "fallos": fallos,
        "coincide": not fallos,
        "totales_reales": reales_tot,
        "reales_por_familia": reales_fam,
        "pure2_total": reales_tot["pure2"],
        "pure2_libres": pure2_libres,
        "pure2_paquetes": pure2_pkgs,
        "residuo_total": reales_tot["lam2_sin_unit"],
        "residuo_libres": resid_libres,
        "residuo_paquetes": resid_pkgs,
        "coincide_nulo_grados": "real agregado" not in " ".join(fallos),
        "coincide_H_ABS2": not any("H_ABS2" in f for f in fallos),
        "coincide_residuo_M1_6": not any("residuo" in f for f in fallos),
        "coincide_instrumento": not any("instrumento" in f for f in fallos),
    }
    if fallos:
        print("FALLO validacion real M1.4:", fallos[:8], file=sys.stderr)
    return registros, validacion


# ------------------------------------------------- validacion nulo y H6
def validar_nulo(resultados, registros, nulo_json, h7):
    R = REPLICAS
    campos = ("cortes", "sin_cadena", "lam4_sin_cadena",
              "lam4_con_cadena", "lam2", "unit_int", "sin_lam_lt4")
    fallos = []
    por_fam_rep = {fam: [None] * R for fam in FAM_ORDEN}
    por_fam_pkg = {fam: {} for fam in FAM_ORDEN}
    for rec in registros:
        por_fam_pkg[rec["familia"]].setdefault(rec["paquete"], {
            **{k: 0 for k in campos},
            "aceptados": 0, "intentos": 0, "rechazados": 0,
            "rollbacks": 0,
        })
    null_pkg = {(rec["familia"], rec["paquete"]): {
        "pure2": [0] * R, "lam2_sin_unit": [0] * R} for rec in registros}
    vistos = set()
    for fila in resultados:
        idx, rep, acc, att, rs, br, met = fila
        rec = registros[idx]
        fam = rec["familia"]
        pkg = rec["paquete"]
        vistos.add((idx, rep))
        c = por_fam_rep[fam][rep]
        if c is None:
            c = {k: 0 for k in campos}
            por_fam_rep[fam][rep] = c
        s = por_fam_pkg[fam][pkg]
        for k in campos:
            c[k] += met[k]
            s[k] += met[k]
        s["aceptados"] += acc
        s["intentos"] += att
        s["rechazados"] += rs
        s["rollbacks"] += br
        key = (fam, pkg)
        null_pkg[key]["pure2"][rep] = met["pure2"]
        null_pkg[key]["lam2_sin_unit"][rep] = met["lam2_sin_unit"]
    if len(vistos) != len(registros) * R:
        fallos.append(f"replicas incompletas: {len(vistos)} != "
                      f"{len(registros) * R}")
    # por familia
    for fam in FAM_ORDEN:
        if any(x is None for x in por_fam_rep[fam]):
            fallos.append(f"M1.4 {fam}: replicas incompletas")
            continue
        for campo in ("cortes", "sin_cadena", "lam4_sin_cadena",
                      "lam4_con_cadena", "lam2"):
            vals = [r[campo] for r in por_fam_rep[fam]]
            est = nulo_json["ambitos"][fam]["nulo"]["estadisticas"][campo]
            got = {
                "min": min(vals), "max": max(vals), "suma": sum(vals),
                "media": d6(Fraction(sum(vals), R)),
                "mediana_inferior": sorted(vals)[(R - 1) // 2],
            }
            for k, v in got.items():
                if v != est[k]:
                    fallos.append(f"M1.4 {fam}.{campo}.{k}: {v}!={est[k]}")
    # agregado
    agr = []
    for rep in range(R):
        c = {k: sum(por_fam_rep[fam][rep][k] for fam in FAM_ORDEN)
             for k in campos}
        agr.append(c)
    for campo in ("cortes", "sin_cadena", "lam4_sin_cadena",
                  "lam4_con_cadena", "lam2"):
        vals = [r[campo] for r in agr]
        est = nulo_json["ambitos"]["agregado"]["nulo"]["estadisticas"][campo]
        got = {
            "min": min(vals), "max": max(vals), "suma": sum(vals),
            "media": d6(Fraction(sum(vals), R)),
            "mediana_inferior": sorted(vals)[(R - 1) // 2],
        }
        for k, v in got.items():
            if v != est[k]:
                fallos.append(
                    f"M1.4 agregado.{campo}.{k}: {v}!={est[k]}")
    # por paquete (medias nulas y swaps) frente a nulo_grados.json
    ref_pkg = {fam: {x["paquete"]: x
                     for x in nulo_json["muestra"][fam]["paquetes"]}
               for fam in FAMILIAS}
    for fam in FAMILIAS:
        for pkg, ref in ref_pkg[fam].items():
            s = por_fam_pkg[fam][pkg]
            got = {
                "cortes_nulo_medio": d6(Fraction(s["cortes"], R)),
                "sin_cadena_nulo_medio": d6(
                    Fraction(s["sin_cadena"], R)),
                "lam4_sin_cadena_nulo_medio": d6(
                    Fraction(s["lam4_sin_cadena"], R)),
            }
            for k, v in got.items():
                if v != ref[k]:
                    fallos.append(f"M1.4 {fam}:{pkg}.{k}: {v}!={ref[k]}")
            for orig, dest in (("swaps_aceptados_total", "aceptados"),
                               ("intentos_total", "intentos"),
                               ("rechazos_total", "rechazados"),
                               ("rollbacks_total", "rollbacks")):
                if s[dest] != ref[orig]:
                    fallos.append(
                        f"M1.4 {fam}:{pkg}.{orig}: {s[dest]}!={ref[orig]}")
    # fijos
    fijos = {fam: sorted(pkg for pkg, v in por_fam_pkg[fam].items()
                         if v["aceptados"] == 0)
             for fam in FAM_ORDEN}
    for fam in FAM_ORDEN:
        if fijos[fam] != nulo_json["paquetes_fijos"][fam]:
            fallos.append(
                f"M1.4 paquetes_fijos {fam}: {fijos[fam]}!="
                f"{nulo_json['paquetes_fijos'][fam]}")
    # cross-check exacto con H6 de M1.7 (cohere, dagster, mlflow)
    val_h6 = {"paquetes": 0, "fallos": [], "detalle": {}}
    campos_h6 = ("real_exacta", "nulo_media", "nulo_media_exacta",
                 "nulo_min", "nulo_max", "nulo_mediana_inferior",
                 "nulo_mediana_inferior_exacta", "p_ge", "p_ge_exacta",
                 "p_le", "p_le_exacta", "R_eff")
    h6_ref = h7["H_6_NOFORZADOS"]["por_paquete"]
    by_key = {(rec["familia"], rec["paquete"]): rec for rec in registros}
    for pkg in H6_PKGS_EN_M14:
        key = ("wheels_29", pkg)
        rec = by_key.get(key)
        if rec is None:
            val_h6["fallos"].append(f"H6 {pkg}: no esta en M1.4")
            continue
        real = rec["real"]["pure2"]
        vals = null_pkg[key]["pure2"]
        res = resumen_entero(real, vals, R)
        ref = h6_ref[pkg]
        mal = []
        if ref.get("real") != real:
            mal.append(f"real {ref.get('real')}!={real}")
        if ref.get("sellado_pure2") != real:
            mal.append(f"sellado_pure2 {ref.get('sellado_pure2')}!={real}")
        for k in campos_h6:
            if res.get(k) != ref.get(k):
                mal.append(f"{k} {res.get(k)}!={ref.get(k)}")
        if mal:
            val_h6["fallos"].append(f"H6 {pkg}: {mal}")
        val_h6["paquetes"] += 1
        val_h6["detalle"][pkg] = {
            "coincide": not mal,
            "real": real,
            "resumen_obtenido": res,
            "resumen_sellado": {k: ref.get(k) for k in
                                ("real", "real_exacta", "sellado_pure2")
                                + campos_h6},
            "diferencias": mal,
        }
    val_h6["coincide"] = not val_h6["fallos"]
    fallos.extend(val_h6["fallos"])
    return null_pkg, por_fam_rep, agr, val_h6, fallos


# ------------------------------------------------------------- hipotesis
def _resumen_por_ambito(keys, campo, real_map, null_pkg, R, fijos):
    real = sum(real_map[k][campo] for k in keys)
    vals = [sum(null_pkg[k][campo][r] for k in keys) for r in range(R)]
    return real, vals, resumen_entero(real, vals, R), {
        "real": real,
        "resumen": resumen_entero(real, vals, R),
    }


def hipotesis_uno(registros, real_map, null_pkg, fijos, campo, R):
    claves = [(rec["familia"], rec["paquete"]) for rec in registros]
    libres = [k for k in claves if k[1] not in fijos[k[0]]]
    real, vals, res, _ = _resumen_por_ambito(
        libres, campo, real_map, null_pkg, R, fijos)
    por_fam = {}
    for fam in FAM_ORDEN:
        kf = [k for k in libres if k[0] == fam]
        rf, vf, resf, _ = _resumen_por_ambito(
            kf, campo, real_map, null_pkg, R, fijos)
        por_fam[fam] = {"real": rf, "resumen": resf}
    real57, vals57, res57, _ = _resumen_por_ambito(
        claves, campo, real_map, null_pkg, R, fijos)
    por_paquete = {}
    for key in claves:
        fam, pkg = key
        rv = real_map[key][campo]
        vv = null_pkg[key][campo]
        por_paquete.setdefault(fam, {})[pkg] = {
            "real": rv,
            "fijo": pkg in fijos[fam],
            "resumen": resumen_entero(rv, vv, R),
        }
    p_ge = Fraction(res["p_ge_exacta"])
    p_le = Fraction(res["p_le_exacta"])
    media = Fraction(res["nulo_media_exacta"])
    if p_ge == Fraction(1, 65) and media < real:
        ver = "EXCESO_NO_FORZADO_POR_GRADOS"
    elif p_le == Fraction(1, 65) and media > real:
        ver = "DEFICIT_RESPECTO_AL_NULO"
    else:
        ver = "COMPATIBLE_CON_GRADOS"
    return {
        "veredicto": ver,
        "T_real": real,
        "T_por_replica": vals,
        "T_resumen": res,
        "por_familia": por_fam,
        "total_57": {"real": real57, "resumen": res57},
        "por_paquete": por_paquete,
        "n_libres": len(libres),
        "fallos": [],
    }


def hipotesis_tres(registros, real_map, null_pkg, fijos, R):
    claves = [(rec["familia"], rec["paquete"]) for rec in registros]
    libres = [k for k in claves if k[1] not in fijos[k[0]]]
    pure2_real, pure2_vals, _, _ = _resumen_por_ambito(
        libres, "pure2", real_map, null_pkg, R, fijos)
    resid_real, resid_vals, _, _ = _resumen_por_ambito(
        libres, "lam2_sin_unit", real_map, null_pkg, R, fijos)
    J_real = 2 * pure2_real + resid_real
    J_vals = [2 * pure2_vals[r] + resid_vals[r] for r in range(R)]
    J_res = resumen_entero(J_real, J_vals, R)
    por_fam = {}
    for fam in FAM_ORDEN:
        kf = [k for k in libres if k[0] == fam]
        rf, vf, _, _ = _resumen_por_ambito(
            kf, "pure2", real_map, null_pkg, R, fijos)
        rr, vr, _, _ = _resumen_por_ambito(
            kf, "lam2_sin_unit", real_map, null_pkg, R, fijos)
        jr = 2 * rf + rr
        jv = [2 * vf[r] + vr[r] for r in range(R)]
        por_fam[fam] = {"real": jr, "resumen": resumen_entero(jr, jv, R)}
    r57p, v57p, _, _ = _resumen_por_ambito(
        claves, "pure2", real_map, null_pkg, R, fijos)
    r57r, v57r, _, _ = _resumen_por_ambito(
        claves, "lam2_sin_unit", real_map, null_pkg, R, fijos)
    J57_real = 2 * r57p + r57r
    J57_vals = [2 * v57p[r] + v57r[r] for r in range(R)]
    # solape de conjuntos reales
    A = [k for k in libres if real_map[k]["pure2"] > 0]
    B = [k for k in libres if real_map[k]["lam2_sin_unit"] > 0]
    inter = [k for k in A if k in B]
    p39 = hiper_p_ge(len(libres), len(A), len(B), len(inter))
    A57 = [k for k in claves if real_map[k]["pure2"] > 0]
    B57 = [k for k in claves if real_map[k]["lam2_sin_unit"] > 0]
    inter57 = [k for k in A57 if k in B57]
    p57 = hiper_p_ge(len(claves), len(A57), len(B57), len(inter57))
    umbral_solape = Fraction(1, 20)
    ver_solape = ("SOLAPE_EXCESIVO" if p39 <= umbral_solape
                  else "SOLAPE_NO_EXCESIVO")
    fallos = []
    if p39 != Fraction(2962, 9139):
        fallos.append(f"hipergeom 39 {exacta(p39)} != 2962/9139")
    if p57 != Fraction(1699, 6042):
        fallos.append(f"hipergeom 57 {exacta(p57)} != 1699/6042")
    if (len(libres), len(A), len(B), len(inter)) != (39, 9, 5, 2):
        fallos.append(
            f"conjuntos libres {len(libres)},{len(A)},{len(B)},{len(inter)}")
    if (len(claves), len(A57), len(B57), len(inter57)) != (57, 12, 5, 2):
        fallos.append(
            f"conjuntos 57 {len(claves)},{len(A57)},{len(B57)},{len(inter57)}")
    p_ge = Fraction(J_res["p_ge_exacta"])
    p_le = Fraction(J_res["p_le_exacta"])
    media = Fraction(J_res["nulo_media_exacta"])
    if p_ge == Fraction(1, 65) and media < J_real:
        ver = "EXCESO_CONJUNTO_NO_FORZADO_POR_GRADOS"
    elif p_le == Fraction(1, 65) and media > J_real:
        ver = "DEFICIT_CONJUNTO"
    else:
        ver = "COMPATIBLE_CON_GRADOS"

    def clave_json(k):
        return {"familia": k[0], "paquete": k[1]}

    return {
        "veredicto": ver,
        "J_real": J_real,
        "J_por_replica": J_vals,
        "J_resumen": J_res,
        "componentes": {
            "pure2_libres_real": pure2_real,
            "residuo_libres_real": resid_real,
        },
        "por_familia": por_fam,
        "total_57": {"real": J57_real,
                     "resumen": resumen_entero(J57_real, J57_vals, R)},
        "solape": {
            "veredicto": ver_solape,
            "umbral": exacta(umbral_solape),
            "libres": {
                "N": len(libres), "A_pure2": len(A),
                "B_residuo": len(B), "O_interseccion": len(inter),
                "p_ge_exacta": exacta(p39), "p_ge": d6(p39),
                "A_paquetes": [clave_json(k) for k in A],
                "B_paquetes": [clave_json(k) for k in B],
                "interseccion": [clave_json(k) for k in inter],
            },
            "total_57": {
                "N": len(claves), "A_pure2": len(A57),
                "B_residuo": len(B57), "O_interseccion": len(inter57),
                "p_ge_exacta": exacta(p57), "p_ge": d6(p57),
                "interseccion": [clave_json(k) for k in inter57],
            },
        },
        "fallos": fallos,
    }


# -------------------------------------------------------------------- main
def main():
    brutos = {}
    for fam in FAMILIAS:
        bruto, _, _ = cargar_familia(fam)
        brutos[fam] = bruto
    res = cargar_json(RESIDUO)
    nulo_json = cargar_json(NULO)
    h7 = cargar_json(H7)
    muestra_json = nulo_json["muestra"]

    salida = {
        "experimento": "M1.8 residuo doble de M1.7",
        "preregistro": fuente(PREREG),
        "definicion": (
            "Contraste prerregistrado del residuo doble de M1.7: extension de "
            "H6 a la muestra M1.4 (H_PURE2_M14), cortes lambda=2 sin bloque "
            "unitario (H_RESIDUO_LAM2_M14) y estadistico conjunto con solape "
            "de paquetes (H_RESIDUO_PURE2). Nulo de grados M1.4 (Maslov-"
            "Sneppen, R=64, semilla 20261228) validado contra nulo_grados.json "
            "y contra H6 de hipotesis_m1_7.json; sin mezclar con el nulo de "
            "incidencia (seed 20261222). Solo int y Fraction; sin float, red "
            "ni reloj."),
        "sha256_script": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "fuentes": {
            "grafos_y_cortes": {
                fam: {k: (_rel(v) if isinstance(v, Path) else v)
                      for k, v in familias()[fam].items()}
                for fam in FAMILIAS
            },
            "residuo_lam2_dc.json": fuente(RESIDUO),
            "nulo_grados.json": fuente(NULO),
            "hipotesis_m1_7.json": fuente(H7),
        },
    }

    at = autotest_rapido()
    print(f"autotest: {at}", flush=True)
    if at["fallos"]:
        print("FALLO autotest", file=sys.stderr)
        return 1

    registros, val_real = construir_y_validar_real(
        muestra_json, brutos, res, nulo_json, h7)
    if val_real["fallos"]:
        return 1
    print(f"validacion real M1.4: {val_real['paquetes']} paquetes, "
          f"cortes={val_real['totales_reales']['cortes']} "
          f"pure2={val_real['pure2_total']} "
          f"residuo={val_real['residuo_total']}", flush=True)

    resultados = correr_nulo(registros)
    null_pkg, por_fam_rep, agr, val_h6, fallos_nulo = validar_nulo(
        resultados, registros, nulo_json, h7)
    val_nulo = {
        "coincide": not fallos_nulo,
        "fallos": fallos_nulo,
    }
    if fallos_nulo:
        print("FALLO reproduccion M1.4/H6:", fallos_nulo[:8],
              file=sys.stderr)
        return 1
    print(f"validacion nulo M1.4 y H6: fallos 0", flush=True)

    real_map = {(rec["familia"], rec["paquete"]): rec["real"]
                for rec in registros}
    fijos = {fam: set(nulo_json["paquetes_fijos"][fam])
             for fam in FAM_ORDEN}

    h1 = hipotesis_uno(registros, real_map, null_pkg, fijos, "pure2",
                       REPLICAS)
    h2 = hipotesis_uno(registros, real_map, null_pkg, fijos,
                       "lam2_sin_unit", REPLICAS)
    h3 = hipotesis_tres(registros, real_map, null_pkg, fijos, REPLICAS)
    for h in (h1, h2, h3):
        if h["fallos"]:
            print("FALLO hipotesis:", h["fallos"], file=sys.stderr)
            return 1
    print(f"1 H_PURE2_M14: {h1['veredicto']} real={h1['T_real']} "
          f"media={h1['T_resumen']['nulo_media']} "
          f"p_ge={h1['T_resumen']['p_ge_exacta']}", flush=True)
    print(f"2 H_RESIDUO_LAM2_M14: {h2['veredicto']} real={h2['T_real']} "
          f"media={h2['T_resumen']['nulo_media']} "
          f"p_ge={h2['T_resumen']['p_ge_exacta']}", flush=True)
    print(f"3 H_RESIDUO_PURE2: {h3['veredicto']} J={h3['J_real']} "
          f"media={h3['J_resumen']['nulo_media']} "
          f"p_ge={h3['J_resumen']['p_ge_exacta']} "
          f"solape={h3['solape']['veredicto']} "
          f"p_solape={h3['solape']['libres']['p_ge_exacta']}", flush=True)

    salida["validaciones"] = {
        "autotest_instrumento": at,
        "validacion_real_M1_4": val_real,
        "reproduccion_nulo_M1_4": val_nulo,
        "validacion_H6_M1_4": val_h6,
    }
    salida["H_PURE2_M14"] = h1
    salida["H_RESIDUO_LAM2_M14"] = h2
    salida["H_RESIDUO_PURE2"] = h3
    salida["veredictos"] = [
        {"id": 1, "hipotesis": "H_PURE2_M14",
         "veredicto": h1["veredicto"]},
        {"id": 2, "hipotesis": "H_RESIDUO_LAM2_M14",
         "veredicto": h2["veredicto"]},
        {"id": 3, "hipotesis": "H_RESIDUO_PURE2",
         "veredicto": h3["veredicto"],
         "solape": h3["solape"]["veredicto"]},
    ]
    salida["sintesis"] = {
        "H_PURE2_M14": h1["veredicto"],
        "H_RESIDUO_LAM2_M14": h2["veredicto"],
        "H_RESIDUO_PURE2": h3["veredicto"],
        "H_RESIDUO_PURE2_solape": h3["solape"]["veredicto"],
    }
    SALIDA.write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print("-> hipotesis_m1_8.json", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
