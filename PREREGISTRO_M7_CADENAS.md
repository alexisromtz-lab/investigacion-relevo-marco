# Prerregistro M7 — caracterización estructural de `ν_T = ν_C` por cadenas saturadas y anatomía de `κ`

**Fecha:** 30-Dic-2026. **Estado:** fijado **antes** de crear
`hipotesis_m7_cadenas.py`, `hipotesis_m7_cadenas.json` o `NOTA_M7_CADENAS.md`,
y antes de calcular ninguna métrica nueva sobre el corpus o de buscar
contraejemplos. Pertenece a `investigacion-relevo-marco`. No reabre M1.15,
M2 OOS, M3 theta, M4 ancho, M5 cota ni M6 holgura, no mueve tags, no modifica
artefactos sellados y no toca perímetros externos; todos los insumos se leen en
solo lectura.

## Motivación y alcance

M6 holgura demostró la descomposición exacta `δ = δ_arb + κ` (T6.1), la
caracterización `δ_arb = 0 ⇔ a_FM = 0` (T6.2) y el criterio de igualdad
`δ = 0 ⇔ a_FM = 0 ∧ ν_T = ν_C` (C6.3). Dejó abierto caracterizar
estructuralmente la condición `ν_T = ν_C` más allá de la igualdad de dos
emparejamientos máximos y describir la anatomía de los cortes con `κ > 0`
(seis en el censo sellado de M6).

M7 es una **línea teórica de estructura** del Hasse que:

1. demuestra o refuta la equivalencia exacta entre `ν_T = ν_C` y la existencia
   de una partición de `V(H)` en exactamente `w(P(H))` cadenas saturadas
   (equivalentemente, un cubrimiento por caminos dirigidos del Hasse de tamaño
   mínimo `w(P(H))`);
2. demuestra o refuta la descomposición exacta de `κ` mediante caminos
   alternantes respecto de emparejamientos máximos de `B_T(H)` y `B_C(H)`, y
   la necesidad de al menos una arista de comparabilidad no-Hasse en cada
   camino aumentante;
3. obtiene como corolario el criterio estructural de igualdad `δ = 0` en
   términos de `a_FM = 0` y existencia de una partición en `w(P(H))` cadenas
   saturadas;
4. verifica las identidades y el criterio en los 6,775 cortes sellados, en la
   enumeración exhaustiva de DAGs `1 ≤ n ≤ 5` y en los 11 autotests sintéticos
   congelados de M6;
5. describe, para cada corte con `κ > 0` del corpus, la anatomía de los caminos
   aumentantes de comparabilidad (recuentos, longitudes y saltos no-Hasse), sin
   declarar ley empírica nueva ni modificar `E_M5`, `C5`, `C5-E` ni C6.3.

## Definiciones congeladas

Se conservan sin cambios las definiciones 1–14 de `PREREGISTRO_M6_HOLGURA.md`
(DAG simple, fuente y sumidero únicos, reducción transitiva `H`, poset `P(H)`,
ancho `w(P(H))`, exceso `μ(H)`, holgura `δ(H)`, `L*(H)`, `B_T(H)`, `ν_T`,
`B_C(H)`, `ν_C`, `δ_arb`, `κ`, arista `F→M`, criterio M6). Se añaden:

15. **Camino dirigido de Hasse.** Secuencia `(v_0, …, v_r)` de vértices
    distintos de `H` con `(v_i, v_{i+1}) ∈ E(H)` para todo `0 ≤ i < r`; permite
    `r = 0` (un solo vértice). Por ser `H` la reducción transitiva de `D`, sus
    caminos dirigidos son exactamente las cadenas saturadas de `P(H)` (cada
    paso es una relación de cubrimiento de `P(H)`). Se llama **camino saturado**
    a cualquiera de ellos.
16. **Cubrimiento por caminos de Hasse `p(H)`.** Colección
    `{P_1, …, P_q}` de caminos saturados de `H`, disjuntos en vértices, cuya
    unión de conjuntos de vértices es `V(H)`. `p(H)` es el mínimo `q` posible.
    Por (15), `p(H)` es igualmente el mínimo número de cadenas saturadas en una
    partición de `P(H)`.
