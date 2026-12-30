# Nota M7 cadenas — caracterización de `ν_T = ν_C` por cadenas saturadas y anatomía de `κ`

Nota de cierre de la línea **M7 cadenas** de `investigacion-relevo-marco`. El
prerregistro congelado `PREREGISTRO_M7_CADENAS.md` (commit `44d5393`, sha256
`0a960013b5cb22d62f05c7133087e87d4d1e2bcacacc25734e5df5f4af953c7a`) fija el
alcance, las definiciones 15–19, las afirmaciones T7.1/T7.2/C7.1, las
validaciones y la regla de parada **antes** de crear el script, de medir el
corpus o de buscar contraejemplos. Este documento demuestra T7.1, T7.2 y C7.1,
certifica las identidades en los 6,775 cortes sellados y en los 10,831 DAGs
válidos `1 ≤ n ≤ 5`, describe la anatomía de los 6 cortes con `κ > 0` sin
declarar ley empírica nueva y no reabre M1.15 ni M2 OOS ni M3 theta ni M4 ancho
ni M5 cota ni M6 holgura.

- Script: `hipotesis_m7_cadenas.py`, sha256
  `a44424ad544193d8961cae897d97fde06930834cc299aa38afd35ea379793f9c`.
- Salida oficial: `hipotesis_m7_cadenas.json`, sha256
  `c114d890d709b2170111c0c4a05946913a56f574127a5b37c868bdd825c3ddc5`.
- Corrida oficial única; dos ejecuciones consecutivas dan el mismo JSON byte a
  byte (`cmp` RC 0). Sólo `int` y `Fraction`; cero `float`, cero red, cero
  reloj, cero rutas absolutas locales.
- El tag `corte-m1-v1` (`9523ed7`) no se mueve y ningún perímetro sellado
  externo se toca.

---

## 1. Definiciones congeladas

Se conservan sin cambios las definiciones 1–14 de `PREREGISTRO_M6_HOLGURA.md`:
DAG simple `H = (V, E)` con fuente única `s` y sumidero único `t`, `λ = |V(H)|`
y `H` ya reducido transitivamente (diagrama de Hasse de la condensación `D`);
poset de alcanzabilidad `P(H)`; ancho `w(P(H))`; exceso
`μ(H) = |E(H)| − (λ − 1)`; holgura `δ(H) = μ(H) + 1 − w(P(H))`;
`L*(H) = n − ν_T(H)`; `δ_arb(H) = μ(H) + 1 − L*(H)`; `κ(H) = ν_C(H) − ν_T(H)`;
arista `F→M` y `a_FM(H)`. Se añaden las definiciones 15–19 del prerregistro:

15. **Camino dirigido de Hasse.** Secuencia `(v_0, …, v_r)` de vértices
    distintos con `(v_i, v_{i+1}) ∈ E(H)`; permite `r = 0`. Coincide con las
    cadenas saturadas de `P(H)` porque `H` es la reducción transitiva.
16. **Cubrimiento por caminos de Hasse `p(H)`.** Mínimo número de caminos
    saturados disjuntos en vértices que cubren `V(H)`; igual al mínimo número
    de cadenas saturadas en una partición de `P(H)`.
17. **Holgura de saturación.** `p(H) − w(P(H))`; la identidad con `κ(H)` se
    contrasta en T7.1.
18. **Emparejamientos máximos deterministas `M_T`, `M_C`.** `M_T` es el
    emparejamiento máximo de `B_T(H)` que produce `max_matching` de M4 con
    adyacencias ordenadas creciente; `M_C` es el máximo de `B_C(H)` con el
    mismo algoritmo y adyacencias de comparabilidad ordenadas creciente. Sea
    `X = M_T △ M_C` en `B_C(H)`.
19. **Caminos alternantes de `X`.** Cada componente conexa de `X` es un ciclo
    par o un camino alternante; cada camino se orienta desde el extremo de
    etiqueta lexicográfica menor (`("L", u)` o `("R", v)`) y se codifica como
    lista de aristas `[u, v, "T"|"C"]`. `A_+` son los caminos con una arista de
    `M_C` más que de `M_T`; `A_-` los que tienen una de `M_T` más que de
    `M_C`; los equilibrados y los ciclos no pertenecen a ninguno. Un **salto**
    es una arista de `M_C` que no es de Hasse (`B_C \ B_T`). Los caminos de
    `A_+` se ordenan lexicográficamente por su codificación.

