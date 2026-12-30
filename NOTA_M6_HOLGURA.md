# Nota M6 holgura — descomposición exacta `δ = δ_arb + κ` y criterio de igualdad

Nota de cierre de la línea **M6 holgura** de `investigacion-relevo-marco`. El
prerregistro congelado `PREREGISTRO_M6_HOLGURA.md` (commit `64a774e`, sha256
`acd8156b27490e854ded6479114caa20126c7f2695f86cf01f335ae1aeca886e`) fija el
alcance, las definiciones, las afirmaciones, las validaciones y la regla de parada
**antes** de crear el script, de medir el corpus o de buscar contraejemplos.
Este documento demuestra T6.1, T6.2 y C6.3, reporta que el testigo T3 de M5
satisface el criterio exacto de igualdad sin pertenecer a `E_M5` y no reabre
M1.15, M2 OOS, M3 theta, M4 ancho ni M5 cota.

- Script: `hipotesis_m6_holgura.py`, sha256
  `d6c091c4276eeaec3d043fbfebe3d2b5963f5dd7869a152a16ee43e26ee92beb`.
- Salida oficial: `hipotesis_m6_holgura.json`, sha256
  `4c9f7b0f80c647156d33bd21a91044ca58209cae3bdf2d3597ff9a411097e92e`.
- Corrida oficial única; dos ejecuciones consecutivas dan el mismo JSON byte a
  byte (`cmp` RC 0). Sólo `int` y `Fraction`; cero `float`, cero red, cero
  reloj, cero rutas absolutas locales.
- El tag `corte-m1-v1` (`9523ed7`) no se mueve y ningún perímetro sellado
  externo se toca.

---

## 1. Definiciones congeladas

Se conservan sin cambios las definiciones de M5 (`PREREGISTRO_M5_COTA.md` §2):
DAG simple `H = (V, E)` con fuente única `s` y sumidero único `t`, `λ = |V(H)|`
y `H` ya reducido transitivamente (diagrama de Hasse de la condensación `D`);
poset de alcanzabilidad `P(H)`; ancho `w(P(H))`; exceso
`μ(H) = |E(H)| − (λ − 1)`; holgura `δ(H) = μ(H) + 1 − w(P(H))`. Se añaden:

8. **Arborescencia generadora desde la fuente.** Subconjunto `A ⊆ E(H)` de
   `n − 1` aristas en el que cada vértice `v ≠ s` tiene exactamente una arista
   entrante en `A`. En un DAG con fuente única esto equivale a que todo vértice
   sea alcanzable desde `s` en `A`. Las **hojas** de `A` son los vértices con
   grado de salida `0` en `A`; para `n = 1`, `A = ∅` y la única hoja es el
   propio vértice.
9. **Mínimo de hojas `L*(H)`.** Mínimo número de hojas de una arborescencia
   generadora de `H` orientada desde `s`.
10. **Grafo bipartito de Hasse `B_T(H)` y emparejamiento `ν_T`.** Copia
    izquierda `V_L` (padres) y copia derecha `V_R` (hijos), con arista
    `u_L—v_R` si y sólo si `(u, v) ∈ E(H)`. `ν_T(H)` es el tamaño máximo de un
    emparejamiento de `B_T(H)`, calculado con el algoritmo exacto de M4.
11. **Grafo bipartito de comparabilidad `B_C(H)` y emparejamiento `ν_C`.** Arista
    `u_L—v_R` si y sólo si `u` alcanza estrictamente a `v` en `H`. Por
    Dilworth/M4, `w(P(H)) = n − ν_C(H)`.
12. **Holgura de arborescencia y colapso de comparabilidad.**
    `δ_arb(H) = μ(H) + 1 − L*(H)` y `κ(H) = ν_C(H) − ν_T(H)`.
13. **Arista bifurcación→fusión (`F→M`).** Arista `(v, u) ∈ E(H)` con
    `outdeg_H(v) ≥ 2` e `indeg_H(u) ≥ 2`. Se cuenta `a_FM(H)` como el número de
    aristas `F→M`; `a_FM(H) = 0` significa que `H` no tiene aristas `F→M`.
14. **Criterio M6 de igualdad.** `H` lo satisface si `a_FM(H) = 0` y
    `ν_T(H) = ν_C(H)`.

