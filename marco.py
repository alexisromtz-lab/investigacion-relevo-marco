#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Medida por corte con compuerta parametrizable (corte M1, invariantes de marco).

Reutiliza `geometria.py` (vendorizado sin cambios desde `~/investigacion-relevo-t3`
@ bf1f580, que a su vez lo vendoriza de `~/investigacion-relevo-abanico` @ 43c2378)
y sustituye el unico ingrediente no estructural de la medida: la compuerta de
tamano que decide si un bloque de `L-e` (o una SCC externa) "cuenta".

  sellada    |C| >= 2                      -> `Abs(2)`
  absoluta   |C| >= k   (k entero)         -> `Abs(k)`
  relativa   |C| >= ceil(tau * |L|)        -> `Rel(tau)`

`desglose(..., gate)` es literalmente `medir_t3.desglose` con `tam >= 2`
reemplazado por `gate(tam, |L|)` en las cuatro apariciones (bloques candidatos a
M, competidor externo, C2/relevo, bloques gordos). Con `Abs(2)` debe reproducir
`cortes_t3.json` campo a campo; `umbral.py --calibrar` lo exige.

Sin red, sin float, sin reloj dentro de la medida: todo int/Fraction.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from geometria import armar, adjL, scc_ids, condensacion  # noqa: E402

RAIZ = AQUI.parent
T3 = RAIZ / "investigacion-relevo-t3"
SELLADO = RAIZ / "lanzamiento-corpus" / "publicacion" / "salida-6"


def _rel(p):
    """Ruta relativa a ~ sin nombrar el hogar (los artefactos no llevan rutas absolutas)."""
    return str(Path(p).relative_to(RAIZ))


# ---------------------------------------------------------------- compuertas
class Abs:
    """|C| >= k. Homogenea solo para k = 1."""

    def __init__(self, k):
        self.k = int(k)

    def __call__(self, tam, lado_L):
        return tam >= self.k

    def etiqueta(self):
        return f"|C|>={self.k}"

    def json(self):
        return {"tipo": "absoluta", "k": self.k, "etiqueta": self.etiqueta(),
                "homogenea": self.k == 1}


