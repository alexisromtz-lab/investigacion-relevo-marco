#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Nucleo geometrico de la linea relevo, vendorizado sin cambios.

Procedencia (corte sellado `~/investigacion-relevo-abanico` @ 43c2378):

  scc_ids, alcanza, condensacion          <- explorar_geometria.py
                                             sha256 e30386b9f62056befdd8f8923e3c53e2c1ea096b9bad733cac8daf4eee22bc59
  armar, adjL, medida                     <- doblar_figura.py
                                             sha256 910039527588ca9d6d724dce4bb76daa79d9d0a63fecf5fc5dce99173d7d1cac

Las copias son literales salvo el nombre del modulo; cualquier divergencia
rompe la calibracion de `medir_t3.py --calibrar`, que exige 0 discrepancias
contra los sellados (5,780 + 587 cortes) y reproduce `resumen_doblar.json`
byte a byte.

Definiciones (identicas a las selladas):
  L        SCC mayor de G por clave (-tamano, nombre minimo), auto-lazos fuera
  puente   arco (u,v) intra-L con u sin alcanzar v en L-e
  lam      numero de SCC de L-e (todas, incluidas las unitarias)
  M        mayor bloque de L-e con |C|>=2, compitiendo con la mayor SCC externa
  dc       |L - M|  (si M queda fuera de L, dc = |L|)
  C2       mayor SCC de L-e tocando lo perdido, con |C|>=2
  relay    C2 > 0
"""
from collections import defaultdict


def scc_ids(nodos, adj, salto=-1):
    indice, bajo, comp = {}, {}, {}
    en_pila, pila = set(), []
    contador, n_comp = [0], [0]
    for raiz in nodos:
        if raiz in indice:
            continue
        trabajo = [(raiz, 0)]
        while trabajo:
            v, i = trabajo[-1]
            if i == 0:
                indice[v] = bajo[v] = contador[0]
                contador[0] += 1
                pila.append(v)
                en_pila.add(v)
            avanzar = False
            suyos = adj.get(v, ())
            while i < len(suyos):
                w, k = suyos[i]
                i += 1
                if k == salto:
                    continue
                if w not in indice:
                    trabajo[-1] = (v, i)
                    trabajo.append((w, 0))
                    avanzar = True
                    break
                if w in en_pila and indice[w] < bajo[v]:
                    bajo[v] = indice[w]
            if avanzar:
                continue
            trabajo.pop()
            if bajo[v] == indice[v]:
                while True:
                    w = pila.pop()
                    en_pila.discard(w)
                    comp[w] = n_comp[0]
                    if w == v:
                        break
                n_comp[0] += 1
            if trabajo:
                p = trabajo[-1][0]
                if bajo[v] < bajo[p]:
                    bajo[p] = bajo[v]
    return comp, n_comp[0]


def alcanza(adj, origen, destino, salto):
    visto = {origen}
    cola = [origen]
    while cola:
        x = cola.pop()
        for w, k in adj.get(x, ()):
            if k == salto or w in visto:
                continue
            if w == destino:
                return True
            visto.add(w)
            cola.append(w)
    return False


def condensacion(ln, adj, comp, n_comp, salto):
    salida = [set() for _ in range(n_comp)]
    grado = [0] * n_comp
    for v in ln:
        cv = comp[v]
        for w, k in adj.get(v, ()):
            if k == salto:
                continue
            cw = comp[w]
            if cv != cw and cw not in salida[cv]:
                salida[cv].add(cw)
                grado[cw] += 1
    return salida, grado


def armar(nodos, aristas):
    idx = {n: i for i, n in enumerate(nodos)}
    adj = defaultdict(list)
    for k, (a, b) in enumerate(aristas):
        adj[idx[a]].append((idx[b], k))
    comp, nc = scc_ids(range(len(nodos)), adj)
    tam = [0] * nc
    nombre = {}
    for i, n in enumerate(nodos):
        c = comp[i]
        tam[c] += 1
        if c not in nombre or n < nombre[c]:
            nombre[c] = n
    L = min(range(nc), key=lambda c: (-tam[c], nombre[c]))
    ln = [i for i in range(len(nodos)) if comp[i] == L]
    fuera = [c for c in range(nc) if c != L and tam[c] >= 2]
    max_out = min(fuera, key=lambda c: (-tam[c], nombre[c])) if fuera else None
    return {"adj": adj, "idx": idx, "comp": comp, "L": L, "ln": ln,
            "tam": tam, "nombre": nombre, "max_out": max_out,
            "lset": set(ln), "aristas": aristas}


def adjL(g):
    a = defaultdict(list)
    for x in g["ln"]:
        for y, k in g["adj"][x]:
            if y in g["lset"]:
                a[x].append((y, k))
    return a


def medida(g, aL, nodos, u, v):
    iu, iv = g["idx"][u], g["idx"][v]
    k_e = next(k for y, k in g["adj"][iu] if y == iv)
    comp2, n2 = scc_ids(g["ln"], aL, salto=k_e)
    tam2 = [0] * n2
    mmin = {}
    for x in g["ln"]:
        c = comp2[x]
        tam2[c] += 1
        if c not in mmin or nodos[x] < mmin[c]:
            mmin[c] = nodos[x]
    cands = [(tam2[c], mmin[c], c) for c in range(n2) if tam2[c] >= 2]
    mo = g["max_out"]
    if mo is not None:
        cands.append((g["tam"][mo], g["nombre"][mo], None))
    if cands:
        M_sz, _, M_c = min(cands, key=lambda t: (-t[0], t[1]))
    else:
        M_sz, M_c = 0, None
    if M_c is None:
        perdido = list(g["ln"])
        en_L = False
    else:
        perdido = [x for x in g["ln"] if comp2[x] != M_c]
        en_L = True
    tam_perdidos = [tam2[comp2[x]] for x in perdido]
    max_perdido = max(tam_perdidos, default=0)
    c2 = max([t for t in tam_perdidos if t >= 2], default=0)
    salida, grado = condensacion(g["ln"], aL, comp2, n2, k_e)
    fuentes = sum(1 for c in range(n2) if grado[c] == 0)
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
    return {"lam": n2, "cadena": cadena and len(orden) == n2, "M": M_sz,
            "en_L": en_L, "dc": len(perdido), "C2": c2,
            "max_perdido": max_perdido, "relay": c2 > 0,
            "fuentes": fuentes,
            "sumideros": sum(1 for c in range(n2) if not salida[c])}
