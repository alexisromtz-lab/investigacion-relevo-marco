# Prerregistro M6 — descomposición exacta de la holgura (`δ = δ_arb + κ`)

**Fecha:** 30-Dic-2026. **Estado:** fijado **antes** de crear
`hipotesis_m6_holgura.py`, `hipotesis_m6_holgura.json` o `NOTA_M6_HOLGURA.md`,
y antes de calcular ninguna métrica nueva sobre el corpus o de buscar
contraejemplos. Pertenece a `investigacion-relevo-marco`. No reabre M1.15,
M2 OOS, M3 theta, M4 ancho ni M5 cota, no mueve tags, no modifica artefactos
sellados y no toca perímetros externos; todos los insumos se leen en solo
lectura.

## Motivación y alcance

M5 cota demostró la cota universal `w(P(H)) ≤ μ(H) + 1` y definió la holgura
`δ(H) = μ(H) + 1 − w(P(H)) ≥ 0`, pero dejó abiertos tres límites (§5 de
`NOTA_M5_COTA.md`): no hay fórmula general para la distribución de `δ`, no se
caracteriza qué topologías realizan `δ = 0` fuera de `E_M5` y la confirmación
de C5-E en `n ≤ 5` es una observación finita. Además, el testigo T3 de M5
realiza `δ = 0` sin pertenecer a `E_M5`, y los dos testigos estrictos de M5
(`dos_diamantes_en_serie` y `n_extendido_con_fuente_sumidero`) realizan `δ = 1`
por mecanismos aparentemente distintos.

M6 es una **línea teórica** que descompone la holgura `δ` en dos obstrucciones
exactas y medibles:

1. una obstrucción de **arborescencia** `δ_arb(H) = μ(H) + 1 − L*(H)`, donde
   `L*(H)` es el mínimo número de hojas de una arborescencia generadora
   orientada desde la fuente única de `H`; y
2. un **colapso de comparabilidad** `κ(H) = L*(H) − w(P(H))`, que mide cuánto
   gana el emparejamiento máximo al usar todas las comparaciones del poset
   frente a usar sólo aristas de Hasse.

M6 pide: (1) demostrar o refutar la identidad exacta `δ = δ_arb + κ` y la
fórmula de emparejamiento `L* = n − ν_T`; (2) demostrar o refutar la
caracterización estructural de `δ_arb = 0` por ausencia de aristas
bifurcación→fusión en `H`; (3) obtener como corolario el criterio exacto de
igualdad `δ = 0`; y (4) verificar las identidades y el criterio en los 6,775
cortes sellados y en la enumeración exhaustiva de DAGs `1 ≤ n ≤ 5`. No se
declara ley empírica nueva ni se modifica `E_M5`, `C5` ni `C5-E`.

## Definiciones congeladas

Se conservan sin cambios las definiciones 1–7 de `PREREGISTRO_M5_COTA.md`
(DAG simple, fuente y sumidero únicos, reducción transitiva `H`, poset de
alcanzabilidad `P(H)`, ancho `w(P)`, exceso `μ(H) = |E(H)| − (λ − 1)`, holgura
`δ(H) = μ(H) + 1 − w(P(H))`). Se añaden:

8. **Arborescencia generadora desde la fuente.** Para `H = (V, E)` con
   `|V| = n`, fuente única `s` y sumidero único `t`, una arborescencia
   generadora orientada desde `s` es un subconjunto `A ⊆ E` de `n − 1` aristas
   en el que cada vértice `v ≠ s` tiene exactamente una arista entrante en `A`.
   En un DAG con fuente única esto equivale a que todo vértice sea alcanzable
   desde `s` en `A`. Las **hojas** de `A` son los vértices con grado de salida
   `0` en `A`; para `n = 1`, `A = ∅` y la única hoja es el propio vértice.
9. **Mínimo de hojas `L*(H)`.** Mínimo número de hojas de una arborescencia
   generadora de `H` orientada desde `s`.
10. **Grafo bipartito de Hasse `B_T(H)` y emparejamiento `ν_T`.** Grafo
    bipartito con copia izquierda `V_L` (padres) y copia derecha `V_R`
    (hijos), y arista `u_L—v_R` si y sólo si `(u, v) ∈ E(H)`. `ν_T(H)` es el
    tamaño máximo de un emparejamiento de `B_T(H)`; se calcula con el mismo
    algoritmo exacto ya congelado de M4 (`max_matching`), sin heurísticas.
