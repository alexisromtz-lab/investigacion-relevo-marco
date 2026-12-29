#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M1.11: polaridad de lado del bloque dominante y su reversión por escala.

Ejecuta el prerregistro congelado en PREREGISTRO_M1_11.md sobre la muestra
estratificada M1.4 (57 paquetes, 64 réplicas de nulo de grados). Extiende el
camino rápido de `nulo_grados.py` para registrar `lado` (forward_only,
return_only, both) de cada puente fuerte, reproduce exacto el nulo M1.4 y
contrasta la polaridad de los cortes lambda=2, lambda>=3 con cadena y sin
cadena en wheels_29, T3, pypi_90 y agregado.

Sólo int/Fraction; cero float, cero red, cero reloj. Salida determinista.
"""
import hashlib
import json
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import nulo_grados as ng  # noqa: E402
from marco import (Abs, _rel, aristas_de, cargar_familia,  # noqa: E402
                   cortes_de_paquete, familias)

PREREG = AQUI / "PREREGISTRO_M1_11.md"
NULO_JSON = AQUI / "nulo_grados.json"
SALIDA = AQUI / "hipotesis_m1_11.json"

FAM_ORDEN = ["T3", "wheels_29", "pypi_90"]
SCOPES = FAM_ORDEN + ["agregado"]
ESTRATOS = ("all", "lam2", "long", "sin")
CAMPOS_BASE = ("cortes", "sin_cadena", "lam4_sin_cadena",
               "lam4_con_cadena", "lam2")
MASTER = ng.MASTER
REPLICAS = ng.REPLICAS
ENTREMEZCLA = ng.ENTREMEZCLA
UNO_65 = Fraction(1, 65)


# ---------------------------------------------------------------- aritmetica
def d6(x):
    """Trunca a 6 decimales hacia cero (sin redondear, sin float)."""
    signo = "-" if x < 0 else ""
    q, _ = divmod(abs(x.numerator) * 10 ** 6, x.denominator)
    return f"{signo}{q // 10 ** 6}.{q % 10 ** 6:06d}"


def exacta(x):
    return f"{x.numerator}/{x.denominator}"


def cargar_json(p):
    return json.loads(p.read_text(encoding="utf-8"))


def sha256_archivo(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _frac_opt(val):
    return None if val is None else Fraction(val)


# ------------------------------------------- medida rapida extendida con lado
def medir_puentes_lado(n, adj, edges, puentes, names, ext):
    """(lam, cadena, lado) por puente fuerte, con M y desempate sellados.

    `names[i]` es el nombre del vértice i; `ext` es `(tamano, nombre)` del
    candidato externo `max_out` original, o None. El lado reproduce
    `marco.desglose` con compuerta Abs(2): forward_only si u está en M,
    return_only si v está en M, both en cualquier otro caso.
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
        else:
            cu = comp[u]
            cv = comp[v]
            if cu == best_c:
                lado = "forward_only"
            elif cv == best_c:
                lado = "return_only"
            else:
                lado = "both"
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
        res.append((nc, cadena, lado))
    return res


def medir_aristas_lado(n, edges, names, ext):
    adj = [[] for _ in range(n)]
    radj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        radj[b].append(a)
    for a in range(n):
        adj[a].sort()
        radj[a].sort()
    br = ng.puentes_fuertes(n, adj, radj)
    return medir_puentes_lado(n, adj, edges, br, names, ext), br


def metricas_lado(lista):
    """Contadores base M1.4 y contadores de lado por estrato."""
    met = {
        "cortes": len(lista),
        "sin_cadena": sum(1 for _l, c, _s in lista if not c),
        "lam4_sin_cadena": sum(
            1 for l, c, _s in lista if l == 4 and not c),
        "lam4_con_cadena": sum(
            1 for l, c, _s in lista if l == 4 and c),
        "lam2": sum(1 for l, _c, _s in lista if l == 2),
        "sin_lam_lt4": sum(
            1 for l, c, _s in lista if not c and l < 4),
    }
    side = {s: {"F": 0, "R": 0, "B": 0, "N": 0} for s in ESTRATOS}
    for l, c, lado in lista:
        strs = ["all"]
        if l == 2 and c:
            strs.append("lam2")
        if l >= 3 and c:
            strs.append("long")
        if not c:
            strs.append("sin")
        for s in strs:
            d = side[s]
            d["N"] += 1
            if lado == "forward_only":
                d["F"] += 1
            elif lado == "return_only":
                d["R"] += 1
            else:
                d["B"] += 1
    return met, side


def sumar_side(destino, fuente):
    for s in ESTRATOS:
        d = destino[s]
        f = fuente[s]
        for k in ("F", "R", "B", "N"):
            d[k] += f[k]


