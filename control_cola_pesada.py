#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Control de cola pesada del nulo de grados (corte M1.5).

`nulo_grados.py` (M1.4) corrio sobre una muestra estratificada que dejo fuera
de wheels a los paquetes con mas cortes sin cadena (`twilio`, `stripe`,
`prefect`, `wandb`, `pinecone`), por lo que la tasa sin cadena de la muestra
(2.81 %) no reproducia la del corpus wheels (5.19 %). Este control cierra esa
laguna con el **mismo** nulo (`R = 64`, `splitmix64`, semilla SHA-256 de
`20261228|familia|paquete|replica`, `10*m` swaps aceptados, fuertemente
conexo) sobre los cinco paquetes excluidos que concentran la diferencia:
el top-5 por `|sin cadena|` de wheels fuera de la muestra (que incluye
`twilio` y `stripe`).

El conjunto se fija a partir de `nulo_grados.json` y `anatomia_lam4.json`,
sin mirar ningun nulo; se valida el camino rapido contra `cortes_de_paquete`
y los recuentos reales contra `anatomia_lam4.json` antes de correr nada.
Pregunta: ?sobrevive el deficit de `lambda = 4` sin cadena (`real < nulo`) y
que ocurre con P2 (tasa sin cadena) en esta cola pesada?

Sin red, sin `float`, sin reloj; `Fraction` y enteros en toda decision; rutas
relativas en el JSON. No escribe fuera de su directorio.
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
from marco import Abs, _rel, aristas_de, cargar_familia, cortes_de_paquete, familias  # noqa: E402

import nulo_grados as ng  # noqa: E402

FAM = "wheels_29"
TOPE = 5
SALIDA = "control_cola_pesada.json"
NULO_JSON = "nulo_grados.json"
ANATOMIA_JSON = "anatomia_lam4.json"
REPLICAS = ng.REPLICAS
ENTREMEZCLA = ng.ENTREMEZCLA
MASTER = ng.MASTER


def _fijar_control():
    """Top-5 de wheels fuera de la muestra M1.4 por |sin cadena| (fijado a priori)."""
    ruta_n = AQUI / NULO_JSON
    ruta_a = AQUI / ANATOMIA_JSON
    if not ruta_n.exists() or not ruta_a.exists():
        raise FileNotFoundError(f"faltan {NULO_JSON} o {ANATOMIA_JSON}")
    nulo = json.loads(ruta_n.read_text(encoding="utf-8"))
    anat = json.loads(ruta_a.read_text(encoding="utf-8"))

    fallos = []
    sha_py = hashlib.sha256((AQUI / "nulo_grados.py").read_bytes()).hexdigest()
    if nulo.get("sha256_script") != sha_py:
        fallos.append("sha256_script de nulo_grados.py no coincide con nulo_grados.json")

    muestra = sorted(p["paquete"] for p in nulo["muestra"][FAM]["paquetes"])
    conj_muestra = set(muestra)
    paquetes_ana = anat["familias"][FAM]["paquetes"]
    excluidos = sorted(
        (p for p in paquetes_ana if p not in conj_muestra),
        key=lambda p: (-paquetes_ana[p]["sin_cadena"],
                       -paquetes_ana[p]["cortes"], p),
    )
    top = excluidos[:TOPE]
    if not (len(top) == TOPE and "twilio" in top and "stripe" in top):
        fallos.append("el top-5 excluido no contiene twilio/stripe como se esperaba")

    def resumen_lista(nombres):
        return {
            "paquetes": nombres,
            "cortes": sum(paquetes_ana[p]["cortes"] for p in nombres),
            "lam2": sum(paquetes_ana[p]["lam2"] for p in nombres),
            "sin_cadena": sum(paquetes_ana[p]["sin_cadena"] for p in nombres),
            "lam4_sin_cadena": sum(paquetes_ana[p]["lam4_sin_cadena"] for p in nombres),
            "lam4_con_cadena": sum(paquetes_ana[p]["lam4_con_cadena"] for p in nombres),
        }

    cobertura = {
        "muestra_m1_4": resumen_lista(muestra),
        "excluidos_todos": resumen_lista(excluidos),
        "control_top5": resumen_lista(top),
        "excluidos_no_control": resumen_lista(
            [p for p in excluidos if p not in set(top)]),
        "corpus_wheels": {
            "paquetes": len(paquetes_ana),
            "cortes": anat["familias"][FAM]["resumen"]["cortes"],
            "lam2": anat["familias"][FAM]["resumen"]["lam2"],
            "sin_cadena": anat["familias"][FAM]["resumen"]["sin_cadena"],
            "lam4_sin_cadena": anat["familias"][FAM]["resumen"]["lam4_sin_cadena"],
            "lam4_con_cadena": anat["familias"][FAM]["resumen"]["lam4_con_cadena"],
        },
    }

    detalle_excluidos = []
    for p in excluidos:
        v = paquetes_ana[p]
        detalle_excluidos.append({
            "paquete": p,
            "en_control": p in set(top),
            "n_L": v["n_L"], "aristas_L": v["aristas_L"],
            "cortes": v["cortes"], "lam2": v["lam2"],
            "sin_cadena": v["sin_cadena"],
            "lam4_sin_cadena": v["lam4_sin_cadena"],
            "lam4_con_cadena": v["lam4_con_cadena"],
        })

    # top-5 global de wheels (para dejar explicita la lectura alternativa)
    top_global = sorted(
        paquetes_ana,
        key=lambda p: (-paquetes_ana[p]["sin_cadena"],
                       -paquetes_ana[p]["cortes"], p),
    )[:TOPE]
    top5_global = []
    for p in top_global:
        v = paquetes_ana[p]
        top5_global.append({
            "paquete": p, "en_muestra_m1_4": p in conj_muestra,
            "en_control": p in set(top),
            "cortes": v["cortes"], "sin_cadena": v["sin_cadena"],
            "lam4_sin_cadena": v["lam4_sin_cadena"],
        })

    referencia = {
        "nulo_grados_json": NULO_JSON,
        "anatomia_json": ANATOMIA_JSON,
        "sha256_nulo_grados_py": sha_py,
        "sha256_script_nulo_json": nulo["sha256_script"],
        "muestra_wheels_m1_4": {
            "real": nulo["ambitos"][FAM]["real_muestra"],
            "nulo": nulo["ambitos"][FAM]["nulo"]["estadisticas"],
            "metricas": nulo["ambitos"][FAM]["nulo"]["metricas"],
        },
        "top5_global_wheels": top5_global,
    }
    return top, detalle_excluidos, cobertura, referencia, fallos, paquetes_ana