17. **Holgura de saturación.** Se define formalmente `p(H)` como en (16); la
    identidad `p(H) − w(P(H)) = κ(H)` se contrasta como parte de T7.1.
18. **Emparejamientos máximos deterministas `M_T` y `M_C`.** `M_T` es el
    emparejamiento máximo de `B_T(H)` producido por `max_matching` de M4 con
    las adyacencias ordenadas creciente por índice de vértice; `M_C` es el
    emparejamiento máximo de `B_C(H)` producido por el mismo algoritmo exacto
    con las adyacencias de comparabilidad ordenadas creciente. Sea
    `X = M_T △ M_C` la diferencia simétrica de ambos conjuntos de aristas en
    `B_C(H)`.
19. **Caminos alternantes de `X`.** Cada componente conexa de `X` (como grafo
    no dirigido bipartito) es un ciclo par o un camino alternante (pues cada
    vértice tiene grado a lo sumo 2, con a lo sumo una arista de `M_T` y una de
    `M_C`). Cada camino se orienta canónicamente desde el extremo de etiqueta
    lexicográfica menor, con etiqueta `("L", u)` para la copia izquierda y
    `("R", v)` para la derecha. Se codifica como lista ordenada de aristas
    `[u, v, c]` con `c = "T"` si la arista pertenece a `M_T \ M_C` y `c = "C"`
    si pertenece a `M_C \ M_T`. Un camino se llama **aumentante** (`A_+`) si
    tiene exactamente una arista de `M_C` más que de `M_T`; **reverso** (`A_-`)
    si tiene exactamente una arista de `M_T` más que de `M_C`; los caminos con
    igual número de aristas de ambos emparejamientos y los ciclos no pertenecen
    a `A_+` ni a `A_-`. Se llama **salto** a una arista de `M_C` que no es
    arista de Hasse, es decir, una comparación estricta de `B_C \ B_T`. Los
    caminos de `A_+` se ordenan lexicográficamente por su codificación.

Terminología: se conserva `2_ciclo` frente a `cadena_simetrica`; `(1,1)` no se
equipara a 2-ciclos ni a tangentes; P3 y P5 son identidades; P1 y P2 siguen
siendo las dos únicas leyes empíricas del corte M1 sellado, sin cambios.
`camino saturado`, `cubrimiento por caminos`, `camino aumentante` y `salto`
describen sólo invariantes del Hasse, del poset de alcanzabilidad y de los
emparejamientos bipartitos; no renombran `2_ciclo`, `cadena_simetrica`,
`theta`, ni `arista F→M`.

## Afirmaciones congeladas y reglas de veredicto

1. **T7.1 (caracterización por cadenas saturadas, teorema a demostrar o
   refutar).** Para todo DAG finito simple `H = (V, E)` con `|V| = n`, fuente y
   sumidero únicos, y `H` ya reducido transitivamente, se cumplen:
   - (a) `p(H) = n − ν_T(H)`;
   - (b) `p(H)` coincide con el mínimo número de cadenas saturadas que
     particionan `P(H)`;
   - (c) `ν_T(H) = ν_C(H)` si y sólo si `p(H) = w(P(H))`, si y sólo si `V(H)`
     admite una partición en exactamente `w(P(H))` cadenas saturadas;
   - (d) `p(H) − w(P(H)) = κ(H)` y `p(H) = L*(H)`.

   Veredicto de la nota: `DEMOSTRADA` si se da una demostración completa para
   todo DAG bajo estas hipótesis; `REFUTADA` si se exhibe un DAG simple con
   fuente y sumidero únicos que viole alguna de las propiedades o
   equivalencias. El JSON reporta:
   - `T7_1_CORPUS`: `IDENTIDAD_VERIFICADA` si en los 6,775 cortes sellados se
     cumplen (a)–(d) con 0 violaciones y cada corte tiene un cubrimiento
     certificado por caminos de tamaño `n − ν_T(H)`; en caso contrario
     `REFUTADA` con el primer testigo determinista.
   - `T7_1_DAGS_N5`: `IDENTIDAD_VERIFICADA` si se cumplen en los 10,831 DAGs
     válidos `1 ≤ n ≤ 5`; en caso contrario `REFUTADA` con el primer testigo.

