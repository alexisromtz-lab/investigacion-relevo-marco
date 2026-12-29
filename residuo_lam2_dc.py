#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Descomposicion de lambda=2: dc=1 vs dc>=2, firma del nodo perdido y M (corte M1.6).

Descompone los cortes `lambda = 2` de las tres familias selladas (T3, wheels_29,
pypi_90) por `dc` (numero de nodos perdidos) y, cuando `dc = 1`, por la firma
`(in, out)` del nodo perdido `w` en `L`:

  (1,1)       w aislado por su unica arista entrante o su unica saliente;
              subtipo `2_ciclo` si `pred(w) == succ(w)` y `cadena_simetrica`
              si `pred(w) != succ(w)`.
  (1,>1)      solo la arista entrante de w es puente.
  (>1,1)      solo la arista saliente de w es puente.
  (>1,>1)     imposible con una sola arista retirada (se comprueba = 0).

Reconciliaciones (solo lectura):

1. P7 (Pestana 7, 344 enlaces hoja; 13 `2_cycle` + 331 `chain`) contra
   wheels_29 (967 hojas `(1,1)`, de ellas 21 `2_ciclo`). P7 cuenta ENLACES
   (cada enlace = par de arcos); wheels_29 cuenta NODOS hoja `(1,1)` por
   paquete. Se clasifica cada arco P7 confirmado en wheels_29 por la firma de
   su nodo perdido: `(1,1)` cadena simetrica, `(1,1)` 2-ciclo o asimetrico, y
   se corrige la cuota de cobertura sobre `(1,1)` (arcos y nodos).
2. Subseccion M de la pestana de incidencia: `M_ij = #{w en L_A : pred(w)=i,
   succ(w)=j}`. Se comprueba exactamente, paquete a paquete (29 wheels), que
   `leaves = chains + pure2 = 967`, `tr(M) = pure2 = 21` (2-ciclos),
   `sum_{i!=j} M_ij = chains = 946` (cadenas simetricas), `M_entries`,
   `max_diag`, `max_secante` y `pairs_pure2` coinciden con
   `geometria_incidencia_resultado.json`. Se reproduce el resumen del nulo de
   incidencia (semilla 20261222, 100 replicas) y se separan las 15 tangentes
   forzadas por estrella (`qdrant-client` 10, `uvicorn` 5) de las 6 no forzadas
   (`huggingface_hub` 3, `cohere` 1, `dagster` 1, `mlflow` 1).

Notas de identidad (no hallazgos empiricos):

- Con `dc = 1`, `cadena = True`, `terminal = True` y `C2 = 0` son automaticos
  bajo `Abs(2)` (el unico bloque perdido es unitario y `L-e` tiene dos SCC).
- `(>1, >1)` no puede aislar `w` retirando una sola arista.
- Hoja P7 => `lambda = 2` es definicion; lo empirico es el residuo P1 sobre el
  nulo de grados, que se mide en `nulo_grados.json` y `control_cola_pesada.json`.

