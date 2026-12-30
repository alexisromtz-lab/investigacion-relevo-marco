#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M5 cota: ancho por exceso (w <= mu + 1) y caracterizacion de igualdad.

Ejecuta el contrato congelado en `PREREGISTRO_M5_COTA.md` sobre las tres
familias selladas de `marco.familias()` y sobre una enumeracion exhaustiva de
DAGs simples etiquetados con 1 <= n <= 5 vertices.

Para cada corte mide w(P) (metodo exacto de M4), mu(H) (reduccion transitiva
de M3), la holgura delta = mu + 1 - w, y contrasta la igualdad delta = 0 con
la pertenencia a la clase recursiva E_M5 definida en el prerregistro.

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
    refs_de_familia,
    sha256_archivo,
)
from marco import (  # noqa: E402
    Abs,
    _rel,
    aristas_de,
    cargar_familia,
    cortes_de_paquete,
    familias,
)

PREREG = AQUI / "PREREGISTRO_M5_COTA.md"
SALIDA = AQUI / "hipotesis_m5_cota.json"
M3_JSON = AQUI / "hipotesis_m3_theta.json"
M3_SCRIPT = AQUI / "hipotesis_m3_theta.py"
M4_JSON = AQUI / "hipotesis_m4_ancho.json"
M4_SCRIPT = AQUI / "hipotesis_m4_ancho.py"

HASH_MARCO = "053188c5a1de3883cc855a1dbd6bae2af0fb76c3bcaa617c77bd0b537b45e6d1"
HASH_GEOMETRIA = "b905415e3e719e4d11cf61a315c6969a153035a4730a6007638e8cc5b69636ef"
HASH_EXACTO = "68a38bff923f7b81932f58d27010284389db79a2aa04e33b41dfcd4ea0f00f8d"
HASH_M3_JSON = "88cf7bab2bcf0f9a8a6c0cc02f97e7124648eaae7de4b4c95f79f572fa1cc47f"
HASH_M3_SCRIPT = "d6841ca39c6976d83d5b3e9631cf3a1eee8d5fade9c525b4e82b7b63ffb35eab"
HASH_M4_JSON = "6f258a58689695967c0cf4f599c2f201fb1e8bd4feed242f01ca1e39f74a63da"
HASH_M4_SCRIPT = "327ec909f852fb90566440f6b47832255a1d3cb2c89dd292a8c068fe3a1f8481"

FAMILIAS = ("T3", "wheels_29", "pypi_90")
EXPECTED_FAMILIA = {
    "T3": {"paquetes": 30, "cortes": 408},
    "wheels_29": {"paquetes": 29, "cortes": 5780},
    "pypi_90": {"paquetes": 90, "cortes": 587},
}
EXPECTED_TOTAL = {"paquetes": 149, "cortes": 6775}


def _bits(mask):
    """Indices de bits encendidos, en orden creciente."""
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def _es_cadena_rel(verts_mask, rel, rev):
    for i in _bits(verts_mask):
        if ((rel[i] | rev[i] | (1 << i)) & verts_mask) != verts_mask:
            return False
    return True


def _en_E_M5(verts_mask, rel, rev, memo):
    """Pertenencia exacta a la clase recursiva E_M5 del prerregistro.

    Decision exacta por descomposicion canonica: se separan los elementos
    universales (comparables con todos, que forman una cadena), se toma el
    maximo universal por debajo de todos los no universales y el minimo
    universal por encima, y se exige que el resto se parta en >=2 componentes
    conexas del grafo de comparabilidad, cada una con sus dos extremos en E_M5.
    """
    if verts_mask in memo:
        return memo[verts_mask]
    m = verts_mask.bit_count()
    if m <= 1:
        memo[verts_mask] = True
        return True
    if _es_cadena_rel(verts_mask, rel, rev):
        memo[verts_mask] = True
        return True
    universal = 0
    for v in _bits(verts_mask):
        if ((rel[v] | rev[v] | (1 << v)) & verts_mask) == verts_mask:
            universal |= 1 << v
    interior = verts_mask & ~universal
    if interior == 0:
        memo[verts_mask] = True
        return True
    cands_below = []
    cands_above = []
    for v in _bits(universal):
        if (rel[v] & interior) == interior:
            cands_below.append(v)
        if (rev[v] & interior) == interior:
            cands_above.append(v)
    if not cands_below or not cands_above:
        memo[verts_mask] = False
        return False
    # Los universales forman cadena; el maximo por debajo del interior es el
    # de menor alcance (estricto) y el minimo por encima, el de mayor alcance.
    s = min(cands_below,
            key=lambda v: (rel[v] & verts_mask).bit_count())
    t = max(cands_above,
            key=lambda v: (rel[v] & verts_mask).bit_count())
    if s == t:
        memo[verts_mask] = False
        return False
    rest = interior
    comps = []
    while rest:
        seed = rest & -rest
        comp = seed
        frontier = seed
        while frontier:
            nbr = 0
            for v in _bits(frontier):
                nbr |= rel[v] | rev[v]
            nuevo = nbr & interior & ~comp
            if not nuevo:
                break
            comp |= nuevo
            frontier = nuevo
        comps.append(comp)
        rest &= ~comp
    if len(comps) < 2:
        memo[verts_mask] = False
        return False
    s_bit = 1 << s
    t_bit = 1 << t
    for comp in comps:
        sub = comp | s_bit | t_bit
        if not _en_E_M5(sub, rel, rev, memo):
            memo[verts_mask] = False
            return False
    memo[verts_mask] = True
    return True


