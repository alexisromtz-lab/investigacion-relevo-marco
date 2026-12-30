# Contrato del CLI de fragilidad (fijado en M1)

Este documento fija **qué entra y qué no** en el CLI de fragilidad. No
contiene código ni mide nada nuevo: el corte M1 sólo decide el contrato; la
implementación está en `cli_fragilidad.py` (`cli_fragilidad.json`, ver `LEEME.md`
§2). Todo lo que aquí se cita está medido en `UMBRAL_RELATIVO.md`,
`LEMA_PUENTE_FUENTE_SUMIDERO.md` y `umbral_relativo.json`.

## 1. Decisión

Del veredicto de `UMBRAL_RELATIVO.md` §9 —T2 y `relay` fuera de todo índice, P1 y
P2 como únicas leyes empíricas, el lema como teorema— este contrato adopta la lectura
más estricta: las dos leyes **más** el lema del puente como guarda de integridad del
instrumento. La frase del corte —*un teorema, dos leyes y un artefacto metodológico
localizado*— se traduce al CLI así:

| componente | papel en el CLI | criterio |
|---|---|---|
| **P1**: `λ = 2` en 80–90 % con cola pesada | métrica empírica | puede fallar; informa |
| **P2**: sin cadena 4–7 %, todo `λ ≥ 4` | métrica empírica **a medias** | sólo la tasa puede fallar e informa; `λ ≥ 4` es teorema (§4) y no se reporta como señal |
| **lema del puente** | invariante *fail-closed* | si falla, el medidor está roto: **abortar** |
| **T2 / `relay`** | **fuera** | depende de la compuerta, no del paquete |
| **P3, P5** | fuera | identidades estructurales, no medidas |

El CLI no "mide fragilidad" con un número único: emite las dos leyes con su valor
observado y su denominador, y falla en voz alta si la guarda estructural no se cumple.

## 2. La guarda, especificada

Para cada puente `e = (u, v)` del grafo intra-paquete `L`, sobre `Cond(L − e)`:

1. exactamente **una** fuente, y es el bloque `[v]`;
2. exactamente **un** sumidero, y es el bloque `[u]`.

Es el enunciado de `LEMA_PUENTE_FUENTE_SUMIDERO.md` §1, con demostración para todo
digrafo fuertemente conexo (§2) y certificado exhaustivo en `n = 2..5`:
1,052,740 digrafos, 566,705 fuertes, 6,338,272 arcos, 1,355,562 puentes (21.39 % de los
arcos), `fallos: NINGUNO`; más 408/408 en T3 con el instrumento real.

**Contrato de fallo:** si la guarda falla en un solo corte, el CLI no emite P1/P2 para
ese paquete; devuelve error con el paquete, el arco y el recuento observado. Un
`fuentes ≠ 1` o `sumideros ≠ 1` significa que el extractor de grafos cambió (por
ejemplo, al admitir `import type`), no que el software sea frágil.

Coste: es el mismo recorrido que ya hace la medida; no añade pasada.

## 3. Lo que queda fuera, y por qué

`relay` (y con él T2) **no** entra en el índice porque su valor lo fija la compuerta,
no el paquete:

- bajo `|C| ≥ 1` y bajo las 11 compuertas relativas `|C| ≥ ⌈τ|L|⌉`, T2 no rompe
  **ninguna** de las 6,775 filas (0 invariantes, 0 escalares);
- bajo `|C| ≥ 2`, la compuerta sellada en T3, rompe 6,700/6,775 (98.89 %; T3
  394/408 = 96.56 % truncado, 96.6 % publicado);
- bajo `|C| ≥ 3, 4, 5` rompe 74, 105 y 56: **no monótona en su propio parámetro**.

Y la tasa base lo confirma sin doblar nada: `relay` vale 6,775/6,775 bajo `|C| ≥ 1` y
42/6,775 bajo `|C| ≥ ½|L|`; el 14/408 de T3 es exactamente la fila `|C| ≥ 2`.

Si en el futuro se quisiera publicar `relay`, el contrato exigiría **nombrar la
compuerta en cada salida** (el campo describe el par `(paquete, compuerta)`), y nunca
heredar `Abs(2)` en silencio. Hoy no se publica.

## 4. Precisión sobre P2

`λ ≥ 4` es el literal de la predicción, no el mínimo observado en T3, donde el mínimo
de los cortes sin cadena es `λ = 5`. Entre esos cortes, `λ = 4` aparece en wheels (44)
y en PyPI (3); en T3 existe `λ = 4` en 8 cortes, pero **todos con cadena** (`LEMA`
§5.1). Las tres familias suman 355/6,775 cortes sin cadena, todas dentro de la banda
4–7 %. El CLI debe reportar el mínimo observado, no repetir el literal de la predicción
como si fuera una medición, y no debe tratar `λ = 4` como valor "ajeno" a una familia:
lo que P2 afirma es la implicación `sin cadena ⇒ λ ≥ 4`, no la frecuencia de `λ = 4`.

Y esa implicación **no es una predicción: es un teorema**. `λ ≤ 3` obliga a condensación
en cadena, así que ningún corte sin cadena puede tener `λ = 2` ni `λ = 3`; el mínimo es
`λ = 4` y su testigo es el diamante de cuatro bloques (`LEMA` §5.2, `teorema_diamante.py`).
Consecuencia contractual: el CLI **no puede vender `λ ≥ 4` como señal** —se cumple por
construcción— ni deducir de su ausencia en una familia ninguna inferencia sobre el
software. La única señal de P2 que el CLI puede reportar es la **tasa** de cortes sin
cadena (5.19–5.64 % en las tres familias), y debe decir que esa tasa es la misma en
Python y en TypeScript.

Reproducción (aritmética entera, sin red, ~45 s con `Abs(2)`; `λ` no depende de la
compuerta porque cuenta las SCC de `L − e`):

```sh
python3.14 -B - <<'PY'
import sys; sys.path.insert(0, ".")
from marco import Abs, aristas_de, cargar_familia, cortes_de_paquete
for fam in ("T3", "wheels_29", "pypi_90"):
    datos, _, _ = cargar_familia(fam)
    sin = [x for p in datos["paquetes"].values()
             for x in cortes_de_paquete(p["nodos"], aristas_de(p), Abs(2))[0]
             if not x["cadena"]]
    print(fam, "sin_cadena=%d" % len(sin),
          "lam=%s" % sorted({x["lam"] for x in sin}))
PY
```

## 5. Condiciones de implementación

- `int` y `Fraction` en toda decisión; cero `float` en la medida.
- Cero red en la medición; cero reloj dentro de los artefactos; rutas relativas en
  JSON (nada de rutas absolutas del hogar).
- La guarda del §2 se ejecuta **siempre**, no tras una bandera.
- El CLI no implementa `import type` ni cambia el extractor: eso es otro corte, porque
  cambia `grafos_t3.json` y con él todos los números.
- Aceptación: sobre los 6,775 cortes sellados reproduce los recuentos de P1/P2 de
  `UMBRAL_RELATIVO.md` §5 y §9, y la guarda da 0 fallos en los 408 cortes de T3.

Este contrato se fijó en M1 (`corte-m1-v1`); su implementación en
`cli_fragilidad.py` no cambia el contrato ni mide una hipótesis nueva.
