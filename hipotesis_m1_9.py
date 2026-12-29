#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M1.9: proyeccion de segundo nivel de la compuerta B (prerregistro M1.9).

Preregistro congelado en `PREREGISTRO_M1_9.md` antes de este script. Orden
fijo de contraste:

  1. H_B_EXCESO          exceso de grado total E de los nodos perdidos
  2. H_B_ASIM_PONDERADA  asimetria ponderada por exceso W y niveles D_e
  3. H_B_MEZCLA          concentracion Q = sum_p D_p^2 por paquete

El nulo de grados es el mismo protocolo M1.4 (Maslov-Sneppen, R=64, semilla
20261228), reutilizado tras validar la reproduccion exacta de `nulo_grados.json`,
de H6 en `hipotesis_m1_7.json` y de la compuerta B sellada de M1.7. Sin red,
sin reloj, sin float en logica ni artefactos (solo int y Fraction).
Salida: `hipotesis_m1_9.json`.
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
PREREG = AQUI / "PREREGISTRO_M1_9.md"
SALIDA = AQUI / "hipotesis_m1_9.json"

FAMILIAS = ("T3", "wheels_29", "pypi_90")
FAM_ORDEN = list(FAMILIAS)
FIRMAS = ("1_1", "1_mayor", "mayor_1", "mayor_mayor")
H6_PKGS_EN_M14 = ("cohere", "dagster", "mlflow")
UNO_65 = Fraction(1, 65)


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


def etiqueta_extremo(res):
    p_le = Fraction(res["p_le_exacta"])
    p_ge = Fraction(res["p_ge_exacta"])
    if p_le == UNO_65 or p_ge == UNO_65:
        return "EXTREMO_NO_FORZADO_POR_GRADOS"
    return "COMPATIBLE_CON_GRADOS"


# ------------------------------------------- medicion rapida extendida M1.9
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
    """Metricas de un digrafo fuertemente conexo (L), extendidas M1.9."""
    if n < 2:
        base = {"cortes": 0, "sin_cadena": 0, "lam4_sin_cadena": 0,
                "lam4_con_cadena": 0, "lam2": 0, "sin_lam_lt4": 0,
                "unit_int": 0, "lam2_sin_unit": 0,
                "firmas": {k: 0 for k in FIRMAS},
                "exactas": {}, "E": 0, "W": 0, "D": 0}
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
    firmas = {k: 0 for k in FIRMAS}
    exactas = {}
    E = 0
    W = 0
    for l, _c, _u, w in lista:
        if l == 2 and w is not None:
            i = indeg[w]
            o = outdeg[w]
            k = ("1" if i == 1 else "mayor") + "_" + \
                ("1" if o == 1 else "mayor")
            firmas[k] += 1
            key = f"{i}_{o}"
            exactas[key] = exactas.get(key, 0) + 1
            E += i + o - 2
            W += o - i
    met["firmas"] = firmas
    met["exactas"] = exactas
    met["E"] = E
    met["W"] = W
    met["D"] = firmas["1_mayor"] - firmas["mayor_1"]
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


def pares_de(exactas):
    """Convierte {'i_o': n} a {(i, o): n} con enteros."""
    out = {}
    for k, v in exactas.items():
        i_s, o_s = k.split("_")
        out[(int(i_s), int(o_s))] = v
    return out


def validar_particion(firmas, exactas, prefijo=""):
    """Valida particion de firmas exactas y devuelve lista de fallos."""
    fallos = []
    c = pares_de(exactas)
    for (i, o), n in sorted(c.items()):
        if n < 0:
            fallos.append(f"{prefijo} par negativo {(i, o)}: {n}")
        if i < 1 or o < 1:
            fallos.append(f"{prefijo} par no valido {(i, o)}")
        if i > 1 and o > 1 and n != 0:
            fallos.append(f"{prefijo} par mayor_mayor {(i, o)}: {n}")
    if sum(c.values()) != sum(firmas.values()):
        fallos.append(
            f"{prefijo} suma exactas {sum(c.values())} != "
            f"suma firmas {sum(firmas.values())}")
    if c.get((1, 1), 0) != firmas["1_1"]:
        fallos.append(f"{prefijo} c_1_1 != firma 1_1")
    if sum(n for (i, o), n in c.items()
           if i == 1 and o >= 2) != firmas["1_mayor"]:
        fallos.append(f"{prefijo} c_1_mayor != firma 1_mayor")
    if sum(n for (i, o), n in c.items()
           if i >= 2 and o == 1) != firmas["mayor_1"]:
        fallos.append(f"{prefijo} c_mayor_1 != firma mayor_1")
    if sum(n for (i, o), n in c.items()
           if i > 1 and o > 1) != firmas["mayor_mayor"]:
        fallos.append(f"{prefijo} c_mayor_mayor != firma mayor_mayor")
    return fallos