Terminología: se conserva `2_ciclo` frente a `cadena_simetrica`; `(1,1)` no se
equipara a 2-ciclos ni a tangentes; P3 y P5 son identidades; P1 y P2 siguen
siendo las dos únicas leyes empíricas del corte M1 sellado. `camino saturado`,
`cubrimiento por caminos`, `camino aumentante` y `salto` describen sólo
invariantes del Hasse, del poset de alcanzabilidad y de los emparejamientos
bipartitos; no renombran `2_ciclo`, `cadena_simetrica`, `theta` ni `arista F→M`.

---

## 2. Proposiciones teóricas y demostración

**Proposición 1 (T7.1, caracterización por cadenas saturadas).**
Para todo DAG finito simple `H = (V, E)` con `|V| = n`, fuente y sumidero
únicos y `H` reducido transitivamente, se cumplen:
- (a) `p(H) = n − ν_T(H)`;
- (b) `p(H)` coincide con el mínimo número de cadenas saturadas que
  particionan `P(H)`;
- (c) `ν_T(H) = ν_C(H)` si y sólo si `p(H) = w(P(H))`, si y sólo si `V(H)`
  admite una partición en exactamente `w(P(H))` cadenas saturadas;
- (d) `p(H) − w(P(H)) = κ(H)` y `p(H) = L*(H)`.

*Demostración.*

**(a) y (b).** Sea `C = {P_1, …, P_q}` un cubrimiento de `V(H)` por caminos
dirigidos de `H` disjuntos en vértices. Cada camino con `k_i` vértices aporta
`k_i − 1` aristas, de modo que el conjunto `M` de aristas de enlace de los
caminos tiene `Σ_i (k_i − 1) = n − q` aristas. En `M` cada vértice tiene a lo
sumo una arista saliente (su sucesor en su camino) y a lo sumo una entrante
(su predecesor); por tanto `M` es un emparejamiento de `B_T(H)`, y
`|M| = n − q ≤ ν_T(H)`. Así `q ≥ n − ν_T(H)` y, tomando mínimo sobre los
cubrimientos, `p(H) ≥ n − ν_T(H)`.

Recíprocamente, sea `M` un emparejamiento máximo de `B_T(H)`, con
`|M| = ν_T(H)`. En el digrafo `(V, M)` cada vértice tiene grado de entrada y de
salida a lo sumo 1. Como `H` es acíclico, `(V, M)` no contiene ciclos dirigidos
ni no dirigidos; sus componentes conexas son caminos dirigidos (posiblemente de
un solo vértice, `r = 0`) y cubren `V(H)` de forma disjunta. Hay exactamente
`n − |M| = n − ν_T(H)` componentes, porque cada arista de `M` reduce en uno el
número de componentes. Cada arista de `M` es una arista de Hasse `H`, de modo
que cada componente es un camino saturado de `H` por la definición 15. Por
tanto `p(H) ≤ n − ν_T(H)`, y con la desigualdad anterior `p(H) = n − ν_T(H)`.
Como los caminos dirigidos de la reducción transitiva `H` son exactamente las
cadenas saturadas de `P(H)` y un cubrimiento disjunto en vértices es una
partición, se obtiene (b).

**(c).** Por M4/Dilworth, `w(P(H)) = n − ν_C(H)`. Por (a),
`p(H) = n − ν_T(H)`. Entonces
`p(H) = w(P(H)) ⇔ n − ν_T(H) = n − ν_C(H) ⇔ ν_T(H) = ν_C(H)`.
Además toda cadena saturada es una cadena de `P(H)`, luego toda partición de
`V(H)` en cadenas saturadas es una partición en cadenas de `P(H)` y su número
es `≥ w(P(H))` por Dilworth. Si `p(H) = w(P(H))`, un cubrimiento mínimo de
caminos de tamaño `p(H)` es ya una partición en exactamente `w(P(H))` cadenas
saturadas. Recíprocamente, si existe una partición en `w(P(H))` cadenas
saturadas, entonces `p(H) ≤ w(P(H))`, y con `p(H) ≥ w(P(H))` se concluye
`p(H) = w(P(H))`.

**(d).** Por (a) y `w(P(H)) = n − ν_C(H)`,
`p(H) − w(P(H)) = (n − ν_T(H)) − (n − ν_C(H)) = ν_C(H) − ν_T(H) = κ(H)`.
Y `p(H) = n − ν_T(H) = L*(H)` por T6.1. `∎`

**Proposición 2 (T7.2, descomposición de `κ` por caminos aumentantes).**
Para todo DAG finito simple `H` con fuente y sumidero únicos, `H` reducido
transitivamente, y cualesquiera emparejamientos máximos `M_T` de `B_T(H)` y
`M_C` de `B_C(H)`, con la descomposición de `X = M_T △ M_C` en caminos y
ciclos alternantes de la definición 19, se cumplen:
- `|A_+| − |A_-| = κ(H)` y, por tanto, `|A_+| ≥ κ(H)`;
- cada camino de `A_+` contiene al menos un salto (`B_C \ B_T`);
- en particular `κ(H) > 0` si y sólo si `A_+` es no vacío.