2. **T7.2 (descomposición de `κ` por caminos aumentantes, teorema a demostrar
   o refutar).** Para todo DAG finito simple `H` con fuente y sumidero únicos,
   `H` reducido transitivamente, y cualesquiera emparejamientos máximos `M_T`
   de `B_T(H)` y `M_C` de `B_C(H)`, con la descomposición de `X = M_T △ M_C`
   en caminos y ciclos alternantes de la definición 19:
   - `|A_+| − |A_-| = κ(H)` y, por tanto, `|A_+| ≥ κ(H)`;
   - cada camino de `A_+` contiene al menos un salto (`B_C \ B_T`);
   - en particular `κ(H) > 0` si y sólo si `A_+` es no vacío.

   Veredicto de la nota: `DEMOSTRADA` si se da una demostración completa para
   todo DAG bajo estas hipótesis; `REFUTADA` si se exhibe un DAG simple con
   fuente y sumidero únicos con emparejamientos máximos `M_T`, `M_C` que viole
   alguna de las propiedades. El JSON reporta:
   - `T7_2_CORPUS`: `IDENTIDAD_VERIFICADA` si en los 6,775 cortes sellados se
     cumplen las tres propiedades con 0 violaciones; en caso contrario
     `REFUTADA` con el primer testigo determinista.
   - `T7_2_DAGS_N5`: `IDENTIDAD_VERIFICADA` si se cumplen en los 10,831 DAGs
     válidos; en caso contrario `REFUTADA` con el primer testigo.

3. **C7.1 (criterio estructural de igualdad, corolario a demostrar o
   refutar).** Para todo DAG finito simple `H` con fuente y sumidero únicos y
   `H` reducido transitivamente,
   \[
   \delta(H) = 0 \quad\Longleftrightarrow\quad
   a_{FM}(H) = 0 \;\text{ y }\; p(H) = w(P(H)),
   \]
   equivalentemente `a_FM(H) = 0` y `V(H)` admite una partición en exactamente
   `w(P(H))` cadenas saturadas. Veredicto de la nota: `DEMOSTRADA` si es
   consecuencia demostrada de C6.3 y T7.1; `REFUTADA` si se exhibe un testigo
   de cualquiera de las dos direcciones. El JSON reporta `C7_1_CORPUS` y
   `C7_1_DAGS_N5` como `CONFIRMADA` si coinciden en todos los casos evaluados
   y `REFUTADA` si hay al menos una discrepancia (con el primer testigo
   determinista), junto a `igualdades`, `criterio_M7`, `aciertos`,
   `falsos_positivos` y `falsos_negativos`.

   C7.1 no modifica `E_M5`, no reabre C5-E y no sustituye C6.3: es la misma
   condición de igualdad expresada con `p(H)` y la existencia de una partición
   en `w(P(H))` cadenas saturadas.

4. **Anatomía de `κ > 0` (descriptiva, sin ley empírica nueva).** Para cada
   corte del corpus con `κ(H) > 0` se reporta en `anatomia_kappa`, en orden
   `(familia, paquete, u, v)`, los campos congelados en la sección de salida:
   recuentos `|A_+|` y `|A_-|`, saltos y detalle completo de los caminos de
   `A_+` según la definición 19. Estos recuentos son descriptivos y no alteran
   los veredictos teóricos ni la regla de parada.

5. **Sin hipótesis empíricas nuevas.** M7 no define fracciones, dominancias,
   umbrales `1/2` ni pruebas de significación. Los recuentos por familia,
   paquete, `λ`, `μ`, `w`, `δ`, `ν_T`, `ν_C`, `L*`, `δ_arb`, `κ`, `a_FM`,
   `p`, caminos aumentantes, reversos y saltos son descriptivos.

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
  produce `geometria.condensacion`; `H` es la reducción transitiva de `D` con la
  definición congelada de M3 (`analizar_dag` de M4).
- En la enumeración exhaustiva `n ≤ 5` se enumeran todos los DAGs simples
  etiquetados con `1 ≤ n ≤ 5` vértices como en M5/M6 (asignación de cada par no
  ordenado a `ninguna arista`, `i→j` o `j→i`, filtrada por aciclicidad), se
  seleccionan los que tienen fuente y sumidero únicos (`10,831` válidos), y
  sobre su reducción transitiva `H` se calculan las métricas M7; `w` se calcula
  por fuerza bruta exacta sobre todos los subconjuntos y se contrasta con
  `n − ν_C`.

