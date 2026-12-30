#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M1.15: efecto de re-extraer T3 sin aristas solo-tipo (variante valor).

Ejecuta el contrato congelado en `PREREGISTRO_M1_15.md`. Lee en solo lectura
los datos sellados de `~/investigacion-relevo-t3` y `grafos_t3_valor.json`
(producido por `extraer_t3_valor.py`), reproduce exactamente el estado antes
(408 cortes, campos campo a campo), mide el estado despues y escribe
`hipotesis_m1_15.json`.

Solo int/Fraction; cero float, cero red, cero reloj, cero rutas absolutas.
Salida determinista byte a byte. RC 2 = bloqueo de insumos (clones);
RC 1 = cualquier validacion fallida (sin escribir artefacto).
"""
import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))
import extraer_t3_valor as ev  # noqa: E402
from exacto import d2  # noqa: E402
from geometria import condensacion  # noqa: E402
from marco import Abs, _rel, aristas_de, cortes_de_paquete  # noqa: E402

T3 = RAIZ / "investigacion-relevo-t3"
PREREG = AQUI / "PREREGISTRO_M1_15.md"
EXTRAER = AQUI / "extraer_t3_valor.py"
GRAFOS_VALOR = AQUI / "grafos_t3_valor.json"
SALIDA = AQUI / "hipotesis_m1_15.json"
GRAFOS_T3 = T3 / "datos" / "grafos_t3.json"
CORTES_T3 = T3 / "cortes_t3.json"
SELECCION_T3 = T3 / "datos" / "seleccion_t3.json"
RESUMEN_T3 = T3 / "resumen_t3.json"

HASH_MARCO = "053188c5a1de3883cc855a1dbd6bae2af0fb76c3bcaa617c77bd0b537b45e6d1"
HASH_GEOMETRIA = "b905415e3e719e4d11cf61a315c6969a153035a4730a6007638e8cc5b69636ef"

P1_BANDA = (Fraction(4, 5), Fraction(9, 10))
P1_COLA_MIN = 20
P2_BANDA = (Fraction(4, 100), Fraction(7, 100))
P2_LAM_MIN = 4
ESTRATOS = ("all", "lam2", "long", "sin")

EXPECTED_LAM_HIST = {2: 330, 3: 42, 4: 8, 5: 7, 6: 9, 7: 1, 8: 1,
                     9: 4, 10: 2, 17: 1, 27: 1, 29: 2}
EXPECTED_NODOS_REPO = {"astro": 1508, "hono": 356, "nest": 1664,
                       "query": 179, "trpc": 424, "vue": 355}
EXPECTED_ARISTAS_REPO = {"astro": 3019, "hono": 941, "nest": 3513,
                         "query": 458, "trpc": 944, "vue": 1164}
EXPECTED_PAQUETES_REPO = {"astro": 9, "hono": 2, "nest": 6,
                          "query": 3, "trpc": 3, "vue": 7}

def sha256_archivo(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def cargar_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def d6(x):
    signo = "-" if x < 0 else ""
    q, _ = divmod(abs(x.numerator) * 10 ** 6, x.denominator)
    return f"{signo}{q // 10 ** 6}.{q % 10 ** 6:06d}"


def exacta(x):
    return f"{x.numerator}/{x.denominator}"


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


# ------------------------------------------------------------ medida completa
def _fila_completa(pkg, f, g, aL, nodos):
    """Completa la fila de marco.desglose con los campos sellados F/R/FR/ind."""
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

    # convencion sellada M_c para F/R/FR (identica a medir_t3.desglose)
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
    row = {k: v for k, v in f.items() if k not in ("tam2", "comp2", "mo")}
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
    return row


def filas_completas(datos):
    filas, paquetes = [], []
    for pkg, p in sorted(datos["paquetes"].items()):
        nodos = p["nodos"]
        aristas = aristas_de(p)
        fs, g, aL = cortes_de_paquete(nodos, aristas, Abs(2))
        paquetes.append({
            "pkg": pkg, "N": len(nodos), "E": len(aristas),
            "L": len(g["ln"]), "cortes": len(fs),
            "scc_ge2": sum(1 for t in g["tam"] if t >= 2),
        })
        for f in fs:
            filas.append(_fila_completa(pkg, f, g, aL, nodos))
    return {"paquetes": paquetes, "cortes": filas}


# ------------------------------------------------------------ P1/P2 (sellados)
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
        "lam2": lam[2], "lam2_share": str(s), "lam2_pct": d2(s * 100),
        "banda_80_90": banda,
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
        "cortes": n, "no_cadena": len(nc), "no_cadena_share": str(s),
        "no_cadena_pct": d2(s * 100), "banda_4_7": banda,
        "lam_min_sin_cadena": mins, "todos_lam_ge4": todos,
        "sin_cadena_lam_hist": {
            str(k): v for k, v in
            sorted(Counter(c["lam"] for c in nc).items())},
        "sin_cadena_por_paquete": {
            k: v for k, v in sorted(Counter(c["pkg"] for c in nc).items())},
        "veredicto": "SOBREVIVE" if (banda and todos) else "FALSADA",
    }


# ------------------------------------------------------------ metricas
def _hist(valores):
    return {str(k): v for k, v in sorted(Counter(valores).items())}


def lado_stats(filas):
    n = len(filas)
    F = sum(1 for c in filas if c["lado"] == "forward_only")
    R = sum(1 for c in filas if c["lado"] == "return_only")
    B = sum(1 for c in filas if c["lado"] == "both")
    otros = n - F - R - B
    S = F - R
    if n:
        p = Fraction(S, n)
        pe, pd = exacta(p), d6(p)
    else:
        pe, pd = None, None
    return {"N": n, "F": F, "R": R, "B": B, "otros": otros,
            "S": S, "p_exacta": pe, "p_d6": pd}


def _delta_lado(a, b):
    da = a["p_exacta"]
    db = b["p_exacta"]
    if a["N"] and b["N"]:
        dp = Fraction(b["S"], b["N"]) - Fraction(a["S"], a["N"])
        dpe, dpd = exacta(dp), d6(dp)
    else:
        dpe, dpd = None, None
    return {"dF": b["F"] - a["F"], "dR": b["R"] - a["R"],
            "dB": b["B"] - a["B"], "dN": b["N"] - a["N"],
            "dS": b["S"] - a["S"],
            "dp_exacta": dpe, "dp_d6": dpd}


def _hist_dc(filas):
    return _hist(c["dc"] for c in filas)


def _dc_bloque(filas):
    h = _hist_dc(filas)
    dc1 = sum(1 for c in filas if c["dc"] == 1)
    return {"hist": h, "dc_1": dc1,
            "dc_ge_2": len(filas) - dc1, "total": len(filas)}


def _subset(filas, nombre):
    if nombre == "all":
        return filas
    if nombre == "lam2":
        return [c for c in filas if c["lam"] == 2]
    if nombre == "long":
        return [c for c in filas if c["lam"] >= 3 and c["cadena"]]
    if nombre == "sin":
        return [c for c in filas if not c["cadena"]]
    raise ValueError(nombre)


def resumen_cortes(filas, claves_pkg):
    n = len(filas)
    lam = Counter(c["lam"] for c in filas)
    lam2 = lam[2]
    s2 = Fraction(lam2, n) if n else Fraction(0)
    nc = [c for c in filas if not c["cadena"]]
    snc = Fraction(len(nc), n) if n else Fraction(0)
    lmax = max(lam) if lam else None
    lam4 = [c for c in filas if c["lam"] == 4]
    por_paquete = {pkg: 0 for pkg in sorted(claves_pkg)}
    for c in filas:
        por_paquete[c["pkg"]] = por_paquete.get(c["pkg"], 0) + 1
    por_repo = {}
    for pkg in sorted(claves_pkg):
        repo = pkg.split(":", 1)[0]
        por_repo[repo] = por_repo.get(repo, 0) + por_paquete.get(pkg, 0)
    dc = {
        "global": _dc_bloque(filas),
        "lam2": _dc_bloque([c for c in filas if c["lam"] == 2]),
        "lam4_con_cadena": _dc_bloque([c for c in lam4 if c["cadena"]]),
        "lam4_sin_cadena": _dc_bloque([c for c in lam4 if not c["cadena"]]),
        "sin": _dc_bloque(nc),
        "dc_1": sum(1 for c in filas if c["dc"] == 1),
        "dc_ge_2": sum(1 for c in filas if c["dc"] >= 2),
    }
    reg = Counter(c["regimen"] for c in filas)
    fte = Counter(c["fuentes"] for c in filas)
    sumi = Counter(c["sumideros"] for c in filas)
    return {
        "total": n,
        "por_paquete": por_paquete,
        "por_repo": por_repo,
        "lam_hist": {str(k): v for k, v in sorted(lam.items())},
        "lam2": {
            "conteo": lam2,
            "cuota_exacta": exacta(s2),
            "cuota_d6": d6(s2),
        },
        "lam4": {
            "total": len(lam4),
            "con_cadena": sum(1 for c in lam4 if c["cadena"]),
            "sin_cadena": sum(1 for c in lam4 if not c["cadena"]),
        },
        "lam_max": lmax,
        "lam_max_paquetes": sorted({c["pkg"] for c in filas
                                    if c["lam"] == lmax}) if lam else [],
        "cadena": {
            "con_cadena": n - len(nc),
            "sin_cadena": len(nc),
        },
        "sin_cadena": {
            "conteo": len(nc),
            "cuota_exacta": exacta(snc),
            "cuota_d6": d6(snc),
            "min_lam": min((c["lam"] for c in nc), default=None),
            "todos_lam_ge_4": all(c["lam"] >= 4 for c in nc),
            "lam_hist": _hist(c["lam"] for c in nc),
            "paquetes": sorted({c["pkg"] for c in nc}),
            "por_paquete": {
                k: v for k, v in sorted(
                    Counter(c["pkg"] for c in nc).items())},
        },
        "lado": {e: lado_stats(_subset(filas, e)) for e in ESTRATOS},
        "dc": dc,
        "regimen": {k: reg.get(k, 0) for k in
                    ("abanico", "anulacion", "exilio")},
        "relay": {
            "con_relay": sum(1 for c in filas if c["relay"]),
            "terminal": sum(1 for c in filas if c["terminal"]),
            "por_paquete": {
                k: v for k, v in sorted(Counter(
                    c["pkg"] for c in filas if c["relay"]).items())},
        },
        "fuentes_sumideros": {
            "fuentes": {str(k): v for k, v in sorted(fte.items())},
            "sumideros": {str(k): v for k, v in sorted(sumi.items())},
            "fuentes_1": fte.get(1, 0),
            "sumideros_1": sumi.get(1, 0),
            "todos_fuente_1": (all(c["fuentes"] == 1 for c in filas)
                               if n else True),
            "todos_sumidero_1": (all(c["sumideros"] == 1 for c in filas)
                                 if n else True),
        },
        "P1": p1(filas),
        "P2": p2(filas),
    }


def polaridad_antes_despues(filas_a, filas_b, claves_pkg):
    def _por_estrato(fs_a, fs_b):
        out = {}
        for e in ESTRATOS:
            a = lado_stats(_subset(fs_a, e))
            b = lado_stats(_subset(fs_b, e))
            out[e] = {"antes": a, "despues": b, "delta": _delta_lado(a, b)}
        return out
    por_pkg = {}
    for pkg in sorted(claves_pkg):
        fa = [c for c in filas_a if c["pkg"] == pkg]
        fb = [c for c in filas_b if c["pkg"] == pkg]
        if not fa and not fb:
            continue
        aa = lado_stats(fa)
        bb = lado_stats(fb)
        por_pkg[pkg] = {"antes": aa, "despues": bb,
                        "delta": _delta_lado(aa, bb)}
    return {"por_estrato": _por_estrato(filas_a, filas_b),
            "por_paquete": por_pkg}


# ------------------------------------------------------------ validaciones
_REQUERIDOS = ("C2", "C2_ind", "F", "FR", "M", "M_ind", "R", "cadena",
               "dc", "dc_ind", "exilio", "fuentes", "gordos", "lado",
               "lado_ind", "lam", "max_perdido", "n_gordos",
               "n_gordos_ind", "perfil", "pkg", "regimen", "relay",
               "relay_ind", "sumideros", "terminal", "u", "v")


def comparar_filas_reproduccion(calc, ref):
    fallos = []
    rc = {(r["pkg"], r["u"], r["v"]): r for r in ref}
    cc = {(r["pkg"], r["u"], r["v"]): r for r in calc}
    if len(rc) != len(ref):
        fallos.append("claves repetidas en sellado")
    if len(cc) != len(calc):
        fallos.append("claves repetidas en reproducido")
    if len(rc) != len(cc):
        fallos.append(f"cortes {len(cc)} != {len(rc)}")
    for k in sorted(set(rc) - set(cc)):
        fallos.append(f"falta corte {k}")
    for k in sorted(set(cc) - set(rc)):
        fallos.append(f"sobra corte {k}")
    for k in sorted(set(rc) & set(cc)):
        a, b = rc[k], cc[k]
        if set(a) != set(b):
            fallos.append(f"{k}: campos distintos {sorted(set(a) ^ set(b))}")
            continue
        for campo in sorted(a):
            if a[campo] != b[campo]:
                fallos.append(f"{k}.{campo}: sellado={a[campo]!r} "
                              f"medido={b[campo]!r}")
    return fallos


def _comparar_dic(esp, obt, pref, fallos):
    if isinstance(esp, dict):
        if not isinstance(obt, dict):
            fallos.append(f"{pref}: no dict")
            return
        for k in esp:
            if k not in obt:
                fallos.append(f"{pref}.{k}: falta")
            else:
                _comparar_dic(esp[k], obt[k], f"{pref}.{k}", fallos)
        for k in obt:
            if k not in esp:
                fallos.append(f"{pref}.{k}: sobra")
        return
    if isinstance(esp, list):
        if not isinstance(obt, list):
            fallos.append(f"{pref}: no lista")
            return
        if esp != obt:
            fallos.append(f"{pref}: lista distinta")
        return
    if type(esp) is not type(obt) or esp != obt:
        fallos.append(f"{pref}: esperado={esp!r} obtenido={obt!r}")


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


def main():
    # insumos: clones primero (RC 2) y hashes (RC 1)
    rc_clon, fallos_clon, info_clones = ev.revisar_clones()
    if rc_clon:
        for f in fallos_clon:
            print(f"ABORTA (2): {f}", file=sys.stderr)
        return 2
    fallos_integridad = []
    fallos_hash_t3, hashes_t3 = ev.revisar_hashes()
    fallos_integridad.extend(fallos_hash_t3)
    for nombre, ruta, esperado in (
            ("marco.py", AQUI / "marco.py", HASH_MARCO),
            ("geometria.py", AQUI / "geometria.py", HASH_GEOMETRIA)):
        h = sha256_archivo(ruta)
        if h != esperado:
            fallos_integridad.append(
                f"sha256({nombre}) {h} != {esperado}")
    if not GRAFOS_VALOR.is_file():
        print("ABORTA (1): falta grafos_t3_valor.json", file=sys.stderr)
        return 1
    gv = cargar_json(GRAFOS_VALOR)
    datos_t3 = cargar_json(GRAFOS_T3)
    cortes_sell = cargar_json(CORTES_T3)
    seleccion = cargar_json(SELECCION_T3)
    resumen_t3 = cargar_json(RESUMEN_T3)
    sha_prereg = hashes_t3["PREREGISTRO_M1_15.md"]
    sha_scripts = {
        "extraer_t3_valor.py": sha256_archivo(EXTRAER),
        "hipotesis_m1_15.py": sha256_archivo(Path(__file__)),
    }
    if gv.get("sha256_script") != sha_scripts["extraer_t3_valor.py"]:
        fallos_integridad.append(
            "grafos_t3_valor.json.sha256_script != sha256(extraer_t3_valor.py)")
    if gv.get("preregistro", {}).get("sha256") != sha_prereg:
        fallos_integridad.append(
            "grafos_t3_valor.json.preregistro.sha256 != preregistro")
    # hashes de fuentes publicados en el grafo valor
    for rel, h in hashes_t3.items():
        if rel == "PREREGISTRO_M1_15.md":
            continue
        en_gv = gv.get("fuentes", {}).get(rel, {}).get("sha256")
        if en_gv != h:
            fallos_integridad.append(
                f"grafos_t3_valor.fuentes[{rel}].sha256 != {h}")

    at_cls = ev.autotest_clasificador()
    fallos_autotest = at_cls["detalle_fallos"] if at_cls["fallos"] else []

    # estado antes y despues
    filas_antes = filas_completas(datos_t3)
    datos_valor = {"paquetes": gv["paquetes"]}
    filas_despues = filas_completas(datos_valor)
    claves = sorted(datos_t3["paquetes"])
    res_antes = resumen_cortes(filas_antes["cortes"], claves)
    res_despues = resumen_cortes(filas_despues["cortes"], claves)
    p1_antes = p1(filas_antes["cortes"])
    p2_antes = p2(filas_antes["cortes"])
    p1_desp = p1(filas_despues["cortes"])
    p2_desp = p2(filas_despues["cortes"])

    # ------ validacion nodos / aristas / contención
    fallos_nodos = []
    if claves != sorted(gv.get("paquetes", {})):
        fallos_nodos.append("claves grafos_valor != selladas")
    claves_sel = sorted(u["pkg"] for u in seleccion["paquetes"])
    if claves != claves_sel:
        fallos_nodos.append("claves grafos_t3 != seleccion_t3")
    tot_nodos = sum(len(datos_t3["paquetes"][p]["nodos"])
                    for p in claves)
    if tot_nodos != 4486:
        fallos_nodos.append(f"nodos={tot_nodos} != 4486")
    for repo, esperado in EXPECTED_PAQUETES_REPO.items():
        np = sum(1 for p in claves if p.startswith(repo + ":"))
        if np != esperado:
            fallos_nodos.append(f"paquetes {repo}: {np} != {esperado}")
    for repo, esperado in EXPECTED_NODOS_REPO.items():
        nn = sum(len(datos_t3["paquetes"][p]["nodos"]) for p in claves
                 if p.startswith(repo + ":"))
        if nn != esperado:
            fallos_nodos.append(f"nodos {repo}: {nn} != {esperado}")
    for repo, esperado in EXPECTED_ARISTAS_REPO.items():
        ne = sum(len(aristas_de(datos_t3["paquetes"][p])) for p in claves
                 if p.startswith(repo + ":"))
        if ne != esperado:
            fallos_nodos.append(f"aristas {repo}: {ne} != {esperado}")
    tot_e_t3 = 0
    tot_e_val = 0
    tot_e_tipo = 0
    tot_e_solo = 0
    tot_e_mixta = 0
    audit = gv.get("auditoria_tipo", {}).get("por_paquete", {})
    grafos_por_pkg = {}
    for pkg in claves:
        p3 = datos_t3["paquetes"][pkg]
        pv = gv["paquetes"][pkg]
        nodos3 = list(p3["nodos"])
        nodosv = list(pv["nodos"])
        if nodos3 != nodosv:
            fallos_nodos.append(f"{pkg}: nodos antes != despues")
        E_t3 = set(map(tuple, aristas_de(p3)))
        E_val = set(map(tuple, aristas_de(pv)))
        # comprobar que clases.type/deferred vacias
        if pv.get("clases", {}).get("type") not in ([], None):
            fallos_nodos.append(f"{pkg}: clases.type no vacia")
        if pv.get("clases", {}).get("deferred") not in ([], None):
            fallos_nodos.append(f"{pkg}: clases.deferred no vacia")
        a = audit.get(pkg)
        if a is None:
            fallos_nodos.append(f"{pkg}: falta auditoria_tipo")
            E_solo, E_mixta = set(), set()
        else:
            E_solo = set(map(tuple, a.get("E_solo_tipo_lista", [])))
            E_mixta = set(map(tuple, a.get("E_mixta_lista", [])))
            if a.get("E_T3") != len(E_t3):
                fallos_nodos.append(f"{pkg}: audit E_T3")
            if a.get("E_valor") != len(E_val):
                fallos_nodos.append(f"{pkg}: audit E_valor")
            if a.get("E_solo_tipo") != len(E_solo):
                fallos_nodos.append(f"{pkg}: audit E_solo_tipo")
            if a.get("E_mixta") != len(E_mixta):
                fallos_nodos.append(f"{pkg}: audit E_mixta")
        E_tipo = E_solo | E_mixta
        if a is not None and a.get("E_tipo") != len(E_tipo):
            fallos_nodos.append(f"{pkg}: audit E_tipo")
        if not E_val <= E_t3:
            fallos_nodos.append(f"{pkg}: E_valor no subconjunto E_T3")
        if not E_tipo <= E_t3:
            fallos_nodos.append(f"{pkg}: E_tipo no subconjunto E_T3")
        if (E_val | E_tipo) != E_t3:
            fallos_nodos.append(f"{pkg}: E_valor U E_tipo != E_T3")
        if E_solo != (E_t3 - E_val):
            fallos_nodos.append(f"{pkg}: E_solo != E_T3 \\ E_valor")
        if E_mixta != (E_val & E_tipo):
            fallos_nodos.append(f"{pkg}: E_mixta != E_valor & E_tipo")
        if len(E_t3) != len(E_val) + len(E_solo):
            fallos_nodos.append(f"{pkg}: |E_T3| != |E_val|+|E_solo|")
        if len(E_val) + len(E_tipo) != len(E_t3) + len(E_mixta):
            fallos_nodos.append(f"{pkg}: identidad cardinales")
        if any(x == y for x, y in E_t3 | E_val):
            fallos_nodos.append(f"{pkg}: auto-arista")
        tot_e_t3 += len(E_t3)
        tot_e_val += len(E_val)
        tot_e_tipo += len(E_tipo)
        tot_e_solo += len(E_solo)
        tot_e_mixta += len(E_mixta)
        grafos_por_pkg[pkg] = {
            "N": len(nodos3), "E_antes": len(E_t3),
            "E_despues": len(E_val), "E_T3": len(E_t3),
            "E_valor": len(E_val), "E_tipo": len(E_tipo),
            "E_solo_tipo": len(E_solo), "E_mixta": len(E_mixta),
            "fraccion_E_antes": {
                "exacta": exacta(Fraction(len(E_t3), len(E_t3))),
                "d6": d6(Fraction(len(E_t3), len(E_t3)))},
            "fraccion_E_despues": {
                "exacta": exacta(Fraction(len(E_val), len(E_t3))),
                "d6": d6(Fraction(len(E_val), len(E_t3)))},
            "fraccion_valor_sobre_T3": {
                "exacta": exacta(Fraction(len(E_val), len(E_t3))),
                "d6": d6(Fraction(len(E_val), len(E_t3)))},
            "auditoria": (audit.get(pkg, {}) if a else {}),
        }
    if tot_e_t3 != 10039:
        fallos_nodos.append(f"E_T3 total {tot_e_t3} != 10039")
    if tot_e_val + tot_e_solo != 10039:
        fallos_nodos.append("sum E_valor+E_solo != 10039")
    if tot_e_val + tot_e_tipo != tot_e_t3 + tot_e_mixta:
        fallos_nodos.append("identidad cardinales global falla")

    # ------ validacion reproduccion exacta del estado antes
    fallos_repro = comparar_filas_reproduccion(
        filas_antes["cortes"], cortes_sell["cortes"])
    keys_sel = [(r["pkg"], r["u"], r["v"]) for r in cortes_sell["cortes"]]
    if len(keys_sel) != len(set(keys_sel)):
        fallos_repro.append("claves (pkg,u,v) no unicas en sellado")
    if len(filas_antes["paquetes"]) != 30:
        fallos_repro.append("paquetes antes != 30")
    if sum(p["N"] for p in filas_antes["paquetes"]) != 4486:
        fallos_repro.append("nodos antes != 4486")
    if sum(p["E"] for p in filas_antes["paquetes"]) != 10039:
        fallos_repro.append("aristas antes != 10039")
    if res_antes["total"] != 408:
        fallos_repro.append(f"cortes antes {res_antes['total']} != 408")
    hist_lam = {int(k): v for k, v in res_antes["lam_hist"].items()}
    if hist_lam != EXPECTED_LAM_HIST:
        fallos_repro.append(f"lam_hist antes {hist_lam} != esperado")
    sa = res_antes["sin_cadena"]
    if sa["conteo"] != 23:
        fallos_repro.append("sin_cadena antes != 23")
    if sa["min_lam"] != 5 or not sa["todos_lam_ge_4"]:
        fallos_repro.append("min lam sin cadena antes != 5 o <4")
    if not all(c["lam"] >= 5 for c in filas_antes["cortes"]
               if not c["cadena"]):
        fallos_repro.append("sin cadena con lam < 5 antes")
    l4 = res_antes["lam4"]
    if l4["con_cadena"] != 8 or l4["sin_cadena"] != 0:
        fallos_repro.append(f"lam4 antes {l4}")
    lado_all = res_antes["lado"]["all"]
    if (lado_all["F"], lado_all["R"], lado_all["B"]) != (210, 164, 34):
        fallos_repro.append(f"lado antes {lado_all}")
    rg = res_antes["regimen"]
    if (rg["abanico"], rg["anulacion"], rg["exilio"]) != (389, 15, 4):
        fallos_repro.append(f"regimen antes {rg}")
    if res_antes["relay"]["con_relay"] != 14:
        fallos_repro.append("relay antes != 14")
    if (res_antes["fuentes_sumideros"]["fuentes_1"] != 408
            or res_antes["fuentes_sumideros"]["sumideros_1"] != 408):
        fallos_repro.append("fuentes/sumideros antes != 1 en 408")
    _comparar_dic(resumen_t3["P1"], p1_antes, "P1_antes", fallos_repro)
    _comparar_dic(resumen_t3["P2"], p2_antes, "P2_antes", fallos_repro)
    if (p1_antes["lam2"], p1_antes["lam2_share"], p1_antes["lam2_pct"],
            p1_antes["lam_max"]) != (330, "55/68", "80.88", 29):
        fallos_repro.append("P1 antes constantes fijadas no coinciden")
    if (p2_antes["no_cadena"], p2_antes["no_cadena_share"],
            p2_antes["no_cadena_pct"],
            p2_antes["lam_min_sin_cadena"]) != (23, "23/408", "5.63", 5):
        fallos_repro.append("P2 antes constantes fijadas no coinciden")

    # ------ SCC
    scc_antes = {p["pkg"]: {"L": p["L"], "scc_ge2": p["scc_ge2"]}
                 for p in filas_antes["paquetes"]}
    scc_desp = {p["pkg"]: {"L": p["L"], "scc_ge2": p["scc_ge2"]}
                for p in filas_despues["paquetes"]}
    peril = sorted(p for p in claves if scc_desp[p]["L"] < 2)
    scc_por_pkg = {}
    for pkg in claves:
        scc_por_pkg[pkg] = {
            "L_antes": scc_antes[pkg]["L"],
            "L_despues": scc_desp[pkg]["L"],
            "scc_ge2_antes": scc_antes[pkg]["scc_ge2"],
            "scc_ge2_despues": scc_desp[pkg]["scc_ge2"],
            "L_sin_nodos_antes": scc_antes[pkg]["L"] < 2,
            "L_sin_nodos_despues": scc_desp[pkg]["L"] < 2,
        }
    scc_out = {
        "por_paquete": scc_por_pkg,
        "agregado": {
            "L_max_antes": max(scc_antes[p]["L"] for p in claves),
            "L_max_despues": max(scc_desp[p]["L"] for p in claves),
            "scc_ge2_total_antes": sum(scc_antes[p]["scc_ge2"]
                                      for p in claves),
            "scc_ge2_total_despues": sum(scc_desp[p]["scc_ge2"]
                                         for p in claves),
            "L_sin_nodos_antes": sorted(
                p for p in claves if scc_antes[p]["L"] < 2),
            "L_sin_nodos_despues": sorted(
                p for p in claves if scc_desp[p]["L"] < 2),
        },
        "paquetes_perdidos_L": peril,
    }

    # ------ destino de los 408 cortes originales
    antes_map = {(r["pkg"], r["u"], r["v"]): r
                 for r in cortes_sell["cortes"]}
    desp_map = {(r["pkg"], r["u"], r["v"]): r
                for r in filas_despues["cortes"]}
    iguales, cambian, ausentes, nuevos = [], [], [], []
    for key in sorted(antes_map):
        ra = antes_map[key]
        rb = desp_map.get(key)
        if rb is None:
            ausentes.append({"pkg": key[0], "u": key[1], "v": key[2]})
            continue
        if ra == rb:
            iguales.append([key[0], key[1], key[2]])
        else:
            campos = sorted(set(ra) | set(rb))
            cambiados = [c for c in campos if ra.get(c) != rb.get(c)]
            cambian.append({
                "pkg": key[0], "u": key[1], "v": key[2],
                "campos_cambiados": cambiados,
                "antes": {c: ra.get(c) for c in cambiados},
                "despues": {c: rb.get(c) for c in cambiados},
            })
    for key in sorted(desp_map):
        if key not in antes_map:
            nuevos.append(desp_map[key])
    destino = {
        "presentes_iguales": {"conteo": len(iguales), "claves": iguales},
        "presentes_cambian": {"conteo": len(cambian), "filas": cambian},
        "ausentes": {"conteo": len(ausentes), "filas": ausentes},
        "nuevos": {"conteo": len(nuevos), "filas": nuevos},
    }

    # ------ vista viva secundaria (despues)
    vivos = sorted(p for p in claves
                   if scc_desp[p]["L"] >= 2
                   and res_despues["por_paquete"].get(p, 0) > 0)
    cortes_vivos = [c for c in filas_despues["cortes"]
                    if c["pkg"] in set(vivos)]
    vista_viva = {
        "definicion": "paquetes con |L| >= 2 y al menos un corte despues",
        "paquetes": vivos,
        "n_paquetes": len(vivos),
        "cortes": len(cortes_vivos),
        "P1": p1(cortes_vivos),
        "P2": p2(cortes_vivos),
    }

    # ------ polaridad
    polaridad = polaridad_antes_despues(
        filas_antes["cortes"], filas_despues["cortes"], claves)

    # ------ grafo: tablas antes/despues por paquete, repo y agregado
    def _entrada_grafo(pkgs):
        return {
            "paquetes": len(pkgs),
            "N": sum(grafos_por_pkg[p]["N"] for p in pkgs),
            "E_antes": sum(grafos_por_pkg[p]["E_antes"] for p in pkgs),
            "E_despues": sum(grafos_por_pkg[p]["E_despues"] for p in pkgs),
            "E_T3": sum(grafos_por_pkg[p]["E_T3"] for p in pkgs),
            "E_valor": sum(grafos_por_pkg[p]["E_valor"] for p in pkgs),
            "E_tipo": sum(grafos_por_pkg[p]["E_tipo"] for p in pkgs),
            "E_solo_tipo": sum(grafos_por_pkg[p]["E_solo_tipo"] for p in pkgs),
            "E_mixta": sum(grafos_por_pkg[p]["E_mixta"] for p in pkgs),
        }
    por_repo_g = {}
    for repo in sorted(EXPECTED_PAQUETES_REPO):
        pk = [p for p in claves if p.startswith(repo + ":")]
        e = _entrada_grafo(pk)
        et = e["E_T3"]
        e["fraccion_valor_sobre_T3"] = {
            "exacta": exacta(Fraction(e["E_valor"], et)),
            "d6": d6(Fraction(e["E_valor"], et))}
        por_repo_g[repo] = e
    agregado_g = _entrada_grafo(claves)
    agregado_g["fraccion_valor_sobre_T3"] = {
        "exacta": exacta(Fraction(agregado_g["E_valor"], agregado_g["E_T3"])),
        "d6": d6(Fraction(agregado_g["E_valor"], agregado_g["E_T3"]))}
    por_pkg_antes = {}
    por_pkg_desp = {}
    for pkg in claves:
        g = grafos_por_pkg[pkg]
        et = g["E_T3"]
        por_pkg_antes[pkg] = {
            "N": g["N"], "E": g["E_antes"], "E_T3": et,
            "E_valor": g["E_valor"], "E_tipo": g["E_tipo"],
            "E_solo_tipo": g["E_solo_tipo"], "E_mixta": g["E_mixta"],
            "fraccion_E_sobre_E_T3": {
                "exacta": exacta(Fraction(g["E_antes"], et)),
                "d6": d6(Fraction(g["E_antes"], et))},
            "fraccion_valor_sobre_T3": g["fraccion_valor_sobre_T3"],
        }
        por_pkg_desp[pkg] = {
            "N": g["N"], "E": g["E_despues"], "E_T3": et,
            "E_valor": g["E_valor"], "E_tipo": g["E_tipo"],
            "E_solo_tipo": g["E_solo_tipo"], "E_mixta": g["E_mixta"],
            "fraccion_E_sobre_E_T3": {
                "exacta": exacta(Fraction(g["E_despues"], et)),
                "d6": d6(Fraction(g["E_despues"], et))},
            "fraccion_valor_sobre_T3": g["fraccion_valor_sobre_T3"],
        }
    auditoria_grafos = {
        "por_paquete": {
            pkg: {
                "ocurrencias_total": audit.get(pkg, {}).get(
                    "ocurrencias_total", 0),
                "ocurrencias_tipo": audit.get(pkg, {}).get(
                    "ocurrencias_tipo", 0),
                "ocurrencias_valor": audit.get(pkg, {}).get(
                    "ocurrencias_valor", 0),
                "ocurrencias_por_regla": audit.get(pkg, {}).get(
                    "ocurrencias_por_regla", {}),
                "externos_ocurrencias": audit.get(pkg, {}).get(
                    "externos_ocurrencias", 0),
                "sin_resolver_ocurrencias": audit.get(pkg, {}).get(
                    "sin_resolver_ocurrencias", 0),
                "auto_ocurrencias": audit.get(pkg, {}).get(
                    "auto_ocurrencias", 0),
            } for pkg in claves
        },
        "agregado": gv.get("auditoria_tipo", {}).get("agregado", {}),
    }
    grafos_out = {
        "antes": {"por_paquete": por_pkg_antes,
                  "por_repo": {
                      repo: {"N": por_repo_g[repo]["N"],
                             "E": por_repo_g[repo]["E_antes"],
                             "E_T3": por_repo_g[repo]["E_T3"],
                             "E_valor": por_repo_g[repo]["E_valor"],
                             "E_tipo": por_repo_g[repo]["E_tipo"],
                             "E_solo_tipo": por_repo_g[repo]["E_solo_tipo"],
                             "E_mixta": por_repo_g[repo]["E_mixta"],
                             "fraccion_E_sobre_E_T3": {
                                 "exacta": exacta(Fraction(
                                     por_repo_g[repo]["E_antes"],
                                     por_repo_g[repo]["E_T3"])),
                                 "d6": d6(Fraction(
                                     por_repo_g[repo]["E_antes"],
                                     por_repo_g[repo]["E_T3"]))},
                             "fraccion_valor_sobre_T3":
                                 por_repo_g[repo][
                                     "fraccion_valor_sobre_T3"]}
                      for repo in sorted(por_repo_g)},
                  "agregado": {
                      "N": agregado_g["N"], "E": agregado_g["E_antes"],
                      "E_T3": agregado_g["E_T3"],
                      "E_valor": agregado_g["E_valor"],
                      "E_tipo": agregado_g["E_tipo"],
                      "E_solo_tipo": agregado_g["E_solo_tipo"],
                      "E_mixta": agregado_g["E_mixta"],
                      "fraccion_E_sobre_E_T3": {
                          "exacta": exacta(Fraction(
                              agregado_g["E_antes"], agregado_g["E_T3"])),
                          "d6": d6(Fraction(
                              agregado_g["E_antes"], agregado_g["E_T3"]))},
                      "fraccion_valor_sobre_T3":
                          agregado_g["fraccion_valor_sobre_T3"]}},
        "despues": {"por_paquete": por_pkg_desp,
                    "por_repo": {
                        repo: {"N": por_repo_g[repo]["N"],
                               "E": por_repo_g[repo]["E_despues"],
                               "E_T3": por_repo_g[repo]["E_T3"],
                               "E_valor": por_repo_g[repo]["E_valor"],
                               "E_tipo": por_repo_g[repo]["E_tipo"],
                               "E_solo_tipo": por_repo_g[repo]["E_solo_tipo"],
                               "E_mixta": por_repo_g[repo]["E_mixta"],
                               "fraccion_E_sobre_E_T3": {
                                   "exacta": exacta(Fraction(
                                       por_repo_g[repo]["E_despues"],
                                       por_repo_g[repo]["E_T3"])),
                                   "d6": d6(Fraction(
                                       por_repo_g[repo]["E_despues"],
                                       por_repo_g[repo]["E_T3"]))},
                               "fraccion_valor_sobre_T3":
                                   por_repo_g[repo]["fraccion_valor_sobre_T3"]}
                        for repo in sorted(por_repo_g)},
                    "agregado": {
                        "N": agregado_g["N"], "E": agregado_g["E_despues"],
                        "E_T3": agregado_g["E_T3"],
                        "E_valor": agregado_g["E_valor"],
                        "E_tipo": agregado_g["E_tipo"],
                        "E_solo_tipo": agregado_g["E_solo_tipo"],
                        "E_mixta": agregado_g["E_mixta"],
                        "fraccion_E_sobre_E_T3": {
                            "exacta": exacta(Fraction(
                                agregado_g["E_despues"],
                                agregado_g["E_T3"])),
                            "d6": d6(Fraction(
                                agregado_g["E_despues"],
                                agregado_g["E_T3"]))},
                        "fraccion_valor_sobre_T3":
                            agregado_g["fraccion_valor_sobre_T3"]}},
        "auditoria_tipo": auditoria_grafos,
    }

    # ------ veredicto global
    e_solo_total = tot_e_solo
    perdidos = peril
    cond_inv = (e_solo_total == 0
                and res_despues["total"] == res_antes["total"]
                and p1_desp["veredicto"] == "SOBREVIVE"
                and p2_desp["veredicto"] == "SOBREVIVE")
    if e_solo_total == 0:
        global_v = ("T3_INVARIANTE" if cond_inv
                    else "T3_CAMBIA_LEYES_INTACTAS")
    elif (p1_desp["veredicto"] in ("FALSADA", "SIN_DATOS")
          or p2_desp["veredicto"] in ("FALSADA", "SIN_DATOS")):
        global_v = "T3_CAMBIA_CON_LEY_FALSADA"
    elif perdidos:
        global_v = "T3_CAMBIA_CON_PERDIDA_UNIDAD"
    elif (p1_desp["veredicto"] == "SOBREVIVE"
          and p2_desp["veredicto"] == "SOBREVIVE"
          and len(iguales) == 408 and len(ausentes) == 0
          and len(cambian) == 0 and len(nuevos) == 0
          and res_despues["total"] == 408
          and all(scc_antes[p]["L"] == scc_desp[p]["L"]
                  for p in claves)):
        global_v = "T3_ROBUSTO"
    else:
        global_v = "T3_CAMBIA_LEYES_INTACTAS"

    # ------ integridad final y validaciones
    val_integridad = {
        "hashes_t3_y_preregistro": hashes_t3,
        "sha256_extraer_t3_valor_py": sha_scripts["extraer_t3_valor.py"],
        "sha256_hipotesis_m1_15_py": sha_scripts["hipotesis_m1_15.py"],
        "sha256_marco_py": sha256_archivo(AQUI / "marco.py"),
        "sha256_geometria_py": sha256_archivo(AQUI / "geometria.py"),
        "clones": {k: info_clones[k] for k in sorted(info_clones)},
        "fallos": len(fallos_integridad),
        "detalle_fallos": fallos_integridad,
    }
    val_autotest = {
        "casos": at_cls["casos"], "fallos": at_cls["fallos"],
        "detalle_fallos": at_cls["detalle_fallos"],
    }
    val_nodos = {
        "paquetes": len(claves), "nodos": tot_nodos,
        "E_T3": tot_e_t3, "E_valor": tot_e_val,
        "E_tipo": tot_e_tipo, "E_solo_tipo": tot_e_solo,
        "E_mixta": tot_e_mixta,
        "identidades_algebraicas": "exactas por paquete y total",
        "fallos": len(fallos_nodos),
        "detalle_fallos": fallos_nodos,
    }
    val_repro = {
        "cortes": len(filas_antes["cortes"]),
        "discrepancias_campo_a_campo": len(fallos_repro),
        "claves_unicas": len(keys_sel) == len(set(keys_sel)),
        "lam_hist": res_antes["lam_hist"],
        "sin_cadena": res_antes["sin_cadena"]["conteo"],
        "lado": res_antes["lado"]["all"],
        "regimen": res_antes["regimen"],
        "relay": res_antes["relay"]["con_relay"],
        "P1_reproducido": p1_antes == resumen_t3["P1"],
        "P2_reproducido": p2_antes == resumen_t3["P2"],
        "P1_veredicto": p1_antes["veredicto"],
        "P2_veredicto": p2_antes["veredicto"],
        "fallos": len(fallos_repro),
        "detalle_fallos": fallos_repro[:60],
    }
    val_det_cust = {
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
        "autotests_clasificador": val_autotest,
        "nodos_y_contencion": val_nodos,
        "reproduccion_antes": val_repro,
        "determinismo_piping_custodia": val_det_cust,
    }
    # Si falla cualquier validacion: RC 1 y no se escribe nada.
    fallos_tot = (len(fallos_integridad) + at_cls["fallos"]
                  + len(fallos_nodos) + len(fallos_repro))
    if fallos_tot:
        for nombre, cont in (("integridad", fallos_integridad),
                             ("autotest", at_cls["detalle_fallos"]),
                             ("nodos", fallos_nodos),
                             ("reproduccion", fallos_repro)):
            for f in cont[:40]:
                print(f"ABORTA (1) {nombre}: {f}", file=sys.stderr)
        return 1

    sha_hip = sha_scripts["hipotesis_m1_15.py"]
    fuentes = {
        "grafos_t3.json": {
            "ruta": _rel(GRAFOS_T3),
            "sha256": hashes_t3["datos/grafos_t3.json"]},
        "cortes_t3.json": {
            "ruta": _rel(CORTES_T3),
            "sha256": hashes_t3["cortes_t3.json"]},
        "seleccion_t3.json": {
            "ruta": _rel(SELECCION_T3),
            "sha256": hashes_t3["datos/seleccion_t3.json"]},
        "resumen_t3.json": {
            "ruta": _rel(RESUMEN_T3),
            "sha256": hashes_t3["resumen_t3.json"]},
        "extraer_ts.py": {
            "ruta": _rel(T3 / "extraer_ts.py"),
            "sha256": hashes_t3["extraer_ts.py"]},
        "grafos_t3_valor.json": {
            "ruta": _rel(GRAFOS_VALOR),
            "sha256": sha256_archivo(GRAFOS_VALOR)},
        "extraer_t3_valor.py": {
            "ruta": _rel(EXTRAER),
            "sha256": sha_scripts["extraer_t3_valor.py"]},
    }
    campos_ind = {
        "nodos": 4486,
        "aristas_antes": 10039,
        "aristas_valor": tot_e_val,
        "aristas_solo_tipo": tot_e_solo,
        "aristas_mixtas": tot_e_mixta,
        "paquetes_perdidos_L": peril,
        "cortes_antes": 408,
        "cortes_valor": res_despues["total"],
        "comunes_iguales": len(iguales),
        "comunes_cambian": len(cambian),
        "ausentes": len(ausentes),
        "nuevos": len(nuevos),
        "P1_despues": p1_desp,
        "P2_despues": p2_desp,
    }
    salida = {
        "experimento": (
            "M1.15: re-extraccion de T3 sin aristas solo-tipo"),
        "definicion": (
            "Misma unidad T3 (30 paquetes, 4,486 nodos, PATRON_IMPORT y "
            "resolucion sellados) con clasificacion lexical tipo/valor de "
            "cada ocurrencia; grafo solo-valor = aristas con ocurrencia "
            "valor; compuerta Abs(2); P1/P2 con umbrales sellados"),
        "preregistro": {
            "ruta": _rel(PREREG),
            "sha256": sha_prereg,
        },
        "repos": {
            r: {"commit": info_clones[r]["commit"],
                "clon": info_clones[r]["clon"], "sucios": 0}
            for r in sorted(info_clones)},
        "fuentes": fuentes,
        "compuerta": Abs(2).etiqueta(),
        "sha256_script": sha_hip,
        "validaciones": validaciones,
        "grafos": grafos_out,
        "scc": scc_out,
        "cortes_antes": res_antes,
        "cortes_despues": res_despues,
        "destino_408": destino,
        "P1_despues": p1_desp,
        "P2_despues": p2_desp,
        "polaridad_antes_despues": polaridad,
        "vista_viva_secundaria": vista_viva,
        "campos_independientes": campos_ind,
        "veredicto_global": global_v,
        "veredictos": {
            "P1": p1_desp["veredicto"],
            "P2": p2_desp["veredicto"],
            "global": global_v,
        },
    }
    # checks finales de salida antes de escribir
    if _contar_floats(salida) != 0:
        print("ABORTA (1): float en salida", file=sys.stderr)
        return 1
    if _contar_absolutas(salida) != 0:
        print("ABORTA (1): ruta absoluta en salida", file=sys.stderr)
        return 1
    SALIDA.write_text(
        json.dumps(salida, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(f"veredicto global: {global_v}", flush=True)
    print(f"P1={p1_desp['veredicto']} P2={p2_desp['veredicto']} "
          f"E_valor={tot_e_val} E_solo={tot_e_solo} "
          f"E_mixta={tot_e_mixta} cortes={res_despues['total']}",
          flush=True)
    print(f"destino 408: iguales={len(iguales)} cambian={len(cambian)} "
          f"ausentes={len(ausentes)} nuevos={len(nuevos)}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