def _construir_registros(nombres, paquetes_ana):
    bruto, _, _ = cargar_familia(FAM)
    registros = []
    validacion = {"paquetes": 0, "fallos": 0, "cortes_sellado": 0,
                  "cortes_rapido": 0, "anatomia_fallos": 0}
    for pkg in nombres:
        p = bruto["paquetes"][pkg]
        filas, g, aL = cortes_de_paquete(p["nodos"], aristas_de(p), Abs(2))
        ln = sorted(g["ln"])
        idx = {v: i for i, v in enumerate(ln)}
        n = len(ln)
        edges = tuple(sorted((idx[u], idx[v])
                             for u in ln for v, _ in aL.get(u, ())))
        if n != paquetes_ana[pkg]["n_L"] or len(edges) != paquetes_ana[pkg]["aristas_L"]:
            raise AssertionError(f"tamano inesperado en {pkg}")
        if len(edges) != len(set(edges)) or any(a == b for a, b in edges):
            raise AssertionError(f"grafo no simple en {pkg}")
        real_sellado = Counter((x["lam"], x["cadena"]) for x in filas)
        lista_rapida, _ = ng.medir_aristas(n, edges)
        real_rapido = Counter(lista_rapida)
        mal = real_sellado != real_rapido
        real = ng.metricas_de(lista_rapida)
        a = paquetes_ana[pkg]
        mal_ana = any(real[k] != a[k] for k in
                      ("cortes", "lam2", "sin_cadena", "lam4_sin_cadena",
                       "lam4_con_cadena"))
        validacion["paquetes"] += 1
        validacion["fallos"] += int(mal)
        validacion["anatomia_fallos"] += int(mal_ana)
        validacion["cortes_sellado"] += sum(real_sellado.values())
        validacion["cortes_rapido"] += sum(real_rapido.values())
        if mal:
            print(f"  DISCREPANCIA {pkg}: sellado={dict(real_sellado)} "
                  f"rapido={dict(real_rapido)}", flush=True)
        if mal_ana:
            print(f"  DISCREPANCIA anatomia {pkg}: real={real} "
                  f"anatomia={a}", flush=True)
        real["paquete"] = pkg
        registros.append({
            "familia": FAM, "paquete": pkg,
            "n": n, "m": len(edges), "edges": edges, "real": real,
        })
    return registros, validacion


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
    for k in ("cortes", "sin_cadena", "lam4_sin_cadena",
              "lam4_con_cadena", "lam2"):
        out[k] = sum(r["real"][k] for r in regs)
    return out