def agregar_exactas(destino, fuente_ex):
    for k, v in fuente_ex.items():
        destino[k] = destino.get(k, 0) + v


def tabla_exacta(real_ex, null_ex_list, R):
    """Tabla completa c_{1,k}, c_{k,1}, niveles L_e y D_e (real y nulo)."""
    real_pares = pares_de(real_ex)
    val_pares = [pares_de(ex) for ex in null_ex_list]
    max_k = 1
    for p in [real_pares] + val_pares:
        for (i, o), n in p.items():
            if n == 0:
                continue
            if i == 1:
                k = o
            elif o == 1:
                k = i
            else:
                raise AssertionError(f"par no valido en tabla {(i, o)}")
            if k > max_k:
                max_k = k

    def serie(i, o):
        real_v = real_pares.get((i, o), 0)
        vals = [p.get((i, o), 0) for p in val_pares]
        return {"real": real_v,
                "resumen": resumen_entero(real_v, vals, R)}

    c11 = serie(1, 1)
    c1k = {}
    ck1 = {}
    for k in range(2, max_k + 1):
        c1k[str(k)] = {"k": k, **serie(1, k)}
        ck1[str(k)] = {"k": k, **serie(k, 1)}

    niveles = {}
    # nivel 0
    l0_real = real_pares.get((1, 1), 0)
    l0_vals = [p.get((1, 1), 0) for p in val_pares]
    niveles["0"] = {
        "e": 0,
        "L": {"real": l0_real,
              "resumen": resumen_entero(l0_real, l0_vals, R)},
        "D": {"real": 0,
              "resumen": resumen_entero(0, [0] * R, R)},
    }
    for e in range(1, max_k):
        k = e + 1
        r1 = real_pares.get((1, k), 0)
        r2 = real_pares.get((k, 1), 0)
        v1 = [p.get((1, k), 0) for p in val_pares]
        v2 = [p.get((k, 1), 0) for p in val_pares]
        L_real = r1 + r2
        L_vals = [a + b for a, b in zip(v1, v2)]
        D_real = r1 - r2
        D_vals = [a - b for a, b in zip(v1, v2)]
        res_D = resumen_entero(D_real, D_vals, R)
        niveles[str(e)] = {
            "e": e,
            "L": {"real": L_real,
                  "resumen": resumen_entero(L_real, L_vals, R)},
            "D": {"real": D_real,
                  "resumen": res_D,
                  "etiqueta": etiqueta_extremo(res_D)},
        }
    return {
        "max_k": max_k,
        "c_1_1": c11,
        "c_1_k": c1k,
        "c_k_1": ck1,
        "niveles": niveles,
    }


