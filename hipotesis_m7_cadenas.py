#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M7 cadenas: nu_T = nu_C via cadenas saturadas y anatomia de kappa.

Ejecuta el contrato congelado en `PREREGISTRO_M7_CADENAS.md` sobre las tres
familias selladas de `marco.familias()` y sobre la enumeracion exhaustiva de
DAGs simples etiquetados con 1 <= n <= 5 vertices.

Para cada corte reconstruye H (reduccion transitiva de D=Cond(L-e)), calcula
nu_T, nu_C, el cubrimiento minimo p(H) por caminos saturados construido desde
M_T, la descomposicion de X = M_T delta M_C en caminos alternantes, y contrasta
T7.1, T7.2 y C7.1. Describe ademas la anatomia de los cortes con kappa > 0.

Solo int; cero float, cero red, cero reloj, cero rutas absolutas locales.
Salida determinista byte a byte. RC 1 = fallo de custodia, integridad,
reproduccion, coherencia, guarda o autotest (sin escribir artefacto).
"""
import json
import sys
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from hipotesis_m4_ancho import (  # noqa: E402
    _contar_absolutas,
    _contar_floats,
    analizar_dag,
    ancho_bruto,
    certificar_ancho,
    comparar_ref,
    completar_fila,
    dag_de_fila,
    es_orden_total,
    max_matching,
    refs_de_familia,
    sha256_archivo,
)
from hipotesis_m5_cota import en_E_M5  # noqa: E402
from hipotesis_m6_holgura import _evaluar_hasse as _evaluar_hasse_m6  # noqa: E402
from marco import (  # noqa: E402
    Abs,
    _rel,
    aristas_de,
    cargar_familia,
    cortes_de_paquete,
    familias,
)

PREREG = AQUI / "PREREGISTRO_M7_CADENAS.md"
SALIDA = AQUI / "hipotesis_m7_cadenas.json"
M3_JSON = AQUI / "hipotesis_m3_theta.json"
M3_SCRIPT = AQUI / "hipotesis_m3_theta.py"
M4_JSON = AQUI / "hipotesis_m4_ancho.json"
M4_SCRIPT = AQUI / "hipotesis_m4_ancho.py"
M5_JSON = AQUI / "hipotesis_m5_cota.json"
M5_SCRIPT = AQUI / "hipotesis_m5_cota.py"
PREREG_M5 = AQUI / "PREREGISTRO_M5_COTA.md"
NOTA_M5 = AQUI / "NOTA_M5_COTA.md"
M6_JSON = AQUI / "hipotesis_m6_holgura.json"
M6_SCRIPT = AQUI / "hipotesis_m6_holgura.py"
PREREG_M6 = AQUI / "PREREGISTRO_M6_HOLGURA.md"
NOTA_M6 = AQUI / "NOTA_M6_HOLGURA.md"

HASH_MARCO = "053188c5a1de3883cc855a1dbd6bae2af0fb76c3bcaa617c77bd0b537b45e6d1"
HASH_GEOMETRIA = "b905415e3e719e4d11cf61a315c6969a153035a4730a6007638e8cc5b69636ef"
HASH_EXACTO = "68a38bff923f7b81932f58d27010284389db79a2aa04e33b41dfcd4ea0f00f8d"
HASH_M3_JSON = "88cf7bab2bcf0f9a8a6c0cc02f97e7124648eaae7de4b4c95f79f572fa1cc47f"
HASH_M3_SCRIPT = "d6841ca39c6976d83d5b3e9631cf3a1eee8d5fade9c525b4e82b7b63ffb35eab"
HASH_M4_JSON = "6f258a58689695967c0cf4f599c2f201fb1e8bd4feed242f01ca1e39f74a63da"
HASH_M4_SCRIPT = "327ec909f852fb90566440f6b47832255a1d3cb2c89dd292a8c068fe3a1f8481"
HASH_M5_JSON = "a1574bbdc43535e5fe242deca096422233b19ebcbeedf49d4b2aada6816503d8"
HASH_M5_SCRIPT = "2e3f51be0bc9ba6395430f2b109d93f09b18067f926eb4676a729f57d4591045"
HASH_PREREG_M5 = "f1afae041d06c095914ec33460dd5845a3b02e24e351937fc13549794769561b"
HASH_NOTA_M5 = "c1416e550e68f0efced0b13f05e48fa09b1e0c257b7180b7d77c3e1442887079"
HASH_M6_JSON = "4c9f7b0f80c647156d33bd21a91044ca58209cae3bdf2d3597ff9a411097e92e"
HASH_M6_SCRIPT = "d6c091c4276eeaec3d043fbfebe3d2b5963f5dd7869a152a16ee43e26ee92beb"
HASH_PREREG_M6 = "acd8156b27490e854ded6479114caa20126c7f2695f86cf01f335ae1aeca886e"
HASH_NOTA_M6 = "cdbbf8e2e65425d242452c206be206985297f9e07d704ea0a01b878f8f7e6974"

FAMILIAS = ("T3", "wheels_29", "pypi_90")
EXPECTED_FAMILIA = {
    "T3": {"paquetes": 30, "cortes": 408},
    "wheels_29": {"paquetes": 29, "cortes": 5780},
    "pypi_90": {"paquetes": 90, "cortes": 587},
}
EXPECTED_TOTAL = {"paquetes": 149, "cortes": 6775}


def _limites(vals):
    if not vals:
        return None, None
    return min(vals), max(vals)


def _adj_comparabilidad(n, reach):
    adj = []
    for i in range(n):
        mask = reach[i]
        lista = []
        while mask:
            low = mask & -mask
            lista.append(low.bit_length() - 1)
            mask ^= low
        adj.append(lista)
    return adj


def _descomponer_x(n, hasse_set, nu_t, par_u_t, par_v_t,
                   nu_c, par_u_c, par_v_c, kappa):
    """Descompone X = M_T delta M_C en caminos y ciclos alternantes."""
    fallos = []
    mt = set()
    for u in range(n):
        v = par_u_t[u]
        if v != -1:
            if par_v_t[v] != u:
                fallos.append("M_T inconsistente")
            if (u, v) not in hasse_set:
                fallos.append("arista M_T no es de Hasse")
            mt.add((u, v))
    mc = set()
    for u in range(n):
        v = par_u_c[u]
        if v != -1:
            if par_v_c[v] != u:
                fallos.append("M_C inconsistente")
            mc.add((u, v))
    if len(mt) != nu_t:
        fallos.append("|M_T| != nu_T")
    if len(mc) != nu_c:
        fallos.append("|M_C| != nu_C")
    if len(mc) - len(mt) != kappa:
        fallos.append("|M_C| - |M_T| != kappa")
    x_edges = []
    for (u, v) in sorted(mt - mc):
        x_edges.append((u, v, "T"))
    for (u, v) in sorted(mc - mt):
        x_edges.append((u, v, "C"))
    x_edges.sort(key=lambda e: (e[0], e[1], e[2]))
    adj_x = [[] for _ in range(2 * n)]
    for idx, (u, v, c) in enumerate(x_edges):
        adj_x[u].append((n + v, idx))
        adj_x[n + v].append((u, idx))
    for x in range(2 * n):
        deg = len(adj_x[x])
        if deg > 2:
            fallos.append("grado > 2 en X")
        if deg == 2:
            cols = {x_edges[ei][2] for _y, ei in adj_x[x]}
            if len(cols) != 2:
                fallos.append("dos aristas del mismo emparejamiento en X")
    visitado = [False] * (2 * n)
    a_plus = []
    a_minus = 0
    neutros = 0
    ciclos = 0
    total_delta = 0
    for ini in range(2 * n):
        if visitado[ini] or not adj_x[ini]:
            continue
        pila = [ini]
        visitado[ini] = True
        comp_v = []
        comp_e = set()
        while pila:
            x = pila.pop()
            comp_v.append(x)
            for y, ei in adj_x[x]:
                comp_e.add(ei)
                if not visitado[y]:
                    visitado[y] = True
                    pila.append(y)
        extremos = [x for x in comp_v if len(adj_x[x]) == 1]
        if len(extremos) == 0:
            ciclos += 1
            n_t = sum(1 for ei in comp_e if x_edges[ei][2] == "T")
            n_c = len(comp_e) - n_t
            if n_t != n_c:
                fallos.append("ciclo no alternante")
            total_delta += n_c - n_t
            continue
        if len(extremos) != 2:
            fallos.append("componente de X no es camino ni ciclo")
            continue

        def etiq(x):
            if x < n:
                return ("L", x)
            return ("R", x - n)

        inicio = min(extremos, key=etiq)
        secuencia = []
        cur = inicio
        prev_e = -1
        while True:
            siguiente = None
            for y, ei in adj_x[cur]:
                if ei != prev_e:
                    siguiente = (y, ei)
                    break
            if siguiente is None:
                break
            y, ei = siguiente
            secuencia.append(ei)
            prev_e = ei
            cur = y
        if len(secuencia) != len(comp_e):
            fallos.append("camino no recorre todas las aristas")
        aristas = [[x_edges[ei][0], x_edges[ei][1], x_edges[ei][2]]
                   for ei in secuencia]
        n_t = sum(1 for a in aristas if a[2] == "T")
        n_c = len(aristas) - n_t
        total_delta += n_c - n_t
        for i in range(len(aristas) - 1):
            if aristas[i][2] == aristas[i + 1][2]:
                fallos.append("camino no alternante")
                break
        if n_c == n_t + 1:
            saltos = sum(1 for (u, v, c) in aristas
                         if c == "C" and (u, v) not in hasse_set)
            a_plus.append({
                "longitud": len(aristas),
                "saltos": saltos,
                "aristas": aristas,
                "_clave": tuple((a[0], a[1], a[2]) for a in aristas),
            })
        elif n_t == n_c + 1:
            a_minus += 1
        elif n_t == n_c:
            neutros += 1
        else:
            fallos.append("camino con desequilibrio distinto de 1")
    a_plus.sort(key=lambda d: d["_clave"])
    detalle = [{"longitud": d["longitud"], "saltos": d["saltos"],
                "aristas": d["aristas"]} for d in a_plus]
    n_plus = len(a_plus)
    if n_plus - a_minus != kappa:
        fallos.append("|A+| - |A-| != kappa")
    if n_plus < kappa:
        fallos.append("|A+| < kappa")
    if (kappa > 0) != (n_plus > 0):
        fallos.append("(kappa>0) no equivale a (|A+|>0)")
    if total_delta != kappa:
        fallos.append("suma de desequilibrios != kappa")
    for d in a_plus:
        if d["saltos"] < 1:
            fallos.append("camino de A+ sin salto")
    return {
        "caminos_aumentantes": n_plus,
        "caminos_reversos": a_minus,
        "saltos_totales": sum(d["saltos"] for d in a_plus),
        "caminos_aumentantes_detalle": detalle,
        "caminos_neutros": neutros,
        "ciclos": ciclos,
        "fallos": fallos,
    }


def _evaluar_m7(n, dag, ancho):
    """Calcula metricas M6/M7, certifica cubrimiento y descompone X."""
    hasse = dag["hasse_edges_idx"]
    hasse_set = set(hasse)
    out_deg = dag["outdeg_h"]
    in_deg = dag["indeg_h"]
    adj_t = [[] for _ in range(n)]
    inn = [[] for _ in range(n)]
    for a, b in hasse:
        adj_t[a].append(b)
        inn[b].append(a)
    for lst in adj_t:
        lst.sort()
    for lst in inn:
        lst.sort()
    nu_t, par_u_t, par_v_t = max_matching(n, adj_t)
    adj_c = _adj_comparabilidad(n, dag["reach"])
    nu_c, par_u_c, par_v_c = max_matching(n, adj_c)

    mu = dag["mu"]
    fuente = dag["fuentes_d_idx"][0]
    out_arb = [[] for _ in range(n)]
    arbo_ok = True
    for v in range(n):
        if v == fuente:
            if par_v_t[v] != -1:
                arbo_ok = False
            continue
        if par_v_t[v] != -1:
            p = par_v_t[v]
        elif inn[v]:
            p = min(inn[v])
        else:
            arbo_ok = False
            continue
        if p not in inn[v]:
            arbo_ok = False
        out_arb[p].append(v)
    hojas = sum(1 for v in range(n) if not out_arb[v])
    if hojas != n - nu_t:
        arbo_ok = False
    if sum(len(x) for x in out_arb) != n - 1:
        arbo_ok = False

    num_fm = 0
    for a, b in hasse:
        if out_deg[a] >= 2 and in_deg[b] >= 2:
            num_fm += 1
    hojas_arb = n - nu_t
    holgura_arb = mu + 1 - hojas_arb
    kappa = nu_c - nu_t
    holgura = mu + 1 - ancho
    fallos_base = []
    if not arbo_ok:
        fallos_base.append("arborescencia certificada invalida")
    if hojas_arb != n - nu_t:
        fallos_base.append("L* != n - nu_T")
    if nu_c - nu_t != hojas_arb - ancho:
        fallos_base.append("kappa != L* - w")
    if n - nu_c != ancho:
        fallos_base.append("w != n - nu_C")
    if holgura != holgura_arb + kappa:
        fallos_base.append("delta != delta_arb + kappa")
    if holgura_arb < 0:
        fallos_base.append("delta_arb < 0")
    if kappa < 0:
        fallos_base.append("kappa < 0")
    if nu_t > nu_c:
        fallos_base.append("nu_T > nu_C")
    if nu_c > n - 1:
        fallos_base.append("nu_C > n-1")
    if ancho < 1:
        fallos_base.append("w < 1")

    # Cubrimiento por caminos saturados a partir de M_T.
    vistos = [False] * n
    caminos = []
    enlaces = []
    cover_fallos = []
    for ini in range(n):
        if par_v_t[ini] != -1:
            continue
        camino = []
        x = ini
        while x != -1:
            if vistos[x]:
                cover_fallos.append("vertice repetido en cubrimiento")
                break
            vistos[x] = True
            camino.append(x)
            y = par_u_t[x]
            if y != -1:
                enlaces.append((x, y))
                if (x, y) not in hasse_set:
                    cover_fallos.append("enlace no es arista de Hasse")
            x = y
        caminos.append(camino)
    if not all(vistos):
        cover_fallos.append("cubrimiento no cubre todos los vertices")
    p = len(caminos)
    for i, camino in enumerate(caminos):
        for a, b in zip(camino, camino[1:]):
            if (a, b) not in hasse_set:
                cover_fallos.append(f"camino {i} no saturado")
    if len(enlaces) != nu_t:
        cover_fallos.append("enlaces != nu_T")
    if len({a for a, _b in enlaces}) != len(enlaces):
        cover_fallos.append("enlaces: izquierda repetida")
    if len({b for _a, b in enlaces}) != len(enlaces):
        cover_fallos.append("enlaces: derecha repetida")
    if len(enlaces) != n - p:
        cover_fallos.append("enlaces != n - p")
    for (a, b) in enlaces:
        if (a, b) not in hasse_set:
            cover_fallos.append("enlace fuera de B_T")
            break
    cover_ok = not cover_fallos

    fallos_71 = list(fallos_base) + list(cover_fallos)
    if p != n - nu_t:
        fallos_71.append("p != n - nu_T")
    if (nu_t == nu_c) != (p == ancho):
        fallos_71.append("nu_T=nu_C no equivale a p=w")
    if p == ancho and not cover_ok:
        fallos_71.append("particion_w sin cubrimiento certificado")
    if ((nu_t == nu_c) != (p == ancho and cover_ok)):
        fallos_71.append("particion en w cadenas no equivale a nu_T=nu_C")
    if p - ancho != kappa:
        fallos_71.append("p - w != kappa")
    if p != hojas_arb:
        fallos_71.append("p != L*")
    saturado = (p == ancho)

    des = _descomponer_x(n, hasse_set, nu_t, par_u_t, par_v_t,
                         nu_c, par_u_c, par_v_c, kappa)
    fallos_72 = des["fallos"]

    return {
        "nu_T": nu_t,
        "nu_C": nu_c,
        "hojas_arb": hojas_arb,
        "holgura_arb": holgura_arb,
        "kappa": kappa,
        "holgura": holgura,
        "num_aristas_FM": num_fm,
        "arborescencia_ok": arbo_ok,
        "p": p,
        "cubrimiento_ok": cover_ok,
        "cubrimiento_fallos": cover_fallos,
        "saturado": saturado,
        "brecha_saturacion": p - ancho,
        "particion_w_saturada": saturado,
        "fallos_T7_1": fallos_71,
        "caminos_aumentantes": des["caminos_aumentantes"],
        "caminos_reversos": des["caminos_reversos"],
        "saltos_totales": des["saltos_totales"],
        "caminos_aumentantes_detalle": des[
            "caminos_aumentantes_detalle"],
        "fallos_T7_2": fallos_72,
    }


def _testigo_corpus(fam, pkg, row, dag, m, ancho, holgura):
    return {
        "familia": fam,
        "paquete": pkg,
        "u": row["u"],
        "v": row["v"],
        "lam": row["lam"],
        "mu": dag["mu"],
        "ancho": ancho,
        "holgura": holgura,
        "nu_T": m["nu_T"],
        "nu_C": m["nu_C"],
        "hojas_arb": m["hojas_arb"],
        "holgura_arb": m["holgura_arb"],
        "kappa": m["kappa"],
        "p": m["p"],
        "num_aristas_FM": m["num_aristas_FM"],
    }


def correr_autotests():
    casos = [
        {
            "nombre": "cadena_1_vertice",
            "n": 1,
            "aristas": [],
            "esperado": {"ancho": 1, "mu": 0, "holgura": 0,
                         "en_E_M5": True, "nu_T": 0, "hojas_arb": 1,
                         "holgura_arb": 0, "nu_C": 0, "kappa": 0,
                         "num_aristas_FM": 0, "p": 1, "saturado": True},
        },
        {
            "nombre": "cadena_5_vertices",
            "n": 5,
            "aristas": [(0, 1), (1, 2), (2, 3), (3, 4)],
            "esperado": {"ancho": 1, "mu": 0, "holgura": 0,
                         "en_E_M5": True, "nu_T": 4, "hojas_arb": 1,
                         "holgura_arb": 0, "nu_C": 4, "kappa": 0,
                         "num_aristas_FM": 0, "p": 1, "saturado": True},
        },
        {
            "nombre": "cadena_con_arco_transitivo",
            "n": 4,
            "aristas": [(0, 1), (1, 2), (2, 3), (0, 3)],
            "esperado": {"ancho": 1, "mu": 0, "holgura": 0,
                         "en_E_M5": True, "nu_T": 3, "hojas_arb": 1,
                         "holgura_arb": 0, "nu_C": 3, "kappa": 0,
                         "num_aristas_FM": 0, "p": 1, "saturado": True},
        },
        {
            "nombre": "diamante",
            "n": 4,
            "aristas": [(0, 1), (0, 2), (1, 3), (2, 3)],
            "esperado": {"ancho": 2, "mu": 1, "holgura": 0,
                         "en_E_M5": True, "nu_T": 2, "hojas_arb": 2,
                         "holgura_arb": 0, "nu_C": 2, "kappa": 0,
                         "num_aristas_FM": 0, "p": 2, "saturado": True},
        },
        {
            "nombre": "theta_5_bloques",
            "n": 5,
            "aristas": [(0, 1), (1, 2), (1, 3), (2, 4), (3, 4)],
            "esperado": {"ancho": 2, "mu": 1, "holgura": 0,
                         "en_E_M5": True, "nu_T": 3, "hojas_arb": 2,
                         "holgura_arb": 0, "nu_C": 3, "kappa": 0,
                         "num_aristas_FM": 0, "p": 2, "saturado": True},
        },
        {
            "nombre": "abanico_3_ramas",
            "n": 5,
            "aristas": [(0, 1), (0, 2), (0, 3),
                        (1, 4), (2, 4), (3, 4)],
            "esperado": {"ancho": 3, "mu": 2, "holgura": 0,
                         "en_E_M5": True, "nu_T": 2, "hojas_arb": 3,
                         "holgura_arb": 0, "nu_C": 2, "kappa": 0,
                         "num_aristas_FM": 0, "p": 3, "saturado": True},
        },
        {
            "nombre": "diamante_con_tallo_serie_cadena",
            "n": 5,
            "aristas": [(0, 1), (1, 2), (1, 3),
                        (2, 4), (3, 4)],
            "esperado": {"ancho": 2, "mu": 1, "holgura": 0,
                         "en_E_M5": True, "nu_T": 3, "hojas_arb": 2,
                         "holgura_arb": 0, "nu_C": 3, "kappa": 0,
                         "num_aristas_FM": 0, "p": 2, "saturado": True},
        },
        {
            "nombre": "dos_diamantes_en_serie",
            "n": 7,
            "aristas": [(0, 1), (0, 2), (1, 3), (2, 3),
                        (3, 4), (3, 5), (4, 6), (5, 6)],
            "esperado": {"ancho": 2, "mu": 2, "holgura": 1,
                         "en_E_M5": False, "nu_T": 4, "hojas_arb": 3,
                         "holgura_arb": 0, "nu_C": 5, "kappa": 1,
                         "num_aristas_FM": 0, "p": 3,
                         "saturado": False},
        },
        {
            "nombre": "n_extendido_con_fuente_sumidero",
            "n": 6,
            "aristas": [(0, 1), (0, 2), (1, 3), (2, 3),
                        (2, 4), (3, 5), (4, 5)],
            "esperado": {"ancho": 2, "mu": 2, "holgura": 1,
                         "en_E_M5": False, "nu_T": 4, "hojas_arb": 2,
                         "holgura_arb": 1, "nu_C": 4, "kappa": 0,
                         "num_aristas_FM": 1, "p": 2,
                         "saturado": True},
        },
        {
            "nombre": "union_paralela_diamante_tallo_y_cadena",
            "n": 6,
            "aristas": [(0, 1), (1, 2), (1, 3), (2, 5),
                        (3, 5), (0, 4), (4, 5)],
            "esperado": {"ancho": 3, "mu": 2, "holgura": 0,
                         "en_E_M5": True, "nu_T": 3, "hojas_arb": 3,
                         "holgura_arb": 0, "nu_C": 3, "kappa": 0,
                         "num_aristas_FM": 0, "p": 3, "saturado": True},
        },
        {
            "nombre": "testigo_T3_M5",
            "n": 17,
            "aristas": [(1, 0), (2, 0), (3, 2), (4, 3), (5, 1),
                        (5, 4), (6, 5), (7, 2), (8, 7), (9, 2),
                        (10, 2), (11, 2), (12, 2), (13, 2), (14, 2),
                        (15, 2), (16, 6), (16, 8), (16, 9), (16, 10),
                        (16, 11), (16, 12), (16, 13), (16, 14),
                        (16, 15)],
            "esperado": {"ancho": 10, "mu": 9, "holgura": 0,
                         "en_E_M5": False, "nu_T": 7, "hojas_arb": 10,
                         "holgura_arb": 0, "nu_C": 7, "kappa": 0,
                         "num_aristas_FM": 0, "p": 10,
                         "saturado": True},
        },
    ]
    resultados = []
    total_fallos = 0
    for caso in casos:
        etiquetas = [f"v{i}" for i in range(caso["n"])]
        dag = analizar_dag(caso["n"], caso["aristas"], etiquetas)
        fallos = []
        if not dag["aciclico"]:
            fallos.append("no aciclico")
        if (dag["auto_aristas"] or dag["aristas_repetidas"]
                or dag["vertices_fuera_rango"]):
            fallos.append("aristas invalidas")
        if (len(dag["fuentes_d_idx"]) != 1
                or len(dag["sumideros_d_idx"]) != 1):
            fallos.append("fuente o sumidero no unico")
        if dag["mu"] is not None and dag["mu"] != dag["mu_out"]:
            fallos.append("mu != mu_out")
        if dag["mu"] is not None and dag["mu"] != dag["mu_in"]:
            fallos.append("mu != mu_in")
        if caso["nombre"] == "testigo_T3_M5":
            if len(caso["aristas"]) != 25:
                fallos.append("T3 no tiene 25 aristas de entrada")
            if len(dag["hasse_edges_idx"]) != 25:
                fallos.append("T3 no tiene 25 aristas de Hasse")
        if caso["n"] <= 7:
            ancho = ancho_bruto(caso["n"], dag["reach"])
            ancho_cert, cert = certificar_ancho(
                caso["n"], dag["reach"])
            if ancho != ancho_cert:
                fallos.append(
                    f"ancho bruto={ancho} != certificado={ancho_cert}")
        else:
            ancho, cert = certificar_ancho(caso["n"], dag["reach"])
        if cert["fallos_cadena"]:
            fallos.append("certificado cadena: "
                          + "; ".join(cert["fallos_cadena"]))
        if cert["fallos_antichain"]:
            fallos.append("certificado antichain: "
                          + "; ".join(cert["fallos_antichain"]))
        mu = dag["mu"]
        holgura = mu + 1 - ancho
        en_e = en_E_M5(caso["n"], dag["reach"])
        m = _evaluar_m7(caso["n"], dag, ancho)
        for f in m["fallos_T7_1"]:
            fallos.append(f"T7.1: {f}")
        for f in m["fallos_T7_2"]:
            fallos.append(f"T7.2: {f}")
        cumple_c71 = ((holgura == 0)
                      == (m["num_aristas_FM"] == 0
                          and m["p"] == ancho))
        if not cumple_c71:
            fallos.append("C7.1 no se cumple")
        obtenido = {
            "ancho": ancho,
            "mu": mu,
            "holgura": holgura,
            "en_E_M5": en_e,
            "nu_T": m["nu_T"],
            "hojas_arb": m["hojas_arb"],
            "holgura_arb": m["holgura_arb"],
            "nu_C": m["nu_C"],
            "kappa": m["kappa"],
            "num_aristas_FM": m["num_aristas_FM"],
            "p": m["p"],
            "saturado": m["saturado"],
            "brecha_saturacion": m["brecha_saturacion"],
            "cubrimiento_ok": m["cubrimiento_ok"],
            "caminos_aumentantes": m["caminos_aumentantes"],
            "caminos_reversos": m["caminos_reversos"],
            "saltos_totales": m["saltos_totales"],
        }
        for k, v in caso["esperado"].items():
            if obtenido[k] != v:
                fallos.append(
                    f"{k}: esperado={v!r} obtenido={obtenido[k]!r}")
        if caso["nombre"] == "testigo_T3_M5":
            if en_e:
                fallos.append("T3 no debe pertenecer a E_M5")
            if (m["num_aristas_FM"] != 0 or m["p"] != 10
                    or holgura != 0):
                fallos.append("T3 no satisface C7.1")
        if caso["nombre"] == "dos_diamantes_en_serie":
            if m["kappa"] != 1:
                fallos.append("dos_diamantes: kappa != 1")
            delta_caminos = (m["caminos_aumentantes"]
                             - m["caminos_reversos"])
            if delta_caminos != 1:
                fallos.append("dos_diamantes: |A+|-|A-| != 1")
            if m["caminos_aumentantes"] < 1:
                fallos.append("dos_diamantes: |A+| < 1")
            for d in m["caminos_aumentantes_detalle"]:
                if d["saltos"] < 1:
                    fallos.append("dos_diamantes: A+ sin salto")
        total_fallos += len(fallos)
        resultados.append({
            "nombre": caso["nombre"],
            "n": caso["n"],
            "aristas": [list(a) for a in caso["aristas"]],
            "esperado": caso["esperado"],
            "obtenido": obtenido,
            "fallos": len(fallos),
            "detalle_fallos": fallos,
        })
    return {
        "casos": resultados,
        "comprobados": len(resultados),
        "fallos": total_fallos,
        "detalle_fallos": [f"{r['nombre']}: {d}" for r in resultados
                           for d in r["detalle_fallos"]],
    }


def enumerar_dags_n7(maxn=5):
    """Enumeracion exhaustiva de DAGs simples etiquetados con 1<=n<=maxn."""
    agregado = {
        "n_max": maxn,
        "dags_examinados": 0,
        "dags_aciclicos": 0,
        "dags_validos": 0,
        "cubrimientos_certificados": 0,
        "cortes_saturados": 0,
        "cortes_no_saturados": 0,
        "discrepancias_T7_1": 0,
        "discrepancias_T7_2": 0,
        "confirmados_T7_2": 0,
        "discrepancias_C7_1": 0,
        "igualdades": 0,
        "criterio_M7": 0,
        "aciertos_C7_1": 0,
        "falsos_positivos": 0,
        "falsos_negativos": 0,
        "caminos_aumentantes_total": 0,
        "caminos_reversos_total": 0,
        "primer_testigo_T7_1": None,
        "primer_testigo_T7_2": None,
        "primer_testigo_C7_1": None,
        "por_n": {},
        "coherencia_m6": {
            "comparados_nu_T_kappa": 0,
            "discrepancias_nu_T_kappa": 0,
            "hist_nu_T": {},
            "hist_kappa": {},
        },
    }
    hist_nu_t = Counter()
    hist_kappa = Counter()
    for n in range(1, maxn + 1):
        pares = [(i, j) for i in range(n) for j in range(i + 1, n)]
        p = len(pares)
        total_n = 3 ** p
        acic_n = 0
        valid_n = 0
        cub_n = 0
        sat_n = 0
        nosat_n = 0
        disc71_n = 0
        disc72_n = 0
        conf72_n = 0
        disc_c71_n = 0
        eq_n = 0
        crit_n = 0
        aci_n = 0
        fp_n = 0
        fn_n = 0
        aplus_n = 0
        aminus_n = 0
        etiquetas = [f"v{i}" for i in range(n)]
        for code in range(total_n):
            x = code
            aristas = []
            for (i, j) in pares:
                st = x % 3
                x //= 3
                if st == 1:
                    aristas.append((i, j))
                elif st == 2:
                    aristas.append((j, i))
            dag = analizar_dag(n, aristas, etiquetas)
            if not dag["aciclico"]:
                continue
            acic_n += 1
            if (len(dag["fuentes_d_idx"]) != 1
                    or len(dag["sumideros_d_idx"]) != 1):
                continue
            valid_n += 1
            w = ancho_bruto(n, dag["reach"])
            mu = dag["mu"]
            holgura = mu + 1 - w
            m = _evaluar_m7(n, dag, w)
            m6 = _evaluar_hasse_m6(n, dag, w)
            agregado["coherencia_m6"][
                "comparados_nu_T_kappa"] += 1
            if (m["nu_T"] != m6["nu_T"]
                    or m["nu_C"] != m6["nu_C"]
                    or m["kappa"] != m6["kappa"]):
                agregado["coherencia_m6"][
                    "discrepancias_nu_T_kappa"] += 1
            hist_nu_t[m["nu_T"]] += 1
            hist_kappa[m["kappa"]] += 1
            if m["cubrimiento_ok"]:
                cub_n += 1
            if m["saturado"]:
                sat_n += 1
            else:
                nosat_n += 1
            aplus_n += m["caminos_aumentantes"]
            aminus_n += m["caminos_reversos"]
            fallos1 = list(m["fallos_T7_1"])
            if n - m["nu_C"] != w:
                fallos1.append("w != n - nu_C")
            if fallos1:
                disc71_n += len(fallos1)
                if agregado["primer_testigo_T7_1"] is None:
                    agregado["primer_testigo_T7_1"] = {
                        "n": n,
                        "aristas": [list(a) for a in aristas],
                        "mu": mu,
                        "ancho": w,
                        "holgura": holgura,
                        "nu_T": m["nu_T"],
                        "nu_C": m["nu_C"],
                        "p": m["p"],
                        "detalle": fallos1,
                    }
            if m["fallos_T7_2"]:
                disc72_n += len(m["fallos_T7_2"])
                if agregado["primer_testigo_T7_2"] is None:
                    agregado["primer_testigo_T7_2"] = {
                        "n": n,
                        "aristas": [list(a) for a in aristas],
                        "mu": mu,
                        "ancho": w,
                        "kappa": m["kappa"],
                        "caminos_aumentantes": m[
                            "caminos_aumentantes"],
                        "caminos_reversos": m["caminos_reversos"],
                        "detalle": m["fallos_T7_2"],
                    }
            else:
                conf72_n += 1
            igual = (holgura == 0)
            criterio = (m["num_aristas_FM"] == 0
                        and m["p"] == w)
            if igual:
                eq_n += 1
            if criterio:
                crit_n += 1
            if igual == criterio:
                aci_n += 1
            else:
                disc_c71_n += 1
                if criterio and not igual:
                    fp_n += 1
                else:
                    fn_n += 1
                if agregado["primer_testigo_C7_1"] is None:
                    agregado["primer_testigo_C7_1"] = {
                        "n": n,
                        "aristas": [list(a) for a in aristas],
                        "mu": mu,
                        "ancho": w,
                        "holgura": holgura,
                        "nu_T": m["nu_T"],
                        "nu_C": m["nu_C"],
                        "p": m["p"],
                        "num_aristas_FM": m["num_aristas_FM"],
                        "criterio_M7": criterio,
                        "igualdad": igual,
                    }
        agregado["dags_examinados"] += total_n
        agregado["dags_aciclicos"] += acic_n
        agregado["dags_validos"] += valid_n
        agregado["cubrimientos_certificados"] += cub_n
        agregado["cortes_saturados"] += sat_n
        agregado["cortes_no_saturados"] += nosat_n
        agregado["discrepancias_T7_1"] += disc71_n
        agregado["discrepancias_T7_2"] += disc72_n
        agregado["confirmados_T7_2"] += conf72_n
        agregado["discrepancias_C7_1"] += disc_c71_n
        agregado["igualdades"] += eq_n
        agregado["criterio_M7"] += crit_n
        agregado["aciertos_C7_1"] += aci_n
        agregado["falsos_positivos"] += fp_n
        agregado["falsos_negativos"] += fn_n
        agregado["caminos_aumentantes_total"] += aplus_n
        agregado["caminos_reversos_total"] += aminus_n
        agregado["por_n"][str(n)] = {
            "dags_examinados": total_n,
            "dags_aciclicos": acic_n,
            "dags_validos": valid_n,
            "cubrimientos_certificados": cub_n,
            "cortes_saturados": sat_n,
            "cortes_no_saturados": nosat_n,
            "discrepancias_T7_1": disc71_n,
            "discrepancias_T7_2": disc72_n,
            "confirmados_T7_2": conf72_n,
            "discrepancias_C7_1": disc_c71_n,
            "igualdades": eq_n,
            "criterio_M7": crit_n,
            "aciertos_C7_1": aci_n,
            "falsos_positivos": fp_n,
            "falsos_negativos": fn_n,
            "caminos_aumentantes_total": aplus_n,
            "caminos_reversos_total": aminus_n,
        }
    agregado["coherencia_m6"]["hist_nu_T"] = {
        str(k): v for k, v in sorted(hist_nu_t.items())}
    agregado["coherencia_m6"]["hist_kappa"] = {
        str(k): v for k, v in sorted(hist_kappa.items())}
    return agregado


def resumen_bloque_m7(filas, paquetes):
    n = len(filas)
    cadenas = sum(1 for r in filas if r["cadena"])
    no_cad = [r for r in filas if not r["cadena"]]
    holguras = [r["holgura"] for r in filas]
    darbs = [r["holgura_arb"] for r in filas]
    kappas = [r["kappa"] for r in filas]
    nus_t = [r["nu_T"] for r in filas]
    ps = [r["p"] for r in filas]
    hmin, hmax = _limites(holguras)
    amin, amax = _limites(darbs)
    kmin, kmax = _limites(kappas)
    ntmin, ntmax = _limites(nus_t)
    pmin, pmax = _limites(ps)
    return {
        "paquetes": paquetes,
        "cortes": n,
        "cadenas": cadenas,
        "no_cadenas": len(no_cad),
        "theta": sum(1 for r in no_cad if r["theta"]),
        "igualdades": sum(1 for r in filas if r["holgura"] == 0),
        "holgura_min": hmin,
        "holgura_max": hmax,
        "holgura_arb_min": amin,
        "holgura_arb_max": amax,
        "kappa_min": kmin,
        "kappa_max": kmax,
        "nu_T_min": ntmin,
        "nu_T_max": ntmax,
        "p_min": pmin,
        "p_max": pmax,
        "cortes_saturados": sum(1 for r in filas if r["saturado"]),
        "cortes_no_saturados": sum(1 for r in filas
                                   if not r["saturado"]),
        "cortes_con_FM": sum(1 for r in filas
                             if r["num_aristas_FM"] > 0),
        "cortes_sin_FM": sum(1 for r in filas
                             if r["num_aristas_FM"] == 0),
        "discrepancias_T7_1": sum(r["disc_T7_1"] for r in filas),
        "discrepancias_T7_2": sum(r["disc_T7_2"] for r in filas),
        "discrepancias_C7_1": sum(r["disc_C7_1"] for r in filas),
    }


def main():
    autotests = correr_autotests()
    if autotests["fallos"]:
        for f in autotests["detalle_fallos"]:
            print(f"ABORTA (1): autotest {f}", file=sys.stderr)
        return 1

    fallos_int = []
    for nombre, ruta, esperado in (
            ("marco.py", AQUI / "marco.py", HASH_MARCO),
            ("geometria.py", AQUI / "geometria.py", HASH_GEOMETRIA),
            ("exacto.py", AQUI / "exacto.py", HASH_EXACTO),
            ("hipotesis_m3_theta.json", M3_JSON, HASH_M3_JSON),
            ("hipotesis_m3_theta.py", M3_SCRIPT, HASH_M3_SCRIPT),
            ("hipotesis_m4_ancho.json", M4_JSON, HASH_M4_JSON),
            ("hipotesis_m4_ancho.py", M4_SCRIPT, HASH_M4_SCRIPT),
            ("hipotesis_m5_cota.json", M5_JSON, HASH_M5_JSON),
            ("hipotesis_m5_cota.py", M5_SCRIPT, HASH_M5_SCRIPT),
            ("PREREGISTRO_M5_COTA.md", PREREG_M5, HASH_PREREG_M5),
            ("NOTA_M5_COTA.md", NOTA_M5, HASH_NOTA_M5),
            ("hipotesis_m6_holgura.json", M6_JSON, HASH_M6_JSON),
            ("hipotesis_m6_holgura.py", M6_SCRIPT, HASH_M6_SCRIPT),
            ("PREREGISTRO_M6_HOLGURA.md", PREREG_M6, HASH_PREREG_M6),
            ("NOTA_M6_HOLGURA.md", NOTA_M6, HASH_NOTA_M6)):
        actual = sha256_archivo(ruta)
        if actual != esperado:
            fallos_int.append(f"sha256({nombre}) {actual} != {esperado}")
    if not PREREG.is_file():
        print("ABORTA (1): falta PREREGISTRO_M7_CADENAS.md",
              file=sys.stderr)
        return 1
    fuentes = {}
    for fam in FAMILIAS:
        ff = familias()[fam]
        for tipo in ("grafos", "cortes"):
            ruta = ff[tipo]
            if not Path(ruta).is_file():
                print(f"ABORTA (1): falta {_rel(ruta)}",
                      file=sys.stderr)
                return 1
            fuentes.setdefault(fam, {})[tipo] = {
                "ruta": _rel(ruta),
                "sha256": sha256_archivo(ruta),
            }
    fuentes["m3_referencia"] = {
        "json": {"ruta": _rel(M3_JSON), "sha256": HASH_M3_JSON},
        "script": {"ruta": _rel(M3_SCRIPT), "sha256": HASH_M3_SCRIPT},
    }
    fuentes["m4_referencia"] = {
        "json": {"ruta": _rel(M4_JSON), "sha256": HASH_M4_JSON},
        "script": {"ruta": _rel(M4_SCRIPT), "sha256": HASH_M4_SCRIPT},
    }
    fuentes["m5_referencia"] = {
        "json": {"ruta": _rel(M5_JSON), "sha256": HASH_M5_JSON},
        "script": {"ruta": _rel(M5_SCRIPT), "sha256": HASH_M5_SCRIPT},
        "preregistro": {"ruta": _rel(PREREG_M5),
                        "sha256": HASH_PREREG_M5},
        "nota": {"ruta": _rel(NOTA_M5), "sha256": HASH_NOTA_M5},
    }
    fuentes["m6_referencia"] = {
        "json": {"ruta": _rel(M6_JSON), "sha256": HASH_M6_JSON},
        "script": {"ruta": _rel(M6_SCRIPT), "sha256": HASH_M6_SCRIPT},
        "preregistro": {"ruta": _rel(PREREG_M6),
                        "sha256": HASH_PREREG_M6},
        "nota": {"ruta": _rel(NOTA_M6), "sha256": HASH_NOTA_M6},
    }
    sha_prereg = sha256_archivo(PREREG)
    sha_script = sha256_archivo(Path(__file__))
    validaciones_int = {
        "marco_py": {"ruta": _rel(AQUI / "marco.py"),
                     "sha256": sha256_archivo(AQUI / "marco.py"),
                     "esperado": HASH_MARCO},
        "geometria_py": {"ruta": _rel(AQUI / "geometria.py"),
                         "sha256": sha256_archivo(AQUI / "geometria.py"),
                         "esperado": HASH_GEOMETRIA},
        "exacto_py": {"ruta": _rel(AQUI / "exacto.py"),
                      "sha256": sha256_archivo(AQUI / "exacto.py"),
                      "esperado": HASH_EXACTO},
        "m3_json": {"ruta": _rel(M3_JSON), "sha256": HASH_M3_JSON},
        "m3_script": {"ruta": _rel(M3_SCRIPT), "sha256": HASH_M3_SCRIPT},
        "m4_json": {"ruta": _rel(M4_JSON), "sha256": HASH_M4_JSON},
        "m4_script": {"ruta": _rel(M4_SCRIPT), "sha256": HASH_M4_SCRIPT},
        "m5_json": {"ruta": _rel(M5_JSON), "sha256": HASH_M5_JSON},
        "m5_script": {"ruta": _rel(M5_SCRIPT), "sha256": HASH_M5_SCRIPT},
        "preregistro_m5": {"ruta": _rel(PREREG_M5),
                           "sha256": HASH_PREREG_M5},
        "nota_m5": {"ruta": _rel(NOTA_M5), "sha256": HASH_NOTA_M5},
        "m6_json": {"ruta": _rel(M6_JSON), "sha256": HASH_M6_JSON},
        "m6_script": {"ruta": _rel(M6_SCRIPT), "sha256": HASH_M6_SCRIPT},
        "preregistro_m6": {"ruta": _rel(PREREG_M6),
                           "sha256": HASH_PREREG_M6},
        "nota_m6": {"ruta": _rel(NOTA_M6), "sha256": HASH_NOTA_M6},
        "preregistro": {"ruta": _rel(PREREG), "sha256": sha_prereg},
        "script": {"ruta": _rel(Path(__file__)), "sha256": sha_script},
        "fuentes": fuentes,
        "fallos": len(fallos_int),
        "detalle_fallos": fallos_int,
    }
    if fallos_int:
        for f in fallos_int:
            print(f"ABORTA (1): integridad {f}", file=sys.stderr)
        return 1

    m3_data = json.loads(M3_JSON.read_text(encoding="utf-8"))
    m3_rows = {(r["familia"], r["paquete"], r["u"], r["v"]): r
               for r in m3_data["cortes_no_cadena"]}
    m3_vistos = set()
    m4_data = json.loads(M4_JSON.read_text(encoding="utf-8"))
    m4_rows = {(r["familia"], r["paquete"], r["u"], r["v"]): r
               for r in m4_data["cortes_no_cadena"]}
    m4_vistos = set()
    m5_data = json.loads(M5_JSON.read_text(encoding="utf-8"))
    m5_rows = {(r["familia"], r["paquete"], r["u"], r["v"]): r
               for r in m5_data["cortes_no_cadena"]}
    m5_vistos = set()
    m6_data = json.loads(M6_JSON.read_text(encoding="utf-8"))
    m6_rows = {(r["familia"], r["paquete"], r["u"], r["v"]): r
               for r in m6_data["cortes_no_cadena"]}
    m6_vistos = set()

    repro = {
        "paquetes": 0, "cortes": 0, "campos_comparados": 0,
        "por_familia": {}, "fallos": 0, "detalle_fallos": [],
    }
    guarda = {
        "comprobados": 0, "fallos": 0, "por_familia": {},
        "detalle_fallos": [],
    }
    coh_m3 = {
        "cortes_m3": len(m3_rows),
        "cortes_medidos_no_cadena": 0,
        "campos_comparados": 0,
        "discrepancias": 0,
        "por_familia": {},
        "fallos": 0,
        "detalle_fallos": [],
    }
    coh_m4 = {
        "cortes_m4": len(m4_rows),
        "cortes_medidos_no_cadena": 0,
        "campos_comparados": 0,
        "discrepancias": 0,
        "por_familia": {},
        "fallos": 0,
        "detalle_fallos": [],
    }
    coh_m5 = {
        "cortes_m5": len(m5_rows),
        "cortes_medidos_no_cadena": 0,
        "campos_comparados": 0,
        "discrepancias": 0,
        "por_familia": {},
        "fallos": 0,
        "detalle_fallos": [],
    }
    coh_m6 = {
        "cortes_m6": len(m6_rows),
        "cortes_medidos_no_cadena": 0,
        "campos_comparados": 0,
        "discrepancias": 0,
        "por_familia": {},
        "fallos": 0,
        "detalle_fallos": [],
    }
    t71 = {
        "comprobados": 0,
        "cubrimientos_certificados": 0,
        "cortes_saturados": 0,
        "cortes_no_saturados": 0,
        "discrepancias": 0,
        "por_familia": {},
        "detalle_fallos": [],
        "primer_testigo": None,
    }
    t72 = {
        "comprobados": 0,
        "confirmados": 0,
        "discrepancias": 0,
        "caminos_aumentantes_total": 0,
        "caminos_reversos_total": 0,
        "por_familia": {},
        "detalle_fallos": [],
        "primer_testigo": None,
    }
    c71 = {
        "comprobados": 0,
        "igualdades": 0,
        "criterio_M7": 0,
        "aciertos": 0,
        "falsos_positivos": 0,
        "falsos_negativos": 0,
        "discrepancias": 0,
        "por_familia": {},
        "detalle_fallos": [],
        "primer_testigo": None,
    }

    resumen_familia = {}
    resumen_paquetes = []
    cortes_no_cadena = []
    anatomia_kappa = []
    todos_los_cortes = []

    for fam in FAMILIAS:
        graf, cort, _f = cargar_familia(fam)
        gp = graf["paquetes"]
        refs = refs_de_familia(fam, cort, gp)
        filas_fam = []
        campos_fam = 0
        fallos_repro_fam = []
        guarda_ok_fam = 0
        guarda_fallos_fam = 0
        coh3_fam = {
            "cortes_m3": sum(1 for k in m3_rows if k[0] == fam),
            "cortes_medidos_no_cadena": 0,
            "campos_comparados": 0,
            "discrepancias": 0,
        }
        coh4_fam = {
            "cortes_m4": sum(1 for k in m4_rows if k[0] == fam),
            "cortes_medidos_no_cadena": 0,
            "campos_comparados": 0,
            "discrepancias": 0,
        }
        coh5_fam = {
            "cortes_m5": sum(1 for k in m5_rows if k[0] == fam),
            "cortes_medidos_no_cadena": 0,
            "campos_comparados": 0,
            "discrepancias": 0,
        }
        coh6_fam = {
            "cortes_m6": sum(1 for k in m6_rows if k[0] == fam),
            "cortes_medidos_no_cadena": 0,
            "campos_comparados": 0,
            "discrepancias": 0,
        }
        t71_fam = {
            "comprobados": 0,
            "cubrimientos_certificados": 0,
            "cortes_saturados": 0,
            "cortes_no_saturados": 0,
            "discrepancias": 0,
        }
        t72_fam = {
            "comprobados": 0,
            "confirmados": 0,
            "discrepancias": 0,
            "caminos_aumentantes_total": 0,
            "caminos_reversos_total": 0,
        }
        c71_fam = {
            "comprobados": 0,
            "igualdades": 0,
            "criterio_M7": 0,
            "aciertos": 0,
            "falsos_positivos": 0,
            "falsos_negativos": 0,
            "discrepancias": 0,
        }
        ancho2_fam = 0
        for pkg in sorted(gp):
            p = gp[pkg]
            nodos = p["nodos"]
            aristas = aristas_de(p)
            fs, g, aL = cortes_de_paquete(nodos, aristas, Abs(2))
            calc_rows = []
            for f in fs:
                row, salida, _k_e = completar_fila(pkg, f, g, aL, nodos)
                calc_rows.append((row, f, salida))
            ref_rows = refs.get(pkg, [])
            campos_pkg, fallos_pkg = comparar_ref(
                [r for r, _f, _s in calc_rows], ref_rows)
            campos_fam += campos_pkg
            for msg in fallos_pkg:
                fallos_repro_fam.append(f"{fam}:{pkg}: {msg}")
            pkg_cortes = 0
            pkg_cadenas = 0
            pkg_no_cad = 0
            pkg_theta = 0
            pkg_igualdades = 0
            pkg_holguras = []
            pkg_darbs = []
            pkg_kappas = []
            pkg_ps = []
            pkg_saturados = 0
            pkg_no_saturados = 0
            pkg_con_fm = 0
            pkg_disc71 = 0
            pkg_disc72 = 0
            pkg_disc_c71 = 0
            for row, f, salida in calc_rows:
                dag = dag_de_fila(f, salida, g, nodos)
                lam = row["lam"]
                cadena = row["cadena"]
                mu = dag["mu"]
                theta = dag["theta"]
                n_dag = dag["n"]
                total = None
                cert_fallos = []
                if cadena:
                    total = es_orden_total(dag["reach"], n_dag)
                    if total:
                        ancho = 1
                    else:
                        ancho, cert = certificar_ancho(
                            n_dag, dag["reach"])
                        cert_fallos.extend(cert["fallos_cadena"])
                        cert_fallos.extend(cert["fallos_antichain"])
                else:
                    ancho, cert = certificar_ancho(
                        n_dag, dag["reach"])
                    cert_fallos.extend(cert["fallos_cadena"])
                    cert_fallos.extend(cert["fallos_antichain"])
                holgura = mu + 1 - ancho
                en_e = True if (cadena and total) else en_E_M5(
                    n_dag, dag["reach"])
                m = _evaluar_m7(n_dag, dag, ancho)
                fallos71 = list(m["fallos_T7_1"])
                fallos71.extend(cert_fallos)
                if holgura != m["holgura"]:
                    fallos71.append("holgura inconsistente")
                disc71 = len(fallos71)
                fallos72 = list(m["fallos_T7_2"])
                disc72 = len(fallos72)
                igual = (holgura == 0)
                criterio = (m["num_aristas_FM"] == 0
                            and m["p"] == ancho)
                disc_c71 = int(igual != criterio)
                clave = (fam, pkg, row["u"], row["v"])

                t71_fam["comprobados"] += 1
                if m["cubrimiento_ok"]:
                    t71_fam["cubrimientos_certificados"] += 1
                if m["saturado"]:
                    t71_fam["cortes_saturados"] += 1
                else:
                    t71_fam["cortes_no_saturados"] += 1
                if disc71:
                    t71_fam["discrepancias"] += disc71
                    if len(t71["detalle_fallos"]) < 20:
                        t71["detalle_fallos"].append(
                            f"{clave}: " + "; ".join(fallos71))
                    if t71["primer_testigo"] is None:
                        t71["primer_testigo"] = _testigo_corpus(
                            fam, pkg, row, dag, m, ancho, holgura)
                        t71["primer_testigo"]["detalle"] = fallos71
                t72_fam["comprobados"] += 1
                t72_fam["caminos_aumentantes_total"] += m[
                    "caminos_aumentantes"]
                t72_fam["caminos_reversos_total"] += m[
                    "caminos_reversos"]
                if disc72:
                    t72_fam["discrepancias"] += disc72
                    if len(t72["detalle_fallos"]) < 20:
                        t72["detalle_fallos"].append(
                            f"{clave}: " + "; ".join(fallos72))
                    if t72["primer_testigo"] is None:
                        t72["primer_testigo"] = _testigo_corpus(
                            fam, pkg, row, dag, m, ancho, holgura)
                        t72["primer_testigo"]["detalle"] = fallos72
                else:
                    t72_fam["confirmados"] += 1

                c71_fam["comprobados"] += 1
                if igual:
                    c71_fam["igualdades"] += 1
                if criterio:
                    c71_fam["criterio_M7"] += 1
                if igual == criterio:
                    c71_fam["aciertos"] += 1
                else:
                    c71_fam["discrepancias"] += disc_c71
                    if criterio and not igual:
                        c71_fam["falsos_positivos"] += 1
                    else:
                        c71_fam["falsos_negativos"] += 1
                    if len(c71["detalle_fallos"]) < 20:
                        c71["detalle_fallos"].append(
                            f"{clave}: igual={igual} criterio={criterio} "
                            f"F->M={m['num_aristas_FM']} "
                            f"p={m['p']} w={ancho}")
                    if c71["primer_testigo"] is None:
                        c71["primer_testigo"] = _testigo_corpus(
                            fam, pkg, row, dag, m, ancho, holgura)
                        c71["primer_testigo"]["criterio_M7"] = criterio
                        c71["primer_testigo"]["igualdad"] = igual

                if cadena:
                    pkg_cadenas += 1
                else:
                    pkg_no_cad += 1
                    if theta:
                        pkg_theta += 1
                    if ancho == 2:
                        ancho2_fam += 1
                    m3_vistos.add(clave)
                    ref3 = m3_rows.get(clave)
                    coh3_fam["cortes_medidos_no_cadena"] += 1
                    if ref3 is None:
                        coh3_fam["discrepancias"] += 1
                        if len(coh_m3["detalle_fallos"]) < 20:
                            coh_m3["detalle_fallos"].append(
                                f"{clave}: no existe en M3")
                    else:
                        for campo, val in (
                                ("lam", lam), ("mu", mu),
                                ("theta", theta),
                                ("hasse_edges", dag["hasse_edges"])):
                            coh3_fam["campos_comparados"] += 1
                            if ref3[campo] != val:
                                coh3_fam["discrepancias"] += 1
                                if len(coh_m3["detalle_fallos"]) < 20:
                                    coh_m3["detalle_fallos"].append(
                                        f"{clave}.{campo}: "
                                        f"m3={ref3[campo]!r} medido={val!r}")
                    m4_vistos.add(clave)
                    ref4 = m4_rows.get(clave)
                    coh4_fam["cortes_medidos_no_cadena"] += 1
                    if ref4 is None:
                        coh4_fam["discrepancias"] += 1
                        if len(coh_m4["detalle_fallos"]) < 20:
                            coh_m4["detalle_fallos"].append(
                                f"{clave}: no existe en M4")
                    else:
                        for campo, val in (
                                ("lam", lam), ("mu", mu),
                                ("theta", theta), ("ancho", ancho)):
                            coh4_fam["campos_comparados"] += 1
                            if ref4[campo] != val:
                                coh4_fam["discrepancias"] += 1
                                if len(coh_m4["detalle_fallos"]) < 20:
                                    coh_m4["detalle_fallos"].append(
                                        f"{clave}.{campo}: "
                                        f"m4={ref4[campo]!r} medido={val!r}")
                    m5_vistos.add(clave)
                    ref5 = m5_rows.get(clave)
                    coh5_fam["cortes_medidos_no_cadena"] += 1
                    if ref5 is None:
                        coh5_fam["discrepancias"] += 1
                        if len(coh_m5["detalle_fallos"]) < 20:
                            coh_m5["detalle_fallos"].append(
                                f"{clave}: no existe en M5")
                    else:
                        for campo, val in (
                                ("lam", lam), ("mu", mu),
                                ("theta", theta), ("ancho", ancho),
                                ("holgura", holgura), ("en_E_M5", en_e)):
                            coh5_fam["campos_comparados"] += 1
                            if ref5[campo] != val:
                                coh5_fam["discrepancias"] += 1
                                if len(coh_m5["detalle_fallos"]) < 20:
                                    coh_m5["detalle_fallos"].append(
                                        f"{clave}.{campo}: "
                                        f"m5={ref5[campo]!r} medido={val!r}")
                    m6_vistos.add(clave)
                    ref6 = m6_rows.get(clave)
                    coh6_fam["cortes_medidos_no_cadena"] += 1
                    if ref6 is None:
                        coh6_fam["discrepancias"] += 1
                        if len(coh_m6["detalle_fallos"]) < 20:
                            coh_m6["detalle_fallos"].append(
                                f"{clave}: no existe en M6")
                    else:
                        for campo, val in (
                                ("lam", lam), ("mu", mu),
                                ("theta", theta), ("ancho", ancho),
                                ("holgura", holgura),
                                ("nu_T", m["nu_T"]),
                                ("hojas_arb", m["hojas_arb"]),
                                ("holgura_arb", m["holgura_arb"]),
                                ("nu_C", m["nu_C"]),
                                ("kappa", m["kappa"]),
                                ("num_aristas_FM",
                                 m["num_aristas_FM"]),
                                ("pred_T6_2",
                                 m["holgura_arb"] == 0),
                                ("pred_C6_3", igual),
                                ("en_E_M5", en_e)):
                            coh6_fam["campos_comparados"] += 1
                            if ref6[campo] != val:
                                coh6_fam["discrepancias"] += 1
                                if len(coh_m6["detalle_fallos"]) < 20:
                                    coh_m6["detalle_fallos"].append(
                                        f"{clave}.{campo}: "
                                        f"m6={ref6[campo]!r} medido={val!r}")
                    cortes_no_cadena.append({
                        "familia": fam,
                        "paquete": pkg,
                        "u": row["u"],
                        "v": row["v"],
                        "lam": lam,
                        "mu": mu,
                        "theta": theta,
                        "ancho": ancho,
                        "holgura": holgura,
                        "nu_T": m["nu_T"],
                        "hojas_arb": m["hojas_arb"],
                        "holgura_arb": m["holgura_arb"],
                        "nu_C": m["nu_C"],
                        "kappa": m["kappa"],
                        "num_aristas_FM": m["num_aristas_FM"],
                        "pred_T6_2": (m["holgura_arb"] == 0),
                        "pred_C6_3": igual,
                        "en_E_M5": en_e,
                        "p_cubrimiento": m["p"],
                        "brecha_saturacion": m["brecha_saturacion"],
                        "particion_w_saturada": m[
                            "particion_w_saturada"],
                    })
                if m["kappa"] > 0:
                    anatomia_kappa.append({
                        "familia": fam,
                        "paquete": pkg,
                        "u": row["u"],
                        "v": row["v"],
                        "lam": lam,
                        "mu": mu,
                        "theta": theta,
                        "ancho": ancho,
                        "holgura": holgura,
                        "nu_T": m["nu_T"],
                        "hojas_arb": m["hojas_arb"],
                        "holgura_arb": m["holgura_arb"],
                        "nu_C": m["nu_C"],
                        "kappa": m["kappa"],
                        "p_cubrimiento": m["p"],
                        "num_aristas_FM": m["num_aristas_FM"],
                        "en_E_M5": en_e,
                        "caminos_aumentantes": m[
                            "caminos_aumentantes"],
                        "caminos_reversos": m["caminos_reversos"],
                        "saltos_totales": m["saltos_totales"],
                        "caminos_aumentantes_detalle": m[
                            "caminos_aumentantes_detalle"],
                    })
                fila = {
                    "familia": fam,
                    "paquete": pkg,
                    "u": row["u"],
                    "v": row["v"],
                    "lam": lam,
                    "cadena": cadena,
                    "mu": mu,
                    "theta": theta,
                    "ancho": ancho,
                    "holgura": holgura,
                    "nu_T": m["nu_T"],
                    "nu_C": m["nu_C"],
                    "hojas_arb": m["hojas_arb"],
                    "holgura_arb": m["holgura_arb"],
                    "kappa": m["kappa"],
                    "p": m["p"],
                    "saturado": m["saturado"],
                    "num_aristas_FM": m["num_aristas_FM"],
                    "en_E_M5": en_e,
                    "disc_T7_1": disc71,
                    "disc_T7_2": disc72,
                    "disc_C7_1": disc_c71,
                }
                filas_fam.append(fila)
                todos_los_cortes.append(fila)
                guarda["comprobados"] += 1
                if dag["guarda_ok"]:
                    guarda_ok_fam += 1
                else:
                    guarda_fallos_fam += 1
                    if len(guarda["detalle_fallos"]) < 20:
                        guarda["detalle_fallos"].append(
                            f"{clave}: fuentes={dag['fuentes_d']} "
                            f"sumideros={dag['sumideros_d']}")
                pkg_cortes += 1
                pkg_holguras.append(holgura)
                pkg_darbs.append(m["holgura_arb"])
                pkg_kappas.append(m["kappa"])
                pkg_ps.append(m["p"])
                pkg_saturados += int(m["saturado"])
                pkg_no_saturados += int(not m["saturado"])
                pkg_igualdades += int(igual)
                pkg_con_fm += int(m["num_aristas_FM"] > 0)
                pkg_disc71 += disc71
                pkg_disc72 += disc72
                pkg_disc_c71 += disc_c71
            resumen_paquetes.append({
                "familia": fam,
                "paquete": pkg,
                "cortes": pkg_cortes,
                "cadenas": pkg_cadenas,
                "no_cadenas": pkg_no_cad,
                "theta": pkg_theta,
                "igualdades": pkg_igualdades,
                "holgura_min": min(pkg_holguras) if pkg_holguras else None,
                "holgura_max": max(pkg_holguras) if pkg_holguras else None,
                "holgura_arb_min": min(pkg_darbs) if pkg_darbs else None,
                "holgura_arb_max": max(pkg_darbs) if pkg_darbs else None,
                "kappa_min": min(pkg_kappas) if pkg_kappas else None,
                "kappa_max": max(pkg_kappas) if pkg_kappas else None,
                "p_min": min(pkg_ps) if pkg_ps else None,
                "p_max": max(pkg_ps) if pkg_ps else None,
                "cortes_saturados": pkg_saturados,
                "cortes_no_saturados": pkg_no_saturados,
                "cortes_con_FM": pkg_con_fm,
                "discrepancias_T7_1": pkg_disc71,
                "discrepancias_T7_2": pkg_disc72,
                "discrepancias_C7_1": pkg_disc_c71,
            })
        esperado = EXPECTED_FAMILIA[fam]
        if len(gp) != esperado["paquetes"]:
            fallos_repro_fam.append(
                f"paquetes {len(gp)} != {esperado['paquetes']}")
        if len(filas_fam) != esperado["cortes"]:
            fallos_repro_fam.append(
                f"cortes {len(filas_fam)} != {esperado['cortes']}")
        repro["por_familia"][fam] = {
            "paquetes": len(gp),
            "cortes": len(filas_fam),
            "campos_comparados": campos_fam,
            "discrepancias": len(fallos_repro_fam),
        }
        repro["paquetes"] += len(gp)
        repro["cortes"] += len(filas_fam)
        repro["campos_comparados"] += campos_fam
        repro["detalle_fallos"].extend(fallos_repro_fam[:20])
        repro["fallos"] += len(fallos_repro_fam)

        guarda["por_familia"][fam] = {
            "comprobados": guarda_ok_fam + guarda_fallos_fam,
            "fallos": guarda_fallos_fam,
        }
        guarda["fallos"] += guarda_fallos_fam

        coh_m3["por_familia"][fam] = coh3_fam
        coh_m3["cortes_medidos_no_cadena"] += coh3_fam[
            "cortes_medidos_no_cadena"]
        coh_m3["campos_comparados"] += coh3_fam["campos_comparados"]
        coh_m3["discrepancias"] += coh3_fam["discrepancias"]
        coh_m3["fallos"] += coh3_fam["discrepancias"]

        coh_m4["por_familia"][fam] = coh4_fam
        coh_m4["cortes_medidos_no_cadena"] += coh4_fam[
            "cortes_medidos_no_cadena"]
        coh_m4["campos_comparados"] += coh4_fam["campos_comparados"]
        coh_m4["discrepancias"] += coh4_fam["discrepancias"]
        coh_m4["fallos"] += coh4_fam["discrepancias"]

        coh_m5["por_familia"][fam] = coh5_fam
        coh_m5["cortes_medidos_no_cadena"] += coh5_fam[
            "cortes_medidos_no_cadena"]
        coh_m5["campos_comparados"] += coh5_fam["campos_comparados"]
        coh_m5["discrepancias"] += coh5_fam["discrepancias"]
        coh_m5["fallos"] += coh5_fam["discrepancias"]

        coh_m6["por_familia"][fam] = coh6_fam
        coh_m6["cortes_medidos_no_cadena"] += coh6_fam[
            "cortes_medidos_no_cadena"]
        coh_m6["campos_comparados"] += coh6_fam["campos_comparados"]
        coh_m6["discrepancias"] += coh6_fam["discrepancias"]
        coh_m6["fallos"] += coh6_fam["discrepancias"]

        t71["por_familia"][fam] = t71_fam
        for k in ("comprobados", "cubrimientos_certificados",
                  "cortes_saturados", "cortes_no_saturados",
                  "discrepancias"):
            t71[k] += t71_fam[k]
        t72["por_familia"][fam] = t72_fam
        for k in ("comprobados", "confirmados", "discrepancias",
                  "caminos_aumentantes_total",
                  "caminos_reversos_total"):
            t72[k] += t72_fam[k]
        c71["por_familia"][fam] = c71_fam
        for k in ("comprobados", "igualdades", "criterio_M7", "aciertos",
                  "falsos_positivos", "falsos_negativos",
                  "discrepancias"):
            c71[k] += c71_fam[k]
        resumen_familia[fam] = resumen_bloque_m7(filas_fam, len(gp))

    if repro["paquetes"] != EXPECTED_TOTAL["paquetes"]:
        repro["detalle_fallos"].append(
            f"paquetes totales {repro['paquetes']} != "
            f"{EXPECTED_TOTAL['paquetes']}")
        repro["fallos"] += 1
    if repro["cortes"] != EXPECTED_TOTAL["cortes"]:
        repro["detalle_fallos"].append(
            f"cortes totales {repro['cortes']} != "
            f"{EXPECTED_TOTAL['cortes']}")
        repro["fallos"] += 1

    for nombre, rows, vistos, coh in (
            ("M3", m3_rows, m3_vistos, coh_m3),
            ("M4", m4_rows, m4_vistos, coh_m4),
            ("M5", m5_rows, m5_vistos, coh_m5),
            ("M6", m6_rows, m6_vistos, coh_m6)):
        for clave in sorted(set(rows) - vistos):
            coh["discrepancias"] += 1
            coh["fallos"] += 1
            if len(coh["detalle_fallos"]) < 20:
                coh["detalle_fallos"].append(
                    f"{clave}: falta en medido ({nombre})")
        if len(vistos) != len(rows):
            coh["discrepancias"] += 1
            coh["fallos"] += 1
            coh["detalle_fallos"].append(
                f"claves {nombre} vistas {len(vistos)} != {len(rows)}")

    resumen_corpus = resumen_bloque_m7(
        todos_los_cortes, EXPECTED_TOTAL["paquetes"])

    for campo in ("cortes", "cadenas", "no_cadenas", "theta", "igualdades",
                  "holgura_min", "holgura_max"):
        if resumen_corpus[campo] != m5_data["resumen_corpus"][campo]:
            coh_m5["discrepancias"] += 1
            coh_m5["fallos"] += 1
            coh_m5["detalle_fallos"].append(
                f"agregado.{campo}: medido={resumen_corpus[campo]} "
                f"m5={m5_data['resumen_corpus'][campo]}")
    for fam in FAMILIAS:
        for campo in ("cortes", "cadenas", "no_cadenas", "theta",
                      "igualdades", "holgura_min", "holgura_max"):
            if (resumen_familia[fam][campo]
                    != m5_data["resumen_familia"][fam][campo]):
                coh_m5["discrepancias"] += 1
                coh_m5["fallos"] += 1
                coh_m5["detalle_fallos"].append(
                    f"{fam}.{campo}: medido={resumen_familia[fam][campo]} "
                    f"m5={m5_data['resumen_familia'][fam][campo]}")

    ancho2_global = sum(1 for r in todos_los_cortes
                        if not r["cadena"] and r["ancho"] == 2)
    ancho2_familia = {
        fam: sum(1 for r in todos_los_cortes
                 if r["familia"] == fam and not r["cadena"]
                 and r["ancho"] == 2)
        for fam in FAMILIAS
    }
    for campo in ("cortes", "no_cadenas", "theta"):
        if resumen_corpus[campo] != m4_data["resumen_corpus"][campo]:
            coh_m4["discrepancias"] += 1
            coh_m4["fallos"] += 1
            coh_m4["detalle_fallos"].append(
                f"agregado.{campo}: medido={resumen_corpus[campo]} "
                f"m4={m4_data['resumen_corpus'][campo]}")
    if ancho2_global != m4_data["resumen_corpus"]["ancho2"]:
        coh_m4["discrepancias"] += 1
        coh_m4["fallos"] += 1
        coh_m4["detalle_fallos"].append(
            f"agregado.ancho2: medido={ancho2_global} "
            f"m4={m4_data['resumen_corpus']['ancho2']}")
    for fam in FAMILIAS:
        for campo in ("cortes", "no_cadenas", "theta"):
            if (resumen_familia[fam][campo]
                    != m4_data["resumen_familia"][fam][campo]):
                coh_m4["discrepancias"] += 1
                coh_m4["fallos"] += 1
                coh_m4["detalle_fallos"].append(
                    f"{fam}.{campo}: medido={resumen_familia[fam][campo]} "
                    f"m4={m4_data['resumen_familia'][fam][campo]}")
        if ancho2_familia[fam] != m4_data["resumen_familia"][fam]["ancho2"]:
            coh_m4["discrepancias"] += 1
            coh_m4["fallos"] += 1
            coh_m4["detalle_fallos"].append(
                f"{fam}.ancho2: medido={ancho2_familia[fam]} "
                f"m4={m4_data['resumen_familia'][fam]['ancho2']}")
    for campo in ("cortes", "no_cadenas", "theta"):
        if resumen_corpus[campo] != m3_data["resumen_corpus"][campo]:
            coh_m3["discrepancias"] += 1
            coh_m3["fallos"] += 1
            coh_m3["detalle_fallos"].append(
                f"agregado.{campo}: medido={resumen_corpus[campo]} "
                f"m3={m3_data['resumen_corpus'][campo]}")
    for fam in FAMILIAS:
        for campo in ("cortes", "no_cadenas", "theta"):
            if (resumen_familia[fam][campo]
                    != m3_data["resumen_familia"][fam][campo]):
                coh_m3["discrepancias"] += 1
                coh_m3["fallos"] += 1
                coh_m3["detalle_fallos"].append(
                    f"{fam}.{campo}: medido={resumen_familia[fam][campo]} "
                    f"m3={m3_data['resumen_familia'][fam][campo]}")

    campos_m6_agg = (
        "cortes", "cadenas", "no_cadenas", "theta", "igualdades",
        "holgura_min", "holgura_max", "holgura_arb_min",
        "holgura_arb_max", "kappa_min", "kappa_max", "nu_T_min",
        "nu_T_max", "cortes_con_FM", "cortes_sin_FM")
    for campo in campos_m6_agg:
        if resumen_corpus[campo] != m6_data["resumen_corpus"][campo]:
            coh_m6["discrepancias"] += 1
            coh_m6["fallos"] += 1
            coh_m6["detalle_fallos"].append(
                f"agregado.{campo}: medido={resumen_corpus[campo]} "
                f"m6={m6_data['resumen_corpus'][campo]}")
    for fam in FAMILIAS:
        for campo in campos_m6_agg:
            if (resumen_familia[fam][campo]
                    != m6_data["resumen_familia"][fam][campo]):
                coh_m6["discrepancias"] += 1
                coh_m6["fallos"] += 1
                coh_m6["detalle_fallos"].append(
                    f"{fam}.{campo}: medido={resumen_familia[fam][campo]} "
                    f"m6={m6_data['resumen_familia'][fam][campo]}")

    dags_n5 = enumerar_dags_n7(5)
    m6_n5 = m6_data["validaciones"]["dags_n5"]
    if dags_n5["dags_validos"] != m6_n5["dags_validos"]:
        print(
            f"ABORTA (1): coherencia n<=5 dags_validos "
            f"{dags_n5['dags_validos']} != M6 {m6_n5['dags_validos']}",
            file=sys.stderr)
        return 1
    if dags_n5["igualdades"] != m6_n5["igualdades"]:
        print(
            f"ABORTA (1): coherencia n<=5 igualdades "
            f"{dags_n5['igualdades']} != M6 {m6_n5['igualdades']}",
            file=sys.stderr)
        return 1
    if dags_n5["coherencia_m6"]["discrepancias_nu_T_kappa"] != 0:
        print(
            "ABORTA (1): coherencia n<=5 nu_T/kappa con M6",
            file=sys.stderr)
        return 1
    for n_txt, per_n in dags_n5["por_n"].items():
        m6_per_n = m6_n5["por_n"].get(n_txt)
        if m6_per_n is None:
            print(f"ABORTA (1): falta por_n {n_txt} en M6",
                  file=sys.stderr)
            return 1
        for campo in ("dags_examinados", "dags_aciclicos", "dags_validos",
                      "igualdades"):
            if per_n[campo] != m6_per_n[campo]:
                print(
                    f"ABORTA (1): coherencia n={n_txt} {campo} "
                    f"{per_n[campo]} != M6 {m6_per_n[campo]}",
                    file=sys.stderr)
                return 1

    cortes_no_cadena.sort(
        key=lambda r: (r["familia"], r["paquete"], r["u"], r["v"]))
    anatomia_kappa.sort(
        key=lambda r: (r["familia"], r["paquete"], r["u"], r["v"]))
    resumen_paquetes.sort(key=lambda r: (r["familia"], r["paquete"]))

    ver_t71_corpus = ("IDENTIDAD_VERIFICADA"
                      if t71["discrepancias"] == 0 else "REFUTADA")
    ver_t71_n5 = ("IDENTIDAD_VERIFICADA"
                  if dags_n5["discrepancias_T7_1"] == 0 else "REFUTADA")
    ver_t72_corpus = ("IDENTIDAD_VERIFICADA"
                      if t72["discrepancias"] == 0 else "REFUTADA")
    ver_t72_n5 = ("IDENTIDAD_VERIFICADA"
                  if dags_n5["discrepancias_T7_2"] == 0 else "REFUTADA")
    ver_c71_corpus = ("CONFIRMADA"
                      if c71["discrepancias"] == 0 else "REFUTADA")
    ver_c71_n5 = ("CONFIRMADA"
                  if (dags_n5["discrepancias_C7_1"] == 0
                      and dags_n5["falsos_positivos"] == 0
                      and dags_n5["falsos_negativos"] == 0)
                  else "REFUTADA")

    t71_corpus = {
        "enunciado": ("En los 6,775 cortes sellados se cumplen "
                      "p=n-nu_T, cubrimiento certificado por caminos "
                      "saturados, nu_T=nu_C si y solo si p=w, y "
                      "p-w=kappa, p=L*"),
        "cortes": t71["comprobados"],
        "cubrimientos_certificados": t71["cubrimientos_certificados"],
        "cortes_saturados": t71["cortes_saturados"],
        "cortes_no_saturados": t71["cortes_no_saturados"],
        "discrepancias": t71["discrepancias"],
        "veredicto": ver_t71_corpus,
        "primer_testigo": t71["primer_testigo"],
    }
    t72_corpus = {
        "enunciado": ("En los 6,775 cortes sellados, con X=M_T delta M_C, "
                      "|A+|-|A-|=kappa, |A+|>=kappa, (kappa>0) equivale a "
                      "|A+|>0 y cada camino de A+ contiene un salto"),
        "cortes": t72["comprobados"],
        "confirmados": t72["confirmados"],
        "discrepancias": t72["discrepancias"],
        "caminos_aumentantes_total": t72[
            "caminos_aumentantes_total"],
        "caminos_reversos_total": t72["caminos_reversos_total"],
        "veredicto": ver_t72_corpus,
        "primer_testigo": t72["primer_testigo"],
    }
    c71_corpus = {
        "enunciado": ("En los 6,775 cortes sellados, delta=0 si y solo si "
                      "no hay aristas bifurcacion->fusion y p=w"),
        "cortes": c71["comprobados"],
        "igualdades": c71["igualdades"],
        "criterio_M7": c71["criterio_M7"],
        "aciertos": c71["aciertos"],
        "falsos_positivos": c71["falsos_positivos"],
        "falsos_negativos": c71["falsos_negativos"],
        "discrepancias": c71["discrepancias"],
        "veredicto": ver_c71_corpus,
        "primer_testigo": c71["primer_testigo"],
    }
    t71_n5 = {
        "enunciado": ("En todos los DAGs simples etiquetados con 1 <= n <= 5 "
                      "vertices y fuente y sumidero unicos, con H su "
                      "reduccion transitiva, se cumple T7.1"),
        "dags_validos": dags_n5["dags_validos"],
        "cubrimientos_certificados": dags_n5[
            "cubrimientos_certificados"],
        "cortes_saturados": dags_n5["cortes_saturados"],
        "cortes_no_saturados": dags_n5["cortes_no_saturados"],
        "discrepancias": dags_n5["discrepancias_T7_1"],
        "veredicto": ver_t71_n5,
        "primer_testigo": dags_n5["primer_testigo_T7_1"],
        "por_n": dags_n5["por_n"],
    }
    t72_n5 = {
        "enunciado": ("En todos los DAGs simples etiquetados con 1 <= n <= 5 "
                      "vertices y fuente y sumidero unicos, con H su "
                      "reduccion transitiva, se cumple T7.2"),
        "dags_validos": dags_n5["dags_validos"],
        "confirmados": dags_n5["confirmados_T7_2"],
        "discrepancias": dags_n5["discrepancias_T7_2"],
        "caminos_aumentantes_total": dags_n5[
            "caminos_aumentantes_total"],
        "caminos_reversos_total": dags_n5["caminos_reversos_total"],
        "veredicto": ver_t72_n5,
        "primer_testigo": dags_n5["primer_testigo_T7_2"],
    }
    c71_n5 = {
        "enunciado": ("En todos los DAGs simples etiquetados con 1 <= n <= 5 "
                      "vertices y fuente y sumidero unicos, con H su "
                      "reduccion transitiva, delta=0 si y solo si no hay "
                      "aristas bifurcacion->fusion y p=w"),
        "dags_validos": dags_n5["dags_validos"],
        "igualdades": dags_n5["igualdades"],
        "criterio_M7": dags_n5["criterio_M7"],
        "aciertos": dags_n5["aciertos_C7_1"],
        "falsos_positivos": dags_n5["falsos_positivos"],
        "falsos_negativos": dags_n5["falsos_negativos"],
        "discrepancias": dags_n5["discrepancias_C7_1"],
        "veredicto": ver_c71_n5,
        "primer_testigo": dags_n5["primer_testigo_C7_1"],
    }

    salida = {
        "experimento": ("M7 cadenas: nu_T = nu_C via particiones en "
                        "cadenas saturadas y anatomia de kappa"),
        "definicion": (
            "Para DAG simple H con fuente y sumidero unicos, lambda=|V(H)|, "
            "mu(H)=|E(H)|-(lambda-1), w(P(H)) ancho; nu_T emparejamiento "
            "maximo de B_T(H) (aristas de Hasse), nu_C emparejamiento "
            "maximo de B_C(H) (comparabilidad), L*=n-nu_T, delta_arb=mu+1-L*, "
            "kappa=nu_C-nu_T, delta=mu+1-w; p(H)=minimo numero de caminos "
            "saturados que particionan V(H); M_T, M_C deterministas; "
            "X=M_T delta M_C; A+ y A- caminos alternantes con una arista "
            "mas de M_C o de M_T; salto = arista de M_C no Hasse. Arista "
            "F->M: arista de Hasse v->u con outdeg(v)>=2 e indeg(u)>=2."),
        "preregistro": {"ruta": _rel(PREREG), "sha256": sha_prereg},
        "fuentes": fuentes,
        "compuerta": "|C|>=2",
        "sha256_script": sha_script,
        "validaciones": {
            "integridad": validaciones_int,
            "reproduccion": repro,
            "coherencia_m3": coh_m3,
            "coherencia_m4": coh_m4,
            "coherencia_m5": coh_m5,
            "coherencia_m6": coh_m6,
            "guarda_lema_1": guarda,
            "T7_1_corpus": dict(t71, fallos=t71["discrepancias"]),
            "T7_2_corpus": dict(t72, fallos=t72["discrepancias"]),
            "C7_1_corpus": dict(c71, fallos=c71["discrepancias"]),
            "dags_n5": dict(
                dags_n5,
                fallos=(dags_n5["discrepancias_T7_1"]
                        + dags_n5["discrepancias_T7_2"]
                        + dags_n5["discrepancias_C7_1"])),
            "autotests": autotests,
            "determinismo": {
                "floats": 0,
                "rutas_absolutas": 0,
                "sin_reloj": True,
                "fallos": 0,
            },
        },
        "resumen_corpus": resumen_corpus,
        "resumen_familia": resumen_familia,
        "resumen_paquetes": resumen_paquetes,
        "cortes_no_cadena": cortes_no_cadena,
        "anatomia_kappa": anatomia_kappa,
        "T7_1_CORPUS": t71_corpus,
        "T7_1_DAGS_N5": t71_n5,
        "T7_2_CORPUS": t72_corpus,
        "T7_2_DAGS_N5": t72_n5,
        "C7_1_CORPUS": c71_corpus,
        "C7_1_DAGS_N5": c71_n5,
        "veredictos": {
            "T7_1_CORPUS": ver_t71_corpus,
            "T7_1_DAGS_N5": ver_t71_n5,
            "T7_2_CORPUS": ver_t72_corpus,
            "T7_2_DAGS_N5": ver_t72_n5,
            "C7_1_CORPUS": ver_c71_corpus,
            "C7_1_DAGS_N5": ver_c71_n5,
        },
        "conteos_globales": {
            "paquetes": EXPECTED_TOTAL["paquetes"],
            "cortes": EXPECTED_TOTAL["cortes"],
            "cadenas": resumen_corpus["cadenas"],
            "no_cadenas": resumen_corpus["no_cadenas"],
            "theta": resumen_corpus["theta"],
            "igualdades": resumen_corpus["igualdades"],
            "holgura_min": resumen_corpus["holgura_min"],
            "holgura_max": resumen_corpus["holgura_max"],
            "holgura_arb_min": resumen_corpus["holgura_arb_min"],
            "holgura_arb_max": resumen_corpus["holgura_arb_max"],
            "kappa_min": resumen_corpus["kappa_min"],
            "kappa_max": resumen_corpus["kappa_max"],
            "nu_T_min": resumen_corpus["nu_T_min"],
            "nu_T_max": resumen_corpus["nu_T_max"],
            "p_min": resumen_corpus["p_min"],
            "p_max": resumen_corpus["p_max"],
            "cortes_saturados": resumen_corpus["cortes_saturados"],
            "cortes_no_saturados": resumen_corpus[
                "cortes_no_saturados"],
            "cortes_con_FM": resumen_corpus["cortes_con_FM"],
            "cortes_sin_FM": resumen_corpus["cortes_sin_FM"],
            "discrepancias_T7_1": t71["discrepancias"],
            "discrepancias_T7_2": t72["discrepancias"],
            "discrepancias_C7_1": c71["discrepancias"],
            "paquetes_por_familia": {
                fam: resumen_familia[fam]["paquetes"] for fam in FAMILIAS},
            "cortes_por_familia": {
                fam: resumen_familia[fam]["cortes"] for fam in FAMILIAS},
            "no_cadenas_por_familia": {
                fam: resumen_familia[fam]["no_cadenas"] for fam in FAMILIAS},
            "theta_por_familia": {
                fam: resumen_familia[fam]["theta"] for fam in FAMILIAS},
            "igualdades_por_familia": {
                fam: resumen_familia[fam]["igualdades"]
                for fam in FAMILIAS},
            "cortes_con_FM_por_familia": {
                fam: resumen_familia[fam]["cortes_con_FM"]
                for fam in FAMILIAS},
        },
    }

    val_fallos = (validaciones_int["fallos"] + repro["fallos"]
                  + coh_m3["fallos"] + coh_m4["fallos"]
                  + coh_m5["fallos"] + coh_m6["fallos"]
                  + guarda["fallos"] + autotests["fallos"])
    if val_fallos:
        print(f"ABORTA (1): validaciones con {val_fallos} fallos",
              file=sys.stderr)
        for nombre, det in (
                ("reproduccion", repro["detalle_fallos"]),
                ("coherencia_m3", coh_m3["detalle_fallos"]),
                ("coherencia_m4", coh_m4["detalle_fallos"]),
                ("coherencia_m5", coh_m5["detalle_fallos"]),
                ("coherencia_m6", coh_m6["detalle_fallos"]),
                ("guarda_lema_1", guarda["detalle_fallos"]),
                ("autotests", autotests["detalle_fallos"])):
            for msg in det[:20]:
                print(f"  {nombre}: {msg}", file=sys.stderr)
        return 1
    if _contar_floats(salida) != 0:
        print("ABORTA (1): float en salida", file=sys.stderr)
        return 1
    if _contar_absolutas(salida) != 0:
        print("ABORTA (1): ruta absoluta en salida", file=sys.stderr)
        return 1
    salida["validaciones"]["determinismo"]["floats"] = _contar_floats(
        salida)
    salida["validaciones"]["determinismo"]["rutas_absolutas"] = (
        _contar_absolutas(salida))
    if (salida["validaciones"]["determinismo"]["floats"] != 0
            or salida["validaciones"]["determinismo"]["rutas_absolutas"]
            != 0):
        print("ABORTA (1): custodia de salida", file=sys.stderr)
        return 1

    SALIDA.write_text(
        json.dumps(salida, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(f"veredictos: T7_1_corpus={ver_t71_corpus} "
          f"T7_1_n5={ver_t71_n5} T7_2_corpus={ver_t72_corpus} "
          f"T7_2_n5={ver_t72_n5} C7_1_corpus={ver_c71_corpus} "
          f"C7_1_n5={ver_c71_n5}")
    print(f"cortes={resumen_corpus['cortes']} "
          f"igualdades={resumen_corpus['igualdades']} "
          f"saturados={resumen_corpus['cortes_saturados']} "
          f"no_saturados={resumen_corpus['cortes_no_saturados']} "
          f"kappa_min={resumen_corpus['kappa_min']} "
          f"kappa_max={resumen_corpus['kappa_max']} "
          f"p_min={resumen_corpus['p_min']} "
          f"p_max={resumen_corpus['p_max']} "
          f"discrepancias_T71={t71['discrepancias']} "
          f"T72={t72['discrepancias']} "
          f"C71={c71['discrepancias']} "
          f"anatomia_kappa={len(anatomia_kappa)}")
    print(f"dags_n5: validos={dags_n5['dags_validos']} "
          f"disc_T71={dags_n5['discrepancias_T7_1']} "
          f"disc_T72={dags_n5['discrepancias_T7_2']} "
          f"disc_C71={dags_n5['discrepancias_C7_1']} "
          f"igualdades={dags_n5['igualdades']} "
          f"criterio={dags_n5['criterio_M7']} "
          f"fp={dags_n5['falsos_positivos']} "
          f"fn={dags_n5['falsos_negativos']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