## Salida congelada

`hipotesis_m7_cadenas.json` llevará, en orden fijo y con rutas relativas:

- `experimento`, `definicion`, `preregistro` (`ruta`, `sha256`), `fuentes`
  (rutas relativas y `sha256` de los insumos sellados y de las referencias
  M3/M4/M5/M6), `compuerta` (`|C|>=2`), `sha256_script`.
- `validaciones`: integridad, reproducción exacta de los 6,775 cortes sellados,
  coherencia con M3/M4/M5, coherencia con M6 (en los 355 cortes no-cadena y en
  los agregados), guarda del Lema 1, T7.1 en el corpus, T7.2 en el corpus,
  C7.1 en el corpus, enumeración exhaustiva de DAGs `n ≤ 5`, autotests
  sintéticos y determinismo; todas con `fallos = 0` salvo que la propia
  validación científica sea una refutación, que se reporta en sus campos de
  veredicto sin abortar la escritura. Cualquier fallo de integridad,
  reproducción, coherencia, guarda, autotest o determinismo sí aborta con RC 1
  y no escribe el JSON.
- `resumen_corpus` y `resumen_familia` para `T3`, `wheels_29`, `pypi_90`:
  `paquetes`, `cortes`, `cadenas`, `no_cadenas`, `theta`, `igualdades`,
  `holgura_min`, `holgura_max`, `holgura_arb_min`, `holgura_arb_max`,
  `kappa_min`, `kappa_max`, `nu_T_min`, `nu_T_max`, `p_min`, `p_max`,
  `cortes_saturados`, `cortes_no_saturados`, `cortes_con_FM`,
  `cortes_sin_FM`, `discrepancias_T7_1`, `discrepancias_T7_2`,
  `discrepancias_C7_1`.
- `resumen_paquetes`: una entrada por paquete con `familia`, `paquete`,
  `cortes`, `cadenas`, `no_cadenas`, `theta`, `igualdades`, `holgura_min`,
  `holgura_max`, `holgura_arb_min`, `holgura_arb_max`, `kappa_min`,
  `kappa_max`, `p_min`, `p_max`, `cortes_saturados`, `cortes_no_saturados`,
  `cortes_con_FM`, `discrepancias_T7_1`, `discrepancias_T7_2`,
  `discrepancias_C7_1`.
- `cortes_no_cadena`: lista ordenada por `(familia, paquete, u, v)` con los
  mismos campos de M6 (`familia`, `paquete`, `u`, `v`, `lam`, `mu`, `theta`,
  `ancho`, `holgura`, `nu_T`, `hojas_arb`, `holgura_arb`, `nu_C`, `kappa`,
  `num_aristas_FM`, `pred_T6_2`, `pred_C6_3`, `en_E_M5`) y los campos M7
  `p_cubrimiento` (`p(H)`), `brecha_saturacion` (`p(H) − w(P(H))`) y
  `particion_w_saturada` (booleano `p(H) == w(P(H))`).
- `anatomia_kappa`: lista ordenada por `(familia, paquete, u, v)` de todos los
  cortes del corpus con `κ(H) > 0`, con `familia`, `paquete`, `u`, `v`, `lam`,
  `mu`, `theta`, `ancho`, `holgura`, `nu_T`, `hojas_arb`, `holgura_arb`,
  `nu_C`, `kappa`, `p_cubrimiento`, `num_aristas_FM`, `en_E_M5`,
  `caminos_aumentantes` (`|A_+|`), `caminos_reversos` (`|A_-|`),
  `saltos_totales` (suma de saltos de los caminos de `A_+`) y
  `caminos_aumentantes_detalle`: lista ordenada canónicamente de objetos
  `{"longitud": número de aristas, "saltos": número de saltos, "aristas":
  [[u, v, "T"|"C"], …]}`.
