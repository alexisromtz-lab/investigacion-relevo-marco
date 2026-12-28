#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Las filas de T3 donde doblar sólo `L` (T1) rompe la equivarianza (corte M1).

T1 dobla `L` pero **no** el marco externo. Cada bloque de `L − e` pasa a
`C ∪ sat(C)` (doble y con la misma condensación), pero una SCC externa que competía
por `M` conserva su tamaño. Si la compuerta es homogénea, esa mezcla de escalas es lo
único que puede romper el doblado exacto: `M` puede cambiar de dueño entre un bloque
interno (que se dobla) y uno externo (que no).

Este script enumera esas filas, no las resume: sirve para decidir si el "100 % de
relevo" de P5 es identidad de la compuerta o propiedad del software.

Salida: `t1_fugas.json`. Sin red, sin float, sin reloj.
"""
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from marco import (Abs, Rel, aristas_de, cargar_familia, cortes_de_paquete,  # noqa: E402
                   desglose, doblado, preparar, _rel)

INVARIANTES = ("lam", "cadena", "fuentes", "sumideros", "relay", "regimen", "lado")
ESCALARES = ("M", "dc", "C2", "max_perdido")
COMPUERTAS = [Abs(1), Abs(2),
              Rel(Fraction(1, 100)), Rel(Fraction(1, 10)), Rel(Fraction(1, 2))]


def main():
    datos, _, fam = cargar_familia("T3")
    filas = []
    for pkg, p in sorted(datos["paquetes"].items()):
        nodos, aristas = p["nodos"], aristas_de(p)
        puentes, g1, aL1 = cortes_de_paquete(nodos, aristas, Abs(2))
        nodos2, aristas2 = doblado(nodos, aristas, list(g1["ln"]))
        g2, aL2 = preparar(nodos2, aristas2)
        for gate in COMPUERTAS:
            for m in puentes:
                u, v = m["u"], m["v"]
                b = desglose(g1, aL1, nodos, u, v, gate)
                d = desglose(g2, aL2, nodos2, u, v, gate)
                roto_inv = [c for c in INVARIANTES if d[c] != b[c]]
                roto_esc = [c for c in ESCALARES if d[c] != 2 * b[c]]
                if not roto_inv and not roto_esc:
                    continue
                filas.append({
                    "pkg": pkg, "u": u, "v": v, "compuerta": gate.etiqueta(),
                    "rompe_invariantes": roto_inv, "rompe_escala": roto_esc,
                    "L": len(g1["ln"]),
                    "base": {c: b[c] for c in INVARIANTES + ESCALARES},
                    "doblado": {c: d[c] for c in INVARIANTES + ESCALARES},
                    "externo_max_base": (g1["tam"][b["mo"]]
                                         if b["mo"] is not None else 0),
                    "M_base_externo": b["mo"] is not None
                                      and b["regimen"] == "exilio",
                    "M_doblado_externo": d["mo"] is not None
                                         and d["regimen"] == "exilio",
                })

    por_compuerta = Counter(f["compuerta"] for f in filas)
    resumen = {}
    for gate in COMPUERTAS:
        g = gate.etiqueta()
        en_gate = [f for f in filas if f["compuerta"] == g]
        campos, esc = Counter(), Counter()
        regimen, lado = Counter(), Counter()
        for fila in en_gate:
            campos.update(fila["rompe_invariantes"])
            esc.update(fila["rompe_escala"])
            regimen[f"{fila['base']['regimen']}->{fila['doblado']['regimen']}"] += 1
            lado[f"{fila['base']['lado']}->{fila['doblado']['lado']}"] += 1
        resumen[g] = {"filas": len(en_gate),
                      "campos": dict(campos), "escala": dict(esc),
                      "regimen": dict(regimen), "lado": dict(lado),
                      "pkgs": sorted({fila["pkg"] for fila in en_gate})}
    salida = {
        "definicion": "T1 = satelites mutuos v<->v~tw para todo v de L (no del marco)",
        "fuente": _rel(fam["grafos"]) if isinstance(fam["grafos"], Path) else fam,
        "compuertas": [gate.etiqueta() for gate in COMPUERTAS],
        "por_compuerta": dict(por_compuerta),
        "resumen": resumen,
        "filas": filas,
    }
    (AQUI / "t1_fugas.json").write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print(f"filas que rompen T1: {dict(por_compuerta)}")
    for fila in filas[:40]:
        print(f"  {fila['compuerta']:16s} {fila['pkg']:10s} "
              f"M {fila['base']['M']}->{fila['doblado']['M']} "
              f"(ext {fila['externo_max_base']}) regimen "
              f"{fila['base']['regimen']}->{fila['doblado']['regimen']} "
              f"lado {fila['base']['lado']}->{fila['doblado']['lado']} "
              f"inv={fila['rompe_invariantes']} esc={fila['rompe_escala']}")
    print("\n-> t1_fugas.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
