# Prerregistro M4 — ancho del poset de alcanzabilidad de la condensación

**Fecha:** 29-Dic-2026. **Estado:** fijado **antes** de crear
`hipotesis_m4_ancho.py`, `hipotesis_m4_ancho.json` o `NOTA_M4_ANCHO.md`, y antes
de calcular ninguna métrica nueva sobre el corpus. Pertenece a
`investigacion-relevo-marco`. No reabre M1.15, M2 OOS ni M3 theta, no mueve
tags, no modifica artefactos sellados y no toca perímetros externos; todos los
insumos se leen en solo lectura.

## Motivación y alcance

M3 theta estudió la reducción transitiva `H` de `D = Cond(L − e)` a través del
exceso de aristas `μ` y de la familia theta (`μ = 1`); las tres hipótesis se
falsaron y no se abrió variante. M4 no es una variante de M3: pregunta por un
**invariante distinto del poset de alcanzabilidad**, su **ancho** (tamaño de la
mayor anticadena), que mide cuántas ramas pueden coexistir en paralelo y no
cuántas aristas sobran en el Hasse.

La pregunta nueva es si los cortes no-cadena son **estrechos**: si la mayoría
tiene ancho `2`, es decir, ninguna anticadena de tres bloques. Sabemos por
teoría que toda theta tiene ancho `2` (dos ramas internas) y que el diamante
(`λ = 4` no-cadena) también; la pregunta empírica es si el ancho `2` domina
fuera de theta, en particular en la multi-bifurcación (`μ ≥ 2`) donde M3 no
encontró theta. No se declara ley empírica nueva; este prerregistro fija de
antemano definiciones, corpus, umbrales y reglas de veredicto.

## Definiciones congeladas

Para cada corte sellado `(L, e)` con `e = (u, v)`, compuerta `Abs(2)` y
`D = Cond(L − e)` (DAG simple: un arco por par de bloques con al menos una
arista original entre ellos):

1. **Poset de alcanzabilidad `P`:** para dos bloques `A, B` de `D`,
   `A ≤ B` si `A = B` o existe camino dirigido de `A` a `B` en `D`.
2. **Anticadena:** conjunto de bloques de `D` tales que dos cualesquiera
   distintos no son comparables en `P`.
3. **Ancho `w(P)`:** cardinal máximo de una anticadena de `P`. Por el teorema
   de Dilworth, `w(P)` es también el mínimo número de cadenas que cubren todos
   los bloques de `P`, y `w(P) = |V(D)| − ν`, donde `ν` es el tamaño de un
   emparejamiento máximo en el grafo bipartito con copias izquierda/derecha de
   los bloques y arista `A_L → B_R` si `A < B` en `P` (alcanzabilidad, no sólo
   aristas de `D` ni de `H`).
4. **Corte estrecho:** un corte no-cadena (`cadena = False` según `marco`) es
   estrecho si `w(P) = 2`. Toda cadena tiene `w(P) = 1`; todo corte no-cadena
   tiene `w(P) ≥ 2`. La clase `w(P) ≥ 3` es ancha (existe una anticadena de
   tres bloques).
5. **Multi-bifurcación:** para el secundario se usa la clase congelada de M3,
   `μ ≥ 2` con `μ = |E(H)| − (λ − 1)` y `H` la reducción transitiva de `D`; no
   se redefine `μ` ni `theta`.

Proposiciones teóricas que se demuestran aparte y se verifican exactamente en
el censo (no son hipótesis empíricas):

- `w(P) = 1 ⇔ D es cadena` (orden total).
- Si `θ` es theta (`μ = 1`), entonces `w(P) = 2`: las dos ramas internas son
  cadenas y la fuente, el fork, el merge y el sumidero son comparables con todo
  lo demás, de modo que una anticadena toma a lo sumo un bloque de cada rama.
- Todo corte no-cadena tiene `w(P) ≥ 2` y `w(P) ≤ λ − 2` (la fuente y el
  sumidero son comparables con todos los demás bloques).
- Si `λ = 4` y el corte no es cadena, entonces `w(P) = 2` (el Hasse es el
  diamante).
- `w(P) = 2` no equivale a `μ = 1`: hay posets con `μ ≥ 2` y ancho `2` (dos
  diamantes en serie, o un poset en forma de `N` extendido con fuente y
  sumidero).

Terminología: se conserva `2_ciclo` frente a `cadena_simetrica`; `(1,1)` no se
equipara a 2-ciclos ni a tangentes; P3 y P5 son identidades; P1 y P2 siguen
siendo las dos únicas leyes empíricas del corte M1, sin cambios. `ancho`
describe sólo la anchura del poset de alcanzabilidad de la condensación y no
renombra `2_ciclo`, `cadena_simetrica` ni `theta`.

## Corpus congelado

