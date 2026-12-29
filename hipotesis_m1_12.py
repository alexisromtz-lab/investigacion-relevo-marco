#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M1.12: escala, concentracion de grado y unidad de paquete.

Ejecuta el prerregistro congelado en PREREGISTRO_M1_12.md. Extiende la muestra
M1.4 de 57 paquetes con los 14 paquetes adicionales de wheels_29 ya fijados en
M1.10 (71 paquetes con nulo de grados R=64), reproduce exacto el nulo M1.4 y
su lectura de lado M1.11, contrasta la polaridad sin gigantes, los gigantes, la
escalera completa de wheels_29, pruebas exactas de rango y de permutacion por
paquete.

Solo int/Fraction; cero float, cero red, cero reloj, cero rutas absolutas en
el artefacto JSON. Salida determinista.
"""
import hashlib
import json
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from math import comb
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import nulo_grados as ng  # noqa: E402
import hipotesis_m1_11 as m11  # noqa: E402
from marco import (Abs, _rel, aristas_de, cargar_familia,  # noqa: E402
                   cortes_de_paquete, familias)

PREREG = AQUI / "PREREGISTRO_M1_12.md"
NULO_JSON = AQUI / "nulo_grados.json"
M11_JSON = AQUI / "hipotesis_m1_11.json"
M10_JSON = AQUI / "hipotesis_m1_10.json"
SALIDA = AQUI / "hipotesis_m1_12.json"

FAM_ORDEN = ["T3", "wheels_29", "pypi_90"]
SCOPES = FAM_ORDEN + ["agregado"]
ESTRATOS = ("all", "lam2", "long", "sin")
CAMPOS_BASE = ("cortes", "sin_cadena", "lam4_sin_cadena",
               "lam4_con_cadena", "lam2")
CAMPOS_BASE_LT4 = CAMPOS_BASE + ("sin_lam_lt4",)
CAMPOS_SERIE_M10 = ("cortes", "lam2", "lam4_con_cadena",
                    "lam4_sin_cadena", "sin_cadena", "sin_lam_lt4")
COVARIABLES_ESCALA = ("n", "m", "densidad")
COVARIABLES_CONCENTRACION = ("cuota_salida", "cuota_entrada",
                             "cuota_total")
CLASES = ("EXTREMO_RETURN_PROPIO_NULO",
          "EXTREMO_FORWARD_PROPIO_NULO",
          "COMPATIBLE_PROPIO_NULO",
          "SIN_DATOS_PROPIO_NULO")
MASTER = ng.MASTER
REPLICAS = ng.REPLICAS
ENTREMEZCLA = ng.ENTREMEZCLA
R_PERM = 4096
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


# ------------------------------------------------------------- covariables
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


# --------------------------------------------------------- registros reales
def _preparar_registro(bruto, fam, pkg, estrato, en_muestra):
    fallos = []
    p = bruto["paquetes"][pkg]
    filas, g, aL = cortes_de_paquete(
        p["nodos"], aristas_de(p), Abs(2))
    ln = sorted(g["ln"])
    idx = {v: i for i, v in enumerate(ln)}
    n = len(ln)
    names = tuple(p["nodos"][v] for v in ln)
    edges = tuple(sorted(
        (idx[u], idx[v]) for u in ln for v, _ in aL.get(u, ())))
    if n < 1:
        fallos.append(f"{fam}:{pkg}: n<1")
    if len(edges) != len(set(edges)) or any(a == b for a, b in edges):
        fallos.append(f"{fam}:{pkg}: grafo no simple")
    mo = g["max_out"]
    ext = ((g["tam"][mo], g["nombre"][mo]) if mo is not None else None)
    lista, _br = m11.medir_aristas_lado(n, edges, names, ext)
    c_sellado = Counter(
        (f["lam"], f["cadena"], f["lado"]) for f in filas)
    c_rapido = Counter(lista)
    if c_sellado != c_rapido:
        fallos.append(
            f"{fam}:{pkg}: multiconjunto (lam,cadena,lado) difiere")
    met, side = m11.metricas_lado(lista)
    cov = covariables_de(n, edges)
    rec = {
        "familia": fam, "paquete": pkg, "en_muestra": en_muestra,
        "estrato": estrato, "n": n, "m": len(edges), "edges": edges,
        "names": names, "ext": ext, "real_met": met, "real_side": side,
        "cov": cov,
    }
    return rec, fallos


def construir_registros(brutos, nulo_json, m10_json):
    fallos = []
    registros = []
    muestra_info = {}
    extras_ref = m10_json["nulo_seleccionado"]["paquetes"]
    extras_nombres = sorted(extras_ref.keys())
    if len(extras_nombres) != 14:
        fallos.append(
            f"extras M1.10: se esperaban 14, hay {len(extras_nombres)}")
    esperados_fam = {"T3": 15, "wheels_29": 15, "pypi_90": 27}
    for fam in FAM_ORDEN:
        infos = nulo_json["muestra"][fam]["paquetes"]
        if len(infos) != esperados_fam[fam]:
            fallos.append(
                f"muestra {fam}: se esperaban {esperados_fam[fam]}, "
                f"hay {len(infos)}")
        for pinfo in infos:
            pkg = pinfo["paquete"]
            key = (fam, pkg)
            if key in muestra_info:
                fallos.append(f"muestra duplicada {fam}:{pkg}")
            rec, fs = _preparar_registro(
                brutos[fam], fam, pkg, pinfo["estrato"], True)
            fallos.extend(fs)
            for campo, valor in (
                    ("n", rec["n"]), ("m", rec["m"]),
                    ("estrato", rec["estrato"]),
                    ("objetivo_swaps", ENTREMEZCLA * rec["m"])):
                if pinfo.get(campo) != valor:
                    fallos.append(
                        f"{fam}:{pkg}.{campo}: sellado={pinfo.get(campo)!r} "
                        f"medido={valor!r}")
            for campo_ref, campo_met in (
                    ("cortes_reales", "cortes"),
                    ("sin_cadena_reales", "sin_cadena"),
                    ("lam4_sin_cadena_reales", "lam4_sin_cadena"),
                    ("lam4_con_cadena_reales", "lam4_con_cadena"),
                    ("lam2_reales", "lam2")):
                if pinfo.get(campo_ref) != rec["real_met"][campo_met]:
                    fallos.append(
                        f"{fam}:{pkg}.{campo_ref}: "
                        f"sellado={pinfo.get(campo_ref)!r} "
                        f"medido={rec['real_met'][campo_met]!r}")
            muestra_info[key] = pinfo
            registros.append(rec)

    sample_keys = set(muestra_info.keys())
    refs_m10 = {}
    for pkg in extras_nombres:
        key = ("wheels_29", pkg)
        if key in sample_keys:
            fallos.append(f"extra M1.10 solapa muestra: wheels_29:{pkg}")
        if pkg not in brutos["wheels_29"]["paquetes"]:
            fallos.append(f"extra M1.10 no existe en wheels_29: {pkg}")
            continue
        rec, fs = _preparar_registro(
            brutos["wheels_29"], "wheels_29", pkg, None, False)
        fallos.extend(fs)
        ref = extras_ref[pkg]["real"]
        refs_m10[key] = ref
        comp = {
            "n": rec["n"], "m": rec["m"],
            "objetivo_swaps": ENTREMEZCLA * rec["m"],
            "cortes": rec["real_met"]["cortes"],
            "sin_cadena": rec["real_met"]["sin_cadena"],
            "lam4_sin_cadena": rec["real_met"]["lam4_sin_cadena"],
            "lam4_con_cadena": rec["real_met"]["lam4_con_cadena"],
            "lam2": rec["real_met"]["lam2"],
            "sin_lam_lt4": rec["real_met"]["sin_lam_lt4"],
        }
        for campo, valor in comp.items():
            if ref.get(campo) != valor:
                fallos.append(
                    f"M1.10 wheels_29:{pkg}.{campo}: "
                    f"sellado={ref.get(campo)!r} medido={valor!r}")
        if ref.get("paquete") != pkg:
            fallos.append(f"M1.10 wheels_29:{pkg}.paquete difiere")
        registros.append(rec)

    extras_keys = {("wheels_29", p) for p in extras_nombres}
    wheels_keys = {k for k in (sample_keys | extras_keys) if k[0] == "wheels_29"}
    wheels_bruto = set(brutos["wheels_29"]["paquetes"].keys())
    if len(wheels_keys) != 29:
        fallos.append(f"escalera wheels_29: {len(wheels_keys)} != 29")
    if {k[1] for k in wheels_keys} != wheels_bruto:
        fallos.append("escalera wheels_29 no coincide con sellado")
    if len(registros) != 71:
        fallos.append(f"registros totales: {len(registros)} != 71")
    return registros, muestra_info, fallos


def validar_reales(registros, muestra_info, nulo_json, m11_json, m10_json):
    fallos = []
    rec_by_key = {(r["familia"], r["paquete"]): r for r in registros}
    sample = [r for r in registros if r["en_muestra"]]
    extras = [r for r in registros if not r["en_muestra"]]
    if len(sample) != 57:
        fallos.append(f"muestra: {len(sample)} != 57")
    if len(extras) != 14:
        fallos.append(f"extras: {len(extras)} != 14")
    for fam in FAM_ORDEN:
        k = sum(1 for r in sample if r["familia"] == fam)
        esperado = {"T3": 15, "wheels_29": 15, "pypi_90": 27}[fam]
        if k != esperado:
            fallos.append(f"muestra {fam}: {k} != {esperado}")
    ladder = [r for r in registros if r["familia"] == "wheels_29"]
    if len(ladder) != 29 or len({r["paquete"] for r in ladder}) != 29:
        fallos.append("escalera wheels_29 no tiene 29 paquetes unicos")
    cortes_fam = {fam: sum(r["real_met"]["cortes"] for r in sample
                           if r["familia"] == fam)
                  for fam in FAM_ORDEN}
    esperado_cortes = {"T3": 240, "wheels_29": 3732, "pypi_90": 211}
    for fam, esp in esperado_cortes.items():
        if cortes_fam[fam] != esp:
            fallos.append(
                f"cortes reales {fam}: {cortes_fam[fam]} != {esp}")
    total_cortes = sum(cortes_fam.values())
    if total_cortes != 4183:
        fallos.append(f"cortes reales muestra: {total_cortes} != 4183")

    # diagnostico por paquete de M1.11 (campos reales)
    diag_ref = {(x["familia"], x["paquete"]): x
                for x in m11_json["diagnostico_por_paquete"]}
    if len(diag_ref) != 57:
        fallos.append(f"M1.11 diagnostico: {len(diag_ref)} != 57")
    for rec in sample:
        key = (rec["familia"], rec["paquete"])
        ref = diag_ref.get(key)
        if ref is None:
            fallos.append(f"M1.11 diagnostico falta {key}")
            continue
        real_st = m11.resumen_side(m11.stats_de_side(rec["real_side"]))
        comp = {
            "familia": rec["familia"], "paquete": rec["paquete"],
            "estrato": rec["estrato"], "n": rec["n"], "m": rec["m"],
            "real": real_st,
            "p_lam2_exacta": real_st["lam2"]["p_exacta"],
            "p_lam2": real_st["lam2"]["p"],
        }
        for campo, valor in comp.items():
            if ref.get(campo) != valor:
                fallos.append(
                    f"M1.11 diagnostico {key}.{campo}: "
                    f"sellado={ref.get(campo)!r} medido={valor!r}")
    return fallos, cortes_fam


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
    lista, _br = m11.medir_aristas_lado(
        n, edges, rec["names"], rec["ext"])
    met, side = m11.metricas_lado(lista)
    return (idx, rep, acc, att, rs, br, met, side)


def correr_nulo(registros):
    tareas = [(idx, rep) for idx in range(len(registros))
              for rep in range(REPLICAS)]
    max_workers = min(8, os.cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=max_workers,
                             initializer=_init_worker,
                             initargs=(registros,)) as pool:
        return list(pool.map(_tarea, tareas, chunksize=1))


# ----------------------------------------------------- validacion del nulo
def validar_nulo(resultados, registros, nulo_json, m11_json, m10_json):
    R = REPLICAS
    fallos_pkg = []
    fallos_m14 = []
    fallos_m11 = []
    fallos_m10 = []
    fallos_cons = []
    rec_by_key = {(r["familia"], r["paquete"]): r for r in registros}
    all_keys = [(r["familia"], r["paquete"]) for r in registros]
    sample_keys = [(r["familia"], r["paquete"])
                   for r in registros if r["en_muestra"]]
    ladder_keys = [(r["familia"], r["paquete"])
                   for r in registros if r["familia"] == "wheels_29"]
    extra_keys = [(r["familia"], r["paquete"])
                  for r in registros if not r["en_muestra"]]

    por_fam_rep = {
        fam: [{"base": {k: 0 for k in CAMPOS_BASE_LT4},
               "side": m11.vacio_side()} for _ in range(R)]
        for fam in FAM_ORDEN
    }
    pkg_acc = {}
    for key in all_keys:
        pkg_acc[key] = {
            "base": {k: 0 for k in CAMPOS_BASE_LT4},
            "side": m11.vacio_side(), "aceptados": 0, "intentos": 0,
            "rechazados": 0, "rollbacks": 0,
            "series": [None] * R, "side_por_replica": [None] * R,
        }
    vistos = set()
    for fila in resultados:
        idx, rep, acc, att, rs, br, met, side = fila
        rec = registros[idx]
        key = (rec["familia"], rec["paquete"])
        if (idx, rep) in vistos:
            fallos_cons.append(f"tarea duplicada {idx}:{rep}")
        vistos.add((idx, rep))
        if rep < 0 or rep >= R:
            fallos_cons.append(f"replica fuera de rango {idx}:{rep}")
            continue
        pa = pkg_acc[key]
        pa["series"][rep] = {k: met[k] for k in CAMPOS_BASE_LT4}
        pa["side_por_replica"][rep] = {
            s: dict(side[s]) for s in ESTRATOS}
        for k in CAMPOS_BASE_LT4:
            pa["base"][k] += met[k]
        m11.sumar_side(pa["side"], side)
        pa["aceptados"] += acc
        pa["intentos"] += att
        pa["rechazados"] += rs
        pa["rollbacks"] += br
        if rec["en_muestra"]:
            fam = rec["familia"]
            cb = por_fam_rep[fam][rep]["base"]
            cs = por_fam_rep[fam][rep]["side"]
            for k in CAMPOS_BASE_LT4:
                cb[k] += met[k]
            m11.sumar_side(cs, side)
    if len(vistos) != len(registros) * R:
        fallos_cons.append(
            f"tareas incompletas: {len(vistos)} != {len(registros) * R}")
    for rep in range(R):
        for key in all_keys:
            if pkg_acc[key]["side_por_replica"][rep] is None:
                fallos_cons.append(f"falta {key} en replica {rep}")
        n_s = sum(1 for k in sample_keys
                  if pkg_acc[k]["side_por_replica"][rep] is not None)
        n_l = sum(1 for k in ladder_keys
                  if pkg_acc[k]["side_por_replica"][rep] is not None)
        if n_s != 57:
            fallos_cons.append(f"replica {rep}: muestra {n_s} != 57")
        if n_l != 29:
            fallos_cons.append(f"replica {rep}: escalera {n_l} != 29")

    # 1) reproduccion por paquete de nulo_grados.json > muestra
    for key in sample_keys:
        fam, pkg = key
        info = next(p for p in nulo_json["muestra"][fam]["paquetes"]
                    if p["paquete"] == pkg)
        rec = rec_by_key[key]
        pa = pkg_acc[key]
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
        for campo, valor in esperado.items():
            if info.get(campo) != valor:
                fallos_pkg.append(
                    f"{fam}:{pkg}.{campo}: sellado={info.get(campo)!r} "
                    f"medido={valor!r}")

    # 2) reproduccion de ambitos M1.4 con ng.resumir_ambito
    ref_corpus, fallos_corpus = ng.corpus_referencia()
    if fallos_corpus:
        fallos_m14.extend(fallos_corpus)
    for scope in SCOPES:
        if scope == "agregado":
            keys = sample_keys
            real_agg = {
                c: sum(rec_by_key[k]["real_met"][c] for k in keys)
                for c in CAMPOS_BASE}
        else:
            keys = [k for k in sample_keys if k[0] == scope]
            real_agg = {
                c: sum(rec_by_key[k]["real_met"][c] for k in keys)
                for c in CAMPOS_BASE}
        real_dict = {"paquetes": len(keys), **real_agg}
        series = []
        for rep in range(R):
            if scope == "agregado":
                cb = {
                    c: sum(por_fam_rep[fam][rep]["base"][c]
                           for fam in FAM_ORDEN)
                    for c in CAMPOS_BASE_LT4}
            else:
                cb = por_fam_rep[scope][rep]["base"]
            series.append({c: cb[c] for c in CAMPOS_BASE_LT4})
        got = ng.resumir_ambito(
            real_dict, series, ref_corpus[scope], R)
        stored = nulo_json["ambitos"][scope]
        comparar_estructura(stored, got, f"M1.4.{scope}", fallos_m14)

    # 3) reproduccion de M1.11 (lado real y 64 replicas por ambito)
    sample_side_real_fam = {fam: m11.vacio_side() for fam in FAM_ORDEN}
    for key in sample_keys:
        m11.sumar_side(sample_side_real_fam[key[0]],
                       rec_by_key[key]["real_side"])

    def side_scope_rep(scope, rep):
        if scope == "agregado":
            out = m11.vacio_side()
            for fam in FAM_ORDEN:
                m11.sumar_side(out, por_fam_rep[fam][rep]["side"])
            return out
        return por_fam_rep[scope][rep]["side"]

    def side_scope_real(scope):
        if scope == "agregado":
            out = m11.vacio_side()
            for fam in FAM_ORDEN:
                m11.sumar_side(out, sample_side_real_fam[fam])
            return out
        return sample_side_real_fam[scope]

    for scope in SCOPES:
        stored = m11_json["nulo"][scope]
        if stored.get("replicas") != R:
            fallos_m11.append(
                f"M1.11.{scope}.replicas: {stored.get('replicas')} != {R}")
        got_real = m11.resumen_side(
            m11.stats_de_side(side_scope_real(scope)))
        comparar_estructura(stored.get("real_lado"), got_real,
                            f"M1.11.{scope}.real_lado", fallos_m11)
        got_rep = [
            {s: dict(side_scope_rep(scope, rep)[s]) for s in ESTRATOS}
            for rep in range(R)
        ]
        comparar_estructura(stored.get("side_por_replica"), got_rep,
                            f"M1.11.{scope}.side_por_replica", fallos_m11)

    # 4) repeticion exacta de M1.10 en los 14 adicionales
    refs_m10 = m10_json["nulo_seleccionado"]["paquetes"]
    for key in sorted(extra_keys):
        pkg = key[1]
        ref = refs_m10[pkg]
        pa = pkg_acc[key]
        got_series = []
        for rep in range(R):
            s = pa["series"][rep]
            if s is None:
                got_series.append(None)
            else:
                got_series.append(
                    {c: s[c] for c in CAMPOS_SERIE_M10})
        comparar_estructura(ref["series"], got_series,
                            f"M1.10.{pkg}.series", fallos_m10)
        for campo, valor in (
                ("swaps_aceptados_total", pa["aceptados"]),
                ("intentos_total", pa["intentos"]),
                ("rechazos_total", pa["rechazados"]),
                ("rollbacks_total", pa["rollbacks"])):
            if ref["real"].get(campo) != valor:
                fallos_m10.append(
                    f"M1.10.{pkg}.real.{campo}: "
                    f"sellado={ref['real'].get(campo)!r} medido={valor!r}")

    # 5) consistencia de lado y ambitos
    def check_side(etiqueta, met, side):
        st = m11.stats_de_side(side)
        for s in ESTRATOS:
            d = side[s]
            if d["F"] + d["R"] + d["B"] != d["N"]:
                fallos_cons.append(f"{etiqueta}.{s}: F+R+B != N")
            if st[s]["S"] != st[s]["F"] - st[s]["R"]:
                fallos_cons.append(f"{etiqueta}.{s}: S != F-R")
            if min(d["F"], d["R"], d["B"], d["N"]) < 0:
                fallos_cons.append(f"{etiqueta}.{s}: contador negativo")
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
    for key in all_keys:
        pa = pkg_acc[key]
        for rep in range(R):
            met = pa["series"][rep]
            side = pa["side_por_replica"][rep]
            if met is None or side is None:
                continue
            check_side(f"nulo:{key[0]}:{key[1]}:r{rep}", met, side)

    return {
        "fallos_pkg": fallos_pkg, "fallos_m14": fallos_m14,
        "fallos_m11": fallos_m11, "fallos_m10": fallos_m10,
        "fallos_cons": fallos_cons, "pkg_acc": pkg_acc,
        "por_fam_rep": por_fam_rep,
    }


# ------------------------------------------------------- estadisticos base
def p_de_side(side, estrato="lam2"):
    d = side[estrato]
    return Fraction(d["F"] - d["R"], d["N"]) if d["N"] else None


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


def resumen_nulo_medio_estratos(pa):
    R = REPLICAS
    out = {}
    for s in ESTRATOS:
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


# ----------------------------------------------- pruebas exactas/permutacion
def kendall_CD(xs, ys):
    C = 0
    D = 0
    k = len(xs)
    for i in range(k):
        xi = xs[i]
        yi = ys[i]
        for j in range(i + 1, k):
            dx = xi - xs[j]
            dy = yi - ys[j]
            if dx == 0 or dy == 0:
                continue
            if (dx > 0) == (dy > 0):
                C += 1
            else:
                D += 1
    return C, D


def veredicto_permutacion(tipo, p_le, p_ge):
    if p_le <= UNO_65:
        if tipo == "escala":
            return "ASOCIACION_NEGATIVA"
        if tipo == "concentracion_nulo":
            return "CONCENTRACION_ASOCIADA_NEGATIVA"
        return "RESIDUO_ASOCIADO_NEGATIVA"
    if p_ge <= UNO_65:
        if tipo == "escala":
            return "ASOCIACION_POSITIVA"
        if tipo == "concentracion_nulo":
            return "CONCENTRACION_ASOCIADA_POSITIVA"
        return "RESIDUO_ASOCIADO_POSITIVA"
    if tipo == "escala":
        return "COMPATIBLE_CON_PERMUTACION"
    if tipo == "concentracion_nulo":
        return "CONCENTRACION_ASOCIADA_COMPATIBLE"
    return "RESIDUO_ASOCIADO_COMPATIBLE"


def prueba_permutacion(pares, clave, covariable, y_nombre, tipo):
    xs = [x for x, _y in pares]
    ys = [y for _x, y in pares]
    k = len(pares)
    C, D = kendall_CD(xs, ys) if k else (0, 0)
    K = C - D
    gamma = Fraction(K, C + D) if (C + D) else None
    out = {
        "clave": clave,
        "covariable": covariable,
        "y": y_nombre,
        "k_eff": k,
        "C": C, "D": D, "K": K,
        "gamma_exacta": _exacta_or_none(gamma),
        "gamma": _d6_or_none(gamma),
        "R_perm": R_PERM,
        "p_ge_exacta": None, "p_ge": None,
        "p_le_exacta": None, "p_le": None,
    }
    if k == 0 or C + D == 0:
        out["veredicto"] = "NO_DEFINIDA"
        return out
    sx = [[0] * k for _ in range(k)]
    for i in range(k):
        for j in range(i + 1, k):
            d = xs[i] - xs[j]
            s = 1 if d > 0 else (-1 if d < 0 else 0)
            sx[i][j] = s
            sx[j][i] = -s
    sy = [[0] * k for _ in range(k)]
    for i in range(k):
        for j in range(i + 1, k):
            d = ys[i] - ys[j]
            s = 1 if d > 0 else (-1 if d < 0 else 0)
            sy[i][j] = s
            sy[j][i] = -s
    pares_x = [(i, j, sx[i][j]) for i in range(k)
               for j in range(i + 1, k) if sx[i][j] != 0]
    ge = 0
    le = 0
    for r in range(R_PERM):
        material = f"20261229|{clave}|{r}".encode("utf-8")
        semilla = int.from_bytes(
            hashlib.sha256(material).digest()[:8], "big")
        rng = ng.RNG(semilla)
        idx = list(range(k))
        for i in range(k - 1, 0, -1):
            j = rng.below(i + 1)
            idx[i], idx[j] = idx[j], idx[i]
        kr = 0
        for i, j, s in pares_x:
            kr += s * sy[idx[i]][idx[j]]
        if kr >= K:
            ge += 1
        if kr <= K:
            le += 1
    p_ge = Fraction(1 + ge, R_PERM + 1)
    p_le = Fraction(1 + le, R_PERM + 1)
    out.update({
        "p_ge_exacta": exacta(p_ge), "p_ge": d6(p_ge),
        "p_le_exacta": exacta(p_le), "p_le": d6(p_le),
        "veredicto": veredicto_permutacion(tipo, p_le, p_ge),
    })
    return out


def prueba_rango_grandes_chicos(registros, p_by_key):
    """Prueba exacta de rangos medios (x2) para grandes n>=500 vs chicos."""
    elegibles = []
    for rec in registros:
        if rec["familia"] != "wheels_29":
            continue
        key = (rec["familia"], rec["paquete"])
        p = p_by_key.get(key)
        if p is not None:
            elegibles.append((key, p, rec["n"]))
    grande = [x for x in elegibles if x[2] >= 500]
    chico = [x for x in elegibles if x[2] < 500]
    k = len(elegibles)
    k_g = len(grande)
    k_c = len(chico)
    out = {
        "k_eff_grande": k_g, "k_eff_chico": k_c,
        "k_eff_total": k,
        "W": None, "total_combinaciones": None,
        "p_le_exacta": None, "p_le": None,
        "p_ge_exacta": None, "p_ge": None,
        "rangos2_por_paquete": {},
    }
    if k_g == 0 or k_c == 0:
        out["veredicto"] = "NO_DEFINIDA"
        return out
    orden = sorted(elegibles, key=lambda t: (t[1], t[0][1]))
    rangos2 = {}
    i = 0
    while i < k:
        j = i
        while j < k and orden[j][1] == orden[i][1]:
            j += 1
        t = j - i
        a = i + 1
        r2 = 2 * a + t - 1
        for pos in range(i, j):
            rangos2[orden[pos][0]] = r2
        i = j
    rangos = [rangos2[t[0]] for t in elegibles]
    W = sum(rangos2[t[0]] for t in grande)
    total_suma = sum(rangos)
    dp = [[0] * (total_suma + 1) for _ in range(k_g + 1)]
    dp[0][0] = 1
    for r in rangos:
        for j in range(k_g, 0, -1):
            prev = dp[j - 1]
            row = dp[j]
            for s in range(total_suma - r + 1):
                if prev[s]:
                    row[s + r] += prev[s]
    total = comb(k, k_g)
    if sum(dp[k_g]) != total:
        raise AssertionError("DP de rangos no suma total de combinaciones")
    p_le = Fraction(sum(dp[k_g][:W + 1]), total)
    p_ge = Fraction(sum(dp[k_g][W:]), total)
    if p_le <= UNO_65:
        ver = "GRANDES_MENOR_POLARIDAD"
    elif p_ge <= UNO_65:
        ver = "GRANDES_MAYOR_POLARIDAD"
    else:
        ver = "COMPATIBLE_CON_RANGO"
    out.update({
        "W": W, "total_combinaciones": total,
        "p_le_exacta": exacta(p_le), "p_le": d6(p_le),
        "p_ge_exacta": exacta(p_ge), "p_ge": d6(p_ge),
        "rangos2_por_paquete": {
            f"{k_[0]}:{k_[1]}": rangos2[k_] for k_ in sorted(rangos2)
        },
        "veredicto": ver,
    })
    return out


# ------------------------------------------------------------- veredictos
def veredicto_nivel(res):
    if res.get("no_definida"):
        return "SIN_DATOS"
    if Fraction(res["p_le_exacta"]) == UNO_65:
        return "POLARIDAD_MAS_RETURN_QUE_GRADOS"
    if Fraction(res["p_ge_exacta"]) == UNO_65:
        return "POLARIDAD_MAS_FORWARD_QUE_GRADOS"
    return "COMPATIBLE_CON_GRADOS"


def main():
    nulo_json = cargar_json(NULO_JSON)
    m11_json = cargar_json(M11_JSON)
    m10_json = cargar_json(M10_JSON)
    fallos_abort = []

    # 1) integridad y autotests
    sha_ng = sha256_archivo(AQUI / "nulo_grados.py")
    sha_m11 = sha256_archivo(AQUI / "hipotesis_m1_11.py")
    sha_prereg = sha256_archivo(PREREG)
    sha_script = sha256_archivo(Path(__file__))
    if sha_ng != nulo_json.get("sha256_script"):
        fallos_abort.append(
            "sha256(nulo_grados.py) != nulo_grados.json.sha256_script")
    if sha_m11 != m11_json.get("sha256_script"):
        fallos_abort.append(
            "sha256(hipotesis_m1_11.py) != "
            "hipotesis_m1_11.json.sha256_script")
    at_base = ng.autotest_rapido()
    if at_base.get("fallos") != 0 or at_base.get("casos") != 120:
        fallos_abort.append(f"autotest_rapido inesperado: {at_base}")
    at_lado = m11.autotest_lado()
    if (at_lado.get("fallos") != 0 or at_lado.get("casos") != 72
            or at_lado.get("cortes") != 168):
        fallos_abort.append(f"autotest_lado inesperado: {at_lado}")
    print(f"autotest base: {at_base['casos']} casos, "
          f"fallos {at_base['fallos']}", flush=True)
    print(f"autotest lado: {at_lado['casos']} casos, "
          f"{at_lado['cortes']} cortes, fallos {at_lado['fallos']}",
          flush=True)
    if fallos_abort:
        for f in fallos_abort:
            print(f"  ABORTA: {f}", flush=True)
        return 1

    # 2) reales 57 + 14
    brutos = {fam: cargar_familia(fam)[0] for fam in FAM_ORDEN}
    registros, muestra_info, fallos_build = construir_registros(
        brutos, nulo_json, m10_json)
    fallos_real, cortes_fam = validar_reales(
        registros, muestra_info, nulo_json, m11_json, m10_json)
    print(f"validacion real: {len(registros)} paquetes, "
          f"{sum(r['real_met']['cortes'] for r in registros)} cortes, "
          f"fallos {len(fallos_build) + len(fallos_real)}", flush=True)
    if fallos_build or fallos_real:
        for f in (fallos_build + fallos_real)[:30]:
            print(f"  fallo real: {f}", flush=True)
        return 1

    # 3) nulo extendido 71 paquetes x 64 replicas
    resultados = correr_nulo(registros)
    val = validar_nulo(resultados, registros, nulo_json, m11_json, m10_json)
    fallos_pkg = val["fallos_pkg"]
    fallos_m14 = val["fallos_m14"]
    fallos_m11 = val["fallos_m11"]
    fallos_m10 = val["fallos_m10"]
    fallos_cons = val["fallos_cons"]
    print(f"reproduccion M1.4: fallos {len(fallos_pkg) + len(fallos_m14)}; "
          f"M1.11 lado: fallos {len(fallos_m11)}; "
          f"M1.10: fallos {len(fallos_m10)}; "
          f"consistencia: fallos {len(fallos_cons)}", flush=True)
    if fallos_pkg or fallos_m14 or fallos_m11 or fallos_m10 or fallos_cons:
        for f in (fallos_pkg + fallos_m14 + fallos_m11
                  + fallos_m10 + fallos_cons)[:40]:
            print(f"  fallo nulo: {f}", flush=True)
        return 1

    pkg_acc = val["pkg_acc"]
    por_fam_rep = val["por_fam_rep"]
    rec_by_key = {(r["familia"], r["paquete"]): r for r in registros}
    ordenados = sorted(
        registros,
        key=lambda r: (FAM_ORDEN.index(r["familia"]), r["paquete"]))

    # valores por paquete y nulos propios
    p_real_by_key = {}
    p_series_by_key = {}
    p_nulo_medio_by_key = {}
    residuo_by_key = {}
    propio_by_key = {}
    clase_by_key = {}
    for rec in ordenados:
        key = (rec["familia"], rec["paquete"])
        pa = pkg_acc[key]
        p_real = p_de_side(rec["real_side"])
        vals = [p_de_side(pa["side_por_replica"][r])
                for r in range(REPLICAS)]
        p_real_by_key[key] = p_real
        p_series_by_key[key] = vals
        res_prop = resumen_propio_p(p_real, vals)
        propio_by_key[key] = res_prop
        p_mean = (None if res_prop["p_lam2_nulo_medio_exacta"] is None
                  else Fraction(res_prop["p_lam2_nulo_medio_exacta"]))
        p_nulo_medio_by_key[key] = p_mean
        residuo_by_key[key] = (
            p_real - p_mean
            if (p_real is not None and p_mean is not None) else None)
        clase_by_key[key] = clase_propio(res_prop)

    sample_keys = [key for key in
                   ((r["familia"], r["paquete"]) for r in ordenados)
                   if rec_by_key[key]["en_muestra"]]
    ladder_keys = [(r["familia"], r["paquete"]) for r in ordenados
                   if r["familia"] == "wheels_29"]
    ladder_recs = [rec_by_key[k] for k in ladder_keys]
    extra_keys = [key for key in
                  ((r["familia"], r["paquete"]) for r in ordenados)
                  if not rec_by_key[key]["en_muestra"]]

    # filas por paquete
    por_paquete = []
    for rec in ordenados:
        key = (rec["familia"], rec["paquete"])
        pa = pkg_acc[key]
        cov = rec["cov"]
        p_real = p_real_by_key[key]
        vals = p_series_by_key[key]
        res_prop = propio_by_key[key]
        residuo = residuo_by_key[key]
        p_mean = p_nulo_medio_by_key[key]
        por_paquete.append({
            "en_muestra_m1_4": rec["en_muestra"],
            "familia": rec["familia"], "paquete": rec["paquete"],
            "estrato_m1_4": rec["estrato"],
            "n": rec["n"], "m": rec["m"],
            "densidad_exacta": _exacta_or_none(cov["densidad"]),
            "densidad": _d6_or_none(cov["densidad"]),
            "cuota_salida_exacta": _exacta_or_none(cov["cuota_salida"]),
            "cuota_salida": _d6_or_none(cov["cuota_salida"]),
            "cuota_entrada_exacta": _exacta_or_none(cov["cuota_entrada"]),
            "cuota_entrada": _d6_or_none(cov["cuota_entrada"]),
            "cuota_total_exacta": _exacta_or_none(cov["cuota_total"]),
            "cuota_total": _d6_or_none(cov["cuota_total"]),
            "real": m11.resumen_side(
                m11.stats_de_side(rec["real_side"])),
            "nulo_medio": resumen_nulo_medio_estratos(pa),
            "p_lam2_real_exacta": _exacta_or_none(p_real),
            "p_lam2_real": _d6_or_none(p_real),
            "p_lam2_nulo_medio_exacta": _exacta_or_none(p_mean),
            "p_lam2_nulo_medio": _d6_or_none(p_mean),
            "residuo_lam2_exacto": _exacta_or_none(residuo),
            "residuo_lam2": _d6_or_none(residuo),
            "propio_nulo": res_prop,
            "p_lam2_nulas_exactas":
                [_exacta_or_none(v) for v in vals],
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
        return {
            "paquetes": len(keys), "recuentos": recuentos,
            "extremos_return": ext_ret,
            "extremos_forward": ext_fwd,
        }

    resumen_extremos_out = {
        "muestra_m1_4": resumen_extremos(sample_keys),
        "total_71": resumen_extremos(
            [(r["familia"], r["paquete"]) for r in ordenados]),
    }

    # resumen real de muestra M1.4 por familia y agregado
    def real_resumen_keys(keys):
        side = m11.vacio_side()
        base = {k: 0 for k in CAMPOS_BASE}
        for key in keys:
            rec = rec_by_key[key]
            m11.sumar_side(side, rec["real_side"])
            for k in CAMPOS_BASE:
                base[k] += rec["real_met"][k]
        st = m11.resumen_side(m11.stats_de_side(side))
        p = p_de_side(side)
        out = {"paquetes": len(keys), **base,
               "p_lam2_exacta": _exacta_or_none(p),
               "p_lam2": _d6_or_none(p), "lado": st}
        return out

    muestra_resumen = {}
    for fam in FAM_ORDEN:
        muestra_resumen[fam] = real_resumen_keys(
            [k for k in sample_keys if k[0] == fam])
    muestra_resumen["agregado"] = real_resumen_keys(sample_keys)
    muestra_m1_4 = {
        "paquetes": len(sample_keys),
        "cortes_total": sum(cortes_fam[f] for f in FAM_ORDEN),
        "por_familia": {f: cortes_fam[f] for f in FAM_ORDEN},
        "resumen_real": muestra_resumen,
    }

    # escalera wheels_29 y subconjuntos preinscritos por metadatos
    nombres_ladder = sorted(r["paquete"] for r in ladder_recs)
    grandes = sorted(r["paquete"] for r in ladder_recs if r["n"] >= 500)
    chicos = sorted(r["paquete"] for r in ladder_recs if r["n"] < 500)
    adicionales = sorted(r["paquete"] for r in ladder_recs
                         if not r["en_muestra"])
    sin_gigantes = sorted(
        r["paquete"] for r in ladder_recs
        if r["en_muestra"] and r["paquete"] not in ("anthropic", "openai"))
    gigantes = sorted(["anthropic", "openai"])
    escalera = {
        "paquetes": nombres_ladder,
        "recuento": len(nombres_ladder),
        "muestra_m1_4": sorted(
            r["paquete"] for r in ladder_recs if r["en_muestra"]),
        "adicionales_m1_10": adicionales,
        "gigantes": gigantes,
        "grandes_n_ge_500": grandes,
        "chicos_n_lt_500": chicos,
        "sin_gigantes_muestra_m1_4": sin_gigantes,
        "recuentos": {
            "total": len(nombres_ladder),
            "muestra_m1_4": sum(1 for r in ladder_recs
                                if r["en_muestra"]),
            "adicionales_m1_10": len(adicionales),
            "gigantes": len(gigantes),
            "grandes_n_ge_500": len(grandes),
            "chicos_n_lt_500": len(chicos),
            "sin_gigantes_muestra_m1_4": len(sin_gigantes),
        },
    }

    def resumen_agregado(keys):
        real_side = m11.vacio_side()
        for key in keys:
            m11.sumar_side(real_side, rec_by_key[key]["real_side"])
        obs = p_de_side(real_side)
        vals = []
        for rep in range(REPLICAS):
            side = m11.vacio_side()
            for key in keys:
                m11.sumar_side(side,
                               pkg_acc[key]["side_por_replica"][rep])
            vals.append(p_de_side(side))
        return m11.resumen_frac(obs, vals)

    # hipotesis primaria: wheels_29 muestra M1.4 sin gigantes (13)
    sin_gig_keys = [("wheels_29", p) for p in sin_gigantes]
    res_prim = resumen_agregado(sin_gig_keys)
    ver_prim = veredicto_nivel(res_prim)
    primario = {
        "id": "H_WHEELS_SIN_GIGANTES",
        "enunciado": (
            "En la muestra M1.4 de wheels_29 sin anthropic ni openai "
            "(13 paquetes), p_lam2 se invierte y deja de ser compatible "
            "con el nulo de grados restringido a esos mismos 13 paquetes."),
        "estadistico": "p_lam2 agregado de los 13 paquetes",
        "ambito": "wheels_29_sin_gigantes_muestra_m1_4",
        "paquetes": sin_gigantes,
        "resumen": res_prim,
        "veredicto": ver_prim,
    }

    # secundarios 1-7: niveles agregados o propios
    secundarios = {}

    def sec_nivel_agregado(clave, descripcion, ambito, keys):
        res = resumen_agregado(keys)
        ver = veredicto_nivel(res)
        secundarios[clave] = {
            "tipo": "nivel", "descripcion": descripcion,
            "ambito": ambito,
            "paquetes": sorted(f"{k[0]}:{k[1]}" for k in keys),
            "estadistico": "p_lam2 agregado",
            "resumen": res, "veredicto": ver,
        }
        return ver

    sec1 = sec_nivel_agregado(
        "1_p_lam2_gigantes",
        "p_lam2 agregado de anthropic + openai contra su nulo restringido",
        "gigantes_muestra_m1_4",
        [("wheels_29", "anthropic"), ("wheels_29", "openai")])

    def sec_propio(clave, descripcion, pkg):
        key = ("wheels_29", pkg)
        res = m11.resumen_frac(
            p_real_by_key[key], p_series_by_key[key])
        ver = veredicto_nivel(res)
        secundarios[clave] = {
            "tipo": "nivel_propio_nulo", "descripcion": descripcion,
            "ambito": "wheels_29:" + pkg, "familia": "wheels_29",
            "paquete": pkg, "estadistico": "p_lam2 del paquete",
            "resumen": res,
            "resumen_propio": propio_by_key[key],
            "clase_propio_nulo": clase_by_key[key],
            "veredicto": ver,
        }
        return ver

    sec2 = sec_propio(
        "2_p_lam2_anthropic_propio_nulo",
        "p_lam2 real de anthropic contra sus 64 replicas propias",
        "anthropic")
    sec3 = sec_propio(
        "3_p_lam2_openai_propio_nulo",
        "p_lam2 real de openai contra sus 64 replicas propias",
        "openai")

    # 4: media de igual peso por paquete de los gigantes
    key_a = ("wheels_29", "anthropic")
    key_o = ("wheels_29", "openai")
    pa_real = p_real_by_key[key_a]
    po_real = p_real_by_key[key_o]
    media_real = ((pa_real + po_real) / 2
                  if (pa_real is not None and po_real is not None)
                  else None)
    vals_media = []
    for rep in range(REPLICAS):
        va = p_series_by_key[key_a][rep]
        vo = p_series_by_key[key_o][rep]
        vals_media.append((va + vo) / 2
                          if (va is not None and vo is not None) else None)
    res4 = m11.resumen_frac(media_real, vals_media)
    ver4 = veredicto_nivel(res4)
    secundarios["4_media_p_lam2_gigantes"] = {
        "tipo": "nivel", "descripcion": (
            "media de igual peso por paquete (p_lam2(anthropic)+"
            "p_lam2(openai))/2, real contra replicas donde ambos definidos"),
        "ambito": "gigantes_muestra_m1_4_media_igual_peso",
        "estadistico": "media_igualmente_ponderada_p_lam2",
        "resumen": res4, "veredicto": ver4,
    }

    sec5 = sec_nivel_agregado(
        "5_p_lam2_wheels_29_completo",
        "p_lam2 agregado de los 29 paquetes de wheels_29",
        "wheels_29_29", ladder_keys)
    grandes_keys = [("wheels_29", p) for p in grandes]
    chicos_keys = [("wheels_29", p) for p in chicos]
    sec6 = sec_nivel_agregado(
        "6_p_lam2_wheels_grandes_6",
        "p_lam2 agregado de wheels_29 con n>=500",
        "wheels_29_n_ge_500", grandes_keys)
    sec7 = sec_nivel_agregado(
        "7_p_lam2_wheels_chicos_23",
        "p_lam2 agregado de wheels_29 con n<500",
        "wheels_29_n_lt_500", chicos_keys)

    # 8: prueba exacta de rango
    res8 = prueba_rango_grandes_chicos(ladder_recs, p_real_by_key)
    ver8 = res8["veredicto"]
    secundarios["8_rango_grandes_vs_chicos_wheels"] = {
        "tipo": "rango_exacto",
        "descripcion": (
            "suma de rangos medios x2 de p_lam2 real, grandes n>=500 "
            "frente a chicos n<500, distribucion exacta por DP"),
        "ambito": "wheels_29_29", **res8,
    }

    # 9-10: asociacion con escala en muestra 57 y wheels_29
    def armar_pruebas_escala(base, scope_keys):
        pruebas = {}
        for cov in COVARIABLES_ESCALA:
            pares = []
            for key in scope_keys:
                rec = rec_by_key[key]
                x = Fraction(rec["n"]) if cov == "n" else (
                    Fraction(rec["m"]) if cov == "m" else rec["cov"][cov])
                y = p_real_by_key[key]
                if x is not None and y is not None:
                    pares.append((x, y))
            clave = f"{base}|{cov}"
            pruebas[cov] = prueba_permutacion(
                pares, clave, cov, "p_lam2_real", "escala")
        return {
            "tipo": "asociacion_permutacion",
            "descripcion": (
                "Kendall K=C-D exacto contra 4096 permutaciones de y; "
                "solo paquetes con x e y definidos"),
            "base": base, "pruebas": pruebas,
        }

    secundarios["9_asociacion_escala_57"] = armar_pruebas_escala(
        "9_asociacion_escala_57", sample_keys)
    secundarios["10_asociacion_escala_wheels_29"] = armar_pruebas_escala(
        "10_asociacion_escala_wheels_29", ladder_keys)

    # 11-12: concentracion frente a nulo medio y residuo
    def armar_pruebas_concentracion(base, y_by_key, y_nombre, tipo):
        pruebas = {}
        for cov in COVARIABLES_CONCENTRACION:
            pares = []
            for key in sample_keys:
                rec = rec_by_key[key]
                x = rec["cov"][cov]
                y = y_by_key[key]
                if x is not None and y is not None:
                    pares.append((x, y))
            clave = f"{base}|{cov}"
            pruebas[cov] = prueba_permutacion(
                pares, clave, cov, y_nombre, tipo)
        return {
            "tipo": "asociacion_permutacion",
            "descripcion": (
                "Kendall K=C-D exacto contra 4096 permutaciones de y; "
                "solo paquetes con x e y definidos"),
            "base": base, "pruebas": pruebas,
        }

    secundarios["11_concentracion_vs_nulo_57"] = armar_pruebas_concentracion(
        "11_concentracion_vs_nulo_57", p_nulo_medio_by_key,
        "p_lam2_nulo_medio", "concentracion_nulo")
    secundarios["12_concentracion_vs_residuo_57"] = \
        armar_pruebas_concentracion(
            "12_concentracion_vs_residuo_57", residuo_by_key,
            "p_lam2_real - p_lam2_nulo_medio", "concentracion_residuo")

    # lista ordenada de veredictos
    veredictos = [{"id": "H_WHEELS_SIN_GIGANTES",
                   "veredicto": ver_prim}]
    for clave, ver in (
            ("1_p_lam2_gigantes", sec1),
            ("2_p_lam2_anthropic_propio_nulo", sec2),
            ("3_p_lam2_openai_propio_nulo", sec3),
            ("4_media_p_lam2_gigantes", ver4),
            ("5_p_lam2_wheels_29_completo", sec5),
            ("6_p_lam2_wheels_grandes_6", sec6),
            ("7_p_lam2_wheels_chicos_23", sec7),
            ("8_rango_grandes_vs_chicos_wheels", ver8)):
        veredictos.append({"id": clave, "veredicto": ver})
    for base in ("9_asociacion_escala_57",
                 "10_asociacion_escala_wheels_29"):
        for cov in COVARIABLES_ESCALA:
            pruebas = secundarios[base]["pruebas"]
            veredictos.append(
                {"id": f"{base}|{cov}",
                 "veredicto": pruebas[cov]["veredicto"]})
    for base, covs in (
            ("11_concentracion_vs_nulo_57",
             COVARIABLES_CONCENTRACION),
            ("12_concentracion_vs_residuo_57",
             COVARIABLES_CONCENTRACION)):
        for cov in covs:
            pruebas = secundarios[base]["pruebas"]
            veredictos.append(
                {"id": f"{base}|{cov}",
                 "veredicto": pruebas[cov]["veredicto"]})

    salida = {
        "experimento": (
            "escala, concentracion de grado y unidad de paquete: "
            "polaridad de lado sin gigantes, gigantes, escalera completa "
            "de wheels_29 y pruebas por paquete"),
        "definicion": (
            "Nulo Maslov-Sneppen identico a M1.4/M1.11 (R=64, semilla "
            "20261228, ENTREMEZCLA=10 swaps aceptados por arco, lotes "
            "aceptados solo si el digrafo sigue fuertemente conexo) sobre "
            "los 57 paquetes de la muestra M1.4 y los 14 adicionales de "
            "wheels_29 de M1.10 (71 paquetes), midiendo lado con M y "
            "desempate sellados. p_lam2=(F-R)/N en el estrato lam2."),
        "semilla_maestra": MASTER,
        "replicas": REPLICAS,
        "entremezcla_swaps_por_arco": ENTREMEZCLA,
        "derivacion_semilla": (
            "SHA-256 de '20261228|familia|paquete|replica'; primeros 8 "
            "bytes como entero big-endian -> splitmix64 (nulo_grados.py)"),
        "p_valores": (
            "nulo: p_ge=(1+#{replicas definidas con x_r >= x_obs})/"
            "(R_eff+1) y p_le analogo; propios y agregados con Fraction "
            "exacta; umbral 1/65 para los contrastes de nivel de R=64"),
        "permutaciones": (
            "R_PERM=4096 permutaciones deterministas de y; semilla="
            "int.from_bytes(SHA-256('20261229|clave|r')[:8],'big'); "
            "RNG splitmix64 de nulo_grados; Fisher-Yates descendente; "
            "K=C-D; p_ge=(1+#{K_r>=K})/4097 y p_le analogo; umbral <=1/65"),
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
                "sha256_preregistro_m1_12_md": sha_prereg,
                "sha256_hipotesis_m1_12_py": sha_script,
                "autotest_base": at_base,
                "autotest_lado": at_lado,
                "fallos": 0,
            },
            "validacion_real_57_mas_14": {
                "paquetes_muestra_m1_4": len(sample_keys),
                "paquetes_adicionales_m1_10": len(extra_keys),
                "paquetes_total": len(registros),
                "cortes_muestra_por_familia": cortes_fam,
                "cortes_muestra_total": sum(cortes_fam.values()),
                "multiconjunto_lam_cadena_lado": "exacto",
                "referencias_M1_4_M1_10_M1_11": "reproducidas",
                "fallos": len(fallos_build) + len(fallos_real),
            },
            "reproduccion_nulo_M1_4_M1_11": {
                "paquetes": len(sample_keys),
                "por_paquete_y_ambito": "campos sellados comparados",
                "side_por_replica": "exacto",
                "fallos": len(fallos_pkg) + len(fallos_m14) + len(fallos_m11),
            },
            "reproduccion_nulo_M1_10_14": {
                "paquetes": len(extra_keys),
                "replicas_por_paquete": REPLICAS,
                "series_y_totales": "exactos",
                "fallos": len(fallos_m10),
            },
            "consistencia_lado_y_ambitos": {
                "replicas": REPLICAS,
                "paquetes_por_replica": len(registros),
                "muestra_m1_4": len(sample_keys),
                "escalera_wheels_29": len(ladder_keys),
                "fallos": len(fallos_cons),
            },
        },
        "muestra_m1_4": muestra_m1_4,
        "escalera_wheels_29": escalera,
        "por_paquete": por_paquete,
        "resumen_extremos": resumen_extremos_out,
        "H_WHEELS_SIN_GIGANTES": primario,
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