def vacio_side():
    return {s: {"F": 0, "R": 0, "B": 0, "N": 0} for s in ESTRATOS}


# ------------------------------------------------------- autotest del lado
def _fuerte_bruto(n, edges):
    adj = [[] for _ in range(n)]
    radj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        radj[b].append(a)
    for adjx in (adj, radj):
        vis = bytearray(n)
        vis[0] = 1
        pila = [0]
        c = 1
        while pila:
            x = pila.pop()
            for y in adjx[x]:
                if not vis[y]:
                    vis[y] = 1
                    c += 1
                    pila.append(y)
        if c != n:
            return False
    return True


def _referencia_lado(n, edges, names, ext):
    """Fuerza bruta por corte para n pequeño."""
    salida = []
    for k, (u, v) in enumerate(edges):
        resto = edges[:k] + edges[k + 1:]
        if _fuerte_bruto(n, resto):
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
        elif comp[u] == best_c:
            lado = "forward_only"
        elif comp[v] == best_c:
            lado = "return_only"
        else:
            lado = "both"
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
        salida.append((nc, cadena, lado))
    return salida


def _grafo_aleatorio_fuerte(rng, n):
    edges = {(i, (i + 1) % n) for i in range(n)}
    for i in range(n):
        for j in range(n):
            if i != j and (i, j) not in edges and rng.below(4) == 0:
                edges.add((i, j))
    return tuple(sorted(edges))


def autotest_lado():
    rng = ng.RNG(20261229)
    casos = 0
    cortes = 0
    fallos = 0
    vistos = Counter()
    for n in range(2, 8):
        for _rep in range(4):
            edges = _grafo_aleatorio_fuerte(rng, n)
            names = tuple(f"v{i:02d}" for i in range(n))
            for ext in (None, (2, "a"), (n, "z")):
                casos += 1
                adj = [[] for _ in range(n)]
                radj = [[] for _ in range(n)]
                for a, b in edges:
                    adj[a].append(b)
                    radj[b].append(a)
                for a in range(n):
                    adj[a].sort()
                    radj[a].sort()
                br = ng.puentes_fuertes(n, adj, radj)
                rapidos = medir_puentes_lado(
                    n, adj, edges, br, names, ext)
                lentos = _referencia_lado(n, edges, names, ext)
                cortes += len(lentos)
                if sorted(rapidos) != sorted(lentos):
                    fallos += 1
                for _l, _c, lado in lentos:
                    vistos[lado] += 1
    return {"casos": casos, "cortes": cortes, "fallos": fallos,
            "lados_vistos": {k: vistos.get(k, 0) for k in
                             ("forward_only", "return_only", "both")}}


# ---------------------------------------------------------- carga de reales
def construir_registros(nulo_json):
    registros = []
    fallos = []
    resumen_real = {fam: {"paquetes": 0, "base": {k: 0 for k in CAMPOS_BASE},
                          "side": vacio_side()}
                    for fam in FAM_ORDEN}
    metricas_sellado = Counter()
    metricas_rapido = Counter()
    for fam in FAM_ORDEN:
        bruto, _, _ = cargar_familia(fam)
        for pinfo in nulo_json["muestra"][fam]["paquetes"]:
            pkg = pinfo["paquete"]
            est = pinfo["estrato"]
            p = bruto["paquetes"][pkg]
            filas, g, aL = cortes_de_paquete(
                p["nodos"], aristas_de(p), Abs(2))
            ln = sorted(g["ln"])
            idx = {v: i for i, v in enumerate(ln)}
            n = len(ln)
            names = tuple(p["nodos"][v] for v in ln)
            edges = tuple(sorted(
                (idx[u], idx[v])
                for u in ln for v, _ in aL.get(u, ())))
            if n != pinfo["n"] or len(edges) != pinfo["m"]:
                fallos.append(f"{fam}:{pkg}: n/m inesperado")
            if len(edges) != len(set(edges)) or any(a == b for a, b in edges):
                fallos.append(f"{fam}:{pkg}: grafo no simple")
            mo = g["max_out"]
            ext = ((g["tam"][mo], g["nombre"][mo])
                   if mo is not None else None)
            lista, _br = medir_aristas_lado(n, edges, names, ext)
            c_sellado = Counter(
                (f["lam"], f["cadena"], f["lado"]) for f in filas)
            c_rapido = Counter(lista)
            metricas_sellado[(fam, pkg)] = c_sellado
            metricas_rapido[(fam, pkg)] = c_rapido
            if c_sellado != c_rapido:
                fallos.append(
                    f"{fam}:{pkg}: multiconjunto (lam,cadena,lado) difiere")
            met, side = metricas_lado(lista)
            for campo, clave in (
                    ("cortes", "cortes_reales"),
                    ("sin_cadena", "sin_cadena_reales"),
                    ("lam4_sin_cadena", "lam4_sin_cadena_reales"),
                    ("lam4_con_cadena", "lam4_con_cadena_reales"),
                    ("lam2", "lam2_reales")):
                if met[campo] != pinfo[clave]:
                    fallos.append(
                        f"{fam}:{pkg}: {campo} real {met[campo]} != "
                        f"sellado {pinfo[clave]}")
            registros.append({
                "familia": fam, "paquete": pkg, "estrato": est,
                "n": n, "m": len(edges), "edges": edges,
                "names": names, "ext": ext,
                "real_met": met, "real_side": side,
            })
            rr = resumen_real[fam]
            rr["paquetes"] += 1
            for k in CAMPOS_BASE:
                rr["base"][k] += met[k]
            sumar_side(rr["side"], side)
    return registros, resumen_real, fallos, metricas_sellado, metricas_rapido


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
    edges, acc, att, rs, br = ng.rewire(n, edges0, rng, objetivo, batch)
    lista, _br = medir_aristas_lado(
        n, edges, rec["names"], rec["ext"])
    met, side = metricas_lado(lista)
    return (idx, rep, acc, att, rs, br, met, side)


