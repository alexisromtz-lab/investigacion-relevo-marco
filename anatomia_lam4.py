#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Anatomia de los cortes `lambda = 4` (corte M1.4).

`control_lam4.py` conto cuantos cortes con `lambda = 4` hay y con que `cadena`;
este script mira **que forma tienen** dentro de `Cond(L - e)` y **como se reparten
los cuatro bloques**, en las tres familias selladas.

Para cada corte con `lambda = 4` se reconstruye la condensacion de `L - e` con el
mismo instrumento (`marco.cortes_de_paquete` + `geometria.scc_ids/condensacion`):

  - `0` es la fuente unica `[v]` y `3` el sumidero unico `[u]` (lema del puente);
  - si la condensacion es cadena, `1` y `2` siguen el orden topologico unico;
  - si no es cadena (diamante), los dos bloques intermedios son simetricos: se
    elige el etiquetado que minimiza el vector de aristas y, en empate, el que
    ordena los tamanos de menor a mayor.

La forma se escribe como lista de aristas etiquetadas (`0->1,0->2,...`) y los
tamanos como tupla `(s0,s1,s2,s3)`. Se separan `sin cadena` (los 47 de Python: 44
wheels + 3 PyPI) y `con cadena` (los 8 de T3 y 68 de Python: 53 wheels + 15 PyPI).

