#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M3 theta: reduccion transitiva de la condensacion, exceso mu y familia theta.

Ejecuta el contrato congelado en `PREREGISTRO_M3_THETA.md` sobre las tres
familias selladas de `marco.familias()`: T3 (30 paquetes, 408 cortes),
wheels_29 (29 paquetes, 5,780 cortes) y pypi_90 (90 paquetes, 587 cortes).

Solo int/Fraction; cero float, cero red, cero reloj, cero rutas absolutas.
Salida determinista byte a byte. RC 1 = cualquier validacion fallida (sin
escribir artefacto).
"""
import hashlib
import heapq
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))
from exacto import d2  # noqa: E402
from geometria import condensacion  # noqa: E402
from marco import (Abs, _rel, aristas_de, cargar_familia,  # noqa: E402
                   cortes_de_paquete, familias)

PREREG = AQUI / "PREREGISTRO_M3_THETA.md"
SALIDA = AQUI / "hipotesis_m3_theta.json"

HASH_MARCO = "053188c5a1de3883cc855a1dbd6bae2af0fb76c3bcaa617c77bd0b537b45e6d1"
HASH_GEOMETRIA = "b905415e3e719e4d11cf61a315c6969a153035a4730a6007638e8cc5b69636ef"
HASH_EXACTO = "68a38bff923f7b81932f58d27010284389db79a2aa04e33b41dfcd4ea0f00f8d"

FAMILIAS = ("T3", "wheels_29", "pypi_90")
EXPECTED_FAMILIA = {
    "T3": {"paquetes": 30, "cortes": 408},
    "wheels_29": {"paquetes": 29, "cortes": 5780},
    "pypi_90": {"paquetes": 90, "cortes": 587},
}
EXPECTED_TOTAL = {"paquetes": 149, "cortes": 6775}
CAMPOS_INTERNOS = ("tam2", "comp2", "mo")
FLAGS_PYPI = ("_fibra_ok", "_ley_ok")


def sha256_archivo(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def d6(x):
    signo = "-" if x < 0 else ""
    q, _ = divmod(abs(x.numerator) * 10 ** 6, x.denominator)
    return f"{signo}{q // 10 ** 6}.{q % 10 ** 6:06d}"


def exacta(x):
    return f"{x.numerator}/{x.denominator}"


def _contar_floats(obj):
    if isinstance(obj, float):
        return 1
    if isinstance(obj, dict):
        return sum(_contar_floats(v) for v in obj.values())
    if isinstance(obj, list):
        return sum(_contar_floats(v) for v in obj)
    return 0


def _contar_absolutas(obj):
    if isinstance(obj, str):
        return int(obj.startswith("/Users/") or obj.startswith("/private/")
                   or obj.startswith("/tmp/"))
    if isinstance(obj, dict):
        return sum(_contar_absolutas(v) for v in obj.values())
    if isinstance(obj, list):
        return sum(_contar_absolutas(v) for v in obj)
    return 0


# ------------------------------------------------------------ fila completa
def _alcanza_vertices(adj, raices, salto):
    visto = set(raices)
    pila = list(raices)
    while pila:
        x = pila.pop()
        for w, k in adj.get(x, ()):
            if salto is not None and k == salto:
                continue
            if w in visto:
                continue
            visto.add(w)
            pila.append(w)
    return visto


def completar_fila(pkg, f, g, aL, nodos):
    """Completa la fila de marco.desglose con F/R/FR y campos *_ind.

    Reutiliza `comp2` y `tam2` calculados por marco.desglose y devuelve
    tambien `salida` (condensacion de L-e) y `k_e` para el analisis de DAG.
    """
    ln = g["ln"]
    comp2 = f["comp2"]
    tam2 = f["tam2"]
    mo = f["mo"]
    mmin = {}
    for x in ln:
        c = comp2[x]
        if c not in mmin or nodos[x] < mmin[c]:
            mmin[c] = nodos[x]
    bloques = [(tam2[c], mmin[c], c) for c in range(len(tam2))
               if tam2[c] >= 2]
    if bloques:
        Mi_sz, _, Mi_c = min(bloques, key=lambda t: (-t[0], t[1]))
    else:
        Mi_sz, Mi_c = 0, None
    perd_i = set(ln) if Mi_c is None else {
        x for x in ln if comp2[x] != Mi_c}
    C2_i = max([tam2[comp2[x]] for x in perd_i
                if tam2[comp2[x]] >= 2], default=0)
    Mn_ind = set() if Mi_c is None else {
        nodos[x] for x in ln if comp2[x] == Mi_c}
    u, v = f["u"], f["v"]
    iu, iv = g["idx"][u], g["idx"][v]
    k_e = next(k for y, k in g["adj"][iu] if y == iv)
    salida, grado = condensacion(ln, aL, comp2, len(tam2), k_e)
    libre = [c for c in range(len(tam2)) if grado[c] == 0]
    orden, cadena = [], True
    while libre:
        if len(libre) > 1:
            cadena = False
        c = libre.pop()
        orden.append(c)
        for d in salida[c]:
            grado[d] -= 1
            if grado[d] == 0:
                libre.append(d)
    cadena = cadena and len(orden) == len(tam2)
    gordos_i = [c for c in orden if c != Mi_c and tam2[c] >= 2]

    cands = list(bloques)
    if mo is not None:
        cands.append((g["tam"][mo], g["nombre"][mo], None))
    if cands:
        M_sz, _, M_c = min(cands, key=lambda t: (-t[0], t[1]))
    else:
        M_sz, M_c = 0, None
    if M_c is None:
        perdido = set(ln)
        Mn_saved = ({nodos[x] for x in ln if g["comp"][x] == mo}
                    if (M_sz > 0 and mo is not None) else set())
    else:
        perdido = {x for x in ln if comp2[x] != M_c}
        Mn_saved = {nodos[x] for x in ln if comp2[x] == M_c}
    raices = {x for x in g["ln"] if nodos[x] in Mn_saved}
    aLr = {}
    for x, lista in aL.items():
        for y, k in lista:
            aLr.setdefault(y, []).append((x, k))
    alc = _alcanza_vertices(aL, raices, k_e) if raices else set()
    atras = _alcanza_vertices(aLr, raices, k_e) if raices else set()
    F = len(perdido - alc)
    R = len(perdido - atras)
    FR = len((perdido - alc) & (perdido - atras))
    row = {k: v for k, v in f.items() if k not in CAMPOS_INTERNOS}
    row.update({
        "pkg": pkg,
        "cadena": cadena,
        "M_ind": Mi_sz,
        "dc_ind": len(perd_i),
        "C2_ind": C2_i,
        "relay_ind": C2_i > 0,
        "lado_ind": ("forward_only" if u in Mn_ind else
                     "return_only" if v in Mn_ind else "both"),
        "n_gordos_ind": len(gordos_i),
        "F": F, "R": R, "FR": FR,
    })
    return row, salida, k_e


# ------------------------------------------------------------ DAG / Hasse
def analizar_dag(n, aristas_idx, etiquetas):
    """Analiza un DAG simple: fuentes/sumideros, Hasse, mu y theta."""
    out = [set() for _ in range(n)]
    indeg_d = [0] * n
    auto = 0
    repetidas = 0
    fuera_rango = 0
    vistos = set()
    for a, b in aristas_idx:
        if not (0 <= a < n and 0 <= b < n):
            fuera_rango += 1
            continue
        if a == b:
            auto += 1
            continue
        if (a, b) in vistos:
            repetidas += 1
            continue
        vistos.add((a, b))
        out[a].add(b)
        indeg_d[b] += 1
    fuentes_d = [i for i in range(n) if indeg_d[i] == 0]
    sumideros_d = [i for i in range(n) if not out[i]]

    ind = list(indeg_d)
    monton = [i for i in range(n) if ind[i] == 0]
    heapq.heapify(monton)
    topo = []
    cadena = True
    while monton:
        if len(monton) > 1:
            cadena = False
        c = heapq.heappop(monton)
        topo.append(c)
        for d in sorted(out[c]):
            ind[d] -= 1
            if ind[d] == 0:
                heapq.heappush(monton, d)
    aciclico = len(topo) == n
    cadena = cadena and aciclico

    hasse = []
    if aciclico:
        bits = [1 << i for i in range(n)]
        reach = [0] * n
        for c in reversed(topo):
            b = 0
            for d in out[c]:
                b |= bits[d] | reach[d]
            reach[c] = b
        for c in range(n):
            outs = sorted(out[c])
            if len(outs) <= 1:
                for d in outs:
                    hasse.append((c, d))
                continue
            for d in outs:
                transitiva = False
                for w in outs:
                    if w != d and ((reach[w] >> d) & 1):
                        transitiva = True
                        break
                if not transitiva:
                    hasse.append((c, d))
        mu = len(hasse) - (n - 1)
        outdeg_h = [0] * n
        indeg_h = [0] * n
        for a, b in hasse:
            outdeg_h[a] += 1
            indeg_h[b] += 1
        mu_out = sum(max(outdeg_h[i] - 1, 0) for i in range(n))
        mu_in = sum(max(indeg_h[i] - 1, 0) for i in range(n))
    else:
        mu = None
        outdeg_h = [0] * n
        indeg_h = [0] * n
        mu_out = None
        mu_in = None

    forks_idx = [i for i in range(n) if outdeg_h[i] > 1]
    merges_idx = [i for i in range(n) if indeg_h[i] > 1]
    deg2_f = [i for i in range(n) if outdeg_h[i] == 2]
    deg2_m = [i for i in range(n) if indeg_h[i] == 2]
    theta = False
    if (aciclico and mu == 1 and len(fuentes_d) == 1
            and len(sumideros_d) == 1 and len(deg2_f) == 1
            and len(deg2_m) == 1):
        s, t = fuentes_d[0], sumideros_d[0]
        f, m = deg2_f[0], deg2_m[0]
        if f != m:
            ok = True
            for i in range(n):
                exp_out = 0 if i == t else (2 if i == f else 1)
                exp_in = 0 if i == s else (2 if i == m else 1)
                if outdeg_h[i] != exp_out or indeg_h[i] != exp_in:
                    ok = False
                    break
            theta = ok

    hasse_lbl = sorted([etiquetas[a], etiquetas[b]] for a, b in hasse)
    return {
        "n": n,
        "aristas": len(vistos),
        "auto_aristas": auto,
        "aristas_repetidas": repetidas,
        "vertices_fuera_rango": fuera_rango,
        "aciclico": aciclico,
        "fuentes_d_idx": fuentes_d,
        "sumideros_d_idx": sumideros_d,
        "fuentes_d": sorted(etiquetas[i] for i in fuentes_d),
        "sumideros_d": sorted(etiquetas[i] for i in sumideros_d),
        "hasse_edges": hasse_lbl,
        "hasse_edges_idx": hasse,
        "mu": mu,
        "mu_out": mu_out,
        "mu_in": mu_in,
        "outdeg_h": outdeg_h,
        "indeg_h": indeg_h,
        "forks_idx": forks_idx,
        "merges_idx": merges_idx,
        "deg2_f": deg2_f,
        "deg2_m": deg2_m,
        "forks": sorted(etiquetas[i] for i in forks_idx),
        "merges": sorted(etiquetas[i] for i in merges_idx),
        "theta": theta,
        "cadena": cadena,
    }


def dag_de_fila(f, salida, g, nodos):
    comp2 = f["comp2"]
    tam2 = f["tam2"]
    mmin = {}
    for x in g["ln"]:
        c = comp2[x]
        if c not in mmin or nodos[x] < mmin[c]:
            mmin[c] = nodos[x]
    etiquetas = [mmin[c] for c in range(len(tam2))]
    aristas = [(c, d) for c in range(len(tam2)) for d in sorted(salida[c])]
    dag = analizar_dag(len(tam2), aristas, etiquetas)
    idx_u = g["idx"][f["u"]]
    idx_v = g["idx"][f["v"]]
    dag["fuente_u_idx"] = comp2[idx_u]
    dag["sumidero_v_idx"] = comp2[idx_v]
    # fuente esperada: bloque de v; sumidero esperado: bloque de u
    dag["guarda_ok"] = (
        dag["fuentes_d_idx"] == [comp2[idx_v]]
        and dag["sumideros_d_idx"] == [comp2[idx_u]])
    return dag


# ------------------------------------------------------------ autotests
def correr_autotests():
    casos = [
        {
            "nombre": "cadena_con_arco_transitivo",
            "n": 4,
            "aristas": [(0, 1), (1, 2), (2, 3), (0, 3)],
            "esperado": {"mu": 0, "cadena": True, "theta": False,
                         "forks": [], "merges": [],
                         "hasse_edges": [["v0", "v1"], ["v1", "v2"],
                                         ["v2", "v3"]]},
        },
        {
            "nombre": "diamante",
            "n": 4,
            "aristas": [(0, 1), (0, 2), (1, 3), (2, 3)],
            "esperado": {"mu": 1, "cadena": False, "theta": True,
                         "forks": ["v0"], "merges": ["v3"],
                         "hasse_edges": [["v0", "v1"], ["v0", "v2"],
                                         ["v1", "v3"], ["v2", "v3"]]},
        },
        {
            "nombre": "diamante_con_arco_transitivo",
            "n": 4,
            "aristas": [(0, 1), (0, 2), (1, 3), (2, 3), (0, 3)],
            "esperado": {"mu": 1, "cadena": False, "theta": True,
                         "forks": ["v0"], "merges": ["v3"],
                         "hasse_edges": [["v0", "v1"], ["v0", "v2"],
                                         ["v1", "v3"], ["v2", "v3"]]},
        },
        {
            "nombre": "theta_5_bloques",
            "n": 5,
            "aristas": [(0, 1), (1, 2), (1, 3), (2, 4), (3, 4)],
            "esperado": {"mu": 1, "cadena": False, "theta": True,
                         "forks": ["v1"], "merges": ["v4"],
                         "hasse_edges": [["v0", "v1"], ["v1", "v2"],
                                         ["v1", "v3"], ["v2", "v4"],
                                         ["v3", "v4"]]},
        },
        {
            "nombre": "doble_bifurcacion_3_ramas",
            "n": 5,
            "aristas": [(0, 1), (0, 2), (0, 3), (1, 4), (2, 4), (3, 4)],
            "esperado": {"mu": 2, "cadena": False, "theta": False,
                         "forks": ["v0"], "merges": ["v4"],
                         "hasse_edges": [["v0", "v1"], ["v0", "v2"],
                                         ["v0", "v3"], ["v1", "v4"],
                                         ["v2", "v4"], ["v3", "v4"]]},
        },
    ]
    resultados = []
    total_fallos = 0
    for caso in casos:
        etiquetas = [f"v{i}" for i in range(caso["n"])]
        dag = analizar_dag(caso["n"], caso["aristas"], etiquetas)
        obtenido = {
            "mu": dag["mu"],
            "cadena": dag["cadena"],
            "theta": dag["theta"],
            "forks": dag["forks"],
            "merges": dag["merges"],
            "hasse_edges": dag["hasse_edges"],
        }
        fallos = []
        if not dag["aciclico"]:
            fallos.append("no aciclico")
        if dag["auto_aristas"] or dag["aristas_repetidas"] or dag["vertices_fuera_rango"]:
            fallos.append("aristas invalidas")
        if dag["mu"] is not None and dag["mu"] != dag["mu_out"]:
            fallos.append("mu != mu_out")
        if dag["mu"] is not None and dag["mu"] != dag["mu_in"]:
            fallos.append("mu != mu_in")
        if dag["cadena"] != (dag["mu"] == 0):
            fallos.append("cadena != (mu==0)")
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


# ------------------------------------------------------------ reproduccion
def refs_de_familia(nombre, cort, gp):
    if nombre == "T3":
        por = {}
        for r in cort["cortes"]:
            por.setdefault(r["pkg"], []).append(r)
        return {p: por.get(p, []) for p in sorted(gp)}
    if nombre == "wheels_29":
        return {p: list(cort["paquetes"][p]["puentes"]) for p in sorted(gp)}
    return {p: list(cort["paquetes"][p]["relevo"]["puentes"])
            for p in sorted(gp)}


def comparar_ref(calc, ref):
    fallos = []
    campos = 0
    if len(ref) != 1:
        # una fila sellada por (u,v) en cada paquete
        pass
    rc = {(r["u"], r["v"]): r for r in ref}
    cc = {(r["u"], r["v"]): r for r in calc}
    if len(rc) != len(ref):
        fallos.append("claves (u,v) repetidas en sellado")
    if len(cc) != len(calc):
        fallos.append("claves (u,v) repetidas en reproducido")
    for k in sorted(set(rc) - set(cc)):
        fallos.append(f"falta corte {k}")
    for k in sorted(set(cc) - set(rc)):
        fallos.append(f"sobra corte {k}")
    for k in sorted(set(rc) & set(cc)):
        a, b = rc[k], cc[k]
        for campo in sorted(a):
            if campo in FLAGS_PYPI:
                if a[campo] is not True:
                    fallos.append(f"{k}.{campo}: sellado no True={a[campo]!r}")
                continue
            kk = "C2" if campo == "C2_size" else campo
            if kk not in b:
                fallos.append(f"{k}.{campo}: campo no calculado")
                continue
            campos += 1
            if a[campo] != b[kk]:
                fallos.append(
                    f"{k}.{campo}: sellado={a[campo]!r} medido={b[kk]!r}")
    return campos, fallos


def resumen_bloque(filas, paquetes):
    n = len(filas)
    cadenas = sum(1 for r in filas if r["cadena"])
    no_cad = [r for r in filas if not r["cadena"]]
    no_cadenas = len(no_cad)
    theta = sum(1 for r in no_cad if r["theta"])
    hist = Counter(r["mu"] for r in no_cad)
    if no_cadenas:
        share = Fraction(theta, no_cadenas)
        share_txt = exacta(share)
        share_d6 = d6(share)
        pct = d2(share * 100)
    else:
        share_txt = None
        share_d6 = None
        pct = None
    mu_vals = [r["mu"] for r in filas if r["mu"] is not None]
    mu_max = max(mu_vals) if mu_vals else None
    por_lam = {}
    lams = sorted({r["lam"] for r in no_cad})
    for lam in lams:
        grupo = [r for r in no_cad if r["lam"] == lam]
        t = sum(1 for r in grupo if r["theta"])
        total = len(grupo)
        sh = Fraction(t, total) if total else None
        por_lam[str(lam)] = {
            "total": total,
            "theta": t,
            "share": exacta(sh) if sh is not None else None,
            "share_d6": d6(sh) if sh is not None else None,
        }
    return {
        "paquetes": paquetes,
        "cortes": n,
        "cadenas": cadenas,
        "no_cadenas": no_cadenas,
        "mu_hist_no_cadena": {str(k): hist[k] for k in sorted(hist)},
        "theta": theta,
        "theta_share": share_txt,
        "theta_share_d6": share_d6,
        "theta_pct": pct,
        "mu_max": mu_max,
        "por_lambda_no_cadena": por_lam,
    }


def veredicto_share(theta, n):
    if n == 0:
        return "SIN_DATOS"
    return "DOMINA_THETA" if 2 * theta > n else "NO_DOMINA_THETA"


def main():
    # autotests sinteticos antes de medir el corpus
    autotests = correr_autotests()
    if autotests["fallos"]:
        for f in autotests["detalle_fallos"]:
            print(f"ABORTA (1): autotest {f}", file=sys.stderr)
        return 1

    # integridad
    fallos_int = []
    for nombre, ruta, esperado in (
            ("marco.py", AQUI / "marco.py", HASH_MARCO),
            ("geometria.py", AQUI / "geometria.py", HASH_GEOMETRIA),
            ("exacto.py", AQUI / "exacto.py", HASH_EXACTO)):
        actual = sha256_archivo(ruta)
        if actual != esperado:
            fallos_int.append(f"sha256({nombre}) {actual} != {esperado}")
    if not PREREG.is_file():
        print("ABORTA (1): falta PREREGISTRO_M3_THETA.md", file=sys.stderr)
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

    # censo completo: procesar las tres familias
    resumen_familia = {}
    resumen_paquetes = []
    cortes_no_cadena = []
    todos_los_cortes = []

    repro = {
        "paquetes": 0, "cortes": 0, "campos_comparados": 0,
        "por_familia": {}, "fallos": 0, "detalle_fallos": [],
    }
    guarda = {
        "comprobados": 0, "fallos": 0, "por_familia": {},
        "detalle_fallos": [],
    }
    teo = {
        "comprobados": 0,
        "mu_negativo": 0,
        "identidad_salida_fallos": 0,
        "identidad_entrada_fallos": 0,
        "cadena_mu0_fallos": 0,
        "mu1_theta_fallos": 0,
        "theta_mu1_fallos": 0,
        "no_cadena_lam_lt4": 0,
        "lam4_no_cadena_mu1_fallos": 0,
        "theta_cadena_fallos": 0,
        "lam_dag_fallos": 0,
        "fallos": 0,
        "por_familia": {},
        "detalle_fallos": [],
    }

    for fam in FAMILIAS:
        graf, cort, _f = cargar_familia(fam)
        gp = graf["paquetes"]
        refs = refs_de_familia(fam, cort, gp)
        filas_fam = []
        campos_fam = 0
        fallos_repro_fam = []
        guarda_ok_fam = 0
        guarda_fallos_fam = 0
        teo_fam = {
            "comprobados": 0, "mu_negativo": 0,
            "identidad_salida_fallos": 0, "identidad_entrada_fallos": 0,
            "cadena_mu0_fallos": 0, "mu1_theta_fallos": 0,
            "theta_mu1_fallos": 0, "no_cadena_lam_lt4": 0,
            "lam4_no_cadena_mu1_fallos": 0, "theta_cadena_fallos": 0,
            "lam_dag_fallos": 0, "fallos": 0,
        }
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
            # paquete / cortes
            pkg_cortes = len(calc_rows)
            pkg_cadenas = 0
            pkg_no_cad = 0
            pkg_theta = 0
            pkg_mus = []
            for row, f, salida in calc_rows:
                dag = dag_de_fila(f, salida, g, nodos)
                lam = row["lam"]
                cadena = row["cadena"]
                mu = dag["mu"]
                theta = dag["theta"]
                if cadena:
                    pkg_cadenas += 1
                else:
                    pkg_no_cad += 1
                    if theta:
                        pkg_theta += 1
                if mu is not None:
                    pkg_mus.append(mu)
                # registro de corte no-cadena
                if not cadena:
                    cortes_no_cadena.append({
                        "familia": fam,
                        "paquete": pkg,
                        "u": row["u"],
                        "v": row["v"],
                        "lam": lam,
                        "mu": mu,
                        "hasse_edges": dag["hasse_edges"],
                        "theta": theta,
                        "forks": dag["forks"],
                        "merges": dag["merges"],
                    })
                # resumen de corte para familia/corpus
                filas_fam.append({
                    "familia": fam, "paquete": pkg,
                    "u": row["u"], "v": row["v"],
                    "lam": lam, "cadena": cadena, "mu": mu,
                    "theta": theta,
                })
                todos_los_cortes.append(filas_fam[-1])
                # guarda del Lema 1
                guarda["comprobados"] += 1
                teo_fam["comprobados"] += 1
                if dag["guarda_ok"]:
                    guarda_ok_fam += 1
                else:
                    guarda_fallos_fam += 1
                    if len(guarda["detalle_fallos"]) < 20:
                        guarda["detalle_fallos"].append(
                            f"{fam}:{pkg}:{row['u']}->{row['v']}: "
                            f"fuentes={dag['fuentes_d']} "
                            f"sumideros={dag['sumideros_d']}")
                # teorema mu
                viol = False
                if mu is None or not dag["aciclico"]:
                    teo_fam["lam_dag_fallos"] += 1
                    viol = True
                else:
                    if dag["n"] != lam:
                        teo_fam["lam_dag_fallos"] += 1
                        viol = True
                    if mu < 0:
                        teo_fam["mu_negativo"] += 1
                        viol = True
                    if mu != dag["mu_out"]:
                        teo_fam["identidad_salida_fallos"] += 1
                        viol = True
                    if mu != dag["mu_in"]:
                        teo_fam["identidad_entrada_fallos"] += 1
                        viol = True
                    if cadena != (mu == 0):
                        teo_fam["cadena_mu0_fallos"] += 1
                        viol = True
                    if mu == 1 and not theta:
                        teo_fam["mu1_theta_fallos"] += 1
                        viol = True
                    if theta and mu != 1:
                        teo_fam["theta_mu1_fallos"] += 1
                        viol = True
                    if (not cadena) and lam < 4:
                        teo_fam["no_cadena_lam_lt4"] += 1
                        viol = True
                    if (not cadena) and lam == 4 and mu != 1:
                        teo_fam["lam4_no_cadena_mu1_fallos"] += 1
                        viol = True
                    if theta and cadena:
                        teo_fam["theta_cadena_fallos"] += 1
                        viol = True
                if viol:
                    teo_fam["fallos"] += 1
                    if len(teo["detalle_fallos"]) < 20:
                        teo["detalle_fallos"].append(
                            f"{fam}:{pkg}:{row['u']}->{row['v']}: mu={mu} "
                            f"cadena={cadena} theta={theta}")
            resumen_paquetes.append({
                "familia": fam,
                "paquete": pkg,
                "cortes": pkg_cortes,
                "cadenas": pkg_cadenas,
                "no_cadenas": pkg_no_cad,
                "theta": pkg_theta,
                "mu_max": max(pkg_mus) if pkg_mus else None,
            })
        # cierre por familia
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

        teo_fam["fallos"] = teo_fam["fallos"]  # ya contado por corte
        teo["por_familia"][fam] = dict(teo_fam)
        for k in ("comprobados", "mu_negativo", "identidad_salida_fallos",
                  "identidad_entrada_fallos", "cadena_mu0_fallos",
                  "mu1_theta_fallos", "theta_mu1_fallos",
                  "no_cadena_lam_lt4", "lam4_no_cadena_mu1_fallos",
                  "theta_cadena_fallos", "lam_dag_fallos", "fallos"):
            teo[k] += teo_fam[k]
        resumen_familia[fam] = resumen_bloque(filas_fam, len(gp))

    # cierre global de reproduccion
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

    resumen_corpus = resumen_bloque(
        todos_los_cortes, EXPECTED_TOTAL["paquetes"])

    # hipotesis
    no_cad_global = resumen_corpus["no_cadenas"]
    theta_global = resumen_corpus["theta"]
    ver_prim = veredicto_share(theta_global, no_cad_global)
    if no_cad_global:
        sh_prim = Fraction(theta_global, no_cad_global)
        prim = {
            "enunciado": ("En el agregado de los 149 paquetes, entre los "
                          "cortes no-cadena, la fraccion con mu=1 es "
                          "estrictamente mayor que 1/2"),
            "regla": "2 * theta > no_cadenas",
            "cortes": resumen_corpus["cortes"],
            "no_cadenas": no_cad_global,
            "theta": theta_global,
            "share": exacta(sh_prim),
            "share_d6": d6(sh_prim),
            "pct": d2(sh_prim * 100),
            "veredicto": ver_prim,
        }
    else:
        prim = {
            "enunciado": ("En el agregado de los 149 paquetes, entre los "
                          "cortes no-cadena, la fraccion con mu=1 es "
                          "estrictamente mayor que 1/2"),
            "regla": "2 * theta > no_cadenas",
            "cortes": resumen_corpus["cortes"],
            "no_cadenas": 0, "theta": 0,
            "share": None, "share_d6": None, "pct": None,
            "veredicto": ver_prim,
        }

    fam_domina = []
    fam_sin_datos = []
    fam_por = {}
    for fam in FAMILIAS:
        r = resumen_familia[fam]
        t, n = r["theta"], r["no_cadenas"]
        v = veredicto_share(t, n)
        if n == 0:
            fam_sin_datos.append(fam)
        elif 2 * t > n:
            fam_domina.append(fam)
        fam_por[fam] = {
            "no_cadenas": n, "theta": t,
            "share": r["theta_share"],
            "share_d6": r["theta_share_d6"],
            "veredicto": v,
        }
    if fam_sin_datos:
        ver_fam = "NO_EVALUABLE"
    else:
        k = len(fam_domina)
        ver_fam = ("DOMINA_EN_LAS_TRES" if k == 3 else
                   "DOMINA_EN_DOS" if k == 2 else
                   "DOMINA_EN_UNA" if k == 1 else
                   "NO_DOMINA_EN_NINGUNA")
    fams = {
        "enunciado": ("En cada familia T3, wheels_29 y pypi_90, entre los "
                      "cortes no-cadena, la fraccion con mu=1 es "
                      "estrictamente mayor que 1/2"),
        "regla": "2 * theta_f > no_cadenas_f en cada familia",
        "por_familia": fam_por,
        "familias_dominan": fam_domina,
        "familias_sin_datos": fam_sin_datos,
        "veredicto": ver_fam,
    }

    no_cad_lam5 = [r for r in todos_los_cortes
                   if (not r["cadena"]) and r["lam"] >= 5]
    theta_lam5 = sum(1 for r in no_cad_lam5 if r["theta"])
    n_lam5 = len(no_cad_lam5)
    ver_sin4 = veredicto_share(theta_lam5, n_lam5)
    if n_lam5:
        sh5 = Fraction(theta_lam5, n_lam5)
        sin4 = {
            "enunciado": ("Restringido a cortes no-cadena con lam >= 5 en "
                          "el agregado de los 149 paquetes, la fraccion con "
                          "mu=1 es estrictamente mayor que 1/2"),
            "regla": "2 * theta > no_cadenas (lam >= 5)",
            "filtro": "no cadena y lam >= 5",
            "no_cadenas": n_lam5,
            "theta": theta_lam5,
            "share": exacta(sh5),
            "share_d6": d6(sh5),
            "pct": d2(sh5 * 100),
            "veredicto": ver_sin4,
        }
    else:
        sin4 = {
            "enunciado": ("Restringido a cortes no-cadena con lam >= 5 en "
                          "el agregado de los 149 paquetes, la fraccion con "
                          "mu=1 es estrictamente mayor que 1/2"),
            "regla": "2 * theta > no_cadenas (lam >= 5)",
            "filtro": "no cadena y lam >= 5",
            "no_cadenas": 0, "theta": 0,
            "share": None, "share_d6": None, "pct": None,
            "veredicto": ver_sin4,
        }

    cortes_no_cadena.sort(
        key=lambda r: (r["familia"], r["paquete"], r["u"], r["v"]))
    resumen_paquetes.sort(key=lambda r: (r["familia"], r["paquete"]))

    salida = {
        "experimento": ("M3 theta: reduccion transitiva de la condensacion, "
                        "exceso de bifurcacion mu y familia theta"),
        "definicion": (
            "Para cada corte sellado (L,e) con e=(u,v), compuerta Abs(2), "
            "D=Cond(L-e); H es la reduccion transitiva (diagrama de Hasse) "
            "del poset de alcanzabilidad de D; mu=|E(H)|-(lam-1); theta es "
            "mu=1 con un unico fork de grado de salida 2 y un unico merge "
            "de grado de entrada 2."),
        "preregistro": {"ruta": _rel(PREREG), "sha256": sha_prereg},
        "fuentes": fuentes,
        "compuerta": "|C|>=2",
        "sha256_script": sha_script,
        "validaciones": {
            "integridad": validaciones_int,
            "reproduccion": repro,
            "guarda_lema_1": guarda,
            "teorema_mu": teo,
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
        "H_M3_THETA_CORPUS": prim,
        "H_M3_THETA_FAMILIAS": fams,
        "H_M3_THETA_SIN_LAMBDA4": sin4,
        "veredictos": {
            "H_M3_THETA_CORPUS": ver_prim,
            "H_M3_THETA_FAMILIAS": ver_fam,
            "H_M3_THETA_SIN_LAMBDA4": ver_sin4,
        },
        "conteos_globales": {
            "paquetes": EXPECTED_TOTAL["paquetes"],
            "cortes": EXPECTED_TOTAL["cortes"],
            "cadenas": resumen_corpus["cadenas"],
            "no_cadenas": resumen_corpus["no_cadenas"],
            "theta": resumen_corpus["theta"],
            "theta_share": resumen_corpus["theta_share"],
            "theta_share_d6": resumen_corpus["theta_share_d6"],
            "theta_pct": resumen_corpus["theta_pct"],
            "mu_max": resumen_corpus["mu_max"],
            "paquetes_por_familia": {
                fam: resumen_familia[fam]["paquetes"] for fam in FAMILIAS},
            "cortes_por_familia": {
                fam: resumen_familia[fam]["cortes"] for fam in FAMILIAS},
            "no_cadenas_por_familia": {
                fam: resumen_familia[fam]["no_cadenas"] for fam in FAMILIAS},
            "theta_por_familia": {
                fam: resumen_familia[fam]["theta"] for fam in FAMILIAS},
        },
    }

    # validaciones globales
    val_fallos = (validaciones_int["fallos"] + repro["fallos"]
                  + guarda["fallos"] + teo["fallos"]
                  + autotests["fallos"])
    if val_fallos:
        print(f"ABORTA (1): validaciones con {val_fallos} fallos",
              file=sys.stderr)
        for nombre in ("reproduccion", "guarda_lema_1", "teorema_mu",
                       "autotests"):
            det = salida["validaciones"][nombre].get("detalle_fallos", [])
            for msg in det:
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
    print(f"veredictos: corpus={ver_prim} familias={ver_fam} "
          f"sin_lam4={ver_sin4}")
    print(f"cortes={resumen_corpus['cortes']} "
          f"no_cadenas={resumen_corpus['no_cadenas']} "
          f"theta={resumen_corpus['theta']} "
          f"mu_max={resumen_corpus['mu_max']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