Terminología: `2_ciclo` frente a `cadena_simetrica` se conserva; `(1,1)` no se
equipara a 2-ciclos ni a tangentes; P3 y P5 son identidades; P1 y P2 siguen
siendo las dos únicas leyes empíricas del corte M1 sellado, sin cambios.
`holgura`, `arborescencia`, `colapso` y `arista F→M` describen sólo invariantes
del poset de alcanzabilidad y de la reducción transitiva de la condensación; no
renombran `2_ciclo`, `cadena_simetrica` ni `theta`.

---

## 2. Proposiciones teóricas y demostración

**Proposición 1 (T6.1, descomposición exacta de la holgura).**
Para todo DAG finito simple `H = (V, E)` con `|V| = n`, fuente y sumidero
únicos y `H` ya reducido transitivamente, se cumplen:
- `L*(H) = n − ν_T(H)`;
- `δ_arb(H) = μ(H) + 1 − L*(H) ≥ 0` y `κ(H) = ν_C(H) − ν_T(H) ≥ 0`;
- `δ(H) = δ_arb(H) + κ(H)`.

*Demostración.*

**(a) `L*(H) = n − ν_T(H)`.** Sea `A` una arborescencia generadora desde `s`
con `ℓ = L(A)` hojas, es decir `n − ℓ` vértices no hoja. Para cada vértice no
hoja `u` elíjase una arista saliente suya en `A`; las `n − ℓ` aristas elegidas
tienen colas distintas y cabezas distintas, porque en una arborescencia cada
vértice distinto de `s` tiene una única arista entrante, de modo que dos padres
distintos no pueden compartir hijo. Forman un emparejamiento de `B_T(H)` de
tamaño `n − ℓ`; por tanto `ν_T(H) ≥ n − L(A)` y `L(A) ≥ n − ν_T(H)`. Tomando
mínimo sobre `A`, `L*(H) ≥ n − ν_T(H)`.