De hecho, en estas hipótesis `A_- = ∅` y por tanto `|A_+| = κ(H)`.

*Demostración.* Sea `P` una componente conexa de `X`. Como `M_T` y `M_C` son
emparejamientos, cada vértice de `B_C` tiene grado a lo sumo 2 en `X`, con a lo
sumo una arista de `M_T \ M_C` y a lo sumo una de `M_C \ M_T`; las aristas se
alternan entre ambos tipos y `P` es un ciclo par o un camino alternante.

Sea `d(P) = |P ∩ (M_C \ M_T)| − |P ∩ (M_T \ M_C)|`. Los ciclos alternantes
tienen tantas aristas de cada tipo, luego `d(P) = 0`. Los caminos equilibrados
también tienen `d(P) = 0`; los de `A_+` tienen `d(P) = 1` y los de `A_-` tienen
`d(P) = −1`. Sumando sobre todas las componentes de `X`,
`Σ_P d(P) = |M_C \ M_T| − |M_T \ M_C| = |M_C| − |M_T| = ν_C(H) − ν_T(H) = κ(H)`.
Como sólo `A_+` y `A_-` contribuyen, `|A_+| − |A_-| = κ(H)`. El lado izquierdo
no depende de los emparejamientos máximos elegidos, luego `κ(H)` es exactamente
el exceso de `A_+` sobre `A_-`.

**`A_- = ∅`.** Supóngase que existe un camino `P ∈ A_-`. Entonces `P` tiene
una arista de `M_T` más que de `M_C`; como las aristas se alternan, empieza y
termina con aristas de `M_T \ M_C` y tienen longitud impar. Un extremo `w` de
`P` incide en `X` únicamente en su arista `T` (de `M_T \ M_C`). Si `w` estuviera
emparejado en `M_C`, su arista de `M_C` sería una arista de `M_T ∩ M_C` (no
puede ser de `M_C \ M_T`, que aparecería en `X`), pero entonces `w` tendría en
`M_T` esa arista común y la arista `T`, dos aristas de `M_T` incidentes en `w`,
contradiciendo que `M_T` es un emparejamiento. Luego ambos extremos de `P` no
están emparejados en `M_C`. Todas las aristas de `P` están en `B_C`: las de
`M_T \ M_C` porque `B_T(H) ⊆ B_C(H)`, y las de `M_C \ M_T` por definición. Por
tanto `P` es un camino `M_C`-aumentante en `B_C(H)`: al intercambiar en `M_C`
las aristas de `P`, se obtiene un emparejamiento de `B_C(H)` de tamaño
`|M_C| + 1`, contradiciendo la maximalidad de `M_C`. Así `A_- = ∅`, y
`|A_+| = κ(H) ≥ 0`; en particular `|A_+| ≥ κ(H)`.

**Cada camino de `A_+` contiene un salto.** Sea `P ∈ A_+`. Entonces `P` tiene
una arista de `M_C` más que de `M_T`; empieza y termina con aristas de
`M_C \ M_T`. Un extremo `w` de `P` no está emparejado en `M_T`: si lo estuviera,
su arista de `M_T` sería necesariamente común `M_T ∩ M_C` (no puede ser de
`M_T \ M_C`, que aparecería en `X`), y entonces `w` tendría en `M_C` esa arista
común y la arista `C` de `P`, contradiciendo que `M_C` es un emparejamiento.
Supóngase que `P` no contiene ningún salto. Entonces todas sus aristas `C`
pertenecen a `B_T(H)`, y todas sus aristas `T` también; así `P` es un camino
`M_T`-aumentante en `B_T(H)` con extremos no emparejados en `M_T`. Al
intercambiar en `M_T` las aristas de `P`, se obtiene un emparejamiento de
`B_T(H)` de tamaño `|M_T| + 1`, contradiciendo la maximalidad de `M_T`. Por
tanto `P` contiene al menos un salto.

Finalmente, como `A_- = ∅` y `|A_+| = κ(H)`, se tiene `κ(H) > 0 ⇔ |A_+| > 0`.
Además, para todo `P ∈ A_+` la arista no-Hasse es de `M_C \ M_T`; si no hubiera
salto, `P` sería `M_T`-aumentante en `B_T`. `∎`

