"""Teorema del minimo: ningun corte sin cadena tiene `lambda <= 3`.

Este control no mide un invariante nuevo del instrumento: explica **por que** el
`0/6,775` de `control_lam4.py` no era una sorpresa sino una obligacion estructural.

Enunciado. Si la condensacion `D` de `L - e` es un DAG de `k` nodos y `D + e` (la
condensacion mas la imagen del arco `e`, es decir `[u] -> [v]`) es fuertemente conexo,
entonces `k <= 3` obliga a que `D` sea una cadena. Luego

    corte sin cadena  =>  lambda >= 4

y el minimo `lambda = 4` es alcanzable (24 testigos en `n = 4`).

Prueba por casos, con el censo exhaustivo como respaldo:

- `k = 1`: una sola SCC, la condensacion trivial es cadena.
- `k = 2`: el unico cierre con un arco es el 2-ciclo, y el DAG de 2 nodos con un
  arco es un camino (cadena). Con cero arcos, `D + e` no puede ser fuerte.
- `k = 3`: `D + e` fuerte exige un ciclo que toque los 3 nodos, o sea un camino de
  dos arcos (cadena) cerrado por `e`. Cualquier otra forma deja dos fuentes o dos
  sumideros, y un solo arco no arregla ambas cosas sin crear un 2-ciclo.
- `k = 4`: aparece el primer testigo; el minimo es el diamante
  `0->1, 0->2, 1->3, 2->3` cerrado con `3->0`.

Tres censos, todos exactos y sin `float`:

1. Digrafos fuertemente conexos hasta `n = 4`: todos sus cortes `(L, e)`.
2. Abstracto: todo DAG de `k <= 5` nodos mas un arco que lo vuelva fuerte.
3. Corpus: los 6,775 cortes de T3, wheels y PyPI (`control_lam4.json`).

El censo 3 se **recalcula** aqui y se contrasta con `control_lam4.json`; si no
coincide, aborta. Sin red, sin reloj, sin rutas absolutas en la salida.
"""
import hashlib
import itertools
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from marco import Abs, aristas_de, cargar_familia, cortes_de_paquete, familias, _rel  # noqa: E402

CONTROL = "control_lam4.json"


# ---------------------------------------------------------------- aritmetica


def d6(x):
    """Trunca a 6 decimales (sin redondear, sin float)."""
    q, _ = divmod(x.numerator * 10 ** 6, x.denominator)
    return f"{q // 10 ** 6}.{q % 10 ** 6:06d}"


def exacta(x):
    return f"{x.numerator}/{x.denominator}"


def hiper_le(N, K, n, k):
    return sum(Fraction(math.comb(K, i) * math.comb(N - K, n - i), math.comb(N, n))
               for i in range(max(0, n - (N - K)), k + 1))


def hiper_ge(N, K, n, k):
    return sum(Fraction(math.comb(K, i) * math.comb(N - K, n - i), math.comb(N, n))
               for i in range(k, min(K, n) + 1))


# ------------------------------------------------------- digrafos pequenos


def alcanza(k, arcos):
    """Cierre transitivo por Floyd-Warshall sobre booleanos."""
    m = [[False] * k for _ in range(k)]
    for i in range(k):
        m[i][i] = True
    for u, v in arcos:
        m[u][v] = True
    for x in range(k):
        fila = m[x]
        for i in range(k):
            if m[i][x]:
                mi = m[i]
                for j in range(k):
                    if fila[j]:
                        mi[j] = True
    return m


def comps(k, arcos):
    m = alcanza(k, arcos)
    vistos = set()
    clases = []
    for i in range(k):
        if i in vistos:
            continue
        c = [j for j in range(k) if m[i][j] and m[j][i]]
        vistos.update(c)
        clases.append(c)
    return clases, m


def fuerte(k, arcos):
    _, m = comps(k, arcos)
    return all(m[0][j] for j in range(k)) and all(m[j][0] for j in range(k))


def cadena_cond(k, arcos):
    """Condensacion: exactamente una fuente libre en cada paso."""
    clases, m = comps(k, arcos)
    ent = [set() for _ in clases]
    for a in range(len(clases)):
        for b in range(len(clases)):
            if a != b and any(m[x][y] for x in clases[a] for y in clases[b]):
                ent[b].add(a)
    vivo = list(range(len(clases)))
    orden = 0
    while vivo:
        fuentes = [c for c in vivo if not (ent[c] & set(vivo))]
        if len(fuentes) != 1:
            return False
        vivo.remove(fuentes[0])
        orden += 1
    return orden == len(clases)


