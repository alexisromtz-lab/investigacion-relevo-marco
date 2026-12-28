#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Estadistica exacta vendorizada (int / Fraction, cero float).

Procedencia (corte sellado `~/investigacion-relevo-abanico` @ 43c2378):

  dist, p_bilateral, p_cola, ic_or, region_5, potencia  <- potencia_lado.py
                                                           sha256 d627e3c32acc5b07ced3b67ef262a041b7894138b72fcab20f382c2f7c1b5716
  d2, d4, _b                                            <- lado_estratos.py
                                                           sha256 42f7d692c931c524ec9b213badd61175113c086425df49be5cb76058fe0654ea

Copias literales salvo el nombre del modulo. `dist` usa `math.comb` (entero)
y `Fraction`; no hay ninguna llamada a `float` en el codigo.
"""
import math
from fractions import Fraction


def dist(a, b, c, d, theta):
    """P(X = x | margenes, theta) para la tabla [[x, r1-x], [c1-x, ...]]."""
    n, r1, c1 = a + b + c + d, a + b, a + c
    lo, hi = max(0, c1 + r1 - n), min(r1, c1)
    w = {}
    for x in range(lo, hi + 1):
        w[x] = (theta ** x) * math.comb(r1, x) * math.comb(n - r1, c1 - x)
    z = sum(w.values())
    return {x: v / z for x, v in w.items()}, lo, hi


def p_bilateral(a, b, c, d):
    pr, _, _ = dist(a, b, c, d, Fraction(1))
    p0 = pr[a]
    return sum(p for p in pr.values() if p <= p0)


def p_cola(a, b, c, d, theta, lado):
    pr, lo, hi = dist(a, b, c, d, theta)
    if lado == ">=":
        return sum(pr[x] for x in range(min(a, hi), hi + 1))
    return sum(pr[x] for x in range(lo, max(a, lo) + 1))


def ic_or(a, b, c, d, nivel=Fraction(1, 40)):
    """IC exacto por inversion: fronteras de las dos colas al nivel dado."""
    izq, der = Fraction(1, 10 ** 6), Fraction(10 ** 6)

    def frontera(cola):
        lo, hi = izq, der
        for _ in range(80):
            m = (lo + hi) / 2
            if p_cola(a, b, c, d, m, cola) > nivel:
                if cola == "<=":
                    lo = m
                else:
                    hi = m
            else:
                if cola == "<=":
                    hi = m
                else:
                    lo = m
        return (lo + hi) / 2

    return frontera(">="), frontera("<=")


def region_5(a, b, c, d):
    pr, lo, hi = dist(a, b, c, d, Fraction(1))
    return [x for x in range(lo, hi + 1) if p_bilateral(x, a + b - x,
                                                       a + c - x,
                                                       (c + d) - (a + c - x))
            <= Fraction(5, 100)]


def potencia(a, b, c, d, theta):
    reg = region_5(a, b, c, d)
    pr, _, _ = dist(a, b, c, d, theta)
    return sum(pr[x] for x in reg), len(reg), (min(reg), max(reg)) if reg else None


def d2(x):
    n, dd = x.numerator, x.denominator
    q, _ = divmod(abs(n) * 100, dd)
    s = f"{q // 100}.{q % 100:02d}"
    return s if n >= 0 else "-" + s


def d4(x):
    n, dd = x.numerator, x.denominator
    q, r = divmod(abs(n) * 10000, dd)
    s = f"{q // 10000}.{q % 10000:04d}"
    if q == 0:
        s = "<0.0001"
    return s if n >= 0 or q == 0 else "-" + s


def _b(x, inferior):
    if inferior and x <= Fraction(1, 10 ** 5):
        return "0"
    if not inferior and x >= Fraction(10 ** 5):
        return "inf"
    return d2(x)


def tabla(cs, lado_key, relay_key):
    """a = fwd con relevo, b = fwd sin, c = ret con, d = ret sin."""
    r1 = sum(1 for c in cs if c[lado_key] == "forward_only" and c[relay_key])
    n1 = sum(1 for c in cs if c[lado_key] == "forward_only")
    r2 = sum(1 for c in cs if c[lado_key] == "return_only" and c[relay_key])
    n2 = sum(1 for c in cs if c[lado_key] == "return_only")
    return r1, n1 - r1, r2, n2 - r2


def informe(a, b, c, e, thetas=(Fraction(5),)):
    """OR muestral, p bilateral exacta, IC95 exacto y potencia a cada theta."""
    if min(a + b, c + e) == 0:
        return None
    p = p_bilateral(a, b, c, e)
    lo, hi = ic_or(a, b, c, e)
    if b == 0 or c == 0:
        orstr = "inf" if a else "indef"
    else:
        orstr = d2(Fraction(a * e, b * c))
    pot = {str(t): d2(potencia(a, b, c, e, t)[0]) for t in thetas}
    return {"a": a, "b": b, "c": c, "d": e,
            "fwd": f"{a}/{a + b}", "ret": f"{c}/{c + e}",
            "or": orstr, "p": d4(p),
            "ic": [_b(lo, True), _b(hi, False)],
            "pot": pot}