**Proposición 3 (C7.1, criterio estructural de igualdad).**
Para todo DAG finito simple `H` con fuente y sumidero únicos y `H` reducido
transitivamente,
\[
\delta(H) = 0 \quad\Longleftrightarrow\quad
a_{FM}(H) = 0 \;\text{ y }\; p(H) = w(P(H)),
\]
equivalentemente `a_FM(H) = 0` y `V(H)` admite una partición en exactamente
`w(P(H))` cadenas saturadas.

*Demostración.* Por C6.3 (Proposición 3 de M6),
`δ(H) = 0 ⇔ a_FM(H) = 0 ∧ ν_T(H) = ν_C(H)`. Por T7.1(c),
`ν_T(H) = ν_C(H) ⇔ p(H) = w(P(H)) ⇔` existe una partición de `V(H)` en
exactamente `w(P(H))` cadenas saturadas. Sustituyendo se obtiene C7.1. `∎`

C7.1 no modifica `E_M5`, no reabre C5-E y no sustituye C6.3: es la misma
condición de igualdad expresada con `p(H)` y con la existencia de una partición
en `w(P(H))` cadenas saturadas.

---

## 3. Resultado oficial (corrida única)

Corpus sellado: **149 paquetes y 6,775 cortes** (`T3` 30/408, `wheels_29`
29/5,780, `pypi_90` 90/587). Reproducción exacta: 75,094 campos primitivos
comparados, **0 discrepancias**; mismas claves `(u, v)` por paquete. Coherencia
con M3: 355 cortes no-cadena, 1,420 campos, 0 discrepancias. Coherencia con M4:
355 cortes, 1,420 campos, 0 discrepancias. Coherencia con M5: 355 cortes, 2,130
campos, 0 discrepancias. Coherencia con M6: 355 cortes, 4,970 campos y
agregados, 0 discrepancias. Guarda del Lema 1: **6,775/6,775**, 0 fallos.
Autotests sintéticos: **11/11**, 0 fallos. Determinismo: `cmp` RC 0; 0 `float`,
0 rutas absolutas.

### 3.1 Veredictos

| afirmación | regla | dato | veredicto |
|---|---|---|---|
| **T7.1** (`p = n − ν_T`, cadenas saturadas, `ν_T = ν_C ⇔ p = w`, `p − w = κ`, `p = L*`) | demostración completa o contraejemplo | Proposición 1; corpus 6,775/6,775 identidades y 6,775 cubrimientos certificados; `n ≤ 5`: 10,831/10,831 | **`DEMOSTRADA`** |
| `T7_1_CORPUS` | 0 discrepancias en 6,775 cortes | 6,775 cubrimientos certificados, 6,769 saturados, 6 no saturados, 0 discrepancias | **`IDENTIDAD_VERIFICADA`** |
| `T7_1_DAGS_N5` | 0 discrepancias en 10,831 DAGs válidos | 10,831 cubrimientos certificados, 10,831 saturados, 0 discrepancias | **`IDENTIDAD_VERIFICADA`** |
| **T7.2** (`|A_+| − |A_-| = κ`, `|A_+| ≥ κ`, salto en cada `A_+`, `κ > 0 ⇔ |A_+| > 0`) | demostración completa o contraejemplo | Proposición 2; corpus 6,775/6,775 confirmados, 178 caminos `A_+`, 0 reversos; `n ≤ 5`: 10,831/10,831 | **`DEMOSTRADA`** |
| `T7_2_CORPUS` | 0 discrepancias en 6,775 cortes | 6,775 confirmados, 178 `A_+`, 0 `A_-`, 0 discrepancias | **`IDENTIDAD_VERIFICADA`** |
| `T7_2_DAGS_N5` | 0 discrepancias en 10,831 DAGs válidos | 10,831 confirmados, 0 `A_+`, 0 `A_-`, 0 discrepancias | **`IDENTIDAD_VERIFICADA`** |
| **C7.1** (`δ = 0 ⇔ a_FM = 0 ∧ p = w`) | consecuencia demostrada de C6.3 y T7.1 | Proposición 3; corpus 6,747/6,747 criterio y 6,775/6,775 aciertos; `n ≤ 5`: 10,831/10,831 | **`DEMOSTRADA`** |
| `C7_1_CORPUS` | etiqueta `CONFIRMADA`/`REFUTADA` | 6,747 igualdades, 6,747 criterio, 6,775 aciertos, 0 FP, 0 FN | **`CONFIRMADA`** |
| `C7_1_DAGS_N5` | etiqueta `CONFIRMADA`/`REFUTADA` | 10,831 igualdades, 10,831 criterio, 10,831 aciertos, 0 FP, 0 FN | **`CONFIRMADA`** |

