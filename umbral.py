#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Experimento de compuerta (corte M1): ?es T2 una medida o un umbral?

T2 = doblar TODO `G` (satelites mutuos v <-> v~tw para todo vertice). El corte
T3 midio que T2 destruye el 96.6 % de los bits de relevo y lo atribuyo al umbral
absoluto `|C| >= 2`. Este script convierte esa atribucion en un test:

  --calibrar  exige que `marco.desglose(..., Abs(2))` reproduzca los sellados
              (408 cortes de T3 + 5,780 de wheels + 587 de PyPI) campo a campo.
  --medir     corre la misma medida bajo una familia de compuertas
              (Abs(1..5), Rel(tau) para tau decreciente) y cuenta, para cada
              una, cuantos campos cambian al doblar TODO el grafo.
              Incluye el certificado de equivarianza SCC (los 149 paquetes).

Prediccion registrada antes de medir (UMBRAL_RELATIVO.md §2):

  * compuerta homogenea de grado 0 (`|C| >= 1`, `|C| >= ceil(tau|L|)`):
    T2 es exactamente equivariante -> los siete INVARIANTES (lam, cadena,
    fuentes, sumideros, relay, regimen, lado) no cambian en ninguna fila, y los
    cuatro ESCALARES (M, dc, C2, max_perdido) se doblan exactamente.
  * compuerta no homogenea (`|C| >= k`, k >= 2): solo pueden romperse las filas
    donde algun bloque con `tam < k <= 2*tam` (interno o externo) es promovido
    por el doblado. Sin promocion, ni un invariante cambia y el doblado es exacto.

