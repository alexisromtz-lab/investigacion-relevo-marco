#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M6 holgura: descomposicion exacta delta = delta_arb + kappa.

Ejecuta el contrato congelado en `PREREGISTRO_M6_HOLGURA.md` sobre las tres
familias selladas de `marco.familias()` y sobre la enumeracion exhaustiva de
DAGs simples etiquetados con 1 <= n <= 5 vertices.

Para cada corte reconstruye H (reduccion transitiva de D=Cond(L-e)), mide
nu_T (emparejamiento maximo de Hasse), nu_C (emparejamiento maximo de
comparabilidad), L* (hojas de una arborescencia generadora minima), las
holguras delta_arb y kappa, y las aristas bifurcacion->fusion. Contrasta las
identidades T6.1, la caracterizacion T6.2 y el criterio de igualdad C6.3.

Solo int; cero float, cero red, cero reloj, cero rutas absolutas locales.
Salida determinista byte a byte. RC 1 = fallo de custodia, integridad,
reproduccion, coherencia, guarda o autotest (sin escribir artefacto).
"""
import hashlib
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
from marco import (  # noqa: E402
    Abs,
    _rel,
    aristas_de,
    cargar_familia,
    cortes_de_paquete,
    familias,
)

PREREG = AQUI / "PREREGISTRO_M6_HOLGURA.md"
SALIDA = AQUI / "hipotesis_m6_holgura.json"
M3_JSON = AQUI / "hipotesis_m3_theta.json"
M3_SCRIPT = AQUI / "hipotesis_m3_theta.py"
M4_JSON = AQUI / "hipotesis_m4_ancho.json"
M4_SCRIPT = AQUI / "hipotesis_m4_ancho.py"
M5_JSON = AQUI / "hipotesis_m5_cota.json"
M5_SCRIPT = AQUI / "hipotesis_m5_cota.py"
PREREG_M5 = AQUI / "PREREGISTRO_M5_COTA.md"
NOTA_M5 = AQUI / "NOTA_M5_COTA.md"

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
HASH_PREREG_M6 = "acd8156b27490e854ded6479114caa20126c7f2695f86cf01f335ae1aeca886e"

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


def _evaluar_hasse(n, dag, ancho):
    """Mide nu_T, nu_C, L*, delta_arb, kappa, aristas F->M y certifica.

    Construye una arborescencia generadora extendiendo un emparejamiento
    maximo de B_T(H) y verifica que tiene exactamente n - nu_T hojas. Por el
    teorema T6.1 esto certifica L* = n - nu_T (cota inferior por el
    emparejamiento y superior por la arborescencia construida).
    """
    hasse = dag["hasse_edges_idx"]
    out_deg = dag["outdeg_h"]
    in_deg = dag["indeg_h"]
    adj_t = [[] for _ in range(n)]
    inn = [[] for _ in range(n)]
    for a, b in hasse:
        adj_t[a].append(b)
        inn[b].append(a)
    nu_t, _par_u, par_v = max_matching(n, adj_t)
    adj_c = _adj_comparabilidad(n, dag["reach"])
    nu_c, _par_cu, _par_cv = max_matching(n, adj_c)

    fuente = dag["fuentes_d_idx"][0]
    out_arb = [[] for _ in range(n)]
    arbo_ok = True
    for v in range(n):
        if v == fuente:
            if par_v[v] != -1:
                arbo_ok = False
            continue
        if par_v[v] != -1:
            p = par_v[v]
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
    # Cada v != fuente tiene exactamente una arista entrante asignada; el DAG
    # ya es aciclico y con fuente unica, por lo que la arborescencia es valida.
    if sum(len(x) for x in out_arb) != n - 1:
        arbo_ok = False

    num_fm = 0
    for a, b in hasse:
        if out_deg[a] >= 2 and in_deg[b] >= 2:
            num_fm += 1
    mu = dag["mu"]
    hojas_arb = n - nu_t
    holgura_arb = mu + 1 - hojas_arb
    kappa = nu_c - nu_t
    holgura = mu + 1 - ancho
    fallos = []
    if not arbo_ok:
        fallos.append("arborescencia certificada invalida")
    if hojas_arb != n - nu_t:
        fallos.append("L* != n - nu_T")
    if nu_c - nu_t != hojas_arb - ancho:
        fallos.append("kappa != L* - w")
    if n - nu_c != ancho:
        fallos.append("w != n - nu_C")
    if holgura != holgura_arb + kappa:
        fallos.append("delta != delta_arb + kappa")
    if holgura_arb < 0:
        fallos.append("delta_arb < 0")
    if kappa < 0:
        fallos.append("kappa < 0")
    if nu_t > nu_c:
        fallos.append("nu_T > nu_C")
    if nu_c > n - 1:
        fallos.append("nu_C > n-1")
    if ancho < 1:
        fallos.append("w < 1")
    return {
        "nu_T": nu_t,
        "nu_C": nu_c,
        "hojas_arb": hojas_arb,
        "holgura_arb": holgura_arb,
        "kappa": kappa,
        "holgura": holgura,
        "num_aristas_FM": num_fm,
        "arborescencia_ok": arbo_ok,
        "fallos_T6_1": fallos,
    }


def _testigo(fam, pkg, row, dag, m, ancho, holgura):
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
        "num_aristas_FM": m["num_aristas_FM"],
        "hojas": m["hojas_arb"],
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
                         "num_aristas_FM": 0},
        },
        {
            "nombre": "cadena_5_vertices",
            "n": 5,
            "aristas": [(0, 1), (1, 2), (2, 3), (3, 4)],
            "esperado": {"ancho": 1, "mu": 0, "holgura": 0,
                         "en_E_M5": True, "nu_T": 4, "hojas_arb": 1,
                         "holgura_arb": 0, "nu_C": 4, "kappa": 0,
                         "num_aristas_FM": 0},
        },
        {
            "nombre": "cadena_con_arco_transitivo",
            "n": 4,
            "aristas": [(0, 1), (1, 2), (2, 3), (0, 3)],
            "esperado": {"ancho": 1, "mu": 0, "holgura": 0,
                         "en_E_M5": True, "nu_T": 3, "hojas_arb": 1,
                         "holgura_arb": 0, "nu_C": 3, "kappa": 0,
                         "num_aristas_FM": 0},
        },
        {
            "nombre": "diamante",
            "n": 4,
            "aristas": [(0, 1), (0, 2), (1, 3), (2, 3)],
            "esperado": {"ancho": 2, "mu": 1, "holgura": 0,
                         "en_E_M5": True, "nu_T": 2, "hojas_arb": 2,
                         "holgura_arb": 0, "nu_C": 2, "kappa": 0,
                         "num_aristas_FM": 0},
        },
        {
            "nombre": "theta_5_bloques",
            "n": 5,
            "aristas": [(0, 1), (1, 2), (1, 3), (2, 4), (3, 4)],
            "esperado": {"ancho": 2, "mu": 1, "holgura": 0,
                         "en_E_M5": True, "nu_T": 3, "hojas_arb": 2,
                         "holgura_arb": 0, "nu_C": 3, "kappa": 0,
                         "num_aristas_FM": 0},
        },
        {
            "nombre": "abanico_3_ramas",
            "n": 5,
            "aristas": [(0, 1), (0, 2), (0, 3),
                        (1, 4), (2, 4), (3, 4)],
            "esperado": {"ancho": 3, "mu": 2, "holgura": 0,
                         "en_E_M5": True, "nu_T": 2, "hojas_arb": 3,
                         "holgura_arb": 0, "nu_C": 2, "kappa": 0,
                         "num_aristas_FM": 0},
        },
        {
            "nombre": "diamante_con_tallo_serie_cadena",
            "n": 5,
            "aristas": [(0, 1), (1, 2), (1, 3),
                        (2, 4), (3, 4)],
            "esperado": {"ancho": 2, "mu": 1, "holgura": 0,
                         "en_E_M5": True, "nu_T": 3, "hojas_arb": 2,
                         "holgura_arb": 0, "nu_C": 3, "kappa": 0,
                         "num_aristas_FM": 0},
        },
        {
            "nombre": "dos_diamantes_en_serie",
            "n": 7,
            "aristas": [(0, 1), (0, 2), (1, 3), (2, 3),
                        (3, 4), (3, 5), (4, 6), (5, 6)],
            "esperado": {"ancho": 2, "mu": 2, "holgura": 1,
                         "en_E_M5": False, "nu_T": 4, "hojas_arb": 3,
                         "holgura_arb": 0, "nu_C": 5, "kappa": 1,
                         "num_aristas_FM": 0},
        },
        {
            "nombre": "n_extendido_con_fuente_sumidero",
            "n": 6,
            "aristas": [(0, 1), (0, 2), (1, 3), (2, 3),
                        (2, 4), (3, 5), (4, 5)],
            "esperado": {"ancho": 2, "mu": 2, "holgura": 1,
                         "en_E_M5": False, "nu_T": 4, "hojas_arb": 2,
                         "holgura_arb": 1, "nu_C": 4, "kappa": 0,
                         "num_aristas_FM": 1},
        },
        {
            "nombre": "union_paralela_diamante_tallo_y_cadena",
            "n": 6,
            "aristas": [(0, 1), (1, 2), (1, 3), (2, 5),
                        (3, 5), (0, 4), (4, 5)],
            "esperado": {"ancho": 3, "mu": 2, "holgura": 0,
                         "en_E_M5": True, "nu_T": 3, "hojas_arb": 3,
                         "holgura_arb": 0, "nu_C": 3, "kappa": 0,
                         "num_aristas_FM": 0},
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
                         "num_aristas_FM": 0},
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
        m = _evaluar_hasse(caso["n"], dag, ancho)
        for f in m["fallos_T6_1"]:
            fallos.append(f"T6.1: {f}")
        cumple_t62 = ((m["holgura_arb"] == 0)
                      == (m["num_aristas_FM"] == 0))
        cumple_c63 = ((holgura == 0)
                      == (m["num_aristas_FM"] == 0
                          and m["nu_T"] == m["nu_C"]))
        if not cumple_t62:
            fallos.append("T6.2 no se cumple")
        if not cumple_c63:
            fallos.append("C6.3 no se cumple")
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
            "pred_T6_2": (m["holgura_arb"] == 0),
            "pred_C6_3": (holgura == 0),
        }
        for k, v in caso["esperado"].items():
            if obtenido[k] != v:
                fallos.append(f"{k}: esperado={v!r} obtenido={obtenido[k]!r}")
        if caso["nombre"] == "testigo_T3_M5" and en_e:
            fallos.append("T3 no debe pertenecer a E_M5")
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


def enumerar_dags_n6(maxn=5):
    """Enumeracion exhaustiva de DAGs simples etiquetados con 1<=n<=maxn."""
    agregado = {
        "n_max": maxn,
        "dags_examinados": 0,
        "dags_aciclicos": 0,
        "dags_validos": 0,
        "discrepancias_T6_1": 0,
        "discrepancias_T6_2": 0,
        "discrepancias_C6_3": 0,
        "igualdades": 0,
        "criterio_M6": 0,
        "aciertos_C6_3": 0,
        "falsos_positivos": 0,
        "falsos_negativos": 0,
        "primer_testigo_T6_1": None,
        "primer_testigo_T6_2": None,
        "primer_testigo_C6_3": None,
        "por_n": {},
    }
    for n in range(1, maxn + 1):
        pares = [(i, j) for i in range(n) for j in range(i + 1, n)]
        p = len(pares)
        total_n = 3 ** p
        acic_n = 0
        valid_n = 0
        disc1_n = 0
        disc2_n = 0
        disc3_n = 0
        eq_n = 0
        crit_n = 0
        aci_n = 0
        fp_n = 0
        fn_n = 0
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
            m = _evaluar_hasse(n, dag, w)
            fallos1 = list(m["fallos_T6_1"])
            if n - m["nu_C"] != w:
                fallos1.append("w != n - nu_C")
            if fallos1:
                disc1_n += 1
                if agregado["primer_testigo_T6_1"] is None:
                    agregado["primer_testigo_T6_1"] = {
                        "n": n,
                        "aristas": [list(a) for a in aristas],
                        "mu": mu,
                        "ancho": w,
                        "holgura": holgura,
                        "detalle": fallos1,
                    }
            cumple_t62 = ((m["holgura_arb"] == 0)
                          == (m["num_aristas_FM"] == 0))
            if not cumple_t62 or m["holgura_arb"] < 0:
                disc2_n += 1
                if agregado["primer_testigo_T6_2"] is None:
                    agregado["primer_testigo_T6_2"] = {
                        "n": n,
                        "aristas": [list(a) for a in aristas],
                        "mu": mu,
                        "ancho": w,
                        "holgura_arb": m["holgura_arb"],
                        "num_aristas_FM": m["num_aristas_FM"],
                    }
            igual = (holgura == 0)
            criterio = (m["num_aristas_FM"] == 0
                        and m["nu_T"] == m["nu_C"])
            if igual:
                eq_n += 1
            if criterio:
                crit_n += 1
            if igual == criterio:
                aci_n += 1
            else:
                disc3_n += 1
                if criterio and not igual:
                    fp_n += 1
                else:
                    fn_n += 1
                if agregado["primer_testigo_C6_3"] is None:
                    agregado["primer_testigo_C6_3"] = {
                        "n": n,
                        "aristas": [list(a) for a in aristas],
                        "mu": mu,
                        "ancho": w,
                        "holgura": holgura,
                        "nu_T": m["nu_T"],
                        "nu_C": m["nu_C"],
                        "num_aristas_FM": m["num_aristas_FM"],
                        "criterio_M6": criterio,
                        "igualdad": igual,
                    }
        agregado["dags_examinados"] += total_n
        agregado["dags_aciclicos"] += acic_n
        agregado["dags_validos"] += valid_n
        agregado["discrepancias_T6_1"] += disc1_n
        agregado["discrepancias_T6_2"] += disc2_n
        agregado["discrepancias_C6_3"] += disc3_n
        agregado["igualdades"] += eq_n
        agregado["criterio_M6"] += crit_n
        agregado["aciertos_C6_3"] += aci_n
        agregado["falsos_positivos"] += fp_n
        agregado["falsos_negativos"] += fn_n
        agregado["por_n"][str(n)] = {
            "dags_examinados": total_n,
            "dags_aciclicos": acic_n,
            "dags_validos": valid_n,
            "discrepancias_T6_1": disc1_n,
            "discrepancias_T6_2": disc2_n,
            "discrepancias_C6_3": disc3_n,
            "igualdades": eq_n,
            "criterio_M6": crit_n,
            "aciertos_C6_3": aci_n,
            "falsos_positivos": fp_n,
            "falsos_negativos": fn_n,
        }
    return agregado


def resumen_bloque_m6(filas, paquetes):
    n = len(filas)
    cadenas = sum(1 for r in filas if r["cadena"])
    no_cad = [r for r in filas if not r["cadena"]]
    holguras = [r["holgura"] for r in filas]
    darbs = [r["holgura_arb"] for r in filas]
    kappas = [r["kappa"] for r in filas]
    nus_t = [r["nu_T"] for r in filas]
    hmin, hmax = _limites(holguras)
    amin, amax = _limites(darbs)
    kmin, kmax = _limites(kappas)
    ntmin, ntmax = _limites(nus_t)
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
        "cortes_con_FM": sum(1 for r in filas
                             if r["num_aristas_FM"] > 0),
        "cortes_sin_FM": sum(1 for r in filas
                             if r["num_aristas_FM"] == 0),
        "discrepancias_T6_1": sum(r["disc_T6_1"] for r in filas),
        "discrepancias_T6_2": sum(r["disc_T6_2"] for r in filas),
        "discrepancias_C6_3": sum(r["disc_C6_3"] for r in filas),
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
            ("PREREGISTRO_M6_HOLGURA.md", PREREG, HASH_PREREG_M6)):
        actual = sha256_archivo(ruta)
        if actual != esperado:
            fallos_int.append(f"sha256({nombre}) {actual} != {esperado}")
    if not PREREG.is_file():
        print("ABORTA (1): falta PREREGISTRO_M6_HOLGURA.md",
              file=sys.stderr)
        return 1
    fuentes = {}
    for fam in FAMILIAS:
        ff = familias()[fam]
        for tipo in ("grafos", "cortes"):
            ruta = ff[tipo]
            if not Path(ruta).is_file():
                print(f"ABORTA (1): falta {_rel(ruta)}", file=sys.stderr)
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
    t61 = {
        "comprobados": 0,
        "identidades": 0,
        "discrepancias": 0,
        "arborescencias_certificadas": 0,
        "por_familia": {},
        "detalle_fallos": [],
        "primer_testigo": None,
    }
    t62 = {
        "comprobados": 0,
        "confirmados": 0,
        "discrepancias": 0,
        "cortes_con_FM": 0,
        "cortes_sin_FM": 0,
        "por_familia": {},
        "detalle_fallos": [],
        "primer_testigo": None,
    }
    c63 = {
        "comprobados": 0,
        "igualdades": 0,
        "criterio_M6": 0,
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
        t61_fam = {
            "comprobados": 0,
            "identidades": 0,
            "discrepancias": 0,
            "arborescencias_certificadas": 0,
        }
        t62_fam = {
            "comprobados": 0,
            "confirmados": 0,
            "discrepancias": 0,
            "cortes_con_FM": 0,
            "cortes_sin_FM": 0,
        }
        c63_fam = {
            "comprobados": 0,
            "igualdades": 0,
            "criterio_M6": 0,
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
            pkg_con_fm = 0
            pkg_disc1 = 0
            pkg_disc2 = 0
            pkg_disc3 = 0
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
                m = _evaluar_hasse(n_dag, dag, ancho)
                fallos1 = list(m["fallos_T6_1"])
                fallos1.extend(cert_fallos)
                if holgura != m["holgura"]:
                    fallos1.append("holgura inconsistente")
                disc1 = len(fallos1)
                cumple_t62 = ((m["holgura_arb"] == 0)
                              == (m["num_aristas_FM"] == 0))
                disc2 = int(not cumple_t62 or m["holgura_arb"] < 0)
                igual = (holgura == 0)
                criterio = (m["num_aristas_FM"] == 0
                            and m["nu_T"] == m["nu_C"])
                disc3 = int(igual != criterio)
                clave = (fam, pkg, row["u"], row["v"])

                t61_fam["comprobados"] += 1
                if disc1:
                    t61_fam["discrepancias"] += 1
                    if len(t61["detalle_fallos"]) < 20:
                        t61["detalle_fallos"].append(
                            f"{clave}: " + "; ".join(fallos1))
                    if t61["primer_testigo"] is None:
                        t61["primer_testigo"] = _testigo(
                            fam, pkg, row, dag, m, ancho, holgura)
                        t61["primer_testigo"]["detalle"] = fallos1
                else:
                    t61_fam["identidades"] += 1
                if m["arborescencia_ok"]:
                    t61_fam["arborescencias_certificadas"] += 1
                t62_fam["comprobados"] += 1
                if m["num_aristas_FM"] > 0:
                    t62_fam["cortes_con_FM"] += 1
                else:
                    t62_fam["cortes_sin_FM"] += 1
                if disc2:
                    t62_fam["discrepancias"] += 1
                    if len(t62["detalle_fallos"]) < 20:
                        t62["detalle_fallos"].append(
                            f"{clave}: delta_arb={m['holgura_arb']} "
                            f"F->M={m['num_aristas_FM']}")
                    if t62["primer_testigo"] is None:
                        t62["primer_testigo"] = _testigo(
                            fam, pkg, row, dag, m, ancho, holgura)
                else:
                    t62_fam["confirmados"] += 1
                c63_fam["comprobados"] += 1
                if igual:
                    c63_fam["igualdades"] += 1
                if criterio:
                    c63_fam["criterio_M6"] += 1
                if igual == criterio:
                    c63_fam["aciertos"] += 1
                else:
                    c63_fam["discrepancias"] += 1
                    if criterio and not igual:
                        c63_fam["falsos_positivos"] += 1
                    else:
                        c63_fam["falsos_negativos"] += 1
                    if len(c63["detalle_fallos"]) < 20:
                        c63["detalle_fallos"].append(
                            f"{clave}: igual={igual} criterio={criterio} "
                            f"F->M={m['num_aristas_FM']} "
                            f"nu_T={m['nu_T']} nu_C={m['nu_C']}")
                    if c63["primer_testigo"] is None:
                        c63["primer_testigo"] = _testigo(
                            fam, pkg, row, dag, m, ancho, holgura)
                        c63["primer_testigo"]["criterio_M6"] = criterio
                        c63["primer_testigo"]["igualdad"] = igual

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
                    "num_aristas_FM": m["num_aristas_FM"],
                    "en_E_M5": en_e,
                    "disc_T6_1": disc1,
                    "disc_T6_2": disc2,
                    "disc_C6_3": disc3,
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
                if mu is not None:
                    pass
                pkg_holguras.append(holgura)
                pkg_darbs.append(m["holgura_arb"])
                pkg_kappas.append(m["kappa"])
                pkg_igualdades += int(igual)
                pkg_con_fm += int(m["num_aristas_FM"] > 0)
                pkg_disc1 += disc1
                pkg_disc2 += disc2
                pkg_disc3 += disc3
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
                "cortes_con_FM": pkg_con_fm,
                "discrepancias_T6_1": pkg_disc1,
                "discrepancias_T6_2": pkg_disc2,
                "discrepancias_C6_3": pkg_disc3,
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

        t61["por_familia"][fam] = t61_fam
        for k in ("comprobados", "identidades", "discrepancias",
                  "arborescencias_certificadas"):
            t61[k] += t61_fam[k]
        t62["por_familia"][fam] = t62_fam
        for k in ("comprobados", "confirmados", "discrepancias",
                  "cortes_con_FM", "cortes_sin_FM"):
            t62[k] += t62_fam[k]
        c63["por_familia"][fam] = c63_fam
        for k in ("comprobados", "igualdades", "criterio_M6", "aciertos",
                  "falsos_positivos", "falsos_negativos", "discrepancias"):
            c63[k] += c63_fam[k]
        resumen_familia[fam] = resumen_bloque_m6(filas_fam, len(gp))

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
            ("M5", m5_rows, m5_vistos, coh_m5)):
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

    resumen_corpus = resumen_bloque_m6(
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

    dags_n5 = enumerar_dags_n6(5)
    m5_n5 = m5_data["validaciones"]["dags_n5"]
    if dags_n5["dags_validos"] != m5_n5["dags_validos"]:
        print(
            f"ABORTA (1): coherencia n<=5 dags_validos "
            f"{dags_n5['dags_validos']} != M5 {m5_n5['dags_validos']}",
            file=sys.stderr)
        return 1
    if dags_n5["igualdades"] != m5_n5["igualdades"]:
        print(
            f"ABORTA (1): coherencia n<=5 igualdades "
            f"{dags_n5['igualdades']} != M5 {m5_n5['igualdades']}",
            file=sys.stderr)
        return 1

    cortes_no_cadena.sort(
        key=lambda r: (r["familia"], r["paquete"], r["u"], r["v"]))
    resumen_paquetes.sort(key=lambda r: (r["familia"], r["paquete"]))

    ver_t61_corpus = ("IDENTIDAD_VERIFICADA"
                      if t61["discrepancias"] == 0 else "REFUTADA")
    ver_t62_corpus = ("CONFIRMADA"
                      if t62["discrepancias"] == 0 else "REFUTADA")
    ver_c63_corpus = ("CONFIRMADA"
                      if c63["discrepancias"] == 0 else "REFUTADA")
    ver_t61_n5 = ("IDENTIDAD_VERIFICADA"
                  if dags_n5["discrepancias_T6_1"] == 0 else "REFUTADA")
    ver_t62_n5 = ("CONFIRMADA"
                  if dags_n5["discrepancias_T6_2"] == 0 else "REFUTADA")
    ver_c63_n5 = ("CONFIRMADA"
                  if (dags_n5["discrepancias_C6_3"] == 0
                      and dags_n5["falsos_positivos"] == 0
                      and dags_n5["falsos_negativos"] == 0)
                  else "REFUTADA")

    t61_corpus = {
        "enunciado": ("En los 6,775 cortes sellados se cumplen "
                      "L*=n-nu_T, delta=delta_arb+kappa, delta_arb>=0, "
                      "kappa>=0 y w=n-nu_C"),
        "cortes": t61["comprobados"],
        "identidades": t61["identidades"],
        "discrepancias": t61["discrepancias"],
        "arborescencias_certificadas": t61["arborescencias_certificadas"],
        "veredicto": ver_t61_corpus,
        "primer_testigo": t61["primer_testigo"],
    }
    t62_corpus = {
        "enunciado": ("En los 6,775 cortes sellados, delta_arb=0 si y solo "
                      "si no hay aristas bifurcacion->fusion en H"),
        "cortes": t62["comprobados"],
        "confirmados": t62["confirmados"],
        "discrepancias": t62["discrepancias"],
        "cortes_con_FM": t62["cortes_con_FM"],
        "cortes_sin_FM": t62["cortes_sin_FM"],
        "veredicto": ver_t62_corpus,
        "primer_testigo": t62["primer_testigo"],
    }
    c63_corpus = {
        "enunciado": ("En los 6,775 cortes sellados, delta=0 si y solo si "
                      "no hay aristas bifurcacion->fusion y nu_T=nu_C"),
        "cortes": c63["comprobados"],
        "igualdades": c63["igualdades"],
        "criterio_M6": c63["criterio_M6"],
        "aciertos": c63["aciertos"],
        "falsos_positivos": c63["falsos_positivos"],
        "falsos_negativos": c63["falsos_negativos"],
        "discrepancias": c63["discrepancias"],
        "veredicto": ver_c63_corpus,
        "primer_testigo": c63["primer_testigo"],
    }
    t61_n5 = {
        "enunciado": ("En todos los DAGs simples etiquetados con 1 <= n <= 5 "
                      "vertices y fuente y sumidero unicos, con H su "
                      "reduccion transitiva, se cumplen T6.1"),
        "dags_validos": dags_n5["dags_validos"],
        "identidades": dags_n5["dags_validos"]
        - dags_n5["discrepancias_T6_1"],
        "discrepancias": dags_n5["discrepancias_T6_1"],
        "veredicto": ver_t61_n5,
        "primer_testigo": dags_n5["primer_testigo_T6_1"],
        "por_n": dags_n5["por_n"],
    }
    t62_n5 = {
        "enunciado": ("En todos los DAGs simples etiquetados con 1 <= n <= 5 "
                      "vertices y fuente y sumidero unicos, con H su "
                      "reduccion transitiva, delta_arb=0 si y solo si no hay "
                      "aristas bifurcacion->fusion"),
        "dags_validos": dags_n5["dags_validos"],
        "confirmados": dags_n5["dags_validos"]
        - dags_n5["discrepancias_T6_2"],
        "discrepancias": dags_n5["discrepancias_T6_2"],
        "veredicto": ver_t62_n5,
        "primer_testigo": dags_n5["primer_testigo_T6_2"],
    }
    c63_n5 = {
        "enunciado": ("En todos los DAGs simples etiquetados con 1 <= n <= 5 "
                      "vertices y fuente y sumidero unicos, con H su "
                      "reduccion transitiva, delta=0 si y solo si no hay "
                      "aristas bifurcacion->fusion y nu_T=nu_C"),
        "dags_validos": dags_n5["dags_validos"],
        "igualdades": dags_n5["igualdades"],
        "criterio_M6": dags_n5["criterio_M6"],
        "aciertos": dags_n5["aciertos_C6_3"],
        "falsos_positivos": dags_n5["falsos_positivos"],
        "falsos_negativos": dags_n5["falsos_negativos"],
        "discrepancias": dags_n5["discrepancias_C6_3"],
        "veredicto": ver_c63_n5,
        "primer_testigo": dags_n5["primer_testigo_C6_3"],
    }

    salida = {
        "experimento": ("M6 holgura: descomposicion exacta "
                        "delta = delta_arb + kappa y criterio de igualdad"),
        "definicion": (
            "Para DAG simple H con fuente y sumidero unicos, lambda=|V(H)|, "
            "mu(H)=|E(H)|-(lambda-1), w(P(H)) ancho; nu_T emparejamiento "
            "maximo del grafo bipartito de aristas de Hasse, nu_C "
            "emparejamiento maximo del grafo de comparabilidad, L* minimo "
            "de hojas de una arborescencia generadora desde la fuente; "
            "delta_arb=mu+1-L*, kappa=nu_C-nu_T, delta=mu+1-w. Arista F->M: "
            "arista de Hasse v->u con outdeg(v)>=2 e indeg(u)>=2."),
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
            "guarda_lema_1": guarda,
            "T6_1_corpus": t61,
            "T6_2_corpus": t62,
            "C6_3_corpus": c63,
            "dags_n5": dags_n5,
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
        "T6_1_CORPUS": t61_corpus,
        "T6_1_DAGS_N5": t61_n5,
        "T6_2_CORPUS": t62_corpus,
        "T6_2_DAGS_N5": t62_n5,
        "C6_3_CORPUS": c63_corpus,
        "C6_3_DAGS_N5": c63_n5,
        "veredictos": {
            "T6_1_CORPUS": ver_t61_corpus,
            "T6_1_DAGS_N5": ver_t61_n5,
            "T6_2_CORPUS": ver_t62_corpus,
            "T6_2_DAGS_N5": ver_t62_n5,
            "C6_3_CORPUS": ver_c63_corpus,
            "C6_3_DAGS_N5": ver_c63_n5,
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
            "cortes_con_FM": resumen_corpus["cortes_con_FM"],
            "cortes_sin_FM": resumen_corpus["cortes_sin_FM"],
            "discrepancias_T6_1": t61["discrepancias"],
            "discrepancias_T6_2": t62["discrepancias"],
            "discrepancias_C6_3": c63["discrepancias"],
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
                  + coh_m5["fallos"] + guarda["fallos"]
                  + autotests["fallos"])
    if val_fallos:
        print(f"ABORTA (1): validaciones con {val_fallos} fallos",
              file=sys.stderr)
        for nombre, det in (
                ("reproduccion", repro["detalle_fallos"]),
                ("coherencia_m3", coh_m3["detalle_fallos"]),
                ("coherencia_m4", coh_m4["detalle_fallos"]),
                ("coherencia_m5", coh_m5["detalle_fallos"]),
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
    salida["validaciones"]["determinismo"]["floats"] = _contar_floats(salida)
    salida["validaciones"]["determinismo"]["rutas_absolutas"] = (
        _contar_absolutas(salida))
    if (salida["validaciones"]["determinismo"]["floats"] != 0
            or salida["validaciones"]["determinismo"]["rutas_absolutas"] != 0):
        print("ABORTA (1): custodia de salida", file=sys.stderr)
        return 1

    SALIDA.write_text(
        json.dumps(salida, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(f"veredictos: T6_1_corpus={ver_t61_corpus} "
          f"T6_2_corpus={ver_t62_corpus} C6_3_corpus={ver_c63_corpus} "
          f"T6_1_n5={ver_t61_n5} T6_2_n5={ver_t62_n5} "
          f"C6_3_n5={ver_c63_n5}")
    print(f"cortes={resumen_corpus['cortes']} "
          f"igualdades={resumen_corpus['igualdades']} "
          f"holgura_min={resumen_corpus['holgura_min']} "
          f"holgura_max={resumen_corpus['holgura_max']} "
          f"holgura_arb_min={resumen_corpus['holgura_arb_min']} "
          f"holgura_arb_max={resumen_corpus['holgura_arb_max']} "
          f"kappa_min={resumen_corpus['kappa_min']} "
          f"kappa_max={resumen_corpus['kappa_max']} "
          f"cortes_con_FM={resumen_corpus['cortes_con_FM']} "
          f"discrepancias_T61={t61['discrepancias']} "
          f"T62={t62['discrepancias']} C63={c63['discrepancias']}")
    print(f"dags_n5: validos={dags_n5['dags_validos']} "
          f"disc_T61={dags_n5['discrepancias_T6_1']} "
          f"disc_T62={dags_n5['discrepancias_T6_2']} "
          f"disc_C63={dags_n5['discrepancias_C6_3']} "
          f"igualdades={dags_n5['igualdades']} "
          f"criterio={dags_n5['criterio_M6']} "
          f"fp={dags_n5['falsos_positivos']} "
          f"fn={dags_n5['falsos_negativos']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