No se ajustan definiciones, corpus, algoritmos, orientación de caminos ni
afirmaciones tras ver los datos. Las verificaciones en corpus y `n ≤ 5` son
certificados exactos adicionales de los teoremas, no leyes empíricas nuevas.

### 3.2 Censo por familia

| familia | paquetes | cortes | cadenas | no-cadenas | `theta` | igualdades | con `F→M` | sin `F→M` | `p_min` | `p_max` | saturados | no saturados | `κ_max` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `T3` | 30 | 408 | 385 | 23 | 8 | 405 | 3 | 405 | 1 | 16 | 408 | 0 | 0 |
| `wheels_29` | 29 | 5,780 | 5,480 | 300 | 79 | 5,762 | 17 | 5,763 | 1 | 1,304 | 5,775 | 5 | 170 |
| `pypi_90` | 90 | 587 | 555 | 32 | 9 | 580 | 6 | 581 | 1 | 15 | 586 | 1 | 1 |
| **total** | **149** | **6,775** | **6,420** | **355** | **96** | **6,747/6,775** | **26** | **6,749** | **1** | **1,304** | **6,769** | **6** | **170** |

Los **6,769** cortes saturados cumplen `ν_T = ν_C`, `p = w` y admiten
partición en exactamente `w` cadenas saturadas certificada por el cubrimiento
construido; los **6** cortes no saturados coinciden exactamente con los 6 cortes
con `κ > 0` de M6 (`wheels_29` 5, `pypi_90` 1; `T3` 0) y tienen
`p = w + κ`. El total de igualdades `δ = 0` es 6,747: hay 6,769 cortes
saturados (`ν_T = ν_C`) y 6,747 igualdades `δ = 0`, de modo que 22 cortes
saturados tienen `δ > 0` por `a_FM > 0` (coherente con M6: 26 cortes con
`F→M`, 4 de ellos con `κ > 0`, luego 22 con `κ = 0` y `a_FM > 0`). Las tres
familias tienen 0 discrepancias en T7.1, T7.2 y C7.1.

Distribución de `p = n − ν_T = L*` en el corpus: los valores van de 1 a 1,304;
`p = L*` coincide en los 6,775 cortes y `p − w = κ` se cumple en 6,775/6,775.
El JSON `hipotesis_m7_cadenas.json` contiene `resumen_corpus`,
`resumen_familia` y `resumen_paquetes` con los recuentos completos, y los 355
cortes no-cadena en `cortes_no_cadena` con `p_cubrimiento`,
`brecha_saturacion` y `particion_w_saturada` además de los campos M6.

### 3.3 Anatomía de los 6 cortes con `κ > 0`

Los 6 cortes con `κ > 0` son no-cadena (`theta = false` en todos) y se listan
en orden `(familia, paquete, u, v)`:

| familia | paquete | corte `u → v` | `λ` | `μ` | `w` | `ν_T` | `ν_C` | `κ` | `p` | `a_FM` | `δ` | `δ_arb` |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `pypi_90` | `markdown-it-py` | `markdown_it → markdown_it.main` | 24 | 14 | 14 | 9 | 10 | 1 | 15 | 0 | 1 | 0 |
| `wheels_29` | `anthropic` | `anthropic._types → anthropic._response` | 2,051 | 2,247 | 1,134 | 747 | 917 | 170 | 1,304 | 1,454 | 1,114 | 944 |
| `wheels_29` | `huggingface_hub` | `huggingface_hub.utils._runtime → huggingface_hub` | 22 | 14 | 10 | 8 | 12 | 4 | 14 | 1 | 5 | 1 |
| `wheels_29` | `openai` | `openai.resources.beta.beta → openai.resources.beta.realtime.realtime` | 56 | 44 | 43 | 12 | 13 | 1 | 44 | 1 | 2 | 1 |
| `wheels_29` | `openai` | `openai.resources.beta.realtime.realtime → openai.types.beta.realtime.realtime_server_event` | 36 | 30 | 30 | 5 | 6 | 1 | 31 | 0 | 1 | 0 |
| `wheels_29` | `prefect` | `prefect.server.api.server → prefect.server.api.background_workers` | 29 | 20 | 12 | 16 | 17 | 1 | 13 | 11 | 9 | 8 |

En los 6 se cumple `p = n − ν_T`, `p = w + κ`, `p = L*` y `δ = δ_arb + κ`.
Dos cortes (`markdown-it-py` y `openai` `realtime → realtime_server_event`)
tienen `a_FM = 0` y `δ_arb = 0`: son obstrucciones puras de comparabilidad
(`δ = κ`). Los otros cuatro tienen `a_FM > 0` y `δ_arb > 0`.

Descomposición de `X = M_T △ M_C` en los 6 cortes (todos con `A_- = ∅`,
`|A_+| = κ`, y cada camino de `A_+` con al menos un salto):