def resumen_D_ge2(real_ex, null_ex_list, R, max_k):
    real_pares = pares_de(real_ex)
    val_pares = [pares_de(ex) for ex in null_ex_list]
    real_v = sum(real_pares.get((1, k), 0) - real_pares.get((k, 1), 0)
                 for k in range(3, max_k + 1))
    vals = []
    for p in val_pares:
        vals.append(sum(p.get((1, k), 0) - p.get((k, 1), 0)
                        for k in range(3, max_k + 1)))
    res = resumen_entero(real_v, vals, R)
    return {
        "rango_k": "k>=3",
        "real": real_v,
        "resumen": res,
        "etiqueta": etiqueta_extremo(res),
    }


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
    firmas_fam = {fam: {k: 0 for k in FIRMAS} for fam in FAM_ORDEN}
    firmas_tot = {k: 0 for k in FIRMAS}
    pure2_libres = 0
    resid_libres = 0
    paquetes_por_fam = {fam: 0 for fam in FAM_ORDEN}
    dc_ge2_total = 0
    m0_total = 0
    mge2_total = 0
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
            # contrato M1.9: particion exacta
            fallos.extend(validar_particion(
                real["firmas"], real["exactas"], f"{fam}:{pkg}."))
            # contra residuo_lam2_dc.json
            res_pkg = res["familias"][fam]["paquetes"][pkg]
            if real["cortes"] != res_pkg["cortes"]:
                fallos.append(
                    f"residuo {fam}:{pkg}.cortes: "
                    f"{real['cortes']}!={res_pkg['cortes']}")
            if real["lam2"] != res_pkg["lam2"]:
                fallos.append(
                    f"residuo {fam}:{pkg}.lam2: "
                    f"{real['lam2']}!={res_pkg['lam2']}")
            if sum(real["firmas"].values()) != res_pkg["dc_1"]:
                fallos.append(
                    f"residuo {fam}:{pkg}.dc_1: "
                    f"{sum(real['firmas'].values())}!={res_pkg['dc_1']}")
            if real["firmas"] != res_pkg["firmas"]:
                fallos.append(
                    f"residuo {fam}:{pkg}.firmas: "
                    f"{real['firmas']}!={res_pkg['firmas']}")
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
            m0_pkg = sum(1 for d in res_pkg["dc_ge2_detalle"]
                         if d["M"] == 0)
            mge2_pkg = sum(1 for d in res_pkg["dc_ge2_detalle"]
                           if d["M"] >= 2)
            dc_ge2_pkg = res_pkg["dc_ge2"]
            if m0_pkg + mge2_pkg != dc_ge2_pkg:
                fallos.append(
                    f"residuo {fam}:{pkg}.dc_ge2_detalle: "
                    f"{m0_pkg}+{mge2_pkg}!={dc_ge2_pkg}")
            dc_ge2_total += dc_ge2_pkg
            m0_total += m0_pkg
            mge2_total += mge2_pkg
            if len(filas) != real["cortes"]:
                fallos.append(f"cortes {fam}:{pkg}")
            for k in campos + ("pure2", "lam2_sin_unit"):
                reales_fam[fam][k] += real[k]
                reales_tot[k] += real[k]
            for k in FIRMAS:
                firmas_fam[fam][k] += real["firmas"][k]
                firmas_tot[k] += real["firmas"][k]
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
    if dc_ge2_total != 30 or m0_total != 20 or mge2_total != 10:
        fallos.append(
            f"descomposicion lam2: dc_ge2={dc_ge2_total} M0={m0_total} "
            f"Mge2={mge2_total} != 30/20/10")
    if firmas_tot["1_1"] != 1494 or firmas_tot["1_mayor"] != 701 or \
            firmas_tot["mayor_1"] != 1510 or firmas_tot["mayor_mayor"] != 0:
        fallos.append(f"firmas totales M1.4 inesperadas: {firmas_tot}")
    if sum(firmas_tot.values()) != 3705 or \
            reales_tot["lam2"] - 30 != 3705:
        fallos.append(
            f"total firmas {sum(firmas_tot.values())} != 3705 "
            f"o lam2-30 != 3705")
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
    # compuerta B real M1.7
    hb = h7["compuerta_B"]
    if hb.get("firmas_reales") != firmas_tot:
        fallos.append(
            f"compuerta_B firmas_reales: {firmas_tot}!={hb.get('firmas_reales')}")
    if hb.get("D_real") != firmas_tot["1_mayor"] - firmas_tot["mayor_1"]:
        fallos.append(f"compuerta_B D_real: {hb.get('D_real')}!="
                      f"{firmas_tot['1_mayor'] - firmas_tot['mayor_1']}")
    if hb.get("A_real") != firmas_tot["1_mayor"] + firmas_tot["mayor_1"]:
        fallos.append(f"compuerta_B A_real: {hb.get('A_real')}!="
                      f"{firmas_tot['1_mayor'] + firmas_tot['mayor_1']}")
    for fam in FAM_ORDEN:
        ref_f = hb["por_familia"][fam]
        if ref_f["firmas_reales"] != firmas_fam[fam]:
            fallos.append(
                f"compuerta_B {fam}.firmas_reales: "
                f"{firmas_fam[fam]}!={ref_f['firmas_reales']}")
        Df = firmas_fam[fam]["1_mayor"] - firmas_fam[fam]["mayor_1"]
        Af = firmas_fam[fam]["1_mayor"] + firmas_fam[fam]["mayor_1"]
        if ref_f["D"]["real_exacta"] != exacta(Fraction(Df)):
            fallos.append(
                f"compuerta_B {fam}.D.real: {Df}!={ref_f['D']['real_exacta']}")
        if ref_f["A"]["real_exacta"] != exacta(Fraction(Af)):
            fallos.append(
                f"compuerta_B {fam}.A.real: {Af}!={ref_f['A']['real_exacta']}")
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
        "firmas_reales": firmas_tot,
        "firmas_por_familia": firmas_fam,
        "D_real": firmas_tot["1_mayor"] - firmas_tot["mayor_1"],
        "A_real": firmas_tot["1_mayor"] + firmas_tot["mayor_1"],
        "lam2_descomposicion": {
            "lam2_total": reales_tot["lam2"],
            "dc_1": sum(firmas_tot.values()),
            "dc_ge2_total": dc_ge2_total,
            "dc_ge2_M0": m0_total,
            "dc_ge2_Mge2": mge2_total,
            "identidad_lam2_menos_30": reales_tot["lam2"] - 30,
        },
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
        "coincide_compuerta_B_real": not any(
            "compuerta_B" in f for f in fallos),
        "coincide_particion": not any("c_1_" in f or "par " in f
                                      for f in fallos),
    }
    if fallos:
        print("FALLO validacion real M1.4:", fallos[:8], file=sys.stderr)
    return registros, validacion


