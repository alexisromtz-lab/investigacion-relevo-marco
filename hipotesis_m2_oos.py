#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M2 OOS: validacion fuera de muestra de P1/P2 en 9 paquetes de estados65.

Ejecuta el contrato congelado en `PREREGISTRO_M2_OOS.md`. Lee en solo lectura
los datos de `~/lanzamiento-corpus/investigacion-relevo-obs-fuera-muestra/` y
los grafos sellados de las tres familias, reproduce la muestra fija de 9
paquetes retenidos y escribe `hipotesis_m2_oos.json`.

Solo int/Fraction; cero float, cero red, cero reloj, cero rutas absolutas.
Salida determinista byte a byte. RC 1 = cualquier validacion fallida (sin
escribir artefacto).
"""
import gzip
import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))
from exacto import d2  # noqa: E402
from geometria import condensacion, scc_ids  # noqa: E402
from marco import Abs, _rel, cortes_de_paquete, familias  # noqa: E402

FUENTE = (RAIZ / "lanzamiento-corpus" / "investigacion-relevo-obs-fuera-muestra"
          / "datos" / "fuente_estados65_min.json.gz")
PREREG = AQUI / "PREREGISTRO_M2_OOS.md"
SALIDA = AQUI / "hipotesis_m2_oos.json"

HASH_FUENTE = "c131333c05b942d6543042067ed289551a7b17a33117d0ee68c423889cc40ea8"
HASH_MARCO = "053188c5a1de3883cc855a1dbd6bae2af0fb76c3bcaa617c77bd0b537b45e6d1"
HASH_GEOMETRIA = "b905415e3e719e4d11cf61a315c6969a153035a4730a6007638e8cc5b69636ef"
HASH_EXACTO = "68a38bff923f7b81932f58d27010284389db79a2aa04e33b41dfcd4ea0f00f8d"

PAQUETES = ("urllib3", "click", "flask", "werkzeug", "requests",
            "poetry", "pydantic", "rich", "textual")
EXCLUIDOS_COHORTE = ("aiohttp", "httpx")
CLASES_ALL = ("import", "deferred", "type")
CLASES_VALOR = ("import", "deferred")

P1_BANDA = (Fraction(4, 5), Fraction(9, 10))
P1_COLA_MIN = 20
P2_BANDA = (Fraction(4, 100), Fraction(7, 100))
P2_LAM_MIN = 4


def sha256_archivo(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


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


def _nombres_base_t3(claves):
    """Nombres de paquete normalizados de las claves repo:ruta de T3."""
    out = set()
    for k in claves:
        repo, _, ruta = k.partition(":")
        out.add(repo)
        if ruta and ruta != ".":
            out.add(ruta.rstrip("/").split("/")[-1])
    return out


def _pares_de_clases(estado, clases_usadas, nodos_set, pkg, fallos):
    clases = estado.get("clases")
    if not isinstance(clases, dict):
        fallos.append(f"{pkg}: clases no es dict")
        return []
    for clase in clases_usadas:
        if clase not in clases:
            fallos.append(f"{pkg}: falta clase {clase}")
        elif not isinstance(clases[clase], list):
            fallos.append(f"{pkg}: clase {clase} no es lista")
    pares = set()
    for clase in clases_usadas:
        for par in clases.get(clase, []):
            if not (isinstance(par, list) and len(par) == 2):
                fallos.append(f"{pkg}: par invalido en clase {clase}: {par!r}")
                continue
            a, b = par
            if a == b:
                continue
            if a in nodos_set and b in nodos_set:
                pares.add((a, b))
    return sorted(pares)


def _grafo_paquete(estado, pkg, fallos):
    nodos_raw = estado.get("nodos")
    if not isinstance(nodos_raw, list):
        fallos.append(f"{pkg}: nodos no es lista")
        nodos_raw = []
    nodos_set = {n for n in nodos_raw if isinstance(n, str)}
    if len(nodos_set) != len(nodos_raw):
        fallos.append(f"{pkg}: nodos invalidos o duplicados")
    # Validacion de la fuente cruda: toda arista referencia nodos existentes.
    clases = estado.get("clases")
    if isinstance(clases, dict):
        for clase, lista in sorted(clases.items()):
            if not isinstance(lista, list):
                fallos.append(f"{pkg}: clase cruda {clase} no es lista")
                continue
            for par in lista:
                if not (isinstance(par, list) and len(par) == 2):
                    fallos.append(f"{pkg}: par crudo invalido en {clase}")
                    continue
                a, b = par
                if a not in nodos_set or b not in nodos_set:
                    fallos.append(f"{pkg}: arista cruda {clase} fuera de nodos")
    nodos = sorted({n for n in nodos_raw
                    if isinstance(n, str)
                    and (n == pkg or n.startswith(pkg + "."))})
    if not nodos:
        fallos.append(f"{pkg}: sin nodos del paquete")
    nodos_pkg_set = set(nodos)
    e_all = _pares_de_clases(estado, CLASES_ALL, nodos_pkg_set, pkg, fallos)
    e_valor = _pares_de_clases(estado, CLASES_VALOR, nodos_pkg_set, pkg, fallos)
    if any(a == b for a, b in e_all):
        fallos.append(f"{pkg}: auto-arista en G_all")
    if any(a == b for a, b in e_valor):
        fallos.append(f"{pkg}: auto-arista en G_valor")
    if not set(e_valor) <= set(e_all):
        fallos.append(f"{pkg}: G_valor no subconjunto de G_all")
    if nodos != sorted(set(nodos)):
        fallos.append(f"{pkg}: nodos no ordenados/unicos")
    if e_all != sorted(set(e_all)):
        fallos.append(f"{pkg}: aristas G_all no ordenadas/unicas")
    if e_valor != sorted(set(e_valor)):
        fallos.append(f"{pkg}: aristas G_valor no ordenadas/unicas")
    for a, b in e_all:
        if a not in nodos_pkg_set or b not in nodos_pkg_set:
            fallos.append(f"{pkg}: arista G_all fuera de nodos del paquete")
    return nodos, e_all, e_valor


def _verificar_guarda(filas, g, aL, nodos):
    """Guarda fail-closed del lema: Cond(L-e) con fuente [v] y sumidero [u]."""
    fallos = []
    comprobados = 0
    for f in filas:
        u, v = f["u"], f["v"]
        iu, iv = g["idx"][u], g["idx"][v]
        ks = [k for y, k in g["adj"][iu] if y == iv]
        if len(ks) != 1:
            fallos.append(f"{nodos[0] if nodos else '?'}: arco {u}->{v} "
                          f"con {len(ks)} ocurrencias")
            continue
        k_e = ks[0]
        comp2, n2 = scc_ids(g["ln"], aL, salto=k_e)
        salida, grado = condensacion(g["ln"], aL, comp2, n2, k_e)
        fuentes = [c for c in range(n2) if grado[c] == 0]
        sumideros = [c for c in range(n2) if not salida[c]]
        cv, cu = comp2[iv], comp2[iu]
        comprobados += 1
        if fuentes != [cv]:
            fallos.append(f"{u}->{v}: fuentes={fuentes} esperado=[{cv}]")
        if sumideros != [cu]:
            fallos.append(f"{u}->{v}: sumideros={sumideros} esperado=[{cu}]")
    return comprobados, fallos


def p1(cortes):
    n = len(cortes)
    if n == 0:
        return {
            "enunciado": "lambda=2 en 80-90 % y cola pesada (maximo > 20)",
            "cortes": 0, "lam_hist": {}, "lam2": 0, "lam2_share": "0",
            "lam2_pct": "0.00", "banda_80_90": False, "lam3": 0,
            "lam_gt3": 0, "lam_max": None, "lam_max_paquetes": [],
            "cola_gt20": False, "veredicto": "SIN_DATOS",
        }
    lam = Counter(c["lam"] for c in cortes)
    s = Fraction(lam[2], n)
    banda = P1_BANDA[0] <= s <= P1_BANDA[1]
    cola = max(lam) > P1_COLA_MIN
    return {
        "enunciado": "lambda=2 en 80-90 % y cola pesada (maximo > 20)",
        "cortes": n,
        "lam_hist": {str(k): v for k, v in sorted(lam.items())},
        "lam2": lam[2], "lam2_share": exacta(s),
        "lam2_pct": d2(s * 100), "banda_80_90": banda,
        "lam3": lam[3],
        "lam_gt3": sum(v for k, v in lam.items() if k > 3),
        "lam_max": max(lam),
        "lam_max_paquetes": sorted({c["pkg"] for c in cortes
                                    if c["lam"] == max(lam)}),
        "cola_gt20": cola,
        "veredicto": "SOBREVIVE" if (banda and cola) else "FALSADA",
    }


def p2(cortes):
    n = len(cortes)
    if n == 0:
        return {
            "enunciado": "sin cadena 4-7 % y todos con lambda >= 4",
            "cortes": 0, "no_cadena": 0, "no_cadena_share": "0",
            "no_cadena_pct": "0.00", "banda_4_7": False,
            "lam_min_sin_cadena": None, "todos_lam_ge4": True,
            "sin_cadena_lam_hist": {},
            "sin_cadena_por_paquete": {},
            "veredicto": "SIN_DATOS",
        }
    nc = [c for c in cortes if not c["cadena"]]
    s = Fraction(len(nc), n)
    banda = P2_BANDA[0] <= s <= P2_BANDA[1]
    mins = min((c["lam"] for c in nc), default=None)
    todos = all(c["lam"] >= P2_LAM_MIN for c in nc)
    return {
        "enunciado": "sin cadena 4-7 % y todos con lambda >= 4",
        "cortes": n, "no_cadena": len(nc), "no_cadena_share": exacta(s),
        "no_cadena_pct": d2(s * 100), "banda_4_7": banda,
        "lam_min_sin_cadena": mins, "todos_lam_ge4": todos,
        "sin_cadena_lam_hist": {
            str(k): v for k, v in
            sorted(Counter(c["lam"] for c in nc).items())},
        "sin_cadena_por_paquete": {
            k: v for k, v in sorted(Counter(c["pkg"] for c in nc).items())},
        "veredicto": "SOBREVIVE" if (banda and todos) else "FALSADA",
    }


def veredicto_global(p1v, p2v, n_cortes):
    if n_cortes == 0:
        return "SIN_DATOS"
    s1 = p1v["veredicto"] == "SOBREVIVE"
    s2 = p2v["veredicto"] == "SOBREVIVE"
    if s1 and s2:
        return "AMBAS_SOBREVIVEN"
    if s1:
        return "SOLO_P1_SOBREVIVE"
    if s2:
        return "SOLO_P2_SOBREVIVE"
    return "NINGUNA_SOBREVIVE"


def _metricas_paquete(filas, pkg, N, E_all, E_valor, L):
    n = len(filas)
    lam = Counter(c["lam"] for c in filas)
    lam2 = lam.get(2, 0)
    if n:
        s2 = Fraction(lam2, n)
        lam2_share, lam2_pct = exacta(s2), d2(s2 * 100)
    else:
        lam2_share, lam2_pct = "0", "0.00"
    nc = [c for c in filas if not c["cadena"]]
    if n:
        snc = Fraction(len(nc), n)
        no_cadena_share, no_cadena_pct = exacta(snc), d2(snc * 100)
    else:
        no_cadena_share, no_cadena_pct = "0", "0.00"
    lmax = max(lam) if lam else None
    return {
        "N": N,
        "E_all": E_all,
        "E_valor": E_valor,
        "L": L,
        "cortes": n,
        "lam_hist": {str(k): v for k, v in sorted(lam.items())},
        "lam2": lam2,
        "lam2_share": lam2_share,
        "lam2_pct": lam2_pct,
        "lam_max": lmax,
        "lam_max_paquetes": ([pkg] if lmax is not None else []),
        "no_cadena": len(nc),
        "no_cadena_share": no_cadena_share,
        "no_cadena_pct": no_cadena_pct,
        "lam_min_sin_cadena": min((c["lam"] for c in nc), default=None),
        "sin_cadena_lam_hist": {
            str(k): v for k, v in
            sorted(Counter(c["lam"] for c in nc).items())},
        "sin_cadena_paquetes": ([pkg] if nc else []),
        "sin_cadena_por_paquete": ({pkg: len(nc)} if nc else {}),
    }


def _metricas_agregado(filas, claves, N_por_pkg, E_all_por_pkg,
                       E_valor_por_pkg, L_por_pkg):
    n = len(filas)
    lam = Counter(c["lam"] for c in filas)
    lam2 = lam.get(2, 0)
    if n:
        s2 = Fraction(lam2, n)
        lam2_share, lam2_pct = exacta(s2), d2(s2 * 100)
    else:
        lam2_share, lam2_pct = "0", "0.00"
    nc = [c for c in filas if not c["cadena"]]
    if n:
        snc = Fraction(len(nc), n)
        no_cadena_share, no_cadena_pct = exacta(snc), d2(snc * 100)
    else:
        no_cadena_share, no_cadena_pct = "0", "0.00"
    lmax = max(lam) if lam else None
    return {
        "paquetes": len(claves),
        "N": sum(N_por_pkg[p] for p in claves),
        "E_all": sum(E_all_por_pkg[p] for p in claves),
        "E_valor": sum(E_valor_por_pkg[p] for p in claves),
        "L_max": max(L_por_pkg[p] for p in claves) if claves else 0,
        "L_total": sum(L_por_pkg[p] for p in claves),
        "L_por_paquete": {p: L_por_pkg[p] for p in claves},
        "cortes": n,
        "lam_hist": {str(k): v for k, v in sorted(lam.items())},
        "lam2": lam2,
        "lam2_share": lam2_share,
        "lam2_pct": lam2_pct,
        "lam_max": lmax,
        "lam_max_paquetes": sorted({c["pkg"] for c in filas
                                    if c["lam"] == lmax}) if lam else [],
        "no_cadena": len(nc),
        "no_cadena_share": no_cadena_share,
        "no_cadena_pct": no_cadena_pct,
        "lam_min_sin_cadena": min((c["lam"] for c in nc), default=None),
        "sin_cadena_lam_hist": {
            str(k): v for k, v in
            sorted(Counter(c["lam"] for c in nc).items())},
        "sin_cadena_paquetes": sorted({c["pkg"] for c in nc}),
        "sin_cadena_por_paquete": {
            k: v for k, v in sorted(Counter(c["pkg"] for c in nc).items())},
    }


def main():
    fallos_integridad = []
    for nombre, ruta, esperado in (
            ("fuente_estados65_min.json.gz", FUENTE, HASH_FUENTE),
            ("marco.py", AQUI / "marco.py", HASH_MARCO),
            ("geometria.py", AQUI / "geometria.py", HASH_GEOMETRIA),
            ("exacto.py", AQUI / "exacto.py", HASH_EXACTO)):
        if not ruta.is_file():
            fallos_integridad.append(f"falta {nombre}")
            sha = None
        else:
            sha = sha256_archivo(ruta)
            if sha != esperado:
                fallos_integridad.append(
                    f"sha256({nombre}) {sha} != {esperado}")
    if not PREREG.is_file():
        fallos_integridad.append("falta PREREGISTRO_M2_OOS.md")
        sha_prereg = None
    else:
        sha_prereg = sha256_archivo(PREREG)
    sha_script = sha256_archivo(Path(__file__))

    # Carga de la fuente y muestra congelada.
    fallos_muestra = []
    try:
        datos = json.loads(gzip.open(FUENTE, "rt", encoding="utf-8").read())
    except Exception as exc:  # fuente ilegible: RC 1 sin escribir
        print(f"ABORTA (1): fuente ilegible: {exc}", file=sys.stderr)
        return 1
    estados = datos.get("estados")
    if not isinstance(estados, list):
        print("ABORTA (1): fuente sin lista estados", file=sys.stderr)
        return 1
    if len(estados) != 65:
        fallos_muestra.append(f"estados={len(estados)} != 65")
    ids = [e.get("id") for e in estados if isinstance(e, dict)]
    if len(ids) != len(estados) or len(set(ids)) != len(ids):
        fallos_muestra.append("ids de estado ausentes o repetidos")
    cohortes = [e for e in estados
                if isinstance(e, dict)
                and str(e.get("id", "")).startswith("cohorte:")]
    if len(cohortes) != 11:
        fallos_muestra.append(f"cohorte={len(cohortes)} != 11")
    por_id = {e.get("id"): e for e in cohortes if isinstance(e, dict)}
    pkg_cohorte = sorted(e.get("pkg") for e in cohortes
                         if isinstance(e, dict))
    if pkg_cohorte != sorted(set(pkg_cohorte)):
        fallos_muestra.append("pkgs de cohorte repetidos")
    for pkg in PAQUETES:
        eid = f"cohorte:{pkg}"
        if eid not in por_id:
            fallos_muestra.append(f"falta {eid}")
        elif por_id[eid].get("pkg") != pkg:
            fallos_muestra.append(
                f"{eid}: pkg={por_id[eid].get('pkg')!r} != {pkg!r}")
    for pkg in EXCLUIDOS_COHORTE:
        if f"cohorte:{pkg}" not in por_id:
            fallos_muestra.append(f"falta cohorte excluido {pkg}")

    # Comprobar que ninguno de los 9 paquetes esta en el corpus sellado.
    claves_selladas = {}
    for nombre_fam, f in sorted(familias().items()):
        try:
            d = json.loads(Path(f["grafos"]).read_text(encoding="utf-8"))
            claves = set(d.get("paquetes", {}).keys())
        except Exception as exc:
            fallos_muestra.append(f"familia {nombre_fam} ilegible: {exc}")
            claves = set()
        claves_selladas[nombre_fam] = sorted(claves)
        nombres = set(claves)
        if nombre_fam == "T3":
            nombres |= _nombres_base_t3(claves)
        for pkg in PAQUETES:
            if pkg in nombres:
                fallos_muestra.append(
                    f"{pkg} aparece en corpus sellado {nombre_fam}")

    # Construccion de grafos y cortes.
    fallos_grafo = []
    fallos_guarda = []
    datos_grafos = {}
    for pkg in PAQUETES:
        estado = por_id.get(f"cohorte:{pkg}")
        if estado is None:
            fallos_grafo.append(f"falta estado cohorte:{pkg}")
            continue
        nodos, e_all, e_valor = _grafo_paquete(estado, pkg, fallos_grafo)
        datos_grafos[pkg] = {
            "N": len(nodos),
            "E_all": len(e_all),
            "E_valor": len(e_valor),
            "nodos": nodos,
            "e_all": e_all,
            "e_valor": e_valor,
        }

    salidas = {}
    for nombre_grafo, campo in (("G_all", "e_all"), ("G_valor", "e_valor")):
        por_paquete = {}
        filas_todas = []
        for pkg in PAQUETES:
            dg = datos_grafos.get(pkg)
            if dg is None:
                continue
            fs, g, aL = cortes_de_paquete(dg["nodos"], dg[campo], Abs(2))
            comprobados, fallos = _verificar_guarda(
                fs, g, aL, dg["nodos"])
            for f in fallos:
                fallos_guarda.append(f"{nombre_grafo}/{pkg}: {f}")
            filas = []
            for f in fs:
                filas.append({"pkg": pkg, **f})
            filas_todas.extend(filas)
            por_paquete[pkg] = {
                "filas": filas,
                "N": dg["N"],
                "E": len(dg[campo]),
                "L": len(g["ln"]),
                "scc_ge2": sum(1 for t in g["tam"] if t >= 2),
                "guarda_comprobados": comprobados,
                "guarda_fallos": len(fallos),
            }
        salidas[nombre_grafo] = {
            "por_paquete": por_paquete,
            "filas": filas_todas,
        }

    # Agregados, metricas y P1/P2.
    grafos_out = {}
    cortes_out = {}
    p1_out = {}
    p2_out = {}
    ver_out = {}
    for nombre_grafo in ("G_all", "G_valor"):
        por_paquete = salidas[nombre_grafo]["por_paquete"]
        filas_todas = salidas[nombre_grafo]["filas"]
        grafos_out[nombre_grafo] = {
            "definicion": (
                "nodos con prefijo pkg; aristas intra-paquete de "
                + ("import, deferred y type" if nombre_grafo == "G_all"
                   else "import y deferred")),
            "por_paquete": {
                pkg: {"N": por_paquete[pkg]["N"],
                      "E": por_paquete[pkg]["E"],
                      "L": por_paquete[pkg]["L"],
                      "scc_ge2": por_paquete[pkg]["scc_ge2"]}
                for pkg in PAQUETES if pkg in por_paquete},
            "agregado": {
                "paquetes": len(por_paquete),
                "N": sum(por_paquete[p]["N"] for p in por_paquete),
                "E": sum(por_paquete[p]["E"] for p in por_paquete),
                "L_max": max((por_paquete[p]["L"] for p in por_paquete),
                             default=0),
                "scc_ge2_total": sum(por_paquete[p]["scc_ge2"]
                                     for p in por_paquete),
            },
        }
        N_por_pkg = {p: datos_grafos[p]["N"] for p in PAQUETES
                     if p in por_paquete}
        E_all_por_pkg = {p: datos_grafos[p]["E_all"] for p in PAQUETES
                         if p in por_paquete}
        E_valor_por_pkg = {p: datos_grafos[p]["E_valor"] for p in PAQUETES
                           if p in por_paquete}
        L_por_pkg = {p: por_paquete[p]["L"] for p in PAQUETES
                     if p in por_paquete}
        cortes_out[nombre_grafo] = {
            "por_paquete": {
                pkg: _metricas_paquete(
                    por_paquete[pkg]["filas"], pkg,
                    N_por_pkg[pkg], E_all_por_pkg[pkg],
                    E_valor_por_pkg[pkg], L_por_pkg[pkg])
                for pkg in PAQUETES if pkg in por_paquete},
            "agregado": _metricas_agregado(
                filas_todas, [p for p in PAQUETES if p in por_paquete],
                N_por_pkg, E_all_por_pkg, E_valor_por_pkg, L_por_pkg),
        }
        p1_out[nombre_grafo] = p1(filas_todas)
        p2_out[nombre_grafo] = p2(filas_todas)
        ver_out[nombre_grafo] = veredicto_global(
            p1_out[nombre_grafo], p2_out[nombre_grafo], len(filas_todas))

    # Validacion estructural de P2: todo corte sin cadena con lambda >= 4.
    fallos_p2 = []
    p2_estruct = {}
    for nombre_grafo in ("G_all", "G_valor"):
        ok = p2_out[nombre_grafo]["todos_lam_ge4"]
        p2_estruct[nombre_grafo] = {
            "todos_lam_ge4": ok,
            "lam_min_sin_cadena": p2_out[nombre_grafo][
                "lam_min_sin_cadena"],
            "cortes": p2_out[nombre_grafo]["cortes"],
        }
        if not ok:
            fallos_p2.append(f"{nombre_grafo}: hay corte sin cadena con lam<4")

    # Validaciones de salida (float/rutas) y armado final.
    val_integridad = {
        "fuente": {"ruta": _rel(FUENTE), "sha256": sha256_archivo(FUENTE)
                   if FUENTE.is_file() else None,
                   "sha256_esperado": HASH_FUENTE},
        "preregistro": {"ruta": _rel(PREREG), "sha256": sha_prereg},
        "script": {"ruta": _rel(Path(__file__)), "sha256": sha_script},
        "marco_py": sha256_archivo(AQUI / "marco.py"),
        "geometria_py": sha256_archivo(AQUI / "geometria.py"),
        "exacto_py": sha256_archivo(AQUI / "exacto.py"),
        "fallos": len(fallos_integridad),
        "detalle_fallos": fallos_integridad,
    }
    val_muestra = {
        "estados": len(estados),
        "cohorte": len(cohortes),
        "paquetes": [{"id": f"cohorte:{p}", "pkg": p} for p in PAQUETES],
        "excluidos_cohorte": list(EXCLUIDOS_COHORTE),
        "sellado_claves_por_familia": {
            k: len(v) for k, v in sorted(claves_selladas.items())},
        "fallos": len(fallos_muestra),
        "detalle_fallos": fallos_muestra,
    }
    val_grafo = {
        "por_paquete": {
            pkg: {"N": datos_grafos[pkg]["N"],
                  "E_all": datos_grafos[pkg]["E_all"],
                  "E_valor": datos_grafos[pkg]["E_valor"],
                  "nodos_ordenados": True,
                  "aristas_ordenadas": True,
                  "sin_auto_aristas": True,
                  "E_valor_subconjunto_E_all": True}
            for pkg in PAQUETES if pkg in datos_grafos},
        "fallos": len(fallos_grafo),
        "detalle_fallos": fallos_grafo[:80],
    }
    val_guarda = {
        "por_grafo_paquete": {
            gg: {
                pkg: {
                    "comprobados": salidas[gg]["por_paquete"][pkg][
                        "guarda_comprobados"],
                    "fallos": salidas[gg]["por_paquete"][pkg][
                        "guarda_fallos"],
                }
                for pkg in PAQUETES
                if pkg in salidas[gg]["por_paquete"]}
            for gg in ("G_all", "G_valor")},
        "fallos": len(fallos_guarda),
        "detalle_fallos": fallos_guarda[:80],
    }
    val_p2 = {
        "G_all": p2_estruct["G_all"],
        "G_valor": p2_estruct["G_valor"],
        "fallos": len(fallos_p2),
        "detalle_fallos": fallos_p2,
    }
    val_det = {
        "float_en_salida": 0,
        "rutas_absolutas_en_salida": 0,
        "orden_determinista": True,
        "nota": ("dos ejecuciones consecutivas con "
                 "PYTHONDONTWRITEBYTECODE=1 python3.14 -B deben dar "
                 "artefactos identicos byte a byte; se verifica con cmp"),
        "fallos": 0,
    }
    validaciones = {
        "integridad": val_integridad,
        "muestra": val_muestra,
        "grafo": val_grafo,
        "guarda_lema": val_guarda,
        "p2_estructural": val_p2,
        "determinismo": val_det,
    }

    # Si algo falla, RC 1 sin escribir artefacto.
    fallos_tot = (len(fallos_integridad) + len(fallos_muestra)
                  + len(fallos_grafo) + len(fallos_guarda) + len(fallos_p2))
    if fallos_tot:
        for nombre, cont in (("integridad", fallos_integridad),
                             ("muestra", fallos_muestra),
                             ("grafo", fallos_grafo),
                             ("guarda", fallos_guarda),
                             ("p2", fallos_p2)):
            for f in cont[:40]:
                print(f"ABORTA (1) {nombre}: {f}", file=sys.stderr)
        return 1

    P1_prim = p1_out["G_all"]
    P2_prim = p2_out["G_all"]
    ver_prim = ver_out["G_all"]
    salida = {
        "experimento": (
            "M2 OOS: validacion fuera de muestra de P1 y P2 en 9 paquetes "
            "retenidos de estados65"),
        "definicion": (
            "Nodos con prefijo pkg (pkg o pkg.*) en cada estado cohorte:*; "
            "G_all = union de aristas intra-paquete de import, deferred y "
            "type; G_valor = import y deferred; compuerta Abs(2); P1/P2 con "
            "los umbrales sellados del corte M1"),
        "preregistro": {"ruta": _rel(PREREG), "sha256": sha_prereg},
        "fuente": {"ruta": _rel(FUENTE),
                   "sha256": sha256_archivo(FUENTE)},
        "muestra": {
            "estados": len(estados),
            "cohorte": len(cohortes),
            "paquetes": [{"id": f"cohorte:{p}", "pkg": p}
                         for p in PAQUETES],
            "excluidos_cohorte": list(EXCLUIDOS_COHORTE),
        },
        "sha256_script": sha_script,
        "validaciones": validaciones,
        "grafos": grafos_out,
        "cortes_por_paquete": cortes_out,
        "P1_primario": P1_prim,
        "P2_primario": P2_prim,
        "veredicto_primario": ver_prim,
        "secundario_sensibilidad": {
            "definicion": "G_valor = aristas intra-paquete de import y deferred",
            "P1": p1_out["G_valor"],
            "P2": p2_out["G_valor"],
            "veredicto": ver_out["G_valor"],
        },
        "conteos_globales": {
            "paquetes": len(PAQUETES),
            "nodos": grafos_out["G_all"]["agregado"]["N"],
            "aristas_all": grafos_out["G_all"]["agregado"]["E"],
            "aristas_valor": grafos_out["G_valor"]["agregado"]["E"],
            "cortes_all": P1_prim["cortes"],
            "cortes_valor": p1_out["G_valor"]["cortes"],
            "lam_max_all": P1_prim["lam_max"],
            "lam_max_valor": p1_out["G_valor"]["lam_max"],
            "sin_cadena_all": P2_prim["no_cadena"],
            "sin_cadena_valor": p2_out["G_valor"]["no_cadena"],
            "veredicto_primario": ver_prim,
            "veredicto_secundario": ver_out["G_valor"],
        },
    }

    if _contar_floats(salida) != 0:
        print("ABORTA (1): float en salida", file=sys.stderr)
        return 1
    if _contar_absolutas(salida) != 0:
        print("ABORTA (1): ruta absoluta en salida", file=sys.stderr)
        return 1
    SALIDA.write_text(
        json.dumps(salida, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(f"veredicto primario: {ver_prim} "
          f"(P1={P1_prim['veredicto']} P2={P2_prim['veredicto']})")
    print(f"secundario: {ver_out['G_valor']} "
          f"(P1={p1_out['G_valor']['veredicto']} "
          f"P2={p2_out['G_valor']['veredicto']})")
    print(f"cortes all={P1_prim['cortes']} valor={p1_out['G_valor']['cortes']} "
          f"nodos={grafos_out['G_all']['agregado']['N']} "
          f"aristas all={grafos_out['G_all']['agregado']['E']} "
          f"valor={grafos_out['G_valor']['agregado']['E']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