| paquete / corte | `|A_+|` | `|A_-|` | saltos totales | `(longitud, saltos): nº` |
|---|---:|---:|---:|---|
| `markdown-it-py` `markdown_it → markdown_it.main` | 1 | 0 | 1 | `(1,1): 1` |
| `anthropic` `anthropic._types → anthropic._response` | 170 | 0 | 180 | `(1,1): 154`, `(3,1): 7`, `(3,2): 7`, `(5,2): 1`, `(7,3): 1` |
| `huggingface_hub` `utils._runtime → huggingface_hub` | 4 | 0 | 5 | `(1,1): 2`, `(3,1): 1`, `(3,2): 1` |
| `openai` `beta.beta → beta.realtime.realtime` | 1 | 0 | 1 | `(3,1): 1` |
| `openai` `beta.realtime.realtime → types.beta.realtime.realtime_server_event` | 1 | 0 | 1 | `(3,1): 1` |
| `prefect` `server.api.server → server.api.background_workers` | 1 | 0 | 2 | `(5,2): 1` |
| **total** | **178** | **0** | **190** | |

Cada camino se codifica en `anatomia_kappa[].caminos_aumentantes_detalle` como
`{"longitud", "saltos", "aristas"}`, con aristas `[u, v, "C"|"T"]` sobre los
índices internos de `H` y orden canónico por codificación. Ejemplos de caminos
destacados (el JSON contiene los 178):

- `anthropic`, camino de longitud 7 con 3 saltos:
  `[[1909,1096,"C"],[1108,1096,"T"],[1108,1054,"C"],[1096,1054,"T"],[1096,1089,"C"],[1091,1089,"T"],[1091,1090,"C"]]`.
- `prefect`, camino de longitud 5 con 2 saltos:
  `[[24,14,"C"],[15,14,"T"],[15,9,"C"],[11,9,"T"],[11,4,"C"]]`.
- `huggingface_hub`, camino de longitud 3 con 2 saltos:
  `[[10,4,"C"],[8,4,"T"],[8,2,"C"]]`.

Este detalle es descriptivo (definición 4 del prerregistro): no cambia los
veredictos teóricos, no define fracciones, dominancias ni umbrales y no se
promueve a ley empírica. Obsérvese que la ausencia observada de caminos
reversos (`A_- = 0` en los 6,775 cortes y en los 10,831 DAGs `n ≤ 5`) coincide
con la Proposición 2, que la demuestra para todo DAG y todo par de
emparejamientos máximos.

### 3.4 Testigos y autotests sintéticos

Los 11 autotests congelados de M6 reproducen sus campos M6 y añaden los campos
M7 (`p`, `saturado`, `brecha_saturacion`, `cubrimiento_ok`, `A_+`, `A_-`,
`saltos`):

| caso | `n` | `μ` | `w` | `ν_T` | `ν_C` | `p` | `κ` | `#FM` | saturado |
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

11/11 casos, 0 fallos. En todos se verificó el cubrimiento certificado por
caminos saturados; para `n ≤ 7` se comprobó además `w` por fuerza bruta exacta
(`ancho_bruto = ancho`). En `dos_diamantes_en_serie` se comprobó `κ = 1`,
`|A_+| − |A_-| = 1`, `|A_+| ≥ 1` y que su único camino de `A_+` contiene un
salto (el corte tiene `A_+ = 1`, `A_- = 0`, `saltos = 1`). En `testigo_T3_M5`
se comprobó que las 25 aristas de Hasse internas coinciden con las de
`hipotesis_m3_theta.json`, que `a_FM = 0`, `p = w = 10`, `ν_T = ν_C = 7`, que
satisface C7.1 y que sigue fuera de `E_M5` (falso negativo de C5-E en M5).

### 3.5 Enumeración exhaustiva `1 ≤ n ≤ 5`

Se enumeran todos los DAGs simples etiquetados `1 ≤ n ≤ 5`, se filtran los
acíclicos y los de fuente y sumidero únicos, se toma su reducción transitiva
`H`, se calcula `w` por fuerza bruta exacta y también por `ν_C`, y se calculan
`μ`, `ν_T`, `L*`, `δ`, `δ_arb`, `κ`, `a_FM`, `p`, el cubrimiento certificado
y la descomposición de `X`. Se contrastan T7.1, T7.2 y C7.1 en orden
determinista.

