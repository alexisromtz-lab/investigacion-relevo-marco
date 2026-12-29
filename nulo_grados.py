#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Nulo de grados preservados sobre las SCC selladas (corte M1.4).

Pregunta abierta en `LEMA` §5.1: el exceso de `lambda = 4` entre los cortes sin
cadena de Python (`44/300` en wheels y `3/32` en PyPI) y su ausencia en T3
(`0/23`), ¿son efecto de la dispersion de grados de cada SCC o senal de la
arquitectura del grafo?

Se responde con un nulo de **grados preservados** (cadena de intercambios de
Maslov-Sneppen) sobre una muestra estratificada fijada a priori:

- Universo: paquetes activos de cada familia sellada (`n >= 2` y `m >= 2` en
  la SCC mayor `L` de `marco.preparar`), ordenados por `(m, paquete, n)`.
- Tres estratos por terciles del orden; en cada estrato se elige la mitad
  redondeada hacia arriba por Fisher-Yates parcial con `RNG(20261228)`
  (splitmix64 entero). La muestra queda fijada antes de mirar ningun nulo.
- Para cada paquete de la muestra y cada replica `r = 0..63`: se parte del
  grafo real de `L` y se aplican `10*m` swaps aceptados `(a,b),(c,d) ->
  (a,d),(c,b)` preservando grado de entrada y salida de cada vertice, sin
  auto-lazos ni arcos repetidos. Cada lote de swaps se acepta solo si el
  digrafo sigue siendo fuertemente conexo; si no, se revierte completo. La
  semilla de cada (familia, paquete, replica) se deriva con SHA-256 de
  `20261228|familia|paquete|replica` (entero, sin `random` ni `hash()`).
- En cada replica se miden los cortes (puentes fuertes) con el camino rapido
  `dominadores Lengauer-Tarjan + Tarjan por corte`, validado dentro de este
  script contra el instrumento sellado `cortes_de_paquete` en todos los
  paquetes de la muestra y contra fuerza bruta en digrafos pequenos.