Sin red, sin float, sin reloj. Salida: `umbral_relativo.json`.
"""
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from exacto import d2  # noqa: E402  (se usa en el informe textual)
from marco import (Abs, Rel, aristas_de, cargar_familia, cortes_de_paquete,  # noqa: E402
                   desglose, doblado, familias, preparar, _rel)

# campos que el doblado NO puede mover bajo compuerta homogenea
INVARIANTES = ("lam", "cadena", "fuentes", "sumideros", "relay", "regimen", "lado")
# campos que el doblado debe multiplicar por exactamente 2 bajo compuerta homogenea
ESCALARES = ("M", "dc", "C2", "max_perdido")

# contraste con los sellados (nombre propio -> nombre en el JSON sellado)
SELLO_T3 = [("lam", "lam"), ("cadena", "cadena"), ("fuentes", "fuentes"),
            ("sumideros", "sumideros"), ("M", "M"), ("dc", "dc"),
            ("C2", "C2"), ("max_perdido", "max_perdido"),
            ("relay", "relay"), ("terminal", "terminal"), ("lado", "lado"),
            ("exilio", "exilio"), ("regimen", "regimen"),
            ("n_gordos", "n_gordos"), ("gordos", "gordos")]
SELLO_OTROS = [("M", "M"), ("dc", "dc"), ("C2", "C2_size"),
               ("lado", "lado"), ("terminal", "terminal")]

COMPUERTAS = ([Abs(1), Abs(2), Abs(3), Abs(4), Abs(5)]
              + [Rel(t) for t in (Fraction(1, 100), Fraction(1, 50),
                                  Fraction(1, 40), Fraction(1, 25),
                                  Fraction(1, 20), Fraction(1, 10),
                                  Fraction(1, 8), Fraction(1, 5),
                                  Fraction(1, 4), Fraction(1, 3),
                                  Fraction(1, 2))])


# ------------------------------------------------------------------ calibracion
def calibrar() -> int:
    fallos = 0
    print("== calibracion de `desglose(..., Abs(2))` contra los sellados")

    datos, medido, _ = cargar_familia("T3")
    ref = {(c["pkg"], c["u"], c["v"]): c for c in medido["cortes"]}
    disc, vistos, n = Counter(), set(), 0
    for pkg, p in sorted(datos["paquetes"].items()):
        filas, _, _ = cortes_de_paquete(p["nodos"], aristas_de(p), Abs(2))
        for m in filas:
            clave = (pkg, m["u"], m["v"])
            vistos.add(clave)
            row = ref.get(clave)
            if row is None:
                disc["sin_fila_sellada"] += 1
                continue
            n += 1
            for campo, sello in SELLO_T3:
                if m[campo] != row[sello]:
                    disc[campo] += 1
    disc["puente_no_reproducido"] = len(set(ref) - vistos)
    print(f"  T3       cortes={n:5d}  discrepancias: "
          f"{ {k: v for k, v in disc.items() if v} or 'NINGUNA'}")
    fallos += sum(disc.values())

    for fam in ("wheels_29", "pypi_90"):
        datos, sellado, f = cargar_familia(fam)
        anid = f["anidado"]
        disc, n = Counter(), 0
        for pkg, p in sorted(datos["paquetes"].items()):
            filas, _, _ = cortes_de_paquete(p["nodos"], aristas_de(p), Abs(2))
            bruto = sellado["paquetes"][pkg]
            refs = bruto["relevo"]["puentes"] if anid else bruto["puentes"]
            por_clave = {(r["u"], r["v"]): r for r in refs}
            vistos = set()
            for m in filas:
                clave = (m["u"], m["v"])
                vistos.add(clave)
                row = por_clave.get(clave)
                if row is None:
                    disc["sin_fila_sellada"] += 1
                    continue
                n += 1
                for campo, sello in SELLO_OTROS:
                    if m[campo] != row[sello]:
                        disc[campo] += 1
            disc["puente_no_reproducido"] += len(set(por_clave) - vistos)
        print(f"  {fam:8s} cortes={n:5d}  discrepancias: "
              f"{ {k: v for k, v in disc.items() if v} or 'NINGUNA'}")
        fallos += sum(disc.values())

    print(f"\nCALIBRACION: {'VERDE' if fallos == 0 else 'ROJA'} ({fallos} fallos)")
    return 0 if fallos == 0 else 1


# ------------------------------------------------------------------ estructura
def _adj(nodos, aristas):
    from collections import defaultdict
    idx = {n: i for i, n in enumerate(nodos)}
    adj = defaultdict(list)
    for k, (a, b) in enumerate(aristas):
        adj[idx[a]].append((idx[b], k))
    return adj, idx


def certificado_equivarianza():
    """T2 duplica cada SCC y conserva la condensacion (los 149 paquetes).

    Es la hipotesis del teorema, comprobada sin usar el teorema: particion de
    SCC de G y de G' (= doblar TODO), biyeccion C -> C + sat(C), tamanos
    exactamente dobles y mismas aristas entre bloques.
    """
    from geometria import scc_ids
    total = {"paquetes": 0, "nodos": 0, "scc": 0}
    fallos = Counter()
    for fam in ("T3", "wheels_29", "pypi_90"):
        datos, _, _ = cargar_familia(fam)
        for pkg, p in sorted(datos["paquetes"].items()):
            nodos, aristas = p["nodos"], aristas_de(p)
            n0 = len(nodos)
            adj, idx = _adj(nodos, aristas)
            comp, nc = scc_ids(range(n0), adj)

            n2n, a2 = doblado(nodos, aristas, list(range(n0)))
            adj2, idx2 = _adj(n2n, a2)
            comp2, nc2 = scc_ids(range(len(n2n)), adj2)

            for i in range(n0):
                if comp2[i] != comp2[i + n0]:
                    fallos["satelite_fuera_de_bloque"] += 1
            imagen = {}
            for i in range(n0):
                imagen.setdefault(comp[i], set()).add(comp2[i])
            for c, ims in imagen.items():
                if len(ims) != 1:
                    fallos["bloque_dividido"] += 1
            tam0 = Counter(comp.values())
            tam2 = Counter(comp2.values())
            img = {}
            for c, ims in imagen.items():
                if len(ims) != 1:
                    continue
                img[c] = next(iter(ims))
                if tam2[img[c]] != 2 * tam0[c]:
                    fallos["tamano_no_doblado"] += 1
            if nc2 != nc or len(img) != nc:
                fallos["cuenta_bloques"] += 1

            ar0 = {(comp[a], comp[b]) for a, b in
                   ((idx[a], idx[b]) for a, b in aristas) if comp[a] != comp[b]}
            ar2 = {(comp2[idx2[a]], comp2[idx2[b]]) for a, b in a2
                   if comp2[idx2[a]] != comp2[idx2[b]]}
            if {(img[a], img[b]) for a, b in ar0} != ar2:
                fallos["condensacion_no_isomorfa"] += 1

            total["paquetes"] += 1
            total["nodos"] += n0
            total["scc"] += nc
    return {"paquetes": total["paquetes"], "nodos": total["nodos"],
            "scc": total["scc"], "fallos": dict(fallos) or "NINGUNO",
            "veredicto": "VERDE" if not fallos else "ROJO"}


# ------------------------------------------------------------------ experimento
def preparar_familia(nombre, modo="G"):
    """modo G = T2 (satelites en todo G); modo L = T1 (solo en L)."""
    datos, _, _ = cargar_familia(nombre)
    paquetes = []
    for pkg, p in sorted(datos["paquetes"].items()):
        nodos, aristas = p["nodos"], aristas_de(p)
        filas, g1, aL1 = cortes_de_paquete(nodos, aristas, Abs(2))
        cuales = list(range(len(nodos))) if modo == "G" else list(g1["ln"])
        nodos2, aristas2 = doblado(nodos, aristas, cuales)
        g2, aL2 = preparar(nodos2, aristas2)
        paquetes.append({"pkg": pkg, "nodos": nodos, "pares":
                         [(m["u"], m["v"]) for m in filas],
                         "g1": g1, "aL1": aL1,
                         "nodos2": nodos2, "g2": g2, "aL2": aL2})
    return paquetes


def medir_compuerta(paquetes, gate):
    inv, esc = Counter(), Counter()
    total = firma_inv = firma_esc = 0
    for paq in paquetes:
        for (u, v) in paq["pares"]:
            b = desglose(paq["g1"], paq["aL1"], paq["nodos"], u, v, gate)
            d = desglose(paq["g2"], paq["aL2"], paq["nodos2"], u, v, gate)
            total += 1
            toca_inv = toca_esc = False
            for campo in INVARIANTES:
                if d[campo] != b[campo]:
                    inv[campo] += 1
                    toca_inv = True
            for campo in ESCALARES:
                if d[campo] != 2 * b[campo]:
                    esc[campo] += 1
                    toca_esc = True
            firma_inv += int(toca_inv)
            firma_esc += int(toca_esc)
    return {"cortes": total,
            "invariantes": {c: inv[c] for c in INVARIANTES},
            "firma_invariante": firma_inv,
            "escala": {c: esc[c] for c in ESCALARES},
            "firma_escala": firma_esc}


def diagnostico_promocion(paquetes):
    """Abs(2): cuantos cortes tienen un bloque unitario y como se rompen.

    Promocion = bloque de `L-e` con tam=1 (pasa a 2) o SCC externa con tam=1
    (pasa a 2). Se cuenta cuantos cortes contienen al menos uno y, entre los
    que se rompen, los testigos: transiciones de `relay`, `regimen` y `lado`.
    La implicacion `sin promocion -> sin cambio` se comprueba, pero en este
    corpus es vacua (todos los cortes tienen una SCC externa unitaria); por eso
    el control real es la fila homogenea de la tabla §5, no este diagnostico.
    """
    gate = Abs(2)
    total = con_unit = con_unit_int = con_unit_ext = 0
    rotas = sin_promocion = 0
    campos = Counter()
    escala = Counter()
    relay = Counter()
    regimen = Counter()
    lado = Counter()
    for paq in paquetes:
        g1, aL1 = paq["g1"], paq["aL1"]
        for (u, v) in paq["pares"]:
            b = desglose(g1, aL1, paq["nodos"], u, v, gate)
            d = desglose(paq["g2"], paq["aL2"], paq["nodos2"], u, v, gate)
            int1 = sum(1 for t in b["perfil"] if t == 1)
            ext1 = sum(1 for c in range(len(g1["tam"]))
                       if c != g1["L"] and g1["tam"][c] == 1)
            total += 1
            con_unit_int += int(int1 > 0)
            con_unit_ext += int(ext1 > 0)
            con_unit += int(int1 + ext1 > 0)
            roto_inv = [c for c in INVARIANTES if d[c] != b[c]]
            roto_esc = [c for c in ESCALARES if d[c] != 2 * b[c]]
            if not roto_inv and not roto_esc:
                continue
            rotas += 1
            if not (int1 + ext1):
                sin_promocion += 1
            for c in roto_inv:
                campos[c] += 1
            for c in roto_esc:
                escala[c] += 1
            if d["relay"] != b["relay"]:
                relay[f"{int(b['relay'])}->{int(d['relay'])}"] += 1
            if d["regimen"] != b["regimen"]:
                regimen[f"{b['regimen']}->{d['regimen']}"] += 1
            if d["lado"] != b["lado"]:
                lado[f"{b['lado']}->{d['lado']}"] += 1
    return {"cortes": total,
            "con_bloque_unitario": con_unit,
            "con_bloque_unitario_interno": con_unit_int,
            "con_bloque_unitario_externo": con_unit_ext,
            "rotas": rotas,
            "rotas_por_campo": dict(campos),
            "escala_por_campo": dict(escala),
            "relay": dict(relay),
            "regimen": dict(regimen),
            "lado": dict(lado),
            "rotas_sin_promocion": sin_promocion,
            "implicacion_sin_promocion_sin_cambio": sin_promocion == 0}


def medir() -> int:
    salida = {"experimento": "T2 bajo compuerta parametrizable",
              "definicion_T2": "satelites mutuos v<->v~tw para TODO v de G",
              "prediccion": {"homogenea": ("7 invariantes intactos y 4 "
                                           "escalares exactamente dobles"),
                             "absoluta_k>=2": "solo cambia donde hay promocion"},
              "fuentes": {fam: {k: (_rel(v) if isinstance(v, Path) else v)
                                for k, v in f.items()}
                          for fam, f in familias().items()},
              "compuertas": [], "estructura": certificado_equivarianza()}
    print(f"estructura: {salida['estructura']}", flush=True)

    datos = {fam: preparar_familia(fam) for fam in familias()}
    for fam, paqs in datos.items():
        print(f"{fam}: {len(paqs)} paquetes, "
              f"{sum(len(p['pares']) for p in paqs)} cortes", flush=True)

    for gate in COMPUERTAS:
        fila = {"compuerta": gate.etiqueta(), **gate.json(),
                "por_familia": {}, "total": {}}
        tot_inv = Counter()
        tot_esc = Counter()
        tot_cortes = tot_inv_n = tot_esc_n = 0
        for fam, paqs in datos.items():
            r = medir_compuerta(paqs, gate)
            fila["por_familia"][fam] = r
            tot_inv.update(r["invariantes"])
            tot_esc.update(r["escala"])
            tot_cortes += r["cortes"]
            tot_inv_n += r["firma_invariante"]
            tot_esc_n += r["firma_escala"]
        fila["total"] = {"cortes": tot_cortes,
                         "firma_invariante": tot_inv_n,
                         "firma_escala": tot_esc_n,
                         "invariantes": {c: tot_inv[c] for c in INVARIANTES},
                         "escala": {c: tot_esc[c] for c in ESCALARES}}
        salida["compuertas"].append(fila)
        t = fila["total"]
        print(f"  {gate.etiqueta():24s} cortes={t['cortes']:5d} "
              f"inv={t['firma_invariante']:5d} relay={t['invariantes']['relay']:5d} "
              f"regimen={t['invariantes']['regimen']:5d} "
              f"lado={t['invariantes']['lado']:5d} "
              f"esc={t['firma_escala']:5d}", flush=True)

    salida["diagnostico_Abs2"] = {fam: diagnostico_promocion(paqs)
                                  for fam, paqs in datos.items()}

    # T1 (doblar solo L) bajo las mismas compuertas: si el 100 % de relevo de
    # P5 tambien es forzado por |C|>=2, aqui tiene que moverse.
    t1 = preparar_familia("T3", "L")
    salida["T1_bajo_compuerta"] = []
    for gate in COMPUERTAS:
        r = medir_compuerta(t1, gate)
        salida["T1_bajo_compuerta"].append({"compuerta": gate.etiqueta(),
                                            **gate.json(), **r})
        print(f"  T1 {gate.etiqueta():22s} relay_cambia="
              f"{r['invariantes']['relay']:4d} inv={r['firma_invariante']:4d} "
              f"esc={r['firma_escala']:4d}", flush=True)
    (AQUI / "umbral_relativo.json").write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print("\n-> umbral_relativo.json")
    return 0


if __name__ == "__main__":
    if "--calibrar" in sys.argv:
        sys.exit(calibrar())
    if "--medir" in sys.argv:
        sys.exit(medir())
    print(__doc__)
    sys.exit(2)