def medir():
    salida = {
        "experimento": ("control de cola pesada: nulo de grados preservados "
                        "sobre los paquetes de wheels excluidos de la muestra "
                        "estratificada que concentran la tasa sin cadena"),
        "sha256_script": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "definicion": ("nulo Maslov-Sneppen identico al de M1.4: swaps "
                       "(a,b),(c,d)->(a,d),(c,b) que preservan grado de entrada y salida "
                       "de cada vertice de L, sin auto-lazos ni arcos repetidos; lote "
                       "aceptado solo si el digrafo sigue siendo fuertemente conexo. "
                       "Cada replica parte del grafo real y aplica 10*m swaps aceptados."),
        "semilla_maestra": MASTER,
        "replicas": REPLICAS,
        "entremezcla_swaps_por_arco": ENTREMEZCLA,
        "derivacion_semilla": ("SHA-256 de '20261228|familia|paquete|replica'; "
                               "primeros 8 bytes como entero big-endian -> splitmix64 "
                               "(misma funcion que nulo_grados.py)"),
        "seleccion": ("top-5 de paquetes de wheels_29 fuera de la muestra de "
                      "nulo_grados.py, ordenados por (-sin_cadena, -cortes, "
                      "paquete) sobre anatomia_lam4.json; incluye twilio y stripe. "
                      "Conjunto fijado antes de generar el nulo; el control es "
                      "condicional a este conjunto (seleccionado por cola pesada), "
                      "no una muestra aleatoria."),
        "p_valores": ("(1 + #{replicas con metrica >= real})/(R+1) y analogo <=; "
                      "Monte Carlo exacto con R=64"),
        "compuerta": Abs(2).etiqueta(),
        "fuentes": {f: {k: (_rel(v) if isinstance(v, Path) else v)
                        for k, v in d.items()}
                    for f, d in familias().items()},
    }

    top, detalle_excluidos, cobertura, referencia, fallos, paquetes_ana = \
        _fijar_control()
    salida["seleccion_detalle"] = {
        "control_top5": top,
        "excluidos_wheels": detalle_excluidos,
        "cobertura": cobertura,
    }
    salida["referencia_m1_4"] = referencia
    if fallos:
        for f in fallos:
            print(f"  fallo seleccion: {f}", flush=True)
        return 1

    at = ng.autotest_rapido()
    salida["autotest_instrumento"] = at
    print(f"autotest camino rapido: {at['casos']} casos, fallos {at['fallos']}",
          flush=True)
    if at["fallos"]:
        return 1

    registros, validacion = _construir_registros(top, paquetes_ana)
    salida["validacion_instrumento"] = validacion
    print(f"validacion: {validacion['paquetes']} paquetes, fallos "
          f"{validacion['fallos']}, anatomia fallos {validacion['anatomia_fallos']}, "
          f"cortes {validacion['cortes_sellado']}", flush=True)
    if validacion["fallos"] or validacion["anatomia_fallos"]:
        return 1

    tareas = [(idx, rep) for idx in range(len(registros))
              for rep in range(REPLICAS)]
    max_workers = min(8, os.cpu_count() or 1)
    resultados = []
    with ProcessPoolExecutor(max_workers=max_workers,
                             initializer=_init_worker,
                             initargs=(registros,)) as pool:
        for res in pool.map(_tarea, tareas, chunksize=1):
            resultados.append(res)

    R = REPLICAS
    por_pkg_rep = {r["paquete"]: [dict(_vacio()) for _ in range(R)]
                   for r in registros}
    por_pkg_tot = {r["paquete"]: {"aceptados": 0, "intentos": 0,
                                  "rechazados": 0, "rollbacks": 0}
                   for r in registros}
    for (idx, rep, acc, att, rs, br, cortes, sin_cadena, l4s, l4c,
         lam2, sin_lt4) in resultados:
        pkg = registros[idx]["paquete"]
        c = por_pkg_rep[pkg][rep]
        c["cortes"] += cortes
        c["sin_cadena"] += sin_cadena
        c["lam4_sin_cadena"] += l4s
        c["lam4_con_cadena"] += l4c
        c["lam2"] += lam2
        c["sin_lam_lt4"] += sin_lt4
        t = por_pkg_tot[pkg]
        t["aceptados"] += acc
        t["intentos"] += att
        t["rechazados"] += rs
        t["rollbacks"] += br

    ambitos = {}
    for rec in registros:
        pkg = rec["paquete"]
        real = _suma_real([rec])
        ambitos[pkg] = ng.resumir_ambito(real, por_pkg_rep[pkg], {}, R)
        ambitos[pkg]["real_muestra"] = {
            **ambitos[pkg]["real_muestra"],
            **{"n": rec["n"], "m": rec["m"],
               "objetivo_swaps": ENTREMEZCLA * rec["m"],
               "swaps_aceptados_total": por_pkg_tot[pkg]["aceptados"],
               "intentos_total": por_pkg_tot[pkg]["intentos"],
               "rechazos_total": por_pkg_tot[pkg]["rechazados"],
               "rollbacks_total": por_pkg_tot[pkg]["rollbacks"]},
        }
        m = ambitos[pkg]["nulo"]["metricas"]
        print(f"{pkg:10s} real sin {real['sin_cadena']}/{real['cortes']} "
              f"l4s {real['lam4_sin_cadena']} lam2 {real['lam2']} | "
              f"nulo l4s medio {ambitos[pkg]['nulo']['estadisticas']['lam4_sin_cadena']['media']} "
              f"p_le(lam4_sin) {m['tasa_lam4_sin_cadena']['p_le_exacta']} "
              f"p_le(enr) {m['enriquecimiento_lam4_sin_cadena']['p_le_exacta']} "
              f"p_le(lam2) {m['tasa_lam2']['p_le_exacta']} "
              f"p_ge(sin) {m['tasa_sin_cadena']['p_ge_exacta']}", flush=True)

    series_agr = []
    for rep in range(R):
        c = _vacio()
        for pkg in por_pkg_rep:
            for k in c:
                c[k] += por_pkg_rep[pkg][rep][k]
        series_agr.append(c)
    real_agr = _suma_real(registros)
    ambitos["control_top5"] = ng.resumir_ambito(real_agr, series_agr, {}, R)
    m = ambitos["control_top5"]["nulo"]["metricas"]
    print(f"CONTROL top5 real sin {real_agr['sin_cadena']}/{real_agr['cortes']} "
          f"l4s {real_agr['lam4_sin_cadena']} lam2 {real_agr['lam2']} | "
          f"nulo l4s medio "
          f"{ambitos['control_top5']['nulo']['estadisticas']['lam4_sin_cadena']['media']} "
          f"p_le(lam4_sin) {m['tasa_lam4_sin_cadena']['p_le_exacta']} "
          f"p_le(enr) {m['enriquecimiento_lam4_sin_cadena']['p_le_exacta']} "
          f"p_le(lam2) {m['tasa_lam2']['p_le_exacta']} "
          f"p_ge(sin) {m['tasa_sin_cadena']['p_ge_exacta']}", flush=True)

    salida["ambitos"] = ambitos

    # sintesis de veredicto (solo hechos numericos, sin red)
    adm = ambitos["control_top5"]
    metricas = adm["nulo"]["metricas"]
    salida["sintesis"] = {
        "control_top5_sin_cadena": {
            "real": adm["real_muestra"]["tasa_sin_cadena"],
            "nulo_medio": metricas["tasa_sin_cadena"]["nulo_media"],
            "p_ge": metricas["tasa_sin_cadena"]["p_ge_exacta"],
            "p_le": metricas["tasa_sin_cadena"]["p_le_exacta"],
        },
        "control_top5_enriquecimiento_lam4_sin_cadena": {
            "real": adm["real_muestra"]["enriquecimiento_lam4_sin_cadena"],
            "nulo_medio": metricas["enriquecimiento_lam4_sin_cadena"]["nulo_media"],
            "p_le": metricas["enriquecimiento_lam4_sin_cadena"]["p_le_exacta"],
            "p_ge": metricas["enriquecimiento_lam4_sin_cadena"]["p_ge_exacta"],
        },
        "control_top5_tasa_lam4_sin_cadena": {
            "real": adm["real_muestra"]["tasa_lam4_sin_cadena"],
            "nulo_medio": metricas["tasa_lam4_sin_cadena"]["nulo_media"],
            "p_le": metricas["tasa_lam4_sin_cadena"]["p_le_exacta"],
            "p_ge": metricas["tasa_lam4_sin_cadena"]["p_ge_exacta"],
        },
        "control_top5_tasa_lam2": {
            "real": adm["real_muestra"]["tasa_lam2"],
            "nulo_medio": metricas["tasa_lam2"]["nulo_media"],
            "p_ge": metricas["tasa_lam2"]["p_ge_exacta"],
            "p_le": metricas["tasa_lam2"]["p_le_exacta"],
        },
        "sin_lam_menor_4": sum(
            s["sin_lam_lt4"] for pkg in por_pkg_rep for s in por_pkg_rep[pkg]),
    }
    fallos_cruce = []
    if referencia["sha256_nulo_grados_py"] != referencia["sha256_script_nulo_json"]:
        fallos_cruce.append("sha256_script de nulo_grados.py no coincide")
    if validacion["fallos"]:
        fallos_cruce.append(f"{validacion['fallos']} paquetes con rapido != sellado")
    if validacion["anatomia_fallos"]:
        fallos_cruce.append(
            f"{validacion['anatomia_fallos']} paquetes con real != anatomia_lam4")
    salida["control_cruzado"] = {
        "nulo_grados_json": NULO_JSON,
        "anatomia_json": ANATOMIA_JSON,
        "coincide": not fallos_cruce,
        "fallos": fallos_cruce,
    }

    (AQUI / SALIDA).write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print(f"-> {SALIDA}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(medir())