Sin red, sin `float`, sin reloj; `Fraction` e `int` en toda decision; rutas
relativas en el JSON; no escribe fuera de su directorio ni toca los sellados.
"""
import hashlib
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from marco import (Abs, _rel, aristas_de, cargar_familia,  # noqa: E402
                   cortes_de_paquete, familias)
from cruce_p1_hojas import reconstruir_p7, tipo_enlace  # noqa: E402

RAIZ = AQUI.parent
ANAT = AQUI / "anatomia_lam4.json"
NULO = AQUI / "nulo_grados.json"
CONTROL = AQUI / "control_cola_pesada.json"
CRUCE = AQUI / "cruce_p1_hojas.json"
INC_DIR = RAIZ / "lanzamiento-corpus" / "investigacion-geometria-incidencia"
INC_JSON = INC_DIR / "geometria_incidencia_resultado.json"
INC_PY = INC_DIR / "geometria_incidencia.py"
SALIDA = AQUI / "residuo_lam2_dc.json"
FAMILIAS = ("T3", "wheels_29", "pypi_90")
FIRMAS = ("1_1", "1_mayor", "mayor_1", "mayor_mayor")
PROPS_DC1 = ("cadena_true", "terminal_true", "C2_cero")
METRICAS_NULO = ("leaves", "chains", "pure2", "max_diag", "max_secante")


def d6(x):
    """Fraccion exacta a decimal truncado de 6 cifras, con signo."""
    signo = "-" if x < 0 else ""
    a = -x if x < 0 else x
    q, _ = divmod(a.numerator * 10 ** 6, a.denominator)
    return f"{signo}{q // 10 ** 6}.{q % 10 ** 6:06d}"


def exacta(x):
    return f"{x.numerator}/{x.denominator}"


def cargar(p, floats_como_texto=False):
    txt = p.read_text(encoding="utf-8")
    if floats_como_texto:
        return json.loads(txt, parse_float=str)
    return json.loads(txt)


def sha256_archivo(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fuente(p):
    return {"ruta": _rel(p), "sha256": sha256_archivo(p)}


def tasa(num, den):
    if den == 0:
        return None
    f = Fraction(num, den)
    pct = Fraction(num * 100, den)
    return {"exacta": exacta(f), "d6": d6(f), "pct_d6": d6(pct)}


# ------------------------------------------------------- analisis por paquete
def resumen_grupo(rows):
    out = {"n_paquetes": len(rows)}
    for k in ("cortes", "lam2", "dc_1", "dc_ge2",
              "cortes_1_1_cadena_simetrica", "cortes_1_1_2_ciclo",
              "nodos_1_1", "nodos_1_1_cadena_simetrica", "nodos_1_1_2_ciclo"):
        out[k] = sum(r[k] for r in rows)
    out["firmas"] = {k: sum(r["firmas"][k] for r in rows) for k in FIRMAS}
    out["propiedades_dc1"] = {
        k: sum(r["propiedades_dc1"][k] for r in rows) for k in PROPS_DC1}
    cortes_1_1 = out["firmas"]["1_1"]
    out["tasas"] = {
        "dc1_sobre_lam2": tasa(out["dc_1"], out["lam2"]),
        "dc_ge2_sobre_lam2": tasa(out["dc_ge2"], out["lam2"]),
        "1_1_sobre_lam2": tasa(cortes_1_1, out["lam2"]),
        "firmas_sobre_dc1": {
            k: tasa(out["firmas"][k], out["dc_1"]) for k in FIRMAS},
        "nodos_2_ciclo_sobre_nodos_1_1": tasa(
            out["nodos_1_1_2_ciclo"], out["nodos_1_1"]),
        "cortes_2_ciclo_sobre_cortes_1_1": tasa(
            out["cortes_1_1_2_ciclo"], cortes_1_1),
    }
    return out


def analizar_familias(fallos):
    stats = {}
    cortes_wheels = {}
    nodos_wheels = {}
    versiones = {}
    for fam in FAMILIAS:
        bruto, _, _ = cargar_familia(fam)
        por_pkg = {}
        for pkg in sorted(bruto["paquetes"]):
            d = bruto["paquetes"][pkg]
            nodos = d["nodos"]
            aristas = aristas_de(d)
            filas, g, aL = cortes_de_paquete(nodos, aristas, Abs(2))
            pred = defaultdict(set)
            succ = defaultdict(set)
            for x in g["ln"]:
                for y, _k in aL.get(x, ()):
                    succ[x].add(y)
                    pred[y].add(x)
            st = {
                "cortes": len(filas), "lam2": 0, "dc_1": 0, "dc_ge2": 0,
                "n_L": len(g["ln"]),
                "firmas": {k: 0 for k in FIRMAS},
                "cortes_1_1_cadena_simetrica": 0,
                "cortes_1_1_2_ciclo": 0,
                "nodos_1_1": 0,
                "nodos_1_1_cadena_simetrica": 0,
                "nodos_1_1_2_ciclo": 0,
                "propiedades_dc1": {k: 0 for k in PROPS_DC1},
                "dc_ge2_detalle": [],
            }
            vistos_11 = {}
            pares_pure2 = []
            celdas = Counter()
            cuts_local = {} if fam == "wheels_29" else None
            for r in filas:
                if r["lam"] != 2:
                    continue
                st["lam2"] += 1
                if r["dc"] != 1:
                    st["dc_ge2"] += 1
                    st["dc_ge2_detalle"].append({
                        "u": r["u"], "v": r["v"], "dc": r["dc"], "M": r["M"],
                        "C2": r["C2"], "lam": r["lam"], "cadena": r["cadena"],
                        "terminal": r["terminal"],
                    })
                    continue
                st["dc_1"] += 1
                if r["cadena"]:
                    st["propiedades_dc1"]["cadena_true"] += 1
                if r["terminal"]:
                    st["propiedades_dc1"]["terminal_true"] += 1
                if r["C2"] == 0:
                    st["propiedades_dc1"]["C2_cero"] += 1
                singles = [x for x in g["ln"]
                           if r["tam2"][r["comp2"][x]] == 1]
                if len(singles) != 1:
                    fallos.append(
                        f"{fam}/{pkg} ({r['u']}->{r['v']}): dc=1 pero "
                        f"bloques unitarios = {len(singles)}")
                    continue
                w = singles[0]
                i, o = len(pred[w]), len(succ[w])
                if i == 0 or o == 0:
                    fallos.append(
                        f"{fam}/{pkg} ({r['u']}->{r['v']}): nodo perdido "
                        f"{nodos[w]} con grado {i}/{o} en L")
                firma = f"{'1' if i == 1 else 'mayor'}_" \
                        f"{'1' if o == 1 else 'mayor'}"
                st["firmas"][firma] += 1
                w_name = nodos[w]
                subtipo = None
                if i == 1 and o == 1:
                    pn = next(iter(pred[w]))
                    sn = next(iter(succ[w]))
                    subtipo = "2_ciclo" if pn == sn else "cadena_simetrica"
                    st[f"cortes_1_1_{subtipo}"] += 1
                    prev = vistos_11.get(w)
                    if prev is not None and prev != subtipo:
                        fallos.append(
                            f"{fam}/{pkg}: nodo {w_name} con subtipos "
                            f"mezclados {prev}/{subtipo}")
                    vistos_11[w] = subtipo
                if cuts_local is not None:
                    hub_name = (nodos[next(iter(pred[w]))]
                                if (i == 1 and o == 1) else None)
                    cuts_local[(r["u"], r["v"])] = {
                        "lam": r["lam"], "dc": r["dc"], "C2": r["C2"],
                        "cadena": r["cadena"], "terminal": r["terminal"],
                        "lado": r["lado"], "w_name": w_name, "in": i, "out": o,
                        "firma": firma, "firma_exacta": f"{i}_{o}",
                        "subtipo": subtipo, "hub_name": hub_name,
                    }
            hub_idx = {}
            hub_count = Counter()
            for w, subtipo in sorted(vistos_11.items()):
                st["nodos_1_1"] += 1
                st[f"nodos_1_1_{subtipo}"] += 1
                pn = next(iter(pred[w]))
                sn = next(iter(succ[w]))
                celdas[(nodos[pn], nodos[sn])] += 1
                if subtipo == "2_ciclo":
                    pares_pure2.append({"hub": nodos[pn], "hoja": nodos[w]})
                    hub_idx[nodos[pn]] = pn
                    hub_count[nodos[pn]] += 1
            st["M_entries"] = len(celdas)
            st["max_diag"] = max(
                (v for (a, b), v in celdas.items() if a == b), default=0)
            st["max_secante"] = max(
                (v for (a, b), v in celdas.items() if a != b), default=0)
            st["pares_pure2"] = sorted(
                pares_pure2, key=lambda z: (z["hub"], z["hoja"]))
            hubs = []
            for hname in sorted(hub_idx):
                hi = hub_idx[hname]
                hubs.append({
                    "hub": hname, "pure2": hub_count[hname],
                    "in_L": len(pred[hi]), "out_L": len(succ[hi]),
                    "n_L": len(g["ln"]),
                })
            for h in hubs:
                h["forzada_por_estrella"] = (
                    len(hubs) == 1
                    and h["in_L"] == h["n_L"] - 1
                    and h["out_L"] == h["n_L"] - 1)
            st["hubs_2_ciclo"] = hubs
            st["dc_ge2_detalle"] = sorted(
                st["dc_ge2_detalle"], key=lambda z: (z["u"], z["v"]))
            if (st["cortes_1_1_cadena_simetrica"]
                    != 2 * st["nodos_1_1_cadena_simetrica"]):
                fallos.append(
                    f"{fam}/{pkg}: cortes (1,1) cadena simetrica != 2*nodos")
            if (st["cortes_1_1_2_ciclo"]
                    != 2 * st["nodos_1_1_2_ciclo"]):
                fallos.append(
                    f"{fam}/{pkg}: cortes (1,1) 2_ciclo != 2*nodos")
            if st["firmas"]["mayor_mayor"] != 0:
                fallos.append(
                    f"{fam}/{pkg}: firma (>1,>1) = "
                    f"{st['firmas']['mayor_mayor']} (deberia ser 0)")
            if st["dc_1"] + st["dc_ge2"] != st["lam2"]:
                fallos.append(f"{fam}/{pkg}: dc_1 + dc_ge2 != lam2")
            if sum(st["firmas"].values()) != st["dc_1"]:
                fallos.append(f"{fam}/{pkg}: suma firmas != dc_1")
            por_pkg[pkg] = st
            if fam == "wheels_29":
                cortes_wheels[pkg] = cuts_local
                nodos_wheels[pkg] = set(nodos)
                versiones[pkg] = d.get("version")
        stats[fam] = {
            "paquetes": por_pkg,
            "resumen": resumen_grupo(list(por_pkg.values())),
        }
    return stats, cortes_wheels, nodos_wheels, versiones


# --------------------------------------------------- reconciliacion P7 (solo lectura)
def construir_p7(cortes_wheels, nodos_wheels, stats, inc, fallos):
    id_fr, validacion_p7, _ = reconstruir_p7()
    wheels_pkgs = sorted(stats["wheels_29"]["paquetes"])

    def resolver(q, pkg):
        if q in nodos_wheels[pkg]:
            return q
        cand = f"{pkg}.{q}"
        return cand if cand in nodos_wheels[pkg] else None

    por_pkg = defaultdict(list)
    for x in id_fr:
        por_pkg[x["pkg"]].append(x)

    def analizar_enlaces(pkg):
        links = por_pkg.get(pkg, [])
        tip = Counter()
        arc_cat = Counter()
        arc_firma = Counter()
        conf_arcs = 0
        conf_links = 0
        nodos_arc = {}
        nodo_tipo = {}
        pares_2c = set()
        for x in sorted(links, key=lambda z: (z["src"], z["a"], z["b"], z["w"])):
            tip[tipo_enlace(x)] += 1
            ok = []
            for arc_full, esperado in (
                    (x["a"], "forward_only"), (x["b"], "return_only")):
                u = resolver(arc_full[1], pkg)
                v = resolver(arc_full[2], pkg)
                info = (cortes_wheels[pkg].get((u, v))
                        if (u is not None and v is not None) else None)
                bueno = bool(
                    info is not None and info["lam"] == 2 and info["dc"] == 1
                    and info["cadena"] and info["C2"] == 0
                    and info["terminal"] and info["lado"] == esperado)
                ok.append(bueno)
                if not bueno:
                    continue
                conf_arcs += 1
                if info["firma"] == "1_1":
                    cat = "1_1_" + info["subtipo"]
                    arc_cat[cat] += 1
                    wn = info["w_name"]
                    nodos_arc[wn] = nodos_arc.get(wn, 0) + 1
                    prev = nodo_tipo.get(wn)
                    if prev is not None and prev != info["subtipo"]:
                        fallos.append(
                            f"P7 {pkg}/{wn}: subtipos mezclados")
                    nodo_tipo[wn] = info["subtipo"]
                    if info["subtipo"] == "2_ciclo":
                        pares_2c.add((info["hub_name"], wn))
                else:
                    arc_cat["asimetrico"] += 1
                    arc_firma[info["firma_exacta"]] += 1
            if all(ok):
                conf_links += 1
        for wn, c in nodos_arc.items():
            if c > 2:
                fallos.append(f"P7 {pkg}/{wn}: {c} arcos confirmados")
        nodos_ambos = sorted(wn for wn, c in nodos_arc.items() if c == 2)
        nodos_uno = sorted(wn for wn, c in nodos_arc.items() if c == 1)
        por_sub = Counter(nodo_tipo[wn] for wn in nodos_arc)
        return {
            "p7_enlaces": len(links),
            "p7_enlaces_por_tipo": dict(sorted(tip.items())),
            "p7_enlaces_confirmados_par_completo": conf_links,
            "p7_arcos_confirmados": conf_arcs,
            "p7_arcos_por_categoria": dict(sorted(arc_cat.items())),
            "p7_arcos_asimetricos_por_firma": dict(sorted(arc_firma.items())),
            "p7_origen": sorted({x["src"] for x in links}),
            "p7_procedencia": (
                "sin_enlace_p7" if not links else
                "corpus_mismo_grafos_29_sellado"
                if {x["src"] for x in links} == {"corpus"} else
                "proyeccion_grafo_instalado_distinto_del_sellado"
                if {x["src"] for x in links} == {"proyeccion"} else "mixta"),
            "p7_nodos_1_1_con_al_menos_un_arco": len(nodos_arc),
            "p7_nodos_1_1_con_ambos_arcos": len(nodos_ambos),
            "p7_nodos_1_1_con_un_arco": len(nodos_uno),
            "p7_nodos_1_1_por_subtipo": dict(sorted(por_sub.items())),
            "p7_nodos_cadena_simetrica_con_ambos_arcos": sum(
                1 for wn in nodos_ambos
                if nodo_tipo[wn] == "cadena_simetrica"),
            "p7_nodos_2_ciclo_con_ambos_arcos": sum(
                1 for wn in nodos_ambos if nodo_tipo[wn] == "2_ciclo"),
            "p7_pares_2_ciclo_confirmados": [
                {"hub": h, "hoja": w} for h, w in sorted(pares_2c)],
        }

    wheels_out = {}
    tot_links = Counter()
    tot_arc_cat = Counter()
    tot_arc_firma = Counter()
    tot_conf_links = 0
    tot_conf_arcs = 0
    tot_nodos_ambos_chain = 0
    tot_nodos_ambos_2c = 0
    tot_nodos_uno = 0
    for pkg in wheels_pkgs:
        a = analizar_enlaces(pkg)
        ws = stats["wheels_29"]["paquetes"][pkg]
        m = inc["reales_por_paquete"][pkg]["M"]
        row = {
            "en_wheels_29": True,
            "en_p7": a["p7_enlaces"] > 0,
            "p7_enlaces": a["p7_enlaces"],
            "p7_enlaces_por_tipo": a["p7_enlaces_por_tipo"],
            "p7_enlaces_confirmados_par_completo": a[
                "p7_enlaces_confirmados_par_completo"],
            "p7_arcos_confirmados": a["p7_arcos_confirmados"],
            "p7_arcos_por_categoria": a["p7_arcos_por_categoria"],
            "p7_arcos_asimetricos_por_firma": a[
                "p7_arcos_asimetricos_por_firma"],
            "p7_origen": a["p7_origen"],
            "p7_procedencia": a["p7_procedencia"],
            "p7_nodos_1_1_con_al_menos_un_arco": a[
                "p7_nodos_1_1_con_al_menos_un_arco"],
            "p7_nodos_1_1_con_ambos_arcos": a[
                "p7_nodos_1_1_con_ambos_arcos"],
            "p7_nodos_1_1_con_un_arco": a["p7_nodos_1_1_con_un_arco"],
            "p7_nodos_1_1_por_subtipo": a["p7_nodos_1_1_por_subtipo"],
            "p7_nodos_cadena_simetrica_con_ambos_arcos": a[
                "p7_nodos_cadena_simetrica_con_ambos_arcos"],
            "p7_nodos_2_ciclo_con_ambos_arcos": a[
                "p7_nodos_2_ciclo_con_ambos_arcos"],
            "p7_pares_2_ciclo_confirmados": a[
                "p7_pares_2_ciclo_confirmados"],
            "wheels_pares_pure2": ws["pares_pure2"],
            "wheels_lam2": ws["lam2"],
            "wheels_dc1": ws["dc_1"],
            "wheels_cortes_1_1": (
                ws["cortes_1_1_cadena_simetrica"] + ws["cortes_1_1_2_ciclo"]),
            "wheels_nodos_1_1": ws["nodos_1_1"],
            "wheels_nodos_1_1_cadena_simetrica": ws[
                "nodos_1_1_cadena_simetrica"],
            "wheels_nodos_1_1_2_ciclo": ws["nodos_1_1_2_ciclo"],
            "incidencia_version": inc["reales_por_paquete"][pkg].get("version"),
            "incidencia_hojas": m["leaves"],
            "incidencia_cadenas": m["chains"],
            "incidencia_tangentes": m["pure2"],
        }
        wheels_out[pkg] = row
        tot_links.update(a["p7_enlaces_por_tipo"])
        tot_arc_cat.update(a["p7_arcos_por_categoria"])
        tot_arc_firma.update(a["p7_arcos_asimetricos_por_firma"])
        tot_conf_links += a["p7_enlaces_confirmados_par_completo"]
        tot_conf_arcs += a["p7_arcos_confirmados"]
        tot_nodos_ambos_chain += a[
            "p7_nodos_cadena_simetrica_con_ambos_arcos"]
        tot_nodos_ambos_2c += a["p7_nodos_2_ciclo_con_ambos_arcos"]
        tot_nodos_uno += a["p7_nodos_1_1_con_un_arco"]

    # paquetes P7 fuera de wheels_29
    fuera_wheels = {}
    for pkg in sorted(set(por_pkg) - set(wheels_pkgs)):
        links = por_pkg[pkg]
        tip = Counter(tipo_enlace(x) for x in links)
        en_pypi = pkg in stats["pypi_90"]["paquetes"]
        en_t3 = pkg in stats["T3"]["paquetes"]
        row = {
            "en_wheels_29": False,
            "en_p7": True,
            "p7_enlaces": len(links),
            "p7_enlaces_por_tipo": dict(sorted(tip.items())),
            "p7_origen": sorted({x["src"] for x in links}),
            "en_pypi_90": en_pypi,
            "en_T3": en_t3,
            "pypi_90_nodos_1_1": (
                stats["pypi_90"]["paquetes"][pkg]["nodos_1_1"]
                if en_pypi else None),
            "pypi_90_nodos_1_1_2_ciclo": (
                stats["pypi_90"]["paquetes"][pkg]["nodos_1_1_2_ciclo"]
                if en_pypi else None),
        }
        fuera_wheels[pkg] = row

    ws = stats["wheels_29"]["resumen"]
    cortes_11 = ws["firmas"]["1_1"]
    arcos_11_chain = tot_arc_cat.get("1_1_cadena_simetrica", 0)
    arcos_11_2c = tot_arc_cat.get("1_1_2_ciclo", 0)
    arcos_11 = arcos_11_chain + arcos_11_2c
    arcos_asim = tot_arc_cat.get("asimetrico", 0)
    nodos_11 = ws["nodos_1_1"]
    nodos_chain = ws["nodos_1_1_cadena_simetrica"]
    nodos_2c = ws["nodos_1_1_2_ciclo"]
    nodos_ambos = tot_nodos_ambos_chain + tot_nodos_ambos_2c

    cobertura = {
        "arcos_confirmados_wheels_29": tot_conf_arcs,
        "arcos_confirmados_sobre_1_1_cadena_simetrica": arcos_11_chain,
        "arcos_confirmados_sobre_1_1_2_ciclo": arcos_11_2c,
        "arcos_confirmados_sobre_1_1_total": arcos_11,
        "arcos_confirmados_asimetricos": arcos_asim,
        "arcos_confirmados_asimetricos_por_firma": dict(
            sorted(tot_arc_firma.items())),
        "cortes_1_1_wheels_29": cortes_11,
        "cuota_arcos_1_1_confirmados": tasa(arcos_11, cortes_11),
        "nodos_1_1_wheels_29": nodos_11,
        "nodos_1_1_con_ambos_arcos": nodos_ambos,
        "nodos_1_1_con_un_arco": tot_nodos_uno,
        "cuota_nodos_1_1_con_ambos_arcos": tasa(nodos_ambos, nodos_11),
        "nodos_1_1_cadena_simetrica": nodos_chain,
        "nodos_1_1_cadena_simetrica_con_ambos_arcos": tot_nodos_ambos_chain,
        "cuota_nodos_cadena_simetrica_con_ambos_arcos": tasa(
            tot_nodos_ambos_chain, nodos_chain),
        "nodos_1_1_2_ciclo": nodos_2c,
        "nodos_1_1_2_ciclo_con_ambos_arcos": tot_nodos_ambos_2c,
        "cuota_nodos_2_ciclo_con_ambos_arcos": tasa(
            tot_nodos_ambos_2c, nodos_2c),
        "enlaces_p7_wheels_29": sum(v["p7_enlaces"] for v in wheels_out.values()),
        "enlaces_p7_wheels_29_confirmados_par_completo": tot_conf_links,
    }

    p7_2c = {p: n for p, n in sorted(validacion_p7["por_tipo_pkg"].get(
        "2_cycle", {}).items()) if n}
    wheel_2c = {p: st["nodos_1_1_2_ciclo"]
                for p, st in sorted(stats["wheels_29"]["paquetes"].items())
                if st["nodos_1_1_2_ciclo"]}
    p7_2c_in_wheels = {p: n for p, n in p7_2c.items() if p in wheels_out}
    p7_2c_out_wheels = {p: n for p, n in p7_2c.items() if p not in wheels_out}

    reconciliacion = {
        "definicion": (
            "P7 cuenta ENLACES hoja (cada enlace = par de arcos "
            "a=u->w forward_only, b=w->v return_only); wheels_29 cuenta "
            "NODOS hoja (1,1) y sus CORTES (2 por nodo (1,1)). Cada arco P7 "
            "confirmado se clasifica por la firma (in,out) del nodo perdido "
            "w en L: (1,1) cadena simetrica, (1,1) 2_ciclo o asimetrico."),
        "p7_total_enlaces": len(id_fr),
        "p7_total_por_tipo": validacion_p7["por_tipo"],
        "p7_enlaces_en_wheels_29": sum(
            v["p7_enlaces"] for v in wheels_out.values()),
        "p7_2_cycle_por_paquete": p7_2c,
        "p7_2_cycle_en_wheels_29": p7_2c_in_wheels,
        "p7_2_cycle_fuera_de_wheels_29": p7_2c_out_wheels,
        "wheels_29_2_ciclo_nodos_por_paquete": wheel_2c,
        "wheels_29_2_ciclo_nodos_total": nodos_2c,
        "p7_2_cycle_total": validacion_p7["por_tipo"].get("2_cycle", 0),
        "cobertura": cobertura,
        "por_paquete_wheels_29": wheels_out,
        "p7_fuera_de_wheels_29": fuera_wheels,
        "reconciliacion_13_vs_21": {
            "p7_2_cycle_total": validacion_p7["por_tipo"].get("2_cycle", 0),
            "wheels_29_2_ciclo_nodos_total": nodos_2c,
            "cruce_por_paquete": {
                "huggingface_hub": {
                    "p7_enlaces_2_cycle": p7_2c.get("huggingface_hub", 0),
                    "p7_arcos_confirmados_2_ciclo": wheels_out[
                        "huggingface_hub"]["p7_arcos_por_categoria"].get(
                            "1_1_2_ciclo", 0),
                    "p7_nodos_2_ciclo_con_ambos_arcos": wheels_out[
                        "huggingface_hub"][
                            "p7_nodos_2_ciclo_con_ambos_arcos"],
                    "p7_pares_2_ciclo_confirmados": wheels_out[
                        "huggingface_hub"][
                            "p7_pares_2_ciclo_confirmados"],
                    "wheels_29_pares_pure2": wheels_out[
                        "huggingface_hub"]["wheels_pares_pure2"],
                    "pares_coinciden": all(
                        (x["hub"], x["hoja"]) in {
                            (y["hub"], y["hoja"]) for y in wheels_out[
                                "huggingface_hub"]["wheels_pares_pure2"]}
                        for x in wheels_out["huggingface_hub"][
                            "p7_pares_2_ciclo_confirmados"]),
                    "wheels_29_nodos_2_ciclo": stats["wheels_29"][
                        "paquetes"]["huggingface_hub"]["nodos_1_1_2_ciclo"],
                },
            },
            "p7_2_cycle_fuera_de_wheels_29": p7_2c_out_wheels,
            "wheels_29_2_ciclo_sin_enlace_p7": {
                p: n for p, n in wheel_2c.items()
                if p != "huggingface_hub"},
        },
    }
    return reconciliacion, id_fr, validacion_p7


# ------------------------------------------- control top-5 y subseccion M
def construir_top5(control, stats, p7):
    top = sorted(control["seleccion_detalle"]["control_top5"])
    rows = [stats["wheels_29"]["paquetes"][p] for p in top]
    resumen = resumen_grupo(rows)
    por_paquete = {}
    for pkg in top:
        st = stats["wheels_29"]["paquetes"][pkg]
        pr = p7["por_paquete_wheels_29"][pkg]
        por_paquete[pkg] = {
            "cortes": st["cortes"],
            "lam2": st["lam2"],
            "dc_1": st["dc_1"],
            "dc_ge2": st["dc_ge2"],
            "firmas": st["firmas"],
            "cortes_1_1_cadena_simetrica": st[
                "cortes_1_1_cadena_simetrica"],
            "cortes_1_1_2_ciclo": st["cortes_1_1_2_ciclo"],
            "nodos_1_1": st["nodos_1_1"],
            "nodos_1_1_cadena_simetrica": st[
                "nodos_1_1_cadena_simetrica"],
            "nodos_1_1_2_ciclo": st["nodos_1_1_2_ciclo"],
            "p7_enlaces": pr["p7_enlaces"],
            "p7_enlaces_por_tipo": pr["p7_enlaces_por_tipo"],
            "p7_arcos_confirmados": pr["p7_arcos_confirmados"],
            "p7_arcos_por_categoria": pr["p7_arcos_por_categoria"],
            "tasas": {
                "dc1_sobre_lam2": tasa(st["dc_1"], st["lam2"]),
                "1_1_sobre_lam2": tasa(st["firmas"]["1_1"], st["lam2"]),
                "firmas_sobre_dc1": {
                    k: tasa(st["firmas"][k], st["dc_1"]) for k in FIRMAS},
            },
        }
    p7_tot = {
        "p7_enlaces": sum(v["p7_enlaces"] for v in por_paquete.values()),
        "p7_arcos_confirmados": sum(
            v["p7_arcos_confirmados"] for v in por_paquete.values()),
        "p7_arcos_por_categoria": dict(sorted(sum(
            (Counter(v["p7_arcos_por_categoria"])
             for v in por_paquete.values()), Counter()).items())),
    }
    return {"paquetes": top, "resumen": resumen,
            "por_paquete": por_paquete, "p7_top5": p7_tot}


def construir_M(stats, inc, versiones):
    ws = stats["wheels_29"]
    por_pkg = {}
    tot_fields = Counter()
    for pkg in sorted(ws["paquetes"]):
        st = ws["paquetes"][pkg]
        m = inc["reales_por_paquete"][pkg]["M"]
        inc_pairs = sorted(
            [(x["hub"], x["hoja"]) for x in m.get("pairs_pure2", [])])
        our_pairs = [(x["hub"], x["hoja"]) for x in st["pares_pure2"]]
        coincide = (
            m["leaves"] == st["nodos_1_1"]
            and m["chains"] == st["nodos_1_1_cadena_simetrica"]
            and m["pure2"] == st["nodos_1_1_2_ciclo"]
            and m["M_entries"] == st["M_entries"]
            and m["max_diag"] == st["max_diag"]
            and m["max_secante"] == st["max_secante"]
            and inc_pairs == our_pairs)
        por_pkg[pkg] = {
            "leaves": st["nodos_1_1"],
            "chains": st["nodos_1_1_cadena_simetrica"],
            "pure2": st["nodos_1_1_2_ciclo"],
            "M_entries": st["M_entries"],
            "max_diag": st["max_diag"],
            "max_secante": st["max_secante"],
            "pares_pure2": st["pares_pure2"],
            "hubs_2_ciclo": st["hubs_2_ciclo"],
            "version_incidencia": inc["reales_por_paquete"][pkg].get("version"),
            "version_sellada": versiones.get(pkg),
            "version_coincide": (
                inc["reales_por_paquete"][pkg].get("version")
                == versiones.get(pkg)),
            "n_L": st["n_L"],
            "base_n_incidencia": inc["reales_por_paquete"][pkg].get("base_n"),
            "scc_count_incidencia": inc["reales_por_paquete"][pkg].get(
                "scc_count"),
            "incidencia_M": {
                "leaves": m["leaves"], "chains": m["chains"],
                "pure2": m["pure2"], "M_entries": m["M_entries"],
                "max_diag": m["max_diag"],
                "max_secante": m["max_secante"],
            },
            "coincide_incidencia": coincide,
        }
        for k in ("leaves", "chains", "pure2", "M_entries"):
            tot_fields[k] += por_pkg[pkg][k]
    totales = {
        "leaves": tot_fields["leaves"],
        "chains": tot_fields["chains"],
        "pure2": tot_fields["pure2"],
        "M_entries": tot_fields["M_entries"],
        "tr_M": tot_fields["pure2"],
        "suma_fuera_de_diagonal": tot_fields["chains"],
        "leaves_es_chains_mas_pure2": (
            tot_fields["leaves"] == tot_fields["chains"] + tot_fields["pure2"]),
    }

    # resumen del nulo de incidencia (solo lectura; floats externos como texto)
    nulo = inc["nulo"]
    objectives = list(nulo["objetivos"])
    nulo_por_pkg = {}
    for pkg in objectives:
        res = nulo["por_paquete"][pkg]["resumen"]
        item = {}
        for met in METRICAS_NULO:
            r = res[met]
            item[met] = {
                "real": r["real"],
                "media": r["media"],
                "min": r["min"],
                "max": r["max"],
                "replicas_ge_real": r["replicas_ge_real"],
                "pct_mayor_o_igual": r.get("pct_mayor_o_igual"),
            }
        item["pure2_real_coincide_M"] = (
            res["pure2"]["real"] == por_pkg[pkg]["pure2"])
        nulo_por_pkg[pkg] = item

    con_pure2 = {p: v["pure2"] for p, v in por_pkg.items() if v["pure2"] > 0}
    forzadas = {}
    no_forzadas = {}
    for pkg, v in por_pkg.items():
        if v["pure2"] == 0:
            continue
        hubs = v["hubs_2_ciclo"]
        info = {
            "pure2": v["pure2"],
            "n_L": v["n_L"],
            "hubs": hubs,
        }
        if len(hubs) == 1 and hubs[0]["forzada_por_estrella"]:
            forzadas[pkg] = info
        else:
            no_forzadas[pkg] = info
    total_forzadas = sum(v["pure2"] for v in forzadas.values())
    total_no_forzadas = sum(v["pure2"] for v in no_forzadas.values())

    return {
        "definicion_literal_incidencia": inc.get("definiciones", {}).get("M"),
        "definicion": (
            "M_ij = #{w en L_A : pred(w)=i, succ(w)=j}; L_A = nodos de la SCC "
            "base con indeg=1, outdeg=1 y base\\w fuertemente conexa. En el "
            "grafo sellado, L es la SCC mayor y L_A coincide con los nodos "
            "perdidos (1,1) de los cortes lambda=2 dc=1."),
        "identidad": (
            "tr(M) = sum_i M_ii = pure2 (2-ciclos, pred(w)=succ(w)); "
            "sum_{i!=j} M_ij = chains (cadenas simetricas, pred(w)!=succ(w)); "
            "leaves = chains + pure2 = nodos (1,1) dc=1."),
        "wheels_29": totales,
        "por_paquete": por_pkg,
        "paquetes_con_pure2": con_pure2,
        "estrellas_forzadas": {
            "paquetes": forzadas,
            "pure2_total": total_forzadas,
            "criterio": (
                "un solo hub con in_L = out_L = n_L - 1 y todas las hojas "
                "2-ciclo colgando de el (estrella completa forzada por grados)"),
        },
        "no_forzadas": {
            "paquetes": no_forzadas,
            "pure2_total": total_no_forzadas,
        },
        "nulo_incidencia": {
            "fuente": fuente(INC_JSON),
            "semilla": nulo["semilla"],
            "replicas": nulo["replicas"],
            "attempts_factor": nulo["attempts_factor"],
            "modelo": nulo["modelo"],
            "objetivos": objectives,
            "por_paquete": nulo_por_pkg,
            "nota": (
                "nulo Maslov-Sneppen con la semilla 20261222 y 100 replicas "
                "(distinto del nulo de nulo_grados.json: R=64, semilla "
                "20261228); no mezclar ambos nulos."),
        },
    }


# --------------------------------------------------------------- validaciones
def validar(anat, nulo, control, cruce, inc, stats, p7, p7_links,
            versiones, grafos29_igual):
    fallos = []
    for py, js, nombre in (
        (AQUI / "anatomia_lam4.py", anat, "anatomia_lam4.json"),
        (AQUI / "nulo_grados.py", nulo, "nulo_grados.json"),
        (AQUI / "control_cola_pesada.py", control, "control_cola_pesada.json"),
        (AQUI / "cruce_p1_hojas.py", cruce, "cruce_p1_hojas.json"),
    ):
        if js.get("sha256_script") != sha256_archivo(py):
            fallos.append(f"sha256_script de {nombre} no coincide con {py.name}")
    if not nulo.get("control_cruzado", {}).get("coincide"):
        fallos.append("nulo_grados.json control_cruzado.coincide no es true")
    if not control.get("control_cruzado", {}).get("coincide"):
        fallos.append("control_cola_pesada.json control_cruzado.coincide no es true")
    if not cruce.get("control_cruzado", {}).get("coincide"):
        fallos.append("cruce_p1_hojas.json control_cruzado.coincide no es true")
    if not grafos29_igual:
        fallos.append("grafos_29 de la incidencia no coincide con el sellado")

    # anatomia_lam4: cortes y lam2 por paquete y familia
    for fam in FAMILIAS:
        af = anat["familias"][fam]
        sf = stats[fam]
        if set(af["paquetes"]) != set(sf["paquetes"]):
            fallos.append(f"{fam}: paquetes distintos de anatomia_lam4.json")
        for k in ("cortes", "lam2"):
            if sf["resumen"][k] != af["resumen"][k]:
                fallos.append(
                    f"{fam}: {k} {sf['resumen'][k]} != anatomia {af['resumen'][k]}")
        for pkg, st in sf["paquetes"].items():
            a = af["paquetes"].get(pkg)
            if a is None:
                continue
            for k in ("cortes", "lam2"):
                if st[k] != a[k]:
                    fallos.append(
                        f"{fam}/{pkg}/{k}: {st[k]} != anatomia {a[k]}")

    # control_cola_pesada: top-5 real_muestra
    top = sorted(control["seleccion_detalle"]["control_top5"])
    for pkg in top:
        rm = control["ambitos"][pkg]["real_muestra"]
        st = stats["wheels_29"]["paquetes"][pkg]
        for k in ("cortes", "lam2"):
            if st[k] != rm[k]:
                fallos.append(f"control {pkg}/{k}: {st[k]} != {rm[k]}")
    rmt = control["ambitos"]["control_top5"]["real_muestra"]
    if sum(stats["wheels_29"]["paquetes"][p]["cortes"] for p in top) != rmt["cortes"]:
        fallos.append("control_top5 suma cortes != real_muestra")
    if sum(stats["wheels_29"]["paquetes"][p]["lam2"] for p in top) != rmt["lam2"]:
        fallos.append("control_top5 suma lam2 != real_muestra")

    # cruce_p1_hojas: validacion P7 y cruce estructural wheels_29
    vp7 = cruce["validacion_p7"]
    if vp7["total"] != len(p7_links):
        fallos.append(f"P7 total {len(p7_links)} != {vp7['total']}")
    por_tipo_pkg = vp7["por_tipo_pkg"]
    wheels_out = p7["por_paquete_wheels_29"]
    est = cruce["cruce_estructural_sellado"]["por_familia"]["wheels_29"]
    if sorted(est["paquetes_con_enlaces_p7"]) != sorted(
            p for p, v in wheels_out.items() if v["p7_enlaces"] > 0):
        fallos.append("paquetes con enlaces P7 difieren de cruce_p1_hojas.json")
    if est["enlaces"] != p7["p7_enlaces_en_wheels_29"]:
        fallos.append("enlaces P7 en wheels_29 != cruce_p1_hojas.json")
    if est["arcos_hoja_confirmados"] != sum(
            v["p7_arcos_confirmados"] for v in wheels_out.values()):
        fallos.append("arcos P7 confirmados != cruce_p1_hojas.json")
    if est["enlaces_confirmados_par_completo"] != sum(
            v["p7_enlaces_confirmados_par_completo"]
            for v in wheels_out.values()):
        fallos.append("enlaces P7 completos != cruce_p1_hojas.json")
    for pkg, v in wheels_out.items():
        ce = est["por_paquete"].get(pkg)
        if v["p7_enlaces"] == 0:
            if ce is not None:
                fallos.append(f"P7 {pkg}: sin enlaces pero aparece en cruce")
            continue
        if ce is None:
            fallos.append(f"P7 {pkg}: con enlaces pero ausente en cruce")
            continue
        for k_our, k_cr in (
                ("p7_enlaces", "enlaces"),
                ("p7_arcos_confirmados", "arcos_hoja_confirmados"),
                ("p7_enlaces_confirmados_par_completo",
                 "enlaces_confirmados_par_completo")):
            if v[k_our] != ce[k_cr]:
                fallos.append(
                    f"P7 {pkg}/{k_our}: {v[k_our]} != cruce {ce[k_cr]}")
        if v["p7_origen"] != ce["origen"]:
            fallos.append(f"P7 {pkg}: origen difiere de cruce")
        if v["p7_procedencia"] != ce["procedencia"]:
            fallos.append(f"P7 {pkg}: procedencia difiere de cruce")
        for tipo in ("chain", "2_cycle"):
            esperado = por_tipo_pkg.get(tipo, {}).get(pkg, 0)
            if v["p7_enlaces_por_tipo"].get(tipo, 0) != esperado:
                fallos.append(
                    f"P7 {pkg}/{tipo}: {v['p7_enlaces_por_tipo'].get(tipo, 0)}"
                    f" != validacion_p7 {esperado}")
        if (v["p7_nodos_1_1_con_ambos_arcos"]
                != v["p7_enlaces_confirmados_par_completo"]):
            fallos.append(
                f"P7 {pkg}: nodos con ambos arcos != enlaces completos")
        pares_sellados = {(x["hub"], x["hoja"])
                          for x in v["wheels_pares_pure2"]}
        for par in v["p7_pares_2_ciclo_confirmados"]:
            if (par["hub"], par["hoja"]) not in pares_sellados:
                fallos.append(
                    f"P7 {pkg}: par 2_ciclo confirmado fuera de wheels_29 "
                    f"({par['hub']}, {par['hoja']})")
    for pkg, v in p7["p7_fuera_de_wheels_29"].items():
        for tipo in ("chain", "2_cycle"):
            esperado = por_tipo_pkg.get(tipo, {}).get(pkg, 0)
            if v["p7_enlaces_por_tipo"].get(tipo, 0) != esperado:
                fallos.append(
                    f"P7 fuera wheels {pkg}/{tipo}: "
                    f"{v['p7_enlaces_por_tipo'].get(tipo, 0)} != {esperado}")

    # incidencia: exacto paquete a paquete contra M
    rp = inc["reales_por_paquete"]
    if sorted(rp) != sorted(stats["wheels_29"]["paquetes"]):
        fallos.append("paquetes de incidencia distintos de wheels_29")
    for pkg, st in stats["wheels_29"]["paquetes"].items():
        if pkg not in rp:
            continue
        m = rp[pkg]["M"]
        inc_pairs = sorted(
            [(x["hub"], x["hoja"]) for x in m.get("pairs_pure2", [])])
        our_pairs = [(x["hub"], x["hoja"]) for x in st["pares_pure2"]]
        checks = (
            ("leaves", m["leaves"], st["nodos_1_1"]),
            ("chains", m["chains"], st["nodos_1_1_cadena_simetrica"]),
            ("pure2", m["pure2"], st["nodos_1_1_2_ciclo"]),
            ("M_entries", m["M_entries"], st["M_entries"]),
            ("max_diag", m["max_diag"], st["max_diag"]),
            ("max_secante", m["max_secante"], st["max_secante"]),
            ("version", rp[pkg].get("version"), versiones.get(pkg)),
            ("base_n", rp[pkg].get("base_n"),
             0 if rp[pkg].get("scc_count", 0) == 0 else st["n_L"]),
        )
        for nombre, a, b in checks:
            if a != b:
                fallos.append(f"incidencia {pkg}/{nombre}: {a} != local {b}")
        if inc_pairs != our_pairs:
            fallos.append(f"incidencia {pkg}: pairs_pure2 difieren")
    for pkg in inc["nulo"]["objetivos"]:
        res = inc["nulo"]["por_paquete"][pkg]["resumen"]
        if res["pure2"]["real"] != rp[pkg]["M"]["pure2"]:
            fallos.append(f"nulo incidencia {pkg}: pure2 real != M")
        obj_pure2 = inc["nulo"]["por_paquete"][pkg]["resumen"]["pure2"]["real"]
        if obj_pure2 != stats["wheels_29"]["paquetes"][pkg][
                "nodos_1_1_2_ciclo"]:
            fallos.append(f"nulo incidencia {pkg}: pure2 real != local")

    # propiedades dc=1 (automaticas) en todas las familias
    for fam in FAMILIAS:
        r = stats[fam]["resumen"]
        p = r["propiedades_dc1"]
        for k in PROPS_DC1:
            if p[k] != r["dc_1"]:
                fallos.append(f"{fam}: propiedad dc=1 {k} no se cumple siempre")
        if r["firmas"]["mayor_mayor"] != 0:
            fallos.append(f"{fam}: firma mayor_mayor != 0")
        if sum(r["firmas"].values()) != r["dc_1"]:
            fallos.append(f"{fam}: suma firmas != dc_1")
        if r["dc_1"] + r["dc_ge2"] != r["lam2"]:
            fallos.append(f"{fam}: dc_1 + dc_ge2 != lam2")

    # cobertura P7: arcos 1_1 confirmados <= cortes 1_1; nodos ambos <= nodos
    cob = p7["cobertura"]
    if cob["arcos_confirmados_wheels_29"] != (
            cob["arcos_confirmados_sobre_1_1_total"]
            + cob["arcos_confirmados_asimetricos"]):
        fallos.append("cobertura P7: arcos no reparten 1_1 + asimetricos")
    if cob["arcos_confirmados_sobre_1_1_total"] > cob["cortes_1_1_wheels_29"]:
        fallos.append("cobertura P7: arcos 1_1 confirmados > cortes 1_1")

    return fallos


def main():
    anat = cargar(ANAT)
    nulo = cargar(NULO)
    control = cargar(CONTROL)
    cruce = cargar(CRUCE)
    inc = cargar(INC_JSON, floats_como_texto=True)

    fallos = []
    stats, cortes_wheels, nodos_wheels, versiones = analizar_familias(fallos)
    p7, p7_links, validacion_p7 = construir_p7(
        cortes_wheels, nodos_wheels, stats, inc, fallos)
    top5 = construir_top5(control, stats, p7)
    sub_M = construir_M(stats, inc, versiones)

    rec = p7["reconciliacion_13_vs_21"]
    est_f = sub_M["estrellas_forzadas"]["paquetes"]
    est_nf = sub_M["no_forzadas"]["paquetes"]
    reparto_p7 = {
        "en_wheels_29": p7["p7_2_cycle_en_wheels_29"],
        "fuera_de_wheels_29": p7["p7_2_cycle_fuera_de_wheels_29"],
        "suma": (sum(p7["p7_2_cycle_en_wheels_29"].values())
                 + sum(p7["p7_2_cycle_fuera_de_wheels_29"].values())),
    }
    reparto_wheels = {
        "forzados_por_estrella": {
            p: v["pure2"] for p, v in sorted(est_f.items())},
        "no_forzados": {
            p: v["pure2"] for p, v in sorted(est_nf.items())},
        "suma": (sum(v["pure2"] for v in est_f.values())
                 + sum(v["pure2"] for v in est_nf.values())),
    }
    rec["unidad_p7"] = (
        "enlaces hoja (cada enlace = par de arcos a=u->w, b=w->v); "
        "P7 tiene 344 enlaces, 13 de tipo 2_cycle")
    rec["unidad_wheels_29"] = (
        "nodos hoja (1,1) dc=1; wheels_29 tiene 21 nodos 2-ciclo")
    rec["reparto_13_enlaces_p7_2_cycle"] = reparto_p7
    rec["reparto_21_nodos_wheels_29_2_ciclo"] = reparto_wheels
    rec["nota"] = (
        "P7 y wheels_29 no son el mismo universo: P7 tiene 78 enlaces de "
        "origen corpus (dbt-core, prefect, sentry-sdk, wandb) y 266 de "
        "origen proyeccion (grafo instalado, distinto del sellado en varios "
        "paquetes). Sus 13 enlaces 2_cycle se reparten en huggingface_hub 6 "
        "(wheels_29: 4 arcos 2_ciclo confirmados, 2 pares completos frente a "
        "3 nodos 2-ciclo sellados, 2 pares coincidentes), torch 5, jinja2 "
        "1 y litellm 1 (estos 7 fuera de wheels_29). En wheels_29 los 21 "
        "nodos 2-ciclo son 15 forzados por estrella (qdrant-client 10, "
        "uvicorn 5) + 6 no forzados (huggingface_hub 3, cohere 1, dagster "
        "1, mlflow 1); qdrant-client, uvicorn, cohere, dagster y mlflow no "
        "tienen enlace P7.")

    grafos29_sellado = familias()["wheels_29"]["grafos"]
    grafos29_igual = (
        inc.get("fuentes", {}).get("grafos_29_sha256")
        == sha256_archivo(grafos29_sellado))
    fallos.extend(validar(anat, nulo, control, cruce, inc, stats, p7,
                          p7_links, versiones, grafos29_igual))

    ws = stats["wheels_29"]["resumen"]
    cob = p7["cobertura"]
    sintesis = {
        "familias": {
            fam: {
                "n_paquetes": stats[fam]["resumen"]["n_paquetes"],
                "cortes": stats[fam]["resumen"]["cortes"],
                "lam2": stats[fam]["resumen"]["lam2"],
                "dc_1": stats[fam]["resumen"]["dc_1"],
                "dc_ge2": stats[fam]["resumen"]["dc_ge2"],
                "firmas": stats[fam]["resumen"]["firmas"],
                "nodos_1_1": stats[fam]["resumen"]["nodos_1_1"],
                "nodos_1_1_cadena_simetrica": stats[fam]["resumen"][
                    "nodos_1_1_cadena_simetrica"],
                "nodos_1_1_2_ciclo": stats[fam]["resumen"][
                    "nodos_1_1_2_ciclo"],
                "dc1_sobre_lam2_pct": stats[fam]["resumen"]["tasas"][
                    "dc1_sobre_lam2"]["pct_d6"],
                "firmas_sobre_dc1_pct": {
                    k: stats[fam]["resumen"]["tasas"]["firmas_sobre_dc1"][k][
                        "pct_d6"] for k in FIRMAS},
            } for fam in FAMILIAS
        },
        "control_top5": {
            "paquetes": top5["paquetes"],
            "resumen": top5["resumen"],
            "p7_top5": top5["p7_top5"],
        },
        "reconciliacion_13_vs_21": p7["reconciliacion_13_vs_21"],
        "cobertura_p7_sobre_1_1": cob,
        "M_wheels_29": sub_M["wheels_29"],
        "M_estrellas_forzadas": {
            "pure2_total": sub_M["estrellas_forzadas"]["pure2_total"],
            "paquetes": sorted(sub_M["estrellas_forzadas"]["paquetes"]),
        },
        "M_no_forzadas": {
            "pure2_total": sub_M["no_forzadas"]["pure2_total"],
            "paquetes": sorted(sub_M["no_forzadas"]["paquetes"]),
        },
        "lectura": (
            f"En wheels_29, {ws['lam2']} cortes lambda=2: dc=1 en "
            f"{ws['dc_1']} ({ws['tasas']['dc1_sobre_lam2']['pct_d6']} %) y "
            f"dc>=2 en {ws['dc_ge2']}. De los dc=1: (1,1) "
            f"{ws['firmas']['1_1']}, (1,>1) {ws['firmas']['1_mayor']}, "
            f"(>1,1) {ws['firmas']['mayor_1']}, (>1,>1) "
            f"{ws['firmas']['mayor_mayor']}. Los {ws['nodos_1_1']} nodos (1,1) "
            f"son {ws['nodos_1_1_cadena_simetrica']} cadenas simetricas y "
            f"{ws['nodos_1_1_2_ciclo']} 2-ciclos; tr(M)=pure2="
            f"{sub_M['wheels_29']['pure2']}, sum fuera de diagonal=chains="
            f"{sub_M['wheels_29']['chains']}, leaves="
            f"{sub_M['wheels_29']['leaves']}. P7 en wheels_29 confirma "
            f"{cob['arcos_confirmados_wheels_29']} arcos: "
            f"{cob['arcos_confirmados_sobre_1_1_cadena_simetrica']} sobre "
            f"cadenas simetricas, "
            f"{cob['arcos_confirmados_sobre_1_1_2_ciclo']} sobre 2-ciclos y "
            f"{cob['arcos_confirmados_asimetricos']} asimetricos; la cobertura "
            f"sobre (1,1) es {cob['arcos_confirmados_sobre_1_1_total']}/"
            f"{cob['cortes_1_1_wheels_29']} = "
            f"{cob['cuota_arcos_1_1_confirmados']['pct_d6']} % de arcos y "
            f"{cob['nodos_1_1_con_ambos_arcos']}/{cob['nodos_1_1_wheels_29']}"
            f" = {cob['cuota_nodos_1_1_con_ambos_arcos']['pct_d6']} % de "
            "nodos con ambos arcos."),
    }

    salida = {
        "experimento": (
            "descomposicion de lambda=2 por dc y firma (in,out) del nodo "
            "perdido; reconciliacion P7 (13 2_cycle) vs wheels_29 (21 "
            "2-ciclos) y correspondencia con M de incidencia (M1.6)"),
        "sha256_script": sha256_archivo(Path(__file__)),
        "definicion": (
            "Corte lambda=2 dc=1: L-e tiene dos SCC, el bloque principal de "
            "tamano |L|-1 y el nodo unitario perdido w. Firma (in(w), out(w)) "
            "en L; subtipo (1,1): 2_ciclo si pred(w)==succ(w), "
            "cadena_simetrica si pred(w)!=succ(w). dc>=2: bloque perdido de "
            "tamano >=2."),
        "identidades": (
            "Para lambda=2 dc=1, cadena=True, terminal=True y C2=0 son "
            "automaticos; (>1,>1) no puede aislar w con una arista. "
            "M_ii cuenta 2-ciclos (tr M = pure2) y M_ij (i!=j) cadenas "
            "simetricas (suma fuera de diagonal = chains); leaves = chains + "
            "pure2. Hoja P7 => lambda=2 es definicion, no hallazgo."),
        "fuentes": {
            "artefactos_m1": {
                "anatomia_lam4": fuente(ANAT),
                "nulo_grados": fuente(NULO),
                "control_cola_pesada": fuente(CONTROL),
                "cruce_p1_hojas": fuente(CRUCE),
            },
            "pestana_incidencia_solo_lectura": {
                "geometria_incidencia_resultado": fuente(INC_JSON),
                "geometria_incidencia_py": fuente(INC_PY),
            },
            "grafos_sellados": {
                f: {k: (_rel(v) if isinstance(v, Path) else v)
                    for k, v in d.items()}
                for f, d in familias().items()
            },
            "script": {
                "residuo_lam2_dc.py": {
                    "ruta": _rel(AQUI / "residuo_lam2_dc.py"),
                    "sha256": sha256_archivo(AQUI / "residuo_lam2_dc.py"),
                },
                "cruce_p1_hojas.py": {
                    "ruta": _rel(AQUI / "cruce_p1_hojas.py"),
                    "sha256": sha256_archivo(AQUI / "cruce_p1_hojas.py"),
                },
            },
        },
        "familias": stats,
        "control_top5": top5,
        "reconciliacion_p7": p7,
        "subseccion_M": sub_M,
        "sintesis": sintesis,
        "control_cruzado": {
            "coincide": not fallos,
            "fallos": fallos,
            "anatomia_json": "anatomia_lam4.json",
            "nulo_json": "nulo_grados.json",
            "control_json": "control_cola_pesada.json",
            "cruce_json": "cruce_p1_hojas.json",
            "incidencia_json": _rel(INC_JSON),
            "grafos29_identico_sellado": grafos29_igual,
            "p7_enlaces_reconstruidos": len(p7_links),
            "p7_por_tipo": validacion_p7["por_tipo"],
        },
    }

    if fallos:
        for f in fallos:
            print(f"  fallo: {f}", flush=True)
        return 1

    (AQUI / "residuo_lam2_dc.json").write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print(f"familias: " + ", ".join(
        f"{fam} lam2={stats[fam]['resumen']['lam2']} "
        f"dc1={stats[fam]['resumen']['dc_1']} "
        f"dc>=2={stats[fam]['resumen']['dc_ge2']} "
        f"nodos11={stats[fam]['resumen']['nodos_1_1']} "
        f"2ciclos={stats[fam]['resumen']['nodos_1_1_2_ciclo']}"
        for fam in FAMILIAS), flush=True)
    print(f"P7 wheels_29: enlaces={p7['p7_enlaces_en_wheels_29']} "
          f"arcos={cob['arcos_confirmados_wheels_29']} "
          f"1_1={cob['arcos_confirmados_sobre_1_1_total']} "
          f"cuota={cob['cuota_arcos_1_1_confirmados']['pct_d6']}%", flush=True)
    print(f"M: leaves={sub_M['wheels_29']['leaves']} "
          f"chains={sub_M['wheels_29']['chains']} "
          f"pure2={sub_M['wheels_29']['pure2']} "
          f"forzadas={sub_M['estrellas_forzadas']['pure2_total']} "
          f"no_forzadas={sub_M['no_forzadas']['pure2_total']}", flush=True)
    print(f"-> {SALIDA}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