| `n` | DAGs examinados | acíclicos | válidos | cubrimientos | `disc. T7.1` | `disc. T7.2` | `disc. C7.1` | igualdades | criterio M7 | aciertos |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 1 | 1 | 1 |
| 2 | 3 | 3 | 2 | 2 | 0 | 0 | 0 | 2 | 2 | 2 |
| 3 | 27 | 25 | 12 | 12 | 0 | 0 | 0 | 12 | 12 | 12 |
| 4 | 729 | 543 | 216 | 216 | 0 | 0 | 0 | 216 | 216 | 216 |
| 5 | 59,049 | 29,281 | 10,600 | 10,600 | 0 | 0 | 0 | 10,600 | 10,600 | 10,600 |
| **total** | **59,809** | **29,853** | **10,831** | **10,831** | **0** | **0** | **0** | **10,831** | **10,831** | **10,831** |

En los 10,831 DAGs válidos todos tienen `κ = 0` y `A_+ = A_- = ∅` (coherente
con M6: los 10,831 tienen `δ = 0`); la coherencia con M6 compara 10,831 pares
`(ν_T, κ)` con 0 discrepancias; la distribución de `ν_T` es `0: 1`, `1: 2`,
`2: 76`, `3: 3,072`, `4: 7,680` y la de `κ` es `0: 10,831`. No hay
discrepancias de T7.1, T7.2 ni C7.1 en `n ≤ 5`. La confirmación en este rango
es una observación finita adicional; la demostración de las Proposiciones 1–3
es general.

---

## 4. Validaciones y control

1. **Integridad:** `marco.py` `053188c5…45e6d1`, `geometria.py`
   `b905415e…636ef`, `exacto.py` `68a38bff…0f00f8d`, `hipotesis_m3_theta.py`
   `d6841ca3…35eab`, `hipotesis_m3_theta.json` `88cf7bab…cc47f`,
   `hipotesis_m4_ancho.py` `327ec909…1f8481`, `hipotesis_m4_ancho.json`
   `6f258a58…7a63da`, `hipotesis_m5_cota.py` `2e3f51be…591045`,
   `hipotesis_m5_cota.json` `a1574bbd…16503d8`, `PREREGISTRO_M5_COTA.md`
   `f1afae04…69561b`, `NOTA_M5_COTA.md` `c1416e55…2887079`,
   `hipotesis_m6_holgura.py` `d6c091c4…6ee92beb`,
   `hipotesis_m6_holgura.json` `4c9f7b0f…097e92e`, `PREREGISTRO_M6_HOLGURA.md`
   `acd8156b…eca886e`, `NOTA_M6_HOLGURA.md` `cdbbf8e2…f7e6974`,
   `PREREGISTRO_M7_CADENAS.md` `0a960013…af953c7a` y
   `hipotesis_m7_cadenas.py` `a44424ad…93f9c`; `sha256` de fuentes registrados
   (0 fallos). Fuentes: T3 (`grafos_t3.json` `13336a38…74dce`,
   `cortes_t3.json` `4906a42f…5bd89`), `wheels_29` (`grafos_29.json`
   `9f8f687e…76033`, `relevo_wheels_29.json` `d6a19dd3…b3533`), `pypi_90`
   (`grafos_pypi.json` `2720f856…8e542`, `resultado_replica_pypi.json`
   `2ca48f57…105c1`), todas en solo lectura.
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
   `holgura` y `en_E_M5`, y los agregados; 2,130 campos comparados, 0
   discrepancias.
6. **Coherencia con M6:** en los 355 cortes no-cadena coinciden `lam`, `mu`,
   `theta`, `ancho`, `holgura`, `nu_T`, `hojas_arb`, `holgura_arb`, `nu_C`,
   `kappa`, `num_aristas_FM`, `pred_T6_2`, `pred_C6_3` y `en_E_M5`; 4,970
   campos comparados, 0 discrepancias; agregados coincidentes.
7. **Guarda del Lema 1:** en los 6,775 cortes, `D` tiene exactamente un bloque
   de entrada 0 (`[v]`) y uno de salida 0 (`[u]`); 0 fallos.
8. **T7.1 en el corpus:** en los 6,775 cortes se verifican `p = n − ν_T`,
   `p = w + κ`, `p = L*`, `ν_T = ν_C ⇔ p = w`, la existencia de partición en
   `w` cadenas saturadas cuando `p = w`, y que el cubrimiento construido desde
   `M_T` es una partición en caminos saturados de tamaño `p` cuyas aristas de
   enlace forman un emparejamiento de `B_T` de tamaño `n − p = ν_T`;
   6,775/6,775 cubrimientos certificados, 0 discrepancias.
9. **T7.2 en el corpus:** se construyen `M_T`, `M_C` y la descomposición de
   `X`; se verifican `|A_+| − |A_-| = κ`, `|A_+| ≥ κ`,
   `(κ > 0) ⇔ (|A_+| > 0)` y que cada camino de `A_+` contiene un salto;
   6,775/6,775 confirmados, 0 discrepancias, 178 `A_+`, 0 `A_-`.