- `T7_1_CORPUS`, `T7_1_DAGS_N5`, `T7_2_CORPUS`, `T7_2_DAGS_N5`,
  `C7_1_CORPUS`, `C7_1_DAGS_N5`, `veredictos`, `conteos_globales`.

Cada objeto `T7_1_CORPUS` y `T7_1_DAGS_N5` incluirá `enunciado`, `cortes` o
`dags_validos`, `cubrimientos_certificados`, `cortes_saturados`,
`cortes_no_saturados`, `discrepancias`, `veredicto` y `primer_testigo`, y en
`T7_1_DAGS_N5` además `por_n`. Cada objeto `T7_2_CORPUS` y `T7_2_DAGS_N5`
incluirá `enunciado`, `cortes` o `dags_validos`, `confirmados`,
`discrepancias`, `caminos_aumentantes_total`, `caminos_reversos_total`,
`veredicto` y `primer_testigo`. Cada objeto `C7_1_CORPUS` y `C7_1_DAGS_N5`
incluirá `enunciado`, `cortes` o `dags_validos`, `igualdades`, `criterio_M7`,
`aciertos`, `falsos_positivos`, `falsos_negativos`, `discrepancias`,
`veredicto` y `primer_testigo`.

## Validaciones obligatorias antes de escribir

Cualquier fallo de custodia, integridad o reproducción aborta con RC 1 y no
escribe `hipotesis_m7_cadenas.json`:

1. **Integridad.** `sha256` de `marco.py` =
   `053188c5a1de3883cc855a1dbd6bae2af0fb76c3bcaa617c77bd0b537b45e6d1`,
   `geometria.py` =
   `b905415e3e719e4d11cf61a315c6969a153035a4730a6007638e8cc5b69636ef`,
   `exacto.py` = `68a38bff923f7b81932f58d27010284389db79a2aa04e33b41dfcd4ea0f00f8d`;
   `hipotesis_m3_theta.py` =
   `d6841ca39c6976d83d5b3e9631cf3a1eee8d5fade9c525b4e82b7b63ffb35eab`,
   `hipotesis_m3_theta.json` =
   `88cf7bab2bcf0f9a8a6c0cc02f97e7124648eaae7de4b4c95f79f572fa1cc47f`;
   `hipotesis_m4_ancho.py` =
   `327ec909f852fb90566440f6b47832255a1d3cb2c89dd292a8c068fe3a1f8481`,
   `hipotesis_m4_ancho.json` =
   `6f258a58689695967c0cf4f599c2f201fb1e8bd4feed242f01ca1e39f74a63da`;
   `hipotesis_m5_cota.py` =
   `2e3f51be0bc9ba6395430f2b109d93f09b18067f926eb4676a729f57d4591045`,
   `hipotesis_m5_cota.json` =
   `a1574bbdc43535e5fe242deca096422233b19ebcbeedf49d4b2aada6816503d8`;
   `PREREGISTRO_M5_COTA.md` =
   `f1afae041d06c095914ec33460dd5845a3b02e24e351937fc13549794769561b`,
   `NOTA_M5_COTA.md` =
   `c1416e550e68f0efced0b13f05e48fa09b1e0c257b7180b7d77c3e1442887079`;
   `hipotesis_m6_holgura.py` =
   `d6c091c4276eeaec3d043fbfebe3d2b5963f5dd7869a152a16ee43e26ee92beb`,
   `hipotesis_m6_holgura.json` =
   `4c9f7b0f80c647156d33bd21a91044ca58209cae3bdf2d3597ff9a411097e92e`;
   `PREREGISTRO_M6_HOLGURA.md` =
   `acd8156b27490e854ded6479114caa20126c7f2695f86cf01f335ae1aeca886e`,
   `NOTA_M6_HOLGURA.md` =
   `cdbbf8e2e65425d242452c206be206985297f9e07d704ea0a01b878f8f7e6974`;
   los `sha256` de los datos sellados, del prerregistro M7 y del script M7 se
   registran y no se altera ningún insumo.
2. **Reproducción sellada.** 149 paquetes; 6,775 cortes con reparto
   408 / 5,780 / 587; mismas claves `(u, v)` por paquete y mismos campos
   primitivos disponibles en cada fila sellada (`lam`, `cadena`, `dc`, `lado`,
   `M`, `F`, `R`, `FR`, `terminal`, `C2`/`C2_size`), con 0 discrepancias.
   Los totales por familia y por paquete coinciden con los sellados.
