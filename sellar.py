#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""Sella o verifica el corte: `MANIFIESTO.sha256` con `sha256  ruta` por archivo.

  python3.14 -B sellar.py            escribe MANIFIESTO.sha256
  python3.14 -B sellar.py --check    verifica (RC 1 si algo difiere o sobra)

Se sellan todos los archivos versionables del directorio, en orden de ruta, con
rutas **relativas**: `MANIFIESTO.sha256` y `.gitignore` quedan fuera (el primero
no puede contenerse a si mismo; el segundo no es un artefacto). Sin reloj, sin
red, sin float.
"""
import hashlib
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
EXCLUIDOS = {"MANIFIESTO.sha256", ".gitignore"}
IGNORAR = {"__pycache__", ".git"}


def archivos():
    salida = []
    for p in sorted(AQUI.rglob("*")):
        rel = p.relative_to(AQUI)
        if any(parte in IGNORAR or parte.endswith(".pyc") for parte in rel.parts):
            continue
        if p.is_file() and str(rel) not in EXCLUIDOS:
            salida.append(rel)
    return salida


def linea(rel):
    h = hashlib.sha256((AQUI / rel).read_bytes()).hexdigest()
    return f"{h}  {rel.as_posix()}"


def main():
    if "--check" in sys.argv:
        manifiesto = AQUI / "MANIFIESTO.sha256"
        if not manifiesto.exists():
            print("FALTA MANIFIESTO.sha256", file=sys.stderr)
            return 1
        esperado = {}
        for ln in manifiesto.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            h, _, rel = ln.partition("  ")
            esperado[rel] = h
        real = {rel.as_posix(): linea(rel).split("  ")[0] for rel in archivos()}
        fallos = 0
        for rel, h in sorted(esperado.items()):
            if rel not in real:
                print(f"FALTA   {rel}", file=sys.stderr)
                fallos += 1
            elif real[rel] != h:
                print(f"CAMBIA  {rel}", file=sys.stderr)
                fallos += 1
        for rel in sorted(set(real) - set(esperado)):
            print(f"SOBRA   {rel}", file=sys.stderr)
            fallos += 1
        print(f"{len(esperado)} archivos · {fallos} fallos", file=sys.stderr)
        return 0 if fallos == 0 else 1

    texto = "\n".join(linea(rel) for rel in archivos()) + "\n"
    (AQUI / "MANIFIESTO.sha256").write_text(texto, encoding="utf-8")
    print(f"{len(texto.splitlines())} archivos -> MANIFIESTO.sha256")
    return 0


if __name__ == "__main__":
    sys.exit(main())