def construir_rev(n, reach):
    rev = [0] * n
    for i in range(n):
        mask = reach[i]
        while mask:
            low = mask & -mask
            j = low.bit_length() - 1
            mask ^= low
            rev[j] |= 1 << i
    return rev


def en_E_M5(n, reach):
    if n <= 1:
        return True
    if es_orden_total(reach, n):
        return True
    rev = construir_rev(n, reach)
    return _en_E_M5((1 << n) - 1, reach, rev, {})


def correr_autotests():
    casos = [
        {
            "nombre": "cadena_1_vertice",
            "n": 1,
            "aristas": [],
            "esperado": {"ancho": 1, "mu": 0, "holgura": 0,
                         "en_E_M5": True},
        },
        {
            "nombre": "cadena_5_vertices",
            "n": 5,
            "aristas": [(0, 1), (1, 2), (2, 3), (3, 4)],
            "esperado": {"ancho": 1, "mu": 0, "holgura": 0,
                         "en_E_M5": True},
        },
        {
            "nombre": "cadena_con_arco_transitivo",
            "n": 4,
            "aristas": [(0, 1), (1, 2), (2, 3), (0, 3)],
            "esperado": {"ancho": 1, "mu": 0, "holgura": 0,
                         "en_E_M5": True},
        },
        {
            "nombre": "diamante",
            "n": 4,
            "aristas": [(0, 1), (0, 2), (1, 3), (2, 3)],
            "esperado": {"ancho": 2, "mu": 1, "holgura": 0,
                         "en_E_M5": True},
        },
        {
            "nombre": "theta_5_bloques",
            "n": 5,
            "aristas": [(0, 1), (1, 2), (1, 3), (2, 4), (3, 4)],
            "esperado": {"ancho": 2, "mu": 1, "holgura": 0,
                         "en_E_M5": True},
        },
        {
            "nombre": "abanico_3_ramas",
            "n": 5,
            "aristas": [(0, 1), (0, 2), (0, 3),
                        (1, 4), (2, 4), (3, 4)],
            "esperado": {"ancho": 3, "mu": 2, "holgura": 0,
                         "en_E_M5": True},
        },
        {
            "nombre": "diamante_con_tallo_serie_cadena",
            "n": 5,
            "aristas": [(0, 1), (1, 2), (1, 3),
                        (2, 4), (3, 4)],
            "esperado": {"ancho": 2, "mu": 1, "holgura": 0,
                         "en_E_M5": True},
        },
        {
            "nombre": "dos_diamantes_en_serie",
            "n": 7,
            "aristas": [(0, 1), (0, 2), (1, 3), (2, 3),
                        (3, 4), (3, 5), (4, 6), (5, 6)],
            "esperado": {"ancho": 2, "mu": 2, "holgura": 1,
                         "en_E_M5": False},
        },
        {
            "nombre": "n_extendido_con_fuente_sumidero",
            "n": 6,
            "aristas": [(0, 1), (0, 2), (1, 3), (2, 3),
                        (2, 4), (3, 5), (4, 5)],
            "esperado": {"ancho": 2, "mu": 2, "holgura": 1,
                         "en_E_M5": False},
        },
        {
            "nombre": "union_paralela_diamante_tallo_y_cadena",
            "n": 6,
            "aristas": [(0, 1), (1, 2), (1, 3), (2, 5),
                        (3, 5), (0, 4), (4, 5)],
            "esperado": {"ancho": 3, "mu": 2, "holgura": 0,
                         "en_E_M5": True},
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
        ancho, cert = certificar_ancho(caso["n"], dag["reach"])
        bruto = ancho_bruto(caso["n"], dag["reach"])
        if ancho != bruto:
            fallos.append(f"ancho={ancho} != fuerza_bruta={bruto}")
        if cert["fallos_cadena"]:
            fallos.append("certificado cadena: "
                          + "; ".join(cert["fallos_cadena"]))
        if cert["fallos_antichain"]:
            fallos.append("certificado antichain: "
                          + "; ".join(cert["fallos_antichain"]))
        mu = dag["mu"]
        holgura = mu + 1 - ancho
        en_e = en_E_M5(caso["n"], dag["reach"])
        obtenido = {
            "ancho": ancho,
            "ancho_bruto": bruto,
            "mu": mu,
            "holgura": holgura,
            "en_E_M5": en_e,
        }
        for k, v in caso["esperado"].items():
            if obtenido[k] != v:
                fallos.append(f"{k}: esperado={v!r} obtenido={obtenido[k]!r}")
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


def enumerar_dags_n(maxn=5):
    """Enumeracion exhaustiva de DAGs simples etiquetados con 1<=n<=maxn."""
    agregado = {
        "n_max": maxn,
        "dags_examinados": 0,
        "dags_aciclicos": 0,
        "dags_validos": 0,
        "violaciones_C5": 0,
        "igualdades": 0,
        "en_E_M5": 0,
        "aciertos_E_M5": 0,
        "falsos_positivos": 0,
        "falsos_negativos": 0,
        "primer_testigo_C5": None,
        "primer_testigo_E_M5": None,
        "por_n": {},
    }
    for n in range(1, maxn + 1):
        pares = [(i, j) for i in range(n) for j in range(i + 1, n)]
        p = len(pares)
        total_n = 3 ** p
        acic_n = 0
        valid_n = 0
        viol_n = 0
        eq_n = 0
        ene_n = 0
        aciertos_n = 0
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
            en_e = en_E_M5(n, dag["reach"])
            if holgura < 0:
                viol_n += 1
                if agregado["primer_testigo_C5"] is None:
                    agregado["primer_testigo_C5"] = {
                        "n": n,
                        "aristas": [list(a) for a in aristas],
                        "mu": mu,
                        "ancho": w,
                        "holgura": holgura,
                    }
            igual = (holgura == 0)
            if igual:
                eq_n += 1
            if en_e:
                ene_n += 1
            if igual == en_e:
                aciertos_n += 1
            else:
                if en_e and not igual:
                    fp_n += 1
                else:
                    fn_n += 1
                if agregado["primer_testigo_E_M5"] is None:
                    agregado["primer_testigo_E_M5"] = {
                        "n": n,
                        "aristas": [list(a) for a in aristas],
                        "mu": mu,
                        "ancho": w,
                        "holgura": holgura,
                        "en_E_M5": en_e,
                        "igualdad": igual,
                    }
        agregado["dags_examinados"] += total_n
        agregado["dags_aciclicos"] += acic_n
        agregado["dags_validos"] += valid_n
        agregado["violaciones_C5"] += viol_n
        agregado["igualdades"] += eq_n
        agregado["en_E_M5"] += ene_n
        agregado["aciertos_E_M5"] += aciertos_n
        agregado["falsos_positivos"] += fp_n
        agregado["falsos_negativos"] += fn_n
        agregado["por_n"][str(n)] = {
            "dags_examinados": total_n,
            "dags_aciclicos": acic_n,
            "dags_validos": valid_n,
            "violaciones_C5": viol_n,
            "igualdades": eq_n,
            "en_E_M5": ene_n,
            "aciertos_E_M5": aciertos_n,
            "falsos_positivos": fp_n,
            "falsos_negativos": fn_n,
        }
    return agregado


def resumen_bloque(filas, paquetes):
    n = len(filas)
    cadenas = sum(1 for r in filas if r["cadena"])
    no_cad = [r for r in filas if not r["cadena"]]
    no_cadenas = len(no_cad)
    theta = sum(1 for r in no_cad if r["theta"])
    igualdades = sum(1 for r in filas if r["holgura"] == 0)
    holguras = [r["holgura"] for r in filas]
    ws = [r["ancho"] for r in filas]
    mus = [r["mu"] for r in filas if r["mu"] is not None]
    hist_h = Counter(holguras)
    hist_w = Counter(r["ancho"] for r in no_cad)
    violaciones = sum(1 for r in filas if r["holgura"] < 0)
    discrepancias = sum(
        1 for r in filas if (r["holgura"] == 0) != r["en_E_M5"])
    return {
        "paquetes": paquetes,
        "cortes": n,
        "cadenas": cadenas,
        "no_cadenas": no_cadenas,
        "theta": theta,
        "igualdades": igualdades,
        "holgura_min": min(holguras) if holguras else None,
        "holgura_max": max(holguras) if holguras else None,
        "w_max": max(ws) if ws else None,
        "mu_max": max(mus) if mus else None,
        "violaciones_cota": violaciones,
        "discrepancias_E_M5": discrepancias,
        "histograma_holgura": {str(k): hist_h[k] for k in sorted(hist_h)},
        "histograma_w_no_cadena": {str(k): hist_w[k]
                                   for k in sorted(hist_w)},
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
            ("hipotesis_m4_ancho.py", M4_SCRIPT, HASH_M4_SCRIPT)):
        actual = sha256_archivo(ruta)
        if actual != esperado:
            fallos_int.append(f"sha256({nombre}) {actual} != {esperado}")
    if not PREREG.is_file():
        print("ABORTA (1): falta PREREGISTRO_M5_COTA.md", file=sys.stderr)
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
    cota_corpus = {
        "comprobados": 0,
        "violaciones": 0,
        "identidades_mu_out": 0,
        "identidades_mu_in": 0,
        "fallos_mu": 0,
        "por_familia": {},
        "detalle_fallos": [],
        "primer_testigo": None,
    }
    igualdad_corpus = {
        "comprobados": 0,
        "igualdades": 0,
        "en_E_M5": 0,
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
    ancho2_por_familia = {}
    ancho2_global = 0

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
        cota_fam = {
            "comprobados": 0,
            "violaciones": 0,
            "identidades_mu_out": 0,
            "identidades_mu_in": 0,
            "fallos_mu": 0,
        }
        ig_fam = {
            "comprobados": 0,
            "igualdades": 0,
            "en_E_M5": 0,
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
            pkg_cortes = len(calc_rows)
            pkg_cadenas = 0
            pkg_no_cad = 0
            pkg_theta = 0
            pkg_igualdades = 0
            pkg_holguras = []
            pkg_ws = []
            pkg_mus = []
            pkg_viol = 0
            pkg_disc = 0
            for row, f, salida in calc_rows:
                dag = dag_de_fila(f, salida, g, nodos)
                lam = row["lam"]
                cadena = row["cadena"]
                mu = dag["mu"]
                theta = dag["theta"]
                n_dag = dag["n"]
                total = None
                if cadena:
                    total = es_orden_total(dag["reach"], n_dag)
                    if total:
                        ancho = 1
                    else:
                        ancho, _cert = certificar_ancho(n_dag, dag["reach"])
                        cota_fam["fallos_mu"] += 1
                else:
                    ancho, cert = certificar_ancho(n_dag, dag["reach"])
                    if cert["fallos_cadena"] or cert["fallos_antichain"]:
                        cota_fam["fallos_mu"] += 1
                holgura = mu + 1 - ancho
                en_e = True if (cadena and total) else en_E_M5(
                    n_dag, dag["reach"])
                igual = (holgura == 0)
                cota_fam["comprobados"] += 1
                if mu == dag["mu_out"]:
                    cota_fam["identidades_mu_out"] += 1
                else:
                    cota_fam["fallos_mu"] += 1
                if mu == dag["mu_in"]:
                    cota_fam["identidades_mu_in"] += 1
                else:
                    cota_fam["fallos_mu"] += 1
                if holgura < 0:
                    cota_fam["violaciones"] += 1
                    if cota_corpus["primer_testigo"] is None:
                        cota_corpus["primer_testigo"] = {
                            "familia": fam, "paquete": pkg,
                            "u": row["u"], "v": row["v"],
                            "lam": lam, "mu": mu, "ancho": ancho,
                            "holgura": holgura,
                        }
                    if len(cota_corpus["detalle_fallos"]) < 20:
                        cota_corpus["detalle_fallos"].append(
                            f"{fam}:{pkg}:{row['u']}->{row['v']}: "
                            f"holgura={holgura} mu={mu} ancho={ancho}")
                ig_fam["comprobados"] += 1
                if igual:
                    ig_fam["igualdades"] += 1
                if en_e:
                    ig_fam["en_E_M5"] += 1
                if igual == en_e:
                    ig_fam["aciertos"] += 1
                else:
                    ig_fam["discrepancias"] += 1
                    if en_e and not igual:
                        ig_fam["falsos_positivos"] += 1
                    else:
                        ig_fam["falsos_negativos"] += 1
                    if igualdad_corpus["primer_testigo"] is None:
                        igualdad_corpus["primer_testigo"] = {
                            "familia": fam, "paquete": pkg,
                            "u": row["u"], "v": row["v"],
                            "lam": lam, "mu": mu, "ancho": ancho,
                            "holgura": holgura, "en_E_M5": en_e,
                            "igualdad": igual,
                        }
                    if len(igualdad_corpus["detalle_fallos"]) < 20:
                        igualdad_corpus["detalle_fallos"].append(
                            f"{fam}:{pkg}:{row['u']}->{row['v']}: "
                            f"igual={igual} en_E_M5={en_e} "
                            f"mu={mu} ancho={ancho}")
                if cadena:
                    pkg_cadenas += 1
                else:
                    pkg_no_cad += 1
                    if theta:
                        pkg_theta += 1
                    if ancho == 2:
                        ancho2_fam += 1
                        ancho2_global += 1
                if mu is not None:
                    pkg_mus.append(mu)
                pkg_ws.append(ancho)
                pkg_holguras.append(holgura)
                pkg_igualdades += int(igual)
                pkg_viol += int(holgura < 0)
                pkg_disc += int(igual != en_e)
                if not cadena:
                    clave = (fam, pkg, row["u"], row["v"])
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
                        "en_E_M5": en_e,
                    })
                filas_fam.append({
                    "familia": fam, "paquete": pkg,
                    "u": row["u"], "v": row["v"],
                    "lam": lam, "cadena": cadena, "mu": mu,
                    "theta": theta, "ancho": ancho,
                    "holgura": holgura, "en_E_M5": en_e,
                })
                todos_los_cortes.append(filas_fam[-1])
                guarda["comprobados"] += 1
                if dag["guarda_ok"]:
                    guarda_ok_fam += 1
                else:
                    guarda_fallos_fam += 1
                    if len(guarda["detalle_fallos"]) < 20:
                        guarda["detalle_fallos"].append(
                            f"{fam}:{pkg}:{row['u']}->{row['v']}: "
                            f"fuentes={dag['fuentes_d']} "
                            f"sumideros={dag['sumideros_d']}")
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
                "w_max": max(pkg_ws) if pkg_ws else None,
                "mu_max": max(pkg_mus) if pkg_mus else None,
                "violaciones_cota": pkg_viol,
                "discrepancias_E_M5": pkg_disc,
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

        cota_corpus["por_familia"][fam] = cota_fam
        for k in ("comprobados", "violaciones", "identidades_mu_out",
                  "identidades_mu_in", "fallos_mu"):
            cota_corpus[k] += cota_fam[k]

        igualdad_corpus["por_familia"][fam] = ig_fam
        for k in ("comprobados", "igualdades", "en_E_M5", "aciertos",
                  "falsos_positivos", "falsos_negativos", "discrepancias"):
            igualdad_corpus[k] += ig_fam[k]

        ancho2_por_familia[fam] = ancho2_fam
        resumen_familia[fam] = resumen_bloque(filas_fam, len(gp))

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

    for clave in sorted(set(m3_rows) - m3_vistos):
        coh_m3["discrepancias"] += 1
        coh_m3["fallos"] += 1
        if len(coh_m3["detalle_fallos"]) < 20:
            coh_m3["detalle_fallos"].append(f"{clave}: falta en medido")
    if len(m3_vistos) != len(m3_rows):
        coh_m3["discrepancias"] += 1
        coh_m3["fallos"] += 1
        coh_m3["detalle_fallos"].append(
            f"claves M3 vistas {len(m3_vistos)} != {len(m3_rows)}")
    for clave in sorted(set(m4_rows) - m4_vistos):
        coh_m4["discrepancias"] += 1
        coh_m4["fallos"] += 1
        if len(coh_m4["detalle_fallos"]) < 20:
            coh_m4["detalle_fallos"].append(f"{clave}: falta en medido")
    if len(m4_vistos) != len(m4_rows):
        coh_m4["discrepancias"] += 1
        coh_m4["fallos"] += 1
        coh_m4["detalle_fallos"].append(
            f"claves M4 vistas {len(m4_vistos)} != {len(m4_rows)}")

    resumen_corpus = resumen_bloque(
        todos_los_cortes, EXPECTED_TOTAL["paquetes"])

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
        if ancho2_por_familia[fam] != m4_data["resumen_familia"][fam]["ancho2"]:
            coh_m4["discrepancias"] += 1
            coh_m4["fallos"] += 1
            coh_m4["detalle_fallos"].append(
                f"{fam}.ancho2: medido={ancho2_por_familia[fam]} "
                f"m4={m4_data['resumen_familia'][fam]['ancho2']}")

    dags_n5 = enumerar_dags_n(5)

    cortes_no_cadena.sort(
        key=lambda r: (r["familia"], r["paquete"], r["u"], r["v"]))
    resumen_paquetes.sort(key=lambda r: (r["familia"], r["paquete"]))

    ver_c5_corpus = ("IDENTIDAD_VERIFICADA"
                     if cota_corpus["violaciones"] == 0 else "REFUTADA")
    ver_e_corpus = ("CONFIRMADA"
                    if igualdad_corpus["discrepancias"] == 0
                    else "REFUTADA")
    ver_c5_n5 = ("SIN_CONTRAEJEMPLO"
                 if dags_n5["violaciones_C5"] == 0 else "REFUTADA")
    ver_e_n5 = ("CONFIRMADA"
                if (dags_n5["falsos_positivos"] == 0
                    and dags_n5["falsos_negativos"] == 0)
                else "REFUTADA")

    c5_corpus = {
        "enunciado": ("En los 6,775 cortes sellados, con H la reduccion "
                      "transitiva de D=Cond(L-e), w(P(H)) <= mu(H)+1"),
        "cortes": resumen_corpus["cortes"],
        "violaciones": cota_corpus["violaciones"],
        "holgura_min": resumen_corpus["holgura_min"],
        "holgura_max": resumen_corpus["holgura_max"],
        "veredicto": ver_c5_corpus,
        "primer_testigo": cota_corpus["primer_testigo"],
    }
    c5_e_corpus = {
        "enunciado": ("En los 6,775 cortes sellados, w(P(H)) = mu(H)+1 "
                      "si y solo si P(H) pertenece a E_M5"),
        "cortes": igualdad_corpus["comprobados"],
        "igualdades": igualdad_corpus["igualdades"],
        "en_E_M5": igualdad_corpus["en_E_M5"],
        "aciertos": igualdad_corpus["aciertos"],
        "falsos_positivos": igualdad_corpus["falsos_positivos"],
        "falsos_negativos": igualdad_corpus["falsos_negativos"],
        "veredicto": ver_e_corpus,
        "primer_testigo": igualdad_corpus["primer_testigo"],
    }
    c5_n5 = {
        "enunciado": ("En todos los DAGs simples etiquetados con 1 <= n <= 5 "
                      "vertices y fuente y sumidero unicos, con H su "
                      "reduccion transitiva, w(P(H)) <= mu(H)+1"),
        "dags_validos": dags_n5["dags_validos"],
        "violaciones": dags_n5["violaciones_C5"],
        "veredicto": ver_c5_n5,
        "primer_testigo": dags_n5["primer_testigo_C5"],
        "por_n": dags_n5["por_n"],
    }
    c5_e_n5 = {
        "enunciado": ("En todos los DAGs simples etiquetados con 1 <= n <= 5 "
                      "vertices y fuente y sumidero unicos, con H su "
                      "reduccion transitiva, w(P(H)) = mu(H)+1 si y solo si "
                      "P(H) pertenece a E_M5"),
        "dags_validos": dags_n5["dags_validos"],
        "igualdades": dags_n5["igualdades"],
        "en_E_M5": dags_n5["en_E_M5"],
        "aciertos": dags_n5["aciertos_E_M5"],
        "falsos_positivos": dags_n5["falsos_positivos"],
        "falsos_negativos": dags_n5["falsos_negativos"],
        "veredicto": ver_e_n5,
        "primer_testigo": dags_n5["primer_testigo_E_M5"],
    }

    salida = {
        "experimento": ("M5 cota: cota de ancho por exceso de bifurcacion "
                        "y caracterizacion de la igualdad"),
        "definicion": (
            "Para DAG simple H con fuente y sumidero unicos, lambda=|V(H)|, "
            "mu(H)=|E(H)|-(lambda-1), P(H) poset de alcanzabilidad, w(P(H)) "
            "ancho; holgura delta=mu(H)+1-w(P(H)). C5: delta>=0. E_M5: clase "
            "recursiva de cadenas, serie con cadena y union paralela con "
            "extremos compartidos; C5-E: delta=0 si y solo si P(H) en E_M5."),
        "preregistro": {"ruta": _rel(PREREG), "sha256": sha_prereg},
        "fuentes": fuentes,
        "compuerta": "|C|>=2",
        "sha256_script": sha_script,
        "validaciones": {
            "integridad": validaciones_int,
            "reproduccion": repro,
            "coherencia_m3": coh_m3,
            "coherencia_m4": coh_m4,
            "guarda_lema_1": guarda,
            "cota_corpus": cota_corpus,
            "igualdad_corpus": igualdad_corpus,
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
        "C5_CORPUS": c5_corpus,
        "C5_E_CORPUS": c5_e_corpus,
        "C5_DAGS_N5": c5_n5,
        "C5_E_DAGS_N5": c5_e_n5,
        "veredictos": {
            "C5_CORPUS": ver_c5_corpus,
            "C5_E_CORPUS": ver_e_corpus,
            "C5_DAGS_N5": ver_c5_n5,
            "C5_E_DAGS_N5": ver_e_n5,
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
            "w_max": resumen_corpus["w_max"],
            "mu_max": resumen_corpus["mu_max"],
            "violaciones_cota": cota_corpus["violaciones"],
            "discrepancias_E_M5": igualdad_corpus["discrepancias"],
            "paquetes_por_familia": {
                fam: resumen_familia[fam]["paquetes"] for fam in FAMILIAS},
            "cortes_por_familia": {
                fam: resumen_familia[fam]["cortes"] for fam in FAMILIAS},
            "no_cadenas_por_familia": {
                fam: resumen_familia[fam]["no_cadenas"] for fam in FAMILIAS},
            "theta_por_familia": {
                fam: resumen_familia[fam]["theta"] for fam in FAMILIAS},
            "igualdades_por_familia": {
                fam: resumen_familia[fam]["igualdades"] for fam in FAMILIAS},
        },
    }

    val_fallos = (validaciones_int["fallos"] + repro["fallos"]
                  + coh_m3["fallos"] + coh_m4["fallos"]
                  + guarda["fallos"] + cota_corpus["fallos_mu"]
                  + autotests["fallos"])
    if val_fallos:
        print(f"ABORTA (1): validaciones con {val_fallos} fallos",
              file=sys.stderr)
        for nombre, det in (
                ("reproduccion", repro["detalle_fallos"]),
                ("coherencia_m3", coh_m3["detalle_fallos"]),
                ("coherencia_m4", coh_m4["detalle_fallos"]),
                ("guarda_lema_1", guarda["detalle_fallos"]),
                ("cota_corpus", cota_corpus["detalle_fallos"]),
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
    print(f"veredictos: C5_corpus={ver_c5_corpus} "
          f"C5_E_corpus={ver_e_corpus} "
          f"C5_n5={ver_c5_n5} C5_E_n5={ver_e_n5}")
    print(f"cortes={resumen_corpus['cortes']} "
          f"igualdades={resumen_corpus['igualdades']} "
          f"holgura_min={resumen_corpus['holgura_min']} "
          f"holgura_max={resumen_corpus['holgura_max']} "
          f"violaciones={cota_corpus['violaciones']} "
          f"discrepancias_E={igualdad_corpus['discrepancias']}")
    print(f"dags_n5: validos={dags_n5['dags_validos']} "
          f"violaciones_C5={dags_n5['violaciones_C5']} "
          f"igualdades={dags_n5['igualdades']} "
          f"falsos_pos={dags_n5['falsos_positivos']} "
          f"falsos_neg={dags_n5['falsos_negativos']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
