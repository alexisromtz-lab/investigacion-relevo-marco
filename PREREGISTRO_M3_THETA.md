# Prerregistro M3 — reducción transitiva de la condensación, exceso de bifurcación `μ` y familia theta

**Fecha:** 29-Dic-2026. **Estado:** fijado **antes** de crear
`hipotesis_m3_theta.py`, `hipotesis_m3_theta.json` o `NOTA_M3_THETA.md`, y antes
de calcular ninguna métrica nueva sobre el corpus. Pertenece a
`investigacion-relevo-marco`. No reabre M1.15 ni M2 OOS, no mueve tags, no
modifica artefactos sellados y no toca perímetros externos; todos los insumos se
leen en solo lectura.

## Motivación y alcance

M1.15 y M2 OOS cerraron la robustez de P1/P2 con resultados negativos y regla de
parada. M3 no es una variante de ellos: abre una dirección distinta sobre la
**topología de la condensación** `D = Cond(L − e)`, más allá de `λ`, `cadena`,
`lado` y `dc`.

El Lema 1 fija que `D` es un DAG con fuente única `[v]` y sumidero único `[u]`.
La pregunta nueva es qué invariantes tiene su **reducción transitiva** (diagrama
de Hasse de la poset de alcanzabilidad) y si las formas no-cadena se concentran
en una familia canónica de DAG: la familia **theta** (una única bifurcación y una
única confluencia en el Hasse, con dos cadenas internas disjuntas entre ambas).

No se declara ley empírica nueva. Las proposiciones teóricas se demuestran en
`NOTA_M3_THETA.md`; este prerregistro fija de antemano las definiciones, el
censo, los umbrales y las reglas de veredicto.

## Definiciones congeladas

Para cada corte sellado `(L, e)` con `e = (u, v)`, compuerta `Abs(2)` y
`D = Cond(L − e)` (DAG simple: un arco por par de bloques con al menos una
arista original entre ellos):

1. **Poset de alcanzabilidad:** `A ≤ B` si `A = B` o hay camino dirigido de `A`
   a `B` en `D`.
2. **Reducción transitiva `H`:** el diagrama de Hasse de ese poset. Un arco
   `A → B` de `D` está en `H` si no existe `C ∉ {A, B}` con `A` alcanza `C` y
   `C` alcanza `B` en `D`.
3. **Exceso de bifurcación:**
   `μ = |E(H)| − (λ − 1)`, con `λ = |V(D)| = |V(H)|`.
4. **Familia theta:** un corte pertenece a la familia theta si `μ = 1`. En ese
   caso `H` tiene exactamente un vértice con grado de salida 2 (`fork`) y
   exactamente un vértice con grado de entrada 2 (`merge`), todos los demás
   vértices no fuente/no sumidero tienen grado 1, y `H` consta de una cadena
   fuente→fork, dos cadenas internamente disjuntas fork→merge y una cadena
   merge→sumidero. La clase `μ = 0` es la cadena; `μ ≥ 2` es
   `multi-bifurcación` (sólo se reporta su histograma).

Proposiciones teóricas que se demuestran aparte y se verifican exactamente en
el censo (no son hipótesis empíricas):

- `μ ≥ 0`, y `μ` coincide con `Σ_v max(outdeg_H(v) − 1, 0)` y con
  `Σ_v max(indeg_H(v) − 1, 0)`.
- `μ = 0 ⇔ D es cadena` (orden topológico único).
- `μ = 1 ⇔ H es theta` según la definición anterior.
- Todo corte no-cadena tiene `λ ≥ 4`; si `λ = 4` y no es cadena, `H` es el
  diamante y `μ = 1`.

Terminología: se conserva `2_ciclo` frente a `cadena_simetrica`; `(1,1)` no se
equipara a 2-ciclos ni a tangentes; P3 y P5 son identidades; P1 y P2 siguen
siendo las dos únicas leyes empíricas del corte M1, sin cambios. La palabra
`theta` describe sólo la forma del Hasse de la condensación y no se usa para
renombrar `2_ciclo` ni `cadena_simetrica`.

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
`DOMINA_THETA` si es estrictamente mayor que `1/2` (comparación exacta
`2 * theta > no_cadena`).

1. **Primaria `H_M3_THETA_CORPUS`.** En el agregado de los 149 paquetes, entre
   los cortes no-cadena (`cadena = False`), la fracción con `μ = 1` es
   estrictamente mayor que `1/2`.
   - `DOMINA_THETA` si `2 * theta > no_cadena`;
   - `NO_DOMINA_THETA` en caso contrario;
   - `SIN_DATOS` si `no_cadena = 0`.
2. **Secundaria `H_M3_THETA_FAMILIAS`.** La misma regla estricta dentro de cada
   familia `T3`, `wheels_29` y `pypi_90` por separado. Se reporta el veredicto
   por familia y el agregado: `DOMINA_EN_LAS_TRES`, `DOMINA_EN_DOS`,
   `DOMINA_EN_UNA`, `NO_DOMINA_EN_NINGUNA` (o `NO_EVALUABLE` si alguna familia
   tiene `no_cadena = 0`).