10. **C7.1 en el corpus:** `(δ == 0)` contra `(a_FM == 0 ∧ p == w)`; 6,747
    igualdades, 6,747 criterio, 6,775 aciertos, 0 FP, 0 FN, 0 discrepancias.
11. **Enumeración `n ≤ 5`:** 59,809 DAGs examinados, 29,853 acíclicos, 10,831
    válidos, 10,831 cubrimientos certificados, 0 discrepancias T7.1/T7.2/C7.1,
    10,831 igualdades/criterio/aciertos; coherencia con M6 en 10,831 pares
    `(ν_T, κ)`, 0 discrepancias.
12. **Autotests:** 11/11, 0 fallos.
13. **Determinismo y custodia:** 0 `float`, 0 rutas absolutas, sin reloj; dos
    corridas con `PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.14 -B
    hipotesis_m7_cadenas.py` producen el mismo JSON byte a byte (`cmp` RC 0);
    sólo se escribe `hipotesis_m7_cadenas.json` en este directorio.

---

## 5. Límites y regla de parada

- M7 no reabre M1.15, M2 OOS, M3 theta, M4 ancho, M5 cota ni M6 holgura, no
  cambia P1/P2 ni su estado en T3, no toca artefactos M1.1–M1.15/M2/M3/M4/M5/M6,
  no mueve el tag `corte-m1-v1` y no modifica datos ni perímetros sellados.
- **T7.1, T7.2 y C7.1 quedan demostradas** como teoremas para todo DAG finito
  simple con fuente y sumidero únicos y reducción transitiva; las verificaciones
  en 6,775 cortes y en 10,831 DAGs `n ≤ 5` son certificados exactos adicionales,
  no leyes empíricas.
- T7.1 caracteriza `ν_T = ν_C` por la existencia de una partición en
  `w(P(H))` cadenas saturadas (equivalentemente cubrimiento mínimo por caminos
  de Hasse de tamaño `w`), y T7.2 descompone `κ` por caminos aumentantes; no
  caracteriza qué topologías de software producen `κ > 0`, no da una fórmula
  para la distribución de `δ`, `δ_arb` o `κ` y no cuantifica la frecuencia de
  los saltos en familias de grafos.
- La anatomía de los 6 cortes `κ > 0` es descriptiva, no una ley empírica; el
  hecho de que todos tengan `A_- = ∅` es consecuencia de T7.2 y no un hallazgo
  empírico. No se define ninguna hipótesis empírica nueva ni se ajusta la
  pregunta tras ver los datos.
- C7.1 no modifica `E_M5` ni sustituye C6.3: el testigo T3 de M5 satisface
  C7.1 con `a_FM = 0` y `p = w = 10` y sigue fuera de `E_M5`, de modo que C7.1
  no implica pertenencia a `E_M5` ni reabre la refutación de C5-E de M5.
- La confirmación de T7.1, T7.2 y C7.1 en `n ≤ 5` es una observación finita de
  ese rango; la demostración de las Proposiciones 1–3 es general y no depende
  de la enumeración.
- Los histogramas y recuentos por familia, paquete, `λ`, `μ`, `w`, `δ`, `ν_T`,
  `ν_C`, `p`, `κ`, `a_FM`, `A_+`, `A_-` y saltos son descriptivos; no se declara
  ley empírica nueva y P1 y P2 siguen siendo las dos únicas leyes empíricas del
  corte M1 sellado. No se abre variante ad hoc ni se ajusta definición tras ver
  los datos; se aplica la regla de parada.
- La única salida escrita por el script en este directorio es
  `hipotesis_m7_cadenas.json`.

## 6. Reproducción

```sh
cd ~/investigacion-relevo-marco
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m7_cadenas.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B sellar.py --check
```

`hipotesis_m7_cadenas.py` verifica primero integridad, autotests e insumos,
reconstruye los 149 paquetes con `marco.cortes_de_paquete(nodos, aristas,
Abs(2))` y `marco.desglose`, calcula `H`, `μ`, `w`, `ν_T`, `ν_C`, `p`, `L*`,
`δ_arb`, `κ`, `a_FM` y la descomposición de `X = M_T △ M_C`, contrasta T7.1,
T7.2 y C7.1 en corpus y en la enumeración exhaustiva `n ≤ 5`, y sólo escribe
`hipotesis_m7_cadenas.json` si todas las validaciones de custodia, integridad,
reproducción, coherencia, guarda, autotests y determinismo tienen 0 fallos.
