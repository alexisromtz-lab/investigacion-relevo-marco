#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Control de `lambda = 4` en P2 (corte M1.2, complemento de `LEMA` §5).

P2 dice "sin cadena 4-7 %, todo `lambda >= 4`". La pregunta que este control cierra es
otra: **donde aparece `lambda = 4`, y con que frecuencia relativa a los cortes que si
tienen cadena**. No mide nada nuevo del instrumento: reusa `cortes_de_paquete` con
`Abs(2)`, exactamente como `umbral.py`.

El contraste es una tabla 2x2 por familia:

                cadena    sin cadena
  lam = 4         a            b
  lam != 4        c            d

y el test exacto de una cola es hipergeometrico (`math.comb` + `Fraction`), no chi^2:
no hay aproximacion, no hay `float`. Se publican las dos colas:

  enriquecimiento  P(X >= b | margenes)   "lam = 4 se concentra en los cortes sin cadena"
  carencia         P(X <= b | margenes)   "lam = 4 se evita en los cortes sin cadena"

Salida: `control_lam4.json`. Sin red, sin float, sin reloj.
"""
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from marco import Abs, aristas_de, cargar_familia, cortes_de_paquete, familias, _rel  # noqa: E402


def d6(x):
    """Trunca a 6 decimales (sin redondear, sin float)."""
    q, _ = divmod(x.numerator * 10 ** 6, x.denominator)
    return f"{q // 10 ** 6}.{q % 10 ** 6:06d}"


def hiper(N, K, n):
    """Distribucion exacta de X = lam4 entre los n cortes sin cadena."""
    tot = math.comb(N, n)
    return {x: Fraction(math.comb(K, x) * math.comb(N - K, n - x), tot)
            for x in range(0, min(K, n) + 1)}


def exacta(x):
    return f"{x.numerator}/{x.denominator}"


def colas(N, K, n, b):
    dist = hiper(N, K, n)
    ge = sum((v for x, v in dist.items() if x >= b), Fraction(0))
    le = sum((v for x, v in dist.items() if x <= b), Fraction(0))
    return ge, le


def medir():
    salida = {"experimento": "control de lambda = 4: enriquecimiento y carencia",
              "definicion": ("corte sin cadena = la condensacion de L - e no es una "
                             "cadena (mas de una fuente libre en algun paso). "
                             "lam = numero de SCC de L - e, estructural: no depende "
                             "de la compuerta."),
              "compuerta": Abs(2).etiqueta(),
              "fuentes": {fam: {k: (_rel(v) if isinstance(v, Path) else v)
                                for k, v in f.items()}
                          for fam, f in familias().items()},
              "familias": {}}
    acum = {"con": 0, "con4": 0, "sin": 0, "sin4": 0}
    for fam in familias():
        bruto, _, _ = cargar_familia(fam)
        con = con4 = sin = sin4 = 0
        lam = {}
        for pkg, p in sorted(bruto["paquetes"].items()):
            filas, _, _ = cortes_de_paquete(p["nodos"], aristas_de(p), Abs(2))
            for x in filas:
                k = x["lam"]
                casilla = lam.setdefault(k, {"con_cadena": 0, "sin_cadena": 0})
                if x["cadena"]:
                    con += 1
                    con4 += int(k == 4)
                    casilla["con_cadena"] += 1
                else:
                    sin += 1
                    sin4 += int(k == 4)
                    casilla["sin_cadena"] += 1
        N, K, n, b = con + sin, con4 + sin4, sin, sin4
        ge, le = colas(N, K, n, b)
        salida["familias"][fam] = {
            "cortes": N, "con_cadena": con, "sin_cadena": sin,
            "lam4_con_cadena": con4, "lam4_sin_cadena": sin4,
            "tasa_lam4_con_cadena": d6(Fraction(con4, con)) if con else None,
            "tasa_lam4_sin_cadena": d6(Fraction(sin4, sin)) if sin else None,
            "p_enriquecimiento": d6(ge), "p_carencia": d6(le),
            "p_enriquecimiento_exacta": exacta(ge), "p_carencia_exacta": exacta(le),
            "esperado_sin_cadena": d6(Fraction(K * n, N)),
            "tabla_lam": {str(k): lam[k] for k in sorted(lam)},
        }
        for k in ("con", "con4", "sin", "sin4"):
            acum[k] += {"con": con, "con4": con4, "sin": sin, "sin4": sin4}[k]
        print(f"{fam:10s} con_cadena {con4:3d}/{con:5d}  sin_cadena {sin4:2d}/{sin:3d}"
              f"  P(>= {b}) = {d6(ge)}  P(<= {b}) = {d6(le)}", flush=True)

    N, K, n = acum["con"] + acum["sin"], acum["con4"] + acum["sin4"], acum["sin"]
    ge, le = colas(N, K, n, acum["sin4"])
    salida["agregado"] = {
        "cortes": N, "con_cadena": acum["con"], "sin_cadena": acum["sin"],
        "lam4_con_cadena": acum["con4"], "lam4_sin_cadena": acum["sin4"],
        "tasa_lam4_con_cadena": d6(Fraction(acum["con4"], acum["con"])),
        "tasa_lam4_sin_cadena": d6(Fraction(acum["sin4"], acum["sin"])),
        "p_enriquecimiento": d6(ge), "p_carencia": d6(le),
        "p_enriquecimiento_exacta": exacta(ge), "p_carencia_exacta": exacta(le),
        "esperado_sin_cadena": d6(Fraction(K * n, N)),
    }
    print(f"{'agregado':10s} con_cadena {acum['con4']:3d}/{acum['con']:5d}"
          f"  sin_cadena {acum['sin4']:2d}/{acum['sin']:3d}"
          f"  P(>= {acum['sin4']}) = {d6(ge)}", flush=True)

    (AQUI / "control_lam4.json").write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print("\n-> control_lam4.json")
    return 0


if __name__ == "__main__":
    sys.exit(medir())