3. **Secundaria `H_M3_THETA_SIN_LAMBDA4`.** Restringida a los cortes no-cadena
   con `λ ≥ 5` en el agregado de los 149 paquetes: la fracción con `μ = 1` es
   estrictamente mayor que `1/2`. Mismos veredictos
   `DOMINA_THETA` / `NO_DOMINA_THETA` / `SIN_DATOS`. Sirve para separar la
   dominancia theta del caso mínimo `λ = 4` (diamante, forzado por el teorema).

No hay más hipótesis ni pruebas de significación en M3. Las tablas por `λ`,
por familia y por paquete son descriptivas y no alteran los tres veredictos.
Los secundarios no llevan corrección de multiplicidad y no se promueven a ley.

## Salida congelada

`hipotesis_m3_theta.json` llevará, en orden fijo y con rutas relativas:

- `experimento`, `definicion`, `preregistro` (`ruta`, `sha256`),
  `fuentes` (rutas relativas y `sha256` de los insumos sellados),
  `compuerta` (`|C|>=2`), `sha256_script`.
- `validaciones`: integridad, reproducción exacta de los 6,775 cortes
  sellados, guarda del Lema 1, teorema `μ` en el corpus, autotests sintéticos
  y determinismo; todas con `fallos = 0`.
- `resumen_corpus` y `resumen_familia` para `T3`, `wheels_29`, `pypi_90`:
  `paquetes`, `cortes`, `cadenas`, `no_cadenas`, `mu_hist_no_cadena`,
  `theta`, `theta_share` exacta y `d6`, `theta_pct` truncado, `mu_max`,
  `por_lambda_no_cadena` (para cada `λ` con cortes no-cadena: `total`,
  `theta`, `share` exacta y `d6`).
- `resumen_paquetes`: una entrada por paquete con `familia`, `paquete`,
  `cortes`, `cadenas`, `no_cadenas`, `theta`, `mu_max`.
- `cortes_no_cadena`: lista ordenada por `(familia, paquete, u, v)` con
  `familia`, `paquete`, `u`, `v`, `lam`, `mu`, `hasse_edges`, `theta`,
  `forks`, `merges`.
- `H_M3_THETA_CORPUS`, `H_M3_THETA_FAMILIAS`, `H_M3_THETA_SIN_LAMBDA4`,
  `veredictos` y `conteos_globales`.

## Validaciones obligatorias antes de escribir

Cualquier fallo aborta con RC 1 y no escribe `hipotesis_m3_theta.json`:

1. **Integridad.** `sha256` de `marco.py` =
   `053188c5a1de3883cc855a1dbd6bae2af0fb76c3bcaa617c77bd0b537b45e6d1`,
   `geometria.py` =
   `b905415e3e719e4d11cf61a315c6969a153035a4730a6007638e8cc5b69636ef`,
   `exacto.py` = `68a38bff923f7b81932f58d27010284389db79a2aa04e33b41dfcd4ea0f00f8d`;
   los `sha256` de los datos sellados, del prerregistro y del script se
   registran y no se altera ningún insumo.
2. **Reproducción sellada.** 149 paquetes; 6,775 cortes con reparto
   408 / 5,780 / 587; mismas claves `(u, v)` por paquete y mismos campos
   primitivos disponibles en cada fila sellada (`lam`, `cadena`, `dc`, `lado`,
   `M`, `F`, `R`, `FR`, `terminal`, `C2`/`C2_size`), con 0 discrepancias.
   Los totales por familia y por paquete deben coincidir con los sellados.
3. **Guarda del Lema 1.** En los 6,775 cortes, `D` tiene exactamente un bloque
   de grado de entrada 0 y es `[v]`, y exactamente uno de grado de salida 0 y
   es `[u]`; 0 fallos.
4. **Teorema `μ`.** En los 6,775 cortes: `μ ≥ 0`; identidad con el exceso de
   salida y de entrada; `cadena = True ⇔ μ = 0`; `μ = 1` cumple exactamente el
   criterio theta; todo corte no-cadena con `λ = 4` tiene `μ = 1`; 0 fallos.
5. **Autotests sintéticos.** DAGs de control antes de medir el corpus: cadena
   con arco transitivo (`μ = 0`, cadena); diamante (`λ = 4`, `μ = 1`, theta);
   diamante con arco transitivo (`μ = 1`, theta); theta de 5 bloques
   (`μ = 1`, theta); doble bifurcación con 3 ramas (`μ = 2`, no theta).
6. **Determinismo y custodia.** Cero `float`, cero rutas absolutas locales,
   cero reloj dentro del artefacto; dos ejecuciones consecutivas con
   `PYTHONDONTWRITEBYTECODE=1 python3.14 -B` producen el mismo JSON byte a
   byte (`cmp` RC 0); sólo se escribe `hipotesis_m3_theta.json` en este
   directorio; ningún perímetro externo se modifica.

## Regla de veredicto y parada

Se ejecuta **una sola** corrida oficial. No se ajustan definiciones, corpus,
reducción transitiva, umbral `1/2`, estratos ni hipótesis después de ver los
datos. No se abre una segunda variante ni se añaden hipótesis ad hoc. Sea cual
sea el resultado (incluida la falsación de las tres hipótesis), se documenta tal
cual en `NOTA_M3_THETA.md`, `LEEME.md`, `REGISTRO_MATEMATICO.md` y
`NOTA_MATEMATICA_M1.md` §6, sin tocar los artefactos M1.1–M1.15 ni M2 OOS, sin
mover el tag `corte-m1-v1` y sin modificar ningún dato sellado.
