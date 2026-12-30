#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""CLI de fragilidad del corte M1 (contrato en `CONTRATO_CLI.md`).

Emite unicamente las dos leyes empiricas P1 y P2 con su valor observado y su
denominador, y ejecuta siempre la guarda *fail-closed* del lema del puente:

  Para cada puente e = (u, v) del grafo intra-paquete L, sobre Cond(L - e):
    - exactamente una fuente, y es el bloque [v];
    - exactamente un sumidero, y es el bloque [u].

Si la guarda falla en un solo corte, el CLI no emite P1/P2 para ese paquete:
informa del paquete, el arco y los recuentos observados y devuelve RC 1 sin
escribir el artefacto.

Queda fuera del CLI: T2, `relay`, P3 y P5. La unica senal de P2 es la tasa de
cortes sin cadena; `lambda >= 4` se reporta como minimo observado y como
teorema, nunca como senal.

Aceptacion: sobre los 6,775 cortes sellados (T3 408 + wheels_29 5,780 +
pypi_90 587) reproduce los recuentos P1/P2 de `UMBRAL_RELATIVO.md` §5 y §9
(fijados abajo en `ESPERADO`) y la guarda da 0 fallos en los 408 cortes de T3.

Solo int/Fraction; cero float, cero red, cero reloj, cero rutas absolutas.
Salida determinista byte a byte: `cli_fragilidad.json`.
"""
import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from exacto import d2  # noqa: E402
from geometria import alcanza, condensacion, scc_ids  # noqa: E402
from marco import (Abs, _rel, aristas_de, cargar_familia, familias,  # noqa: E402
                   preparar)

CONTRATO = AQUI / "CONTRATO_CLI.md"
SALIDA = AQUI / "cli_fragilidad.json"
COMPUERTA = Abs(2)

# Hashes del instrumento congelado (los mismos de M2 OOS).
HASH_MARCO = "053188c5a1de3883cc855a1dbd6bae2af0fb76c3bcaa617c77bd0b537b45e6d1"
HASH_GEOMETRIA = "b905415e3e719e4d11cf61a315c6969a153035a4730a6007638e8cc5b69636ef"
HASH_EXACTO = "68a38bff923f7b81932f58d27010284389db79a2aa04e33b41dfcd4ea0f00f8d"

P1_BANDA = (Fraction(4, 5), Fraction(9, 10))
P1_COLA_MIN = 20
P2_BANDA = (Fraction(4, 100), Fraction(7, 100))
P2_LAM_MIN = 4

FAMILIAS = ("T3", "wheels_29", "pypi_90")
ESPERADO = {
    "T3": {"cortes": 408, "lam2": 330, "lam_max": 29,
           "sin_cadena": 23, "lam_min_sin_cadena": 5},
    "wheels_29": {"cortes": 5780, "lam2": 5074, "lam_max": 2051,
                  "sin_cadena": 300, "lam_min_sin_cadena": 4},
    "pypi_90": {"cortes": 587, "lam2": 487, "lam_max": 24,
                "sin_cadena": 32, "lam_min_sin_cadena": 4},
    "total": {"cortes": 6775, "lam2": 5891, "lam_max": 2051,
              "sin_cadena": 355, "lam_min_sin_cadena": 4},
}
ESPERADO_GUARDA_T3 = 408
ESPERADO_GUARDA_TOTAL = 6775


def sha256_archivo(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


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


# ---------------------------------------------------------------- corte + guarda
def _corte(g, aL, x, y, k):
    """Un corte e=(x,y) del grafo intra-L: lam, cadena y guarda del lema."""
    comp2, n2 = scc_ids(g["ln"], aL, salto=k)
    salida, grado = condensacion(g["ln"], aL, comp2, n2, k)
    fuentes = [c for c in range(n2) if grado[c] == 0]
    sumideros = [c for c in range(n2) if not salida[c]]
    bloque_v = comp2[y]
    bloque_u = comp2[x]
    ok = (fuentes == [bloque_v] and sumideros == [bloque_u])

    grados = list(grado)
    libre = [c for c in range(n2) if grados[c] == 0]
    orden, cadena = [], True
    while libre:
        if len(libre) > 1:
            cadena = False
        c = libre.pop()
        orden.append(c)
        for d in salida[c]:
            grados[d] -= 1
            if grados[d] == 0:
                libre.append(d)
    cadena = cadena and len(orden) == n2
    return {
        "lam": n2,
        "cadena": cadena,
        "guarda_ok": ok,
        "fuentes_obs": len(fuentes),
        "sumideros_obs": len(sumideros),
        "fuentes_bloques": fuentes,
        "sumideros_bloques": sumideros,
        "bloque_u": bloque_u,
        "bloque_v": bloque_v,
    }


# ---------------------------------------------------------------- leyes P1/P2
def _stats(cortes, lam_hist, sin_hist, paquetes, guard_comprobados):
    lam2 = lam_hist.get(2, 0)
    lam_max = max(lam_hist) if lam_hist else None
    sin_total = sum(sin_hist.values())
    lam_min_sin = min(sin_hist) if sin_hist else None
    return {
        "paquetes": paquetes,
        "cortes": cortes,
        "lam_hist": {str(k): v for k, v in sorted(lam_hist.items())},
        "lam2": lam2,
        "lam_max": lam_max,
        "sin_cadena": sin_total,
        "sin_cadena_lam_hist": {str(k): v for k, v in sorted(sin_hist.items())},
        "lam_min_sin_cadena": lam_min_sin,
        "guarda_comprobados": guard_comprobados,
    }


def _leyes(stats):
    n = stats["cortes"]
    lam2 = stats["lam2"]
    sin = stats["sin_cadena"]
    lmax = stats["lam_max"]
    lmin_sin = stats["lam_min_sin_cadena"]
    s2 = Fraction(lam2, n) if n else Fraction(0, 1)
    snc = Fraction(sin, n) if n else Fraction(0, 1)
    en_banda_p1 = P1_BANDA[0] <= s2 <= P1_BANDA[1]
    cola = lmax is not None and lmax > P1_COLA_MIN
    en_banda_p2 = P2_BANDA[0] <= snc <= P2_BANDA[1]
    todos_ge4 = all(k >= P2_LAM_MIN for k in
                    (int(x) for x in stats["sin_cadena_lam_hist"]))
    p1 = {
        "metrica": "lambda = 2",
        "cortes": n,
        "lambda2": lam2,
        "tasa": f"{lam2}/{n}",
        "share": exacta(s2),
        "pct_d2": d2(s2 * 100),
        "banda": [exacta(P1_BANDA[0]), exacta(P1_BANDA[1])],
        "banda_pct": ["80.00", "90.00"],
        "en_banda": en_banda_p1,
        "lambda_max": lmax,
        "cola_min": P1_COLA_MIN,
        "cola_pesada": cola,
        "veredicto": "CUMPLE" if (en_banda_p1 and cola) else "NO_CUMPLE",
    }
    p2 = {
        "metrica": "tasa de cortes sin cadena",
        "cortes": n,
        "sin_cadena": sin,
        "tasa": f"{sin}/{n}",
        "share": exacta(snc),
        "pct_d2": d2(snc * 100),
        "banda": [exacta(P2_BANDA[0]), exacta(P2_BANDA[1])],
        "banda_pct": ["4.00", "7.00"],
        "en_banda": en_banda_p2,
        "lam_min_sin_cadena": lmin_sin,
        "lam_min_sin_cadena_hist": stats["sin_cadena_lam_hist"],
        "lam_ge_4_es_teorema": True,
        "todos_lam_ge_4": todos_ge4,
        "senal_reportada": "tasa_sin_cadena",
        "nota": ("La unica senal de P2 es la tasa de cortes sin cadena; "
                 "es la misma en Python y en TypeScript. lambda >= 4 es "
                 "teorema y no se reporta como senal."),
        "veredicto": "CUMPLE" if en_banda_p2 else "NO_CUMPLE",
    }
    return p1, p2


# ---------------------------------------------------------------- medicion
def medir_familia(fam):
    datos, _, f = cargar_familia(fam)
    por_paquete = []
    agg_lam = Counter()
    agg_sin = Counter()
    total_cortes = 0
    guard_comprobados = 0
    fallos_guarda = []
    for pkg, p in sorted(datos["paquetes"].items()):
        nodos = p["nodos"]
        aristas = aristas_de(p)
        g, aL = preparar(nodos, aristas)
        n_paq = 0
        lam_paq = Counter()
        sin_paq = Counter()
        g_paq = 0
        fallos_paq = []
        for x in sorted(g["ln"]):
            for y, k in sorted(aL.get(x, ())):
                if alcanza(aL, x, y, k):
                    continue
                r = _corte(g, aL, x, y, k)
                g_paq += 1
                if not r["guarda_ok"]:
                    fallos_paq.append({
                        "paquete": pkg,
                        "u": nodos[x],
                        "v": nodos[y],
                        "fuentes_observadas": r["fuentes_obs"],
                        "sumideros_observados": r["sumideros_obs"],
                        "bloques_fuente_observados": r["fuentes_bloques"],
                        "bloques_sumidero_observados": r["sumideros_bloques"],
                        "bloque_v_esperado": r["bloque_v"],
                        "bloque_u_esperado": r["bloque_u"],
                    })
                    continue
                n_paq += 1
                lam_paq[r["lam"]] += 1
                if not r["cadena"]:
                    sin_paq[r["lam"]] += 1
        guard_comprobados += g_paq
        if fallos_paq:
            # No se emite P1/P2 para este paquete: se descartan sus metricas.
            fallos_guarda.extend(fallos_paq)
            continue
        st = _stats(n_paq, lam_paq, sin_paq, 1, g_paq)
        p1, p2 = _leyes(st)
        por_paquete.append({
            "pkg": pkg,
            "L": len(g["ln"]),
            "cortes": n_paq,
            "lam_hist": st["lam_hist"],
            "lambda2": st["lam2"],
            "lam_max": st["lam_max"],
            "sin_cadena": st["sin_cadena"],
            "sin_cadena_lam_hist": st["sin_cadena_lam_hist"],
            "lam_min_sin_cadena": st["lam_min_sin_cadena"],
            "guarda_comprobados": g_paq,
            "guarda_fallos": 0,
            "P1": p1,
            "P2": p2,
        })
        total_cortes += n_paq
        agg_lam.update(lam_paq)
        agg_sin.update(sin_paq)
    st_fam = _stats(total_cortes, agg_lam, agg_sin, len(por_paquete),
                    guard_comprobados)
    p1_f, p2_f = _leyes(st_fam)
    return {
        "familia": fam,
        "fuentes": {
            "grafos": _rel(f["grafos"]),
            "grafos_sha256": sha256_archivo(f["grafos"]),
            "cortes": _rel(f["cortes"]),
            "cortes_sha256": sha256_archivo(f["cortes"]),
            "commit_corte": f["commit_corte"],
        },
        "por_paquete": por_paquete,
        "stats": st_fam,
        "P1": p1_f,
        "P2": p2_f,
        "guard_comprobados": guard_comprobados,
        "guard_fallos": len(fallos_guarda),
        "detalle_fallos_guarda": fallos_guarda,
    }


def _stats_global(fams):
    agg_lam = Counter()
    agg_sin = Counter()
    total_cortes = 0
    paquetes = 0
    guard_comprobados = 0
    for fam in FAMILIAS:
        r = fams[fam]
        st = r["stats"]
        total_cortes += st["cortes"]
        paquetes += st["paquetes"]
        guard_comprobados += r["guard_comprobados"]
        for k, v in st["lam_hist"].items():
            agg_lam[int(k)] += v
        for k, v in st["sin_cadena_lam_hist"].items():
            agg_sin[int(k)] += v
    return _stats(total_cortes, agg_lam, agg_sin, paquetes, guard_comprobados)


# ---------------------------------------------------------------- validaciones
def _validar_esperado(fams, glob):
    fallos = []
    observado = {}
    for fam in FAMILIAS:
        st = fams[fam]["stats"]
        observado[fam] = {
            "cortes": st["cortes"], "lam2": st["lam2"],
            "lam_max": st["lam_max"], "sin_cadena": st["sin_cadena"],
            "lam_min_sin_cadena": st["lam_min_sin_cadena"],
        }
    observado["total"] = {
        "cortes": glob["cortes"], "lam2": glob["lam2"],
        "lam_max": glob["lam_max"], "sin_cadena": glob["sin_cadena"],
        "lam_min_sin_cadena": glob["lam_min_sin_cadena"],
    }
    for nombre, esp in ESPERADO.items():
        obs = observado[nombre]
        for campo, val in esp.items():
            if obs[campo] != val:
                fallos.append(
                    f"aceptacion {nombre}.{campo}: observado={obs[campo]} "
                    f"esperado={val}")
    g_t3 = fams["T3"]["guard_comprobados"] - fams["T3"]["guard_fallos"]
    if g_t3 != ESPERADO_GUARDA_T3:
        fallos.append("aceptacion guarda T3: comprobados=%d esperado=%d"
                      % (g_t3, ESPERADO_GUARDA_T3))
    g_tot = sum(fams[f]["guard_comprobados"] - fams[f]["guard_fallos"]
                for f in FAMILIAS)
    if g_tot != ESPERADO_GUARDA_TOTAL:
        fallos.append("aceptacion guarda total: comprobados=%d esperado=%d"
                      % (g_tot, ESPERADO_GUARDA_TOTAL))
    return observado, fallos


def _validar_teorema(fams, glob):
    fallos = []
    objetos = [(f, fams[f]["stats"]) for f in FAMILIAS] + [("total", glob)]
    for nombre, st in objetos:
        for k in st["sin_cadena_lam_hist"]:
            if int(k) < P2_LAM_MIN:
                fallos.append(f"teorema P2 {nombre}: hay corte sin cadena "
                              f"con lambda={k} (< {P2_LAM_MIN})")
    return fallos


def _validar_integridad(sha_script):
    fallos = []
    for nombre, ruta, esperado in (
            ("marco.py", AQUI / "marco.py", HASH_MARCO),
            ("geometria.py", AQUI / "geometria.py", HASH_GEOMETRIA),
            ("exacto.py", AQUI / "exacto.py", HASH_EXACTO)):
        real = sha256_archivo(ruta) if ruta.is_file() else None
        if real != esperado:
            fallos.append(f"integridad {nombre}: sha256={real} "
                          f"esperado={esperado}")
    return {
        "marco_py": sha256_archivo(AQUI / "marco.py"),
        "geometria_py": sha256_archivo(AQUI / "geometria.py"),
        "exacto_py": sha256_archivo(AQUI / "exacto.py"),
        "contrato": {"ruta": _rel(CONTRATO),
                     "sha256": sha256_archivo(CONTRATO)},
        "script": {"ruta": _rel(Path(__file__).resolve()),
                   "sha256": sha_script},
        "fallos": len(fallos),
        "detalle_fallos": fallos,
    }


def _imprimir_fallos_guarda(fallos):
    for x in fallos[:80]:
        print("ABORTA (1) guarda: paquete=%s arco=(%s,%s) "
              "fuentes_observadas=%d sumideros_observados=%d "
              "bloques_fuente=%s bloque_v=%d bloques_sumidero=%s bloque_u=%d"
              % (x["paquete"], x["u"], x["v"],
                 x["fuentes_observadas"], x["sumideros_observados"],
                 x["bloques_fuente_observados"], x["bloque_v_esperado"],
                 x["bloques_sumidero_observados"], x["bloque_u_esperado"]),
              file=sys.stderr)


# ---------------------------------------------------------------- self-test
def _self_test():
    fallos = []
    if exacta(Fraction(2, 4)) != "1/2":
        fallos.append("exacta")
    if d2(Fraction(1, 3)) != "0.33" or d2(Fraction(1, 3) * 100) != "33.33":
        fallos.append("d2")
    st = _stats(20, Counter({2: 16, 3: 2, 4: 2}), Counter({5: 1}), 1, 20)
    p1, p2 = _leyes(st)
    if not (p1["en_banda"] and not p1["cola_pesada"] and
            p1["veredicto"] == "NO_CUMPLE"):
        fallos.append("P1 sintetico")
    if not (p2["en_banda"] and p2["veredicto"] == "CUMPLE" and
            p2["lam_min_sin_cadena"] == 5 and p2["todos_lam_ge_4"]):
        fallos.append("P2 sintetico")

    # Grafo de 2 nodos: a <-> b. Cortar a->b deja b->a; fuente [b], sumidero [a].
    nodos = ["a", "b"]
    g, aL = preparar(nodos, [("a", "b"), ("b", "a")])
    x = g["idx"]["a"]
    y = g["idx"]["b"]
    k = next(kk for yy, kk in aL[x] if yy == y)
    r = _corte(g, aL, x, y, k)
    if not (r["guarda_ok"] and r["lam"] == 2 and r["cadena"]):
        fallos.append("guarda sintetica 2-ciclo")
    # Misma eliminacion de arco pero con expectativa de bloque equivocada:
    # la guarda debe detectar fuente/sumidero que no son [v]/[u].
    r_mal = _corte(g, aL, x, x, k)
    if r_mal["guarda_ok"]:
        fallos.append("guarda sintetica no detecta bloque equivocado")

    # T3 (408 cortes) como self-test rapido de aceptacion y guarda.
    r3 = medir_familia("T3")
    if r3["guard_fallos"]:
        _imprimir_fallos_guarda(r3["detalle_fallos_guarda"])
        fallos.append("guarda T3 fallos=%d" % r3["guard_fallos"])
    obs = {
        "cortes": r3["stats"]["cortes"], "lam2": r3["stats"]["lam2"],
        "lam_max": r3["stats"]["lam_max"],
        "sin_cadena": r3["stats"]["sin_cadena"],
        "lam_min_sin_cadena": r3["stats"]["lam_min_sin_cadena"],
    }
    if obs != ESPERADO["T3"]:
        fallos.append(f"aceptacion T3 observado={obs} "
                      f"esperado={ESPERADO['T3']}")
    if r3["guard_comprobados"] != ESPERADO_GUARDA_T3:
        fallos.append("guarda T3 comprobados=%d esperado=%d"
                      % (r3["guard_comprobados"], ESPERADO_GUARDA_T3))
    if _contar_floats(r3) != 0:
        fallos.append("float en self-test")
    if _contar_absolutas(r3) != 0:
        fallos.append("ruta absoluta en self-test")
    if fallos:
        for f in fallos:
            print("SELF-TEST FALLA:", f, file=sys.stderr)
        return 1
    print("self-test OK: d2/exacta, guarda sintetica, T3 %d cortes, "
          "guarda %d/%d, P1=%s P2=%s"
          % (obs["cortes"], r3["guard_comprobados"], ESPERADO_GUARDA_T3,
             r3["P1"]["veredicto"], r3["P2"]["veredicto"]))
    return 0


# ---------------------------------------------------------------- main
def main():
    if "--self-test" in sys.argv:
        return _self_test()

    sha_script = sha256_bytes(Path(__file__).read_bytes())
    val_int = _validar_integridad(sha_script)
    if val_int["detalle_fallos"]:
        for f in val_int["detalle_fallos"]:
            print("ABORTA (1) integridad:", f, file=sys.stderr)
        return 1

    fams = {}
    for fam in FAMILIAS:
        fams[fam] = medir_familia(fam)
        fallos = fams[fam]["detalle_fallos_guarda"]
        if fallos:
            _imprimir_fallos_guarda(fallos)
            return 1
        print("%s: paquetes=%d cortes=%d lam2=%d lam_max=%s "
              "sin_cadena=%d guarda=%d/%d"
              % (fam, fams[fam]["stats"]["paquetes"],
                 fams[fam]["stats"]["cortes"], fams[fam]["stats"]["lam2"],
                 fams[fam]["stats"]["lam_max"],
                 fams[fam]["stats"]["sin_cadena"],
                 fams[fam]["guard_comprobados"], fams[fam]["guard_comprobados"]),
              flush=True)

    glob = _stats_global(fams)
    p1_total, p2_total = _leyes(glob)
    observado, fallos_acc = _validar_esperado(fams, glob)
    fallos_teo = _validar_teorema(fams, glob)
    if fallos_acc or fallos_teo:
        for f in fallos_acc + fallos_teo:
            print("ABORTA (1):", f, file=sys.stderr)
        return 1

    # Validacion de la guarda (0 fallos ya garantizado) y del teorema P2.
    guard_por_fam = {
        fam: {"comprobados": fams[fam]["guard_comprobados"],
              "fallos": fams[fam]["guard_fallos"]}
        for fam in FAMILIAS
    }
    guard_total = sum(v["comprobados"] for v in guard_por_fam.values())
    guard_top = sum(v["fallos"] for v in guard_por_fam.values())
    g3 = guard_por_fam["T3"]

    validaciones = {
        "integridad": val_int,
        "guarda_lema": {
            "por_familia": guard_por_fam,
            "t3_408": g3,
            "total": {"comprobados": guard_total, "fallos": guard_top},
            "fallos": guard_top,
            "detalle_fallos": [],
        },
        "p2_estructural": {
            "todos_lam_ge_4": not fallos_teo,
            "por_familia": {
                fam: {"lam_min_sin_cadena":
                      fams[fam]["stats"]["lam_min_sin_cadena"],
                      "todos_lam_ge4":
                      fams[fam]["P2"]["todos_lam_ge_4"]}
                for fam in FAMILIAS},
            "total": {"lam_min_sin_cadena": glob["lam_min_sin_cadena"],
                      "todos_lam_ge4": p2_total["todos_lam_ge_4"]},
            "fallos": len(fallos_teo),
            "detalle_fallos": fallos_teo,
        },
        "aceptacion": {
            "fuente": "UMBRAL_RELATIVO.md §5 y §9 (contrato M1)",
            "esperado": ESPERADO,
            "observado": observado,
            "guarda_t3_408": {"comprobados": g3["comprobados"],
                              "fallos": g3["fallos"]},
            "guarda_total_6775": {"comprobados": guard_total,
                                  "fallos": guard_top},
            "fallos": len(fallos_acc),
            "detalle_fallos": fallos_acc,
        },
        "determinismo": {
            "float_en_salida": 0,
            "rutas_absolutas_en_salida": 0,
            "orden_determinista": True,
            "nota": ("dos ejecuciones consecutivas con "
                     "PYTHONDONTWRITEBYTECODE=1 python3.14 -B deben dar "
                     "artefactos identicos byte a byte; se verifica con cmp"),
            "fallos": 0,
        },
    }

    salida = {
        "herramienta": "cli_fragilidad",
        "contrato": {"ruta": _rel(CONTRATO),
                     "sha256": sha256_archivo(CONTRATO)},
        "experimento": ("CLI de fragilidad: P1 y P2 con guarda fail-closed "
                        "del lema del puente en 6,775 cortes sellados"),
        "definicion": (
            "Tres familias selladas (T3, wheels_29, pypi_90) con el "
            "instrumento congelado (marco.py + geometria.py, Abs(2)); P1 = "
            "lambda=2 en 80-90 % con lambda_max > 20; P2 = tasa de cortes "
            "sin cadena en 4-7 %; lambda >= 4 es teorema y se reporta solo "
            "el minimo observado"),
        "compuerta": COMPUERTA.etiqueta(),
        "fuera_del_cli": ["T2", "relay", "P3", "P5"],
        "sha256_script": sha_script,
        "validaciones": validaciones,
        "familias": {
            fam: {
                "fuentes": fams[fam]["fuentes"],
                "stats": fams[fam]["stats"],
                "P1": fams[fam]["P1"],
                "P2": fams[fam]["P2"],
                "guard_comprobados": fams[fam]["guard_comprobados"],
                "guard_fallos": fams[fam]["guard_fallos"],
                "por_paquete": fams[fam]["por_paquete"],
            }
            for fam in FAMILIAS
        },
        "total": {
            "stats": glob,
            "P1": p1_total,
            "P2": p2_total,
        },
    }

    if _contar_floats(salida) != 0:
        print("ABORTA (1): float en salida", file=sys.stderr)
        return 1
    if _contar_absolutas(salida) != 0:
        print("ABORTA (1): ruta absoluta en salida", file=sys.stderr)
        return 1
    texto = json.dumps(salida, ensure_ascii=False, sort_keys=True,
                       indent=1) + "\n"
    SALIDA.write_text(texto, encoding="utf-8")
    print("total: cortes=%d P1=%s (%s, lambda_max=%s) P2=%s (%s, "
          "lam_min_sin_cadena=%s) guarda=%d/%d"
          % (glob["cortes"], p1_total["veredicto"], p1_total["tasa"],
             p1_total["lambda_max"], p2_total["veredicto"],
             p2_total["tasa"], p2_total["lam_min_sin_cadena"],
             guard_total, guard_total))
    print("-> cli_fragilidad.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
