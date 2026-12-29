#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M1.10: seleccion de cola pesada y lambda=4 (prerregistro M1.10).

Preregistro congelado en `PREREGISTRO_M1_10.md` (commit previo). Genera el
nulo Maslov-Sneppen (R=64, semilla 20261228) para los 14 paquetes de wheels_29
excluidos de la muestra M1.4, valida la reproduccion exacta del control M1.5
sobre los 5 paquetes fijos, y contrasta `H_LAMBDA4_SELECCION` usando en cada
replica un top-5 reseleccionado por `(-sin_cadena, -cortes, paquete)`.

Sin red, sin reloj, sin float en logica ni artefactos (solo int y Fraction).
Salida: `hipotesis_m1_10.json`.
"""
import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from marco import (Abs, _rel, aristas_de, cargar_familia, cortes_de_paquete,  # noqa: E402
                   familias)
import nulo_grados as ng  # noqa: E402

FAM = "wheels_29"
TOPE = 5
SALIDA = "hipotesis_m1_10.json"
CONTROL_JSON = "control_cola_pesada.json"
NULO_JSON = "nulo_grados.json"
ANATOMIA_JSON = "anatomia_lam4.json"
H7_JSON = "hipotesis_m1_7.json"
PREREG = "PREREGISTRO_M1_10.md"
REPLICAS = ng.REPLICAS
ENTREMEZCLA = ng.ENTREMEZCLA
MASTER = ng.MASTER
UNO_65 = Fraction(1, 65)

METRICAS = ("cortes", "sin_cadena", "lam4_sin_cadena",
            "lam4_con_cadena", "lam2")
METRICAS_SERIE = METRICAS + ("sin_lam_lt4",)


# ------------------------------------------------------------------ utilidades
def d6(x):
    """Trunca a 6 decimales un Fraction (con signo), sin float."""
    signo = "-" if x < 0 else ""
    a = -x if x < 0 else x
    q, _ = divmod(a.numerator * 10 ** 6, a.denominator)
    return f"{signo}{q // 10 ** 6}.{q % 10 ** 6:06d}"


def exacta(x):
    return f"{x.numerator}/{x.denominator}"


def frac_txt(txt):
    """Fraccion exacta desde 'a/b' o decimal textual; nunca float."""
    if isinstance(txt, int):
        return Fraction(txt)
    s = str(txt)
    if "/" in s:
        a, b = s.split("/", 1)
        return Fraction(int(a), int(b))
    return Fraction(s)


def cargar_json(p):
    """Carga JSON con parse_float=str para que ningun float entre en logica."""
    return json.loads(p.read_text(encoding="utf-8"), parse_float=str)


def sha256_archivo(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def resumen_frac(obs, vals):
    """Resumen exacto de una serie de Fractions frente a obs (R_eff exacto)."""
    definidas = [v for v in vals if v is not None]
    R_eff = len(definidas)
    if not definidas:
        return {"no_definida": True, "R_eff": 0}
    orden = sorted(definidas)
    media = sum(definidas, Fraction(0)) / R_eff
    ge = sum(1 for v in definidas if v >= obs)
    le = sum(1 for v in definidas if v <= obs)
    return {
        "real": d6(obs), "real_exacta": exacta(obs),
        "nulo_media": d6(media), "nulo_media_exacta": exacta(media),
        "nulo_min": d6(orden[0]), "nulo_max": d6(orden[-1]),
        "nulo_mediana_inferior": d6(orden[(R_eff - 1) // 2]),
        "nulo_mediana_inferior_exacta": exacta(orden[(R_eff - 1) // 2]),
        "p_ge": d6(Fraction(1 + ge, R_eff + 1)),
        "p_ge_exacta": exacta(Fraction(1 + ge, R_eff + 1)),
        "p_le": d6(Fraction(1 + le, R_eff + 1)),
        "p_le_exacta": exacta(Fraction(1 + le, R_eff + 1)),
        "R_eff": R_eff,
    }


def _comparar_dict(esperado, obtenido, prefijo, fallos):
    """Compara recursivamente dicts/listas y registra discrepancias exactas."""
    if isinstance(esperado, dict):
        if not isinstance(obtenido, dict):
            fallos.append(f"{prefijo}: se esperaba dict, hay {type(obtenido).__name__}")
            return
        for k in sorted(set(esperado) | set(obtenido)):
            if k not in obtenido:
                fallos.append(f"{prefijo}.{k}: falta en regenerado")
            elif k not in esperado:
                fallos.append(f"{prefijo}.{k}: sobra en regenerado")
            else:
                _comparar_dict(esperado[k], obtenido[k], f"{prefijo}.{k}", fallos)
    elif esperado != obtenido:
        fallos.append(f"{prefijo}: sellado={esperado!r} regenerado={obtenido!r}")


# ------------------------------------------------ seleccion de universo real
def _fijar_universo(ctrl, nulo, anat):
    fallos = []
    detalle = ctrl["seleccion_detalle"]
    sellado_detalle = {x["paquete"]: x for x in detalle["excluidos_wheels"]}
    muestra = sorted(x["paquete"] for x in nulo["muestra"][FAM]["paquetes"])
    paquetes_ana = anat["familias"][FAM]["paquetes"]
    excluidos = sorted(p for p in paquetes_ana if p not in set(muestra))
    if sorted(sellado_detalle) != excluidos:
        fallos.append(
            f"excluidos: sellado={sorted(sellado_detalle)} deducido={excluidos}")
    top_seleccionado = sorted(
        excluidos,
        key=lambda p: (-paquetes_ana[p]["sin_cadena"],
                       -paquetes_ana[p]["cortes"], p),
    )[:TOPE]
    if top_seleccionado != detalle["control_top5"]:
        fallos.append(
            f"top5_real: calculado={top_seleccionado} sellado={detalle['control_top5']}")
    if len(top_seleccionado) != TOPE:
        fallos.append("top5_real: no tiene 5 paquetes")
    return excluidos, sellado_detalle, paquetes_ana, top_seleccionado, fallos


def _construir_registros(nombres, paquetes_ana, sellado_detalle, top_obs):
    bruto, _, _ = cargar_familia(FAM)
    registros = []
    fallos = []
    for pkg in nombres:
        p = bruto["paquetes"][pkg]
        filas, g, aL = cortes_de_paquete(p["nodos"], aristas_de(p), Abs(2))
        ln = sorted(g["ln"])
        idx = {v: i for i, v in enumerate(ln)}
        n = len(ln)
        edges = tuple(sorted((idx[u], idx[v])
                             for u in ln for v, _ in aL.get(u, ())))
        if n != paquetes_ana[pkg]["n_L"] or len(edges) != paquetes_ana[pkg]["aristas_L"]:
            fallos.append(f"{pkg}: tamano inesperado n={n} m={len(edges)}")
        if len(edges) != len(set(edges)) or any(a == b for a, b in edges):
            fallos.append(f"{pkg}: grafo no simple")
        real_sellado = {}
        for x in filas:
            key = (x["lam"], x["cadena"])
            real_sellado[key] = real_sellado.get(key, 0) + 1
        lista_rapida, _ = ng.medir_aristas(n, edges)
        real_rapido = {}
        for x in lista_rapida:
            real_rapido[x] = real_rapido.get(x, 0) + 1
        if real_sellado != real_rapido:
            fallos.append(f"{pkg}: camino rapido != cortes_de_paquete")
        met = ng.metricas_de(lista_rapida)
        a = paquetes_ana[pkg]
        for k in METRICAS:
            if met[k] != a[k]:
                fallos.append(f"{pkg}: anatomia.{k}={a[k]} real={met[k]}")
        s = sellado_detalle.get(pkg)
        if s is None:
            fallos.append(f"{pkg}: falta en seleccion_detalle")
        else:
            esperado_en_control = pkg in set(top_obs)
            if s["en_control"] != esperado_en_control:
                fallos.append(f"{pkg}: en_control={s['en_control']}")
            for k in ("n_L", "aristas_L") + METRICAS:
                if s[k] != met[k] if k in METRICAS else s[k] != (n if k == "n_L" else len(edges)):
                    fallos.append(f"{pkg}: sellado.{k} != medido")
        real = {k: met[k] for k in METRICAS_SERIE}
        real["paquete"] = pkg
        registros.append({
            "familia": FAM, "paquete": pkg,
            "n": n, "m": len(edges), "edges": edges, "real": real,
        })
    return registros, fallos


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
    lista, _ = ng.medir_aristas(n, edges)
    met = ng.metricas_de(lista)
    return (idx, rep, acc, att, rs, br,
            met["cortes"], met["sin_cadena"], met["lam4_sin_cadena"],
            met["lam4_con_cadena"], met["lam2"], met["sin_lam_lt4"])


def _vacio():
    return {"cortes": 0, "sin_cadena": 0, "lam4_sin_cadena": 0,
            "lam4_con_cadena": 0, "lam2": 0, "sin_lam_lt4": 0}


def _suma_real(regs):
    out = {"paquetes": len(regs)}
    for k in METRICAS:
        out[k] = sum(r["real"][k] for r in regs)
    return out


def _agregar(series):
    out = {k: 0 for k in METRICAS_SERIE}
    for s in series:
        for k in METRICAS:
            out[k] += s[k]
    return out


def _estadisticos(agg):
    N = agg["cortes"]
    S = agg["sin_cadena"]
    l4s = agg["lam4_sin_cadena"]
    l4c = agg["lam4_con_cadena"]
    l2 = agg["lam2"]
    return {
        "tasa_lam4_con_cadena": Fraction(l4c, N) if N else None,
        "tasa_lam4_sin_cadena": Fraction(l4s, N) if N else None,
        "enriquecimiento_lam4_sin_cadena": Fraction(l4s, S) if S else None,
        "tasa_sin_cadena": Fraction(S, N) if N else None,
        "tasa_lam2": Fraction(l2, N) if N else None,
        "q4": Fraction(l4c, l4c + l4s) if (l4c + l4s) else None,
    }


def _resumen_todas(obs, series_est):
    return {k: resumen_frac(obs[k], [e[k] for e in series_est]) for k in obs}


def _veredicto_primario(res):
    p_le = frac_txt(res["p_le_exacta"])
    p_ge = frac_txt(res["p_ge_exacta"])
    if p_le == UNO_65:
        return "DEFICIT_LAMBDA4_CON_NO_EXPLICADO_POR_SELECCION"
    if p_ge == UNO_65:
        return "EXCESO_LAMBDA4_CON_NO_EXPLICADO_POR_SELECCION"
    return "COMPATIBLE_CON_SELECCION"


def _veredicto_composicion(res):
    p_le = frac_txt(res["p_le_exacta"])
    p_ge = frac_txt(res["p_ge_exacta"])
    if p_le == UNO_65:
        return "CONCENTRACION_EN_CON_NO_EXPLICADA_POR_SELECCION"
    if p_ge == UNO_65:
        return "CONCENTRACION_EN_SIN_NO_EXPLICADA_POR_SELECCION"
    return "COMPATIBLE_CON_SELECCION"


def _veredicto_generico(res):
    p_le = frac_txt(res["p_le_exacta"])
    p_ge = frac_txt(res["p_ge_exacta"])
    if p_ge == UNO_65:
        return "EXCESO_NO_EXPLICADO_POR_SELECCION"
    if p_le == UNO_65:
        return "DEFICIT_NO_EXPLICADO_POR_SELECCION"
    return "COMPATIBLE_CON_SELECCION"


def medir():
    ctrl = cargar_json(AQUI / CONTROL_JSON)
    nulo = cargar_json(AQUI / NULO_JSON)
    anat = cargar_json(AQUI / ANATOMIA_JSON)
    h7 = cargar_json(AQUI / H7_JSON)
    fallos_previos = []

    salida = {
        "experimento": (
            "seleccion de cola pesada y lambda=4: nulo de grados emparejado "
            "por seleccion sobre los 14 paquetes de wheels_29 excluidos de M1.4"),
        "definicion": (
            "Nulo Maslov-Sneppen identico a M1.4/M1.5 (R=64, semilla 20261228, "
            "ENTREMEZCLA=10 swaps aceptados por arco, lotes aceptados solo si "
            "el digrafo sigue fuertemente conexo). En cada replica r se ordenan "
            "los 14 paquetes excluidos por (-sin_cadena_null, -cortes_null, "
            "paquete) y se selecciona el top-5 T_r; los estadisticos se "
            "calculan sobre el agregado de T_r. El observado se calcula sobre "
            "el top-5 real T_obs con la misma regla."),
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
        "preregistro": {"ruta": _rel(AQUI / PREREG),
                        "sha256": sha256_archivo(AQUI / PREREG)},
        "sha256_script": sha256_archivo(Path(__file__)),
    }

    # 1) integridad de fuentes y autotest
    fallos_integridad = []
    sha_ctrl_py = sha256_archivo(AQUI / "control_cola_pesada.py")
    if sha_ctrl_py != ctrl.get("sha256_script"):
        fallos_integridad.append(
            "sha256(control_cola_pesada.py) != control_cola_pesada.json.sha256_script")
    sha_ng_py = sha256_archivo(AQUI / "nulo_grados.py")
    if sha_ng_py != nulo.get("sha256_script"):
        fallos_integridad.append(
            "sha256(nulo_grados.py) != nulo_grados.json.sha256_script")
    at = ng.autotest_rapido()
    if at.get("fallos") != 0 or at.get("casos") != 120:
        fallos_integridad.append(f"autotest_rapido inesperado: {at}")

    # 2) universo de seleccion y reales
    excluidos, sellado_detalle, paquetes_ana, top_obs, fallos_univ = \
        _fijar_universo(ctrl, nulo, anat)
    registros, fallos_reales = _construir_registros(
        excluidos, paquetes_ana, sellado_detalle, top_obs)

    # cobertura sellada y agregados reales
    cobertura = ctrl["seleccion_detalle"]["cobertura"]
    real_por_pkg = {r["paquete"]: r["real"] for r in registros}
    no_control = [p for p in excluidos if p not in set(top_obs)]

    def _resumen_cobertura(nombres):
        reales = [real_por_pkg[p] for p in nombres]
        out = {"paquetes": list(nombres)}
        for k in METRICAS:
            out[k] = sum(r[k] for r in reales)
        return out

    for clave, nombres in (
            ("control_top5", top_obs),
            ("excluidos_no_control", no_control),
            ("excluidos_todos", excluidos),
    ):
        obtenido = _resumen_cobertura(nombres)
        esperado = cobertura.get(clave)
        if esperado is None:
            fallos_univ.append(f"cobertura.{clave}: falta en sellado")
        else:
            if sorted(esperado.get("paquetes", [])) != sorted(obtenido["paquetes"]):
                fallos_univ.append(f"cobertura.{clave}.paquetes no coincide")
            for k in METRICAS:
                if esperado.get(k) != obtenido[k]:
                    fallos_univ.append(
                        f"cobertura.{clave}.{k}: sellado={esperado.get(k)} "
                        f"medido={obtenido[k]}")
    # muestra M1.4: se valida contra anatomia_lam4 (ya sellada en M1.4/M1.5)
    muestra_nombres = sorted(x["paquete"]
                             for x in nulo["muestra"][FAM]["paquetes"])
    esp_m = cobertura.get("muestra_m1_4")
    if esp_m is None:
        fallos_univ.append("cobertura.muestra_m1_4: falta en sellado")
    else:
        if sorted(esp_m.get("paquetes", [])) != muestra_nombres:
            fallos_univ.append("cobertura.muestra_m1_4.paquetes no coincide")
        for k in METRICAS:
            v = sum(paquetes_ana[p][k] for p in muestra_nombres)
            if esp_m.get(k) != v:
                fallos_univ.append(
                    f"cobertura.muestra_m1_4.{k}: sellado={esp_m.get(k)} "
                    f"anatomia={v}")

    # el top-5 real debe coincidir tambien con ambitos.control_top5.real_muestra
    regs_top = [r for r in registros if r["paquete"] in set(top_obs)]
    real_top = _suma_real(regs_top)
    real_top_full = _estadisticos(real_top)
    sealed_top_real = ctrl["ambitos"]["control_top5"]["real_muestra"]
    for k in METRICAS:
        if sealed_top_real.get(k) != real_top[k]:
            fallos_univ.append(f"control_top5.real_muestra.{k} no coincide")
    for k in ("tasa_lam4_con_cadena", "tasa_lam4_sin_cadena",
              "enriquecimiento_lam4_sin_cadena", "tasa_sin_cadena",
              "tasa_lam2"):
        if sealed_top_real.get(k) != d6(real_top_full[k]):
            fallos_univ.append(f"control_top5.real_muestra.{k} d6 no coincide")
    if sealed_top_real.get("paquetes") != 5:
        fallos_univ.append("control_top5.real_muestra.paquetes != 5")

    salida["seleccion"] = {
        "universo": excluidos,
        "regla": "top-5 por (-sin_cadena, -cortes, paquete)",
        "top5_observado": top_obs,
        "excluidos_no_control": no_control,
        "cobertura_real": {clave: _resumen_cobertura(nombres) for clave, nombres in (
            ("control_top5", top_obs),
            ("excluidos_no_control", no_control),
            ("excluidos_todos", excluidos),
        )},
    }

    salida["validaciones"] = {
        "sha256_fuentes_y_autotest": {
            "sha256_control_cola_pesada_py": sha_ctrl_py,
            "sha256_control_cola_pesada_json": ctrl.get("sha256_script"),
            "sha256_nulo_grados_py": sha_ng_py,
            "sha256_nulo_grados_json": nulo.get("sha256_script"),
            "autotest_instrumento": at,
            "fallos": fallos_integridad,
        },
        "universo_y_reales": {
            "paquetes": len(excluidos),
            "top5_observado": top_obs,
            "fallos": fallos_univ + fallos_reales,
        },
    }
    if fallos_integridad or fallos_univ or fallos_reales:
        for f in fallos_integridad + fallos_univ + fallos_reales:
            print(f"  FALLO validacion previa: {f}", flush=True)
        return 1

    print(f"universo {len(excluidos)} paquetes; top5 real {top_obs}", flush=True)

    # 3) nulo sobre los 14 paquetes excluidos
    tareas = [(idx, rep) for idx in range(len(registros))
              for rep in range(REPLICAS)]
    max_workers = min(8, os.cpu_count() or 1)
    resultados = []
    with ProcessPoolExecutor(max_workers=max_workers,
                             initializer=_init_worker,
                             initargs=(registros,)) as pool:
        for res in pool.map(_tarea, tareas, chunksize=1):
            resultados.append(res)

    por_pkg_rep = {r["paquete"]: [dict(_vacio()) for _ in range(REPLICAS)]
                   for r in registros}
    por_pkg_tot = {r["paquete"]: {"aceptados": 0, "intentos": 0,
                                  "rechazados": 0, "rollbacks": 0}
                   for r in registros}
    for (idx, rep, acc, att, rs, br, cortes, sin_cadena, l4s, l4c,
         lam2, sin_lt4) in resultados:
        pkg = registros[idx]["paquete"]
        c = por_pkg_rep[pkg][rep]
        c["cortes"] = cortes
        c["sin_cadena"] = sin_cadena
        c["lam4_sin_cadena"] = l4s
        c["lam4_con_cadena"] = l4c
        c["lam2"] = lam2
        c["sin_lam_lt4"] = sin_lt4
        t = por_pkg_tot[pkg]
        t["aceptados"] += acc
        t["intentos"] += att
        t["rechazados"] += rs
        t["rollbacks"] += br

    for r in registros:
        pkg = r["paquete"]
        print(f"{pkg:16s} real {r['real']['cortes']} l4s {r['real']['lam4_sin_cadena']} "
              f"l4c {r['real']['lam4_con_cadena']} sin {r['real']['sin_cadena']} "
              f"| nulo swaps {por_pkg_tot[pkg]['aceptados']}", flush=True)

    # 4) validacion reproduccion exacta M1.5
    fallos_pkg = []
    fallos_agr = []
    for pkg in top_obs:
        real = _suma_real([r for r in registros if r["paquete"] == pkg][0:1])
        amb = ng.resumir_ambito(real, por_pkg_rep[pkg], {}, REPLICAS)
        sellado = ctrl["ambitos"][pkg]
        _comparar_dict(sellado["nulo"], amb["nulo"],
                       f"ambitos.{pkg}.nulo", fallos_pkg)
        for k, v in amb["real_muestra"].items():
            if sellado["real_muestra"].get(k) != v:
                fallos_pkg.append(
                    f"ambitos.{pkg}.real_muestra.{k}: sellado="
                    f"{sellado['real_muestra'].get(k)!r} regenerado={v!r}")
        rec = [r for r in registros if r["paquete"] == pkg][0]
        extra = {
            "n": rec["n"], "m": rec["m"],
            "objetivo_swaps": ENTREMEZCLA * rec["m"],
            "swaps_aceptados_total": por_pkg_tot[pkg]["aceptados"],
            "intentos_total": por_pkg_tot[pkg]["intentos"],
            "rechazos_total": por_pkg_tot[pkg]["rechazados"],
            "rollbacks_total": por_pkg_tot[pkg]["rollbacks"],
        }
        for k, v in extra.items():
            if sellado["real_muestra"].get(k) != v:
                fallos_pkg.append(
                    f"ambitos.{pkg}.real_muestra.{k}: sellado="
                    f"{sellado['real_muestra'].get(k)!r} regenerado={v!r}")

    series_agr_fijo = []
    for rep in range(REPLICAS):
        series_agr_fijo.append(_agregar([por_pkg_rep[p][rep] for p in top_obs]))
    amb_agr_fijo = ng.resumir_ambito(real_top, series_agr_fijo, {}, REPLICAS)
    _comparar_dict(ctrl["ambitos"]["control_top5"], amb_agr_fijo,
                   "ambitos.control_top5", fallos_agr)
    metricas_fijo = amb_agr_fijo["nulo"]["metricas"]
    sintesis_calc = {
        "control_top5_sin_cadena": {
            "real": amb_agr_fijo["real_muestra"]["tasa_sin_cadena"],
            "nulo_medio": metricas_fijo["tasa_sin_cadena"]["nulo_media"],
            "p_ge": metricas_fijo["tasa_sin_cadena"]["p_ge_exacta"],
            "p_le": metricas_fijo["tasa_sin_cadena"]["p_le_exacta"],
        },
        "control_top5_enriquecimiento_lam4_sin_cadena": {
            "real": amb_agr_fijo["real_muestra"]["enriquecimiento_lam4_sin_cadena"],
            "nulo_medio": metricas_fijo["enriquecimiento_lam4_sin_cadena"]["nulo_media"],
            "p_le": metricas_fijo["enriquecimiento_lam4_sin_cadena"]["p_le_exacta"],
            "p_ge": metricas_fijo["enriquecimiento_lam4_sin_cadena"]["p_ge_exacta"],
        },
        "control_top5_tasa_lam4_sin_cadena": {
            "real": amb_agr_fijo["real_muestra"]["tasa_lam4_sin_cadena"],
            "nulo_medio": metricas_fijo["tasa_lam4_sin_cadena"]["nulo_media"],
            "p_le": metricas_fijo["tasa_lam4_sin_cadena"]["p_le_exacta"],
            "p_ge": metricas_fijo["tasa_lam4_sin_cadena"]["p_ge_exacta"],
        },
        "control_top5_tasa_lam2": {
            "real": amb_agr_fijo["real_muestra"]["tasa_lam2"],
            "nulo_medio": metricas_fijo["tasa_lam2"]["nulo_media"],
            "p_ge": metricas_fijo["tasa_lam2"]["p_ge_exacta"],
            "p_le": metricas_fijo["tasa_lam2"]["p_le_exacta"],
        },
        "sin_lam_menor_4": sum(
            por_pkg_rep[p][rep]["sin_lam_lt4"]
            for p in top_obs for rep in range(REPLICAS)),
    }
    _comparar_dict(ctrl.get("sintesis"), sintesis_calc,
                   "sintesis", fallos_agr)

    # 5) nulo emparejado por seleccion
    seleccion_por_replica = []
    series_sel = []
    fallos_sel = []
    for rep in range(REPLICAS):
        orden = sorted(
            excluidos,
            key=lambda p: (-por_pkg_rep[p][rep]["sin_cadena"],
                           -por_pkg_rep[p][rep]["cortes"], p),
        )
        sel = orden[:TOPE]
        if len(sel) != TOPE or len(set(sel)) != TOPE:
            fallos_sel.append(f"replica {rep}: top5 invalido {sel}")
        agregado = _agregar([por_pkg_rep[p][rep] for p in sel])
        manual = {k: sum(por_pkg_rep[p][rep][k] for p in sel)
                  for k in METRICAS_SERIE}
        if agregado != manual:
            fallos_sel.append(f"replica {rep}: agregado no coincide con suma")
        seleccion_por_replica.append(sel)
        series_sel.append(agregado)

    frecuencia = {p: 0 for p in excluidos}
    distribucion_int = {}
    igual_obs = 0
    for sel in seleccion_por_replica:
        for p in sel:
            frecuencia[p] += 1
        inter = len(set(sel) & set(top_obs))
        distribucion_int[inter] = distribucion_int.get(inter, 0) + 1
        if sel == list(top_obs):
            igual_obs += 1

    # estadisticos observados y series de los dos nulos
    obs_est = _estadisticos(real_top)
    est_sel = [_estadisticos(a) for a in series_sel]
    est_fijo = [_estadisticos(a) for a in series_agr_fijo]

    res_sel = _resumen_todas(obs_est, est_sel)
    res_fijo = _resumen_todas(obs_est, est_fijo)

    # 6) validar y guardar todo antes de decidir
    fallos_todos = (fallos_pkg + fallos_agr + fallos_sel + fallos_previos)
    salida["validaciones"]["reproduccion_M1_5_por_paquete"] = {
        "paquetes": list(top_obs),
        "replicas": REPLICAS,
        "fallos": fallos_pkg,
    }
    salida["validaciones"]["reproduccion_M1_5_agregado"] = {
        "clave": "ambitos.control_top5",
        "sintesis": "control_cola_pesada.json:sintesis",
        "fallos": fallos_agr,
    }
    salida["validaciones"]["seleccion_emparejada"] = {
        "replicas": REPLICAS,
        "fallos": fallos_sel,
    }
    salida["validaciones"]["total_fallos"] = len(fallos_todos)
    if fallos_todos:
        for f in fallos_todos:
            print(f"  FALLO validacion: {f}", flush=True)
        return 1

    # diagnostico y series del nulo
    paquetes_out = {}
    for r in registros:
        pkg = r["paquete"]
        real_out = dict(real_por_pkg[pkg])
        real_out.update({
            "n": r["n"], "m": r["m"],
            "objetivo_swaps": ENTREMEZCLA * r["m"],
            "swaps_aceptados_total": por_pkg_tot[pkg]["aceptados"],
            "intentos_total": por_pkg_tot[pkg]["intentos"],
            "rechazos_total": por_pkg_tot[pkg]["rechazados"],
            "rollbacks_total": por_pkg_tot[pkg]["rollbacks"],
        })
        series_pkg = por_pkg_rep[pkg]
        resumen_nulo = {
            k: ng.resumir_serie(series_pkg, k, REPLICAS)
            for k in METRICAS
        }
        paquetes_out[pkg] = {
            "real": real_out,
            "series": series_pkg,
            "resumen_nulo": resumen_nulo,
        }

    def _media_series(series, campo):
        return sum(s[campo] for s in series) / Fraction(REPLICAS)

    medios_fijo = {k: d6(_media_series(series_agr_fijo, k)) for k in METRICAS}
    medios_sel = {k: d6(_media_series(series_sel, k)) for k in METRICAS}
    salida["nulo_seleccionado"] = {
        "universo": excluidos,
        "top5_observado": top_obs,
        "real_agregado_top5": {k: real_top[k] for k in METRICAS},
        "paquetes": paquetes_out,
        "seleccion_por_replica": seleccion_por_replica,
        "series_seleccionadas": series_sel,
        "frecuencia_seleccion": frecuencia,
        "replicas_igual_al_observado": igual_obs,
        "distribucion_interseccion": {
            str(k): distribucion_int[k] for k in sorted(distribucion_int)
        },
        "comparacion_medias_fijo_vs_seleccion": {
            "conjunto_fijo_top5": medios_fijo,
            "emparejado_por_seleccion": medios_sel,
        },
    }

    # primario
    prim = res_sel["tasa_lam4_con_cadena"]
    prim_fijo = res_fijo["tasa_lam4_con_cadena"]
    ver_prim = _veredicto_primario(prim)
    salida["H_LAMBDA4_SELECCION"] = {
        "veredicto": ver_prim,
        "estadistico_primario": "tasa_lam4_con_cadena = lam4_con_cadena / cortes",
        "observado": {
            "real": prim["real"], "real_exacta": prim["real_exacta"],
        },
        "nulo_emparejado_por_seleccion": prim,
        "referencia_conjunto_fijo_M1_5": prim_fijo,
        "criterio": (
            "DEFICIT_LAMBDA4_CON_NO_EXPLICADO_POR_SELECCION si p_le=1/65; "
            "EXCESO_LAMBDA4_CON_NO_EXPLICADO_POR_SELECCION si p_ge=1/65; "
            "COMPATIBLE_CON_SELECCION en otro caso"),
        "fallos": [],
    }

    # secundarios
    sec_out = {}
    sec_out["1_q4"] = {
        "definicion": "q4 = lam4_con_cadena / (lam4_con_cadena + lam4_sin_cadena)",
        "veredicto": _veredicto_composicion(res_sel["q4"]),
        "nulo_emparejado_por_seleccion": res_sel["q4"],
        "referencia_conjunto_fijo_M1_5": res_fijo["q4"],
        "criterio": (
            "CONCENTRACION_EN_CON_NO_EXPLICADA_POR_SELECCION si p_le=1/65; "
            "CONCENTRACION_EN_SIN_NO_EXPLICADA_POR_SELECCION si p_ge=1/65; "
            "COMPATIBLE_CON_SELECCION en otro caso"),
    }
    for idx, (clave, nombre) in enumerate((
            ("2_tasa_lam4_sin_cadena", "tasa_lam4_sin_cadena"),
            ("3_enriquecimiento_lam4_sin_cadena",
             "enriquecimiento_lam4_sin_cadena"),
            ("4_tasa_sin_cadena_P2", "tasa_sin_cadena"),
            ("5_tasa_lam2_P1", "tasa_lam2"),
    ), start=2):
        r = res_sel[nombre]
        sec_out[clave] = {
            "definicion": nombre,
            "veredicto": _veredicto_generico(r),
            "nulo_emparejado_por_seleccion": r,
            "referencia_conjunto_fijo_M1_5": res_fijo[nombre],
            "criterio": (
                "EXCESO_NO_EXPLICADO_POR_SELECCION si p_ge=1/65; "
                "DEFICIT_NO_EXPLICADO_POR_SELECCION si p_le=1/65; "
                "COMPATIBLE_CON_SELECCION en otro caso"),
        }

    # 6) R_cs bajo seleccion y referencia fija/M1.7
    def _media_frac(clave):
        vals = [e[clave] for e in est_sel if e[clave] is not None]
        return sum(vals, Fraction(0)) / len(vals)

    def _media_frac_fija(clave):
        vals = [e[clave] for e in est_fijo if e[clave] is not None]
        return sum(vals, Fraction(0)) / len(vals)

    obs_con = obs_est["tasa_lam4_con_cadena"]
    obs_sin = obs_est["tasa_lam4_sin_cadena"]
    mar_con = _media_frac("tasa_lam4_con_cadena")
    mar_sin = _media_frac("tasa_lam4_sin_cadena")
    R_cs_sel = (mar_con / obs_con) / (mar_sin / obs_sin)
    maf_con = _media_frac_fija("tasa_lam4_con_cadena")
    maf_sin = _media_frac_fija("tasa_lam4_sin_cadena")
    R_cs_fijo_reg = (maf_con / obs_con) / (maf_sin / obs_sin)

    sealed_m = ctrl["ambitos"]["control_top5"]["nulo"]["metricas"]
    s_con = frac_txt(sealed_m["tasa_lam4_con_cadena"]["nulo_media"]) / \
        frac_txt(sealed_m["tasa_lam4_con_cadena"]["real_muestra_exacta"])
    s_sin = frac_txt(sealed_m["tasa_lam4_sin_cadena"]["nulo_media"]) / \
        frac_txt(sealed_m["tasa_lam4_sin_cadena"]["real_muestra_exacta"])
    R_cs_m17 = s_con / s_sin
    # contraste de que la derivacion coincide con el sellado de M1.7
    fallos_rcs = []
    rcs_h7 = h7.get("H_LAMBDA4_CON", {}).get(
        "ambito_secundario_top5", {}).get("R_cs")
    if rcs_h7 is not None and frac_txt(rcs_h7) != R_cs_m17:
        fallos_rcs.append(
            f"R_cs M1.7 sellado={rcs_h7} derivado={exacta(R_cs_m17)}")
    ver_rcs = ("SUPRESION_CONCENTRADA_EN_CON_SOSTENIDA"
               if R_cs_sel > 1 and frac_txt(prim["p_le_exacta"]) == UNO_65
               else "NO_SOSTENIDA")
    sec_out["6_R_cs_sel"] = {
        "definicion": (
            "(media_nula_sel(tasa_lam4_con)/tasa_real_lam4_con) / "
            "(media_nula_sel(tasa_lam4_sin)/tasa_real_lam4_sin)"),
        "veredicto": ver_rcs,
        "R_cs_sel": exacta(R_cs_sel), "R_cs_sel_d6": d6(R_cs_sel),
        "R_cs_conjunto_fijo_regenerado": exacta(R_cs_fijo_reg),
        "R_cs_conjunto_fijo_regenerado_d6": d6(R_cs_fijo_reg),
        "R_cs_M1_7_sellado": rcs_h7,
        "R_cs_M1_7_sellado_derivado": exacta(R_cs_m17),
        "R_cs_M1_7_sellado_d6": d6(R_cs_m17),
        "criterio": (
            "SUPRESION_CONCENTRADA_EN_CON_SOSTENIDA si R_cs_sel>1 y el "
            "estadistico primario tiene p_le=1/65; NO_SOSTENIDA en otro caso"),
        "fallos": fallos_rcs,
    }
    if fallos_rcs:
        for f in fallos_rcs:
            print(f"  FALLO validacion R_cs: {f}", flush=True)
        return 1

    salida["secundarios"] = sec_out
    salida["veredictos"] = [
        {"id": 1, "hipotesis": "H_LAMBDA4_SELECCION", "veredicto": ver_prim},
        {"id": 2, "hipotesis": "q4", "veredicto": sec_out["1_q4"]["veredicto"]},
        {"id": 3, "hipotesis": "tasa_lam4_sin_cadena",
         "veredicto": sec_out["2_tasa_lam4_sin_cadena"]["veredicto"]},
        {"id": 4, "hipotesis": "enriquecimiento_lam4_sin_cadena",
         "veredicto": sec_out["3_enriquecimiento_lam4_sin_cadena"]["veredicto"]},
        {"id": 5, "hipotesis": "tasa_sin_cadena_P2",
         "veredicto": sec_out["4_tasa_sin_cadena_P2"]["veredicto"]},
        {"id": 6, "hipotesis": "tasa_lam2_P1",
         "veredicto": sec_out["5_tasa_lam2_P1"]["veredicto"]},
        {"id": 7, "hipotesis": "R_cs_sel",
         "veredicto": sec_out["6_R_cs_sel"]["veredicto"]},
    ]

    print(f"primario H_LAMBDA4_SELECCION: {ver_prim} "
          f"real {prim['real']} nulo_sel media {prim['nulo_media']} "
          f"p_le {prim['p_le_exacta']} p_ge {prim['p_ge_exacta']}", flush=True)
    print(f"  q4: {sec_out['1_q4']['veredicto']} p_le "
          f"{res_sel['q4']['p_le_exacta']} p_ge {res_sel['q4']['p_ge_exacta']}",
          flush=True)
    print(f"  R_cs_sel {d6(R_cs_sel)} ({ver_rcs}); "
          f"R_cs_fijo {d6(R_cs_fijo_reg)}; R_cs_M1.7 {rcs_h7}", flush=True)
    print(f"  replicas top5==obs: {igual_obs}; frecuencia {frecuencia}",
          flush=True)

    (AQUI / SALIDA).write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print(f"-> {SALIDA}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(medir())
