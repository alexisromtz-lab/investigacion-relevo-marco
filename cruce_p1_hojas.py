#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Cruce de P1 (lambda=2) contra las hojas de Pestana 7 y control de cola pesada (corte M1.5).

Reconstruye los 344 enlaces de `fase2_radiografia_resultado.json -> hojas_344`
(331 cadenas x->w->y + 13 2-ciclos x<->w) desde las dos fuentes de Pestana 7
(solo lectura): `brazo_extincion_resultado.json` (4 paquetes corpus) y
`proyeccion_familia_espejo_instalados.json` (17 paquetes proyectados). Valida
total, `por_tipo`, `por_tipo_pkg` y ejemplos contra `hojas_344`.

Cada enlace P7 es un par de arcos (a, b) = (u->w, w->v); cada arco es un corte
con `dc = 1`, `C2 = 0`, `terminal` y `M` de n-1 vertices, luego `L-e` tiene
exactamente dos SCC: `lambda = 2`. La implicacion hoja => lambda=2 es identidad;
que el residuo P1 sobre el nulo sea empirico se mide en `nulo_grados.json` (M1.4)
y `control_cola_pesada.json` (M1.5).

1. Cruce estructural contra los grafos sellados (`wheels_29`: 9 paquetes,
   `pypi_90`: 3; `T3`: ninguno): por cada enlace se comprueba con
   `marco.cortes_de_paquete(..., Abs(2))` si ambos arcos son cortes hoja
   (`lam=2`, `cadena`, `dc=1`, `C2=0`, `terminal`, `lado` esperado). Se separa
   corpus (mismo `grafos_29.json`, identico byte a byte al sellado) de
   proyeccion (grafo instalado distinto del sellado: coincidencias estructurales).
   Los paquetes sin grafo sellado (`click`, `litellm`, `pydantic`, `torch`) se
   reportan como no cruzables.
2. Cruce del residuo P1 con las hojas: pesos y tasas reales por categoria
   (paquetes con hoja P7 confirmada en grafo sellado / con enlace no confirmado /
   con enlace fuera de grafo sellado / sin enlace P7) en la muestra M1.4 por
   familia y agregada, en el control top-5 y en el corpus completo. El nulo
   lambda=2 de M1.4 solo existe por ambito, no por paquete; el control top-5 si
   trae nulo por paquete y se reporta paquete a paquete.

Sin red, sin `float`, sin reloj; `Fraction` e `int` en toda decision; rutas
relativas en el JSON; no escribe fuera de su directorio ni toca Pestana 7.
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

RAIZ = AQUI.parent
DIR_P7 = RAIZ / "lanzamiento-corpus" / "investigacion-familia-simetrica"
BRAZO = RAIZ / "lanzamiento-corpus" / "leads-fase-py" / "brazo_extincion_resultado.json"
PROY = DIR_P7 / "proyeccion_familia_espejo_instalados.json"
FASE2 = DIR_P7 / "fase2_radiografia_resultado.json"
GRAFOS29_P7 = RAIZ / "lanzamiento-corpus" / "investigacion-relevo-direccion" / "datos" / "grafos_29.json"
ANAT = AQUI / "anatomia_lam4.json"
NULO = AQUI / "nulo_grados.json"
CONTROL = AQUI / "control_cola_pesada.json"
SALIDA = AQUI / "cruce_p1_hojas.json"
FAMILIAS = ("T3", "wheels_29", "pypi_90")
CAMPOS = ("cortes", "lam2", "sin_cadena", "lam4_sin_cadena", "lam4_con_cadena")
CATS = (
    "con_hoja_p7_confirmada_grafo_sellado",
    "enlace_p7_no_confirmado_grafo_sellado",
    "enlace_p7_fuera_grafo_sellado",
    "sin_enlace_p7",
)


def d6(x):
    """Fraccion exacta a decimal truncado de 6 cifras, con signo."""
    signo = "-" if x < 0 else ""
    a = -x if x < 0 else x
    q, _ = divmod(a.numerator * 10 ** 6, a.denominator)
    return f"{signo}{q // 10 ** 6}.{q % 10 ** 6:06d}"


def exacta(x):
    return f"{x.numerator}/{x.denominator}"


def cargar(p):
    return json.loads(p.read_text(encoding="utf-8"))