class Rel:
    """|C| >= ceil(tau*|L|). Homogenea de grado 0: doblar todo duplica |C| y |L|."""

    def __init__(self, tau):
        self.tau = Fraction(tau)

    def umbral(self, lado_L):
        num = self.tau.numerator * lado_L
        den = self.tau.denominator
        return -((-num) // den)          # ceil exacto, sin float

    def __call__(self, tam, lado_L):
        return tam >= self.umbral(lado_L)

    def etiqueta(self):
        return f"|C|>={self.tau}|L|"

    def json(self):
        return {"tipo": "relativa", "tau": str(self.tau),
                "etiqueta": self.etiqueta(), "homogenea": True}


# ---------------------------------------------------------------- grafos
def aristas_de(p):
    return sorted({(a, b) for clase in p["clases"].values()
                   for a, b in clase if a != b})


def preparar(nodos, aristas):
    g = armar(nodos, aristas)
    return g, adjL(g)


def doblado(nodos, aristas, cuales):
    """T2: satelites mutuos v <-> v~tw para todo v de `cuales`."""
    sat = {x: f"{nodos[x]}~tw" for x in cuales}
    n2 = nodos + [sat[x] for x in cuales]
    a2 = aristas + [(nodos[x], sat[x]) for x in cuales] \
        + [(sat[x], nodos[x]) for x in cuales]
    return n2, a2


def _alcanza(adj, raices, salto):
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


# ---------------------------------------------------------------- medida
def desglose(g, aL, nodos, u, v, gate):
    """SCC de L-e, superviviente, lado y relevo bajo la compuerta `gate`.

    Copia de `medir_t3.desglose` (convencion sellada) con la compuerta
    parametrizada. Devuelve los campos que usan los dos cortes hermanos.
    """
    lado_L = len(g["ln"])
    iu, iv = g["idx"][u], g["idx"][v]
    k_e = next(k for y, k in g["adj"][iu] if y == iv)
    ln = g["ln"]
    comp2, n2 = scc_ids(ln, aL, salto=k_e)
    tam2 = [0] * n2
    mmin = {}
    for x in ln:
        c = comp2[x]
        tam2[c] += 1
        if c not in mmin or nodos[x] < mmin[c]:
            mmin[c] = nodos[x]

    # el competidor externo se elige entre TODAS las SCC fuera de L que pasan la
    # compuerta (con Abs(2) coincide con `armar`->max_out; con Abs(1) o Rel
    # entran las unitarias, que es justo lo que la compuerta absoluta excluye)
    externas = [c for c in range(len(g["tam"]))
                if c != g["L"] and gate(g["tam"][c], lado_L)]
    mo = (min(externas, key=lambda c: (-g["tam"][c], g["nombre"][c]))
          if externas else None)

    bloques = [(tam2[c], mmin[c], c) for c in range(n2) if gate(tam2[c], lado_L)]
    cands = list(bloques)
    if mo is not None:
        cands.append((g["tam"][mo], g["nombre"][mo], None))
    if cands:
        M_sz, _, M_c = min(cands, key=lambda t: (-t[0], t[1]))
    else:
        M_sz, M_c = 0, None
    en_L = M_c is not None
    if M_c is None:
        perdido = set(ln)
        Mn_saved = ({nodos[x] for x in ln if g["comp"][x] == mo}
                    if (M_sz > 0 and mo is not None) else set())
    else:
        perdido = {x for x in ln if comp2[x] != M_c}
        Mn_saved = {nodos[x] for x in ln if comp2[x] == M_c}
    tam_perdidos = [tam2[comp2[x]] for x in perdido]
    max_perdido = max(tam_perdidos, default=0)
    C2 = max([t for t in tam_perdidos if gate(t, lado_L)], default=0)

    salida, grado = condensacion(ln, aL, comp2, n2, k_e)
    fuentes = sum(1 for c in range(n2) if grado[c] == 0)
    sumideros = sum(1 for c in range(n2) if not salida[c])
    libre = [c for c in range(n2) if grado[c] == 0]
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
    cadena = cadena and len(orden) == n2
    gordos = [c for c in orden if c != M_c and gate(tam2[c], lado_L)]

    return {
        "lam": n2, "cadena": cadena, "fuentes": fuentes, "sumideros": sumideros,
        "perfil": [tam2[c] for c in orden],
        "M": M_sz, "dc": len(perdido), "C2": C2,
        "max_perdido": max_perdido,
        "relay": C2 > 0, "terminal": C2 == 0,
        "lado": ("forward_only" if u in Mn_saved else
                 "return_only" if v in Mn_saved else "both"),
        "exilio": (not en_L) and M_sz > 0,
        "regimen": ("anulacion" if M_sz == 0 else
                    ("abanico" if en_L else "exilio")),
        "n_gordos": len(gordos),
        "gordos": sorted((sorted(nodos[x] for x in ln if comp2[x] == c)
                          for c in gordos), key=lambda s: (-len(s), s[0])),
        "tam2": tam2, "comp2": comp2, "mo": mo,
    }


def cortes_de_paquete(nodos, aristas, gate):
    """Filas de todos los puentes (arcos criticos intra-L) bajo `gate`."""
    from geometria import alcanza
    g, aL = preparar(nodos, aristas)
    filas = []
    for x in sorted(g["ln"]):
        for y, k in sorted(aL.get(x, ())):
            if alcanza(aL, x, y, k):
                continue
            filas.append({"u": nodos[x], "v": nodos[y],
                          **desglose(g, aL, nodos, nodos[x], nodos[y], gate)})
    return filas, g, aL


# ---------------------------------------------------------------- familias
def familias():
    return {
        "T3": {
            "grafos": T3 / "datos" / "grafos_t3.json",
            "cortes": T3 / "cortes_t3.json",
            "anidado": None,          # formato propio (lista plana)
            "commit_corte": "bf1f580",
        },
        "wheels_29": {
            "grafos": SELLADO / "addendum" / "corte-beta" / "datos" / "grafos_29.json",
            "cortes": SELLADO / "relevo_direccion" / "datos" / "relevo_wheels_29.json",
            "anidado": False,
            "commit_corte": "c3e0b65",
        },
        "pypi_90": {
            "grafos": SELLADO / "addendum" / "corte-beta" / "datos" / "grafos_pypi.json",
            "cortes": SELLADO / "addendum" / "corte-beta" / "datos" / "resultado_replica_pypi.json",
            "anidado": True,
            "commit_corte": "c3e0b65",
        },
    }


def cargar_familia(nombre):
    f = familias()[nombre]
    return (json.loads(f["grafos"].read_text(encoding="utf-8")),
            json.loads(f["cortes"].read_text(encoding="utf-8")), f)


def filas_selladas(bruto, anidado):
    if anidado is None:
        return bruto["cortes"]
    return bruto["relevo"]["puentes"] if anidado else bruto["puentes"]
