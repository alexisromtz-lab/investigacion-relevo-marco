#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Tasa base de `relay` por compuerta (corte M1, complemento de `umbral.py`).

`umbral.py` mide qué **rompe** el doblado. Este script mide lo otro: qué **dice** la
compuerta de partida. Si la tasa de relevo depende del umbral tanto como la
destrucción, entonces `relay` no es una propiedad del paquete: es una propiedad del
par (paquete, compuerta), y el indice de fragilidad no puede construirse sobre ella
sin fijar y justificar el umbral.

Salida: `tasa_relay.json`. Sin red, sin float, sin reloj.
"""
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from marco import (Abs, Rel, aristas_de, cargar_familia, cortes_de_paquete,  # noqa: E402
                   desglose, familias, preparar, _rel)

COMPUERTAS = ([Abs(1), Abs(2), Abs(3), Abs(4), Abs(5)]
              + [Rel(t) for t in (Fraction(1, 100), Fraction(1, 50),
                                  Fraction(1, 40), Fraction(1, 25),
                                  Fraction(1, 20), Fraction(1, 10),
                                  Fraction(1, 8), Fraction(1, 5),
                                  Fraction(1, 4), Fraction(1, 3),
                                  Fraction(1, 2))])


def medir():
    datos = {}
    for fam in familias():
        bruto, _, _ = cargar_familia(fam)
        paquetes = []
        for pkg, p in sorted(bruto["paquetes"].items()):
            nodos, aristas = p["nodos"], aristas_de(p)
            filas, g, aL = cortes_de_paquete(nodos, aristas, Abs(2))
            paquetes.append({"pkg": pkg, "nodos": nodos, "g": g, "aL": aL,
                             "pares": [(m["u"], m["v"]) for m in filas]})
        datos[fam] = paquetes
        print(f"{fam}: {len(paquetes)} paquetes, "
              f"{sum(len(p['pares']) for p in paquetes)} cortes", flush=True)

    salida = {"experimento": "tasa base de relay por compuerta",
              "fuentes": {fam: {k: (_rel(v) if isinstance(v, Path) else v)
                                for k, v in f.items()}
                          for fam, f in familias().items()},
              "compuertas": []}
    for gate in COMPUERTAS:
        total, relay, abanico, exilio, anul, cadena = 0, 0, 0, 0, 0, 0
        por_fam = {}
        for fam, paqs in datos.items():
            f_total = f_relay = f_abanico = f_cadena = 0
            for paq in paqs:
                for (u, v) in paq["pares"]:
                    b = desglose(paq["g"], paq["aL"], paq["nodos"], u, v, gate)
                    f_total += 1
                    f_relay += int(b["relay"])
                    f_abanico += int(b["regimen"] == "abanico")
                    f_cadena += int(b["cadena"])
            por_fam[fam] = {"cortes": f_total, "relay": f_relay,
                            "abanico": f_abanico, "cadena": f_cadena}
            total += f_total
            relay += f_relay
            abanico += f_abanico
            cadena += f_cadena
        salida["compuertas"].append({"compuerta": gate.etiqueta(), **gate.json(),
                                     "cortes": total, "relay": relay,
                                     "abanico": abanico, "cadena": cadena,
                                     "por_familia": por_fam})
        print(f"  {gate.etiqueta():24s} relay={relay:5d}/{total} "
              f"abanico={abanico:5d} cadena={cadena:5d}", flush=True)

    (AQUI / "tasa_relay.json").write_text(
        json.dumps(salida, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf-8")
    print("\n-> tasa_relay.json")
    return 0


if __name__ == "__main__":
    sys.exit(medir())