11. **Grafo bipartito de comparabilidad `B_C(H)` y emparejamiento `ν_C`.** El
    de M4: arista `u_L—v_R` si y sólo si `u` alcanza estrictamente a `v` en
    `H`. `ν_C(H)` es su emparejamiento máximo y, por Dilworth/M4,
    `w(P(H)) = n − ν_C(H)`.
12. **Holgura de arborescencia y colapso de comparabilidad.**
    `δ_arb(H) = μ(H) + 1 − L*(H)` y `κ(H) = ν_C(H) − ν_T(H)`. Por definición
    `κ(H) = L*(H) − w(P(H))` cuando se cumple `L* = n − ν_T`.
13. **Arista bifurcación→fusión (`F→M`).** Arista `(v, u) ∈ E(H)` con
    `outdeg_H(v) ≥ 2` y `indeg_H(u) ≥ 2`. Se cuenta `a_FM(H)` como el número
    de aristas `F→M` de `H`; `H` es **sin F→M** si `a_FM(H) = 0`.
14. **Criterio M6 de igualdad.** `H` satisface el criterio M6 si `a_FM(H) = 0`
    y `ν_T(H) = ν_C(H)`.

Terminología: se conserva `2_ciclo` frente a `cadena_simetrica`; `(1,1)` no se
equipara a 2-ciclos ni a tangentes; P3 y P5 son identidades; P1 y P2 siguen
siendo las dos únicas leyes empíricas del corte M1 sellado, sin cambios.
`holgura`, `arborescencia`, `colapso` y `arista F→M` describen sólo invariantes
del poset de alcanzabilidad y de la reducción transitiva de la condensación; no
renombran `2_ciclo`, `cadena_simetrica` ni `theta`.

## Afirmaciones congeladas y reglas de veredicto

1. **T6.1 (descomposición exacta de la holgura, teorema a demostrar o
   refutar).** Para todo DAG finito simple `H = (V, E)` con `|V| = n`, fuente y
   sumidero únicos, y `H` ya reducido transitivamente, se cumplen:
   - `L*(H) = n − ν_T(H)`;
   - `δ_arb(H) = μ(H) + 1 − L*(H) ≥ 0` y `κ(H) = ν_C(H) − ν_T(H) ≥ 0`;
   - `δ(H) = δ_arb(H) + κ(H)`.

   Veredicto de la nota: `DEMOSTRADA` si se da una demostración completa para
   todo DAG bajo estas hipótesis; `REFUTADA` si se exhibe un DAG simple con
   fuente y sumidero únicos que viole alguna de las tres propiedades. El JSON
   reporta:
   - `T6_1_CORPUS`: `IDENTIDAD_VERIFICADA` si en los 6,775 cortes sellados se
     cumplen las tres propiedades con 0 violaciones; en caso contrario
     `REFUTADA` con el primer testigo determinista.
   - `T6_1_DAGS_N5`: `IDENTIDAD_VERIFICADA` si se cumplen en los 10,831 DAGs
     válidos `1 ≤ n ≤ 5`; en caso contrario `REFUTADA` con el primer testigo.

2. **T6.2 (caracterización estructural de `δ_arb = 0`, teorema a demostrar o
   refutar).** Para todo DAG finito simple `H` con fuente y sumidero únicos y
   `H` reducido transitivamente:
   - `L*(H) ≤ μ(H) + 1`, es decir `δ_arb(H) ≥ 0`;
   - `δ_arb(H) = 0` si y sólo si `H` no tiene aristas bifurcación→fusión
     (`a_FM(H) = 0`).

   Veredicto de la nota: `DEMOSTRADA` si se da una demostración completa de
   ambas partes; `REFUTADA` si se exhibe un DAG bajo estas hipótesis con
   `δ_arb < 0`, o con `δ_arb = 0` y `a_FM > 0`, o con `δ_arb > 0` y
   `a_FM = 0`. El JSON reporta:
   - `T6_2_CORPUS`: `CONFIRMADA` si en los 6,775 cortes se cumple
     `(δ_arb = 0) ⇔ (a_FM = 0)` sin discrepancias; en caso contrario
     `REFUTADA` con el primer testigo.
   - `T6_2_DAGS_N5`: `CONFIRMADA` si se cumple en los 10,831 DAGs válidos;
     en caso contrario `REFUTADA` con el primer testigo.