Recíprocamente, sea `M` un emparejamiento máximo de `B_T(H)`, con
`U = {u : u_L` emparejado en `M`}` (colas) y
`W = {v : v_R` emparejado en `M`}` (cabezas); `|U| = |W| = ν_T(H)`. Se define
un padre `p(v)` para cada `v ≠ s`:
- si `v ∈ W`, `p(v)` es la cola de la arista de `M` que llega a `v_R`;
- si `v ∉ W`, como `v ≠ s` y `s` es la fuente única, `v` tiene algún vecino
  entrante `x` en `H`; si `x ∉ U`, entonces `x_L` y `v_R` estarían ambos sin
  emparejar y `M ∪ {x_L v_R}` sería un emparejamiento mayor, en contra de la
  maximalidad de `M`. Así `x ∈ U`; se elige `p(v) = x`.

Sea `A = {(p(v), v) : v ≠ s} ⊆ E(H)`. Tiene `n − 1` aristas y cada `v ≠ s`
tiene exactamente una arista entrante; como `H` es acíclico, siguiendo las
aristas entrantes hacia atrás desde cualquier vértice se termina en el único
vértice sin arista entrante en `A`, que es `s`. Por tanto `A` es una
arborescencia generadora desde `s`. Todo `u ∈ U` es padre de su cabeza
emparejada, luego no es hoja; ningún padre pertenece a `V \ U`, luego las hojas
son exactamente `V \ U` y `L(A) = n − |U| = n − ν_T(H)`. Así
`L*(H) ≤ n − ν_T(H)`, y con la desigualdad anterior se obtiene la igualdad.

**(b) `δ_arb(H) ≥ 0`.** Sea `A` cualquier arborescencia generadora con `ℓ`
hojas. El sumidero `t` tiene grado de salida `0` en `H`, luego es hoja de `A`.
Toda otra hoja `v ≠ t`, por ser `t` el sumidero único, tiene
`outdeg_H(v) ≥ 1`; como `outdeg_A(v) = 0`, todas sus aristas salientes en `H`
quedan fuera de `A`, y en particular hay al menos una. Hojas distintas tienen
colas distintas, luego hay al menos `ℓ − 1` aristas en `E(H) \ A`. Como
`|E(H) \ A| = |E(H)| − (n − 1) = μ(H)`, se tiene `ℓ − 1 ≤ μ(H)`, es decir
`L(A) ≤ μ(H) + 1`. Tomando mínimo sobre `A`, `L*(H) ≤ μ(H) + 1`, de donde
`δ_arb(H) = μ(H) + 1 − L*(H) ≥ 0`.

**(c) `κ(H) ≥ 0`.** Toda arista de Hasse `(u, v) ∈ E(H)` es una comparación
estricta `u < v` en `P(H)`, así que `B_T(H)` es un subgrafo de `B_C(H)`. Todo
emparejamiento de `B_T(H)` lo es de `B_C(H)`, luego
`κ(H) = ν_C(H) − ν_T(H) ≥ 0`.

**(d) `δ(H) = δ_arb(H) + κ(H)`.** Por Dilworth/M4,
`w(P(H)) = n − ν_C(H)`. Usando (a),
`δ(H) = μ(H) + 1 − w(P(H)) = μ(H) + 1 − n + ν_C(H)`
`= (μ(H) + 1 − (n − ν_T(H))) + (ν_C(H) − ν_T(H))`
`= δ_arb(H) + κ(H)`. `∎`

**Proposición 2 (T6.2, caracterización estructural de `δ_arb = 0`).**
Para todo DAG finito simple `H` con fuente y sumidero únicos y `H` reducido
transitivamente,
\[
\delta_{arb}(H) = 0 \quad\Longleftrightarrow\quad a_{FM}(H) = 0.
\]

*Demostración.* Por la Proposición 1, `L*(H) ≤ μ(H) + 1` y `L*(H)` es el mínimo
de `L(A)` sobre las arborescencias generadoras; por tanto
`δ_arb(H) = 0` equivale a `L*(H) = μ(H) + 1`, y como toda arborescencia cumple
`L(A) ≤ μ(H) + 1`, equivale a que **toda** arborescencia `A` cumpla
`L(A) = μ(H) + 1`.

**(⇐) `a_FM(H) = 0 ⇒ δ_arb(H) = 0`.** Sea `A` una arborescencia generadora
cualquiera. Si un vértice no hoja `v` de `A` tuviera una arista saliente
`v → u ∈ E(H) \ A`, entonces `outdeg_H(v) ≥ 2` (pues ya tiene al menos una
arista saliente en `A`); como no hay aristas `F→M`, `indeg_H(u) = 1`. Pero
`u ≠ s` tiene una arista entrante en `A`, y la única arista de `H` que entra en
`u` es `v → u`; por tanto `v → u ∈ A`, contradicción. Así, toda arista de
`E(H) \ A` tiene cola en una hoja de `A`.

Si una hoja `v ≠ t` tuviera `outdeg_H(v) ≥ 2`, eligiendo una arista saliente
`v → u` se tendría `indeg_H(u) = 1` (no hay `F→M`), y la arista entrante de `u`
en `A` forzaría `v → u ∈ A`, contradiciendo que `v` es hoja. Luego toda hoja
`v ≠ t` tiene `outdeg_H(v) = 1`, exactamente una arista saliente en `H`, y como
`v` es hoja en `A` esa única arista está en `E(H) \ A`. Recíprocamente, toda
arista de `E(H) \ A` tiene cola en una hoja distinta de `t`, y las hojas tienen
colas distintas. Por tanto `|E(H) \ A| = L(A) − 1`. Como
`|E(H) \ A| = μ(H)`, se concluye `L(A) = μ(H) + 1` para toda arborescencia `A`,
y `δ_arb(H) = 0`.

**(⇒) `δ_arb(H) = 0 ⇒ a_FM(H) = 0`.** Supóngase que existe una arista
`F→M`, es decir `v → u ∈ E(H)` con `outdeg_H(v) ≥ 2` e `indeg_H(u) ≥ 2`. Sea
`A` una arborescencia generadora. Si `L(A) ≤ μ(H)`, ya se tiene
`L*(H) ≤ μ(H)` y `δ_arb(H) ≥ 1`. Si `L(A) = μ(H) + 1`, entonces en la
desigualdad `L(A) − 1 ≤ |E(H) \ A| = μ(H)` hay igualdad: cada hoja `v ≠ t`
aporta exactamente una arista a `E(H) \ A` y ninguna arista fuera de `A` tiene
cola no hoja. Como `outdeg_H(v) ≥ 2`, `v` no puede ser hoja de `A` (una hoja
tendría `outdeg_H(v) = 1` por el argumento de igualdad); luego `v` es no hoja y
todas sus aristas salientes en `H` están en `A`; en particular `v → u ∈ A`.
Como `indeg_H(u) ≥ 2`, existe otra arista `w → u ∈ E(H)` con `w ≠ v`; no está
en `A`, porque `u` ya tiene su única arista entrante `v → u` en `A`. Por la
condición de igualdad, `w` es hoja de `A` y `outdeg_H(w) = 1`, con única arista
saliente `w → u`.

Se define `A' = (A \ {v → u}) ∪ {w → u}`. Es un subconjunto de `E(H)` con
`n − 1` aristas, acíclico y con cada `x ≠ s` con una única arista entrante,
luego es una arborescencia generadora desde `s`. En `A'`, `v` conserva al menos
`outdeg_H(v) − 1 ≥ 1` aristas salientes (sigue siendo no hoja), `w` pasa a
tener la arista saliente `w → u` (deja de ser hoja) y los demás vértices no
cambian su grado de salida. El número de no hojas aumenta en uno, luego
`L(A') = L(A) − 1 = μ(H)`. Por tanto `L*(H) ≤ μ(H)`, es decir
`δ_arb(H) = μ(H) + 1 − L*(H) ≥ 1`. Contrapositiva: `δ_arb(H) = 0` implica
`a_FM(H) = 0`. `∎`

**Proposición 3 (C6.3, criterio exacto de igualdad).**
Para todo DAG finito simple `H` con fuente y sumidero únicos y `H` reducido
transitivamente,
\[
\delta(H) = 0 \quad\Longleftrightarrow\quad
a_{FM}(H) = 0 \;\text{ y }\; \nu_T(H) = \nu_C(H).
\]

*Demostración.* Por la Proposición 1,
`δ(H) = δ_arb(H) + κ(H)` con `δ_arb(H) ≥ 0` y `κ(H) = ν_C(H) − ν_T(H) ≥ 0`.
Una suma de dos no negativos es cero si y sólo si ambos son cero. Por la
Proposición 2, `δ_arb(H) = 0 ⇔ a_FM(H) = 0`, y por definición
`κ(H) = 0 ⇔ ν_C(H) = ν_T(H)`. `∎`

C6.3 no modifica la clase `E_M5` ni reabre C5-E: el criterio es una
caracterización exacta de `δ = 0` en términos de `H`, no una nueva clase
recursiva. El testigo T3 de M5 (`δ = 0`, `P ∉ E_M5`) satisface C6.3 con
`a_FM = 0` y `ν_T = ν_C = 7`.

---

## 3. Resultado oficial (corrida única)

Corpus sellado: **149 paquetes y 6,775 cortes** (`T3` 30/408, `wheels_29`
29/5,780, `pypi_90` 90/587). Reproducción exacta: 75,094 campos primitivos
comparados, **0 discrepancias**; mismas claves `(u, v)` por paquete. Coherencia
con M3: 355 cortes no-cadena, 1,420 campos (`lam`, `mu`, `theta`,
`hasse_edges`), 0 discrepancias. Coherencia con M4: 355 cortes no-cadena, 1,420
campos (`lam`, `mu`, `theta`, `ancho`), 0 discrepancias. Coherencia con M5: 355
cortes no-cadena, 2,130 campos (`lam`, `mu`, `theta`, `ancho`, `holgura`,
`en_E_M5`, etc.), 0 discrepancias. Guarda del Lema 1: **6,775/6,775**, 0
fallos. Autotests sintéticos: **11/11**, 0 fallos. Determinismo: `cmp` RC 0; 0
`float`, 0 rutas absolutas.

### 3.1 Veredictos

| afirmación | regla | dato | veredicto |
|---|---|---|---|
| **T6.1** (`L* = n − ν_T`, `δ_arb ≥ 0`, `κ ≥ 0`, `δ = δ_arb + κ`) | demostración completa o contraejemplo | Proposición 1 (demostración); corpus 6,775/6,775 identidades y 6,775 arborescencias certificadas; `n ≤ 5`: 10,831/10,831 identidades | **`DEMOSTRADA`** |
| `T6_1_CORPUS` | 0 discrepancias en 6,775 cortes | 6,775 identidades, 6,775 arborescencias certificadas, 0 discrepancias | **`IDENTIDAD_VERIFICADA`** |
| `T6_1_DAGS_N5` | 0 discrepancias en 10,831 DAGs válidos | 10,831 identidades, 0 discrepancias | **`IDENTIDAD_VERIFICADA`** |
| **T6.2** (`δ_arb = 0 ⇔ a_FM = 0`) | demostración completa o contraejemplo | Proposición 2 (demostración); corpus 6,775/6,775 confirmados; `n ≤ 5`: 10,831/10,831 confirmados | **`DEMOSTRADA`** |
| `T6_2_CORPUS` | 0 discrepancias en 6,775 cortes | 26 cortes con `F→M`, 6,749 sin `F→M`, 0 discrepancias | **`CONFIRMADA`** |
| `T6_2_DAGS_N5` | 0 discrepancias en 10,831 DAGs válidos | 10,831 confirmados, 0 discrepancias | **`CONFIRMADA`** |
| **C6.3** (`δ = 0 ⇔ a_FM = 0 ∧ ν_T = ν_C`) | consecuencia demostrada de T6.1/T6.2 | Proposición 3 (corolario); corpus 6,747/6,747 criterio y 6,775/6,775 aciertos; `n ≤ 5`: 10,831/10,831 | **`DEMOSTRADA`** |
| `C6_3_CORPUS` | etiqueta `CONFIRMADA`/`REFUTADA` | 6,747 igualdades, 6,747 criterio, 6,775 aciertos, 0 FP, 0 FN | **`CONFIRMADA`** |
| `C6_3_DAGS_N5` | etiqueta `CONFIRMADA`/`REFUTADA` | 10,831 igualdades, 10,831 criterio, 10,831 aciertos, 0 discrepancias | **`CONFIRMADA`** |

No se ajustan definiciones, corpus, algoritmo de emparejamiento ni afirmaciones
tras ver los datos. Las verificaciones en corpus y `n ≤ 5` son certificados
exactos adicionales de los teoremas, no leyes empíricas nuevas.

### 3.2 Censo por familia

| familia | paquetes | cortes | cadenas | no-cadenas | `theta` | igualdades | con `F→M` | sin `F→M` | `δ_min` | `δ_max` | `δ_arb_max` | `κ_max` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `T3` | 30 | 408 | 385 | 23 | 8 | 405 | 3 | 405 | 0 | 1 | 1 | 0 |
| `wheels_29` | 29 | 5,780 | 5,480 | 300 | 79 | 5,762 | 17 | 5,763 | 0 | 1,114 | 944 | 170 |
| `pypi_90` | 90 | 587 | 555 | 32 | 9 | 580 | 6 | 581 | 0 | 12 | 12 | 1 |
| **total** | **149** | **6,775** | **6,420** | **355** | **96** | **6,747/6,775** | **26** | **6,749** | **0** | **1,114** | **944** | **170** |

El total de igualdades es **6,747** (`T3` 405, `wheels_29` 5,762, `pypi_90`
580); `δ_arb_min = κ_min = 0` en el total y en las tres familias; `ν_T` varía
en `1..17` (`T3`), `1..747` (`wheels_29`) y `1..10` (`pypi_90`), global
`1..747`. Las tres familias tienen 0 discrepancias en T6.1, T6.2 y C6.3.

Distribución de `δ` en los 6,775 cortes:
`0: 6,747, 1: 14, 2: 4, 3: 3, 4: 1, 5: 1, 9: 1, 12: 1, 806: 2, 1,114: 1`.
Todos los cortes con `δ > 0` (28) son no-cadena; los 327 no-cadena restantes
tienen `δ = 0`. Por familia, `δ > 0` se reparte en `T3` 3, `wheels_29` 18 y
`pypi_90` 7.

Descomposición de los 28 cortes con `δ > 0` según `(δ_arb > 0, κ > 0)`:
- `22` sólo `δ_arb > 0` (y por T6.2 con `a_FM > 0`, `κ = 0`);
- `4` con ambas obstrucciones (`δ_arb > 0` y `κ > 0`);
- `2` sólo `κ > 0` (`δ_arb = 0`, `a_FM = 0`, `κ = 1`).

Los 6 cortes con `κ > 0` son no-cadena: `wheels_29` 5 (`anthropic` con
`κ = 170`, `huggingface_hub` con `κ = 4`, `openai` con `κ = 1` en dos cortes y
`prefect` con `κ = 1`) y `pypi_90` 1 (`markdown-it-py` con `κ = 1`); `T3` no
tiene ningún corte con `κ > 0`. Los 26 cortes con `F→M` son `T3` 3
(`nest:packages/common` 2 y `nest:packages/core` 1), `wheels_29` 17 y
`pypi_90` 6; todos tienen `δ_arb > 0` por T6.2.

El corte con mayor holgura (`anthropic`, `wheels_29`) tiene `λ = 2,051`,
`μ = 2,247`, `w = 1,134`, `ν_T = 747`, `L* = 1,304`, `δ = 1,114`,
`δ_arb = 944`, `ν_C = 917`, `κ = 170` y `a_FM = 1,454`: ambas obstrucciones
contribuyen a la holgura. Los histogramas completos, las tablas por paquete y
la lista de los 355 cortes no-cadena con `lam`, `mu`, `theta`, `ancho`,
`holgura`, `nu_T`, `hojas_arb`, `holgura_arb`, `nu_C`, `kappa`,
`num_aristas_FM`, `pred_T6_2`, `pred_C6_3` y `en_E_M5` están en
`hipotesis_m6_holgura.json` (`resumen_corpus`, `resumen_familia`,
`resumen_paquetes`, `cortes_no_cadena`). Son recuentos descriptivos y no
alteran los veredictos.

### 3.3 Testigos de separación

Los dos mecanismos de la descomposición son independientes y ambos aparecen:

- **`dos_diamantes_en_serie`** (`n = 7`, aristas
  `(0,1),(0,2),(1,3),(2,3),(3,4),(3,5),(4,6),(5,6)`): dos diamantes unidos en
  serie por el vértice `3`; `μ = 2`, `w = 2`, `ν_T = 4`, `L* = 3`,
  `δ = 1`, `δ_arb = 0`, `κ = 1`, `a_FM = 0`. Es una obstrucción **pura de
  comparabilidad**: la arborescencia mínima ya alcanza `μ + 1 = 3` hojas, pero
  el emparejamiento de comparabilidad gana una unidad sobre el de Hasse.
- **`n_extendido_con_fuente_sumidero`** (`n = 6`, aristas
  `(0,1),(0,2),(1,3),(2,3),(2,4),(3,5),(4,5)`): poset `N` extendido con fuente
  `0` y sumidero `5`; `μ = 2`, `w = 2`, `ν_T = 4`, `L* = 2`, `δ = 1`,
  `δ_arb = 1`, `κ = 0`, `a_FM = 1` (arista `2→3`). Es una obstrucción **pura de
  arborescencia**: `ν_T = ν_C` pero la arista `F→M` impide una arborescencia con
  `μ + 1 = 3` hojas.
- **Testigo T3 de M5** (`T3:nest:packages/common:index.ts→pipes/index.ts`,
  `λ = 17`, `μ = 9`, `w = 10`, `δ = 0`): `ν_T = ν_C = 7`, `L* = 10`,
  `δ_arb = 0`, `κ = 0`, `a_FM = 0`, `P ∉ E_M5`. Satisface T6.1, T6.2 y C6.3 y
  conserva intacta su condición de falso negativo de C5-E.

### 3.4 Enumeración exhaustiva `1 ≤ n ≤ 5`

Se enumeran todos los DAGs simples etiquetados `1 ≤ n ≤ 5`, se filtran los
acíclicos y los de fuente y sumidero únicos, se toma su reducción transitiva
`H`, se calcula `w` por fuerza bruta exacta y también por `ν_C`, y se calculan
`μ`, `ν_T`, `L*`, `δ`, `δ_arb`, `κ` y `a_FM`. Se contrastan T6.1, T6.2 y C6.3
en orden determinista.

| `n` | DAGs examinados | acíclicos | válidos | `disc. T6.1` | `disc. T6.2` | `disc. C6.3` | igualdades `δ = 0` | criterio M6 | aciertos |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 0 | 0 | 0 | 1 | 1 | 1 |
| 2 | 3 | 3 | 2 | 0 | 0 | 0 | 2 | 2 | 2 |
| 3 | 27 | 25 | 12 | 0 | 0 | 0 | 12 | 12 | 12 |
| 4 | 729 | 543 | 216 | 0 | 0 | 0 | 216 | 216 | 216 |
| 5 | 59,049 | 29,281 | 10,600 | 0 | 0 | 0 | 10,600 | 10,600 | 10,600 |
| **total** | **59,809** | **29,853** | **10,831** | **0** | **0** | **0** | **10,831** | **10,831** | **10,831** |

No hay discrepancias de T6.1, T6.2 ni C6.3 en `n ≤ 5`; los 10,831 DAGs válidos
tienen `δ = 0` y satisfacen el criterio M6, en coherencia con M5 (mismos 10,831
válidos y mismas 10,831 igualdades). El primer ejemplo sintético con `δ > 0` es
`n_extendido_con_fuente_sumidero` (`n = 6`, `δ = 1`); el primer ejemplo sintético
con `κ > 0` es `dos_diamantes_en_serie` (`n = 7`, `κ = 1`).

### 3.5 Autotests sintéticos

| caso | `n` | `μ` | `w` | `ν_T` | `L*` | `δ` | `δ_arb` | `κ` | `#FM` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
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

11/11 casos, 0 fallos; para `n ≤ 7` se verificó adicionalmente `w` por fuerza
bruta sobre todos los subconjuntos (`ancho_bruto = ancho`), y en
`testigo_T3_M5` se comprobó que las 25 aristas de Hasse internas coinciden con
las de `hipotesis_m3_theta.json`, que `a_FM = 0`, `ν_T = ν_C = 7`, que satisface
C6.3 y que sigue fuera de `E_M5`.

---

## 4. Validaciones y control

1. **Integridad:** `marco.py` `053188c5…45e6d1`, `geometria.py`
   `b905415e…636ef`, `exacto.py` `68a38bff…0f00f8d`, `hipotesis_m3_theta.py`
   `d6841ca3…35eab`, `hipotesis_m3_theta.json` `88cf7bab…cc47f`,
   `hipotesis_m4_ancho.py` `327ec909…1f8481`, `hipotesis_m4_ancho.json`
   `6f258a58…7a63da`, `hipotesis_m5_cota.py` `2e3f51be…591045`,
   `hipotesis_m5_cota.json` `a1574bbd…16503d8`, `PREREGISTRO_M5_COTA.md`
   `f1afae04…69561b`, `NOTA_M5_COTA.md` `c1416e55…2887079`, `PREREGISTRO_M6_HOLGURA.md`
   `acd8156b…eca886e` y `hipotesis_m6_holgura.py` `d6c091c4…6ee92beb`, con los
   hashes esperados; `sha256` de fuentes y prerregistro registrados (0 fallos).
   Fuentes: T3 (`grafos_t3.json` `13336a38…74dce`, `cortes_t3.json`
   `4906a42f…5bd89`), `wheels_29` (`grafos_29.json` `9f8f687e…76033`,
   `relevo_wheels_29.json` `d6a19dd3…b3533`), `pypi_90` (`grafos_pypi.json`
   `2720f856…8e542`, `resultado_replica_pypi.json` `2ca48f57…105c1`), todas en
   solo lectura.
2. **Reproducción sellada:** 149 paquetes, 6,775 cortes (408 / 5,780 / 587);
   75,094 campos comparados, 0 discrepancias; totales por familia y paquete
   coincidentes con los sellados.
3. **Coherencia con M3:** en los 355 cortes no-cadena, `lam`, `mu`, `theta` y
   `hasse_edges` coinciden con `hipotesis_m3_theta.json`; 1,420 campos
   comparados, 0 discrepancias.
4. **Coherencia con M4:** en los 355 cortes no-cadena, `lam`, `mu`, `theta` y
   `ancho` coinciden con `hipotesis_m4_ancho.json`; 1,420 campos comparados, 0
   discrepancias.
5. **Coherencia con M5:** en los 355 cortes no-cadena coinciden `ancho`,
   `holgura` y `en_E_M5`, y coinciden los agregados de cortes, no-cadena,
   `theta` e igualdades; 2,130 campos comparados, 0 discrepancias.
6. **Guarda del Lema 1:** en los 6,775 cortes, `D` tiene exactamente un bloque
   de entrada 0 (`[v]`) y uno de salida 0 (`[u]`); 0 fallos.
7. **T6.1 en el corpus:** en los 6,775 cortes se verifican exactamente
   `L* = n − ν_T`, `δ = μ + 1 − w`, `κ = ν_C − ν_T`, `δ = δ_arb + κ`,
   `δ_arb ≥ 0`, `κ ≥ 0`, `ν_T ≤ ν_C`, `ν_C ≤ n − 1` y `w ≥ 1`; además se
   certifica en cada corte una arborescencia generadora con exactamente
   `L* = n − ν_T` hojas extendiendo un emparejamiento máximo de `B_T(H)`:
   6,775/6,775 identidades y 6,775 arborescencias certificadas, 0
   discrepancias.
8. **T6.2 en el corpus:** se contrasta `(δ_arb == 0)` con `(a_FM == 0)` en
   los 6,775 cortes: 26 con `F→M`, 6,749 sin `F→M`, 6,775 confirmados, 0
   discrepancias.
9. **C6.3 en el corpus:** se contrasta `(δ == 0)` con
   `(a_FM == 0 ∧ ν_T == ν_C)`: 6,747 igualdades, 6,747 criterio, 6,775
   aciertos, 0 falsos positivos, 0 falsos negativos.
10. **Enumeración `n ≤ 5`:** 59,809 DAGs examinados, 29,853 acíclicos, 10,831
    válidos, 0 discrepancias T6.1/T6.2/C6.3, 10,831 igualdades, 10,831
    criterio y 10,831 aciertos; coherencia con M5 en 10,831 válidos y 10,831
    igualdades.
11. **Autotests:** 11/11, 0 fallos.
12. **Determinismo y custodia:** 0 `float`, 0 rutas absolutas, sin reloj; dos
    corridas con `PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.14 -B
    hipotesis_m6_holgura.py` producen el mismo JSON byte a byte (`cmp` RC 0);
    sólo se escribe `hipotesis_m6_holgura.json` en este directorio.

---

## 5. Límites y regla de parada

- M6 no reabre M1.15, M2 OOS, M3 theta, M4 ancho ni M5 cota, no cambia P1/P2 ni
  su estado en T3, no toca artefactos M1.1–M1.15/M2/M3/M4/M5, no mueve el tag
  `corte-m1-v1` y no modifica datos ni perímetros sellados.
- **T6.1, T6.2 y C6.3 quedan demostradas** como teoremas para todo DAG finito
  simple con fuente y sumidero únicos y reducción transitiva; las verificaciones
  en 6,775 cortes y en 10,831 DAGs `n ≤ 5` son certificados exactos adicionales,
  no leyes empíricas.
- C6.3 caracteriza `δ = 0` mediante `a_FM = 0` y `ν_T = ν_C`, pero **no**
  caracteriza estructuralmente la condición `ν_T = ν_C` más allá de la igualdad
  de los dos emparejamientos máximos, no da una fórmula general para la
  distribución de `δ`, `δ_arb` o `κ` y no caracteriza qué topologías de software
  realizan cada obstrucción.
- M6 no modifica `E_M5` ni sustituye C5-E: el testigo T3 satisface C6.3 y sigue
  fuera de `E_M5`, de modo que C6.3 no implica pertenencia a `E_M5` ni reabre la
  refutación de C5-E de M5.
- La confirmación de T6.2 y C6.3 en `n ≤ 5` es una observación finita de ese
  rango; la demostración de las Proposiciones 1–3 es general y no depende de la
  enumeración.
- Los histogramas y recuentos por familia, paquete, `λ`, `μ`, `w`, `δ`, `ν_T`,
  `ν_C`, `L*`, `δ_arb`, `κ` y `a_FM` son descriptivos; no se declara ley empírica
  nueva y P1 y P2 siguen siendo las dos únicas leyes empíricas del corte M1
  sellado. No se abre variante ad hoc ni se ajusta definición tras ver los
  datos; se aplica la regla de parada.
- La única salida escrita por el script en este directorio es
  `hipotesis_m6_holgura.json`.

## 6. Reproducción

```sh
cd ~/investigacion-relevo-marco
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m6_holgura.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B sellar.py --check
```

`hipotesis_m6_holgura.py` verifica primero integridad, autotests e insumos,
reconstruye los 149 paquetes con `marco.cortes_de_paquete(nodos, aristas,
Abs(2))` y `marco.desglose`, calcula `H`, `μ`, `w`, `ν_T`, `ν_C`, `L*`, `δ_arb`,
`κ` y `a_FM`, contrasta T6.1, T6.2 y C6.3 en corpus y en la enumeración
exhaustiva `n ≤ 5`, y sólo escribe `hipotesis_m6_holgura.json` si todas las
validaciones de custodia, integridad, reproducción, coherencia, guarda,
autotests y determinismo tienen 0 fallos.