El recuento se contrasta campo a campo con `control_lam4.json` (aborta si no
coincide). Sin red, sin `float`, sin reloj; rutas relativas en el JSON.
"""
import hashlib
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from geometria import condensacion, scc_ids  # noqa: E402
from marco import Abs, _rel, aristas_de, cargar_familia, cortes_de_paquete, familias  # noqa: E402

CONTROL = "control_lam4.json"


def _mediana_lower(valores):
    if not valores:
        return None
    orden = sorted(valores)
    n = len(orden)
    acum = 0
    for x in orden:
        acum += 1
        if acum * 2 >= n:
            return x
    return orden[-1]


def topo_unico(n, arcos):
    """Devuelve (es_cadena, orden_topologico) de un DAG de n bloques."""
    adj = [[] for _ in range(n)]
    indeg = [0] * n
    for a, b in arcos:
        adj[a].append(b)
        indeg[b] += 1
    for a in range(n):
        adj[a].sort()
    libres = sorted(c for c in range(n) if indeg[c] == 0)
    orden = []
    cadena = True
    while libres:
        if len(libres) > 1:
            cadena = False
        c = libres.pop(0)
        orden.append(c)
        for d in adj[c]:
            indeg[d] -= 1
            if indeg[d] == 0:
                libres.append(d)
                libres.sort()
    return cadena and len(orden) == n, orden


def forma_de_corte(g, aL, fila):
    """Forma canonica y tamanos de bloque de un corte con `lam == 4`."""
    u, v = fila["u"], fila["v"]
    iu, iv = g["idx"][u], g["idx"][v]
    k_e = next(k for y, k in g["adj"][iu] if y == iv)
    ln = g["ln"]
    comp2, n2 = scc_ids(ln, aL, salto=k_e)
    if n2 != 4 or fila["lam"] != 4:
        raise AssertionError("corte no tiene lambda = 4")
    tam2 = [0] * n2
    for x in ln:
        tam2[comp2[x]] += 1
    salida, grado = condensacion(ln, aL, comp2, n2, k_e)
    arcos = {(a, b) for a in range(n2) for b in salida[a]}
    fuentes = [c for c in range(n2) if grado[c] == 0]
    sumideros = [c for c in range(n2) if not salida[c]]
    fuente, sumidero = comp2[iv], comp2[iu]
    if fuentes != [fuente] or sumideros != [sumidero]:
        raise AssertionError("fuente/sumidero no coinciden con el lema")
    cadena, orden = topo_unico(n2, arcos)
    if cadena != fila["cadena"]:
        raise AssertionError("cadena no coincide con el instrumento")
    medios = [c for c in range(n2) if c not in (fuente, sumidero)]
    if cadena:
        etiqueta = {c: i for i, c in enumerate(orden)}
        aristas = tuple(sorted((etiqueta[a], etiqueta[b]) for a, b in arcos))
        tamanos = tuple(tam2[c] for c in orden)
    else:
        candidatos = []
        for perm in ((medios[0], medios[1]), (medios[1], medios[0])):
            etiqueta = {fuente: 0, perm[0]: 1, perm[1]: 2, sumidero: 3}
            aristas = tuple(sorted((etiqueta[a], etiqueta[b]) for a, b in arcos))
            tamanos = (tam2[fuente], tam2[perm[0]], tam2[perm[1]], tam2[sumidero])
            candidatos.append((aristas, tamanos))
        candidatos.sort()
        aristas, tamanos = candidatos[0]
    forma = ",".join(f"{a}->{b}" for a, b in aristas)
    return forma, list(tamanos), cadena


def nuevo_acum():
    return {"cortes": 0, "Ls": [], "formas": {}, "por_paquete": {}}


def registrar(acum, forma, cadena, tamanos, pkg, n_pkg):
    acum["cortes"] += 1
    acum["Ls"].append(n_pkg)
    acum["por_paquete"][pkg] = acum["por_paquete"].get(pkg, 0) + 1
    if forma not in acum["formas"]:
        acum["formas"][forma] = {
            "aristas": forma.split(","), "cadena": cadena, "cuenta": 0,
            "tamanos": {}, "Ls": [], "pp": {},
        }
    f = acum["formas"][forma]
    f["cuenta"] += 1
    f["Ls"].append(n_pkg)
    f["pp"][pkg] = f["pp"].get(pkg, 0) + 1
    clave = ",".join(str(x) for x in tamanos)
    f["tamanos"][clave] = f["tamanos"].get(clave, 0) + 1


def cerrar(acum):
    formas = {}
    for forma in sorted(acum["formas"]):
        f = acum["formas"][forma]
        orden_tam = sorted(f["tamanos"].items(), key=lambda t: (-t[1], t[0]))
        formas[forma] = {
            "aristas": f["aristas"],
            "cadena": f["cadena"],
            "cuenta": f["cuenta"],
            "rango_L": [min(f["Ls"]), max(f["Ls"])],
            "mediana_L": _mediana_lower(f["Ls"]),
            "tamanos": {k: f["tamanos"][k] for k in sorted(f["tamanos"])},
            "tamanos_dominantes": [{"tamanos": k, "cuenta": c}
                                   for k, c in orden_tam[:8]],
            "por_paquete": [{"paquete": p, "cuenta": c}
                            for p, c in sorted(f["pp"].items(),
                                               key=lambda t: (-t[1], t[0]))],
        }
    return {
        "cortes": acum["cortes"],
        "rango_L": ([min(acum["Ls"]), max(acum["Ls"])]
                    if acum["Ls"] else None),
        "mediana_L": _mediana_lower(acum["Ls"]),
        "formas": formas,
        "por_paquete": [{"paquete": p, "cuenta": c}
                        for p, c in sorted(acum["por_paquete"].items(),
                                           key=lambda t: (-t[1], t[0]))],
    }


def medir():
    salida = {
        "experimento": "anatomia de los cortes lambda = 4",
        "sha256_script": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "definicion": ("corte lambda = 4: Cond(L - e) tiene exactamente cuatro SCC. "
                       "0 = fuente [v], 3 = sumidero [u]; 1 y 2 = intermedios en orden "
                       "topologico si es cadena, o con el etiquetado canonico de "
                       "aristas si es diamante. tamanos = (s0,s1,s2,s3)."),
        "compuerta": Abs(2).etiqueta(),
        "fuentes": {f: {k: (_rel(v) if isinstance(v, Path) else v) for k, v in d.items()}
                    for f, d in familias().items()},
        "familias": {},
    }
    acum_sin = nuevo_acum()
    acum_con = nuevo_acum()

    for fam in familias():
        bruto, _, _ = cargar_familia(fam)
        res = {
            "paquetes": {},
            "resumen": {"paquetes": 0, "cortes": 0, "lam2": 0, "sin_cadena": 0,
                        "lam4_con_cadena": 0, "lam4_sin_cadena": 0},
            "lam4_sin_cadena": nuevo_acum(),
            "lam4_con_cadena": nuevo_acum(),
        }
        for pkg, p in sorted(bruto["paquetes"].items()):
            filas, g, aL = cortes_de_paquete(p["nodos"], aristas_de(p), Abs(2))
            c = {"n_L": len(g["ln"]),
                 "aristas_L": sum(len(v) for v in aL.values()),
                 "cortes": len(filas), "lam2": 0, "sin_cadena": 0,
                 "lam4_con_cadena": 0, "lam4_sin_cadena": 0}
            for fila in filas:
                c["lam2"] += int(fila["lam"] == 2)
                c["sin_cadena"] += int(not fila["cadena"])
                if fila["lam"] != 4:
                    continue
                forma, tamanos, cadena = forma_de_corte(g, aL, fila)
                if cadena:
                    c["lam4_con_cadena"] += 1
                    registrar(res["lam4_con_cadena"], forma, cadena, tamanos,
                              pkg, len(g["ln"]))
                    registrar(acum_con, forma, cadena, tamanos, pkg, len(g["ln"]))
                else:
                    c["lam4_sin_cadena"] += 1
                    registrar(res["lam4_sin_cadena"], forma, cadena, tamanos,
                              pkg, len(g["ln"]))
                    registrar(acum_sin, forma, cadena, tamanos, pkg, len(g["ln"]))
            res["paquetes"][pkg] = c
            for k in ("cortes", "lam2", "sin_cadena", "lam4_con_cadena",
                      "lam4_sin_cadena"):
                res["resumen"][k] += c[k]
            res["resumen"]["paquetes"] += 1
        res["lam4_sin_cadena"] = cerrar(res["lam4_sin_cadena"])
        res["lam4_con_cadena"] = cerrar(res["lam4_con_cadena"])
        res["lam4_total"] = (res["lam4_sin_cadena"]["cortes"]
                             + res["lam4_con_cadena"]["cortes"])
        salida["familias"][fam] = res
        print(f"{fam:10s} cortes {res['resumen']['cortes']:5d}  lam4 "
              f"{res['lam4_total']:3d}  sin {res['lam4_sin_cadena']['cortes']:3d}"
              f"  con {res['lam4_con_cadena']['cortes']:3d}", flush=True)

    salida["agregado"] = {
        "lam4_sin_cadena": cerrar(acum_sin),
        "lam4_con_cadena": cerrar(acum_con),
    }

    ruta = AQUI / CONTROL
    fallos = []
    if not ruta.exists():
        fallos.append(f"falta {CONTROL}")
    else:
        previo = json.loads(ruta.read_text(encoding="utf-8"))
        for fam in familias():
            p = previo["familias"][fam]
            r = salida["familias"][fam]["resumen"]
            for campo in ("cortes", "sin_cadena", "lam4_con_cadena",
                          "lam4_sin_cadena"):
                if p[campo] != r[campo]:
                    fallos.append(f"{fam}.{campo}: {p[campo]} != {r[campo]}")
        agreg = previo["agregado"]
        if agreg["lam4_sin_cadena"] != salida["agregado"]["lam4_sin_cadena"]["cortes"]:
            fallos.append("agregado.lam4_sin_cadena no coincide")
        if agreg["lam4_con_cadena"] != salida["agregado"]["lam4_con_cadena"]["cortes"]:
            fallos.append("agregado.lam4_con_cadena no coincide")
    salida["control_cruzado"] = {"control": CONTROL, "coincide": not fallos,
                                 "fallos": fallos}
    print(f"control cruzado con {CONTROL}: "
          f"{'coincide' if not fallos else 'NO COINCIDE'}", flush=True)
    if fallos:
        for f in fallos:
            print(f"  fallo: {f}", flush=True)
        return 1

    (AQUI / "anatomia_lam4.json").write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print("-> anatomia_lam4.json", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(medir())