3. **C6.3 (criterio exacto de igualdad, corolario a demostrar o refutar).**
   Para todo DAG finito simple `H` con fuente y sumidero únicos y `H` reducido
   transitivamente,
   \[
   \delta(H) = 0 \quad\Longleftrightarrow\quad
   a_{FM}(H) = 0 \;\text{ y }\; \nu_T(H) = \nu_C(H).
   \]
   Veredicto de la nota: `DEMOSTRADA` si es consecuencia demostrada de T6.1 y
   T6.2; `REFUTADA` si se exhibe un testigo de cualquiera de las dos
   direcciones. El JSON reporta `C6_3_CORPUS` y `C6_3_DAGS_N5` como
   `CONFIRMADA` si coinciden en todos los casos evaluados y `REFUTADA` si hay
   al menos una discrepancia (con el primer testigo determinista), junto a los
   recuentos `igualdades`, `criterio_M6`, `aciertos`, `falsos_positivos` y
   `falsos_negativos`.

   C6.3 no modifica la clase `E_M5` ni reabre `C5-E`. El testigo T3 de M5
   (`δ = 0`, `P ∉ E_M5`) debe satisfacer T6.1, T6.2 y C6.3; su condición de
   falso negativo de C5-E se conserva sin cambios.

4. **Sin hipótesis empíricas nuevas.** M6 no define fracciones, dominancias,
   umbrales `1/2` ni pruebas de significación. Los recuentos por familia,
   paquete, `λ`, `μ`, `w`, `δ`, `ν_T`, `ν_C`, `L*`, `δ_arb`, `κ` y `a_FM` son
   descriptivos y no alteran los veredictos teóricos ni la regla de parada.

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
  etiquetados con `1 ≤ n ≤ 5` vértices (asignación de cada par no ordenado a
  `ninguna arista`, `i→j` o `j→i`, filtrada por aciclicidad), se seleccionan los
  que tienen fuente y sumidero únicos, y sobre su reducción transitiva `H` se
  calculan las métricas M6.

## Salida congelada

`hipotesis_m6_holgura.json` llevará, en orden fijo y con rutas relativas:

- `experimento`, `definicion`, `preregistro` (`ruta`, `sha256`), `fuentes`
  (rutas relativas y `sha256` de los insumos sellados y de las referencias
  M3/M4/M5), `compuerta` (`|C|>=2`), `sha256_script`.
- `validaciones`: integridad, reproducción exacta de los 6,775 cortes sellados,
  coherencia con M3/M4 (`lam`, `mu`, `theta`, `hasse_edges`, `ancho` en los 355
  no-cadena y agregados), coherencia con M5 (`ancho`, `holgura`, `en_E_M5`,
  `cortes_no_cadena` y agregados), guarda del Lema 1, identidad T6.1 en el
  corpus, caracterización T6.2 en el corpus, criterio C6.3 en el corpus,
  enumeración exhaustiva de DAGs `n ≤ 5`, autotests sintéticos y determinismo;
  todas con `fallos = 0` salvo que la propia validación científica sea una
  refutación, que se reporta en sus campos de veredicto sin abortar la
  escritura. Cualquier fallo de integridad, reproducción, coherencia, guarda,
  autotest o determinismo sí aborta con RC 1 y no escribe el JSON.
- `resumen_corpus` y `resumen_familia` para `T3`, `wheels_29`, `pypi_90`:
  `paquetes`, `cortes`, `cadenas`, `no_cadenas`, `theta`, `igualdades`,
  `holgura_min`, `holgura_max`, `holgura_arb_min`, `holgura_arb_max`,
  `kappa_min`, `kappa_max`, `nu_T_min`, `nu_T_max`, `cortes_con_FM`,
  `cortes_sin_FM`, `discrepancias_T6_1`, `discrepancias_T6_2`,
  `discrepancias_C6_3`.
- `resumen_paquetes`: una entrada por paquete con `familia`, `paquete`,
  `cortes`, `cadenas`, `no_cadenas`, `theta`, `igualdades`, `holgura_min`,
  `holgura_max`, `holgura_arb_min`, `holgura_arb_max`, `kappa_min`,
  `kappa_max`, `cortes_con_FM`, `discrepancias_T6_1`, `discrepancias_T6_2`,
  `discrepancias_C6_3`.