Salida: `nulo_grados.json`, contrastado con `control_lam4.json` y
`anatomia_lam4.json` (aborta RC 1 si no coinciden). Sin red, sin `float`, sin
reloj; `Fraction` y enteros en toda decision; rutas relativas en el JSON.
"""
import hashlib
import json
import math
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from marco import Abs, _rel, aristas_de, cargar_familia, cortes_de_paquete, familias, preparar  # noqa: E402

MASTER = 20261228
REPLICAS = 64
ENTREMEZCLA = 10          # swaps aceptados por arco de L y replica
CONTROL = "control_lam4.json"
ANATOMIA = "anatomia_lam4.json"
FAM_ORDEN = ["T3", "wheels_29", "pypi_90"]
MASK = (1 << 64) - 1


# ---------------------------------------------------------------- aritmetica
def d6(x):
    """Trunca a 6 decimales (sin redondear, sin float)."""
    q, _ = divmod(x.numerator * 10 ** 6, x.denominator)
    return f"{q // 10 ** 6}.{q % 10 ** 6:06d}"


def exacta(x):
    return f"{x.numerator}/{x.denominator}"


# ---------------------------------------------------------------- PRNG entero
class RNG:
    """splitmix64 determinista; todo entero, sin `random`."""

    def __init__(self, seed):
        self.s = seed & MASK

    def next(self):
        self.s = (self.s + 0x9E3779B97F4A7C15) & MASK
        z = self.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
        return z ^ (z >> 31)

    def below(self, n):
        lim = (1 << 64) - ((1 << 64) % n)
        while True:
            x = self.next()
            if x < lim:
                return x % n


def semilla_de(fam, pkg, rep):
    material = f"{MASTER}|{fam}|{pkg}|{rep}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(material).digest()[:8], "big")


# ------------------------------------------------------- grafo y swaps
def es_fuerte(n, sal, ent):
    s = bytearray(n)
    s[0] = 1
    pila = [0]
    c = 1
    while pila:
        x = pila.pop()
        for y in sal[x]:
            if not s[y]:
                s[y] = 1
                c += 1
                pila.append(y)
    if c < n:
        return False
    s = bytearray(n)
    s[0] = 1
    pila = [0]
    c = 1
    while pila:
        x = pila.pop()
        for y in ent[x]:
            if not s[y]:
                s[y] = 1
                c += 1
                pila.append(y)
    return c == n


def rewire(n, edges0, rng, objetivo, batch):
    """Cadena de swaps preservando grados, restringida a fuertemente conexos."""
    edges = list(edges0)
    m = len(edges)
    sal = [set() for _ in range(n)]
    ent = [set() for _ in range(n)]
    for a, b in edges:
        sal[a].add(b)
        ent[b].add(a)
    aceptados = 0
    intentos = 0
    rechazados = 0
    rollbacks = 0
    max_intentos = max(objetivo * 100, 1000)
    while aceptados < objetivo and m >= 2 and intentos < max_intentos:
        B = min(batch, objetivo - aceptados)
        aplicados = []
        tries = 0
        while len(aplicados) < B and tries < B * 50 and intentos < max_intentos:
            tries += 1
            intentos += 1
            i = rng.below(m)
            j = rng.below(m)
            if i == j:
                rechazados += 1
                continue
            a, b = edges[i]
            c, d = edges[j]
            if a == d or c == b or d in sal[a] or b in sal[c]:
                rechazados += 1
                continue
            edges[i] = (a, d)
            edges[j] = (c, b)
            sal[a].remove(b)
            ent[b].remove(a)
            sal[c].remove(d)
            ent[d].remove(c)
            sal[a].add(d)
            ent[d].add(a)
            sal[c].add(b)
            ent[b].add(c)
            aplicados.append((i, j, a, b, c, d))
        if aplicados:
            if es_fuerte(n, sal, ent):
                aceptados += len(aplicados)
            else:
                for i, j, a, b, c, d in reversed(aplicados):
                    edges[i] = (a, b)
                    edges[j] = (c, d)
                    sal[a].remove(d)
                    ent[d].remove(a)
                    sal[c].remove(b)
                    ent[b].remove(c)
                    sal[a].add(b)
                    ent[b].add(a)
                    sal[c].add(d)
                    ent[d].add(c)
                rollbacks += 1
        else:
            break
    return edges, aceptados, intentos, rechazados, rollbacks


# ------------------------------------------- puentes fuertes y medida rapida
def dominadores(n, adj, raiz):
    """Lengauer-Tarjan iterativo; devuelve idom por vertice o None si no alcanza."""
    arr = [-1] * n
    rev = [raiz]
    arr[raiz] = 0
    parent = [-1]
    pila = [(raiz, 0)]
    while pila:
        v, i = pila[-1]
        if i < len(adj[v]):
            w = adj[v][i]
            pila[-1] = (v, i + 1)
            if arr[w] == -1:
                arr[w] = len(rev)
                rev.append(w)
                parent.append(arr[v])
                pila.append((w, 0))
        else:
            pila.pop()
    N = len(rev)
    if N < n:
        return None
    pred = [[] for _ in range(N)]
    for v in range(n):
        av = arr[v]
        for w in adj[v]:
            pred[arr[w]].append(av)
    semi = list(range(N))
    idom = [-1] * N
    anc = [-1] * N
    label = list(range(N))
    bucket = [[] for _ in range(N)]

    def comprimir(v):
        path = []
        x = v
        while anc[anc[x]] != -1:
            path.append(x)
            x = anc[x]
        for x in reversed(path):
            a = anc[x]
            if semi[label[a]] < semi[label[x]]:
                label[x] = label[a]
            anc[x] = anc[a]

    def evaluar(v):
        if anc[v] == -1:
            return label[v]
        comprimir(v)
        return label[v]

    for w in range(N - 1, 0, -1):
        sw = semi[w]
        for v in pred[w]:
            u = evaluar(v)
            if semi[u] < sw:
                sw = semi[u]
        semi[w] = sw
        bucket[sw].append(w)
        p = parent[w]
        anc[w] = p
        for v in bucket[p]:
            u = evaluar(v)
            idom[v] = u if semi[u] < semi[v] else p
        bucket[p] = []
    for w in range(1, N):
        if idom[w] != semi[w]:
            idom[w] = idom[idom[w]]
    idom[0] = 0
    out = [-1] * n
    for w in range(N):
        out[rev[w]] = rev[idom[w]]
    return out


def puentes_de_flujo(n, adj, radj, raiz):
    idom = dominadores(n, adj, raiz)
    if idom is None:
        return set()
    hijos = [[] for _ in range(n)]
    for v in range(n):
        if v != raiz:
            hijos[idom[v]].append(v)
    tin = [0] * n
    tout = [0] * n
    reloj = 1
    pila = [(raiz, 0)]
    while pila:
        v, i = pila[-1]
        if i < len(hijos[v]):
            w = hijos[v][i]
            pila[-1] = (v, i + 1)
            tin[w] = reloj
            reloj += 1
            pila.append((w, 0))
        else:
            tout[v] = reloj
            pila.pop()
    br = set()
    for v in range(n):
        if v == raiz:
            continue
        p = idom[v]
        if v not in adj[p]:
            continue
        ok = True
        for x in radj[v]:
            if x == p:
                continue
            if not (tin[v] <= tin[x] < tout[v]):
                ok = False
                break
        if ok:
            br.add((p, v))
    return br


def puentes_fuertes(n, adj, radj):
    b1 = puentes_de_flujo(n, adj, radj, 0)
    b2 = {(v, u) for (u, v) in puentes_de_flujo(n, radj, adj, 0)}
    return b1 | b2


def medir_puentes(n, adj, edges, puentes):
    """(lam, cadena) para cada puente, con Tarjan iterativo por corte."""
    res = []
    for u, v in sorted(puentes):
        index = [-1] * n
        low = [0] * n
        on = bytearray(n)
        S = []
        comp = [-1] * n
        it = [0] * n
        timer = 0
        nc = 0
        for root in range(n):
            if index[root] != -1:
                continue
            index[root] = low[root] = timer
            timer += 1
            S.append(root)
            on[root] = 1
            dfs = [root]
            while dfs:
                x = dfs[-1]
                nb = adj[x]
                i = it[x]
                if i < len(nb):
                    y = nb[i]
                    it[x] = i + 1
                    if x == u and y == v:
                        continue
                    if index[y] == -1:
                        index[y] = low[y] = timer
                        timer += 1
                        S.append(y)
                        on[y] = 1
                        dfs.append(y)
                    elif on[y]:
                        iy = index[y]
                        if iy < low[x]:
                            low[x] = iy
                else:
                    dfs.pop()
                    lx = low[x]
                    ix = index[x]
                    if lx == ix:
                        while True:
                            w = S.pop()
                            on[w] = 0
                            comp[w] = nc
                            if w == x:
                                break
                        nc += 1
                    if dfs:
                        p = dfs[-1]
                        if lx < low[p]:
                            low[p] = lx
        if nc <= 1:
            res.append((nc, True))
            continue
        ok = bytearray(nc - 1)
        for a, b in edges:
            if a == u and b == v:
                continue
            ca = comp[a]
            cb = comp[b]
            if ca == cb + 1:
                ok[cb] = 1
        res.append((nc, all(ok)))
    return res


def medir_aristas(n, edges):
    adj = [[] for _ in range(n)]
    radj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        radj[b].append(a)
    for a in range(n):
        adj[a].sort()
        radj[a].sort()
    br = puentes_fuertes(n, adj, radj)
    return medir_puentes(n, adj, edges, br), br


def metricas_de(lista):
    return {
        "cortes": len(lista),
        "sin_cadena": sum(1 for _, c in lista if not c),
        "lam4_sin_cadena": sum(1 for l, c in lista if l == 4 and not c),
        "lam4_con_cadena": sum(1 for l, c in lista if l == 4 and c),
        "lam2": sum(1 for l, _ in lista if l == 2),
        "sin_lam_lt4": sum(1 for l, c in lista if not c and l < 4),
    }


# ------------------------------------------------------- autotest del camino rapido
def _referencia_corte(n, edges):
    """Fuerza bruta para n pequeno: puentes y (lam, cadena) por corte."""
    puentes = []
    salida = []
    for skip in range(len(edges)):
        adj = [[] for _ in range(n)]
        for k, (a, b) in enumerate(edges):
            if k != skip:
                adj[a].append(b)
        alc = [[False] * n for _ in range(n)]
        for s in range(n):
            alc[s][s] = True
            pila = [s]
            while pila:
                x = pila.pop()
                for y in adj[x]:
                    if not alc[s][y]:
                        alc[s][y] = True
                        pila.append(y)
        if all(alc[0]):
            radj = [[] for _ in range(n)]
            for a in range(n):
                for b in adj[a]:
                    radj[b].append(a)
            vis = [False] * n
            vis[0] = True
            pila = [0]
            c = 1
            while pila:
                x = pila.pop()
                for y in radj[x]:
                    if not vis[y]:
                        vis[y] = True
                        c += 1
                        pila.append(y)
            if c == n:
                continue
        puentes.append(edges[skip])
        comp = [-1] * n
        nc = 0
        for i in range(n):
            if comp[i] != -1:
                continue
            for j in range(n):
                if comp[j] == -1 and alc[i][j] and alc[j][i]:
                    comp[j] = nc
            nc += 1
        arcos = set()
        for a in range(n):
            for b in adj[a]:
                if comp[a] != comp[b]:
                    arcos.add((comp[a], comp[b]))
        ent = [0] * nc
        for a, b in arcos:
            ent[b] += 1
        libres = [c for c in range(nc) if ent[c] == 0]
        cadena = True
        vistos = 0
        while libres:
            if len(libres) > 1:
                cadena = False
            c = libres.pop()
            vistos += 1
            for a, b in arcos:
                if a == c:
                    ent[b] -= 1
                    if ent[b] == 0:
                        libres.append(b)
        cadena = cadena and vistos == nc
        salida.append((nc, cadena))
    return sorted(puentes), sorted(salida)


def autotest_rapido():
    rng = RNG(0x5EED2026)
    casos = 0
    fallos = 0
    for _ in range(120):
        n = 3 + rng.below(6)
        edges = []
        while True:
            edges = []
            for a in range(n):
                for b in range(n):
                    if a != b and rng.below(100) < 40:
                        edges.append((a, b))
            edges.sort()
            if edges:
                sal = [[] for _ in range(n)]
                ent = [[] for _ in range(n)]
                for a, b in edges:
                    sal[a].append(b)
                    ent[b].append(a)
                ok = True
                for g in (sal, ent):
                    v = {0}
                    pila = [0]
                    while pila:
                        x = pila.pop()
                        for y in g[x]:
                            if y not in v:
                                v.add(y)
                                pila.append(y)
                    if len(v) < n:
                        ok = False
                        break
                if ok:
                    break
        ref_br, ref_ms = _referencia_corte(n, edges)
        ms, br = medir_aristas(n, edges)
        casos += 1
        if sorted(br) != ref_br or sorted(ms) != ref_ms:
            fallos += 1
    return {"casos": casos, "fallos": fallos}


# ------------------------------------------------------- muestra estratificada
def seleccionar_muestra():
    rng = RNG(MASTER)
    muestra = {}
    for fam in FAM_ORDEN:
        bruto, _, _ = cargar_familia(fam)
        activos = []
        for pkg, p in sorted(bruto["paquetes"].items()):
            g, aL = preparar(p["nodos"], aristas_de(p))
            n = len(g["ln"])
            m = sum(len(v) for v in aL.values())
            if n >= 2 and m >= 2:
                activos.append((m, pkg, n))
        activos.sort()
        N = len(activos)
        c1 = N // 3
        c2 = (2 * N) // 3
        estratos = [activos[:c1], activos[c1:c2], activos[c2:]]
        elegidos = []
        for est, capa in enumerate(estratos):
            L = len(capa)
            k = (L + 1) // 2
            arr = list(capa)
            for i in range(k):
                j = i + rng.below(L - i)
                arr[i], arr[j] = arr[j], arr[i]
            for m, pkg, n in sorted(arr[:k]):
                elegidos.append((est, pkg, n, m))
        muestra[fam] = {
            "universo": N,
            "estratos_universo": [len(e) for e in estratos],
            "estratos_elegidos": [
                sum(1 for x in elegidos if x[0] == e) for e in range(3)],
            "paquetes": elegidos,
        }
    return muestra


def construir_registros(muestra):
    """Prepara grafos de la muestra y valida el camino rapido contra el sellado."""
    registros = []
    validacion = {"paquetes": 0, "fallos": 0, "cortes_sellado": 0,
                  "cortes_rapido": 0}
    for fam in FAM_ORDEN:
        bruto, _, _ = cargar_familia(fam)
        for est, pkg, n_esperado, m_esperado in muestra[fam]["paquetes"]:
            p = bruto["paquetes"][pkg]
            filas, g, aL = cortes_de_paquete(p["nodos"], aristas_de(p), Abs(2))
            ln = sorted(g["ln"])
            idx = {v: i for i, v in enumerate(ln)}
            n = len(ln)
            edges = tuple(sorted((idx[u], idx[v])
                                 for u in ln for v, _ in aL.get(u, ())))
            if n != n_esperado or len(edges) != m_esperado:
                raise AssertionError(f"tamano inesperado en {fam}:{pkg}")
            if len(edges) != len(set(edges)) or any(a == b for a, b in edges):
                raise AssertionError(f"grafo no simple en {fam}:{pkg}")
            real_sellado = Counter((x["lam"], x["cadena"]) for x in filas)
            lista_rapida, _ = medir_aristas(n, edges)
            real_rapido = Counter(lista_rapida)
            mal = real_sellado != real_rapido
            validacion["paquetes"] += 1
            validacion["fallos"] += int(mal)
            validacion["cortes_sellado"] += sum(real_sellado.values())
            validacion["cortes_rapido"] += sum(real_rapido.values())
            if mal:
                print(f"  DISCREPANCIA {fam}:{pkg}: "
                      f"sellado={dict(real_sellado)} rapido={dict(real_rapido)}",
                      flush=True)
            real = metricas_de(lista_rapida)
            real["paquete"] = pkg
            real["familia"] = fam
            real["estrato"] = est
            real["n"] = n
            real["m"] = len(edges)
            registros.append({
                "familia": fam, "paquete": pkg, "estrato": est,
                "n": n, "m": len(edges), "edges": edges, "real": real,
            })
    return registros, validacion


# ------------------------------------------------------- worker del nulo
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
    rng = RNG(semilla_de(rec["familia"], rec["paquete"], rep))
    batch = 16 if n < 100 else (64 if n < 500 else 256)
    objetivo = ENTREMEZCLA * m
    edges, acc, att, rs, br = rewire(n, edges0, rng, objetivo, batch)
    lista, _ = medir_aristas(n, edges)
    met = metricas_de(lista)
    return (idx, rep, acc, att, rs, br,
            met["cortes"], met["sin_cadena"], met["lam4_sin_cadena"],
            met["lam4_con_cadena"], met["lam2"], met["sin_lam_lt4"])


# ------------------------------------------------------- resumen y contrastes
def resumir_serie(series, campo, R):
    vals = [s[campo] for s in series]
    orden = sorted(vals)
    return {
        "min": orden[0], "max": orden[-1], "suma": sum(vals),
        "media": d6(Fraction(sum(vals), R)),
        "mediana_inferior": orden[(R - 1) // 2],
    }


def resumir_metrica(obs, vals, R):
    """Estadisticos de una tasa (Fraction) frente a la observada en la muestra."""
    if obs is None or any(v is None for v in vals):
        return {"no_definida": True}
    orden = sorted(vals)
    media = sum(vals, Fraction(0)) / R
    ge = sum(1 for v in vals if v >= obs)
    le = sum(1 for v in vals if v <= obs)
    p_ge = Fraction(1 + ge, R + 1)
    p_le = Fraction(1 + le, R + 1)
    return {
        "real_muestra": d6(obs), "real_muestra_exacta": exacta(obs),
        "nulo_media": d6(media), "nulo_min": d6(orden[0]),
        "nulo_max": d6(orden[-1]),
        "nulo_mediana_inferior": d6(orden[(R - 1) // 2]),
        "p_ge": d6(p_ge), "p_ge_exacta": exacta(p_ge),
        "p_le": d6(p_le), "p_le_exacta": exacta(p_le),
    }


def _ratio(num, den):
    return Fraction(num, den) if den else None


def resumir_ambito(real, series, corpus, R):
    """Resumen de un ambito (familia o agregado) con nulo y corpus."""
    re = {
        "paquetes": real["paquetes"],
        "cortes": real["cortes"], "sin_cadena": real["sin_cadena"],
        "lam4_sin_cadena": real["lam4_sin_cadena"],
        "lam4_con_cadena": real["lam4_con_cadena"], "lam2": real["lam2"],
        "tasa_sin_cadena": d6(Fraction(real["sin_cadena"], real["cortes"])),
        "enriquecimiento_lam4_sin_cadena":
            d6(Fraction(real["lam4_sin_cadena"], real["sin_cadena"]))
            if real["sin_cadena"] else None,
        "tasa_lam4_sin_cadena":
            d6(Fraction(real["lam4_sin_cadena"], real["cortes"])),
        "tasa_lam4_con_cadena":
            d6(Fraction(real["lam4_con_cadena"], real["cortes"])),
        "tasa_lam2": d6(Fraction(real["lam2"], real["cortes"])),
    }
    stats = {}
    for campo in ("cortes", "sin_cadena", "lam4_sin_cadena",
                  "lam4_con_cadena", "lam2"):
        stats[campo] = resumir_serie(series, campo, R)
        stats[campo]["real_muestra"] = real[campo]

    def campo_metrica(nombre, num, den):
        obs = _ratio(real[num], real[den])
        vals = [_ratio(s[num], s[den]) for s in series]
        m = resumir_metrica(obs, vals, R)
        ref = corpus.get(nombre)
        if "no_definida" not in m and ref is not None:
            vc = ref["exacta_fraction"]
            ge = sum(1 for v in vals if v >= vc)
            le = sum(1 for v in vals if v <= vc)
            m["corpus_completo"] = ref["valor"]
            m["corpus_completo_exacta"] = exacta(vc)
            m["p_ge_corpus"] = d6(Fraction(1 + ge, R + 1))
            m["p_ge_corpus_exacta"] = exacta(Fraction(1 + ge, R + 1))
            m["p_le_corpus"] = d6(Fraction(1 + le, R + 1))
            m["p_le_corpus_exacta"] = exacta(Fraction(1 + le, R + 1))
            p_corpus = _ratio(ref["num"], ref["den"])
            if obs is not None and p_corpus is not None:
                m["real_muestra_vs_corpus"] = (
                    "mayor" if obs > p_corpus else
                    "menor" if obs < p_corpus else "igual")
        return m

    metricas = {
        "tasa_sin_cadena": campo_metrica(
            "tasa_sin_cadena", "sin_cadena", "cortes"),
        "enriquecimiento_lam4_sin_cadena": campo_metrica(
            "enriquecimiento_lam4_sin_cadena", "lam4_sin_cadena", "sin_cadena"),
        "tasa_lam4_sin_cadena": campo_metrica(
            "tasa_lam4_sin_cadena", "lam4_sin_cadena", "cortes"),
        "tasa_lam4_con_cadena": campo_metrica(
            "tasa_lam4_con_cadena", "lam4_con_cadena", "cortes"),
        "tasa_lam2": campo_metrica("tasa_lam2", "lam2", "cortes"),
    }
    return {
        "real_muestra": re,
        "nulo": {
            "replicas": R,
            "estadisticas": stats,
            "metricas": metricas,
            "sin_lam_menor_4": sum(s["sin_lam_lt4"] for s in series),
        },
    }


def corpus_referencia():
    """Lee los dos artefactos previos y verifica coherencia; aborta si no."""
    ruta_c = AQUI / CONTROL
    ruta_a = AQUI / ANATOMIA
    if not ruta_c.exists() or not ruta_a.exists():
        raise FileNotFoundError(f"faltan {CONTROL} o {ANATOMIA}")
    ctl = json.loads(ruta_c.read_text(encoding="utf-8"))
    ana = json.loads(ruta_a.read_text(encoding="utf-8"))
    fallos = []
    ref = {}
    acum = {"cortes": 0, "sin_cadena": 0, "lam4_sin_cadena": 0,
            "lam4_con_cadena": 0, "lam2": 0}
    for fam in FAM_ORDEN:
        c = ctl["familias"][fam]
        a = ana["familias"][fam]["resumen"]
        for campo_c, campo_a in (("cortes", "cortes"),
                                 ("sin_cadena", "sin_cadena"),
                                 ("lam4_sin_cadena", "lam4_sin_cadena"),
                                 ("lam4_con_cadena", "lam4_con_cadena")):
            if c[campo_c] != a[campo_a]:
                fallos.append(f"{fam}.{campo_a}: {c[campo_c]} != {a[campo_a]}")
        lam2 = a["lam2"]
        cortes = a["cortes"]
        ref[fam] = {
            "cortes": cortes, "sin_cadena": a["sin_cadena"],
            "lam4_sin_cadena": a["lam4_sin_cadena"],
            "lam4_con_cadena": a["lam4_con_cadena"], "lam2": lam2,
            "tasa_sin_cadena": {
                "num": a["sin_cadena"], "den": cortes,
                "valor": d6(Fraction(a["sin_cadena"], cortes)),
                "exacta_fraction": Fraction(a["sin_cadena"], cortes)},
            "enriquecimiento_lam4_sin_cadena": {
                "num": a["lam4_sin_cadena"], "den": a["sin_cadena"],
                "valor": d6(Fraction(a["lam4_sin_cadena"], a["sin_cadena"])),
                "exacta_fraction": Fraction(a["lam4_sin_cadena"], a["sin_cadena"])},
            "tasa_lam4_sin_cadena": {
                "num": a["lam4_sin_cadena"], "den": cortes,
                "valor": d6(Fraction(a["lam4_sin_cadena"], cortes)),
                "exacta_fraction": Fraction(a["lam4_sin_cadena"], cortes)},
            "tasa_lam4_con_cadena": {
                "num": a["lam4_con_cadena"], "den": cortes,
                "valor": d6(Fraction(a["lam4_con_cadena"], cortes)),
                "exacta_fraction": Fraction(a["lam4_con_cadena"], cortes)},
            "tasa_lam2": {
                "num": lam2, "den": cortes,
                "valor": d6(Fraction(lam2, cortes)),
                "exacta_fraction": Fraction(lam2, cortes)},
        }
        acum["cortes"] += cortes
        acum["sin_cadena"] += a["sin_cadena"]
        acum["lam4_sin_cadena"] += a["lam4_sin_cadena"]
        acum["lam4_con_cadena"] += a["lam4_con_cadena"]
        acum["lam2"] += lam2
    ac = ctl["agregado"]
    aa = ana["agregado"]
    if ac["cortes"] != acum["cortes"]:
        fallos.append("agregado.cortes incoherente")
    if aa["lam4_sin_cadena"]["cortes"] != acum["lam4_sin_cadena"]:
        fallos.append("anatomia.agregado.lam4_sin_cadena incoherente")
    if aa["lam4_con_cadena"]["cortes"] != acum["lam4_con_cadena"]:
        fallos.append("anatomia.agregado.lam4_con_cadena incoherente")
    if ac["sin_cadena"] != acum["sin_cadena"]:
        fallos.append("agregado.sin_cadena incoherente")
    if ac["lam4_sin_cadena"] != acum["lam4_sin_cadena"]:
        fallos.append("agregado.lam4_sin_cadena incoherente")
    if ac["lam4_con_cadena"] != acum["lam4_con_cadena"]:
        fallos.append("agregado.lam4_con_cadena incoherente")
    ref["agregado"] = {
        "cortes": acum["cortes"], "sin_cadena": acum["sin_cadena"],
        "lam4_sin_cadena": acum["lam4_sin_cadena"],
        "lam4_con_cadena": acum["lam4_con_cadena"], "lam2": acum["lam2"],
        "tasa_sin_cadena": {
            "num": acum["sin_cadena"], "den": acum["cortes"],
            "valor": d6(Fraction(acum["sin_cadena"], acum["cortes"])),
            "exacta_fraction": Fraction(acum["sin_cadena"], acum["cortes"])},
        "enriquecimiento_lam4_sin_cadena": {
            "num": acum["lam4_sin_cadena"], "den": acum["sin_cadena"],
            "valor": d6(Fraction(acum["lam4_sin_cadena"], acum["sin_cadena"])),
            "exacta_fraction": Fraction(acum["lam4_sin_cadena"], acum["sin_cadena"])},
        "tasa_lam4_sin_cadena": {
            "num": acum["lam4_sin_cadena"], "den": acum["cortes"],
            "valor": d6(Fraction(acum["lam4_sin_cadena"], acum["cortes"])),
            "exacta_fraction": Fraction(acum["lam4_sin_cadena"], acum["cortes"])},
        "tasa_lam4_con_cadena": {
            "num": acum["lam4_con_cadena"], "den": acum["cortes"],
            "valor": d6(Fraction(acum["lam4_con_cadena"], acum["cortes"])),
            "exacta_fraction": Fraction(acum["lam4_con_cadena"], acum["cortes"])},
        "tasa_lam2": {
            "num": acum["lam2"], "den": acum["cortes"],
            "valor": d6(Fraction(acum["lam2"], acum["cortes"])),
            "exacta_fraction": Fraction(acum["lam2"], acum["cortes"])},
    }
    return ref, fallos


def medir():
    salida = {
        "experimento": "nulo de grados preservados sobre las SCC selladas",
        "sha256_script": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "definicion": ("nulo Maslov-Sneppen: swaps (a,b),(c,d)->(a,d),(c,b) "
                       "que preservan grado de entrada y salida de cada vertice de L, "
                       "sin auto-lazos ni arcos repetidos; lote aceptado solo si "
                       "el digrafo sigue siendo fuertemente conexo. Cada replica "
                       "parte del grafo real y aplica 10*m swaps aceptados."),
        "semilla_maestra": MASTER,
        "replicas": REPLICAS,
        "entremezcla_swaps_por_arco": ENTREMEZCLA,
        "seleccion": ("estratos por terciles del orden (m, paquete, n) de paquetes "
                      "activos (n>=2, m>=2); mitad redondeada hacia arriba por "
                      "Fisher-Yates parcial con RNG(20261228); muestra fijada antes "
                      "de generar el nulo."),
        "derivacion_semilla": ("SHA-256 de '20261228|familia|paquete|replica'; "
                               "primeros 8 bytes como entero big-endian -> splitmix64"),
        "p_valores": ("(1 + #{replicas con metrica >= real})/(R+1) y analogo <=; "
                      "Monte Carlo exacto con R=64"),
        "compuerta": Abs(2).etiqueta(),
        "fuentes": {f: {k: (_rel(v) if isinstance(v, Path) else v) for k, v in d.items()}
                    for f, d in familias().items()},
    }

    at = autotest_rapido()
    salida["autotest_instrumento"] = at
    print(f"autotest camino rapido: {at['casos']} casos, fallos {at['fallos']}",
          flush=True)
    if at["fallos"]:
        return 1

    ref_corpus, fallos_corpus = corpus_referencia()
    if fallos_corpus:
        for f in fallos_corpus:
            print(f"  fallo referencia: {f}", flush=True)
        return 1
    salida["corpus_completo"] = {}
    for fam in FAM_ORDEN + ["agregado"]:
        r = ref_corpus[fam]
        salida["corpus_completo"][fam] = {
            "cortes": r["cortes"], "sin_cadena": r["sin_cadena"],
            "lam4_sin_cadena": r["lam4_sin_cadena"],
            "lam4_con_cadena": r["lam4_con_cadena"], "lam2": r["lam2"],
            "tasa_sin_cadena": r["tasa_sin_cadena"]["valor"],
            "enriquecimiento_lam4_sin_cadena":
                r["enriquecimiento_lam4_sin_cadena"]["valor"],
            "tasa_lam4_sin_cadena": r["tasa_lam4_sin_cadena"]["valor"],
            "tasa_lam4_con_cadena": r["tasa_lam4_con_cadena"]["valor"],
            "tasa_lam2": r["tasa_lam2"]["valor"],
        }

    muestra = seleccionar_muestra()
    registros, validacion = construir_registros(muestra)
    salida["validacion_instrumento"] = validacion
    print(f"validacion contra cortes_de_paquete: {validacion['paquetes']} paquetes, "
          f"fallos {validacion['fallos']}, cortes {validacion['cortes_sellado']}",
          flush=True)
    if validacion["fallos"]:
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
    por_fam_rep = {fam: [dict(cortes=0, sin_cadena=0, lam4_sin_cadena=0,
                              lam4_con_cadena=0, lam2=0, sin_lam_lt4=0)
                         for _ in range(R)] for fam in FAM_ORDEN}
    por_fam_pkg = {fam: {} for fam in FAM_ORDEN}
    for rec in registros:
        por_fam_pkg[rec["familia"]].setdefault(rec["paquete"], {
            "cortes": 0, "sin_cadena": 0, "lam4_sin_cadena": 0,
            "lam4_con_cadena": 0, "lam2": 0, "aceptados": 0,
            "intentos": 0, "rechazados": 0, "rollbacks": 0,
        })
    for (idx, rep, acc, att, rs, br, cortes, sin_cadena, l4s, l4c,
         lam2, sin_lt4) in resultados:
        rec = registros[idx]
        fam = rec["familia"]
        c = por_fam_rep[fam][rep]
        c["cortes"] += cortes
        c["sin_cadena"] += sin_cadena
        c["lam4_sin_cadena"] += l4s
        c["lam4_con_cadena"] += l4c
        c["lam2"] += lam2
        c["sin_lam_lt4"] += sin_lt4
        p = por_fam_pkg[fam][rec["paquete"]]
        p["cortes"] += cortes
        p["sin_cadena"] += sin_cadena
        p["lam4_sin_cadena"] += l4s
        p["lam4_con_cadena"] += l4c
        p["lam2"] += lam2
        p["aceptados"] += acc
        p["intentos"] += att
        p["rechazados"] += rs
        p["rollbacks"] += br

    salida["muestra"] = {}
    for fam in FAM_ORDEN:
        info = muestra[fam]
        reales = [r for r in registros if r["familia"] == fam]
        paquetes = []
        for est, pkg, n, m in info["paquetes"]:
            r = next(x["real"] for x in reales if x["paquete"] == pkg)
            pn = por_fam_pkg[fam][pkg]
            paquetes.append({
                "paquete": pkg, "estrato": est, "n": n, "m": m,
                "objetivo_swaps": ENTREMEZCLA * m,
                "cortes_reales": r["cortes"],
                "sin_cadena_reales": r["sin_cadena"],
                "lam4_sin_cadena_reales": r["lam4_sin_cadena"],
                "lam4_con_cadena_reales": r["lam4_con_cadena"],
                "lam2_reales": r["lam2"],
                "swaps_aceptados_total": pn["aceptados"],
                "intentos_total": pn["intentos"],
                "rechazos_total": pn["rechazados"],
                "rollbacks_total": pn["rollbacks"],
                "cortes_nulo_medio": d6(Fraction(pn["cortes"], R)),
                "sin_cadena_nulo_medio": d6(Fraction(pn["sin_cadena"], R)),
                "lam4_sin_cadena_nulo_medio":
                    d6(Fraction(pn["lam4_sin_cadena"], R)),
            })
        salida["muestra"][fam] = {
            "universo_activos": info["universo"],
            "estratos_universo": info["estratos_universo"],
            "estratos_elegidos": info["estratos_elegidos"],
            "paquetes": paquetes,
        }

    salida["ambitos"] = {}
    for fam in FAM_ORDEN:
        real = {
            "paquetes": len(registros_by_fam := [r for r in registros
                                                  if r["familia"] == fam]),
            "cortes": sum(r["real"]["cortes"] for r in registros_by_fam),
            "sin_cadena": sum(r["real"]["sin_cadena"] for r in registros_by_fam),
            "lam4_sin_cadena": sum(r["real"]["lam4_sin_cadena"]
                                   for r in registros_by_fam),
            "lam4_con_cadena": sum(r["real"]["lam4_con_cadena"]
                                   for r in registros_by_fam),
            "lam2": sum(r["real"]["lam2"] for r in registros_by_fam),
        }
        salida["ambitos"][fam] = resumir_ambito(
            real, por_fam_rep[fam], ref_corpus[fam], R)
        print(f"{fam:10s} real muestra sin {real['sin_cadena']}/{real['cortes']}"
              f"  l4s/sin {real['lam4_sin_cadena']}/{real['sin_cadena']}"
              f"  nulo medio sin {salida['ambitos'][fam]['nulo']['estadisticas']['sin_cadena']['media']}"
              f"  l4s {salida['ambitos'][fam]['nulo']['estadisticas']['lam4_sin_cadena']['media']}",
              flush=True)

    series_agr = []
    for rep in range(R):
        c = dict(cortes=0, sin_cadena=0, lam4_sin_cadena=0,
                 lam4_con_cadena=0, lam2=0, sin_lam_lt4=0)
        for fam in FAM_ORDEN:
            for k in c:
                c[k] += por_fam_rep[fam][rep][k]
        series_agr.append(c)
    real_agr = {
        "paquetes": len(registros),
        "cortes": sum(r["real"]["cortes"] for r in registros),
        "sin_cadena": sum(r["real"]["sin_cadena"] for r in registros),
        "lam4_sin_cadena": sum(r["real"]["lam4_sin_cadena"] for r in registros),
        "lam4_con_cadena": sum(r["real"]["lam4_con_cadena"] for r in registros),
        "lam2": sum(r["real"]["lam2"] for r in registros),
    }
    salida["ambitos"]["agregado"] = resumir_ambito(
        real_agr, series_agr, ref_corpus["agregado"], R)
    print(f"agregado   real muestra sin {real_agr['sin_cadena']}/{real_agr['cortes']}"
          f"  l4s/sin {real_agr['lam4_sin_cadena']}/{real_agr['sin_cadena']}"
          f"  nulo medio sin "
          f"{salida['ambitos']['agregado']['nulo']['estadisticas']['sin_cadena']['media']}"
          f"  l4s "
          f"{salida['ambitos']['agregado']['nulo']['estadisticas']['lam4_sin_cadena']['media']}",
          flush=True)

    salida["paquetes_fijos"] = {
        fam: sorted(pkg for pkg, v in por_fam_pkg[fam].items()
                    if v["aceptados"] == 0)
        for fam in FAM_ORDEN}
    salida["control_cruzado"] = {
        "control": CONTROL, "anatomia": ANATOMIA, "coincide": True,
        "fallos": [],
    }

    (AQUI / "nulo_grados.json").write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print("-> nulo_grados.json", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(medir())