- Fuente: las tres familias selladas de `marco.familias()` en solo lectura:
  `T3` (30 paquetes, 408 cortes), `wheels_29` (29 paquetes, 5,780 cortes) y
  `pypi_90` (90 paquetes, 587 cortes). Total: **149 paquetes y 6,775 cortes**.
- Se conserva la unidad de paquete y el censo completo: no se excluyen paquetes
  inactivos, no se re-selecciona nada y no se usa ninguna variante de extracción
  (ni M1.15, ni M2 OOS, ni grafos nuevos).
- Cada corte se reconstruye con `marco.cortes_de_paquete(nodos, aristas,
  Abs(2))` y `marco.desglose(..., Abs(2))` exactamente como en los sellados.
- `D` se construye con las SCC de `L − e` y los arcos de la condensación que
  produce `geometria.condensacion` (sin bucles ni arcos paralelos).

## Hipótesis y reglas de veredicto congeladas

Todas las decisiones usan sólo `int` y `Fraction`; una fracción es
`DOMINA_ANCHO2` si es estrictamente mayor que `1/2` (comparación exacta
`2 * ancho2 > no_cadena`).

1. **Primaria `H_M4_ANCHO2_CORPUS`.** En el agregado de los 149 paquetes, entre
   los cortes no-cadena (`cadena = False`), la fracción con `w(P) = 2` es
   estrictamente mayor que `1/2`.
   - `DOMINA_ANCHO2` si `2 * ancho2 > no_cadena`;
   - `NO_DOMINA_ANCHO2` en caso contrario;
   - `SIN_DATOS` si `no_cadena = 0`.
2. **Secundaria `H_M4_ANCHO2_FAMILIAS`.** La misma regla estricta dentro de cada
   familia `T3`, `wheels_29` y `pypi_90` por separado. Se reporta el veredicto
   por familia y el agregado: `DOMINA_EN_LAS_TRES`, `DOMINA_EN_DOS`,
   `DOMINA_EN_UNA`, `NO_DOMINA_EN_NINGUNA` (o `NO_EVALUABLE` si alguna familia
   tiene `no_cadena = 0`).
3. **Secundaria `H_M4_ANCHO2_MULTI`.** Restringida a los cortes no-cadena con
   `μ ≥ 2` en el agregado de los 149 paquetes: la fracción con `w(P) = 2` es
   estrictamente mayor que `1/2`. Mismos veredictos
   `DOMINA_ANCHO2` / `NO_DOMINA_ANCHO2` / `SIN_DATOS`. Sirve para separar la
   estrechez del hecho forzado `theta ⇒ w = 2` y preguntar si `w = 2` se
   extiende a la multi-bifurcación.

No hay más hipótesis ni pruebas de significación en M4. Las tablas por `λ`,
por `μ`, por familia y por paquete son descriptivas y no alteran los tres
veredictos. Los secundarios no llevan corrección de multiplicidad y no se
promueven a ley.

## Salida congelada

`hipotesis_m4_ancho.json` llevará, en orden fijo y con rutas relativas:

- `experimento`, `definicion`, `preregistro` (`ruta`, `sha256`),
  `fuentes` (rutas relativas y `sha256` de los insumos sellados), `compuerta`
  (`|C|>=2`), `sha256_script`.
- `validaciones`: integridad, reproducción exacta de los 6,775 cortes
  sellados, coherencia con M3 en los 355 cortes no-cadena (`lam`, `mu`, `theta`
  y `hasse_edges`), guarda del Lema 1, identidades y certificados de ancho
  (descomposición en cadenas y anticadena testigo), autotests sintéticos y
  determinismo; todas con `fallos = 0`.
- `resumen_corpus` y `resumen_familia` para `T3`, `wheels_29`, `pypi_90`:
  `paquetes`, `cortes`, `cadenas`, `no_cadenas`, `mu_hist_no_cadena`,
  `theta`, `theta_share`, `ancho_hist_no_cadena`, `ancho2`, `ancho2_share`
  exacta y `d6`, `ancho2_pct` truncado, `ancho_max`, `por_lambda_no_cadena`
  (para cada `λ` con cortes no-cadena: `total`, `ancho2`, `share` exacta y
  `d6`), `multi` (cortes con `μ ≥ 2`: `total`, `ancho2`, `share` exacta y
  `d6`).
- `resumen_paquetes`: una entrada por paquete con `familia`, `paquete`,
  `cortes`, `cadenas`, `no_cadenas`, `theta`, `ancho2`, `ancho_max`, `mu_max`.
- `cortes_no_cadena`: lista ordenada por `(familia, paquete, u, v)` con
  `familia`, `paquete`, `u`, `v`, `lam`, `mu`, `theta`, `ancho`.