- `cortes_no_cadena`: lista ordenada por `(familia, paquete, u, v)` con
  `familia`, `paquete`, `u`, `v`, `lam`, `mu`, `theta`, `ancho`, `holgura`,
  `nu_T`, `hojas_arb` (`L*`), `holgura_arb` (`δ_arb`), `nu_C`, `kappa`,
  `num_aristas_FM`, `pred_T6_2` (booleano `δ_arb == 0`), `pred_C6_3`
  (booleano `δ == 0`), `en_E_M5`.
- `T6_1_CORPUS`, `T6_1_DAGS_N5`, `T6_2_CORPUS`, `T6_2_DAGS_N5`, `C6_3_CORPUS`,
  `C6_3_DAGS_N5`, `veredictos`, `conteos_globales`.

## Validaciones obligatorias antes de escribir

Cualquier fallo de custodia, integridad o reproducción aborta con RC 1 y no
escribe `hipotesis_m6_holgura.json`:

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
   `f1afae041d06c095914ec33460dd5845a3b02e24e351937fc13549794769561b`;
   los `sha256` de los datos sellados, del prerregistro M6, del script M6 y de
   la referencia M5 se registran y no se altera ningún insumo.
2. **Reproducción sellada.** 149 paquetes; 6,775 cortes con reparto
   408 / 5,780 / 587; mismas claves `(u, v)` por paquete y mismos campos
   primitivos disponibles en cada fila sellada (`lam`, `cadena`, `dc`, `lado`,
   `M`, `F`, `R`, `FR`, `terminal`, `C2`/`C2_size`), con 0 discrepancias.
   Los totales por familia y por paquete coinciden con los sellados.
3. **Coherencia con M3, M4 y M5.** En los 355 cortes no-cadena, `lam`, `mu`,
   `theta`, `hasse_edges`, `ancho`, `holgura` y `en_E_M5` coinciden
   exactamente con `hipotesis_m3_theta.json`, `hipotesis_m4_ancho.json` e
   `hipotesis_m5_cota.json`; en el agregado y por familia coinciden `cortes`,
   `no_cadenas`, `theta`, `igualdades`, `cadenas` y `ancho2`. 0 discrepancias.
4. **Guarda del Lema 1.** En los 6,775 cortes, `D` tiene exactamente un bloque
   de grado de entrada 0 y es `[v]`, y exactamente uno de grado de salida 0 y
   es `[u]`; 0 fallos.
5. **Identidad T6.1 en el corpus.** En los 6,775 cortes se calculan `ν_T`,
   `ν_C`, `L* = n − ν_T`, `δ_arb`, `κ` y se verifican exactamente las
   identidades `L* = n − ν_T`, `δ = μ + 1 − w`, `κ = ν_C − ν_T`,
   `δ = δ_arb + κ`, `δ_arb ≥ 0` y `κ ≥ 0`; además se verifica que `L*` es el
   número de hojas de la arborescencia construida extendiendo un emparejamiento
   máximo de `B_T(H)` (certificado constructivo de la cota `L* ≤ n − ν_T`).
   0 violaciones; se cuentan `ν_T ≤ ν_C`, `ν_C ≤ n − 1` y `w ≥ 1`.
6. **Caracterización T6.2 en el corpus.** En los 6,775 cortes se contrasta
   exactamente `(δ_arb == 0)` con `(a_FM == 0)`; se reportan `cortes_con_FM`,
   `cortes_sin_FM`, `discrepancias_T6_2` y el primer testigo determinista si
   existe, en orden de familias `T3`, `wheels_29`, `pypi_90` y dentro de cada
   paquete y corte el orden sellado.
7. **Criterio C6.3 en el corpus.** En los 6,775 cortes se contrasta
   exactamente `(δ == 0)` con `(a_FM == 0 y ν_T == ν_C)`; se reportan
   `igualdades`, `criterio_M6`, `aciertos`, `falsos_positivos`,
   `falsos_negativos` y el primer testigo determinista si existe.
8. **Enumeración exhaustiva `n ≤ 5`.** Se enumeran todos los DAGs simples
   etiquetados con `1 ≤ n ≤ 5` vértices como en M5, se seleccionan los que
   tienen fuente y sumidero únicos (`10,831` válidos), se toma su reducción
   transitiva `H`, se calculan `w` por fuerza bruta exacta y también por
   emparejamiento `ν_C`, `μ`, `ν_T`, `L*`, `δ`, `δ_arb`, `κ` y `a_FM`, y se
   contrastan T6.1, T6.2 y C6.3 en el mismo orden determinista. Se reportan
   totales, identidades T6.1, discrepancias T6.2, discrepancias C6.3, recuentos
   de igualdad/criterio y primer testigo si existe. Se exige coherencia con
   M5: `10,831` DAGs válidos y el mismo número de igualdades `δ = 0` que en
   `hipotesis_m5_cota.json`.