def correr_nulo(registros):
    tareas = [(idx, rep) for idx in range(len(registros))
              for rep in range(REPLICAS)]
    max_workers = min(8, os.cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=max_workers,
                             initializer=_init_worker,
                             initargs=(registros,)) as pool:
        return list(pool.map(_tarea, tareas, chunksize=1))


# ------------------------------------------------------------- resumenes
def resumen_frac(obs, vals):
    defin = [v for v in vals if v is not None]
    r_eff = len(defin)
    if obs is None or r_eff == 0:
        return {"no_definida": True, "R_eff": r_eff,
                "R_excluidas": len(vals) - r_eff}
    orden = sorted(defin)
    media = sum(defin, Fraction(0)) / r_eff
    ge = sum(1 for v in defin if v >= obs)
    le = sum(1 for v in defin if v <= obs)
    p_ge = Fraction(1 + ge, r_eff + 1)
    p_le = Fraction(1 + le, r_eff + 1)
    return {
        "R_eff": r_eff,
        "R_excluidas": len(vals) - r_eff,
        "real_exacta": exacta(obs), "real": d6(obs),
        "nulo_media_exacta": exacta(media), "nulo_media": d6(media),
        "nulo_mediana_inferior_exacta": exacta(orden[(r_eff - 1) // 2]),
        "nulo_mediana_inferior": d6(orden[(r_eff - 1) // 2]),
        "nulo_min_exacto": exacta(orden[0]), "nulo_min": d6(orden[0]),
        "nulo_max_exacto": exacta(orden[-1]), "nulo_max": d6(orden[-1]),
        "p_ge_exacta": exacta(p_ge), "p_ge": d6(p_ge),
        "p_le_exacta": exacta(p_le), "p_le": d6(p_le),
    }


def stats_de_side(side):
    out = {}
    for s in ESTRATOS:
        N = side[s]["N"]
        S = side[s]["F"] - side[s]["R"]
        out[s] = {"F": side[s]["F"], "R": side[s]["R"],
                  "B": side[s]["B"], "N": N, "S": S,
                  "p": Fraction(S, N) if N else None}
    return out


def resumen_side(st):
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


def _d6_or_none(x):
    return d6(x) if x is not None else None


def _exacta_or_none(x):
    return exacta(x) if x is not None else None


# ----------------------------------------------- validacion reproduccion M1.4
def _resumir_metrica_nulo(obs, vals, r, corpus_ref, nombre, num, den):
    """Copia exacta de nulo_grados.resumir_ambito.campo_metrica."""
    if obs is None or any(v is None for v in vals):
        return {"no_definida": True}
    orden = sorted(vals)
    media = sum(vals, Fraction(0)) / r
    ge = sum(1 for v in vals if v >= obs)
    le = sum(1 for v in vals if v <= obs)
    p_ge = Fraction(1 + ge, r + 1)
    p_le = Fraction(1 + le, r + 1)
    res = {
        "real_muestra": d6(obs), "real_muestra_exacta": exacta(obs),
        "nulo_media": d6(media), "nulo_min": d6(orden[0]),
        "nulo_max": d6(orden[-1]),
        "nulo_mediana_inferior": d6(orden[(r - 1) // 2]),
        "p_ge": d6(p_ge), "p_ge_exacta": exacta(p_ge),
        "p_le": d6(p_le), "p_le_exacta": exacta(p_le),
    }
    ref = corpus_ref.get(nombre) if corpus_ref else None
    if ref is not None:
        vc = ref["exacta_fraction"]
        ge_c = sum(1 for v in vals if v >= vc)
        le_c = sum(1 for v in vals if v <= vc)
        res["corpus_completo"] = ref["valor"]
        res["corpus_completo_exacta"] = exacta(vc)
        res["p_ge_corpus"] = d6(Fraction(1 + ge_c, r + 1))
        res["p_ge_corpus_exacta"] = exacta(Fraction(1 + ge_c, r + 1))
        res["p_le_corpus"] = d6(Fraction(1 + le_c, r + 1))
        res["p_le_corpus_exacta"] = exacta(Fraction(1 + le_c, r + 1))
        if ref.get("num") is not None and ref.get("den"):
            p_corpus = (Fraction(ref["num"], ref["den"])
                        if ref["den"] else None)
        else:
            p_corpus = None
        if p_corpus is not None:
            res["real_muestra_vs_corpus"] = (
                "mayor" if obs > p_corpus else
                "menor" if obs < p_corpus else "igual")
    return res


def _real_dict(base_sums, n_paquetes):
    cortes = base_sums["cortes"]
    sin = base_sums["sin_cadena"]
    l4s = base_sums["lam4_sin_cadena"]
    l4c = base_sums["lam4_con_cadena"]
    l2 = base_sums["lam2"]
    return {
        "paquetes": n_paquetes,
        "cortes": cortes, "sin_cadena": sin,
        "lam4_sin_cadena": l4s, "lam4_con_cadena": l4c, "lam2": l2,
        "tasa_sin_cadena": d6(Fraction(sin, cortes)) if cortes else None,
        "enriquecimiento_lam4_sin_cadena":
            d6(Fraction(l4s, sin)) if sin else None,
        "tasa_lam4_sin_cadena":
            d6(Fraction(l4s, cortes)) if cortes else None,
        "tasa_lam4_con_cadena":
            d6(Fraction(l4c, cortes)) if cortes else None,
        "tasa_lam2": d6(Fraction(l2, cortes)) if cortes else None,
    }


def _comparar_dict(esperado, obtenido, prefijo, fallos):
    for k, v in esperado.items():
        if k not in obtenido:
            fallos.append(f"{prefijo}.{k}: falta en medido")
        elif obtenido[k] != v:
            fallos.append(f"{prefijo}.{k}: sellado={v!r} medido={obtenido[k]!r}")


# ------------------------------------------------------------- verificaciones
def validar_todo(resultados, registros, resumen_real, nulo_json):
    fallos_pkg = []
    fallos_nulo = []
    fallos_cons = []
    R = REPLICAS
    # series por replica y familia
    por_fam_rep = {
        fam: [{"base": {k: 0 for k in CAMPOS_BASE + ("sin_lam_lt4",)},
               "side": vacio_side()} for _ in range(R)]
        for fam in FAM_ORDEN
    }
    pkg_acc = {}
    for rec in registros:
        pkg_acc[(rec["familia"], rec["paquete"])] = {
            "base": {k: 0 for k in CAMPOS_BASE + ("sin_lam_lt4",)},
            "side": vacio_side(),
            "aceptados": 0, "intentos": 0, "rechazados": 0,
            "rollbacks": 0,
        }
    vistos = set()
    for fila in resultados:
        idx, rep, acc, att, rs, br, met, side = fila
        rec = registros[idx]
        fam = rec["familia"]
        pkg = rec["paquete"]
        if (idx, rep) in vistos:
            fallos_cons.append(f"tarea duplicada {idx}:{rep}")
        vistos.add((idx, rep))
        cb = por_fam_rep[fam][rep]["base"]
        cs = por_fam_rep[fam][rep]["side"]
        pb = pkg_acc[(fam, pkg)]["base"]
        ps = pkg_acc[(fam, pkg)]["side"]
        pa = pkg_acc[(fam, pkg)]
        for k in CAMPOS_BASE + ("sin_lam_lt4",):
            cb[k] += met[k]
            pb[k] += met[k]
        sumar_side(cs, side)
        sumar_side(ps, side)
        pa["aceptados"] += acc
        pa["intentos"] += att
        pa["rechazados"] += rs
        pa["rollbacks"] += br
    if len(vistos) != len(registros) * R:
        fallos_cons.append(
            f"replicas incompletas: {len(vistos)} != {len(registros) * R}")
    # validacion por paquete contra muestra M1.4
    for fam in FAM_ORDEN:
        infos = {p["paquete"]: p
                 for p in nulo_json["muestra"][fam]["paquetes"]}
        for rec in registros:
            if rec["familia"] != fam:
                continue
            pkg = rec["paquete"]
            info = infos[pkg]
            pa = pkg_acc[(fam, pkg)]
            esperado = {
                "n": rec["n"], "m": rec["m"], "estrato": rec["estrato"],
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
                "cortes_nulo_medio":
                    d6(Fraction(pa["base"]["cortes"], R)),
                "sin_cadena_nulo_medio":
                    d6(Fraction(pa["base"]["sin_cadena"], R)),
                "lam4_sin_cadena_nulo_medio":
                    d6(Fraction(pa["base"]["lam4_sin_cadena"], R)),
            }
            for k, v in esperado.items():
                if info.get(k) != v:
                    fallos_pkg.append(
                        f"{fam}:{pkg}.{k}: sellado={info.get(k)!r} "
                        f"medido={v!r}")

    # series agregadas
    def serie_scope(scope, campo_base):
        if scope == "agregado":
            return [sum(por_fam_rep[fam][rep]["base"][campo_base]
                        for fam in FAM_ORDEN) for rep in range(R)]
        return [por_fam_rep[scope][rep]["base"][campo_base]
                for rep in range(R)]

    def side_scope(scope, rep):
        if scope == "agregado":
            out = vacio_side()
            for fam in FAM_ORDEN:
                sumar_side(out, por_fam_rep[fam][rep]["side"])
            return out
        return por_fam_rep[scope][rep]["side"]

    def base_real_scope(scope):
        if scope == "agregado":
            out = {k: 0 for k in CAMPOS_BASE}
            for fam in FAM_ORDEN:
                for k in CAMPOS_BASE:
                    out[k] += resumen_real[fam]["base"][k]
            return out
        return dict(resumen_real[scope]["base"])

    ref_corpus, fallos_corpus = ng.corpus_referencia()
    if fallos_corpus:
        fallos_nulo.extend(fallos_corpus)
    reales_scope = {}
    for scope in SCOPES:
        base_sums = base_real_scope(scope)
        n_paq = (sum(resumen_real[fam]["paquetes"] for fam in FAM_ORDEN)
                 if scope == "agregado" else resumen_real[scope]["paquetes"])
        obtained_real = _real_dict(base_sums, n_paq)
        reales_scope[scope] = obtained_real
        esperado_real = nulo_json["ambitos"][scope]["real_muestra"]
        _comparar_dict(esperado_real, obtained_real,
                       f"{scope}.real_muestra", fallos_nulo)
        nulo_ref = nulo_json["ambitos"][scope]["nulo"]
        for campo in CAMPOS_BASE:
            vals = serie_scope(scope, campo)
            est = nulo_ref["estadisticas"][campo]
            got = {
                "min": min(vals), "max": max(vals), "suma": sum(vals),
                "media": d6(Fraction(sum(vals), R)),
                "mediana_inferior": sorted(vals)[(R - 1) // 2],
                "real_muestra": base_sums[campo],
            }
            for k, v in got.items():
                if est.get(k) != v:
                    fallos_nulo.append(
                        f"{scope}.nulo.estadisticas.{campo}.{k}: "
                        f"sellado={est.get(k)!r} medido={v!r}")
        sin_lt4 = sum(serie_scope(scope, "sin_lam_lt4"))
        if nulo_ref.get("sin_lam_menor_4") != sin_lt4:
            fallos_nulo.append(
                f"{scope}.sin_lam_menor_4: sellado="
                f"{nulo_ref.get('sin_lam_menor_4')!r} medido={sin_lt4!r}")
        metricas_def = (
            ("tasa_sin_cadena", "sin_cadena", "cortes"),
            ("enriquecimiento_lam4_sin_cadena",
             "lam4_sin_cadena", "sin_cadena"),
            ("tasa_lam4_sin_cadena", "lam4_sin_cadena", "cortes"),
            ("tasa_lam4_con_cadena", "lam4_con_cadena", "cortes"),
            ("tasa_lam2", "lam2", "cortes"),
        )
        for nombre, num, den in metricas_def:
            obs = (Fraction(base_sums[num], base_sums[den])
                   if base_sums[den] else None)
            vals = []
            for rep in range(R):
                cb = {k: (sum(por_fam_rep[fam][rep]["base"][k]
                              for fam in FAM_ORDEN)
                          if scope == "agregado"
                          else por_fam_rep[scope][rep]["base"][k])
                      for k in CAMPOS_BASE}
                vals.append(Fraction(cb[num], cb[den]) if cb[den] else None)
            got_m = _resumir_metrica_nulo(
                obs, vals, R, ref_corpus[scope], nombre, num, den)
            esp_m = nulo_ref["metricas"].get(nombre)
            if esp_m != got_m:
                fallos_nulo.append(
                    f"{scope}.nulo.metricas.{nombre} difiere")

    # consistencia de lado en real y nulo
    def check_side(etiqueta, met, side):
        for s in ESTRATOS:
            d = side[s]
            if d["F"] + d["R"] + d["B"] != d["N"]:
                fallos_cons.append(
                    f"{etiqueta}.{s}: F+R+B != N")
        if side["all"]["N"] != met["cortes"]:
            fallos_cons.append(f"{etiqueta}: N_all != cortes")
        if (side["lam2"]["N"] + side["long"]["N"] + side["sin"]["N"]
                != side["all"]["N"]):
            fallos_cons.append(f"{etiqueta}: particion de estratos rota")
        if side["lam2"]["N"] != met["lam2"]:
            fallos_cons.append(f"{etiqueta}: N_lam2 != lam2")
        if side["sin"]["N"] != met["sin_cadena"]:
            fallos_cons.append(f"{etiqueta}: N_sin != sin_cadena")
        if met["sin_lam_lt4"] != 0:
            fallos_cons.append(f"{etiqueta}: sin_lam_lt4 != 0")

    for rec in registros:
        check_side(f"real:{rec['familia']}:{rec['paquete']}",
                   rec["real_met"], rec["real_side"])
    for fam in FAM_ORDEN:
        for rep in range(R):
            met = {k: por_fam_rep[fam][rep]["base"][k]
                   for k in CAMPOS_BASE + ("sin_lam_lt4",)}
            check_side(f"nulo:{fam}:r{rep}", met,
                       por_fam_rep[fam][rep]["side"])
    for rep in range(R):
        agg_met = {k: sum(por_fam_rep[fam][rep]["base"][k]
                          for fam in FAM_ORDEN)
                   for k in CAMPOS_BASE + ("sin_lam_lt4",)}
        check_side(f"nulo:agregado:r{rep}", agg_met, side_scope("agregado", rep))

    return (por_fam_rep, pkg_acc, side_scope, reales_scope,
            fallos_pkg, fallos_nulo, fallos_cons)


# ------------------------------------------------------------- veredictos
def es_uno65(res, campo):
    if res.get("no_definida"):
        return False
    return Fraction(res.get(campo)) == UNO_65


def veredicto_nivel(res):
    if es_uno65(res, "p_le_exacta"):
        return "POLARIDAD_MAS_RETURN_QUE_GRADOS"
    if es_uno65(res, "p_ge_exacta"):
        return "POLARIDAD_MAS_FORWARD_QUE_GRADOS"
    return "COMPATIBLE_CON_GRADOS"


def veredicto_contraste(res):
    if es_uno65(res, "p_ge_exacta"):
        return "CONTRASTE_MAYOR_QUE_GRADOS"
    if es_uno65(res, "p_le_exacta"):
        return "CONTRASTE_MENOR_QUE_GRADOS"
    return "COMPATIBLE_CON_GRADOS"


def main():
    nulo_json = cargar_json(NULO_JSON)
    fallos_abort = []

    # 1) integridad y autotest base
    if sha256_archivo(AQUI / "nulo_grados.py") != nulo_json.get("sha256_script"):
        fallos_abort.append(
            "sha256(nulo_grados.py) != nulo_grados.json.sha256_script")
    at_base = ng.autotest_rapido()
    if at_base.get("fallos") != 0 or at_base.get("casos") != 120:
        fallos_abort.append(f"autotest_rapido inesperado: {at_base}")
    at_lado = autotest_lado()
    if at_lado["fallos"] != 0:
        fallos_abort.append(f"autotest_lado fallos={at_lado['fallos']}")
    print(f"autotest base: {at_base['casos']} casos, fallos {at_base['fallos']}",
          flush=True)
    print(f"autotest lado: {at_lado['casos']} casos, "
          f"{at_lado['cortes']} cortes, fallos {at_lado['fallos']}", flush=True)
    if fallos_abort:
        for f in fallos_abort:
            print(f"  ABORTA: {f}", flush=True)
        return 1

    # 2) reales contra sellado y M1.4
    registros, resumen_real, fallos_real, _cs, _cr = construir_registros(
        nulo_json)
    print(f"validacion real: {len(registros)} paquetes, "
          f"{sum(r['real_met']['cortes'] for r in registros)} cortes, "
          f"fallos {len(fallos_real)}", flush=True)
    if fallos_real:
        for f in fallos_real[:20]:
            print(f"  fallo real: {f}", flush=True)
        return 1

    # 3) nulo extendido
    resultados = correr_nulo(registros)
    (por_fam_rep, pkg_acc, side_scope, reales_scope,
     fallos_pkg, fallos_nulo, fallos_cons) = validar_todo(
        resultados, registros, resumen_real, nulo_json)
    print(f"reproduccion M1.4: fallos {len(fallos_pkg) + len(fallos_nulo)}, "
          f"consistencia lado: fallos {len(fallos_cons)}", flush=True)
    if fallos_pkg or fallos_nulo or fallos_cons:
        for f in (fallos_pkg + fallos_nulo + fallos_cons)[:30]:
            print(f"  fallo: {f}", flush=True)
        return 1

    # 4) construir real por ambito y series de lado por replica
    side_real_scope = {}
    for scope in SCOPES:
        if scope == "agregado":
            ss = vacio_side()
            for fam in FAM_ORDEN:
                sumar_side(ss, resumen_real[fam]["side"])
            side_real_scope[scope] = ss
        else:
            side_real_scope[scope] = resumen_real[scope]["side"]

    side_series = {}
    for scope in SCOPES:
        side_series[scope] = [side_scope(scope, rep)
                              for rep in range(REPLICAS)]

    def vals_estad(scope, nombre):
        if nombre.startswith("p_"):
            estr = nombre[2:]
            out = []
            for rep in range(REPLICAS):
                d = side_series[scope][rep][estr]
                out.append(Fraction(d["F"] - d["R"], d["N"])
                           if d["N"] else None)
            return out
        if nombre == "D_sin":
            out = []
            for rep in range(REPLICAS):
                a = side_series[scope][rep]["sin"]
                b = side_series[scope][rep]["lam2"]
                if a["N"] and b["N"]:
                    out.append(
                        Fraction(a["F"] - a["R"], a["N"])
                        - Fraction(b["F"] - b["R"], b["N"]))
                else:
                    out.append(None)
            return out
        if nombre == "D_long":
            out = []
            for rep in range(REPLICAS):
                a = side_series[scope][rep]["long"]
                b = side_series[scope][rep]["lam2"]
                if a["N"] and b["N"]:
                    out.append(
                        Fraction(a["F"] - a["R"], a["N"])
                        - Fraction(b["F"] - b["R"], b["N"]))
                else:
                    out.append(None)
            return out
        raise AssertionError(nombre)

    def obs_estad(scope, nombre):
        st = stats_de_side(side_real_scope[scope])
        if nombre.startswith("p_"):
            return st[nombre[2:]]["p"]
        if nombre == "D_sin":
            pa, pb = st["sin"]["p"], st["lam2"]["p"]
            return (pa - pb) if (pa is not None and pb is not None) else None
        if nombre == "D_long":
            pa, pb = st["long"]["p"], st["lam2"]["p"]
            return (pa - pb) if (pa is not None and pb is not None) else None
        raise AssertionError(nombre)

    nulo_out = {}
    for scope in SCOPES:
        est_stats = {}
        for nombre in ("p_all", "p_lam2", "p_long", "p_sin",
                       "D_sin", "D_long"):
            est_stats[nombre] = resumen_frac(
                obs_estad(scope, nombre), vals_estad(scope, nombre))
        nulo_out[scope] = {
            "replicas": REPLICAS,
            "real_lado": resumen_side(
                stats_de_side(side_real_scope[scope])),
            "side_por_replica": [
                {s: dict(side_series[scope][rep][s]) for s in ESTRATOS}
                for rep in range(REPLICAS)
            ],
            "estadisticos": est_stats,
        }

    # diagnostico por paquete
    diag = []
    for rec in sorted(registros,
                      key=lambda r: (FAM_ORDEN.index(r["familia"]),
                                     r["paquete"])):
        fam = rec["familia"]
        pkg = rec["paquete"]
        pa = pkg_acc[(fam, pkg)]
        real_st = resumen_side(stats_de_side(rec["real_side"]))
        nulo_medio = {}
        for s in ESTRATOS:
            d = pa["side"][s]
            n_med = Fraction(d["N"], REPLICAS)
            s_med = Fraction(d["F"] - d["R"], REPLICAS)
            nulo_medio[s] = {
                "F_medio": d6(Fraction(d["F"], REPLICAS)),
                "R_medio": d6(Fraction(d["R"], REPLICAS)),
                "B_medio": d6(Fraction(d["B"], REPLICAS)),
                "N_medio_exacta": exacta(n_med),
                "N_medio": d6(n_med),
                "S_medio_exacta": exacta(s_med),
                "S_medio": d6(s_med),
            }
        diag.append({
            "familia": fam, "paquete": pkg, "estrato": rec["estrato"],
            "n": rec["n"], "m": rec["m"],
            "real": real_st,
            "p_lam2_exacta": real_st["lam2"]["p_exacta"],
            "p_lam2": real_st["lam2"]["p"],
            "nulo_medio_lado": nulo_medio,
        })

    # hipotesis y veredictos
    prim_res = nulo_out["wheels_29"]["estadisticos"]["p_lam2"]
    prim_ver = veredicto_nivel(prim_res)
    primario = {
        "estadistico": "p_lam2 = (F-R)/N en wheels_29, agregado muestra M1.4",
        "resumen": prim_res,
        "veredicto": prim_ver,
    }
    sec_defs = [
        ("1_D_sin_wheels_29", "wheels_29", "D_sin", "contraste"),
        ("2_D_long_wheels_29", "wheels_29", "D_long", "contraste"),
        ("3_p_sin_wheels_29", "wheels_29", "p_sin", "nivel"),
        ("4_p_long_wheels_29", "wheels_29", "p_long", "nivel"),
        ("5_p_lam2_T3", "T3", "p_lam2", "nivel"),
        ("6_p_lam2_pypi_90", "pypi_90", "p_lam2", "nivel"),
        ("7_p_lam2_agregado", "agregado", "p_lam2", "nivel"),
        ("8_D_sin_agregado", "agregado", "D_sin", "contraste"),
        ("9_D_long_agregado", "agregado", "D_long", "contraste"),
    ]
    secundarios = {}
    veredictos = [{"id": "H_LADO_LAMBDA2_WHEELS", "veredicto": prim_ver}]
    for clave, scope, nombre, tipo in sec_defs:
        res = nulo_out[scope]["estadisticos"][nombre]
        ver = (veredicto_contraste(res) if tipo == "contraste"
               else veredicto_nivel(res))
        secundarios[clave] = {
            "ambito": scope, "estadistico": nombre,
            "resumen": res, "veredicto": ver,
        }
        veredictos.append({"id": clave, "veredicto": ver})

    salida = {
        "experimento": (
            "polaridad de lado del bloque dominante y reversion por escala: "
            "nulo de grados M1.4 extendido con lado sobre la muestra "
            "estratificada de 57 paquetes"),
        "definicion": (
            "Nulo Maslov-Sneppen identico a M1.4 (R=64, semilla 20261228, "
            "ENTREMEZCLA=10 swaps aceptados por arco, lotes aceptados solo si "
            "el digrafo sigue fuertemente conexo), midiendo ademas lado "
            "(forward_only/return_only/both) con M y desempate sellados y el "
            "candidato externo max_out original. p_x=(#forward_only-#"
            "return_only)/N_x por estrato; D_sin=p_sin-p_lam2; "
            "D_long=p_long-p_lam2."),
        "semilla_maestra": MASTER,
        "replicas": REPLICAS,
        "entremezcla_swaps_por_arco": ENTREMEZCLA,
        "derivacion_semilla": (
            "SHA-256 de '20261228|familia|paquete|replica'; primeros 8 bytes "
            "como entero big-endian -> splitmix64 (misma funcion que "
            "nulo_grados.py)"),
        "p_valores": (
            "p_ge=(1+#{replicas definidas con x_r >= x_obs})/(R_eff+1) y "
            "p_le analogo; R_eff=numero de replicas con denominador positivo"),
        "compuerta": Abs(2).etiqueta(),
        "fuentes": {f: {k: (_rel(v) if isinstance(v, Path) else v)
                        for k, v in d.items()}
                    for f, d in familias().items()},
        "preregistro": {"ruta": _rel(PREREG),
                        "sha256": sha256_archivo(PREREG)},
        "sha256_script": sha256_archivo(Path(__file__)),
        "validaciones": {
            "autotest_base": at_base,
            "autotest_lado": at_lado,
            "validacion_real": {
                "paquetes": len(registros),
                "cortes": sum(r["real_met"]["cortes"] for r in registros),
                "multiconjunto_lam_cadena_lado": "exacto",
                "fallos": len(fallos_real),
            },
            "reproduccion_nulo_M1_4": {
                "paquetes": len(registros),
                "por_paquete_y_ambito": "campos sellados comparados",
                "fallos": len(fallos_pkg) + len(fallos_nulo),
            },
            "consistencia_lado": {
                "replicas": REPLICAS,
                "fallos": len(fallos_cons),
            },
        },
        "real_muestra": {
            scope: {
                "paquetes": (sum(resumen_real[fam]["paquetes"]
                                 for fam in FAM_ORDEN)
                             if scope == "agregado"
                             else resumen_real[scope]["paquetes"]),
                "base": _real_dict(
                    ({k: sum(resumen_real[fam]["base"][k]
                             for fam in FAM_ORDEN) for k in CAMPOS_BASE}
                     if scope == "agregado"
                     else resumen_real[scope]["base"]),
                    (sum(resumen_real[fam]["paquetes"] for fam in FAM_ORDEN)
                     if scope == "agregado"
                     else resumen_real[scope]["paquetes"])),
                "lado": resumen_side(
                    stats_de_side(side_real_scope[scope])),
            }
            for scope in SCOPES
        },
        "nulo": nulo_out,
        "diagnostico_por_paquete": diag,
        "H_LADO_LAMBDA2_WHEELS": primario,
        "secundarios": secundarios,
        "veredictos": veredictos,
    }

    SALIDA.write_text(
        json.dumps(salida, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print("veredicto primario:", prim_ver, flush=True)
    for clave, _scope, _nombre, _tipo in sec_defs:
        print(f"  {clave}: {secundarios[clave]['veredicto']}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