3. **Coherencia con M3, M4, M5 y M6.** En los 355 cortes no-cadena, `lam`,
   `mu`, `theta`, `hasse_edges`, `ancho`, `holgura`, `en_E_M5`, `nu_T`,
   `hojas_arb`, `holgura_arb`, `nu_C`, `kappa`, `num_aristas_FM`,
   `pred_T6_2`, `pred_C6_3` coinciden exactamente con
   `hipotesis_m3_theta.json`, `hipotesis_m4_ancho.json`,
   `hipotesis_m5_cota.json` e `hipotesis_m6_holgura.json` según los campos que
   cada sellado registra; en el agregado y por familia coinciden `cortes`,
   `cadenas`, `no_cadenas`, `theta`, `igualdades`, `holgura_min`,
   `holgura_max`, `holgura_arb_min`, `holgura_arb_max`, `kappa_min`,
   `kappa_max`, `nu_T_min`, `nu_T_max`, `cortes_con_FM`, `cortes_sin_FM` y
   `ancho2` con los sellados de M3/M4/M5/M6. 0 discrepancias.
4. **Guarda del Lema 1.** En los 6,775 cortes, `D` tiene exactamente un bloque
   de grado de entrada 0 y es `[v]`, y exactamente uno de grado de salida 0 y
   es `[u]`; 0 fallos.
5. **T7.1 en el corpus.** En los 6,775 cortes se calculan `ν_T`, `ν_C`, `p`
   mediante un cubrimiento explícito por caminos saturados construido a partir
   de `M_T`, `w`, `L* = n − ν_T`, `δ_arb`, `κ`, `a_FM` y se verifican
   exactamente: (a) el cubrimiento construido es una partición de `V(H)` en
   caminos de Hasse de tamaño `p = n − ν_T`, y sus aristas de enlace forman un
   emparejamiento de `B_T` de tamaño `n − p = ν_T` (certificado de que `p` es
   mínimo); (b) cada camino es una cadena saturada; (c) `ν_T = ν_C` equivale a
   `p = w` y a la existencia de una partición en `w` cadenas saturadas
   (certificada por el cubrimiento cuando `p = w`); (d) `p − w = κ` y
   `p = L*`. 0 discrepancias.
6. **T7.2 en el corpus.** En los 6,775 cortes se calculan `M_T`, `M_C` y la
   descomposición de `X = M_T △ M_C` en caminos y ciclos alternantes, y se
   verifican exactamente `|A_+| − |A_-| = κ`, `|A_+| ≥ κ`, `(κ > 0) ⇔
   (|A_+| > 0)`, y que cada camino de `A_+` tiene al menos un salto
   (`B_C \ B_T`). 0 discrepancias.
7. **C7.1 en el corpus.** En los 6,775 cortes se contrasta exactamente
   `(δ == 0)` con `(a_FM == 0 y p == w)`; se reportan `igualdades`,
   `criterio_M7`, `aciertos`, `falsos_positivos`, `falsos_negativos` y el
   primer testigo determinista si existe.
8. **Enumeración exhaustiva `n ≤ 5`.** Se enumeran todos los DAGs simples
   etiquetados con `1 ≤ n ≤ 5` vértices como en M5/M6, se seleccionan los que
   tienen fuente y sumidero únicos (`10,831` válidos), se toma su reducción
   transitiva `H`, se calculan `w` por fuerza bruta exacta y también por
   emparejamiento `ν_C`, `μ`, `ν_T`, `ν_C`, `L*`, `δ`, `δ_arb`, `κ`, `a_FM`,
   `p`, los cubrimientos certificados y la descomposición de `X`, y se
   contrastan T7.1, T7.2 y C7.1 en el mismo orden determinista. Se reportan
   totales, discrepancias, recuentos de igualdad/criterio y primer testigo si
   existe. Se exige coherencia con M6: `10,831` DAGs válidos, las mismas
   `10,831` igualdades `δ = 0` y los mismos recuentos de `ν_T`/`κ` que en
   `hipotesis_m6_holgura.json` (`veredicto` y `dags_n5`).