- `H_M4_ANCHO2_CORPUS`, `H_M4_ANCHO2_FAMILIAS`, `H_M4_ANCHO2_MULTI`,
  `veredictos` y `conteos_globales`.

## Validaciones obligatorias antes de escribir

Cualquier fallo aborta con RC 1 y no escribe `hipotesis_m4_ancho.json`:

1. **Integridad.** `sha256` de `marco.py` =
   `053188c5a1de3883cc855a1dbd6bae2af0fb76c3bcaa617c77bd0b537b45e6d1`,
   `geometria.py` =
   `b905415e3e719e4d11cf61a315c6969a153035a4730a6007638e8cc5b69636ef`,
   `exacto.py` = `68a38bff923f7b81932f58d27010284389db79a2aa04e33b41dfcd4ea0f00f8d`;
   `hipotesis_m3_theta.json` =
   `88cf7bab2bcf0f9a8a6c0cc02f97e7124648eaae7de4b4c95f79f572fa1cc47f`,
   `hipotesis_m3_theta.py` =
   `d6841ca39c6976d83d5b3e9631cf3a1eee8d5fade9c525b4e82b7b63ffb35eab`;
   los `sha256` de los datos sellados, del prerregistro y del script se
   registran y no se altera ningún insumo.
2. **Reproducción sellada.** 149 paquetes; 6,775 cortes con reparto
   408 / 5,780 / 587; mismas claves `(u, v)` por paquete y mismos campos
   primitivos disponibles en cada fila sellada (`lam`, `cadena`, `dc`, `lado`,
   `M`, `F`, `R`, `FR`, `terminal`, `C2`/`C2_size`), con 0 discrepancias.
   Los totales por familia y por paquete deben coincidir con los sellados.
3. **Coherencia con M3.** En los 355 cortes no-cadena, `lam`, `mu`, `theta` y
   `hasse_edges` coinciden exactamente con `hipotesis_m3_theta.json`; en el
   agregado y por familia coinciden `cortes`, `no_cadenas` y `theta`
   (355 y 96 en el total). 0 discrepancias.
4. **Guarda del Lema 1.** En los 6,775 cortes, `D` tiene exactamente un bloque
   de grado de entrada 0 y es `[v]`, y exactamente uno de grado de salida 0 y
   es `[u]`; 0 fallos.
5. **Identidades y certificados de ancho.** En los 6,775 cortes:
   `cadena ⇔ w(P) = 1`; en los no-cadena `2 ≤ w(P) ≤ λ − 2`; `theta ⇒ w(P) = 2`;
   `λ = 4` no-cadena `⇒ w(P) = 2`. Para cada uno de los 355 cortes no-cadena se
   verifican dos certificados independientes del valor `w(P)` calculado por
   emparejamiento máximo: una descomposición en exactamente `w(P)` cadenas de
   `P` que cubre todos los bloques, y una anticadena explícita de tamaño
   `w(P)`. 0 fallos.
6. **Autotests sintéticos.** DAGs de control antes de medir el corpus, con
   ancho verificado además por fuerza bruta sobre todos los subconjuntos para
   `n ≤ 7`: cadena con arco transitivo (`w = 1`, `μ = 0`); diamante (`w = 2`,
   `μ = 1`, theta); diamante con arco transitivo (`w = 2`, `μ = 1`, theta);
   theta de 5 bloques (`w = 2`, `μ = 1`, theta); doble bifurcación con 3 ramas
   (`w = 3`, `μ = 2`, no theta); dos diamantes en serie (`n = 7`, `w = 2`,
   `μ = 2`, no theta); poset `N` extendido con fuente y sumidero (`n = 6`,
   `w = 2`, `μ = 2`, no theta). 7/7, 0 fallos.
7. **Determinismo y custodia.** Cero `float`, cero rutas absolutas locales,
   cero reloj dentro del artefacto; dos ejecuciones consecutivas con
   `PYTHONDONTWRITEBYTECODE=1 python3.14 -B` producen el mismo JSON byte a
   byte (`cmp` RC 0); sólo se escribe `hipotesis_m4_ancho.json` en este
   directorio; ningún perímetro externo se modifica.

## Regla de veredicto y parada

Se ejecuta **una sola** corrida oficial. No se ajustan definiciones, corpus,
algoritmo de ancho, umbral `1/2`, estratos ni hipótesis después de ver los
datos. No se abre una segunda variante ni se añaden hipótesis ad hoc. Sea cual
sea el resultado (incluida la falsación de las tres hipótesis), se documenta tal
cual en `NOTA_M4_ANCHO.md`, `LEEME.md`, `REGISTRO_MATEMATICO.md` y
`NOTA_MATEMATICA_M1.md` §6, sin tocar los artefactos M1.1–M1.15, M2 OOS ni M3,
sin mover el tag `corte-m1-v1` y sin modificar ningún dato sellado.