def censo_digrafos(n):
    """Todos los cortes (L, e) de los digrafos fuertemente conexos de n nodos."""
    pares = [(u, v) for u in range(n) for v in range(n) if u != v]
    res = {"cortes": 0, "lam4_con_cadena": 0, "lam4_sin_cadena": 0,
           "sin_cadena_lam_menor_4": 0}
    for r in range(len(pares) + 1):
        for sub in itertools.combinations(pares, r):
            if not fuerte(n, sub):
                continue
            for e in sub:
                resto = [a for a in sub if a != e]
                clases, _ = comps(n, resto)
                lam = len(clases)
                sc = not cadena_cond(n, resto)
                res["cortes"] += 1
                if lam == 4:
                    res["lam4_sin_cadena" if sc else "lam4_con_cadena"] += 1
                if sc and lam < 4:
                    res["sin_cadena_lam_menor_4"] += 1
    return res


def abstracto(k):
    """DAG de k nodos + un arco e, tal que D + e sea fuertemente conexo."""
    pares = [(u, v) for u in range(k) for v in range(k) if u != v]
    pares_n = 0
    no_cadena = 0
    testigo = None
    for r in range(len(pares) + 1):
        for sub in itertools.combinations(pares, r):
            if not cadena_o_aciclico(k, sub):
                continue
            conj = set(sub)
            fuentes = [c for c in range(k) if not any(v == c for (_, v) in sub)]
            sumideros = [c for c in range(k) if not any(u == c for (u, _) in sub)]
            # e debe entrar a la unica fuente y salir del unico sumidero
            if len(fuentes) != 1 or len(sumideros) != 1:
                continue
            e = (sumideros[0], fuentes[0])
            if e in conj:
                continue
            if not fuerte(k, list(sub) + [e]):
                continue
            pares_n += 1
            if not cadena_cond(k, sub):
                no_cadena += 1
                if testigo is None:
                    testigo = {"dag": [f"{u}->{v}" for u, v in sub], "e": f"{e[0]}->{e[1]}"}
    return {"pares": pares_n, "no_cadena": no_cadena, "testigo": testigo}


def cadena_o_aciclico(k, arcos):
    """True si `arcos` es aciclico (la condensacion D de L - e lo es)."""
    adj = [[] for _ in range(k)]
    grado = [0] * k
    for u, v in arcos:
        adj[u].append(v)
        grado[v] += 1
    pila = [c for c in range(k) if grado[c] == 0]
    vistos = 0
    while pila:
        x = pila.pop()
        vistos += 1
        for y in adj[x]:
            grado[y] -= 1
            if grado[y] == 0:
                pila.append(y)
    return vistos == k


# ------------------------------------------------------------------ corpus


def corpus():
    fam = {}
    acum = {"cortes": 0, "sin_cadena": 0, "lam4_sin_cadena": 0, "menor4": 0}
    for nombre in familias():
        bruto, _, _ = cargar_familia(nombre)
        fila = {"cortes": 0, "sin_cadena": 0, "lam4_sin_cadena": 0,
                "sin_cadena_lam_menor_4": 0, "lam_min_sin_cadena": None,
                "lam_mediana_sin_cadena": None}
        lams = {}
        for pkg, p in sorted(bruto["paquetes"].items()):
            cortes, _, _ = cortes_de_paquete(p["nodos"], aristas_de(p), Abs(2))
            for x in cortes:
                fila["cortes"] += 1
                if x["cadena"]:
                    continue
                fila["sin_cadena"] += 1
                lams[x["lam"]] = lams.get(x["lam"], 0) + 1
                if x["lam"] == 4:
                    fila["lam4_sin_cadena"] += 1
                if x["lam"] < 4:
                    fila["sin_cadena_lam_menor_4"] += 1
        if lams:
            n = fila["sin_cadena"]
            orden = sorted(lams)
            fila["lam_min_sin_cadena"] = orden[0]
            acumulado = 0
            for lam in orden:
                acumulado += lams[lam]
                if acumulado * 2 >= n:
                    fila["lam_mediana_sin_cadena"] = lam
                    break
        fam[nombre] = fila
        for k in ("cortes", "sin_cadena", "lam4_sin_cadena"):
            acum[k] += fila[k]
        acum["menor4"] += fila["sin_cadena_lam_menor_4"]
        print(f"{nombre:10s} cortes {fila['cortes']:5d}  sin cadena {fila['sin_cadena']:4d}"
              f"  lam<4 {fila['sin_cadena_lam_menor_4']}  lam=4 {fila['lam4_sin_cadena']:3d}"
              f"  min {fila['lam_min_sin_cadena']}", flush=True)
    return fam, acum


