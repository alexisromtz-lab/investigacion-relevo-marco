#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M1.7: cinco hipotesis pendientes y compuerta B (prerregistro M1.7).

Prerregistro congelado en `PREREGISTRO_M1_7.md` antes de este script. Orden
fijo de contraste:

  1. H_SIGNATURE_M  validacion estructural exacta M1.6 <-> incidencia (29 pkgs)
  2. H_6_NOFORZADOS nulo de grados M1.4 sobre 4 paquetes (6 hojas 2_ciclo)
  3. H_DC2_FAMILIA  Spearman exacto dc_ge2/lam2 vs n_L por familia (R=4096)
  4. H_ABS2_NULO    tasa de promocion de bloque unitario en el nulo M1.4
  5. H_LAMBDA4_CON  separacion lam=4 con/sin cadena en M1.4 y top-5
  B. nulo de firma para asimetria (solo si se abre la compuerta)

Sin red, sin reloj, sin float en logica ni artefactos (JSON externos de
incidencia cargados con parse_float=str). Salida: `hipotesis_m1_7.json`.
"""
import hashlib
import json
import math
import os
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))

from marco import (Abs, _rel, aristas_de, cargar_familia, cortes_de_paquete,  # noqa: E402
                   familias, preparar)
from nulo_grados import (ENTREMEZCLA, FAM_ORDEN, MASTER, REPLICAS,  # noqa: E402
                         RNG, autotest_rapido, exacta, puentes_fuertes,
                         rewire, seleccionar_muestra, semilla_de)

RESIDUO = AQUI / "residuo_lam2_dc.json"
NULO = AQUI / "nulo_grados.json"
UMBRAL = AQUI / "umbral_relativo.json"
CONTROL = AQUI / "control_cola_pesada.json"
PREREG = AQUI / "PREREGISTRO_M1_7.md"
INC_DIR = RAIZ / "lanzamiento-corpus" / "investigacion-geometria-incidencia"
INC_JSON = INC_DIR / "geometria_incidencia_resultado.json"
INC_PY = INC_DIR / "geometria_incidencia.py"
SALIDA = AQUI / "hipotesis_m1_7.json"

FAMILIAS = ("T3", "wheels_29", "pypi_90")
FIRMAS = ("1_1", "1_mayor", "mayor_1", "mayor_mayor")
NO_FORZADOS_PKGS = ("cohere", "dagster", "huggingface_hub", "mlflow")


# ------------------------------------------------------------------ utilidades
def d6(x):
    """Trunca a 6 decimales un Fraction (con signo), sin float."""
    signo = "-" if x < 0 else ""
    a = -x if x < 0 else x
    q, _ = divmod(a.numerator * 10 ** 6, a.denominator)
    return f"{signo}{q // 10 ** 6}.{q % 10 ** 6:06d}"


def frac_txt(txt):
    """Fraccion exacta desde 'a/b' o decimal textual; nunca float."""
    if isinstance(txt, int):
        return Fraction(txt)
    s = str(txt)
    if "/" in s:
        a, b = s.split("/", 1)
        return Fraction(int(a), int(b))
    return Fraction(s)


def cargar_json(p, floats_como_texto=False):
    txt = p.read_text(encoding="utf-8")
    if floats_como_texto:
        return json.loads(txt, parse_float=str)
    return json.loads(txt)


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


# ------------------------------------------- medicion rapida extendida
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


def medir_grafo(n, edges, targets=None, con_firmas=False, con_pure2=False):
    """Metricas de un digrafo fuertemente conexo (L): cortes y extras M1.7."""
    if n < 2:
        base = {"cortes": 0, "sin_cadena": 0, "lam4_sin_cadena": 0,
                "lam4_con_cadena": 0, "lam2": 0, "sin_lam_lt4": 0,
                "unit_int": 0}
        if con_firmas:
            base["firmas"] = {k: 0 for k in FIRMAS}
        if con_pure2:
            base["pure2"] = 0
            base["targets"] = {}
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
    }
    pred = [-1] * n
    succ = [-1] * n
    if con_pure2:
        for a, b in edges:
            if outdeg[a] == 1:
                succ[a] = b
            if indeg[b] == 1:
                pred[b] = a
    if con_firmas:
        firmas = {k: 0 for k in FIRMAS}
        for l, _c, _u, w in lista:
            if l == 2 and w is not None:
                i, o = indeg[w], outdeg[w]
                k = ("1" if i == 1 else "mayor") + "_" + \
                    ("1" if o == 1 else "mayor")
                firmas[k] += 1
        met["firmas"] = firmas
    if con_pure2:
        pure2_nodes = []
        for w in range(n):
            if indeg[w] == 1 and outdeg[w] == 1 and pred[w] == succ[w]:
                if _fuerte_sin(n, adj, radj, w):
                    pure2_nodes.append((w, pred[w]))
        met["pure2"] = len(pure2_nodes)
        estados = {}
        if targets:
            pdict = {w: h for w, h in pure2_nodes}
            for w, hub in targets:
                if w in pdict:
                    estados[str(w)] = {
                        "es_2_ciclo": True,
                        "mismo_hub": pdict[w] == hub,
                    }
                else:
                    estados[str(w)] = {
                        "es_2_ciclo": False,
                        "mismo_hub": False,
                    }
        met["targets"] = estados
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
    met = medir_grafo(n, edges, targets=rec.get("targets"),
                      con_firmas=rec.get("con_firmas", False),
                      con_pure2=rec.get("con_pure2", False))
    return (idx, rep, acc, att, rs, br, met)


def correr_nulo(registros):
    tareas = [(idx, rep) for idx in range(len(registros))
              for rep in range(REPLICAS)]
    max_workers = min(8, os.cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=max_workers,
                             initializer=_init_worker,
                             initargs=(registros,)) as pool:
        return list(pool.map(_tarea, tareas, chunksize=1))


# ------------------------------------------------------- grafo L de un paquete
def grafo_L(p):
    g, aL = preparar(p["nodos"], aristas_de(p))
    ln = sorted(g["ln"])
    idx = {v: i for i, v in enumerate(ln)}
    edges = tuple(sorted((idx[u], idx[v])
                         for u in ln for v, _ in aL.get(u, ())))
    names = [p["nodos"][v] for v in ln]
    return g, aL, ln, idx, edges, names


def estructura_L(g, aL):
    succ = defaultdict(set)
    pred = defaultdict(set)
    for x in g["ln"]:
        for y, _k in aL.get(x, ()):
            succ[x].add(y)
            pred[y].add(x)
    return pred, succ


# ======================================================= 1) H_SIGNATURE_M
def hipotesis_signature_m(res, inc):
    ws = res["familias"]["wheels_29"]["paquetes"]
    fallos = []
    por_paquete = {}
    pkgs = sorted(ws)
    if len(pkgs) != 29:
        fallos.append(f"wheels_29 tiene {len(pkgs)} paquetes, no 29")
    if set(pkgs) != set(inc["reales_por_paquete"]):
        fallos.append("conjunto de paquetes no coincide con incidencia")
    tot = Counter()
    for pkg in pkgs:
        st = ws[pkg]
        m = inc["reales_por_paquete"][pkg]["M"]
        inc_pairs = sorted(
            [(x["hub"], x["hoja"]) for x in m.get("pairs_pure2", [])])
        our_pairs = sorted(
            [(x["hub"], x["hoja"]) for x in st.get("pares_pure2", [])])
        chk = {
            "bloque1_leaves": (
                m["leaves"] == st["nodos_1_1"]
                == m["chains"] + m["pure2"]
                == st["nodos_1_1_cadena_simetrica"]
                + st["nodos_1_1_2_ciclo"]),
            "bloque2_chains": (
                m["chains"] == st["nodos_1_1_cadena_simetrica"]),
            "bloque3_pure2": (
                m["pure2"] == st["nodos_1_1_2_ciclo"]),
            "bloque4_firmas": (
                st["firmas"]["1_1"] == 2 * m["leaves"]
                and st["firmas"]["1_mayor"] == m["in1"] - m["leaves"]
                and st["firmas"]["mayor_1"] == m["out1"] - m["leaves"]
                and m["in1"] + m["out1"] == st["dc_1"]
                and st["firmas"]["mayor_mayor"] == 0),
            "bloque5_M": (
                m["M_entries"] == st["M_entries"]
                and m["max_diag"] == st["max_diag"]
                and m["max_secante"] == st["max_secante"]
                and inc_pairs == our_pairs),
        }
        ok = all(chk.values())
        if not ok:
            fallos.append(f"{pkg}: bloques falsos {sorted(k for k,v in chk.items() if not v)}")
        por_paquete[pkg] = {
            "leaves": st["nodos_1_1"],
            "chains": st["nodos_1_1_cadena_simetrica"],
            "pure2": st["nodos_1_1_2_ciclo"],
            "in1": m["in1"], "out1": m["out1"], "dc_1": st["dc_1"],
            "firmas": st["firmas"],
            "M_entries": st["M_entries"],
            "inc_M_entries": m["M_entries"],
            "max_diag": st["max_diag"],
            "max_secante": st["max_secante"],
            "pares_pure2": our_pairs,
            "checks": chk,
            "coincide": ok,
        }
        for k in ("leaves", "chains", "pure2"):
            tot[k] += st[f"nodos_1_1{'_cadena_simetrica' if k=='chains' else '_2_ciclo' if k=='pure2' else ''}"]
    controles = {
        "stripe_187_0_secante17": (
            por_paquete["stripe"]["leaves"] == 187
            and por_paquete["stripe"]["chains"] == 187
            and por_paquete["stripe"]["pure2"] == 0
            and por_paquete["stripe"]["max_secante"] == 17),
        "qdrant_10_0_10_diag10": (
            por_paquete["qdrant-client"]["leaves"] == 10
            and por_paquete["qdrant-client"]["chains"] == 0
            and por_paquete["qdrant-client"]["pure2"] == 10
            and por_paquete["qdrant-client"]["max_diag"] == 10),
        "globales_967_946_21": (
            tot["leaves"] == 967 and tot["chains"] == 946
            and tot["pure2"] == 21),
    }
    if not all(controles.values()):
        fallos.append(f"controles nominales fallos: {controles}")
    veredicto = "VALIDADA" if not fallos and all(
        v["coincide"] for v in por_paquete.values()) else "FALSADA"
    return {
        "veredicto": veredicto,
        "paquetes_validados": sum(
            1 for v in por_paquete.values() if v["coincide"]),
        "paquetes_total": len(por_paquete),
        "por_paquete": por_paquete,
        "totales": {"leaves": tot["leaves"], "chains": tot["chains"],
                    "pure2": tot["pure2"]},
        "controles": controles,
        "fallos": fallos,
    }


# ======================================================= 3) H_DC2_FAMILIA
def rangos_medios(vals):
    """Rangos medios exactos (Fractions) con empates."""
    n = len(vals)
    orden = sorted(range(n), key=lambda i: vals[i])
    out = [None] * n
    i = 0
    while i < n:
        j = i + 1
        while j < n and vals[orden[j]] == vals[orden[i]]:
            j += 1
        r = Fraction(i + 1 + j, 2)  # media de i+1 .. j (1-based)
        for k in range(i, j):
            out[orden[k]] = r
        i = j
    return out


def rho_pearson_ranks(rx, ry):
    """rho = N/sqrt(D) exacto como (Fraction N, Fraction D>0)."""
    n = len(rx)
    mx = sum(rx, Fraction(0)) / n
    my = sum(ry, Fraction(0)) / n
    sxy = sum((rx[i] - mx) * (ry[i] - my) for i in range(n))
    sxx = sum((rx[i] - mx) ** 2 for i in range(n))
    syy = sum((ry[i] - my) ** 2 for i in range(n))
    return sxy, sxx * syy


def rho_le(r1, r2):
    """Compara exactamente N1/sqrt(D1) <= N2/sqrt(D2)."""
    n1, d1 = r1
    n2, d2 = r2
    if d1 <= 0 or d2 <= 0:
        raise ValueError("D no positivo en rho")
    if n1 < 0 and n2 >= 0:
        return True
    if n1 >= 0 and n2 < 0:
        return False
    if n1 >= 0 and n2 >= 0:
        return n1 * n1 * d2 <= n2 * n2 * d1
    return n1 * n1 * d2 >= n2 * n2 * d1


def rho_d6(r):
    """Decimal truncado a 6 cifras de N/sqrt(D), sin float."""
    n, d = r
    if d <= 0:
        return "0.000000"
    signo = "-" if n < 0 else ""
    a = -n if n < 0 else n
    # q = floor(1e6 * n / sqrt(d)); q^2 <= 1e12 * n^2 / d
    # n=a.num/a.den, d=d.num/d.den
    num = a.numerator * a.numerator * d.denominator * 10 ** 12
    den = a.denominator * a.denominator * d.numerator
    q = math.isqrt(num // den)
    return f"{signo}{q // 10 ** 6}.{q % 10 ** 6:06d}"


def hipotesis_dc2(res):
    R = 4096
    por_fam = {}
    dist_dc2 = []
    esperado_n = {"T3": 30, "wheels_29": 27, "pypi_90": 51}
    fallos = []
    for fam in FAMILIAS:
        paquetes = res["familias"][fam]["paquetes"]
        sel = []
        for pkg in sorted(paquetes):
            st = paquetes[pkg]
            if st["lam2"] > 0:
                x = int(st["n_L"])
                y = Fraction(st["dc_ge2"], st["lam2"])
                sel.append((pkg, x, y))
            if st["dc_ge2"] > 0:
                dist_dc2.append({
                    "familia": fam, "paquete": pkg,
                    "base_n": st["n_L"], "lam2": st["lam2"],
                    "dc_ge2": st["dc_ge2"],
                    "fraccion": exacta(Fraction(st["dc_ge2"], st["lam2"]))})
        if len(sel) != esperado_n[fam]:
            fallos.append(
                f"H_DC2 {fam}: {len(sel)} paquetes con lam2>0 != {esperado_n[fam]}")
        xs = [Fraction(v[1]) for v in sel]
        ys = [v[2] for v in sel]
        rx = rangos_medios(xs)
        ry = rangos_medios(ys)
        obs = rho_pearson_ranks(rx, ry)
        semilla = int.from_bytes(hashlib.sha256(
            f"20261229|H_DC2_FAMILIA|{fam}".encode("utf-8")).digest()[:8],
            "big")
        rng = RNG(semilla)
        vals = []
        n = len(sel)
        for _ in range(R):
            arr = list(range(n))
            for i in range(n - 1, 0, -1):
                j = rng.below(i + 1)
                arr[i], arr[j] = arr[j], arr[i]
            ry_perm = [ry[arr[i]] for i in range(n)]
            vals.append(rho_pearson_ranks(rx, ry_perm))
        le = sum(1 for v in vals if rho_le(v, obs))
        ge = sum(1 for v in vals if rho_le(obs, v))
        p_le = Fraction(1 + le, R + 1)
        p_ge = Fraction(1 + ge, R + 1)
        p_bil = min(Fraction(1), 2 * min(p_le, p_ge))
        rho_neg = obs[0] < 0
        asoc_neg_sig = rho_neg and p_le <= Fraction(1, 100)
        ver = ("ASOCIACION_NEGATIVA_SIGNIFICATIVA" if asoc_neg_sig
               else "SIN_ASOCIACION_NEGATIVA_SIGNIFICATIVA")
        por_fam[fam] = {
            "n_paquetes": n,
            "semilla": semilla,
            "R": R,
            "rho": rho_d6(obs),
            "rho_exacta": {"N": exacta(obs[0]), "D": exacta(obs[1])},
            "signo_negativo": rho_neg,
            "p_le": d6(p_le), "p_le_exacta": exacta(p_le),
            "p_ge": d6(p_ge), "p_ge_exacta": exacta(p_ge),
            "p_bilateral": d6(p_bil), "p_bilateral_exacta": exacta(p_bil),
            "veredicto": ver,
            "paquetes": [
                {"paquete": p, "base_n": x, "lam2": None,
                 "y_dc2_lam2": exacta(y)} for p, x, y in sel],
        }
        # completar lam2 real para trazabilidad
        for item in por_fam[fam]["paquetes"]:
            item["lam2"] = paquetes[item["paquete"]]["lam2"]
            item["dc_ge2"] = paquetes[item["paquete"]]["dc_ge2"]
    tods = all(v["veredicto"] == "ASOCIACION_NEGATIVA_SIGNIFICATIVA"
               for v in por_fam.values())
    veredicto = "NO_RECHAZA" if tods else "RECHAZA"
    return {
        "veredicto": veredicto,
        "interpretacion": (
            "NO_RECHAZA el artefacto universal de talla/PyPI (las tres "
            "familias con asociacion negativa significativa)"
            if tods else
            "RECHAZA el artefacto universal de talla/PyPI (alguna familia "
            "con rho_s>=0 o p_le>1/100)"),
        "universo": ("paquetes con lam2>0 en residuo_lam2_dc.json; "
                     "x=base_n=n_L, y=dc_ge2/lam2"),
        "por_familia": por_fam,
        "paquetes_con_dc_ge2": sorted(
            dist_dc2, key=lambda z: (z["familia"], z["paquete"])),
        "criterio_rechazo": (
            "RECHAZA si alguna familia tiene rho>=0 o p_le>1/100"),
        "fallos": fallos,
    }


# ======================================================= 2) H_6_NOFORZADOS
def construir_registros_h6(brutos, res):
    ws = res["familias"]["wheels_29"]["paquetes"]
    registros = []
    fallos = []
    validacion = {"paquetes": 0, "fallos": fallos, "detalle": {}}
    for pkg in NO_FORZADOS_PKGS:
        p = brutos["wheels_29"]["paquetes"][pkg]
        g, aL, ln, idx, edges, names = grafo_L(p)
        n = len(names)
        m = len(edges)
        name_to_i = {names[i]: i for i in range(n)}
        # pares pure2 sellados en M1.6
        pares = ws[pkg]["pares_pure2"]
        targets = []
        target_info = []
        for par in sorted(pares, key=lambda z: (z["hub"], z["hoja"])):
            hi = name_to_i[par["hub"]]
            wi = name_to_i[par["hoja"]]
            targets.append((wi, hi))
            target_info.append({
                "paquete": pkg, "hoja": par["hoja"], "hub": par["hub"],
                "hoja_i": wi, "hub_i": hi,
            })
        # validacion real
        filas, g2, aL2 = cortes_de_paquete(p["nodos"], aristas_de(p), Abs(2))
        real = medir_grafo(n, edges, targets=targets, con_firmas=False,
                           con_pure2=True)
        met_filas = {
            "cortes": len(filas),
            "lam2": sum(1 for f in filas if f["lam"] == 2),
            "sin_cadena": sum(1 for f in filas if not f["cadena"]),
            "lam4_sin_cadena": sum(
                1 for f in filas if f["lam"] == 4 and not f["cadena"]),
            "lam4_con_cadena": sum(
                1 for f in filas if f["lam"] == 4 and f["cadena"]),
            "unit_int": sum(
                1 for f in filas if any(t == 1 for t in f["perfil"])),
        }
        for k, v in met_filas.items():
            if real[k] != v:
                fallos.append(f"H6 {pkg}.{k}: {real[k]}!={v}")
        esperado = ws[pkg]["nodos_1_1_2_ciclo"]
        if real["pure2"] != esperado:
            fallos.append(f"H6 {pkg}.pure2: {real['pure2']}!={esperado}")
        if 2 * real["pure2"] != ws[pkg]["cortes_1_1_2_ciclo"]:
            fallos.append(
                f"H6 {pkg}: 2*pure2 != cortes_1_1_2_ciclo sellado")
        if real["pure2"] != len(targets):
            fallos.append(f"H6 {pkg}: pure2 != targets")
        for w, hub in targets:
            st = real["targets"].get(str(w))
            if not st or not st["es_2_ciclo"] or not st["mismo_hub"]:
                fallos.append(f"H6 {pkg}: target {w} no es 2_ciclo/hub real")
        validacion["paquetes"] += 1
        validacion["detalle"][pkg] = {
            "n": n, "m": m, "pure2_real": real["pure2"],
            "pure2_sellado": esperado,
            "cortes_1_1_2_ciclo_sellado": ws[pkg]["cortes_1_1_2_ciclo"],
            "targets": target_info,
            "cortes_reales": real["cortes"],
            "lam2_reales": real["lam2"],
        }
        rec = {
            "familia": "wheels_29", "paquete": pkg, "n": n, "m": m,
            "edges": edges, "real": real, "targets": targets,
            "con_firmas": False, "con_pure2": True,
        }
        registros.append(rec)
    return registros, validacion


def hipotesis_h6(registros, resultados, validacion, nulo_json, res):
    ws = res["familias"]["wheels_29"]["paquetes"]
    R = REPLICAS
    # indices de registros
    por_pkg_rep = {}
    swaps = {}
    for idx, rec in enumerate(registros):
        por_pkg_rep.setdefault(rec["paquete"], {})
        swaps[rec["paquete"]] = {
            "aceptados": 0, "intentos": 0, "rechazados": 0,
            "rollbacks": 0,
        }
    for idx, rep, acc, att, rs, br, met in resultados:
        pkg = registros[idx]["paquete"]
        por_pkg_rep[pkg][rep] = met
        s = swaps[pkg]
        s["aceptados"] += acc
        s["intentos"] += att
        s["rechazados"] += rs
        s["rollbacks"] += br
    # validacion M1.4 para cohere/dagster/mlflow
    ref_pkg = {x["paquete"]: x for x in nulo_json["muestra"]["wheels_29"]["paquetes"]}
    val_m14 = {}
    fallos = list(validacion.get("fallos", []))
    esperado_real = {"cohere": 1, "dagster": 1, "huggingface_hub": 3,
                     "mlflow": 1}
    for pkg in NO_FORZADOS_PKGS:
        if pkg in ref_pkg:
            cortes = sum(por_pkg_rep[pkg][r]["cortes"] for r in range(R))
            sin = sum(por_pkg_rep[pkg][r]["sin_cadena"] for r in range(R))
            l4s = sum(por_pkg_rep[pkg][r]["lam4_sin_cadena"]
                      for r in range(R))
            item = {
                "cortes_nulo_medio": d6(Fraction(cortes, R)),
                "sin_cadena_nulo_medio": d6(Fraction(sin, R)),
                "lam4_sin_cadena_nulo_medio": d6(Fraction(l4s, R)),
                "swaps_aceptados_total": swaps[pkg]["aceptados"],
                "intentos_total": swaps[pkg]["intentos"],
                "rechazos_total": swaps[pkg]["rechazados"],
                "rollbacks_total": swaps[pkg]["rollbacks"],
            }
            ref = ref_pkg[pkg]
            ok = all(item[k] == ref[k] for k in item)
            if not ok:
                fallos.append(f"M1.4 {pkg}: {item} != {ref}")
            val_m14[pkg] = {"coincide": ok, "obtenido": item,
                            "sellado": {k: ref[k] for k in item}}
    # estadistico T por replica (suma 4 paquetes mismo indice r)
    T_reales = {pkg: registros[i]["real"]["pure2"]
                for i, pkg in enumerate(NO_FORZADOS_PKGS)}
    if T_reales != esperado_real:
        fallos.append(f"H6 pure2 real {T_reales} != {esperado_real}")
    T_real = sum(T_reales.values())
    T_rep = []
    for r in range(R):
        T_rep.append(sum(por_pkg_rep[pkg][r]["pure2"]
                         for pkg in NO_FORZADOS_PKGS))
    T_res = resumen_entero(T_real, T_rep, R)
    pkg_res = {}
    for pkg in NO_FORZADOS_PKGS:
        vals = [por_pkg_rep[pkg][r]["pure2"] for r in range(R)]
        pkg_res[pkg] = resumen_entero(T_reales[pkg], vals, R)
        pkg_res[pkg]["real"] = T_reales[pkg]
        pkg_res[pkg]["sellado_pure2"] = ws[pkg]["nodos_1_1_2_ciclo"]
    # persistencia por nodo objetivo
    persistencia = []
    for idx, rec in enumerate(registros):
        pkg = rec["paquete"]
        det = validacion["detalle"][pkg]["targets"]
        for w, hub in rec["targets"]:
            name_row = next((z for z in det
                             if z["hoja_i"] == w and z["hub_i"] == hub), None)
            es = 0
            mismo = 0
            for r in range(R):
                st = por_pkg_rep[pkg][r]["targets"][str(w)]
                if st["es_2_ciclo"]:
                    es += 1
                if st["mismo_hub"]:
                    mismo += 1
            persistencia.append({
                "paquete": pkg,
                "hoja": name_row["hoja"] if name_row else None,
                "hub": name_row["hub"] if name_row else None,
                "replicas_2_ciclo": es,
                "fraccion_2_ciclo": exacta(Fraction(es, R)),
                "replicas_mismo_hub": mismo,
                "fraccion_mismo_hub": exacta(Fraction(mismo, R)),
            })
    p_ge = Fraction(T_res["p_ge_exacta"])
    p_le = Fraction(T_res["p_le_exacta"])
    media = Fraction(T_res["nulo_media_exacta"])
    if p_ge == Fraction(1, 65) and media < T_real:
        ver = "NO_FORZADO"
        alias = "EXCESO_NO_EXPLICADO_POR_GRADOS"
    elif p_le == Fraction(1, 65) and media > T_real:
        ver = "DEFICIT_RESPECTO_AL_NULO"
        alias = None
    else:
        ver = "COMPATIBLE_CON_GRADOS"
        alias = None
    return {
        "veredicto": ver,
        "alias": alias,
        "T_real": T_real,
        "T_por_replica": T_rep,
        "T_resumen": T_res,
        "por_paquete": pkg_res,
        "persistencia_objetivos": persistencia,
        "validacion_real": validacion,
        "validacion_M1_4": val_m14,
        "swaps_por_paquete": swaps,
        "fallos": fallos,
    }


# ======================================================= 4/5/B: registro M1.4
def construir_registros_m14(muestra, brutos, con_firmas):
    registros = []
    validacion = {"paquetes": 0, "fallos": 0,
                  "discrepancias": [], "cortes_sellado": 0,
                  "cortes_rapido": 0, "cortes_desglose": 0}
    for fam in FAM_ORDEN:
        for est, pkg, n_esp, m_esp in muestra[fam]["paquetes"]:
            p = brutos[fam]["paquetes"][pkg]
            aristas = aristas_de(p)
            filas, g, aL = cortes_de_paquete(p["nodos"], aristas, Abs(2))
            ln = sorted(g["ln"])
            idx = {v: i for i, v in enumerate(ln)}
            n = len(ln)
            edges = tuple(sorted((idx[u], idx[v])
                                 for u in ln for v, _ in aL.get(u, ())))
            if n != n_esp or len(edges) != m_esp:
                validacion["fallos"] += 1
                validacion["discrepancias"].append(f"tamano {fam}:{pkg}")
            if len(edges) != len(set(edges)) or any(a == b for a, b in edges):
                validacion["fallos"] += 1
                validacion["discrepancias"].append(f"grafo no simple {fam}:{pkg}")
            real = medir_grafo(n, edges, con_firmas=con_firmas,
                               con_pure2=False)
            sellado = {
                "cortes": len(filas),
                "lam2": sum(1 for f in filas if f["lam"] == 2),
                "sin_cadena": sum(1 for f in filas if not f["cadena"]),
                "lam4_sin_cadena": sum(
                    1 for f in filas if f["lam"] == 4 and not f["cadena"]),
                "lam4_con_cadena": sum(
                    1 for f in filas if f["lam"] == 4 and f["cadena"]),
                "unit_int": sum(
                    1 for f in filas if any(t == 1 for t in f["perfil"])),
            }
            for k, v in sellado.items():
                if real[k] != v:
                    validacion["fallos"] += 1
                    validacion["discrepancias"].append(
                        f"{fam}:{pkg} {k} {real[k]}!={v}")
            if con_firmas:
                predL, succL = estructura_L(g, aL)
                firmas_sell = {k: 0 for k in FIRMAS}
                for f in filas:
                    if f["lam"] != 2 or f["dc"] != 1:
                        continue
                    singles = [x for x in g["ln"]
                               if f["tam2"][f["comp2"][x]] == 1]
                    if len(singles) != 1:
                        validacion["fallos"] += 1
                        validacion["discrepancias"].append(
                            f"{fam}:{pkg} dc=1 sin singleton")
                        continue
                    x = singles[0]
                    i, o = len(predL[x]), len(succL[x])
                    k = ("1" if i == 1 else "mayor") + "_" + \
                        ("1" if o == 1 else "mayor")
                    firmas_sell[k] += 1
                if real["firmas"] != firmas_sell:
                    validacion["fallos"] += 1
                    validacion["discrepancias"].append(
                        f"{fam}:{pkg} firmas {real['firmas']}!={firmas_sell}")
            validacion["paquetes"] += 1
            validacion["cortes_sellado"] += sellado["cortes"]
            validacion["cortes_rapido"] += real["cortes"]
            validacion["cortes_desglose"] += len(filas)
            rec = {
                "familia": fam, "paquete": pkg, "estrato": est,
                "n": n, "m": len(edges), "edges": edges,
                "real": real, "con_firmas": con_firmas,
                "con_pure2": False,
            }
            registros.append(rec)
    return registros, validacion


def validar_corpus_umbral(brutos):
    """Reproduce por camino rapido el real completo contra umbral_relativo.
    Devuelve metricas reales por familia y validacion."""
    por_fam = {}
    fallos = []
    total = {"cortes": 0, "unit_int": 0}
    for fam in FAMILIAS:
        ac = {"cortes": 0, "unit_int": 0, "paquetes": 0}
        for pkg in sorted(brutos[fam]["paquetes"]):
            p = brutos[fam]["paquetes"][pkg]
            g, aL, ln, idx, edges, names = grafo_L(p)
            met = medir_grafo(len(names), edges, con_firmas=False,
                              con_pure2=False)
            ac["cortes"] += met["cortes"]
            ac["unit_int"] += met["unit_int"]
            ac["paquetes"] += 1
        por_fam[fam] = ac
        total["cortes"] += ac["cortes"]
        total["unit_int"] += ac["unit_int"]
    return por_fam, total, fallos


def _validar_nulo_m14(resultados, registros, nulo_json):
    """Valida reproducir exactamente el nulo y los reales sellados M1.4."""
    R = REPLICAS
    campos = ("cortes", "sin_cadena", "lam4_sin_cadena",
              "lam4_con_cadena", "lam2", "unit_int", "sin_lam_lt4")
    por_fam_rep = {fam: [None] * R for fam in FAM_ORDEN}
    por_fam_pkg = {fam: {} for fam in FAM_ORDEN}
    for rec in registros:
        por_fam_pkg[rec["familia"]].setdefault(rec["paquete"], {
            **{k: 0 for k in campos},
            "firmas": {k: 0 for k in FIRMAS},
            "aceptados": 0, "intentos": 0, "rechazados": 0,
            "rollbacks": 0,
        })
    for idx, rep, acc, att, rs, br, met in resultados:
        rec = registros[idx]
        fam = rec["familia"]
        pkg = rec["paquete"]
        c = por_fam_rep[fam][rep]
        if c is None:
            c = {**{k: 0 for k in campos},
                 "firmas": {k: 0 for k in FIRMAS}}
            por_fam_rep[fam][rep] = c
        s = por_fam_pkg[fam][pkg]
        for k in campos:
            c[k] += met[k]
            s[k] += met[k]
        if "firmas" in met:
            for k in FIRMAS:
                c["firmas"][k] += met["firmas"][k]
                s["firmas"][k] += met["firmas"][k]
        s["aceptados"] += acc
        s["intentos"] += att
        s["rechazados"] += rs
        s["rollbacks"] += br
    fallos = []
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
                    fallos.append(
                        f"M1.4 {fam}.{campo}.{k}: {v}!={est[k]}")
    agr = []
    for rep in range(R):
        c = {k: sum(por_fam_rep[fam][rep][k] for fam in FAM_ORDEN)
             for k in campos}
        c["firmas"] = {
            k: sum(por_fam_rep[fam][rep]["firmas"][k] for fam in FAM_ORDEN)
            for k in FIRMAS}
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
    ref_pkg = {fam: {x["paquete"]: x
                     for x in nulo_json["muestra"][fam]["paquetes"]}
               for fam in FAMILIAS}
    for fam in FAMILIAS:
        for pkg, ref in ref_pkg[fam].items():
            s = por_fam_pkg[fam][pkg]
            got = {
                "cortes_nulo_medio": d6(Fraction(s["cortes"], R)),
                "sin_cadena_nulo_medio": d6(Fraction(s["sin_cadena"], R)),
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
    # reales por paquete y agregados frente a nulo_grados.json
    for rec in registros:
        fam = rec["familia"]
        pkg = rec["paquete"]
        ref = ref_pkg[fam][pkg]
        r = rec["real"]
        for our, their in (("cortes", "cortes_reales"),
                           ("sin_cadena", "sin_cadena_reales"),
                           ("lam4_sin_cadena", "lam4_sin_cadena_reales"),
                           ("lam4_con_cadena", "lam4_con_cadena_reales"),
                           ("lam2", "lam2_reales")):
            if r[our] != ref[their]:
                fallos.append(
                    f"M1.4 real {fam}:{pkg}.{our}: {r[our]}!={ref[their]}")
    real_agr = {k: 0 for k in ("cortes", "sin_cadena", "lam4_sin_cadena",
                               "lam4_con_cadena", "lam2")}
    for fam in FAMILIAS:
        real_fam = {k: 0 for k in real_agr}
        paquetes_fam = 0
        for rec in registros:
            if rec["familia"] != fam:
                continue
            paquetes_fam += 1
            for k in real_agr:
                real_fam[k] += rec["real"][k]
                real_agr[k] += rec["real"][k]
        ref_real = nulo_json["ambitos"][fam]["real_muestra"]
        if paquetes_fam != ref_real["paquetes"]:
            fallos.append(
                f"M1.4 real {fam}.paquetes: {paquetes_fam}!={ref_real['paquetes']}")
        for k in real_agr:
            if real_fam[k] != ref_real[k]:
                fallos.append(
                    f"M1.4 real {fam}.{k}: {real_fam[k]}!={ref_real[k]}")
    ref_agr = nulo_json["ambitos"]["agregado"]["real_muestra"]
    if len(registros) != ref_agr["paquetes"]:
        fallos.append(
            f"M1.4 real agregado.paquetes: {len(registros)}!={ref_agr['paquetes']}")
    for k in real_agr:
        if real_agr[k] != ref_agr[k]:
            fallos.append(
                f"M1.4 real agregado.{k}: {real_agr[k]}!={ref_agr[k]}")
    fijos = {fam: sorted(pkg for pkg, v in por_fam_pkg[fam].items()
                         if v["aceptados"] == 0)
             for fam in FAM_ORDEN}
    for fam in FAM_ORDEN:
        if fijos[fam] != nulo_json["paquetes_fijos"][fam]:
            fallos.append(f"M1.4 paquetes_fijos {fam}: "
                          f"{fijos[fam]}!={nulo_json['paquetes_fijos'][fam]}")
    return por_fam_rep, agr, fallos


# ======================================================= 4) H_ABS2_NULO
def hipotesis_abs2(por_fam_rep, agr, registros, umbral, corpus_umbral,
                   corpus_total, fallos_prev):
    R = REPLICAS
    reales = {fam: {"cortes": 0, "unit_int": 0} for fam in FAMILIAS}
    real_tot = {"cortes": 0, "unit_int": 0}
    for rec in registros:
        fam = rec["familia"]
        r = rec["real"]
        reales[fam]["cortes"] += r["cortes"]
        reales[fam]["unit_int"] += r["unit_int"]
        real_tot["cortes"] += r["cortes"]
        real_tot["unit_int"] += r["unit_int"]
    tasa_real = Fraction(real_tot["unit_int"], real_tot["cortes"])
    tasas_r = [Fraction(x["unit_int"], x["cortes"]) for x in agr]
    res_tot = resumen_frac(tasa_real, tasas_r, R)
    por_fam = {}
    for fam in FAMILIAS:
        obs = Fraction(reales[fam]["unit_int"], reales[fam]["cortes"])
        vals = [Fraction(por_fam_rep[fam][r]["unit_int"],
                         por_fam_rep[fam][r]["cortes"])
                for r in range(R)]
        por_fam[fam] = resumen_frac(obs, vals, R)
        por_fam[fam]["reales"] = reales[fam]
    # validacion corpus completo contra umbral_relativo
    umbral_ok = True
    det_umbral = {}
    for fam in FAMILIAS:
        ref = umbral["diagnostico_Abs2"][fam]
        got = corpus_umbral[fam]
        ok = (got["cortes"] == ref["cortes"]
              and got["unit_int"] == ref["con_bloque_unitario_interno"])
        umbral_ok = umbral_ok and ok
        det_umbral[fam] = {
            "cortes": got["cortes"], "unit_int": got["unit_int"],
            "umbral_cortes": ref["cortes"],
            "umbral_unit_int": ref["con_bloque_unitario_interno"],
            "coincide": ok,
        }
    total_ref = {"cortes": 6775, "unit_int": 6757}
    umbral_ok = umbral_ok and (
        corpus_total["cortes"] == total_ref["cortes"]
        and corpus_total["unit_int"] == total_ref["unit_int"])
    fallos = list(fallos_prev)
    if not umbral_ok:
        fallos.append("validacion corpus completo contra umbral fallo")
    p_ge = Fraction(res_tot["p_ge_exacta"])
    med = Fraction(res_tot["nulo_mediana_inferior_exacta"])
    if p_ge == Fraction(1, 65) and tasa_real - med > Fraction(1, 100):
        ver = "SELECCION"
    elif med >= tasa_real - Fraction(1, 100):
        ver = "FORZADA_POR_GRADOS"
    else:
        ver = "MIXTO"
    return {
        "veredicto": ver,
        "total_real": real_tot,
        "tasa_real": exacta(tasa_real),
        "tasa_real_pct": d6(tasa_real * 100),
        "resumen_total": res_tot,
        "por_familia": por_fam,
        "validacion_umbral": {
            "coincide": umbral_ok,
            "por_familia": det_umbral,
            "total": corpus_total,
            "esperado": total_ref,
        },
        "criterio": (
            "SELECCION si p_ge=1/65 y tasa_real-mediana_nula>1/100; "
            "FORZADA_POR_GRADOS si mediana_nula>=tasa_real-1/100"),
        "fallos": fallos,
    }


# ======================================================= 5) H_LAMBDA4_CON
def hipotesis_lambda4(por_fam_rep, agr, registros, res_control, fallos_prev):
    R = REPLICAS
    C_real = S_real = N_real = 0
    for rec in registros:
        r = rec["real"]
        C_real += r["lam4_con_cadena"]
        S_real += r["lam4_sin_cadena"]
        N_real += r["cortes"]
    obs_con = Fraction(C_real, N_real)
    obs_sin = Fraction(S_real, N_real)
    con_r = []
    sin_r = []
    q4_r = []
    for x in agr:
        N = x["cortes"]
        con_r.append(Fraction(x["lam4_con_cadena"], N))
        sin_r.append(Fraction(x["lam4_sin_cadena"], N))
        cs = x["lam4_con_cadena"] + x["lam4_sin_cadena"]
        q4_r.append(Fraction(x["lam4_con_cadena"], cs) if cs > 0 else None)
    res_con = resumen_frac(obs_con, con_r, R)
    res_sin = resumen_frac(obs_sin, sin_r, R)
    media_con = sum(con_r, Fraction(0)) / R
    media_sin = sum(sin_r, Fraction(0)) / R
    sup_con = media_con / obs_con
    sup_sin = media_sin / obs_sin
    R_cs = sup_con / sup_sin
    obs_q4 = Fraction(C_real, C_real + S_real)
    res_q4 = resumen_frac(obs_q4, q4_r, None)
    p_le_con = Fraction(res_con["p_le_exacta"])
    if R_cs > 1 and p_le_con == Fraction(1, 65):
        ver_prim = "SUPRESION_CONCENTRADA_EN_CON"
    elif R_cs <= 1:
        ver_prim = "RECHAZA"
    else:
        ver_prim = "NO_DEMOSTRADA"
    # ambito secundario top5: solo campos sellados M1.5
    a_top = res_control["ambitos"]["control_top5"]["nulo"]["metricas"]
    def parse_met(name):
        m = a_top[name]
        real = frac_txt(m["real_muestra_exacta"])
        media = frac_txt(m["nulo_media"])
        p_le = frac_txt(m["p_le_exacta"])
        p_ge = frac_txt(m["p_ge_exacta"])
        return {
            "real": exacta(real), "nulo_media": exacta(media),
            "p_le": exacta(p_le), "p_ge": exacta(p_ge),
            "supresion_media_sobre_real": exacta(media / real),
            "real_d6": m["real_muestra"],
            "nulo_media_d6": m["nulo_media"],
            "p_le_d6": m["p_le"],
        }
    top_con = parse_met("tasa_lam4_con_cadena")
    top_sin = parse_met("tasa_lam4_sin_cadena")
    R_cs_top = (frac_txt(top_con["supresion_media_sobre_real"])
                / frac_txt(top_sin["supresion_media_sobre_real"]))
    p_le_top_con = frac_txt(top_con["p_le"])
    if R_cs_top > 1 and p_le_top_con == Fraction(1, 65):
        ver_top = "SUPRESION_CONCENTRADA_EN_CON"
    elif R_cs_top <= 1:
        ver_top = "RECHAZA"
    else:
        ver_top = "NO_DEMOSTRADA"
    ambos = (ver_prim == "SUPRESION_CONCENTRADA_EN_CON"
             and ver_top == "SUPRESION_CONCENTRADA_EN_CON")
    if ambos:
        ver_global = "SUPRESION_CONCENTRADA_EN_CON"
        nota = "se cumple en ambito primario M1.4 y secundario top5"
    elif ver_prim != ver_top:
        ver_global = "DEPENDIENTE_DEL_AMBITO"
        nota = ("difiere entre ambitos; la supresion concentrada en "
                "con cadena no es universal")
    elif ver_prim == "RECHAZA":
        ver_global = "RECHAZA"
        nota = "no se sostiene en ningun ambito"
    else:
        ver_global = "NO_SOSTENIDA"
        nota = "no hay evidencia suficiente en ambos ambitos"
    fallos = list(fallos_prev)
    return {
        "veredicto": ver_global,
        "nota": nota,
        "ambito_primario_M1_4": {
            "veredicto": ver_prim,
            "reales": {"C": C_real, "S": S_real, "N": N_real},
            "tasa_con": res_con, "tasa_sin": res_sin,
            "supresion_con": exacta(sup_con),
            "supresion_sin": exacta(sup_sin),
            "R_cs": exacta(R_cs),
            "R_cs_d6": d6(R_cs),
            "q4": res_q4,
        },
        "ambito_secundario_top5": {
            "veredicto": ver_top,
            "tasa_lam4_con_cadena": top_con,
            "tasa_lam4_sin_cadena": top_sin,
            "R_cs": exacta(R_cs_top), "R_cs_d6": d6(R_cs_top),
            "fuente": "control_cola_pesada.json (sellado M1.5)",
        },
        "criterio": (
            "SUPRESION_CONCENTRADA_EN_CON si R_cs>1 y p_le(con)=1/65; "
            "global solo si primario y top5; si difieren DEPENDIENTE_DEL_AMBITO"),
        "fallos": fallos,
    }


# ======================================================= B compuerta
def compuerta_b(por_fam_rep, agr, registros, abierta, motivo):
    if not abierta:
        return {
            "ejecutado": False,
            "motivo": motivo,
        }
    R = REPLICAS
    real_firmas = {k: 0 for k in FIRMAS}
    for rec in registros:
        f = rec["real"].get("firmas")
        if f is None:
            raise AssertionError("firmas reales no medidas con compuerta abierta")
        for k in FIRMAS:
            real_firmas[k] += f[k]
    rep_firmas = []
    for x in agr:
        rep_firmas.append(x["firmas"])
    D_real = real_firmas["1_mayor"] - real_firmas["mayor_1"]
    A_real = real_firmas["1_mayor"] + real_firmas["mayor_1"]
    D_vals = [f["1_mayor"] - f["mayor_1"] for f in rep_firmas]
    A_vals = [f["1_mayor"] + f["mayor_1"] for f in rep_firmas]
    res_D = resumen_entero(D_real, D_vals, R)
    res_A = resumen_entero(A_real, A_vals, R)
    p_le_D = Fraction(res_D["p_le_exacta"])
    p_ge_D = Fraction(res_D["p_ge_exacta"])
    fuera = (p_le_D == Fraction(1, 65) or p_ge_D == Fraction(1, 65))
    ver = ("ASIMETRIA_NO_FORZADA_POR_GRADOS" if fuera
           else "COMPATIBLE_CON_GRADOS")
    # por familia (agregado)
    por_fam = {}
    for fam in FAMILIAS:
        rf = {k: 0 for k in FIRMAS}
        for rec in registros:
            if rec["familia"] != fam:
                continue
            f = rec["real"]["firmas"]
            for k in FIRMAS:
                rf[k] += f[k]
        Df = rf["1_mayor"] - rf["mayor_1"]
        Af = rf["1_mayor"] + rf["mayor_1"]
        # recomponer series por familia desde por_fam_rep
        Dv = [por_fam_rep[fam][r]["firmas"]["1_mayor"]
              - por_fam_rep[fam][r]["firmas"]["mayor_1"] for r in range(R)]
        Av = [por_fam_rep[fam][r]["firmas"]["1_mayor"]
              + por_fam_rep[fam][r]["firmas"]["mayor_1"] for r in range(R)]
        por_fam[fam] = {
            "firmas_reales": rf,
            "D": resumen_entero(Df, Dv, R),
            "A": resumen_entero(Af, Av, R),
        }
    return {
        "ejecutado": True,
        "veredicto": ver,
        "firmas_reales": real_firmas,
        "firmas_por_replica": rep_firmas,
        "D_real": D_real,
        "D": res_D,
        "A_real": A_real,
        "A": res_A,
        "por_familia": por_fam,
        "criterio": (
            "ASIMETRIA_NO_FORZADA_POR_GRADOS si p_le=1/65 o p_ge=1/65 en D"),
    }


# ======================================================= principal
def main():
    brutos = {}
    for fam in FAMILIAS:
        bruto, _, _ = cargar_familia(fam)
        brutos[fam] = bruto
    res = cargar_json(RESIDUO)
    nulo_json = cargar_json(NULO)
    umbral = cargar_json(UMBRAL)
    control = cargar_json(CONTROL)
    inc = cargar_json(INC_JSON, floats_como_texto=True)

    salida = {
        "experimento": "M1.7 hipotesis pendientes y compuerta B",
        "preregistro": fuente(PREREG),
        "definicion": (
            "Contraste prerregistrado de 5 hipotesis en orden fijo; nulo de "
            "grados M1.4 (Maslov-Sneppen, R=64, semilla 20261228) reutilizado "
            "sin mezclarlo con el nulo de incidencia (seed 20261222). Solo "
            "int y Fraction; sin float, red ni reloj."),
        "sha256_script": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "fuentes": {
            "grafos_y_cortes": {
                fam: {k: (_rel(v) if isinstance(v, Path) else v)
                      for k, v in familias()[fam].items()}
                for fam in FAMILIAS
            },
            "residuo_lam2_dc.json": fuente(RESIDUO),
            "nulo_grados.json": fuente(NULO),
            "umbral_relativo.json": fuente(UMBRAL),
            "control_cola_pesada.json": fuente(CONTROL),
            "geometria_incidencia_resultado.json": fuente(INC_JSON),
            "geometria_incidencia.py": fuente(INC_PY),
        },
    }

    # autotest camino rapido
    at = autotest_rapido()
    salida["validaciones"] = {"autotest_instrumento": at}
    print(f"autotest: {at}", flush=True)
    if at["fallos"]:
        print("FALLO autotest", file=sys.stderr)
        return 1

    # 1) H_SIGNATURE_M
    h1 = hipotesis_signature_m(res, inc)
    print(f"1 H_SIGNATURE_M: {h1['veredicto']} "
          f"({h1['paquetes_validados']}/{h1['paquetes_total']})", flush=True)
    if h1["fallos"]:
        print("FALLO H_SIGNATURE_M:", h1["fallos"], file=sys.stderr)
        return 1

    # 3) H_DC2_FAMILIA (no necesita nulo)
    h3 = hipotesis_dc2(res)
    print(f"3 H_DC2_FAMILIA: {h3['veredicto']} "
          f"{[(f, v['rho'], v['p_le_exacta']) for f, v in h3['por_familia'].items()]}",
          flush=True)
    if h3["fallos"]:
        print("FALLO H_DC2_FAMILIA:", h3["fallos"], file=sys.stderr)
        return 1

    # 4b) validacion corpus completo real contra umbral (camino rapido)
    corpus_umbral, corpus_total, fallos_corpus = validar_corpus_umbral(brutos)
    print(f"validacion corpus umbral: {corpus_total}", flush=True)
    if corpus_total["cortes"] != 6775 or corpus_total["unit_int"] != 6757:
        print("FALLO validacion corpus umbral", file=sys.stderr)
        return 1

    # 2) H_6_NOFORZADOS
    reg_h6, val_h6 = construir_registros_h6(brutos, res)
    if val_h6["fallos"]:
        print("FALLO validacion real H6", file=sys.stderr)
        return 1
    res_h6_raw = correr_nulo(reg_h6)
    h6 = hipotesis_h6(reg_h6, res_h6_raw, val_h6, nulo_json, res)
    print(f"2 H_6_NOFORZADOS: {h6['veredicto']} T={h6['T_real']} "
          f"nulo_media={h6['T_resumen']['nulo_media']} "
          f"p_ge={h6['T_resumen']['p_ge_exacta']} "
          f"p_le={h6['T_resumen']['p_le_exacta']}", flush=True)
    if h6["fallos"]:
        print("FALLO validacion M1.4 en H6:", h6["fallos"], file=sys.stderr)
        return 1

    # compuerta B
    abre_b = (h6["veredicto"] == "NO_FORZADO"
              or h3["veredicto"] == "RECHAZA")
    if abre_b:
        motivos = []
        if h6["veredicto"] == "NO_FORZADO":
            motivos.append("H_6_NOFORZADOS NO_FORZADO")
        if h3["veredicto"] == "RECHAZA":
            motivos.append("H_DC2_FAMILIA RECHAZA artefacto universal de talla")
        motivo_b = "; ".join(motivos)
    else:
        motivo_b = ("compuerta cerrada: H_6_NOFORZADOS="
                    f"{h6['veredicto']} y H_DC2_FAMILIA={h3['veredicto']}")
    print(f"compuerta B abierta={abre_b} ({motivo_b})", flush=True)

    # ejecucion nulo M1.4 (57 paquetes) con firmas solo si B abierta
    muestra = seleccionar_muestra()
    reg_m14, val_m14 = construir_registros_m14(muestra, brutos, abre_b)
    if val_m14["fallos"]:
        print("FALLO validacion real M1.4:", val_m14["discrepancias"][:5],
              file=sys.stderr)
        return 1
    res_m14_raw = correr_nulo(reg_m14)
    por_fam_rep, agr, fallos_m14 = _validar_nulo_m14(
        res_m14_raw, reg_m14, nulo_json)
    print(f"validacion nulo M1.4: fallos {len(fallos_m14)}", flush=True)
    if fallos_m14:
        print("FALLO reproduccion M1.4:", fallos_m14[:5], file=sys.stderr)
        return 1

    h4 = hipotesis_abs2(por_fam_rep, agr, reg_m14, umbral,
                        corpus_umbral, corpus_total, [])
    print(f"4 H_ABS2_NULO: {h4['veredicto']} real={h4['tasa_real_pct']} "
          f"nulo_mediana={h4['resumen_total']['nulo_mediana_inferior']} "
          f"p_ge={h4['resumen_total']['p_ge_exacta']}", flush=True)
    if h4["fallos"]:
        print("FALLO H_ABS2:", h4["fallos"], file=sys.stderr)
        return 1

    h5 = hipotesis_lambda4(por_fam_rep, agr, reg_m14, control, [])
    print(f"5 H_LAMBDA4_CON: {h5['veredicto']} "
          f"prim={h5['ambito_primario_M1_4']['veredicto']} "
          f"top5={h5['ambito_secundario_top5']['veredicto']}", flush=True)
    if h5["fallos"]:
        print("FALLO H_LAMBDA4:", h5["fallos"], file=sys.stderr)
        return 1

    hb = compuerta_b(por_fam_rep, agr, reg_m14, abre_b, motivo_b)
    if abre_b:
        print(f"B: {hb['veredicto']} D={hb['D_real']} "
              f"p_le={hb['D']['p_le_exacta']} p_ge={hb['D']['p_ge_exacta']}",
              flush=True)

    salida["H_SIGNATURE_M"] = h1
    salida["H_6_NOFORZADOS"] = h6
    salida["H_DC2_FAMILIA"] = h3
    salida["H_ABS2_NULO"] = h4
    salida["H_LAMBDA4_CON"] = h5
    salida["compuerta_B"] = hb
    salida["validaciones"].update({
        "validacion_real_M1_4": val_m14,
        "reproduccion_nulo_M1_4": {
            "coincide": not fallos_m14,
            "fallos": fallos_m14,
        },
        "validacion_h6": val_h6,
        "validacion_corpus_umbral": h4["validacion_umbral"],
    })
    salida["veredictos"] = [
        {"id": 1, "hipotesis": "H_SIGNATURE_M",
         "veredicto": h1["veredicto"]},
        {"id": 2, "hipotesis": "H_6_NOFORZADOS",
         "veredicto": h6["veredicto"], "alias": h6["alias"]},
        {"id": 3, "hipotesis": "H_DC2_FAMILIA",
         "veredicto": h3["veredicto"]},
        {"id": 4, "hipotesis": "H_ABS2_NULO",
         "veredicto": h4["veredicto"]},
        {"id": 5, "hipotesis": "H_LAMBDA4_CON",
         "veredicto": h5["veredicto"],
         "primario_M1_4": h5["ambito_primario_M1_4"]["veredicto"],
         "secundario_top5": h5["ambito_secundario_top5"]["veredicto"]},
        {"id": "B", "hipotesis": "compuerta_B",
         "ejecutado": hb["ejecutado"],
         "veredicto": hb.get("veredicto")},
    ]
    salida["sintesis"] = {
        "H_SIGNATURE_M": h1["veredicto"],
        "H_6_NOFORZADOS": h6["veredicto"],
        "H_DC2_FAMILIA": h3["veredicto"],
        "H_ABS2_NULO": h4["veredicto"],
        "H_LAMBDA4_CON": h5["veredicto"],
        "compuerta_B": hb.get("veredicto"),
        "compuerta_B_ejecutada": hb["ejecutado"],
    }
    (AQUI / "hipotesis_m1_7.json").write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print("-> hipotesis_m1_7.json", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