9. **Autotests sintéticos.** DAGs de control antes de medir el corpus, con `w`
   verificado además por fuerza bruta sobre todos los subconjuntos para
   `n ≤ 7` y, para T3, con `w` ya congelado en M5. Los 11 DAGs de M6 deben
   reproducir sus campos congelados (`μ`, `w`, `δ`, `E_M5`, `ν_T`, `L*`,
   `δ_arb`, `ν_C`, `κ`, `#FM`) y los campos M7 de la siguiente tabla
   (`#FM` = `a_FM`):

   | caso | `n` | `μ` | `w` | `ν_T` | `ν_C` | `p` | `κ` | `#FM` | `saturado` |
   |---|---:|---:|---:|---:|---:|---:|---:|---:|---|
   | `cadena_1_vertice` | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | sí |
   | `cadena_5_vertices` | 5 | 0 | 1 | 4 | 4 | 1 | 0 | 0 | sí |
   | `cadena_con_arco_transitivo` | 4 | 0 | 1 | 3 | 3 | 1 | 0 | 0 | sí |
   | `diamante` | 4 | 1 | 2 | 2 | 2 | 2 | 0 | 0 | sí |
   | `theta_5_bloques` | 5 | 1 | 2 | 3 | 3 | 2 | 0 | 0 | sí |
   | `abanico_3_ramas` | 5 | 2 | 3 | 2 | 2 | 3 | 0 | 0 | sí |
   | `diamante_con_tallo_serie_cadena` | 5 | 1 | 2 | 3 | 3 | 2 | 0 | 0 | sí |
   | `dos_diamantes_en_serie` | 7 | 2 | 2 | 4 | 5 | 3 | 1 | 0 | no |
   | `n_extendido_con_fuente_sumidero` | 6 | 2 | 2 | 4 | 4 | 2 | 0 | 1 | sí |
   | `union_paralela_diamante_tallo_y_cadena` | 6 | 2 | 3 | 3 | 3 | 3 | 0 | 0 | sí |
   | `testigo_T3_M5` | 17 | 9 | 10 | 7 | 7 | 10 | 0 | 0 | sí |

   Se entiende `saturado` como `ν_T = ν_C` (equivalente a `p = w` por T7.1).
   El caso `testigo_T3_M5` usa las 25 aristas de Hasse internas ya verificadas
   contra `hipotesis_m3_theta.json` y la nota M5; se comprueba además que su
   `#FM = 0`, que satisface C7.1 y que sigue fuera de `E_M5`. Se comprueba
   también que `dos_diamantes_en_serie` realiza `κ = 1`, `|A_+| − |A_-| = 1`,
   `|A_+| ≥ 1` y que todos sus caminos de `A_+` tienen al menos un salto. En
   todos los casos se verifica que el cubrimiento construido es válido y es
   una partición en cadenas saturadas. Cualquier diferencia en la tabla es
   fallo de autotest y aborta con RC 1.
10. **Determinismo y custodia.** Cero `float`, cero rutas absolutas locales,
    cero reloj, cero red dentro del artefacto; dos ejecuciones consecutivas con
    `PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.14 -B` producen el
    mismo JSON byte a byte (`cmp` RC 0); sólo se escribe
    `hipotesis_m7_cadenas.json` en este directorio; ningún perímetro externo se
    modifica.

## Regla de veredicto y parada

Se ejecuta **una sola** corrida oficial. No se ajustan definiciones, corpus,
algoritmo de emparejamiento, reducción transitiva, orientación canónica de
caminos, enumeración `n ≤ 5`, umbrales ni afirmaciones después de ver los
datos. No se abre una segunda variante ni se añaden hipótesis ad hoc. Sea cual
sea el resultado (incluida la refutación de T7.1, T7.2 o C7.1, si ocurriera),
se documenta tal cual en `NOTA_M7_CADENAS.md`, `LEEME.md`,
`REGISTRO_MATEMATICO.md` y `NOTA_MATEMATICA_M1.md`, sin tocar los artefactos
M1.1–M1.15, M2 OOS, M3, M4, M5 ni M6, sin mover el tag `corte-m1-v1` y sin
modificar ningún dato sellado.