def contrastes(fam):
    """La tasa de cortes sin cadena, con nulo exacto entre familias."""
    t3, py = fam["T3"], fam["wheels_29"]
    pypi = fam["pypi_90"]
    a, na = t3["sin_cadena"], t3["cortes"]
    b, nb = py["sin_cadena"] + pypi["sin_cadena"], py["cortes"] + pypi["cortes"]
    N = na + nb
    ge = hiper_ge(N, a + b, na, a)
    le = hiper_le(N, a + b, na, a)
    salida = {"tasa_sin_cadena": {}, "T3_vs_python": {}}
    for nombre, f in fam.items():
        salida["tasa_sin_cadena"][nombre] = {
            "sin_cadena": f["sin_cadena"], "cortes": f["cortes"],
            "tasa": d6(Fraction(f["sin_cadena"], f["cortes"]))}
    salida["T3_vs_python"] = {
        "T3": f"{a}/{na}", "python": f"{b}/{nb}",
        "p_ge_exacta": exacta(ge), "p_ge": d6(ge),
        "p_le_exacta": exacta(le), "p_le": d6(le)}
    return salida


def control_cruzado(fam, acum):
    ruta = AQUI / CONTROL
    if not ruta.exists():
        return {"control": CONTROL, "estado": "ausente", "coincide": False}
    previo = json.loads(ruta.read_text(encoding="utf-8"))
    fallos = []
    for nombre, f in fam.items():
        p = previo["familias"][nombre]
        for campo in ("cortes", "sin_cadena", "lam4_sin_cadena"):
            if p[campo] != f[campo]:
                fallos.append(f"{nombre}.{campo}: {p[campo]} != {f[campo]}")
    a = previo["agregado"]
    for campo in ("cortes", "sin_cadena", "lam4_sin_cadena"):
        local = {"cortes": acum["cortes"], "sin_cadena": acum["sin_cadena"],
                 "lam4_sin_cadena": acum["lam4_sin_cadena"]}[campo]
        if a[campo] != local:
            fallos.append(f"agregado.{campo}: {a[campo]} != {local}")
    return {"control": CONTROL, "coincide": not fallos, "fallos": fallos}


def medir():
    salida = {
        "experimento": "teorema del minimo: lambda <= 3 obliga a cadena",
        "sha256_script": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "enunciado": ("si D = condensacion de L - e es un DAG de k nodos y D + e es "
                      "fuertemente conexo, entonces k <= 3 implica que D es una cadena; "
                      "luego corte sin cadena => lambda >= 4, y lambda = 4 es alcanzable"),
        "definicion": ("corte sin cadena = la condensacion de L - e no es una cadena "
                       "(mas de una fuente libre en algun paso). Misma definicion que "
                       "control_lam4.py y geometria.py."),
        "compuerta": Abs(2).etiqueta(),
        "fuentes": {f: {k: (_rel(v) if isinstance(v, Path) else v) for k, v in d.items()}
                    for f, d in familias().items()},
        "censo_digrafos": {},
        "abstracto": {},
        "corpus": {},
    }
    for n in (2, 3, 4):
        c = censo_digrafos(n)
        salida["censo_digrafos"][str(n)] = c
        print(f"censo n={n}: cortes {c['cortes']:5d}  lam4 con {c['lam4_con_cadena']:3d}"
              f"  sin {c['lam4_sin_cadena']:3d}  lam<4 sin {c['sin_cadena_lam_menor_4']}",
              flush=True)

    for k in (2, 3, 4, 5):
        a = abstracto(k)
        salida["abstracto"][str(k)] = a
        print(f"abstracto k={k}: pares {a['pares']:6d}  no cadena {a['no_cadena']:5d}",
              flush=True)

    menor_con_sin = [k for k in (2, 3, 4, 5)
                     if salida["abstracto"][str(k)]["no_cadena"] > 0]
    salida["primer_k_sin_cadena"] = menor_con_sin[0] if menor_con_sin else None
    salida["censo_lam_menor_4"] = sum(
        v["sin_cadena_lam_menor_4"] for v in salida["censo_digrafos"].values())

    fam, acum = corpus()
    salida["corpus"]["familias"] = fam
    salida["corpus"]["agregado"] = {
        "cortes": acum["cortes"], "sin_cadena": acum["sin_cadena"],
        "lam4_sin_cadena": acum["lam4_sin_cadena"],
        "sin_cadena_lam_menor_4": acum["menor4"]}
    salida["corpus"]["contrastes"] = contrastes(fam)

    cruzado = control_cruzado(fam, acum)
    salida["control_cruzado"] = cruzado
    print(f"\ncontrol cruzado con {CONTROL}: "
          f"{'coincide' if cruzado['coincide'] else 'NO COINCIDE'}", flush=True)
    if not cruzado["coincide"]:
        for f in cruzado.get("fallos", []):
            print(f"  fallo: {f}", flush=True)
        return 1

    texto = json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n"
    (AQUI / "teorema_diamante.json").write_text(texto, encoding="utf-8")
    print("-> teorema_diamante.json", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(medir())
