#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M1.13: censo de 149 paquetes, anatomia de lado y enlace lambda=4.

Ejecuta el prerregistro congelado en PREREGISTRO_M1_13.md. Extiende el nulo
Maslov-Sneppen de grados+lado (M1.4/M1.11/M1.12) a los 149 paquetes sellados
de T3 (30), wheels_29 (29) y pypi_90 (90), reproduce exactamente los nulos de
los 71 paquetes previamente cubiertos (57 M1.4 + 14 M1.10) y anade la
descomposicion mecanicista de lambda=2 por dc, firma (in,out) y subtipo
(1,1), la anatomia de lado en real y nulo, y la cota estructural dc>=3 de
lambda=4.

Solo int/Fraction; cero float, cero red, cero reloj, cero rutas absolutas en
el artefacto JSON. Salida determinista byte a byte.
"""
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import nulo_grados as ng  # noqa: E402
import hipotesis_m1_11 as m11  # noqa: E402
from marco import (Abs, _rel, aristas_de, cargar_familia,  # noqa: E402
                   cortes_de_paquete, familias)

PREREG = AQUI / "PREREGISTRO_M1_13.md"
NULO_JSON = AQUI / "nulo_grados.json"
M11_JSON = AQUI / "hipotesis_m1_11.json"
M10_JSON = AQUI / "hipotesis_m1_10.json"
M12_JSON = AQUI / "hipotesis_m1_12.json"
RESIDUO_JSON = AQUI / "residuo_lam2_dc.json"
SALIDA = AQUI / "hipotesis_m1_13.json"

FAM_ORDEN = ["T3", "wheels_29", "pypi_90"]
SCOPES = FAM_ORDEN + ["agregado"]
ESTRATOS = ("all", "lam2", "long", "sin", "lam4_con_cadena",
            "lam4_sin_cadena")
ESTRATOS_M11 = ("all", "lam2", "long", "sin")
CAMPOS_BASE = ("cortes", "sin_cadena", "lam4_sin_cadena",
               "lam4_con_cadena", "lam2")
CAMPOS_BASE_LT4 = CAMPOS_BASE + ("sin_lam_lt4",)
CAMPOS_SERIE_M10 = ("cortes", "lam2", "lam4_con_cadena",
                    "lam4_sin_cadena", "sin_cadena", "sin_lam_lt4")
CAMPOS_MET = CAMPOS_BASE_LT4 + ("lam4_n",)
COVARIABLES_CONCENTRACION = ("cuota_salida", "cuota_entrada",
                             "cuota_total")
CLASES = ("EXTREMO_RETURN_PROPIO_NULO",
          "EXTREMO_FORWARD_PROPIO_NULO",
          "COMPATIBLE_PROPIO_NULO",
          "SIN_DATOS_PROPIO_NULO")
CAT_2C = "dc1_1_1_2ciclo"
CAT_CS = "dc1_1_1_cadena_simetrica"
CAT_1M = "dc1_1_mayor"
CAT_M1 = "dc1_mayor_1"
CAT_MM = "dc1_mayor_mayor"
CAT_GE2 = "dc_ge2"
CATEGORIAS = (CAT_2C, CAT_CS, CAT_1M, CAT_M1, CAT_MM, CAT_GE2)
FIRMAS = ("1_1", "1_mayor", "mayor_1", "mayor_mayor")
MASTER = ng.MASTER
REPLICAS = ng.REPLICAS
ENTREMEZCLA = ng.ENTREMEZCLA
UNO_65 = Fraction(1, 65)
d6 = m11.d6
exacta = m11.exacta


def _d6_or_none(x):
    return None if x is None else d6(x)


def _exacta_or_none(x):
    return None if x is None else exacta(x)


def cargar_json(p):
    return json.loads(p.read_text(encoding="utf-8"))


def sha256_archivo(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def comparar_estructura(esperado, obtenido, prefijo, fallos):
    """Compara dict/list/valores exactos y anota rutas de divergencia."""
    if isinstance(esperado, dict):
        if not isinstance(obtenido, dict):
            fallos.append(f"{prefijo}: se esperaba dict")
            return
        for k in esperado:
            if k not in obtenido:
                fallos.append(f"{prefijo}.{k}: falta")
            else:
                comparar_estructura(esperado[k], obtenido[k],
                                    f"{prefijo}.{k}", fallos)
        for k in obtenido:
            if k not in esperado:
                fallos.append(f"{prefijo}.{k}: sobra")
        return
    if isinstance(esperado, list):
        if not isinstance(obtenido, list):
            fallos.append(f"{prefijo}: se esperaba lista")
            return
        if len(esperado) != len(obtenido):
            fallos.append(
                f"{prefijo}: longitud {len(obtenido)} != {len(esperado)}")
            return
        for i, (a, b) in enumerate(zip(esperado, obtenido)):
            comparar_estructura(a, b, f"{prefijo}[{i}]", fallos)
        return
    if type(esperado) is not type(obtenido) or esperado != obtenido:
        fallos.append(
            f"{prefijo}: sellado={esperado!r} medido={obtenido!r}")


# --------------------------------------------------------- estructura lado
def vacio_side_ext():
    return {s: {"F": 0, "R": 0, "B": 0, "N": 0} for s in ESTRATOS}


def sumar_side_ext(destino, fuente):
    for s in ESTRATOS:
        d = destino[s]
        f = fuente[s]
        for k in ("F", "R", "B", "N"):
            d[k] += f[k]


def vacio_cats():
    return {c: {"F": 0, "R": 0, "B": 0, "N": 0} for c in CATEGORIAS}


def sumar_cats(destino, fuente):
    for c in CATEGORIAS:
        d = destino[c]
        f = fuente[c]
        for k in ("F", "R", "B", "N"):
            d[k] += f[k]


def _inc_lado(d, lado):
    d["N"] += 1
    if lado == "forward_only":
        d["F"] += 1
    elif lado == "return_only":
        d["R"] += 1
    else:
        d["B"] += 1


def stats_de_side_ext(side):
    out = {}
    for s in ESTRATOS:
        N = side[s]["N"]
        S = side[s]["F"] - side[s]["R"]
        out[s] = {"F": side[s]["F"], "R": side[s]["R"],
                  "B": side[s]["B"], "N": N, "S": S,
                  "p": Fraction(S, N) if N else None}
    return out


def resumen_side_ext(st):
    out = {}
    for s in ESTRATOS:
        d = st[s]
        p = d["p"]
        out[s] = {
            "F": d["F"], "R": d["R"], "B": d["B"], "N": d["N"],
            "S": d["S"],
            "p_exacta": exacta(p) if p is not None else None,
            "p": d6(p) if p is not None else None,
        }
    return out


def _raw_stats(d):
    """Convierte F,R,B,N en resumen con S y polaridad."""
    N = d["N"]
    S = d["F"] - d["R"]
    p = Fraction(S, N) if N else None
    return {"F": d["F"], "R": d["R"], "B": d["B"], "N": N,
            "S": S,
            "p_exacta": _exacta_or_none(p), "p": _d6_or_none(p)}


def p_de_side(side, estrato="lam2"):
    d = side[estrato]
    return Fraction(d["F"] - d["R"], d["N"]) if d["N"] else None


# ------------------------------------------- medida extendida con dc/firma
def categoria_de(dc, firma, subtipo):
    if dc >= 2:
        return CAT_GE2
    if dc == 1:
        if firma == "1_1":
            if subtipo == "2_ciclo":
                return CAT_2C
            if subtipo == "cadena_simetrica":
                return CAT_CS
        elif firma == "1_mayor":
            return CAT_1M
        elif firma == "mayor_1":
            return CAT_M1
        elif firma == "mayor_mayor":
            return CAT_MM
    raise ValueError(
        f"categoria indefinida dc={dc} firma={firma} subtipo={subtipo}")


def medir_puentes_lado_ext(n, adj, radj, edges, puentes, names, ext):
    """(lam, cadena, lado, dc, firma, subtipo) por puente fuerte.

    Copia exacta de `m11.medir_puentes_lado` en lam/cadena/lado + dc/firma y
    subtipo del nodo perdido cuando dc=1.
    """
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
                        while True:
                            w = S.pop()
                            on[w] = 0
                            comp[w] = nc
                            if w == x:
                                break
                        nc += 1
                    if dfs:
                        p = dfs[-1]
                        if lx < low[p]:
                            low[p] = lx
        tam = [0] * nc
        mmin = [None] * nc
        for w in range(n):
            c = comp[w]
            tam[c] += 1
            nm = names[w]
            if mmin[c] is None or nm < mmin[c]:
                mmin[c] = nm
        best_key = None
        best_c = None
        for c in range(nc):
            if tam[c] >= 2:
                key = (-tam[c], mmin[c])
                if best_key is None or key < best_key:
                    best_key = key
                    best_c = c
        if ext is not None:
            ekey = (-ext[0], ext[1])
            if best_key is None or ekey < best_key:
                best_key = ekey
                best_c = None
        if best_c is None:
            lado = "both"
            dc = n
            firma = None
            subtipo = None
        else:
            cu = comp[u]
            cv = comp[v]
            if cu == best_c:
                lado = "forward_only"
            elif cv == best_c:
                lado = "return_only"
            else:
                lado = "both"
            dc = n - tam[best_c]
            firma = None
            subtipo = None
            if dc == 1:
                w = None
                for x in range(n):
                    if comp[x] != best_c:
                        w = x
                        break
                i = len(radj[w])
                o = len(adj[w])
                if i == 1 and o == 1:
                    firma = "1_1"
                elif i == 1:
                    firma = "1_mayor"
                elif o == 1:
                    firma = "mayor_1"
                else:
                    firma = "mayor_mayor"
                if firma == "1_1":
                    pn = radj[w][0]
                    sn = adj[w][0]
                    subtipo = ("2_ciclo" if pn == sn
                               else "cadena_simetrica")
        if nc <= 1:
            cadena = True
        else:
            ok = bytearray(nc - 1)
            for a, b in edges:
                if a == u and b == v:
                    continue
                ca = comp[a]
                cb = comp[b]
                if ca == cb + 1:
                    ok[cb] = 1
            cadena = all(ok)
        res.append((nc, cadena, lado, dc, firma, subtipo))
    return res


def medir_aristas_lado_ext(n, edges, names, ext):
    adj = [[] for _ in range(n)]
    radj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        radj[b].append(a)
    for a in range(n):
        adj[a].sort()
        radj[a].sort()
    br = ng.puentes_fuertes(n, adj, radj)
    return medir_puentes_lado_ext(
        n, adj, radj, edges, br, names, ext), br


def metricas_lado_ext(lista):
    """Contadores base/lado, seis categorias de lam2 y diagnostico lam4."""
    met = {k: 0 for k in CAMPOS_MET}
    met["cortes"] = len(lista)
    side = vacio_side_ext()
    cats = vacio_cats()
    lam2_hist = Counter()
    firmas = {f: 0 for f in FIRMAS}
    lam4_con_hist = Counter()
    lam4_sin_hist = Counter()
    por_dc_con = {}
    por_dc_sin = {}
    lam4_min = None
    lam4_viol = 0
    for l, c, lado, dc, firma, subtipo in lista:
        if not c:
            met["sin_cadena"] += 1
            if l == 4:
                met["lam4_sin_cadena"] += 1
            if l < 4:
                met["sin_lam_lt4"] += 1
        if l == 4:
            met["lam4_n"] += 1
            if c:
                met["lam4_con_cadena"] += 1
        if l == 2:
            met["lam2"] += 1
        strs = ["all"]
        if l == 2 and c:
            strs.append("lam2")
        if l >= 3 and c:
            strs.append("long")
        if not c:
            strs.append("sin")
        if l == 4 and c:
            strs.append("lam4_con_cadena")
        if l == 4 and not c:
            strs.append("lam4_sin_cadena")
        for s in strs:
            _inc_lado(side[s], lado)
        if l == 2 and c:
            cat = categoria_de(dc, firma, subtipo)
            _inc_lado(cats[cat], lado)
            lam2_hist[dc] += 1
            if dc == 1:
                firmas[firma] += 1
        if l == 4:
            if dc < 3:
                lam4_viol += 1
            if lam4_min is None or dc < lam4_min:
                lam4_min = dc
            if c:
                lam4_con_hist[dc] += 1
                d = por_dc_con.setdefault(
                    dc, {"F": 0, "R": 0, "B": 0, "N": 0})
                _inc_lado(d, lado)
            else:
                lam4_sin_hist[dc] += 1
                d = por_dc_sin.setdefault(
                    dc, {"F": 0, "R": 0, "B": 0, "N": 0})
                _inc_lado(d, lado)
    diag = {
        "lam2_dc_hist": {k: lam2_hist[k] for k in sorted(lam2_hist)},
        "firmas": {k: firmas[k] for k in FIRMAS},
        "lam4_con_dc_hist": {k: lam4_con_hist[k]
                             for k in sorted(lam4_con_hist)},
        "lam4_sin_dc_hist": {k: lam4_sin_hist[k]
                             for k in sorted(lam4_sin_hist)},
        "lam4_dc_min": lam4_min,
        "lam4_violaciones_dc_lt_3": lam4_viol,
        "lam4_por_dc_con": {
            k: {kk: por_dc_con[k][kk] for kk in ("F", "R", "B", "N")}
            for k in sorted(por_dc_con)},
        "lam4_por_dc_sin": {
            k: {kk: por_dc_sin[k][kk] for kk in ("F", "R", "B", "N")}
            for k in sorted(por_dc_sin)},
    }
    return met, side, cats, diag


# ------------------------------------------------------- autotest extendido
def _referencia_lado_ext(n, edges, names, ext):
    """Fuerza bruta por corte para (lam,cadena,lado,dc,firma,subtipo)."""
    salida = []
    for k, (u, v) in enumerate(edges):
        resto = edges[:k] + edges[k + 1:]
        if m11._fuerte_bruto(n, resto):
            continue
        adj = [[] for _ in range(n)]
        for a, b in resto:
            adj[a].append(b)
        alc = [[False] * n for _ in range(n)]
        for s in range(n):
            alc[s][s] = True
            pila = [s]
            while pila:
                x = pila.pop()
                for y in adj[x]:
                    if not alc[s][y]:
                        alc[s][y] = True
                        pila.append(y)
        comp = [-1] * n
        nc = 0
        for i in range(n):
            if comp[i] != -1:
                continue
            for j in range(n):
                if comp[j] == -1 and alc[i][j] and alc[j][i]:
                    comp[j] = nc
            nc += 1
        tam = [0] * nc
        mmin = [None] * nc
        for w in range(n):
            c = comp[w]
            tam[c] += 1
            if mmin[c] is None or names[w] < mmin[c]:
                mmin[c] = names[w]
        best_key = None
        best_c = None
        for c in range(nc):
            if tam[c] >= 2:
                key = (-tam[c], mmin[c])
                if best_key is None or key < best_key:
                    best_key = key
                    best_c = c
        if ext is not None:
            ekey = (-ext[0], ext[1])
            if best_key is None or ekey < best_key:
                best_key = ekey
                best_c = None
        if best_c is None:
            lado = "both"
            dc = n
            firma = None
            subtipo = None
        else:
            if comp[u] == best_c:
                lado = "forward_only"
            elif comp[v] == best_c:
                lado = "return_only"
            else:
                lado = "both"
            dc = n - tam[best_c]
            firma = None
            subtipo = None
            if dc == 1:
                perdidos = [x for x in range(n) if comp[x] != best_c]
                w = perdidos[0]
                i = sum(1 for a, b in edges if b == w)
                o = sum(1 for a, b in edges if a == w)
                if i == 1 and o == 1:
                    firma = "1_1"
                elif i == 1:
                    firma = "1_mayor"
                elif o == 1:
                    firma = "mayor_1"
                else:
                    firma = "mayor_mayor"
                if firma == "1_1":
                    pn = next(a for a, b in edges if b == w)
                    sn = next(b for a, b in edges if a == w)
                    subtipo = ("2_ciclo" if pn == sn
                               else "cadena_simetrica")
        if nc <= 1:
            cadena = True
        else:
            arcos = set()
            for a in range(n):
                for b in adj[a]:
                    if comp[a] != comp[b]:
                        arcos.add((comp[a], comp[b]))
            ent = [0] * nc
            for _a, b in arcos:
                ent[b] += 1
            libres = [c for c in range(nc) if ent[c] == 0]
            cadena = True
            vistos = 0
            while libres:
                if len(libres) > 1:
                    cadena = False
                c = libres.pop()
                vistos += 1
                for a, b in arcos:
                    if a == c:
                        ent[b] -= 1
                        if ent[b] == 0:
                            libres.append(b)
            cadena = cadena and vistos == nc
        salida.append((nc, cadena, lado, dc, firma, subtipo))
    return salida


def autotest_ext():
    rng = ng.RNG(20261229)
    casos = 0
    cortes = 0
    fallos = 0
    vistos = Counter()
    for n in range(2, 8):
        for _rep in range(4):
            edges = m11._grafo_aleatorio_fuerte(rng, n)
            names = tuple(f"v{i:02d}" for i in range(n))
            for ext in (None, (2, "a"), (n, "z")):
                casos += 1
                rapidos, _br = medir_aristas_lado_ext(
                    n, edges, names, ext)
                lentos = _referencia_lado_ext(n, edges, names, ext)
                cortes += len(lentos)
                if Counter(rapidos) != Counter(lentos):
                    fallos += 1
                for _l, _c, lado, _dc, firma, subtipo in lentos:
                    vistos[(lado, firma, subtipo)] += 1
    return {"casos": casos, "cortes": cortes, "fallos": fallos,
            "lado_firma_subtipo_vistos": {
                str(k): vistos[k] for k in sorted(vistos, key=repr)}}


# ------------------------------------------------------------ reales 149
def covariables_de(n, edges):
    m = len(edges)
    outdeg = [0] * n
    indeg = [0] * n
    for a, b in edges:
        outdeg[a] += 1
        indeg[b] += 1
    densidad = Fraction(m, n) if n else None
    if m:
        cs = Fraction(max(outdeg), m)
        ce = Fraction(max(indeg), m)
        ct = Fraction(max(outdeg[i] + indeg[i] for i in range(n)), 2 * m)
    else:
        cs = ce = ct = None
    return {"densidad": densidad, "cuota_salida": cs,
            "cuota_entrada": ce, "cuota_total": ct}


def _stats_decoded_vacio():
    return {
        "cortes": 0, "lam2": 0, "dc_1": 0, "dc_ge2": 0,
        "firmas": {k: 0 for k in FIRMAS},
        "cortes_1_1_cadena_simetrica": 0,
        "cortes_1_1_2_ciclo": 0,
        "nodos_1_1": 0,
        "nodos_1_1_cadena_simetrica": 0,
        "nodos_1_1_2_ciclo": 0,
    }


def _decodificar_filas(filas, g, aL, nodos):
    """Descompone las filas selladas por dc/firma/subtipo y nodos perdidos."""
    ln = g["ln"]
    pred = {x: set() for x in ln}
    succ = {x: set() for x in ln}
    for x in ln:
        for y, _k in aL.get(x, ()):
            succ[x].add(y)
            pred[y].add(x)
    fallos = []
    cont = Counter()
    st = _stats_decoded_vacio()
    cats = vacio_cats()
    vistos_11 = {}
    for fila in filas:
        lam = fila["lam"]
        cad = fila["cadena"]
        lado = fila["lado"]
        dc = fila["dc"]
        firma = None
        subtipo = None
        w = None
        if dc == 1:
            singles = [x for x in ln
                       if fila["tam2"][fila["comp2"][x]] == 1]
            if len(singles) != 1:
                fallos.append(
                    f"dc=1 con {len(singles)} bloques unitarios")
                continue
            w = singles[0]
            i = len(pred[w])
            o = len(succ[w])
            if i == 0 or o == 0:
                fallos.append(
                    f"nodo perdido {nodos[w]} con grado {i}/{o} en L")
                continue
            if i == 1 and o == 1:
                firma = "1_1"
            elif i == 1:
                firma = "1_mayor"
            elif o == 1:
                firma = "mayor_1"
            else:
                firma = "mayor_mayor"
            if firma == "1_1":
                pn = next(iter(pred[w]))
                sn = next(iter(succ[w]))
                subtipo = ("2_ciclo" if pn == sn
                           else "cadena_simetrica")
        elif dc < 1:
            fallos.append(f"dc={dc} invalido")
            continue
        tup = (lam, cad, lado, dc, firma, subtipo)
        cont[tup] += 1
        if lam == 2:
            st["lam2"] += 1
            if dc == 1:
                st["dc_1"] += 1
                st["firmas"][firma] += 1
                if firma == "1_1":
                    st[f"cortes_1_1_{subtipo}"] += 1
                    prev = vistos_11.get(w)
                    if prev is not None and prev != subtipo:
                        fallos.append(
                            f"nodo {nodos[w]} con subtipos mezclados "
                            f"{prev}/{subtipo}")
                    vistos_11[w] = subtipo
            else:
                st["dc_ge2"] += 1
            if cad:
                cat = categoria_de(dc, firma, subtipo)
                _inc_lado(cats[cat], lado)
    for _w, subtipo in vistos_11.items():
        st["nodos_1_1"] += 1
        st[f"nodos_1_1_{subtipo}"] += 1
    st["cortes"] = len(filas)
    return cont, st, cats, fallos


def _agregar_decoded_stats(recs_o_stats):
    out = _stats_decoded_vacio()
    for x in recs_o_stats:
        st = x["decoded_stats"] if isinstance(x, dict) and \
            "decoded_stats" in x else x
        for k in ("cortes", "lam2", "dc_1", "dc_ge2",
                  "cortes_1_1_cadena_simetrica",
                  "cortes_1_1_2_ciclo", "nodos_1_1",
                  "nodos_1_1_cadena_simetrica",
                  "nodos_1_1_2_ciclo"):
            out[k] += st[k]
        for f in FIRMAS:
            out["firmas"][f] += st["firmas"][f]
    return out


def _preparar_registro_ext(p, fam, pkg, estrato, en_muestra, cubierto_previo):
    fallos = []
    nodos = p["nodos"]
    aristas = aristas_de(p)
    filas, g, aL = cortes_de_paquete(nodos, aristas, Abs(2))
    ln = sorted(g["ln"])
    idx = {v: i for i, v in enumerate(ln)}
    n = len(ln)
    names = tuple(nodos[v] for v in ln)
    edges = tuple(sorted(
        (idx[u], idx[v]) for u in ln for v, _ in aL.get(u, ())))
    if n < 1:
        fallos.append(f"{fam}:{pkg}: n<1")
    if len(edges) != len(set(edges)) or any(a == b for a, b in edges):
        fallos.append(f"{fam}:{pkg}: grafo no simple")
    mo = g["max_out"]
    ext = ((g["tam"][mo], g["nombre"][mo]) if mo is not None else None)
    lista, _br = medir_aristas_lado_ext(n, edges, names, ext)
    met, side, cats, diag = metricas_lado_ext(lista)
    cont_dec, dec_stats, dec_cats, fs = _decodificar_filas(
        filas, g, aL, nodos)
    for f in fs:
        fallos.append(f"{fam}:{pkg}: {f}")
    if Counter(lista) != cont_dec:
        fallos.append(
            f"{fam}:{pkg}: multiconjunto extendido difiere del sellado")
    if cats != dec_cats:
        fallos.append(
            f"{fam}:{pkg}: categorias lam2 rapidas != decodificadas")
    activo = (n >= 2 and len(edges) >= 2)
    cov = covariables_de(n, edges)
    rec = {
        "familia": fam, "paquete": pkg,
        "estrato_m1_4": estrato,
        "en_muestra": en_muestra,
        "cubierto_previo": cubierto_previo,
        "n": n, "m": len(edges), "activo": activo,
        "edges": edges, "names": names, "ext": ext,
        "real_met": met, "real_side": side, "real_cats": cats,
        "real_diag": diag, "decoded_stats": dec_stats, "cov": cov,
    }
    return rec, fallos


def construir_registros_149(nulo_json, m10_json):
    fallos = []
    registros = []
    sample_info = {}
    esperados_fam_muestra = {"T3": 15, "wheels_29": 15, "pypi_90": 27}
    for fam in FAM_ORDEN:
        infos = nulo_json["muestra"][fam]["paquetes"]
        if len(infos) != esperados_fam_muestra[fam]:
            fallos.append(
                f"muestra {fam}: {len(infos)} != "
                f"{esperados_fam_muestra[fam]}")
        for info in infos:
            key = (fam, info["paquete"])
            if key in sample_info:
                fallos.append(f"muestra duplicada {fam}:{info['paquete']}")
            sample_info[key] = info
    extras_ref = m10_json["nulo_seleccionado"]["paquetes"]
    extras_keys = {("wheels_29", p) for p in extras_ref}
    if len(extras_keys) != 14:
        fallos.append(f"extras M1.10: {len(extras_keys)} != 14")
    if set(sample_info) & extras_keys:
        fallos.append("extras M1.10 solapa muestra M1.4")
    covered_keys = set(sample_info) | extras_keys
    if len(covered_keys) != 71:
        fallos.append(f"cubiertos: {len(covered_keys)} != 71")

    for fam in FAM_ORDEN:
        bruto, _, _ = cargar_familia(fam)
        paquetes = bruto["paquetes"]
        esperado_n = {"T3": 30, "wheels_29": 29, "pypi_90": 90}[fam]
        if len(paquetes) != esperado_n:
            fallos.append(
                f"familia {fam}: {len(paquetes)} != {esperado_n}")
        if fam != "wheels_29":
            for pkg in extras_ref:
                pass
        for pkg in sorted(paquetes):
            key = (fam, pkg)
            info = sample_info.get(key)
            estrato = info["estrato"] if info is not None else None
            rec, fs = _preparar_registro_ext(
                paquetes[pkg], fam, pkg, estrato,
                info is not None, key in covered_keys)
            fallos.extend(fs)
            if info is not None:
                comp = {
                    "n": rec["n"], "m": rec["m"],
                    "estrato": rec["estrato_m1_4"],
                    "objetivo_swaps": ENTREMEZCLA * rec["m"],
                }
                for campo, valor in comp.items():
                    if info.get(campo) != valor:
                        fallos.append(
                            f"{fam}:{pkg}.{campo}: "
                            f"sellado={info.get(campo)!r} "
                            f"medido={valor!r}")
                for campo_ref, campo_met in (
                        ("cortes_reales", "cortes"),
                        ("sin_cadena_reales", "sin_cadena"),
                        ("lam4_sin_cadena_reales", "lam4_sin_cadena"),
                        ("lam4_con_cadena_reales", "lam4_con_cadena"),
                        ("lam2_reales", "lam2")):
                    if info.get(campo_ref) != rec["real_met"][campo_met]:
                        fallos.append(
                            f"{fam}:{pkg}.{campo_ref}: "
                            f"sellado={info.get(campo_ref)!r} "
                            f"medido={rec['real_met'][campo_met]!r}")
            if key in extras_keys:
                ref = extras_ref[pkg]["real"]
                comp = {
                    "n": rec["n"], "m": rec["m"],
                    "objetivo_swaps": ENTREMEZCLA * rec["m"],
                    "cortes": rec["real_met"]["cortes"],
                    "sin_cadena": rec["real_met"]["sin_cadena"],
                    "lam4_sin_cadena": rec["real_met"]["lam4_sin_cadena"],
                    "lam4_con_cadena": rec["real_met"]["lam4_con_cadena"],
                    "lam2": rec["real_met"]["lam2"],
                    "sin_lam_lt4": rec["real_met"]["sin_lam_lt4"],
                    "paquete": pkg,
                }
                for campo, valor in comp.items():
                    if ref.get(campo) != valor:
                        fallos.append(
                            f"M1.10 {fam}:{pkg}.{campo}: "
                            f"sellado={ref.get(campo)!r} "
                            f"medido={valor!r}")
            registros.append(rec)
    if len(registros) != 149:
        fallos.append(f"registros: {len(registros)} != 149")
    if len({(r["familia"], r["paquete"]) for r in registros}) != len(registros):
        fallos.append("registros duplicados")
    return registros, sample_info, extras_keys, fallos


def _agregar_diag(recs):
    out = {
        "lam2_dc_hist": {},
        "firmas": {f: 0 for f in FIRMAS},
        "lam4_con_dc_hist": {},
        "lam4_sin_dc_hist": {},
        "lam4_dc_min": None,
        "lam4_violaciones_dc_lt_3": 0,
        "lam4_por_dc_con": {},
        "lam4_por_dc_sin": {},
    }

    def add_hist(dest, src):
        for k, v in src.items():
            dest[k] = dest.get(k, 0) + v

    def add_por_dc(dest, src):
        for dc, d in src.items():
            t = dest.setdefault(dc, {"F": 0, "R": 0, "B": 0, "N": 0})
            for k in ("F", "R", "B", "N"):
                t[k] += d[k]

    for rec in recs:
        d = rec["real_diag"]
        add_hist(out["lam2_dc_hist"], d["lam2_dc_hist"])
        add_hist(out["lam4_con_dc_hist"], d["lam4_con_dc_hist"])
        add_hist(out["lam4_sin_dc_hist"], d["lam4_sin_dc_hist"])
        for f in FIRMAS:
            out["firmas"][f] += d["firmas"][f]
        out["lam4_violaciones_dc_lt_3"] += \
            d["lam4_violaciones_dc_lt_3"]
        dm = d["lam4_dc_min"]
        if dm is not None and (
                out["lam4_dc_min"] is None or dm < out["lam4_dc_min"]):
            out["lam4_dc_min"] = dm
        add_por_dc(out["lam4_por_dc_con"], d["lam4_por_dc_con"])
        add_por_dc(out["lam4_por_dc_sin"], d["lam4_por_dc_sin"])
    for key in ("lam2_dc_hist", "lam4_con_dc_hist",
                "lam4_sin_dc_hist"):
        out[key] = {k: out[key][k] for k in sorted(out[key])}
    out["lam4_por_dc_con"] = {
        k: {kk: out["lam4_por_dc_con"][k][kk]
            for kk in ("F", "R", "B", "N")}
        for k in sorted(out["lam4_por_dc_con"])}
    out["lam4_por_dc_sin"] = {
        k: {kk: out["lam4_por_dc_sin"][k][kk]
            for kk in ("F", "R", "B", "N")}
        for k in sorted(out["lam4_por_dc_sin"])}
    return out


def validar_reales_149(registros, sample_info, extras_keys,
                       nulo_json, m11_json, m10_json, residuo_json):
    fallos = []
    rec_by_key = {(r["familia"], r["paquete"]): r for r in registros}
    all_keys = [(r["familia"], r["paquete"]) for r in registros]
    sample_keys = [k for k in all_keys if k in sample_info]
    new_keys = [k for k in all_keys
                if k not in sample_info and k not in extras_keys]
    for fam in FAM_ORDEN:
        nfac = sum(1 for r in registros if r["familia"] == fam)
        esp = {"T3": 30, "wheels_29": 29, "pypi_90": 90}[fam]
        if nfac != esp:
            fallos.append(f"familia {fam}: {nfac} != {esp}")
        act = sum(1 for r in registros
                  if r["familia"] == fam and r["activo"])
        ina = sum(1 for r in registros
                  if r["familia"] == fam and not r["activo"])
        esp_act = {"T3": 30, "wheels_29": 27, "pypi_90": 53}[fam]
        esp_ina = {"T3": 0, "wheels_29": 2, "pypi_90": 37}[fam]
        if act != esp_act:
            fallos.append(f"activos {fam}: {act} != {esp_act}")
        if ina != esp_ina:
            fallos.append(f"inactivos {fam}: {ina} != {esp_ina}")
    activos = sum(1 for r in registros if r["activo"])
    inactivos = sum(1 for r in registros if not r["activo"])
    if activos != 110 or inactivos != 39:
        fallos.append(f"activos/inactivos: {activos}/{inactivos} != 110/39")
    for r in registros:
        if r["activo"]:
            if not (r["n"] >= 2 and r["m"] >= 2):
                fallos.append(
                    f"activo invalido {r['familia']}:{r['paquete']}")
        else:
            if not (r["n"] == 1 and r["m"] == 0):
                fallos.append(
                    f"inactivo no n=1,m=0 {r['familia']}:{r['paquete']} "
                    f"n={r['n']} m={r['m']}")
    if len(sample_keys) != 57:
        fallos.append(f"muestra keys: {len(sample_keys)} != 57")
    if len(extras_keys) != 14:
        fallos.append(f"extras keys: {len(extras_keys)} != 14")
    if len(sample_keys) + len(extras_keys) != 71:
        fallos.append("cubiertos != 71")
    if len(new_keys) != 78:
        fallos.append(f"nuevos keys: {len(new_keys)} != 78")
    for fam, esp in (("T3", 15), ("wheels_29", 0), ("pypi_90", 63)):
        got = sum(1 for k in new_keys if k[0] == fam)
        if got != esp:
            fallos.append(f"nuevos {fam}: {got} != {esp}")
    for k in extras_keys:
        if k not in rec_by_key:
            fallos.append(f"extra M1.10 inexistente: {k}")

    # cortes por subconjunto
    def cortes_de(keys):
        return sum(rec_by_key[k]["real_met"]["cortes"] for k in keys)

    sample_cortes_fam = {
        fam: sum(rec_by_key[k]["real_met"]["cortes"]
                 for k in sample_keys if k[0] == fam)
        for fam in FAM_ORDEN}
    for fam, esp in (("T3", 240), ("wheels_29", 3732),
                     ("pypi_90", 211)):
        if sample_cortes_fam[fam] != esp:
            fallos.append(
                f"cortes muestra {fam}: {sample_cortes_fam[fam]} != {esp}")
    if cortes_de(sample_keys) != 4183:
        fallos.append(f"cortes muestra: {cortes_de(sample_keys)} != 4183")
    if cortes_de(all_keys) != 6775:
        fallos.append(f"cortes total: {cortes_de(all_keys)} != 6775")
    if cortes_de(sample_keys) + cortes_de(
            [k for k in all_keys if k in extras_keys]) != 6231:
        fallos.append("cortes cubiertos != 6231")
    if cortes_de(new_keys) != 544:
        fallos.append(f"cortes nuevos: {cortes_de(new_keys)} != 544")

    # decodificado por familia contra residuo_lam2_dc.json
    for fam in FAM_ORDEN:
        recs_fam = [r for r in registros if r["familia"] == fam]
        agg = _agregar_decoded_stats(recs_fam)
        ref = residuo_json["familias"][fam]["resumen"]
        for campo in ("cortes", "lam2", "dc_1", "dc_ge2", "firmas",
                      "cortes_1_1_cadena_simetrica",
                      "cortes_1_1_2_ciclo",
                      "nodos_1_1", "nodos_1_1_cadena_simetrica",
                      "nodos_1_1_2_ciclo"):
            if ref.get(campo) != agg[campo]:
                fallos.append(
                    f"residuo {fam}.{campo}: sellado={ref.get(campo)!r} "
                    f"medido={agg[campo]!r}")
    agg_tot = _agregar_decoded_stats(registros)
    for campo, esp in (("cortes", 6775), ("lam2", 5891),
                       ("dc_1", 5833), ("dc_ge2", 58),
                       ("nodos_1_1", 1139),
                       ("nodos_1_1_cadena_simetrica", 1097),
                       ("nodos_1_1_2_ciclo", 42)):
        if agg_tot[campo] != esp:
            fallos.append(
                f"total {campo}: {agg_tot[campo]} != {esp}")

    # muestra M1.4: reales de hipotesis_m1_11 > diagnostico_por_paquete
    diag_ref = {(x["familia"], x["paquete"]): x
                for x in m11_json["diagnostico_por_paquete"]}
    if len(diag_ref) != 57:
        fallos.append(f"M1.11 diagnostico: {len(diag_ref)} != 57")
    for key in sample_keys:
        ref = diag_ref.get(key)
        if ref is None:
            fallos.append(f"M1.11 diagnostico falta {key}")
            continue
        rec = rec_by_key[key]
        real_st = m11.resumen_side(m11.stats_de_side(rec["real_side"]))
        comp = {
            "familia": rec["familia"],
            "paquete": rec["paquete"],
            "estrato": rec["estrato_m1_4"],
            "n": rec["n"], "m": rec["m"],
            "real": real_st,
            "p_lam2_exacta": real_st["lam2"]["p_exacta"],
            "p_lam2": real_st["lam2"]["p"],
        }
        for campo, valor in comp.items():
            if ref.get(campo) != valor:
                fallos.append(
                    f"M1.11 {key}.{campo}: "
                    f"sellado={ref.get(campo)!r} medido={valor!r}")
    return fallos


# ------------------------------------------------------------- nulo paralelo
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
    rng = ng.RNG(ng.semilla_de(rec["familia"], rec["paquete"], rep))
    batch = 16 if n < 100 else (64 if n < 500 else 256)
    objetivo = ENTREMEZCLA * m
    edges, acc, att, rs, br = ng.rewire(
        n, edges0, rng, objetivo, batch)
    lista, _br = medir_aristas_lado_ext(
        n, edges, rec["names"], rec["ext"])
    met, side, cats, diag = metricas_lado_ext(lista)
    return (idx, rep, acc, att, rs, br, met, side, cats, diag)


def correr_nulo(registros):
    tareas = [(idx, rep) for idx in range(len(registros))
              for rep in range(REPLICAS)]
    max_workers = min(8, os.cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=max_workers,
                             initializer=_init_worker,
                             initargs=(registros,)) as pool:
        return list(pool.map(_tarea, tareas, chunksize=1))


# ----------------------------------------------- validaciones del nulo/censo
def resumen_propio_p(obs, vals):
    vals_def = [v for v in vals if v is not None]
    r_eff = len(vals_def)
    media = (sum(vals_def, Fraction(0)) / r_eff) if r_eff else None
    out = {
        "definido": bool(obs is not None and r_eff > 0),
        "R_eff": r_eff,
        "R_excluidas": len(vals) - r_eff,
        "p_lam2_real_exacta": _exacta_or_none(obs),
        "p_lam2_real": _d6_or_none(obs),
        "p_lam2_nulo_medio_exacta": _exacta_or_none(media),
        "p_lam2_nulo_medio": _d6_or_none(media),
    }
    if r_eff:
        orden = sorted(vals_def)
        out.update({
            "nulo_mediana_inferior_exacta":
                exacta(orden[(r_eff - 1) // 2]),
            "nulo_mediana_inferior": d6(orden[(r_eff - 1) // 2]),
            "nulo_min_exacto": exacta(orden[0]),
            "nulo_min": d6(orden[0]),
            "nulo_max_exacto": exacta(orden[-1]),
            "nulo_max": d6(orden[-1]),
        })
    else:
        out.update({
            "nulo_mediana_inferior_exacta": None,
            "nulo_mediana_inferior": None,
            "nulo_min_exacto": None, "nulo_min": None,
            "nulo_max_exacto": None, "nulo_max": None,
        })
    if obs is not None and r_eff > 0:
        p_ge = Fraction(
            1 + sum(1 for v in vals_def if v >= obs), r_eff + 1)
        p_le = Fraction(
            1 + sum(1 for v in vals_def if v <= obs), r_eff + 1)
        out.update({
            "p_ge_exacta": exacta(p_ge), "p_ge": d6(p_ge),
            "p_le_exacta": exacta(p_le), "p_le": d6(p_le),
        })
    else:
        out.update({"p_ge_exacta": None, "p_ge": None,
                    "p_le_exacta": None, "p_le": None})
    return out


def clase_propio(res):
    if not res["definido"]:
        return "SIN_DATOS_PROPIO_NULO"
    if Fraction(res["p_le_exacta"]) == UNO_65:
        return "EXTREMO_RETURN_PROPIO_NULO"
    if Fraction(res["p_ge_exacta"]) == UNO_65:
        return "EXTREMO_FORWARD_PROPIO_NULO"
    return "COMPATIBLE_PROPIO_NULO"


def veredicto_nivel(res):
    if res.get("no_definida"):
        return "SIN_DATOS"
    if Fraction(res["p_le_exacta"]) == UNO_65:
        return "POLARIDAD_MAS_RETURN_QUE_GRADOS"
    if Fraction(res["p_ge_exacta"]) == UNO_65:
        return "POLARIDAD_MAS_FORWARD_QUE_GRADOS"
    return "COMPATIBLE_CON_GRADOS"


def _side4(side):
    return {s: {k: side[s][k] for k in ("F", "R", "B", "N")}
            for s in ESTRATOS_M11}


def _check_met_side_cats(etiqueta, met, side, cats, diag, fallos):
    for s in ESTRATOS:
        d = side[s]
        if d["F"] + d["R"] + d["B"] != d["N"]:
            fallos.append(f"{etiqueta}.{s}: F+R+B != N")
        if min(d["F"], d["R"], d["B"], d["N"]) < 0:
            fallos.append(f"{etiqueta}.{s}: contador negativo")
    if side["all"]["N"] != met["cortes"]:
        fallos.append(f"{etiqueta}: N_all != cortes")
    if side["lam2"]["N"] != met["lam2"]:
        fallos.append(f"{etiqueta}: N_lam2 != lam2")
    if side["sin"]["N"] != met["sin_cadena"]:
        fallos.append(f"{etiqueta}: N_sin != sin_cadena")
    if side["lam4_con_cadena"]["N"] != met["lam4_con_cadena"]:
        fallos.append(f"{etiqueta}: N_lam4_con != lam4_con_cadena")
    if side["lam4_sin_cadena"]["N"] != met["lam4_sin_cadena"]:
        fallos.append(f"{etiqueta}: N_lam4_sin != lam4_sin_cadena")
    if (side["lam2"]["N"] + side["long"]["N"] + side["sin"]["N"]
            != side["all"]["N"]):
        fallos.append(f"{etiqueta}: particion de estratos rota")
    if met["sin_lam_lt4"] != 0:
        fallos.append(f"{etiqueta}: sin_lam_lt4 != 0")
    if (met["lam4_con_cadena"] + met["lam4_sin_cadena"]
            != met["lam4_n"]):
        fallos.append(f"{etiqueta}: lam4_con + lam4_sin != lam4_n")
    if (side["lam4_con_cadena"]["N"] + side["lam4_sin_cadena"]["N"]
            != met["lam4_n"]):
        fallos.append(f"{etiqueta}: N_lam4 != lam4_n")
    for k in ("F", "R", "B", "N"):
        s = sum(cats[c][k] for c in CATEGORIAS)
        if s != side["lam2"][k]:
            fallos.append(f"{etiqueta}: categorias {k} no particionan lam2")
    if sum(cats[c]["N"] for c in CATEGORIAS) != met["lam2"]:
        fallos.append(f"{etiqueta}: N categorias != lam2")
    # diagnostico coherente con contadores
    if sum(diag["lam2_dc_hist"].values()) != side["lam2"]["N"]:
        fallos.append(f"{etiqueta}: hist dc lam2 != N_lam2")
    if sum(diag["firmas"].values()) != diag["lam2_dc_hist"].get(1, 0):
        fallos.append(f"{etiqueta}: firmas != lam2 dc=1")
    if (sum(diag["lam4_con_dc_hist"].values())
            != met["lam4_con_cadena"]):
        fallos.append(f"{etiqueta}: hist dc lam4_con != lam4_con")
    if (sum(diag["lam4_sin_dc_hist"].values())
            != met["lam4_sin_cadena"]):
        fallos.append(f"{etiqueta}: hist dc lam4_sin != lam4_sin")
    tot_hist4 = (sum(diag["lam4_con_dc_hist"].values())
                 + sum(diag["lam4_sin_dc_hist"].values()))
    if tot_hist4 != met["lam4_n"]:
        fallos.append(f"{etiqueta}: hist dc lam4 total != lam4_n")
    viol_hist = sum(v for dc, v in diag["lam4_con_dc_hist"].items()
                    if dc < 3) + sum(
        v for dc, v in diag["lam4_sin_dc_hist"].items() if dc < 3)
    if viol_hist != diag["lam4_violaciones_dc_lt_3"]:
        fallos.append(f"{etiqueta}: violaciones lam4 != hist dc<3")
    dcs = [dc for dc, v in diag["lam4_con_dc_hist"].items() if v] + \
          [dc for dc, v in diag["lam4_sin_dc_hist"].items() if v]
    dc_min = min(dcs) if dcs else None
    if diag["lam4_dc_min"] != dc_min:
        fallos.append(f"{etiqueta}: lam4_dc_min inconsistente")
    for clave_side, clave_por in (
            ("lam4_con_cadena", "lam4_por_dc_con"),
            ("lam4_sin_cadena", "lam4_por_dc_sin")):
        agg = {"F": 0, "R": 0, "B": 0, "N": 0}
        for dc, d in diag[clave_por].items():
            for k in ("F", "R", "B", "N"):
                agg[k] += d[k]
        for k in ("F", "R", "B", "N"):
            if agg[k] != side[clave_side][k]:
                fallos.append(
                    f"{etiqueta}: {clave_por} {k} != {clave_side}")


def validar_nulo(resultados, registros, nulo_json, m11_json,
                 m10_json, m12_json):
    R = REPLICAS
    fallos_pkg = []
    fallos_amb = []
    fallos_m11 = []
    fallos_m10 = []
    fallos_m12 = []
    fallos_cons = []
    rec_by_key = {(r["familia"], r["paquete"]): r for r in registros}
    all_keys = [(r["familia"], r["paquete"]) for r in registros]
    key_to_idx = {k: i for i, k in enumerate(all_keys)}
    sample_keys = [k for k in all_keys
                   if rec_by_key[k]["en_muestra"]]
    extra_keys = [k for k in all_keys
                  if not rec_by_key[k]["en_muestra"]
                  and rec_by_key[k]["cubierto_previo"]]
    covered_keys = [k for k in all_keys
                    if rec_by_key[k]["cubierto_previo"]]
    pkg_acc = {}
    for key in all_keys:
        pkg_acc[key] = {
            "base": {k: 0 for k in CAMPOS_BASE_LT4},
            "side": vacio_side_ext(),
            "cats": vacio_cats(),
            "aceptados": 0, "intentos": 0, "rechazados": 0,
            "rollbacks": 0,
            "series": [None] * R,
            "side_por_replica": [None] * R,
            "cats_por_replica": [None] * R,
            "diag_por_replica": [None] * R,
        }
    vistos = set()
    for fila in resultados:
        if len(fila) != 10:
            fallos_cons.append("fila de resultado con longitud incorrecta")
            continue
        idx, rep, acc, att, rs, br, met, side, cats, diag = fila
        if idx < 0 or idx >= len(all_keys) or rep < 0 or rep >= R:
            fallos_cons.append(f"indice/replica fuera de rango {idx}:{rep}")
            continue
        if (idx, rep) in vistos:
            fallos_cons.append(f"tarea duplicada {idx}:{rep}")
            continue
        vistos.add((idx, rep))
        key = all_keys[idx]
        rec = registros[idx]
        if key_to_idx.get(key) != idx:
            fallos_cons.append(f"indice no coincide con key {key}")
        pa = pkg_acc[key]
        if pa["series"][rep] is not None:
            fallos_cons.append(f"replica duplicada para {key}:{rep}")
            continue
        pa["series"][rep] = met
        pa["side_por_replica"][rep] = {
            s: dict(side[s]) for s in ESTRATOS}
        pa["cats_por_replica"][rep] = {
            c: dict(cats[c]) for c in CATEGORIAS}
        pa["diag_por_replica"][rep] = diag
        for k in CAMPOS_BASE_LT4:
            pa["base"][k] += met[k]
        sumar_side_ext(pa["side"], side)
        sumar_cats(pa["cats"], cats)
        pa["aceptados"] += acc
        pa["intentos"] += att
        pa["rechazados"] += rs
        pa["rollbacks"] += br
        if not rec["activo"]:
            if (rec["n"] != 1 or rec["m"] != 0 or
                    acc or att or rs or br or
                    met["cortes"] != 0 or met["lam2"] != 0 or
                    side["all"]["N"] != 0 or
                    any(cats[c]["N"] for c in CATEGORIAS)):
                fallos_cons.append(
                    f"inactivo con actividad {key}:r{rep}")
    if len(vistos) != len(registros) * R:
        fallos_cons.append(
            f"tareas incompletas: {len(vistos)} != "
            f"{len(registros) * R}")
    for rep in range(R):
        for key in all_keys:
            if pkg_acc[key]["series"][rep] is None:
                fallos_cons.append(f"falta {key} en replica {rep}")
        for fam in FAM_ORDEN:
            c = sum(1 for k in all_keys
                    if k[0] == fam
                    and pkg_acc[k]["series"][rep] is not None)
            esp = {"T3": 30, "wheels_29": 29, "pypi_90": 90}[fam]
            if c != esp:
                fallos_cons.append(
                    f"replica {rep} {fam}: {c} != {esp}")
        act = sum(1 for k in all_keys
                  if rec_by_key[k]["activo"]
                  and pkg_acc[k]["series"][rep] is not None)
        ina = sum(1 for k in all_keys
                  if not rec_by_key[k]["activo"]
                  and pkg_acc[k]["series"][rep] is not None)
        if act != 110 or ina != 39:
            fallos_cons.append(
                f"replica {rep} activos/inactivos: {act}/{ina}")

    # 1) reproduccion por paquete de nulo_grados.json > muestra
    for key in sample_keys:
        fam, pkg = key
        info = next(p for p in nulo_json["muestra"][fam]["paquetes"]
                    if p["paquete"] == pkg)
        rec = rec_by_key[key]
        pa = pkg_acc[key]
        esperado = {
            "n": rec["n"], "m": rec["m"],
            "estrato": rec["estrato_m1_4"],
            "objetivo_swaps": ENTREMEZCLA * rec["m"],
            "swaps_aceptados_total": pa["aceptados"],
            "intentos_total": pa["intentos"],
            "rechazos_total": pa["rechazados"],
            "rollbacks_total": pa["rollbacks"],
            "cortes_reales": rec["real_met"]["cortes"],
            "sin_cadena_reales": rec["real_met"]["sin_cadena"],
            "lam4_sin_cadena_reales":
                rec["real_met"]["lam4_sin_cadena"],
            "lam4_con_cadena_reales":
                rec["real_met"]["lam4_con_cadena"],
            "lam2_reales": rec["real_met"]["lam2"],
            "cortes_nulo_medio": d6(Fraction(pa["base"]["cortes"], R)),
            "sin_cadena_nulo_medio":
                d6(Fraction(pa["base"]["sin_cadena"], R)),
            "lam4_sin_cadena_nulo_medio":
                d6(Fraction(pa["base"]["lam4_sin_cadena"], R)),
        }
        for campo, valor in esperado.items():
            if info.get(campo) != valor:
                fallos_pkg.append(
                    f"{fam}:{pkg}.{campo}: "
                    f"sellado={info.get(campo)!r} medido={valor!r}")

    # 2) reproduccion de ambitos M1.4 con ng.resumir_ambito
    ref_corpus, fallos_corpus = ng.corpus_referencia()
    if fallos_corpus:
        fallos_amb.extend(fallos_corpus)
    for scope in SCOPES:
        keys = (sample_keys if scope == "agregado"
                else [k for k in sample_keys if k[0] == scope])
        real_agg = {
            c: sum(rec_by_key[k]["real_met"][c] for k in keys)
            for c in CAMPOS_BASE}
        real_dict = {"paquetes": len(keys), **real_agg}
        series = []
        for rep in range(R):
            cb = {}
            for c in CAMPOS_BASE_LT4:
                cb[c] = sum(
                    pkg_acc[k]["series"][rep][c] for k in keys)
            series.append(cb)
        got = ng.resumir_ambito(
            real_dict, series, ref_corpus[scope], R)
        stored = nulo_json["ambitos"][scope]
        comparar_estructura(stored, got, f"M1.4.{scope}", fallos_amb)

    # 3) reproduccion de M1.11 (lado real y 64 replicas por ambito)
    for scope in SCOPES:
        keys = (sample_keys if scope == "agregado"
                else [k for k in sample_keys if k[0] == scope])
        stored = m11_json["nulo"][scope]
        if stored.get("replicas") != R:
            fallos_m11.append(
                f"M1.11.{scope}.replicas != {R}")
        rs = vacio_side_ext()
        for key in keys:
            sumar_side_ext(rs, rec_by_key[key]["real_side"])
        got_real = m11.resumen_side(
            m11.stats_de_side(_side4(rs)))
        comparar_estructura(stored.get("real_lado"), got_real,
                            f"M1.11.{scope}.real_lado", fallos_m11)
        got_rep = []
        for rep in range(R):
            ss = vacio_side_ext()
            for key in keys:
                sumar_side_ext(
                    ss, pkg_acc[key]["side_por_replica"][rep])
            s4 = _side4(ss)
            got_rep.append(
                {s: dict(s4[s]) for s in ESTRATOS_M11})
        comparar_estructura(stored.get("side_por_replica"), got_rep,
                            f"M1.11.{scope}.side_por_replica",
                            fallos_m11)

    # 4) repeticion exacta de M1.10 en los 14 adicionales
    refs_m10 = m10_json["nulo_seleccionado"]["paquetes"]
    for key in sorted(extra_keys):
        pkg = key[1]
        rec = rec_by_key[key]
        pa = pkg_acc[key]
        ref = refs_m10[pkg]
        got_series = [
            {c: pa["series"][rep][c] for c in CAMPOS_SERIE_M10}
            for rep in range(R)
        ]
        comparar_estructura(ref["series"], got_series,
                            f"M1.10.{pkg}.series", fallos_m10)
        got_real = {
            "cortes": rec["real_met"]["cortes"],
            "intentos_total": pa["intentos"],
            "lam2": rec["real_met"]["lam2"],
            "lam4_con_cadena": rec["real_met"]["lam4_con_cadena"],
            "lam4_sin_cadena": rec["real_met"]["lam4_sin_cadena"],
            "m": rec["m"], "n": rec["n"],
            "objetivo_swaps": ENTREMEZCLA * rec["m"],
            "paquete": pkg,
            "rechazos_total": pa["rechazados"],
            "rollbacks_total": pa["rollbacks"],
            "sin_cadena": rec["real_met"]["sin_cadena"],
            "sin_lam_lt4": rec["real_met"]["sin_lam_lt4"],
            "swaps_aceptados_total": pa["aceptados"],
        }
        comparar_estructura(ref["real"], got_real,
                            f"M1.10.{pkg}.real", fallos_m10)

    # 5) reproduccion exacta de M1.12 en los 71 paquetes cubiertos
    rows12 = m12_json["por_paquete"]
    if len(rows12) != 71:
        fallos_m12.append(f"M1.12 filas: {len(rows12)} != 71")
    keys_m12 = set()
    for row in rows12:
        key = (row["familia"], row["paquete"])
        keys_m12.add(key)
        if key not in pkg_acc:
            fallos_m12.append(f"M1.12 fila no existe: {key}")
            continue
        rec = rec_by_key[key]
        pa = pkg_acc[key]
        obs = p_de_side(rec["real_side"], "lam2")
        vals = [p_de_side(pa["side_por_replica"][rep], "lam2")
                for rep in range(R)]
        rp = resumen_propio_p(obs, vals)
        cls = clase_propio(rp)
        if row.get("p_lam2_real_exacta") != rp["p_lam2_real_exacta"]:
            fallos_m12.append(
                f"M1.12 {key}.p_lam2_real_exacta difiere")
        if (row.get("p_lam2_nulo_medio_exacta")
                != rp["p_lam2_nulo_medio_exacta"]):
            fallos_m12.append(
                f"M1.12 {key}.p_lam2_nulo_medio_exacta difiere")
        got_nulas = [_exacta_or_none(v) for v in vals]
        if row.get("p_lam2_nulas_exactas") != got_nulas:
            fallos_m12.append(
                f"M1.12 {key}.p_lam2_nulas_exactas difiere")
        if row.get("clase_propio_nulo") != cls:
            fallos_m12.append(
                f"M1.12 {key}.clase_propio_nulo difiere")
    if keys_m12 != set(covered_keys):
        fallos_m12.append("M1.12 filas no coinciden con 71 cubiertos")
    wheels_keys = [k for k in all_keys if k[0] == "wheels_29"]
    obs5 = p_de_side(
        _agregar_side_keys_estatico(rec_by_key, wheels_keys), "lam2")
    vals5 = []
    for rep in range(R):
        ss = vacio_side_ext()
        for key in wheels_keys:
            sumar_side_ext(ss, pkg_acc[key]["side_por_replica"][rep])
        vals5.append(p_de_side(ss, "lam2"))
    got5 = m11.resumen_frac(obs5, vals5)
    stored5 = m12_json["secundarios"]["5_p_lam2_wheels_29_completo"][
        "resumen"]
    comparar_estructura(stored5, got5, "M1.12.5", fallos_m12)

    # 6) consistencia real y de todas las replicas
    for rec in registros:
        key = (rec["familia"], rec["paquete"])
        _check_met_side_cats(
            f"real:{key[0]}:{key[1]}", rec["real_met"],
            rec["real_side"], rec["real_cats"], rec["real_diag"],
            fallos_cons)
        if not rec["activo"]:
            if p_de_side(rec["real_side"], "lam2") is not None:
                fallos_cons.append(f"inactivo real con p_lam2 {key}")
        for rep in range(R):
            met = pkg_acc[key]["series"][rep]
            side = pkg_acc[key]["side_por_replica"][rep]
            cats = pkg_acc[key]["cats_por_replica"][rep]
            diag = pkg_acc[key]["diag_por_replica"][rep]
            if met is None or side is None:
                continue
            _check_met_side_cats(
                f"nulo:{key[0]}:{key[1]}:r{rep}",
                met, side, cats, diag, fallos_cons)
    return {
        "pkg_acc": pkg_acc,
        "fallos_pkg": fallos_pkg,
        "fallos_amb": fallos_amb,
        "fallos_m11": fallos_m11,
        "fallos_m10": fallos_m10,
        "fallos_m12": fallos_m12,
        "fallos_cons": fallos_cons,
    }


def _agregar_side_keys_estatico(rec_by_key, keys):
    out = vacio_side_ext()
    for key in keys:
        sumar_side_ext(out, rec_by_key[key]["real_side"])
    return out


# --------------------------------------------------------- resumenes y anatomia
def resumen_nulo_medio_estratos(pa):
    R = REPLICAS
    out = {}
    for s in ESTRATOS_M11:
        fs = sum(pa["side_por_replica"][r][s]["F"] for r in range(R))
        rs = sum(pa["side_por_replica"][r][s]["R"] for r in range(R))
        bs = sum(pa["side_por_replica"][r][s]["B"] for r in range(R))
        ns = sum(pa["side_por_replica"][r][s]["N"] for r in range(R))
        ss = fs - rs
        p_vals = [p_de_side(pa["side_por_replica"][r], s)
                  for r in range(R)]
        p_def = [v for v in p_vals if v is not None]
        p_medio = (sum(p_def, Fraction(0)) / len(p_def)) if p_def else None
        out[s] = {
            "F_medio": d6(Fraction(fs, R)),
            "F_medio_exacto": exacta(Fraction(fs, R)),
            "R_medio": d6(Fraction(rs, R)),
            "R_medio_exacto": exacta(Fraction(rs, R)),
            "B_medio": d6(Fraction(bs, R)),
            "B_medio_exacto": exacta(Fraction(bs, R)),
            "N_medio": d6(Fraction(ns, R)),
            "N_medio_exacto": exacta(Fraction(ns, R)),
            "S_medio": d6(Fraction(ss, R)),
            "S_medio_exacto": exacta(Fraction(ss, R)),
            "p_medio": _d6_or_none(p_medio),
            "p_medio_exacto": _exacta_or_none(p_medio),
            "p_medio_R_eff": len(p_def),
        }
    return out


def resumen_nulo_medio_categorias(pa):
    R = REPLICAS
    out = {}
    for c in CATEGORIAS:
        fs = sum(pa["cats_por_replica"][r][c]["F"] for r in range(R))
        rs = sum(pa["cats_por_replica"][r][c]["R"] for r in range(R))
        bs = sum(pa["cats_por_replica"][r][c]["B"] for r in range(R))
        ns = sum(pa["cats_por_replica"][r][c]["N"] for r in range(R))
        ss = fs - rs
        out[c] = {
            "F_medio_exacto": exacta(Fraction(fs, R)),
            "F_medio": d6(Fraction(fs, R)),
            "R_medio_exacto": exacta(Fraction(rs, R)),
            "R_medio": d6(Fraction(rs, R)),
            "B_medio_exacto": exacta(Fraction(bs, R)),
            "B_medio": d6(Fraction(bs, R)),
            "N_medio_exacto": exacta(Fraction(ns, R)),
            "N_medio": d6(Fraction(ns, R)),
            "S_medio_exacto": exacta(Fraction(ss, R)),
            "S_medio": d6(Fraction(ss, R)),
        }
    return out


def evaluar_anatomia(side, cats):
    c = cats
    desbalance_11 = (
        c[CAT_2C]["F"] + c[CAT_CS]["F"]
        - c[CAT_2C]["R"] - c[CAT_CS]["R"])
    cond_a = (desbalance_11 == 0)
    cond_b = (c[CAT_1M]["R"] == 0)
    cond_c = (c[CAT_M1]["F"] == 0)
    cond_d = (c[CAT_MM]["N"] == 0)
    s_lam2 = side["lam2"]["F"] - side["lam2"]["R"]
    s_mec = (
        (c[CAT_1M]["N"] - c[CAT_1M]["B"])
        - (c[CAT_M1]["N"] - c[CAT_M1]["B"])
        + (c[CAT_GE2]["F"] - c[CAT_GE2]["R"]))
    dev = s_lam2 - s_mec
    viol = {
        "a": 0 if cond_a else 1,
        "b": 0 if cond_b else 1,
        "c": 0 if cond_c else 1,
        "d": 0 if cond_d else 1,
    }
    return {
        "condiciones": {
            "a_1_1_balance": cond_a,
            "b_dc1_1_mayor_R_cero": cond_b,
            "c_dc1_mayor_1_F_cero": cond_c,
            "d_dc1_mayor_mayor_N_cero": cond_d,
        },
        "violaciones": viol,
        "desbalance_1_1": desbalance_11,
        "S_lam2": s_lam2,
        "S_mecanico_esperado": s_mec,
        "desviacion_mecanica": dev,
        "B_observado": {cat: c[cat]["B"] for cat in CATEGORIAS},
    }


def main():
    nulo_json = cargar_json(NULO_JSON)
    m11_json = cargar_json(M11_JSON)
    m10_json = cargar_json(M10_JSON)
    m12_json = cargar_json(M12_JSON)
    residuo_json = cargar_json(RESIDUO_JSON)
    fallos_integridad = []

    sha_ng = sha256_archivo(AQUI / "nulo_grados.py")
    sha_m11 = sha256_archivo(AQUI / "hipotesis_m1_11.py")
    sha_m12 = sha256_archivo(AQUI / "hipotesis_m1_12.py")
    sha_prereg = sha256_archivo(PREREG)
    sha_script = sha256_archivo(Path(__file__))
    if sha_ng != nulo_json.get("sha256_script"):
        fallos_integridad.append(
            "sha256(nulo_grados.py) != nulo_grados.json.sha256_script")
    if sha_m11 != m11_json.get("sha256_script"):
        fallos_integridad.append(
            "sha256(hipotesis_m1_11.py) != "
            "hipotesis_m1_11.json.sha256_script")
    if sha_m12 != m12_json.get("sha256_script"):
        fallos_integridad.append(
            "sha256(hipotesis_m1_12.py) != "
            "hipotesis_m1_12.json.sha256_script")
    at_base = ng.autotest_rapido()
    if at_base.get("fallos") != 0 or at_base.get("casos") != 120:
        fallos_integridad.append(f"autotest_rapido inesperado: {at_base}")
    at_lado = m11.autotest_lado()
    if (at_lado.get("fallos") != 0 or at_lado.get("casos") != 72
            or at_lado.get("cortes") != 168):
        fallos_integridad.append(f"autotest_lado inesperado: {at_lado}")
    at_ext = autotest_ext()
    if (at_ext.get("fallos") != 0 or at_ext.get("casos") != 72
            or at_ext.get("cortes") != 168):
        fallos_integridad.append(f"autotest_ext inesperado: {at_ext}")
    print(f"autotest base: {at_base['casos']} casos, "
          f"fallos {at_base['fallos']}", flush=True)
    print(f"autotest lado: {at_lado['casos']} casos, "
          f"{at_lado['cortes']} cortes, fallos {at_lado['fallos']}",
          flush=True)
    print(f"autotest ext: {at_ext['casos']} casos, "
          f"{at_ext['cortes']} cortes, fallos {at_ext['fallos']}",
          flush=True)
    if fallos_integridad:
        for f in fallos_integridad:
            print(f"  ABORTA: {f}", flush=True)
        return 1

    registros, sample_info, extras_keys, fallos_build = \
        construir_registros_149(nulo_json, m10_json)
    fallos_real = validar_reales_149(
        registros, sample_info, extras_keys, nulo_json, m11_json,
        m10_json, residuo_json)
    fallos_real_tot = fallos_build + fallos_real
    print(f"validacion real: {len(registros)} paquetes, "
          f"{sum(r['real_met']['cortes'] for r in registros)} cortes, "
          f"fallos {len(fallos_real_tot)}", flush=True)
    if fallos_real_tot:
        for f in fallos_real_tot[:40]:
            print(f"  fallo real: {f}", flush=True)
        return 1

    resultados = correr_nulo(registros)
    val = validar_nulo(
        resultados, registros, nulo_json, m11_json, m10_json, m12_json)
    pkg_acc = val["pkg_acc"]
    fallos_m14_m11 = (
        val["fallos_pkg"] + val["fallos_amb"] + val["fallos_m11"])
    print(
        f"reproduccion M1.4/M1.11: fallos {len(fallos_m14_m11)}; "
        f"M1.10: fallos {len(val['fallos_m10'])}; "
        f"M1.12: fallos {len(val['fallos_m12'])}; "
        f"consistencia: fallos {len(val['fallos_cons'])}", flush=True)
    if (fallos_m14_m11 or val["fallos_m10"] or val["fallos_m12"]
            or val["fallos_cons"]):
        for f in (fallos_m14_m11 + val["fallos_m10"]
                  + val["fallos_m12"] + val["fallos_cons"])[:60]:
            print(f"  fallo nulo: {f}", flush=True)
        return 1

    rec_by_key = {(r["familia"], r["paquete"]): r for r in registros}
    ordenados = sorted(
        registros,
        key=lambda r: (FAM_ORDEN.index(r["familia"]), r["paquete"]))
    all_keys = [(r["familia"], r["paquete"]) for r in ordenados]
    keys_fam = {fam: [k for k in all_keys if k[0] == fam]
                for fam in FAM_ORDEN}
    scope_keys = dict(keys_fam)
    scope_keys["agregado"] = list(all_keys)
    sample_keys = [k for k in all_keys
                   if rec_by_key[k]["en_muestra"]]
    extra_keys = [k for k in all_keys
                  if rec_by_key[k]["cubierto_previo"]
                  and not rec_by_key[k]["en_muestra"]]
    covered_keys = [k for k in all_keys
                    if rec_by_key[k]["cubierto_previo"]]
    active_keys = [k for k in all_keys if rec_by_key[k]["activo"]]
    inactive_keys = [k for k in all_keys
                     if not rec_by_key[k]["activo"]]
    new_keys = [k for k in all_keys
                if not rec_by_key[k]["cubierto_previo"]]

    # real agregado por ambito
    scope_real_side = {}
    scope_real_cats = {}
    for scope in SCOPES:
        ss = vacio_side_ext()
        cc = vacio_cats()
        for key in scope_keys[scope]:
            rec = rec_by_key[key]
            sumar_side_ext(ss, rec["real_side"])
            sumar_cats(cc, rec["real_cats"])
        scope_real_side[scope] = ss
        scope_real_cats[scope] = cc

    # nulo agregado por ambito y replica
    scope_side_rep = {}
    scope_cats_rep = {}
    for scope in SCOPES:
        srep = []
        crep = []
        for rep in range(REPLICAS):
            ss = vacio_side_ext()
            cc = vacio_cats()
            for key in scope_keys[scope]:
                pa = pkg_acc[key]
                sumar_side_ext(ss, pa["side_por_replica"][rep])
                sumar_cats(cc, pa["cats_por_replica"][rep])
            srep.append(ss)
            crep.append(cc)
        scope_side_rep[scope] = srep
        scope_cats_rep[scope] = crep

    # por paquete y propios
    p_real_by_key = {}
    p_series_by_key = {}
    p_nulo_medio_by_key = {}
    residuo_by_key = {}
    propio_by_key = {}
    clase_by_key = {}
    for key in all_keys:
        rec = rec_by_key[key]
        pa = pkg_acc[key]
        p_real = p_de_side(rec["real_side"], "lam2")
        vals = [p_de_side(pa["side_por_replica"][rep], "lam2")
                for rep in range(REPLICAS)]
        p_real_by_key[key] = p_real
        p_series_by_key[key] = vals
        rp = resumen_propio_p(p_real, vals)
        propio_by_key[key] = rp
        p_mean = (None if rp["p_lam2_nulo_medio_exacta"] is None
                  else Fraction(rp["p_lam2_nulo_medio_exacta"]))
        p_nulo_medio_by_key[key] = p_mean
        residuo_by_key[key] = (
            p_real - p_mean
            if (p_real is not None and p_mean is not None) else None)
        clase_by_key[key] = clase_propio(rp)

    por_paquete = []
    for rec in ordenados:
        key = (rec["familia"], rec["paquete"])
        pa = pkg_acc[key]
        cov = rec["cov"]
        p_real = p_real_by_key[key]
        p_mean = p_nulo_medio_by_key[key]
        residuo = residuo_by_key[key]
        por_paquete.append({
            "en_muestra_m1_4": rec["en_muestra"],
            "cubierto_nulo_previo": rec["cubierto_previo"],
            "familia": rec["familia"], "paquete": rec["paquete"],
            "estrato_m1_4": rec["estrato_m1_4"],
            "n": rec["n"], "m": rec["m"], "activo": rec["activo"],
            "densidad_exacta": _exacta_or_none(cov["densidad"]),
            "densidad": _d6_or_none(cov["densidad"]),
            "cuota_salida_exacta": _exacta_or_none(cov["cuota_salida"]),
            "cuota_salida": _d6_or_none(cov["cuota_salida"]),
            "cuota_entrada_exacta": _exacta_or_none(cov["cuota_entrada"]),
            "cuota_entrada": _d6_or_none(cov["cuota_entrada"]),
            "cuota_total_exacta": _exacta_or_none(cov["cuota_total"]),
            "cuota_total": _d6_or_none(cov["cuota_total"]),
            "real": resumen_side_ext(
                stats_de_side_ext(rec["real_side"])),
            "real_categorias_lam2": {
                cat: _raw_stats(rec["real_cats"][cat])
                for cat in CATEGORIAS},
            "real_lambda4_con_cadena": _raw_stats(
                rec["real_side"]["lam4_con_cadena"]),
            "real_lambda4_sin_cadena": _raw_stats(
                rec["real_side"]["lam4_sin_cadena"]),
            "nulo_medio": resumen_nulo_medio_estratos(pa),
            "nulo_medio_categorias_lam2":
                resumen_nulo_medio_categorias(pa),
            "p_lam2_real_exacta": _exacta_or_none(p_real),
            "p_lam2_real": _d6_or_none(p_real),
            "p_lam2_nulo_medio_exacta": _exacta_or_none(p_mean),
            "p_lam2_nulo_medio": _d6_or_none(p_mean),
            "residuo_lam2_exacto": _exacta_or_none(residuo),
            "residuo_lam2": _d6_or_none(residuo),
            "propio_nulo": propio_by_key[key],
            "p_lam2_nulas_exactas": [
                _exacta_or_none(v) for v in p_series_by_key[key]],
            "clase_propio_nulo": clase_by_key[key],
        })

    # resumen de extremos propios
    def resumen_extremos(keys):
        recuentos = {c: 0 for c in CLASES}
        ext_ret = []
        ext_fwd = []
        for key in keys:
            c = clase_by_key[key]
            recuentos[c] += 1
            if c in ("EXTREMO_RETURN_PROPIO_NULO",
                     "EXTREMO_FORWARD_PROPIO_NULO"):
                item = {
                    "familia": key[0], "paquete": key[1],
                    "clase": c,
                    "p_lam2_real_exacta":
                        propio_by_key[key]["p_lam2_real_exacta"],
                    "p_lam2_nulo_medio_exacta":
                        propio_by_key[key]["p_lam2_nulo_medio_exacta"],
                    "p_le_exacta": propio_by_key[key]["p_le_exacta"],
                    "p_ge_exacta": propio_by_key[key]["p_ge_exacta"],
                }
                if c == "EXTREMO_RETURN_PROPIO_NULO":
                    ext_ret.append(item)
                else:
                    ext_fwd.append(item)
        return {"paquetes": len(keys), "recuentos": recuentos,
                "extremos_return": ext_ret,
                "extremos_forward": ext_fwd}

    resumen_extremos_out = {
        "censo_149": resumen_extremos(all_keys),
        "cubiertos_71": resumen_extremos(covered_keys),
        "nuevos_78": resumen_extremos(new_keys),
        "por_familia": {
            fam: resumen_extremos(keys_fam[fam])
            for fam in FAM_ORDEN},
    }

    # censo 149: recuentos y resumen real
    activos_fam = {
        fam: sum(1 for k in keys_fam[fam]
                 if rec_by_key[k]["activo"])
        for fam in FAM_ORDEN}
    inactivos_fam = {
        fam: sum(1 for k in keys_fam[fam]
                 if not rec_by_key[k]["activo"])
        for fam in FAM_ORDEN}
    muestra_fam = {
        fam: sum(1 for k in sample_keys if k[0] == fam)
        for fam in FAM_ORDEN}
    cubiertos_fam = {
        fam: sum(1 for k in covered_keys if k[0] == fam)
        for fam in FAM_ORDEN}
    nuevos_fam = {
        fam: sum(1 for k in new_keys if k[0] == fam)
        for fam in FAM_ORDEN}
    resumen_real_scope = {}
    for scope in SCOPES:
        keys = scope_keys[scope]
        base = {k: 0 for k in CAMPOS_MET}
        for key in keys:
            for k in CAMPOS_MET:
                base[k] += rec_by_key[key]["real_met"][k]
        resumen_real_scope[scope] = {
            "paquetes": len(keys),
            "activos": sum(1 for k in keys
                           if rec_by_key[k]["activo"]),
            "inactivos": sum(1 for k in keys
                             if not rec_by_key[k]["activo"]),
            "base": base,
            "lado": resumen_side_ext(
                stats_de_side_ext(scope_real_side[scope])),
        }
    censo_149 = {
        "recuentos": {
            "universo": len(all_keys),
            "por_familia": {fam: len(keys_fam[fam])
                            for fam in FAM_ORDEN},
            "activos": {
                "total": len(active_keys),
                "por_familia": activos_fam},
            "inactivos": {
                "total": len(inactive_keys),
                "por_familia": inactivos_fam,
                "paquetes": sorted(
                    f"{k[0]}:{k[1]}" for k in inactive_keys)},
            "muestra_m1_4": {
                "total": len(sample_keys),
                "por_familia": muestra_fam},
            "cubiertos_71": {
                "total": len(covered_keys),
                "por_familia": cubiertos_fam},
            "nuevos_78": {
                "total": len(new_keys),
                "por_familia": nuevos_fam},
        },
        "resumen_real": resumen_real_scope,
    }

    # decomposicion meccanica real y medias nulas
    null_lam4 = {}
    for scope in SCOPES:
        n_total = 0
        dc_min = None
        viol = 0
        rep_con_lam4 = 0
        rep_con_viol = 0
        for key in scope_keys[scope]:
            pa = pkg_acc[key]
            for rep in range(REPLICAS):
                met = pa["series"][rep]
                diag = pa["diag_por_replica"][rep]
                n4 = met["lam4_n"]
                n_total += n4
                if n4:
                    rep_con_lam4 += 1
                v = diag["lam4_violaciones_dc_lt_3"]
                viol += v
                if v:
                    rep_con_viol += 1
                dm = diag["lam4_dc_min"]
                if dm is not None and (dc_min is None or dm < dc_min):
                    dc_min = dm
        mean_n4 = Fraction(n_total, REPLICAS)
        null_lam4[scope] = {
            "n_lam4_total": n_total,
            "n_lam4_medio_por_replica_exacto": exacta(mean_n4),
            "n_lam4_medio_por_replica": d6(mean_n4),
            "dc_min": dc_min,
            "violaciones_dc_lt_3": viol,
            "replicas_paquete_con_lam4": rep_con_lam4,
            "replicas_paquete_con_violacion": rep_con_viol,
        }

    decomposicion = {
        "categorias_orden": list(CATEGORIAS),
        "firmas_orden": list(FIRMAS),
        "real": {},
        "nulo_medio": {},
    }
    for scope in SCOPES:
        keys = scope_keys[scope]
        recs = [rec_by_key[k] for k in keys]
        diag = _agregar_diag(recs)
        dec = _agregar_decoded_stats(recs)
        side = scope_real_side[scope]
        cats = scope_real_cats[scope]

        def hist_out(h):
            return {str(k): h[k] for k in sorted(h)}

        def polos_out(por_dc):
            return {
                str(dc): _raw_stats(por_dc[dc])
                for dc in sorted(por_dc)}

        hist_total4 = {}
        for k, v in diag["lam4_con_dc_hist"].items():
            hist_total4[k] = hist_total4.get(k, 0) + v
        for k, v in diag["lam4_sin_dc_hist"].items():
            hist_total4[k] = hist_total4.get(k, 0) + v
        por_total = {}
        for fuente in (diag["lam4_por_dc_con"], diag["lam4_por_dc_sin"]):
            for dc, d in fuente.items():
                t = por_total.setdefault(
                    dc, {"F": 0, "R": 0, "B": 0, "N": 0})
                for kk in ("F", "R", "B", "N"):
                    t[kk] += d[kk]

        def min_hist(h):
            ks = [k for k, v in h.items() if v]
            return min(ks) if ks else None

        def viol_hist(h):
            return sum(v for k, v in h.items() if k < 3)

        lam2_table = {
            "paquetes": len(keys),
            "categorias": {
                cat: _raw_stats(cats[cat]) for cat in CATEGORIAS},
            "dc_hist": hist_out(diag["lam2_dc_hist"]),
            "firmas": {f: dec["firmas"][f] for f in FIRMAS},
            "cortes": dec["cortes"],
            "lam2": dec["lam2"],
            "dc_1": dec["dc_1"],
            "dc_ge2": dec["dc_ge2"],
            "cortes_1_1_cadena_simetrica":
                dec["cortes_1_1_cadena_simetrica"],
            "cortes_1_1_2_ciclo": dec["cortes_1_1_2_ciclo"],
            "nodos_1_1": dec["nodos_1_1"],
            "nodos_1_1_cadena_simetrica":
                dec["nodos_1_1_cadena_simetrica"],
            "nodos_1_1_2_ciclo": dec["nodos_1_1_2_ciclo"],
            "identidad_cortes_1_1_2_nodos": (
                dec["cortes_1_1_cadena_simetrica"]
                + dec["cortes_1_1_2_ciclo"]
                == 2 * dec["nodos_1_1"]),
            "identidad_cadena_simetrica_2_nodos": (
                dec["cortes_1_1_cadena_simetrica"]
                == 2 * dec["nodos_1_1_cadena_simetrica"]),
            "identidad_2_ciclo_2_nodos": (
                dec["cortes_1_1_2_ciclo"]
                == 2 * dec["nodos_1_1_2_ciclo"]),
        }
        l4con = {
            "n": side["lam4_con_cadena"]["N"],
            "lado": _raw_stats(side["lam4_con_cadena"]),
            "dc_hist": hist_out(diag["lam4_con_dc_hist"]),
            "dc_min": min_hist(diag["lam4_con_dc_hist"]),
            "violaciones_dc_lt_3":
                viol_hist(diag["lam4_con_dc_hist"]),
            "polos_por_dc": polos_out(diag["lam4_por_dc_con"]),
        }
        l4sin = {
            "n": side["lam4_sin_cadena"]["N"],
            "lado": _raw_stats(side["lam4_sin_cadena"]),
            "dc_hist": hist_out(diag["lam4_sin_dc_hist"]),
            "dc_min": min_hist(diag["lam4_sin_dc_hist"]),
            "violaciones_dc_lt_3":
                viol_hist(diag["lam4_sin_dc_hist"]),
            "polos_por_dc": polos_out(diag["lam4_por_dc_sin"]),
        }
        l4total = {
            "n_lam4": sum(hist_total4.values()),
            "dc_hist": hist_out(hist_total4),
            "dc_min": min_hist(hist_total4),
            "violaciones_dc_lt_3":
                diag["lam4_violaciones_dc_lt_3"],
            "polos_por_dc": polos_out(por_total),
        }
        decomposicion["real"][scope] = {
            "lam2": lam2_table,
            "lambda4_con_cadena": l4con,
            "lambda4_sin_cadena": l4sin,
            "lambda4_total": l4total,
            "sin": {
                "lado": _raw_stats(side["sin"]),
            },
            "long": {
                "lado": _raw_stats(side["long"]),
            },
        }

        # medias nulas del ambito
        cat_means = {}
        for cat in CATEGORIAS:
            sums = {
                k: sum(scope_cats_rep[scope][rep][cat][k]
                       for rep in range(REPLICAS))
                for k in ("F", "R", "B", "N")}
            S_sum = sums["F"] - sums["R"]
            cat_means[cat] = {
                "F_medio_exacto": exacta(
                    Fraction(sums["F"], REPLICAS)),
                "F_medio": d6(Fraction(sums["F"], REPLICAS)),
                "R_medio_exacto": exacta(
                    Fraction(sums["R"], REPLICAS)),
                "R_medio": d6(Fraction(sums["R"], REPLICAS)),
                "B_medio_exacto": exacta(
                    Fraction(sums["B"], REPLICAS)),
                "B_medio": d6(Fraction(sums["B"], REPLICAS)),
                "N_medio_exacto": exacta(
                    Fraction(sums["N"], REPLICAS)),
                "N_medio": d6(Fraction(sums["N"], REPLICAS)),
                "S_medio_exacto": exacta(
                    Fraction(S_sum, REPLICAS)),
                "S_medio": d6(Fraction(S_sum, REPLICAS)),
            }
        est_means = {}
        for s in ("lam4_con_cadena", "lam4_sin_cadena",
                  "sin", "long"):
            sums = {
                k: sum(scope_side_rep[scope][rep][s][k]
                       for rep in range(REPLICAS))
                for k in ("F", "R", "B", "N")}
            S_sum = sums["F"] - sums["R"]
            est_means[s] = {
                "F_medio_exacto": exacta(
                    Fraction(sums["F"], REPLICAS)),
                "F_medio": d6(Fraction(sums["F"], REPLICAS)),
                "R_medio_exacto": exacta(
                    Fraction(sums["R"], REPLICAS)),
                "R_medio": d6(Fraction(sums["R"], REPLICAS)),
                "B_medio_exacto": exacta(
                    Fraction(sums["B"], REPLICAS)),
                "B_medio": d6(Fraction(sums["B"], REPLICAS)),
                "N_medio_exacto": exacta(
                    Fraction(sums["N"], REPLICAS)),
                "N_medio": d6(Fraction(sums["N"], REPLICAS)),
                "S_medio_exacto": exacta(
                    Fraction(S_sum, REPLICAS)),
                "S_medio": d6(Fraction(S_sum, REPLICAS)),
            }
        decomposicion["nulo_medio"][scope] = {
            "lam2": {"categorias": cat_means},
            "estratos": est_means,
            "lambda4": null_lam4[scope],
        }

    # ------------------------------------------------ hipotesis y secundarios
    def resumen_agregado_estrato(keys, estrato):
        ss = _agregar_side_keys_estatico(rec_by_key, keys)
        obs = p_de_side(ss, estrato)
        vals = []
        for rep in range(REPLICAS):
            srep = vacio_side_ext()
            for key in keys:
                sumar_side_ext(
                    srep, pkg_acc[key]["side_por_replica"][rep])
            vals.append(p_de_side(srep, estrato))
        return m11.resumen_frac(obs, vals)

    res_prim = resumen_agregado_estrato(all_keys, "lam2")
    ver_prim = veredicto_nivel(res_prim)
    primario = {
        "id": "H_CENSO_149_POLARIDAD",
        "enunciado": (
            "En el censo completo de 149 paquetes sellados, la polaridad "
            "p_lam2 agregada frente al nulo de grados+lado restringido "
            "a los mismos 149 se contrasta con la regla de nivel."),
        "estadistico": "p_lam2 agregado de los 149 paquetes",
        "ambito": "censo_149",
        "n_paquetes": len(all_keys),
        "resumen": res_prim,
        "veredicto": ver_prim,
    }

    secundarios = {}

    def add_nivel(clave, descripcion, ambito, keys, estrato):
        res = resumen_agregado_estrato(keys, estrato)
        ver = veredicto_nivel(res)
        secundarios[clave] = {
            "tipo": "nivel", "descripcion": descripcion,
            "ambito": ambito, "estrato": estrato,
            "n_paquetes": len(keys),
            "resumen": res, "veredicto": ver,
        }
        return res, ver

    res1, ver1 = add_nivel(
        "1_p_lam2_T3_30",
        "p_lam2 agregado de los 30 paquetes T3 contra su nulo restringido",
        "T3_30", keys_fam["T3"], "lam2")
    res2, ver2 = add_nivel(
        "2_p_lam2_wheels_29",
        "p_lam2 agregado de los 29 paquetes wheels_29 contra su nulo",
        "wheels_29_29", keys_fam["wheels_29"], "lam2")
    res3, ver3 = add_nivel(
        "3_p_lam2_pypi_90",
        "p_lam2 agregado de los 90 paquetes pypi_90 contra su nulo",
        "pypi_90_90", keys_fam["pypi_90"], "lam2")
    res4, ver4 = add_nivel(
        "4_p_lam2_nuevos_78",
        "p_lam2 agregado de los 78 paquetes nuevos contra su nulo",
        "nuevos_78", new_keys, "lam2")
    res5, ver5 = add_nivel(
        "5_p_lam2_activos_110",
        "p_lam2 agregado de los 110 paquetes activos contra su nulo",
        "activos_110", active_keys, "lam2")
    secundarios["5_p_lam2_activos_110"][
        "coincide_con_agregado_149"] = (res5 == res_prim)
    res6, ver6 = add_nivel(
        "6_p_lam2_muestra_71",
        "p_lam2 agregado de los 71 paquetes ya cubiertos contra su nulo",
        "cubiertos_71", covered_keys, "lam2")
    res7, ver7 = add_nivel(
        "7_p_sin_cadena_149",
        "polaridad p_sin agregada del estrato sin cadena en los 149",
        "censo_149", all_keys, "sin")
    res8, ver8 = add_nivel(
        "8_p_long_con_cadena_149",
        "polaridad p_long (lambda>=3 con cadena) agregada en los 149",
        "censo_149", all_keys, "long")
    res9, ver9 = add_nivel(
        "9_p_lam4_con_cadena_149",
        "polaridad de lambda=4 con cadena agregada en los 149",
        "censo_149", all_keys, "lam4_con_cadena")
    res10, ver10 = add_nivel(
        "10_p_lam4_sin_cadena_149",
        "polaridad de lambda=4 sin cadena agregada en los 149",
        "censo_149", all_keys, "lam4_sin_cadena")

    # 11-12: anatomia real por paquete y agregados
    eval_pkg_real = {}
    for key in all_keys:
        rec = rec_by_key[key]
        eval_pkg_real[key] = evaluar_anatomia(
            rec["real_side"], rec["real_cats"])
    eval_agg_real = {
        scope: evaluar_anatomia(
            scope_real_side[scope], scope_real_cats[scope])
        for scope in SCOPES}
    por_cond_pkg = {"a": 0, "b": 0, "c": 0, "d": 0}
    pkg_con_viol = []
    for key in all_keys:
        ev = eval_pkg_real[key]
        for cond in ("a", "b", "c", "d"):
            por_cond_pkg[cond] += ev["violaciones"][cond]
        if any(ev["violaciones"].values()):
            pkg_con_viol.append({
                "familia": key[0], "paquete": key[1],
                "condiciones": ev["condiciones"],
                "violaciones": ev["violaciones"],
                "desbalance_1_1": ev["desbalance_1_1"],
                "B_observado": ev["B_observado"],
            })
    viola_agg = {
        scope: {
            "condiciones": eval_agg_real[scope]["condiciones"],
            "violaciones": eval_agg_real[scope]["violaciones"],
            "B_observado": eval_agg_real[scope]["B_observado"],
            "desbalance_1_1": eval_agg_real[scope]["desbalance_1_1"],
            "desviacion_mecanica":
                eval_agg_real[scope]["desviacion_mecanica"],
        }
        for scope in SCOPES}
    ver11 = ("ANATOMIA_EXACTA"
             if not pkg_con_viol
             and not any(any(v["violaciones"].values())
                         for v in viola_agg.values())
             else "ANATOMIA_CON_EXCEPCIONES")
    secundarios["11_anatomia_lado_lam2_149"] = {
        "tipo": "anatomia_lado_lam2",
        "descripcion": (
            "Condiciones (a) (1,1) F-R=0; (b) dc1_1_mayor R=0; "
            "(c) dc1_mayor_1 F=0; (d) dc1_mayor_mayor N=0 en los 149 "
            "paquetes reales y agregados de familia/censo."),
        "definicion": {
            "a": "(F-R) en dc1_1_1_2ciclo + dc1_1_1_cadena_simetrica = 0",
            "b": "R en dc1_1_mayor = 0",
            "c": "F en dc1_mayor_1 = 0",
            "d": "N en dc1_mayor_mayor = 0",
        },
        "paquetes": {
            "total": len(all_keys),
            "con_violacion": len(pkg_con_viol),
            "por_condicion": por_cond_pkg,
        },
        "paquetes_con_violacion": pkg_con_viol,
        "agregados": viola_agg,
        "B_observado_agregado_censo":
            eval_agg_real["agregado"]["B_observado"],
        "veredicto": ver11,
    }

    pkg_con_dev = []
    max_abs_dev_pkg = 0
    for key in all_keys:
        dev = eval_pkg_real[key]["desviacion_mecanica"]
        if abs(dev) > max_abs_dev_pkg:
            max_abs_dev_pkg = abs(dev)
        if dev != 0:
            pkg_con_dev.append({
                "familia": key[0], "paquete": key[1],
                "desviacion_mecanica": dev,
                "S_lam2": eval_pkg_real[key]["S_lam2"],
                "S_mecanico_esperado":
                    eval_pkg_real[key]["S_mecanico_esperado"],
            })
    agg_dev = {
        scope: {
            "desviacion_mecanica":
                eval_agg_real[scope]["desviacion_mecanica"],
            "S_lam2": eval_agg_real[scope]["S_lam2"],
            "S_mecanico_esperado":
                eval_agg_real[scope]["S_mecanico_esperado"],
        }
        for scope in SCOPES}
    max_abs_dev_agg = max(
        (abs(v["desviacion_mecanica"]) for v in agg_dev.values()),
        default=0)
    ver12 = ("IDENTIDAD_MECANICA_EXACTA"
             if not pkg_con_dev
             and all(v["desviacion_mecanica"] == 0
                     for v in agg_dev.values())
             else "IDENTIDAD_MECANICA_CON_DESVIACION")
    secundarios["12_identidad_mecanica_lam2_149"] = {
        "tipo": "identidad_mecanica",
        "descripcion": (
            "S_mecanico_esperado=(N-B)_dc1_1_mayor - "
            "(N-B)_dc1_mayor_1 + S_dc_ge2; "
            "desviacion=S_lam2-S_mecanico_esperado."),
        "max_abs_desviacion_paquetes": max_abs_dev_pkg,
        "max_abs_desviacion_agregados": max_abs_dev_agg,
        "paquetes_con_desviacion": pkg_con_dev,
        "total_paquetes_con_desviacion": len(pkg_con_dev),
        "agregados": agg_dev,
        "veredicto": ver12,
    }

    # 13: anatomia en las 149 x 64 replicas
    rep_con_viol = 0
    rep_con_dev = 0
    cond_rep = {"a": 0, "b": 0, "c": 0, "d": 0}
    max_abs_dev_rep = 0
    fam_reps = {
        fam: {"replicas": 0, "con_violacion": 0,
              "con_desviacion": 0}
        for fam in FAM_ORDEN}
    for key in all_keys:
        pa = pkg_acc[key]
        f = fam_reps[key[0]]
        for rep in range(REPLICAS):
            ev = evaluar_anatomia(
                pa["side_por_replica"][rep],
                pa["cats_por_replica"][rep])
            f["replicas"] += 1
            any_v = any(ev["violaciones"].values())
            for cond in ("a", "b", "c", "d"):
                cond_rep[cond] += ev["violaciones"][cond]
            if any_v:
                rep_con_viol += 1
                f["con_violacion"] += 1
            dev = ev["desviacion_mecanica"]
            if abs(dev) > max_abs_dev_rep:
                max_abs_dev_rep = abs(dev)
            if dev != 0:
                rep_con_dev += 1
                f["con_desviacion"] += 1
    ver13 = ("ANATOMIA_EN_NULO_EXACTA"
             if rep_con_viol == 0 and rep_con_dev == 0
             else "ANATOMIA_EN_NULO_CON_EXCEPCIONES")
    secundarios["13_anatomia_lado_lam2_nulo_149"] = {
        "tipo": "anatomia_lado_lam2_nulo",
        "descripcion": (
            "Condiciones (a)-(d) y desviacion mecanica en las 149 x 64 "
            "replicas de paquete del nulo de grados+lado."),
        "replicas_paquete": len(all_keys) * REPLICAS,
        "por_condicion_violaciones": cond_rep,
        "replicas_con_violacion": rep_con_viol,
        "replicas_con_desviacion": rep_con_dev,
        "max_abs_desviacion": max_abs_dev_rep,
        "por_familia": fam_reps,
        "veredicto": ver13,
    }

    # 14: cota dc >= 3 en lambda = 4
    real_l4 = {
        scope: {
            "n_lam4":
                decomposicion["real"][scope]["lambda4_total"]["n_lam4"],
            "dc_min":
                decomposicion["real"][scope]["lambda4_total"]["dc_min"],
            "violaciones_dc_lt_3":
                decomposicion["real"][scope]["lambda4_total"][
                    "violaciones_dc_lt_3"],
        }
        for scope in SCOPES}
    viol_l4_real = sum(v["violaciones_dc_lt_3"]
                       for v in real_l4.values())
    viol_l4_nulo = sum(v["violaciones_dc_lt_3"]
                       for v in null_lam4.values())
    ver14 = ("COTA_DC_LAMBDA4_EXACTA"
             if viol_l4_real == 0 and viol_l4_nulo == 0
             else "COTA_DC_LAMBDA4_VIOLADA")
    secundarios["14_anatomia_lambda4_dc_ge3_149"] = {
        "tipo": "cota_estructural_lambda4",
        "descripcion": (
            "Cota estructural dc >= 3 para todo corte lambda=4; real "
            "y 149 x 64 replicas nulas."),
        "real": real_l4,
        "nulo": {scope: dict(null_lam4[scope]) for scope in SCOPES},
        "violaciones_totales_real": viol_l4_real,
        "violaciones_totales_nulo": viol_l4_nulo,
        "veredicto": ver14,
    }

    veredictos = [{"id": "H_CENSO_149_POLARIDAD",
                   "veredicto": ver_prim}]
    for clave, ver in (
            ("1_p_lam2_T3_30", ver1),
            ("2_p_lam2_wheels_29", ver2),
            ("3_p_lam2_pypi_90", ver3),
            ("4_p_lam2_nuevos_78", ver4),
            ("5_p_lam2_activos_110", ver5),
            ("6_p_lam2_muestra_71", ver6),
            ("7_p_sin_cadena_149", ver7),
            ("8_p_long_con_cadena_149", ver8),
            ("9_p_lam4_con_cadena_149", ver9),
            ("10_p_lam4_sin_cadena_149", ver10),
            ("11_anatomia_lado_lam2_149", ver11),
            ("12_identidad_mecanica_lam2_149", ver12),
            ("13_anatomia_lado_lam2_nulo_149", ver13),
            ("14_anatomia_lambda4_dc_ge3_149", ver14)):
        veredictos.append({"id": clave, "veredicto": ver})

    salida = {
        "experimento": (
            "censo de 149 paquetes con nulo de grados+lado, anatomia "
            "mecanicista de lado en lambda=2 y enlace con lambda=4 / "
            "sin cadena"),
        "definicion": (
            "Nulo Maslov-Sneppen identico a M1.4/M1.11/M1.12 (R=64, "
            "semilla 20261228, ENTREMEZCLA=10 swaps aceptados por arco, "
            "lotes aceptados solo si el digrafo sigue fuertemente conexo) "
            "sobre los 149 paquetes sellados; medida extendida con lado "
            "de M1.11, dc, firma (in,out) del nodo perdido y subtipo "
            "(1,1) 2_ciclo/cadena_simetrica. p=(F-R)/N por estrato; "
            "umbral 1/65 para R=64."),
        "semilla_maestra": MASTER,
        "replicas": REPLICAS,
        "entremezcla_swaps_por_arco": ENTREMEZCLA,
        "derivacion_semilla": (
            "SHA-256 de '20261228|familia|paquete|replica'; primeros 8 "
            "bytes como entero big-endian -> splitmix64 (nulo_grados.py)"),
        "p_valores": (
            "nulo: p_ge=(1+#{replicas definidas con x_r >= x_obs})/"
            "(R_eff+1) y p_le analogo; propios y agregados con Fraction "
            "exacta; umbral 1/65 para R=64"),
        "compuerta": Abs(2).etiqueta(),
        "fuentes": {f: {k: (_rel(v) if isinstance(v, Path) else v)
                        for k, v in d.items()}
                    for f, d in familias().items()},
        "preregistro": {"ruta": _rel(PREREG), "sha256": sha_prereg},
        "sha256_script": sha_script,
        "validaciones": {
            "integridad_y_autotests": {
                "sha256_nulo_grados_py": sha_ng,
                "sha256_hipotesis_m1_11_py": sha_m11,
                "sha256_hipotesis_m1_12_py": sha_m12,
                "sha256_preregistro_m1_13_md": sha_prereg,
                "sha256_hipotesis_m1_13_py": sha_script,
                "autotest_base": at_base,
                "autotest_lado": at_lado,
                "autotest_ext": at_ext,
                "fallos": len(fallos_integridad),
            },
            "validacion_real_149": {
                "paquetes": len(all_keys),
                "por_familia": {fam: len(keys_fam[fam])
                                for fam in FAM_ORDEN},
                "activos": {"total": len(active_keys),
                            "por_familia": activos_fam},
                "inactivos": {"total": len(inactive_keys),
                              "por_familia": inactivos_fam,
                              "estado": "n=1,m=0"},
                "muestra_m1_4": {
                    "paquetes": len(sample_keys),
                    "cortes_por_familia": {
                        fam: sum(rec_by_key[k]["real_met"]["cortes"]
                                 for k in sample_keys
                                 if k[0] == fam)
                        for fam in FAM_ORDEN},
                    "cortes_total": sum(
                        rec_by_key[k]["real_met"]["cortes"]
                        for k in sample_keys)},
                "cubiertos_71": {
                    "paquetes": len(covered_keys),
                    "cortes_total": sum(
                        rec_by_key[k]["real_met"]["cortes"]
                        for k in covered_keys)},
                "nuevos_78": {
                    "paquetes": len(new_keys),
                    "cortes_total": sum(
                        rec_by_key[k]["real_met"]["cortes"]
                        for k in new_keys)},
                "cortes_total": sum(
                    rec_by_key[k]["real_met"]["cortes"]
                    for k in all_keys),
                "multiconjunto_lam_cadena_lado_dc_firma_subtipo":
                    "exacto",
                "residuo_lam2_dc": "reproducido por familia",
                "referencias_M1_4_M1_10_M1_11": "reproducidas",
                "fallos": len(fallos_real_tot),
            },
            "reproduccion_nulo_M1_4_M1_11": {
                "paquetes_muestra": len(sample_keys),
                "replicas_por_paquete": REPLICAS,
                "por_paquete_y_ambito": "campos sellados comparados",
                "side_por_replica_M1_11": "exacto",
                "fallos": len(fallos_m14_m11),
            },
            "reproduccion_nulo_M1_10_14": {
                "paquetes": len(extra_keys),
                "replicas_por_paquete": REPLICAS,
                "series_y_totales": "exactos",
                "fallos": len(val["fallos_m10"]),
            },
            "reproduccion_M1_12_71": {
                "paquetes": len(covered_keys),
                "campos_por_paquete": (
                    "p_lam2_real, p_lam2_nulo_medio, 64 nulas, clase"),
                "contraste_5": "resumen exacto",
                "fallos": len(val["fallos_m12"]),
            },
            "consistencia_censo_y_descomposicion": {
                "replicas": REPLICAS,
                "paquetes_por_replica": len(all_keys),
                "activos": len(active_keys),
                "inactivos": len(inactive_keys),
                "fallos": len(val["fallos_cons"]),
            },
        },
        "censo_149": censo_149,
        "por_paquete": por_paquete,
        "resumen_extremos": resumen_extremos_out,
        "decomposicion_mecanica": decomposicion,
        "H_CENSO_149_POLARIDAD": primario,
        "secundarios": secundarios,
        "veredictos": veredictos,
    }
    SALIDA.write_text(
        json.dumps(salida, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print("veredicto primario:", ver_prim, flush=True)
    for v in veredictos[1:]:
        print(f"  {v['id']}: {v['veredicto']}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