def sha256_archivo(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fuente(p):
    return {"ruta": _rel(p), "sha256": sha256_archivo(p)}


def lado_fila(x):
    if x["F"] > 0 and x["R"] > 0:
        return "both"
    if x["F"] > 0:
        return "forward_only"
    if x["R"] > 0:
        return "return_only"
    return "neither"


def tipo_enlace(x):
    u = x["a"][1]
    v = x["b"][2]
    return "2_cycle" if u == v else "chain"


# ------------------------------------------------------------ Pestana 7
def reconstruir_p7():
    raw = cargar(BRAZO)
    proj = cargar(PROY)
    fase2 = cargar(FASE2)
    by = {(r["pkg"], r["u"], r["v"]): r for r in raw["filas"]}
    enlaces = []
    for x in raw["enlaces"]:
        a = by[tuple(x["a"])]
        b = by[tuple(x["b"])]
        enlaces.append({
            "src": "corpus", "pkg": x["pkg"], "a": list(x["a"]),
            "b": list(x["b"]), "w": x["w"],
            "lado_a": lado_fila(a), "lado_b": lado_fila(b),
            "clase": x["clase_lost"], "delta": x["delta"],
            "terminal": bool(a["terminal"] and b["terminal"]),
            "dc": [a["dc"], b["dc"]], "C2": [a["C2_size"], b["C2_size"]],
            "w_la": bool(x["w_la"]), "w_lb": bool(x["w_lb"]),
        })
    for p in proj["paquetes"]:
        for x in p["delta0"]["casos"]:
            enlaces.append({
                "src": "proyeccion", "pkg": p["name"], "a": list(x["a"]),
                "b": list(x["b"]), "w": x["a"][2],
                "lado_a": x["lado_a"], "lado_b": x["lado_b"],
                "clase": x["clase_lost"], "delta": x["delta"],
                "terminal": bool(x["terminal"]), "dc": list(x["dc"]),
                "C2": list(x["C2"]), "w_la": bool(x["w_la"]),
                "w_lb": bool(x["w_lb"]),
            })

    id_fr = [x for x in enlaces
             if x["delta"] == 0 and x["lado_a"] == "forward_only"
             and x["lado_b"] == "return_only" and x["clase"] == "identicos"]
    extras_ok = all(
        x["dc"] == [1, 1] and x["terminal"] and x["C2"] == [0, 0]
        and x["w_la"] and x["w_lb"] for x in id_fr)

    por_tipo = Counter(tipo_enlace(x) for x in id_fr)
    por_tipo_pkg = defaultdict(Counter)
    for x in id_fr:
        por_tipo_pkg[tipo_enlace(x)][x["pkg"]] += 1
    por_tipo_pkg = {k: dict(sorted(v.items()))
                    for k, v in sorted(por_tipo_pkg.items())}

    hf = fase2["hojas_344"]
    fallos = []
    if len(id_fr) != hf["total"]:
        fallos.append(f"total reconstruido {len(id_fr)} != {hf['total']}")
    if dict(por_tipo) != hf["por_tipo"]:
        fallos.append(f"por_tipo {dict(por_tipo)} != {hf['por_tipo']}")
    hf_pkg = {k: dict(v) for k, v in hf["por_tipo_pkg"].items()}
    if por_tipo_pkg != hf_pkg:
        fallos.append("por_tipo_pkg reconstruido != fase2")
    if not extras_ok:
        fallos.append("algun id_fr no cumple dc=[1,1], terminal, C2=[0,0], w_la, w_lb")

    claves = {(tipo_enlace(x), x["pkg"], tuple(x["a"]), tuple(x["b"]), x["w"])
              for x in id_fr}
    ejemplos_ok = True
    for k in ("chain", "2_cycle"):
        for ex in hf.get("ejemplos", {}).get(k, []):
            clave = (k, ex["pkg"], tuple(ex["a"]), tuple(ex["b"]), ex["w"])
            if clave not in claves:
                ejemplos_ok = False
                fallos.append(f"ejemplo {k} de fase2 ausente: {ex['pkg']}")

    validacion = {
        "enlaces_brutos": {
            "total": len(enlaces),
            "corpus": sum(1 for x in enlaces if x["src"] == "corpus"),
            "proyeccion": sum(1 for x in enlaces if x["src"] == "proyeccion"),
        },
        "total": len(id_fr),
        "por_tipo": dict(sorted(por_tipo.items())),
        "por_tipo_pkg": por_tipo_pkg,
        "por_origen": dict(sorted(Counter(x["src"] for x in id_fr).items())),
        "paquetes": len({x["pkg"] for x in id_fr}),
        "todos_propiedades_hoja": extras_ok,
        "ejemplos_verificados": ejemplos_ok,
        "coincide_fase2": not fallos,
        "criterio": ("delta == 0, lado_a == forward_only, lado_b == return_only, "
                     "clase_lost == identicos (id_fr de fase2_radiografia.py); "
                     "todos cumplen ademas dc == [1,1], terminal, C2 == [0,0], "
                     "w_la y w_lb"),
        "tipo": "2_cycle si a[1] == b[2], chain en otro caso",
        "unidad": ("cada enlace es el par de arcos (a,b) = (u->w, w->v); cada arco "
                   "es un corte hoja lambda=2, luego cada enlace aporta 2 arcos"),
        "fallos": fallos,
    }
    return id_fr, validacion, fase2


# ------------------------------------------------- cruce estructural sellado
def cruzar_estructura(id_fr, anat):
    por_pkg = defaultdict(list)
    for x in id_fr:
        por_pkg[x["pkg"]].append(x)
    for pkg in por_pkg:
        por_pkg[pkg].sort(key=lambda x: (x["src"], x["a"], x["b"], x["w"]))

    info = {}
    fam_resumen = {}
    por_familia = {}

    # T3: solo se comprueba solapamiento de nombres
    t3_pkgs = set(anat["familias"]["T3"]["paquetes"])
    comunes_t3 = sorted(set(por_pkg) & t3_pkgs)
    por_familia["T3"] = {
        "paquetes_con_enlaces_p7": comunes_t3,
        "enlaces": sum(len(por_pkg[p]) for p in comunes_t3),
        "enlaces_confirmados_par_completo": 0,
        "arcos_hoja_confirmados": 0,
        "arcos_hoja_confirmados_distintos": 0,
        "por_paquete": {},
        "por_origen": {},
        "nota": "T3 no comparte ningun paquete con hojas de Pestana 7",
    }

    for fam in ("wheels_29", "pypi_90"):
        bruto, _, _ = cargar_familia(fam)
        comunes = sorted(set(por_pkg) & set(bruto["paquetes"]))
        per_pkg = {}
        fam_orig = {}
        for pkg in comunes:
            d = bruto["paquetes"][pkg]
            nodos = d["nodos"]
            todos = set(nodos)
            aristas = aristas_de(d)
            edges = set(aristas)
            filas, g, aL = cortes_de_paquete(nodos, aristas, Abs(2))
            cuts = {}
            dup_cortes = 0
            for r in filas:
                k = (r["u"], r["v"])
                if k in cuts:
                    dup_cortes += 1
                cuts[k] = r
            en_L = {nodos[i] for i in g["ln"]}

            def resolver(q):
                if q in todos:
                    return q
                cand = f"{pkg}.{q}"
                if cand in todos:
                    return cand
                return None

            def clasificar(arc_full, esperado):
                _, u0, v0 = arc_full
                u = resolver(u0)
                v = resolver(v0)
                if u is None or v is None:
                    return "no_mapeado", False, None, None
                if (u, v) not in edges:
                    return "arco_no_en_grafo", False, None, None
                if u not in en_L or v not in en_L:
                    return "arco_fuera_de_L", False, None, None
                r = cuts.get((u, v))
                if r is None:
                    return "arco_no_es_puente", False, None, None
                motivos = []
                if r["lam"] != 2:
                    motivos.append(f"lam={r['lam']}")
                if not r["cadena"]:
                    motivos.append("cadena=False")
                if r["dc"] != 1:
                    motivos.append(f"dc={r['dc']}")
                if r["C2"] != 0:
                    motivos.append(f"C2={r['C2']}")
                if not r["terminal"]:
                    motivos.append("terminal=False")
                if r["lado"] != esperado:
                    motivos.append(f"lado={r['lado']}")
                if motivos:
                    return "presente_no_hoja", False, None, ",".join(motivos)
                return "hoja_ok", True, (u, v), None

            links = por_pkg[pkg]
            estA, estB, pares, motivos = Counter(), Counter(), Counter(), Counter()
            ok_set = set()
            ok_arcos = 0
            conf_links = 0
            orig_local = {}
            for x in links:
                sa, oka, arca, ma = clasificar(x["a"], "forward_only")
                sb, okb, arcb, mb = clasificar(x["b"], "return_only")
                estA[sa] += 1
                estB[sb] += 1
                pares[f"{sa}|{sb}"] += 1
                if ma:
                    motivos[f"a:{ma}"] += 1
                if mb:
                    motivos[f"b:{mb}"] += 1
                if arca is not None:
                    ok_set.add(arca)
                    ok_arcos += 1
                if arcb is not None:
                    ok_set.add(arcb)
                    ok_arcos += 1
                if oka and okb:
                    conf_links += 1
                src = x["src"]
                o = orig_local.setdefault(src, {
                    "enlaces": 0, "enlaces_confirmados_par_completo": 0,
                    "arcos_hoja_confirmados": 0, "arcos_ok": set(),
                })
                o["enlaces"] += 1
                if oka and okb:
                    o["enlaces_confirmados_par_completo"] += 1
                if arca is not None:
                    o["arcos_hoja_confirmados"] += 1
                    o["arcos_ok"].add(arca)
                if arcb is not None:
                    o["arcos_hoja_confirmados"] += 1
                    o["arcos_ok"].add(arcb)

            srcs = sorted({x["src"] for x in links})
            procedencia = ("corpus_mismo_grafos_29_sellado" if srcs == ["corpus"]
                           else "proyeccion_grafo_instalado_distinto_del_sellado"
                           if srcs == ["proyeccion"] else "mixta")
            est = {
                "familia": fam, "paquete": pkg, "origen": srcs,
                "procedencia": procedencia,
                "enlaces": len(links), "arcos_p7": 2 * len(links),
                "enlaces_confirmados_par_completo": conf_links,
                "arcos_hoja_confirmados": ok_arcos,
                "arcos_hoja_confirmados_distintos": len(ok_set),
                "estado_arco_a": dict(sorted(estA.items())),
                "estado_arco_b": dict(sorted(estB.items())),
                "pares_estado": dict(sorted(pares.items())),
                "motivos_presente_no_hoja": dict(sorted(motivos.items())),
                "cortes_sellados_con_gate_abs2": len(filas),
                "cortes_duplicados": dup_cortes,
            }
            per_pkg[pkg] = est
            info[(fam, pkg)] = est
            for src, o in orig_local.items():
                fo = fam_orig.setdefault(src, {
                    "paquetes": [], "enlaces": 0,
                    "enlaces_confirmados_par_completo": 0,
                    "arcos_hoja_confirmados": 0, "_ok": set(),
                })
                fo["paquetes"].append(pkg)
                fo["enlaces"] += o["enlaces"]
                fo["enlaces_confirmados_par_completo"] += o["enlaces_confirmados_par_completo"]
                fo["arcos_hoja_confirmados"] += o["arcos_hoja_confirmados"]
                fo["_ok"].update(o["arcos_ok"])

        orig_out = {}
        for src, fo in sorted(fam_orig.items()):
            orig_out[src] = {
                "paquetes": sorted(fo["paquetes"]),
                "enlaces": fo["enlaces"],
                "enlaces_confirmados_par_completo": fo["enlaces_confirmados_par_completo"],
                "arcos_hoja_confirmados": fo["arcos_hoja_confirmados"],
                "arcos_hoja_confirmados_distintos": len(fo["_ok"]),
            }
        resumen_fam = {
            "paquetes_con_enlaces_p7": comunes,
            "enlaces": sum(e["enlaces"] for e in per_pkg.values()),
            "enlaces_confirmados_par_completo": sum(
                e["enlaces_confirmados_par_completo"] for e in per_pkg.values()),
            "arcos_hoja_confirmados": sum(
                e["arcos_hoja_confirmados"] for e in per_pkg.values()),
            "arcos_hoja_confirmados_distintos": sum(
                e["arcos_hoja_confirmados_distintos"] for e in per_pkg.values()),
            "por_paquete": per_pkg,
            "por_origen": orig_out,
        }
        por_familia[fam] = resumen_fam
        fam_resumen[fam] = resumen_fam

    # paquetes con enlaces P7 sin grafo sellado
    no_cruzables = {}
    for pkg, links in sorted(por_pkg.items()):
        if any(k[1] == pkg for k in info):
            continue
        cnt = Counter(tipo_enlace(x) for x in links)
        no_cruzables[pkg] = {
            "enlaces": len(links),
            "arcos_p7": 2 * len(links),
            "por_tipo": dict(sorted(cnt.items())),
            "origen": sorted({x["src"] for x in links}),
            "motivo": "paquete sin grafo en T3, wheels_29 ni pypi_90",
        }

    cruzables_enlaces = sum(v["enlaces"] for v in por_familia.values())
    cruzables_links_conf = sum(
        v["enlaces_confirmados_par_completo"] for v in por_familia.values())
    cruzables_arcos_conf = sum(
        v["arcos_hoja_confirmados"] for v in por_familia.values())
    cruzables_arcos_dist = sum(
        v["arcos_hoja_confirmados_distintos"] for v in por_familia.values())
    nc_enlaces = sum(v["enlaces"] for v in no_cruzables.values())

    grafos29_igual = False
    grafos29_sha = None
    if GRAFOS29_P7.exists():
        grafos29_sha = sha256_archivo(GRAFOS29_P7)
        sellado29 = familias()["wheels_29"]["grafos"]
        grafos29_igual = (grafos29_sha == sha256_archivo(Path(sellado29)))

    salida = {
        "definicion": (
            "Un enlace P7 queda confirmado como hoja en grafo sellado si ambos "
            "arcos (a=u->w con lado forward_only, b=w->v con lado return_only) "
            "existen en L y son puentes con lam=2, cadena=True, dc=1, C2=0 y "
            "terminal=True bajo Abs(2). Se distinguen arco ausente en el grafo, "
            "arco fuera de L, arco presente no puente, y puente presente que "
            "no cumple la firma de hoja."),
        "procedencia_grafos": {
            "grafos_29_p7": {
                "ruta": _rel(GRAFOS29_P7), "sha256": grafos29_sha,
                "identico_a_sellado_wheels_29": grafos29_igual,
            },
            "corpus": "P7 usa grafos_29.json identico al sellado; los 78 enlaces corpus se cruzan 1:1",
            "proyeccion": (
                "P7 usa pfe.grafo_de sobre site-packages instalados; no es el grafo "
                "sellado. Las coincidencias con wheels_29/pypi_90 son estructurales "
                "y las diferencias pueden ser de version/instalacion."),
        },
        "por_familia": por_familia,
        "fuera_de_grafos_sellados": {
            "paquetes": no_cruzables,
            "n_paquetes": len(no_cruzables),
            "enlaces": nc_enlaces,
            "arcos_p7": 2 * nc_enlaces,
            "nota": "sin grafo sellado con el que cruzar; no se afirma nada estructural de ellos",
        },
        "resumen": {
            "paquetes_cruzables": len(info),
            "enlaces_cruzables": cruzables_enlaces,
            "enlaces_confirmados_par_completo": cruzables_links_conf,
            "arcos_hoja_confirmados": cruzables_arcos_conf,
            "arcos_hoja_confirmados_distintos": cruzables_arcos_dist,
            "paquetes_no_cruzables": len(no_cruzables),
            "enlaces_no_cruzables": nc_enlaces,
            "suma_enlaces": cruzables_enlaces + nc_enlaces,
        },
    }
    return salida, info, grafos29_igual


# ------------------------------------------------- validaciones de artefactos
def validar_artefactos(anat, nulo, control):
    fallos = []
    for py, js, nombre in (
        (AQUI / "anatomia_lam4.py", anat, "anatomia_lam4.json"),
        (AQUI / "nulo_grados.py", nulo, "nulo_grados.json"),
        (AQUI / "control_cola_pesada.py", control, "control_cola_pesada.json"),
    ):
        if js.get("sha256_script") != sha256_archivo(py):
            fallos.append(f"sha256_script de {nombre} no coincide con {py.name}")
    if not nulo.get("control_cruzado", {}).get("coincide"):
        fallos.append("nulo_grados.json control_cruzado.coincide no es true")
    if not control.get("control_cruzado", {}).get("coincide"):
        fallos.append("control_cola_pesada.json control_cruzado.coincide no es true")

    # muestra M1.4: por paquete contra anatomia y sumas contra real_muestra
    for fam in FAMILIAS:
        sumas = {k: 0 for k in CAMPOS}
        for p in nulo["muestra"][fam]["paquetes"]:
            pkg = p["paquete"]
            a = anat["familias"][fam]["paquetes"][pkg]
            for k in CAMPOS:
                if p[f"{k}_reales"] != a[k]:
                    fallos.append(f"muestra {fam}/{pkg}/{k}: {p[f'{k}_reales']} != anatomia {a[k]}")
                sumas[k] += p[f"{k}_reales"]
        rm = nulo["ambitos"][fam]["real_muestra"]
        for k in CAMPOS:
            if sumas[k] != rm[k]:
                fallos.append(f"muestra {fam} suma {k} {sumas[k]} != real_muestra {rm[k]}")
        mt = nulo["ambitos"][fam]["nulo"]["metricas"]["tasa_lam2"]
        if mt["real_muestra_exacta"] != exacta(Fraction(rm["lam2"], rm["cortes"])):
            fallos.append(f"muestra {fam} real_muestra_exacta no coincide con lam2/cortes")
    rm_agr = nulo["ambitos"]["agregado"]["real_muestra"]
    for k in CAMPOS:
        suma = sum(
            p[f"{k}_reales"]
            for fam in FAMILIAS
            for p in nulo["muestra"][fam]["paquetes"])
        if suma != rm_agr[k]:
            fallos.append(f"muestra agregada {k} {suma} != {rm_agr[k]}")
    mt = nulo["ambitos"]["agregado"]["nulo"]["metricas"]["tasa_lam2"]
    if mt["real_muestra_exacta"] != exacta(
            Fraction(rm_agr["lam2"], rm_agr["cortes"])):
        fallos.append("muestra agregada real_muestra_exacta no coincide")

    # control top-5
    top = control["seleccion_detalle"]["control_top5"]
    sumas = {k: 0 for k in CAMPOS}
    for pkg in top:
        rm = control["ambitos"][pkg]["real_muestra"]
        a = anat["familias"]["wheels_29"]["paquetes"][pkg]
        for k in CAMPOS:
            if rm[k] != a[k]:
                fallos.append(f"control {pkg}/{k}: {rm[k]} != anatomia {a[k]}")
            sumas[k] += rm[k]
        mt = control["ambitos"][pkg]["nulo"]["metricas"]["tasa_lam2"]
        if mt["real_muestra_exacta"] != exacta(Fraction(rm["lam2"], rm["cortes"])):
            fallos.append(f"control {pkg} real_muestra_exacta no coincide")
    rm_top = control["ambitos"]["control_top5"]["real_muestra"]
    for k in CAMPOS:
        if sumas[k] != rm_top[k]:
            fallos.append(f"control_top5 suma {k} {sumas[k]} != {rm_top[k]}")
    mt = control["ambitos"]["control_top5"]["nulo"]["metricas"]["tasa_lam2"]
    if mt["real_muestra_exacta"] != exacta(
            Fraction(rm_top["lam2"], rm_top["cortes"])):
        fallos.append("control_top5 real_muestra_exacta no coincide")

    return fallos


# ------------------------------------------------------- cruce P1 y pesos
def resumen_grupo(rows):
    tot = {k: sum(r[k] for r in rows) for k in CAMPOS}
    cortes = tot["cortes"]
    lam2 = tot["lam2"]
    arcos = sum(r["arcos_hoja_confirmados_distintos"] for r in rows)
    enlaces = sum(r["enlaces_p7"] for r in rows)
    enlaces_conf = sum(r["enlaces_p7_confirmados_par_completo"] for r in rows)
    t = Fraction(lam2, cortes) if cortes else None
    q_arcos = Fraction(arcos, lam2) if lam2 else None
    return {
        "n_paquetes": len(rows),
        "cortes": cortes,
        "lam2": lam2,
        "sin_cadena": tot["sin_cadena"],
        "lam4_sin_cadena": tot["lam4_sin_cadena"],
        "lam4_con_cadena": tot["lam4_con_cadena"],
        "tasa_lam2_real": d6(t) if t is not None else None,
        "tasa_lam2_real_exacta": exacta(t) if t is not None else None,
        "enlaces_p7": enlaces,
        "enlaces_p7_confirmados_par_completo": enlaces_conf,
        "arcos_hoja_confirmados_distintos": arcos,
        "cuota_lam2_arcos_hoja_confirmados": exacta(q_arcos) if q_arcos is not None else None,
        "cuota_lam2_arcos_hoja_confirmados_d6": d6(q_arcos) if q_arcos is not None else None,
    }


def construir_ambito(nombre, fam_pkgs, anat, info_est, leaf_pkg, tipo,
                     nulo_metric=None, fuente_nulo=None, control=None):
    """Construye un ambito (muestra, control, corpus) con categorias P7."""
    rows = []
    for fam, pkgs in fam_pkgs:
        for pkg in pkgs:
            a = anat["familias"][fam]["paquetes"][pkg]
            est = info_est.get((fam, pkg))
            enlaces = est["enlaces"] if est else 0
            enlaces_conf = est["enlaces_confirmados_par_completo"] if est else 0
            arcos = est["arcos_hoja_confirmados_distintos"] if est else 0
            if pkg not in leaf_pkg:
                cat = "sin_enlace_p7"
            elif est is None:
                cat = "enlace_p7_fuera_grafo_sellado"
            elif arcos > 0:
                cat = "con_hoja_p7_confirmada_grafo_sellado"
            else:
                cat = "enlace_p7_no_confirmado_grafo_sellado"
            fila = {
                "familia": fam, "paquete": pkg, "categoria": cat,
                "enlaces_p7": enlaces,
                "enlaces_p7_confirmados_par_completo": enlaces_conf,
                "arcos_hoja_confirmados_distintos": arcos,
            }
            for k in CAMPOS:
                fila[k] = a[k]
            rows.append(fila)

    cats = {}
    for c in CATS:
        cr = [r for r in rows if r["categoria"] == c]
        g = resumen_grupo(cr)
        g["paquetes"] = sorted(r["paquete"] for r in cr)
        g["pares"] = sorted(f"{r['familia']}/{r['paquete']}" for r in cr)
        cats[c] = g

    total = resumen_grupo(rows)
    total["paquetes_con_enlace_p7"] = sorted(
        r["paquete"] for r in rows if r["enlaces_p7"] > 0)
    total["paquetes_con_hoja_confirmada"] = sorted(
        r["paquete"] for r in rows if r["arcos_hoja_confirmados_distintos"] > 0)
    total["peso_paquetes_con_hoja_confirmada"] = {
        "paquetes": exacta(Fraction(cats["con_hoja_p7_confirmada_grafo_sellado"]["n_paquetes"],
                                    total["n_paquetes"])),
        "cortes": exacta(Fraction(cats["con_hoja_p7_confirmada_grafo_sellado"]["cortes"],
                                  total["cortes"])),
        "lam2": exacta(Fraction(cats["con_hoja_p7_confirmada_grafo_sellado"]["lam2"],
                                total["lam2"])),
        "cortes_d6": d6(Fraction(cats["con_hoja_p7_confirmada_grafo_sellado"]["cortes"],
                                 total["cortes"])),
        "lam2_d6": d6(Fraction(cats["con_hoja_p7_confirmada_grafo_sellado"]["lam2"],
                               total["lam2"])),
    } if total["cortes"] else None

    ambito = {
        "tipo": tipo,
        "n_paquetes": total["n_paquetes"],
        "resumen_real": total,
        "categorias": cats,
    }
    if nulo_metric is not None:
        real = Fraction(total["lam2"], total["cortes"])
        nm = Fraction(nulo_metric["nulo_media"])
        resid = (real - nm) * 100
        ambito["residuo_p1"] = {
            "real_exacta": exacta(real),
            "real": d6(real),
            "nulo_media": nulo_metric["nulo_media"],
            "residuo_pp": d6(resid),
            "residuo_pp_exacto": exacta(resid),
            "p_ge": nulo_metric["p_ge_exacta"],
            "p_le": nulo_metric["p_le_exacta"],
            "nulo_min": nulo_metric.get("nulo_min"),
            "nulo_max": nulo_metric.get("nulo_max"),
            "fuente_nulo": fuente_nulo,
        }
    else:
        ambito["residuo_p1"] = None
        ambito["nota_nulo"] = (
            "corpus completo: anatomia_lam4.json da recuentos reales; el nulo de "
            "grados solo se corrio sobre la muestra M1.4 y el control top-5")

    detalle = []
    for r in rows:
        if r["enlaces_p7"] == 0:
            continue
        lam2 = r["lam2"]
        arcos = r["arcos_hoja_confirmados_distintos"]
        q = Fraction(arcos, lam2) if lam2 else None
        item = {
            "familia": r["familia"], "paquete": r["paquete"],
            "categoria": r["categoria"],
            "cortes": r["cortes"], "lam2": lam2,
            "tasa_lam2_real": d6(Fraction(lam2, r["cortes"])) if r["cortes"] else None,
            "tasa_lam2_real_exacta": exacta(Fraction(lam2, r["cortes"])) if r["cortes"] else None,
            "enlaces_p7": r["enlaces_p7"],
            "enlaces_p7_confirmados_par_completo": r["enlaces_p7_confirmados_par_completo"],
            "arcos_hoja_confirmados_distintos": arcos,
            "cuota_lam2_arcos_hoja_confirmados": exacta(q) if q is not None else None,
            "cuota_lam2_arcos_hoja_confirmados_d6": d6(q) if q is not None else None,
        }
        if control is not None and r["familia"] == "wheels_29":
            m = control["ambitos"][r["paquete"]]["nulo"]["metricas"]["tasa_lam2"]
            residual = (Fraction(lam2, r["cortes"]) - Fraction(m["nulo_media"])) * 100
            item["nulo_media_tasa_lam2"] = m["nulo_media"]
            item["residuo_pp"] = d6(residual)
            item["p_ge"] = m["p_ge_exacta"]
            item["p_le"] = m["p_le_exacta"]
        detalle.append(item)
    ambito["detalle_paquetes_con_enlace_p7"] = detalle
    return ambito


def resumen_control_por_paquete(control, anat, info_est):
    top = sorted(control["seleccion_detalle"]["control_top5"])
    filas = []
    for pkg in top:
        rm = control["ambitos"][pkg]["real_muestra"]
        m = control["ambitos"][pkg]["nulo"]["metricas"]["tasa_lam2"]
        a = anat["familias"]["wheels_29"]["paquetes"][pkg]
        est = info_est.get(("wheels_29", pkg))
        real = Fraction(rm["lam2"], rm["cortes"])
        resid = (real - Fraction(m["nulo_media"])) * 100
        arcos = est["arcos_hoja_confirmados_distintos"] if est else 0
        filas.append({
            "paquete": pkg,
            "con_enlace_p7": bool(est and est["enlaces"] > 0),
            "con_hoja_p7_confirmada": arcos > 0,
            "enlaces_p7": est["enlaces"] if est else 0,
            "enlaces_p7_confirmados_par_completo": (
                est["enlaces_confirmados_par_completo"] if est else 0),
            "arcos_hoja_confirmados_distintos": arcos,
            "cortes": rm["cortes"], "lam2": rm["lam2"],
            "tasa_lam2_real": d6(real),
            "tasa_lam2_real_exacta": exacta(real),
            "nulo_media": m["nulo_media"],
            "residuo_pp": d6(resid),
            "residuo_pp_exacto": exacta(resid),
            "p_ge": m["p_ge_exacta"],
            "p_le": m["p_le_exacta"],
            "cortes_anatomia_coinciden": all(
                rm[k] == a[k] for k in ("cortes", "lam2", "sin_cadena",
                                         "lam4_sin_cadena", "lam4_con_cadena")),
        })
    return filas


def main():
    anat = cargar(ANAT)
    nulo = cargar(NULO)
    control = cargar(CONTROL)
    fallos = validar_artefactos(anat, nulo, control)

    id_fr, validacion_p7, _ = reconstruir_p7()
    fallos.extend(validacion_p7["fallos"])
    cruz_est, info_est, grafos29_igual = cruzar_estructura(id_fr, anat)
    if not grafos29_igual:
        fallos.append("grafos_29.json de P7 no coincide con el sellado wheels_29")
    if cruz_est["resumen"]["suma_enlaces"] != len(id_fr):
        fallos.append("cruce estructural no reparte los 344 enlaces")

    leaf_pkg = set(validacion_p7["por_tipo_pkg"].get("chain", {})) | \
        set(validacion_p7["por_tipo_pkg"].get("2_cycle", {}))

    # Scopes: muestra M1.4, control top-5 y corpus completo
    ambitos = {}
    for fam in FAMILIAS:
        muestra_pkgs = [p["paquete"] for p in nulo["muestra"][fam]["paquetes"]]
        m = nulo["ambitos"][fam]["nulo"]["metricas"]["tasa_lam2"]
        ambitos[f"muestra_{fam}"] = construir_ambito(
            f"muestra_{fam}", [(fam, muestra_pkgs)], anat, info_est, leaf_pkg,
            "muestra_estratificada_M1.4", m,
            f"nulo_grados.json:ambitos.{fam}.nulo.metricas.tasa_lam2")
        ambitos[f"corpus_{fam}"] = construir_ambito(
            f"corpus_{fam}", [(fam, sorted(anat["familias"][fam]["paquetes"]))],
            anat, info_est, leaf_pkg, "corpus_completo_sin_nulo")
    muestra_agr = [(fam, [p["paquete"] for p in nulo["muestra"][fam]["paquetes"]])
                   for fam in FAMILIAS]
    m_agr = nulo["ambitos"]["agregado"]["nulo"]["metricas"]["tasa_lam2"]
    ambitos["muestra_agregada"] = construir_ambito(
        "muestra_agregada", muestra_agr, anat, info_est, leaf_pkg,
        "muestra_estratificada_M1.4_agregada", m_agr,
        "nulo_grados.json:ambitos.agregado.nulo.metricas.tasa_lam2")
    corpus_agr = [(fam, sorted(anat["familias"][fam]["paquetes"])) for fam in FAMILIAS]
    ambitos["corpus_agregado"] = construir_ambito(
        "corpus_agregado", corpus_agr, anat, info_est, leaf_pkg,
        "corpus_completo_sin_nulo")

    top = sorted(control["seleccion_detalle"]["control_top5"])
    m_top = control["ambitos"]["control_top5"]["nulo"]["metricas"]["tasa_lam2"]
    ambitos["control_top5"] = construir_ambito(
        "control_top5", [("wheels_29", top)], anat, info_est, leaf_pkg,
        "control_cola_pesada_top5", m_top,
        "control_cola_pesada.json:ambitos.control_top5.nulo.metricas.tasa_lam2",
        control=control)
    ambitos["control_top5"]["por_paquete"] = resumen_control_por_paquete(
        control, anat, info_est)

    # Cota global de hojas confirmadas frente a lambda=2 del corpus
    lam2_corpus = sum(anat["familias"][f]["resumen"]["lam2"] for f in FAMILIAS)
    cortes_corpus = sum(anat["familias"][f]["resumen"]["cortes"] for f in FAMILIAS)
    arcos_conf = cruz_est["resumen"]["arcos_hoja_confirmados_distintos"]
    enlaces_conf = cruz_est["resumen"]["enlaces_confirmados_par_completo"]
    arcos_p7 = 2 * len(id_fr)

    sintesis = {
        "hojas_p7_total_enlaces": len(id_fr),
        "hojas_p7_por_tipo": validacion_p7["por_tipo"],
        "hojas_p7_arcos_potenciales": arcos_p7,
        "hojas_p7_enlaces_confirmados_par_completo": enlaces_conf,
        "hojas_p7_arcos_confirmados_distintos": arcos_conf,
        "hojas_p7_paquetes_cruzables": cruz_est["resumen"]["paquetes_cruzables"],
        "hojas_p7_paquetes_no_cruzables": cruz_est["resumen"]["paquetes_no_cruzables"],
        "hojas_p7_enlaces_no_cruzables": cruz_est["resumen"]["enlaces_no_cruzables"],
        "corpus_cortes": cortes_corpus,
        "corpus_lam2": lam2_corpus,
        "cuota_arcos_hoja_confirmados_en_lambda2_corpus": exacta(
            Fraction(arcos_conf, lam2_corpus)),
        "cuota_arcos_hoja_confirmados_en_lambda2_corpus_d6": d6(
            Fraction(arcos_conf, lam2_corpus)),
    }
    for nombre in ("muestra_T3", "muestra_wheels_29", "muestra_pypi_90",
                   "muestra_agregada", "control_top5"):
        a = ambitos[nombre]
        r = a["residuo_p1"]
        c = a["categorias"]
        sintesis[nombre] = {
            "residuo_p1_pp": r["residuo_pp"],
            "residuo_p1_pp_exacto": r["residuo_pp_exacto"],
            "p_ge": r["p_ge"], "p_le": r["p_le"],
            "real": r["real"], "nulo_media": r["nulo_media"],
            "paquetes_con_hoja_confirmada": a["resumen_real"]["paquetes_con_hoja_confirmada"],
            "peso_lam2_en_paquetes_con_hoja_confirmada": a["resumen_real"][
                "peso_paquetes_con_hoja_confirmada"]["lam2_d6"],
            "arcos_hoja_confirmados_distintos": c[
                "con_hoja_p7_confirmada_grafo_sellado"]["arcos_hoja_confirmados_distintos"],
        }
    sintesis["control_top5_por_paquete"] = ambitos["control_top5"]["por_paquete"]
    ma = ambitos["muestra_agregada"]
    c_hoja = ma["categorias"]["con_hoja_p7_confirmada_grafo_sellado"]
    c_sin = ma["categorias"]["sin_enlace_p7"]
    tot = ma["resumen_real"]
    pp_by = {r["paquete"]: r for r in sintesis["control_top5_por_paquete"]}
    sintesis["lectura"] = (
        "Las hojas de Pestana 7 son cortes lambda=2 por identidad (dc=1, C2=0, "
        "terminal, M de n-1 nodos); en grafo sellado se confirman "
        f"{arcos_conf} arcos hoja distintos ({sintesis['cuota_arcos_hoja_confirmados_en_lambda2_corpus_d6']} "
        "del lambda=2 del corpus). En la muestra M1.4 los "
        f"{c_hoja['n_paquetes']} paquetes con hoja confirmada aportan "
        f"{c_hoja['cortes']}/{tot['cortes']} cortes "
        f"({d6(Fraction(c_hoja['cortes'], tot['cortes']))} de los cortes) y "
        f"{c_hoja['lam2']}/{tot['lam2']} lambda=2 "
        f"({d6(Fraction(c_hoja['lam2'], tot['lam2']))}), con tasa lambda=2 "
        f"{c_hoja['tasa_lam2_real']} frente a {c_sin['tasa_lam2_real']} en los "
        f"{c_sin['n_paquetes']} paquetes sin enlace P7; las hojas confirmadas son "
        f"{c_hoja['arcos_hoja_confirmados_distintos']}/{c_hoja['lam2']} = "
        f"{c_hoja['cuota_lam2_arcos_hoja_confirmados_d6']} de su lambda=2. "
        "Pero el residuo P1 sobre el nulo es empirico y no se agota en las hojas: "
        "T3 no comparte ningun paquete con P7 (0 enlaces) y conserva residuo "
        f"{sintesis['muestra_T3']['residuo_p1_pp']} pp "
        f"(p_ge = {sintesis['muestra_T3']['p_ge']}); en el control top-5, con nulo "
        "por paquete, "
        f"prefect (con hojas) da {pp_by['prefect']['residuo_pp']} pp "
        f"(p_ge = {pp_by['prefect']['p_ge']}) y wandb (con hojas) "
        f"{pp_by['wandb']['residuo_pp']} pp (p_ge = {pp_by['wandb']['p_ge']}), "
        f"mientras twilio (sin hojas) da {pp_by['twilio']['residuo_pp']} pp "
        f"(p_ge = {pp_by['twilio']['p_ge']}), pinecone (sin hojas) "
        f"{pp_by['pinecone']['residuo_pp']} pp (p_ge = {pp_by['pinecone']['p_ge']}) "
        f"y stripe (sin hojas) {pp_by['stripe']['residuo_pp']} pp "
        f"(p_ge = {pp_by['stripe']['p_ge']}). El nulo lambda=2 por paquete no "
        "existe en nulo_grados.json para M1.4, por lo que el residuo de la muestra "
        "no se atribuye a las hojas; el top-5, que si tiene nulo por paquete, "
        "muestra residuo en paquetes con y sin hojas.")

    salida = {
        "experimento": (
            "cruce del residuo P1 (lambda=2 real - nulo de grados) contra los 344 "
            "enlaces hoja de Pestana 7 y control de cola pesada de M1.5"),
        "sha256_script": sha256_archivo(Path(__file__)),
        "definicion": (
            "Corte hoja P7: cada enlace (a=u->w, b=w->v) con delta=0, lados "
            "forward_only/return_only, lost identicos y dc=1, C2=0, terminal. "
            "Cada arco a,b es un corte lambda=2 en grafo sellado si L-e tiene "
            "exactamente 2 SCC ({w} y M) y la fila de marco.cortes_de_paquete "
            "cumple lam=2, cadena, dc=1, C2=0, terminal y el lado esperado."),
        "identidad": (
            "hoja dc=1, C2=0, terminal y M de n-1 nodos => lambda=2 es definicion "
            "geometrica, no hallazgo empirico. El residuo P1 sobre el nulo de "
            "grados se mide en nulo_grados.json y control_cola_pesada.json."),
        "limitacion_nulo_por_paquete": (
            "nulo_grados.json guarda el nulo lambda=2 por ambito (familia y "
            "agregado), no por paquete; por eso en la muestra M1.4 solo se "
            "reportan pesos, recuentos y tasas reales por categoria. El control "
            "top-5 si guarda nulo lambda=2 por paquete."),
        "fuentes": {
            "pestana7_solo_lectura": {
                "brazo_extincion_resultado": fuente(BRAZO),
                "proyeccion_familia_espejo_instalados": fuente(PROY),
                "fase2_radiografia_resultado": fuente(FASE2),
            },
            "artefactos_m1": {
                "anatomia_lam4": fuente(ANAT),
                "nulo_grados": fuente(NULO),
                "control_cola_pesada": fuente(CONTROL),
            },
            "grafos_sellados": {
                f: {k: (_rel(v) if isinstance(v, Path) else v)
                    for k, v in d.items()}
                for f, d in familias().items()
            },
            "script": {
                "cruce_p1_hojas.py": {"ruta": _rel(AQUI / "cruce_p1_hojas.py"),
                                      "sha256": sha256_archivo(AQUI / "cruce_p1_hojas.py")},
            },
        },
        "validacion_p7": validacion_p7,
        "cruce_estructural_sellado": cruz_est,
        "cruce_p1": {
            "ambitos": ambitos,
            "control_top5_por_paquete": ambitos["control_top5"]["por_paquete"],
        },
        "sintesis": sintesis,
        "control_cruzado": {
            "coincide": not fallos,
            "fallos": fallos,
            "anatomia_json": "anatomia_lam4.json",
            "nulo_json": "nulo_grados.json",
            "control_json": "control_cola_pesada.json",
            "fase2_json": _rel(FASE2),
            "p7_reconstruido_total": validacion_p7["total"],
            "p7_reconstruido_por_tipo": validacion_p7["por_tipo"],
            "grafos29_identico_sellado": grafos29_igual,
            "enlaces_cruzables_mas_no_cruzables": (
                cruz_est["resumen"]["enlaces_cruzables"]
                + cruz_est["resumen"]["enlaces_no_cruzables"]),
        },
    }

    if fallos:
        for f in fallos:
            print(f"  fallo: {f}", flush=True)
        return 1

    (AQUI / SALIDA).write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print(f"P7: {validacion_p7['total']} enlaces ({validacion_p7['por_tipo']}), "
          f"coincide fase2={validacion_p7['coincide_fase2']}", flush=True)
    print(f"cruce sellado: {cruz_est['resumen']}", flush=True)
    for nombre in ("muestra_T3", "muestra_wheels_29", "muestra_pypi_90",
                   "muestra_agregada", "control_top5"):
        r = ambitos[nombre]["residuo_p1"]
        print(f"{nombre:18s} real {r['real']} nulo {r['nulo_media']} "
              f"residuo {r['residuo_pp']} pp p_ge {r['p_ge']} p_le {r['p_le']}",
              flush=True)
    print(f"-> {SALIDA}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