9. **Autotests sintéticos.** DAGs de control antes de medir el corpus, con `w`
   verificado además por fuerza bruta sobre todos los subconjuntos para
   `n ≤ 7` y, para T3, con `w` ya congelado en M5. Los 10 DAGs de M5 deben
   reproducir sus campos congelados (`μ`, `w`, `δ`, `E_M5`), y los campos M6
   deben coincidir con la siguiente tabla congelada (`#FM` = `a_FM`):

   | caso | `n` | `μ` | `w` | `ν_T` | `L*` | `δ` | `δ_arb` | `κ` | `#FM` |
   |---|---|---:|---:|---:|---:|---:|---:|---:|---:|
   | `cadena_1_vertice` | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
   | `cadena_5_vertices` | 5 | 0 | 1 | 4 | 1 | 0 | 0 | 0 | 0 |
   | `cadena_con_arco_transitivo` | 4 | 0 | 1 | 3 | 1 | 0 | 0 | 0 | 0 |
   | `diamante` | 4 | 1 | 2 | 2 | 2 | 0 | 0 | 0 | 0 |
   | `theta_5_bloques` | 5 | 1 | 2 | 3 | 2 | 0 | 0 | 0 | 0 |
   | `abanico_3_ramas` | 5 | 2 | 3 | 2 | 3 | 0 | 0 | 0 | 0 |
   | `diamante_con_tallo_serie_cadena` | 5 | 1 | 2 | 3 | 2 | 0 | 0 | 0 | 0 |
   | `dos_diamantes_en_serie` | 7 | 2 | 2 | 4 | 3 | 1 | 0 | 1 | 0 |
   | `n_extendido_con_fuente_sumidero` | 6 | 2 | 2 | 4 | 2 | 1 | 1 | 0 | 1 |
   | `union_paralela_diamante_tallo_y_cadena` | 6 | 2 | 3 | 3 | 3 | 0 | 0 | 0 | 0 |
   | `testigo_T3_M5` | 17 | 9 | 10 | 7 | 10 | 0 | 0 | 0 | 0 |

   El caso `testigo_T3_M5` usa las 25 aristas de Hasse internas ya verificadas
   contra `hipotesis_m3_theta.json` y la nota M5; se comprueba además que su
   `#FM = 0`, `ν_T = ν_C = 7`, que satisface C6.3 y que sigue fuera de
   `E_M5`. Cualquier diferencia en la tabla es fallo de autotest y aborta con
   RC 1. Se comprueba también que `dos_diamantes_en_serie` realiza la
   obstrucción pura de comparabilidad (`κ = 1`, `δ_arb = 0`) y
   `n_extendido_con_fuente_sumidero` la obstrucción pura de arborescencia
   (`δ_arb = 1`, `κ = 0`).
10. **Determinismo y custodia.** Cero `float`, cero rutas absolutas locales,
    cero reloj, cero red dentro del artefacto; dos ejecuciones consecutivas con
    `PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.14 -B` producen el
    mismo JSON byte a byte (`cmp` RC 0); sólo se escribe
    `hipotesis_m6_holgura.json` en este directorio; ningún perímetro externo se
    modifica.

## Regla de veredicto y parada

Se ejecuta **una sola** corrida oficial. No se ajustan definiciones, corpus,
algoritmo de emparejamiento, reducción transitiva, enumeración `n ≤ 5`,
umbrales ni afirmaciones después de ver los datos. No se abre una segunda
variante ni se añaden hipótesis ad hoc. Sea cual sea el resultado (incluida la
refutación de T6.1, T6.2 o C6.3, si ocurriera), se documenta tal cual en
`NOTA_M6_HOLGURA.md`, `LEEME.md`, `REGISTRO_MATEMATICO.md` y
`NOTA_MATEMATICA_M1.md`, sin tocar los artefactos M1.1–M1.15, M2 OOS, M3, M4
ni M5, sin mover el tag `corte-m1-v1` y sin modificar ningún dato sellado.