# ------------------------------------------------- validacion nulo y H6
def validar_nulo(resultados, registros, nulo_json, h7, fijos):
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
        "pure2": [0] * R, "lam2_sin_unit": [0] * R,
        "E": [0] * R, "W": [0] * R, "D": [0] * R,
    } for rec in registros}
    exactas_global = [{} for _ in range(R)]
    exactas_fam = {fam: [{} for _ in range(R)] for fam in FAM_ORDEN}
    exactas_libres = [{} for _ in range(R)]
    vistos = set()
    particion_fallos = 0
    for fila in resultados:
        idx, rep, acc, att, rs, br, met = fila
        rec = registros[idx]
        fam = rec["familia"]
        pkg = rec["paquete"]
        vistos.add((idx, rep))
        c = por_fam_rep[fam][rep]
        if c is None:
            c = {k: 0 for k in campos}
            c["firmas"] = {k: 0 for k in FIRMAS}
            por_fam_rep[fam][rep] = c
        s = por_fam_pkg[fam][pkg]
        for k in campos:
            c[k] += met[k]
            s[k] += met[k]
        for k in FIRMAS:
            c["firmas"][k] += met["firmas"][k]
        s["aceptados"] += acc
        s["intentos"] += att
        s["rechazados"] += rs
        s["rollbacks"] += br
        key = (fam, pkg)
        null_pkg[key]["pure2"][rep] = met["pure2"]
        null_pkg[key]["lam2_sin_unit"][rep] = met["lam2_sin_unit"]
        null_pkg[key]["E"][rep] = met["E"]
        null_pkg[key]["W"][rep] = met["W"]
        null_pkg[key]["D"][rep] = met["D"]
        if particion_fallos < 8:
            pf = validar_particion(
                met["firmas"], met["exactas"],
                f"nulo {fam}:{pkg}:r{rep}.")
            if pf:
                particion_fallos += 1
                fallos.extend(pf[:2])
        agregar_exactas(exactas_global[rep], met["exactas"])
        agregar_exactas(exactas_fam[fam][rep], met["exactas"])
        if pkg not in fijos[fam]:
            agregar_exactas(exactas_libres[rep], met["exactas"])
    if len(vistos) != len(registros) * R:
        fallos.append(f"replicas incompletas: {len(vistos)} != "
                      f"{len(registros) * R}")
    # por familia (M1.4)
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
    # agregado (M1.4)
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
    fijos_obs = {fam: sorted(pkg for pkg, v in por_fam_pkg[fam].items()
                             if v["aceptados"] == 0)
                 for fam in FAM_ORDEN}
    for fam in FAM_ORDEN:
        if fijos_obs[fam] != nulo_json["paquetes_fijos"][fam]:
            fallos.append(
                f"M1.4 paquetes_fijos {fam}: {fijos_obs[fam]}!="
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

    # ---------------------------------------- compuerta B nula M1.7
    val_b = {"fallos": [], "firmas_por_replica_ok": True,
             "resumen_global_ok": True, "por_familia": {}}
    hb = h7["compuerta_B"]
    rep_firmas = []
    for rep in range(R):
        fg = {k: sum(por_fam_rep[fam][rep]["firmas"][k]
                     for fam in FAM_ORDEN) for k in FIRMAS}
        rep_firmas.append(fg)
    for rep in range(R):
        ref = hb["firmas_por_replica"][rep]
        for k in FIRMAS:
            if rep_firmas[rep][k] != ref.get(k):
                val_b["firmas_por_replica_ok"] = False
                val_b["fallos"].append(
                    f"compuerta_B firma r{rep}.{k}: "
                    f"{rep_firmas[rep][k]}!={ref.get(k)}")
    # global D/A
    real_firmas = {k: 0 for k in FIRMAS}
    for rec in registros:
        for k in FIRMAS:
            real_firmas[k] += rec["real"]["firmas"][k]
    D_real = real_firmas["1_mayor"] - real_firmas["mayor_1"]
    A_real = real_firmas["1_mayor"] + real_firmas["mayor_1"]
    D_vals = [f["1_mayor"] - f["mayor_1"] for f in rep_firmas]
    A_vals = [f["1_mayor"] + f["mayor_1"] for f in rep_firmas]
    resD = resumen_entero(D_real, D_vals, R)
    resA = resumen_entero(A_real, A_vals, R)
    claves_res = set(resD.keys())
    for nombre, got, ref in (("D", resD, hb["D"]), ("A", resA, hb["A"])):
        for k in sorted(claves_res):
            if got.get(k) != ref.get(k):
                val_b["resumen_global_ok"] = False
                val_b["fallos"].append(
                    f"compuerta_B {nombre}.{k}: {got.get(k)}!={ref.get(k)}")
    # por familia
    for fam in FAM_ORDEN:
        rf = {k: 0 for k in FIRMAS}
        for rec in registros:
            if rec["familia"] != fam:
                continue
            for k in FIRMAS:
                rf[k] += rec["real"]["firmas"][k]
        Df = rf["1_mayor"] - rf["mayor_1"]
        Af = rf["1_mayor"] + rf["mayor_1"]
        Dv = [por_fam_rep[fam][r]["firmas"]["1_mayor"]
              - por_fam_rep[fam][r]["firmas"]["mayor_1"] for r in range(R)]
        Av = [por_fam_rep[fam][r]["firmas"]["1_mayor"]
              + por_fam_rep[fam][r]["firmas"]["mayor_1"] for r in range(R)]
        resDf = resumen_entero(Df, Dv, R)
        resAf = resumen_entero(Af, Av, R)
        ref_f = hb["por_familia"][fam]
        mal = []
        for nombre, got, ref in (("D", resDf, ref_f["D"]),
                                 ("A", resAf, ref_f["A"])):
            for k in sorted(claves_res):
                if got.get(k) != ref.get(k):
                    mal.append(f"{nombre}.{k}: {got.get(k)}!={ref.get(k)}")
        if rf != ref_f["firmas_reales"]:
            mal.append("firmas_reales")
        if mal:
            val_b["fallos"].append(f"compuerta_B {fam}: {mal[:3]}")
        val_b["por_familia"][fam] = {
            "coincide": not mal,
            "D_obtenido": resDf,
            "A_obtenido": resAf,
        }
    val_b["coincide"] = not val_b["fallos"]
    fallos.extend(val_b["fallos"])

    return (null_pkg, por_fam_rep, agr, exactas_global,
            exactas_fam, exactas_libres, val_h6, val_b, fallos)


# ------------------------------------------------------------- hipotesis
def _claves(registros, fijos, ambito="todos"):
    claves = [(rec["familia"], rec["paquete"]) for rec in registros]
    if ambito == "libres":
        return [k for k in claves if k[1] not in fijos[k[0]]]
    if ambito in FAM_ORDEN:
        return [k for k in claves if k[0] == ambito]
    return claves


def _real_exactas(real_map, claves):
    agg = {}
    for key in claves:
        agregar_exactas(agg, real_map[key]["exactas"])
    return agg


def _series_por_ambito(registros, real_map, null_pkg, exactas_global,
                       exactas_fam, exactas_libres, fijos, R):
    """Prepara series real/nulo de E, W, D, Q, exactas, por ambito."""
    ambitos = {"total_57": _claves(registros, fijos, "todos"),
               "libres_39": _claves(registros, fijos, "libres")}
    for fam in FAM_ORDEN:
        ambitos[f"familia_{fam}"] = _claves(registros, fijos, fam)

    out = {}
    for nombre, claves in ambitos.items():
        real_ex = _real_exactas(real_map, claves)
        if nombre == "total_57":
            null_ex_list = exactas_global
        elif nombre == "libres_39":
            null_ex_list = exactas_libres
        else:
            fam = nombre.replace("familia_", "")
            null_ex_list = exactas_fam[fam]
        E_real = sum(real_map[k]["E"] for k in claves)
        W_real = sum(real_map[k]["W"] for k in claves)
        D_real = sum(real_map[k]["D"] for k in claves)
        Q_real = sum(real_map[k]["D"] ** 2 for k in claves)
        E_vals = [sum(null_pkg[k]["E"][r] for k in claves)
                  for r in range(R)]
        W_vals = [sum(null_pkg[k]["W"][r] for k in claves)
                  for r in range(R)]
        D_vals = [sum(null_pkg[k]["D"][r] for k in claves)
                  for r in range(R)]
        Q_vals = [sum(null_pkg[k]["D"][r] ** 2 for k in claves)
                  for r in range(R)]
        out[nombre] = {
            "claves": claves,
            "real_exactas": real_ex,
            "null_exactas": null_ex_list,
            "E_real": E_real, "E_vals": E_vals,
            "W_real": W_real, "W_vals": W_vals,
            "D_real": D_real, "D_vals": D_vals,
            "Q_real": Q_real, "Q_vals": Q_vals,
        }
    return out


def hipotesis_exceso(series, R):
    global_s = series["total_57"]
    res_E = resumen_entero(global_s["E_real"], global_s["E_vals"], R)
    p_ge = Fraction(res_E["p_ge_exacta"])
    p_le = Fraction(res_E["p_le_exacta"])
    media = Fraction(res_E["nulo_media_exacta"])
    if p_ge == UNO_65 and media < global_s["E_real"]:
        ver = "EXCESO_DE_GRADO_NO_FORZADO_POR_GRADOS"
    elif p_le == UNO_65 and media > global_s["E_real"]:
        ver = "DEFICIT_DE_GRADO_RESPECTO_AL_NULO"
    else:
        ver = "COMPATIBLE_CON_GRADOS"
    libres = series["libres_39"]
    res_lib = resumen_entero(libres["E_real"], libres["E_vals"], R)
    por_fam = {}
    tabla_fam = {}
    for fam in FAM_ORDEN:
        s = series[f"familia_{fam}"]
        rf = resumen_entero(s["E_real"], s["E_vals"], R)
        por_fam[fam] = {"E_real": s["E_real"], "E_resumen": rf}
        tabla_fam[fam] = tabla_exacta(
            s["real_exactas"], s["null_exactas"], R)
    tabla = tabla_exacta(
        global_s["real_exactas"], global_s["null_exactas"], R)
    return {
        "veredicto": ver,
        "E_real": global_s["E_real"],
        "E_por_replica": global_s["E_vals"],
        "E_resumen": res_E,
        "libres_39": {"E_real": libres["E_real"], "E_resumen": res_lib},
        "por_familia": por_fam,
        "tabla_exacta": tabla,
        "tabla_exacta_por_familia": tabla_fam,
        "fallos": [],
    }


def hipotesis_asim_ponderada(series, R):
    global_s = series["total_57"]
    res_W = resumen_entero(global_s["W_real"], global_s["W_vals"], R)
    p_le = Fraction(res_W["p_le_exacta"])
    p_ge = Fraction(res_W["p_ge_exacta"])
    if p_le == UNO_65 or p_ge == UNO_65:
        ver = "ASIMETRIA_PONDERADA_NO_FORZADA_POR_GRADOS"
    else:
        ver = "COMPATIBLE_CON_GRADOS"
    libres = series["libres_39"]
    res_lib = resumen_entero(libres["W_real"], libres["W_vals"], R)
    por_fam = {}
    for fam in FAM_ORDEN:
        s = series[f"familia_{fam}"]
        rf = resumen_entero(s["W_real"], s["W_vals"], R)
        por_fam[fam] = {"W_real": s["W_real"], "W_resumen": rf}
    tabla = tabla_exacta(
        global_s["real_exactas"], global_s["null_exactas"], R)
    max_k = tabla["max_k"]
    d_e1 = tabla["niveles"]["1"]["D"]
    D_ge2 = resumen_D_ge2(
        global_s["real_exactas"], global_s["null_exactas"], R, max_k)
    por_nivel = {}
    for e_str, entry in sorted(tabla["niveles"].items(), key=lambda kv: int(kv[0])):
        e = int(e_str)
        if e >= 1:
            por_nivel[e_str] = {
                "e": e,
                "real": entry["D"]["real"],
                "resumen": entry["D"]["resumen"],
                "etiqueta": entry["D"]["etiqueta"],
            }
    # desglose por familia de los dos contrastes secundarios preinscritos
    desglose_fam = {}
    for fam in FAM_ORDEN:
        s = series[f"familia_{fam}"]
        tf = tabla_exacta(s["real_exactas"], s["null_exactas"], R)
        d1f = tf["niveles"]["1"]["D"]
        dgf = resumen_D_ge2(
            s["real_exactas"], s["null_exactas"], R, tf["max_k"])
        desglose_fam[fam] = {
            "D_e_1": {"real": d1f["real"], "resumen": d1f["resumen"],
                      "etiqueta": d1f["etiqueta"]},
            "D_e_ge2": dgf,
        }
    return {
        "veredicto": ver,
        "W_real": global_s["W_real"],
        "W_por_replica": global_s["W_vals"],
        "W_resumen": res_W,
        "libres_39": {"W_real": libres["W_real"], "W_resumen": res_lib},
        "por_familia": por_fam,
        "contrastes_secundarios": {
            "D_e_1": {"e": 1, "real": d_e1["real"],
                      "resumen": d_e1["resumen"],
                      "etiqueta": d_e1["etiqueta"]},
            "D_e_ge2": D_ge2,
            "por_nivel": por_nivel,
            "por_familia": desglose_fam,
            "nota": ("contrastes secundarios; no cambian el veredicto "
                     "primario de H_B_ASIM_PONDERADA"),
        },
        "tabla_exacta": tabla,
        "fallos": [],
    }


def hipotesis_mezcla(series, real_map, null_pkg, registros, fijos, R):
    global_s = series["total_57"]
    res_Q = resumen_entero(global_s["Q_real"], global_s["Q_vals"], R)
    p_ge = Fraction(res_Q["p_ge_exacta"])
    p_le = Fraction(res_Q["p_le_exacta"])
    media = Fraction(res_Q["nulo_media_exacta"])
    if p_ge == UNO_65 and media < global_s["Q_real"]:
        ver = "MEZCLA_CONCENTRADA_NO_FORZADA_POR_GRADOS"
    elif p_le == UNO_65 and media > global_s["Q_real"]:
        ver = "MEZCLA_MAS_UNIFORME_QUE_EL_NULO"
    else:
        ver = "MEZCLA_COMPATIBLE_CON_GRADOS"
    libres = series["libres_39"]
    res_lib = resumen_entero(libres["Q_real"], libres["Q_vals"], R)
    por_fam = {}
    for fam in FAM_ORDEN:
        s = series[f"familia_{fam}"]
        rf = resumen_entero(s["Q_real"], s["Q_vals"], R)
        por_fam[fam] = {"Q_real": s["Q_real"], "Q_resumen": rf}
    # tabla por paquete D_p real + resumen nulo
    por_paquete = {fam: {} for fam in FAM_ORDEN}
    claves = _claves(registros, fijos, "todos")
    for fam, pkg in claves:
        key = (fam, pkg)
        dr = real_map[key]["D"]
        dv = null_pkg[key]["D"]
        por_paquete[fam][pkg] = {
            "D_real": dr,
            "fijo": pkg in fijos[fam],
            "D_resumen": resumen_entero(dr, dv, R),
        }
    # signos
    def cuenta_signos(cl):
        pos = sum(1 for k in cl if real_map[k]["D"] > 0)
        neg = sum(1 for k in cl if real_map[k]["D"] < 0)
        cer = sum(1 for k in cl if real_map[k]["D"] == 0)
        return {"positivos": pos, "negativos": neg, "ceros": cer}
    signos = {
        "total_57": cuenta_signos(_claves(registros, fijos, "todos")),
        "libres_39": cuenta_signos(_claves(registros, fijos, "libres")),
        "por_familia": {
            fam: cuenta_signos(_claves(registros, fijos, fam))
            for fam in FAM_ORDEN
        },
    }
    contrib = sorted(
        claves,
        key=lambda k: (-abs(real_map[k]["D"]), k[0], k[1]))
    contribuyentes = []
    for fam, pkg in contrib[:10]:
        key = (fam, pkg)
        contribuyentes.append({
            "familia": fam, "paquete": pkg,
            "D_real": real_map[key]["D"],
            "fijo": pkg in fijos[fam],
            "D_resumen": por_paquete[fam][pkg]["D_resumen"],
        })
    return {
        "veredicto": ver,
        "Q_real": global_s["Q_real"],
        "Q_por_replica": global_s["Q_vals"],
        "Q_resumen": res_Q,
        "libres_39": {"Q_real": libres["Q_real"], "Q_resumen": res_lib},
        "por_familia": por_fam,
        "por_paquete": por_paquete,
        "signos": signos,
        "contribuyentes": contribuyentes,
        "fallos": [],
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
        "experimento": "M1.9 proyeccion de segundo nivel de la compuerta B",
        "preregistro": fuente(PREREG),
        "definicion": (
            "Contraste prerregistrado de la proyeccion de segundo nivel de "
            "la compuerta B: grados exactos (in(w), out(w)) del nodo unitario "
            "perdido en cortes lambda=2 dc=1, familias c_{1,k}/c_{k,1}, "
            "niveles de exceso e, exceso total E, asimetria ponderada W y "
            "mezcla Q por paquete. Nulo de grados M1.4 (Maslov-Sneppen, R=64, "
            "semilla 20261228) validado contra nulo_grados.json, H6 y la "
            "compuerta B de hipotesis_m1_7.json; sin mezclar con el nulo de "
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
    print(f"validacion real M1.4/B: {val_real['paquetes']} paquetes, "
          f"cortes={val_real['totales_reales']['cortes']} "
          f"firmas={val_real['firmas_reales']}", flush=True)

    fijos = {fam: set(nulo_json["paquetes_fijos"][fam])
             for fam in FAM_ORDEN}
    resultados = correr_nulo(registros)
    (null_pkg, por_fam_rep, agr, exactas_global, exactas_fam,
     exactas_libres, val_h6, val_b, fallos_nulo) = validar_nulo(
        resultados, registros, nulo_json, h7, fijos)
    if fallos_nulo:
        print("FALLO reproduccion M1.4/H6/B:", fallos_nulo[:8],
              file=sys.stderr)
        return 1
    print("validacion nulo M1.4/H6/B: fallos 0", flush=True)

    real_map = {(rec["familia"], rec["paquete"]): rec["real"]
                for rec in registros}
    series = _series_por_ambito(
        registros, real_map, null_pkg, exactas_global, exactas_fam,
        exactas_libres, fijos, REPLICAS)

    h1 = hipotesis_exceso(series, REPLICAS)
    h2 = hipotesis_asim_ponderada(series, REPLICAS)
    h3 = hipotesis_mezcla(
        series, real_map, null_pkg, registros, fijos, REPLICAS)
    for nombre, h in (("H_B_EXCESO", h1),
                      ("H_B_ASIM_PONDERADA", h2),
                      ("H_B_MEZCLA", h3)):
        if h["fallos"]:
            print(f"FALLO {nombre}:", h["fallos"], file=sys.stderr)
            return 1
    print(f"1 H_B_EXCESO: {h1['veredicto']} E={h1['E_real']} "
          f"media={h1['E_resumen']['nulo_media']} "
          f"p_ge={h1['E_resumen']['p_ge_exacta']} "
          f"p_le={h1['E_resumen']['p_le_exacta']}", flush=True)
    print(f"2 H_B_ASIM_PONDERADA: {h2['veredicto']} W={h2['W_real']} "
          f"media={h2['W_resumen']['nulo_media']} "
          f"p_ge={h2['W_resumen']['p_ge_exacta']} "
          f"p_le={h2['W_resumen']['p_le_exacta']} "
          f"D_e1={h2['contrastes_secundarios']['D_e_1']['etiqueta']} "
          f"D_ege2={h2['contrastes_secundarios']['D_e_ge2']['etiqueta']}",
          flush=True)
    print(f"3 H_B_MEZCLA: {h3['veredicto']} Q={h3['Q_real']} "
          f"media={h3['Q_resumen']['nulo_media']} "
          f"p_ge={h3['Q_resumen']['p_ge_exacta']} "
          f"p_le={h3['Q_resumen']['p_le_exacta']}", flush=True)

    salida["validaciones"] = {
        "autotest_instrumento": at,
        "validacion_real_M1_4": val_real,
        "reproduccion_nulo_M1_4": {
            "coincide": True,
            "fallos": [],
        },
        "validacion_H6_M1_4": val_h6,
        "validacion_compuerta_B_M1_7": val_b,
    }
    salida["H_B_EXCESO"] = h1
    salida["H_B_ASIM_PONDERADA"] = h2
    salida["H_B_MEZCLA"] = h3
    salida["veredictos"] = [
        {"id": 1, "hipotesis": "H_B_EXCESO",
         "veredicto": h1["veredicto"]},
        {"id": 2, "hipotesis": "H_B_ASIM_PONDERADA",
         "veredicto": h2["veredicto"]},
        {"id": 3, "hipotesis": "H_B_MEZCLA",
         "veredicto": h3["veredicto"]},
    ]
    salida["sintesis"] = {
        "H_B_EXCESO": h1["veredicto"],
        "H_B_ASIM_PONDERADA": h2["veredicto"],
        "H_B_MEZCLA": h3["veredicto"],
        "D_e_1": h2["contrastes_secundarios"]["D_e_1"]["etiqueta"],
        "D_e_ge2": h2["contrastes_secundarios"]["D_e_ge2"]["etiqueta"],
    }
    SALIDA.write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print("-> hipotesis_m1_9.json", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
