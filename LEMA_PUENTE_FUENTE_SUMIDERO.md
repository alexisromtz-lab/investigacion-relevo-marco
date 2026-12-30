# Lema del puente: fuente y sumidero únicos

Corte **M1** (`~/investigacion-relevo-marco/`, tag `corte-m1-v1`). Este documento
cierra un cabo suelto del corte T3: la predicción **P3** de `H_ABANICO`
(`~/investigacion-relevo-abanico/hipotesis_abanico.md` §7, `43c2378`) se publicó como
regularidad empírica —"`Cond(L−e)` tiene fuente y sumidero únicos en 6,367/6,367
cortes"— y **no lo es**: se sigue de la definición de puente. Aquí se demuestra para
todo digrafo, se certifica a mano exhaustiva en todos los fuertemente conexos con
`n ≤ 5`, y se re-verifica con el instrumento real del corte T3.

Nada de este corte reescribe `43c2378`, `bf1f580` ni `salida-4/5/6`. Sin red, sin
`float`, sin reloj en la medida.

---

## 1. Enunciado

Notación. `G = (V, E)` digrafo finito, sin auto-lazos. `L ⊆ V` con `L` fuertemente
conexo, `E[L]` los arcos de `E` con ambos extremos en `L`, y `L − e` el digrafo
`(L, E[L] \ {e})`. `[w]` es la SCC (bloque) de `w` en `L − e`, y `Cond(L − e)` el
digrafo de bloques con un arco `[a] → [b]` si hay un arco `a → b` en `L − e` con
`a, b` en bloques distintos. `⇝` denota camino dirigido de longitud ≥ 0.

> **Lema 1.** Sea `e = (u, v) ∈ E[L]` un arco **crítico**, es decir `u ⇝ v` es falso
> en `L − e`. Entonces `Cond(L − e)` tiene **exactamente una fuente**, el bloque
> `[v]`, y **exactamente un sumidero**, el bloque `[u]`.
>
> **Teorema 2.** El lema vale para **todo** arco `e ∈ E[L]`, crítico o no: si `e` no
> es crítico, `L − e` sigue siendo fuertemente conexo y `Cond(L − e)` tiene un solo
> bloque, que es a la vez `[u]` y `[v]`.
>
> **Corolario 3.** `λ(e) = |SCC(L − e)| ≥ 2` para todo puente. En particular `λ = 1`
> no existe: la retirada de un puente siempre parte la figura en al menos dos bloques
> distintos.
>
> **Corolario 4.** Todo bloque de `L − e` está en un camino de `[v]` a `[u]`; el
> reparto del abanico es siempre un "embudo" entre la cola y la cabeza del puente.

El resultado **no** supone que `L − e` sea acíclico, ni que los bloques sean unitarios,
ni `n ≤ 5`: vale para todo digrafo finito y todo `|L|`. El certificado de §4 comprueba
la forma fuerte (Teorema 2) para **todos** los arcos, no sólo los puentes.

## 2. Demostración

Se usan dos cosas: `L` fuertemente conexo y la criticalidad de `e`. Escribimos `P ⇝`
para "hay camino en `L − e`" y `P →` para un arco de `L` (posiblemente `e`).

**Paso A. `v ⇝ u` en `L − e`.**
En `L` hay camino `v ⇝ u` (conexión fuerte). Si no usa `e`, ya está. Si lo usa, sea
`v ⇝ u → v ⇝ u` su descomposición en la **primera** aparición de `e`; el prefijo
`v ⇝ u` no usa `e`, luego es camino en `L − e`. ∎

**Paso B. Para todo `w ∈ L`: `w ⇝ u` en `L − e`.**
Igual que A con `w` en lugar de `v`: si el camino `w ⇝ u` de `L` usa `e`, el prefijo
hasta la primera aparición de `e` termina en `u` y no lo usa. ∎

**Paso C. Para todo `w ∈ L`: si `u ⇝ w` en `L − e`, entonces `w ∈ [u]`.**
Por el paso B (con `w`) tenemos `w ⇝ u` en `L − e`; junto con `u ⇝ w`, los dos
vértices están en la misma SCC de `L − e`. ∎

**Paso D. `[u]` es sumidero.**
Supongamos un arco `a → b` de `L − e` con `a ∈ [u]` y `b ∉ [u]`. Como `u ⇝ a`
(en `L − e`, por definición de bloque) se sigue `u ⇝ b`, y el paso C da `b ∈ [u]`,
contradicción. Luego ningún arco de `L − e` sale de `[u]` hacia otro bloque. ∎

**Paso E. Para todo `w ∈ L`: `u ⇝ w` en `L − e` implica `w ∈ [u]`; y `v ⇝ u` da
`u ⇝ v` falso por hipótesis, así que `[u] ≠ [v]`.**
Lo segundo es inmediato: si `[u] = [v]` entonces `u ⇝ v` en `L − e`, contra la
criticalidad. ∎

**Paso F. `[v]` es fuente.**
Supongamos un arco `a → b` de `L − e` con `b ∈ [v]` y `a ∉ [v]`. De `a → b ⇝ v`
sale `a ⇝ v`. Falta `v ⇝ a` para contradecir `a ∉ [v]`: por el paso A, `v ⇝ u` en
`L − e`; y `u ⇝ a` en `L − e` porque el camino `u ⇝ a` de `L` o no usa `e`, o es de
la forma `u ⇝ u → v ⇝ a` y su prefijo no lo usa. Componiendo, `v ⇝ u ⇝ a`, luego
`a ∈ [v]`. Contradicción. ∎

**Paso G. `[v]` alcanza a todo bloque.**
Sea `w ∈ L`. En `L` hay camino `v ⇝ w`. Si no usa `e`, es camino en `L − e`. Si usa
`e`, sea `v ⇝ u → v ⇝ w` la descomposición en la primera aparición de `e`: el prefijo
`v ⇝ u` no usa `e`, y el sufijo `v ⇝ w` usa **una** aparición menos. Inducción sobre
el número de apariciones de `e`: siempre existe camino `v ⇝ w` sin usar `e`. ∎

**Paso H. Unicidad de la fuente.**
Sea `S` otra fuente de `Cond(L − e)`, `S ≠ [v]`, y `w ∈ S`. Por el paso G,
`[v] ⇝ [w] = S`; si el camino tuviera longitud ≥ 1, `S` recibiría un arco y no sería
fuente. Luego `S = [v]`. ∎

**Paso I. Unicidad del sumidero.**
Sea `T` otro sumidero, `T ≠ [u]`, y `w ∈ T`. Por el paso B, `w ⇝ u` en `L − e`,
luego `T ⇝ [u]`; si el camino tuviera longitud ≥ 1, saldría un arco de `T` y no sería
sumidero. Luego `T = [u]`. ∎

**Caso no crítico (Teorema 2).**
Si `u ⇝ v` en `L − e`, el paso A da `v ⇝ u` en `L − e`, luego `L − e` sigue siendo
fuertemente conexo: hay un solo bloque, `[u] = [v] = L`, que es simultáneamente la
única fuente y el único sumidero (con `λ = 1`). ∎

Con F, D, H, I quedan probados existencia y unicidad de fuente y sumidero, y sus
identidades `fuente = [v]`, `sumidero = [u]`. El Corolario 3 se sigue de H y G
(`λ ≥ 2` porque `[u] ≠ [v]` en el caso crítico), y el Corolario 4 de que en un DAG
todo vértice es alcanzable desde alguna fuente y alcanza algún sumidero (pasos H e I
aplicados a `Cond(L − e)`). ∎

**Observación (por qué P3 parecía empírica).** La instrucción sellada de T3 y de
`salida-6` cuenta `fuentes` y `sumideros` **después** de condensar, y publica el
resultado como hallazgo. La prueba muestra que esos dos campos son constantes `1` y
`1` en todo corte válido: son una **identidad estructural**, no un dato sobre
software. Medirlos no aporta evidencia a favor de `H_ABANICO`; sólo comprueba que el
instrumento no está roto.

## 3. Lo que el lema NO dice

- **No** dice que `L − e` sea acíclico, ni que los bloques tengan tamaño 1. `λ = 2`
  significa "dos bloques", y ambos pueden seguir siendo cíclicos y grandes.
- **No** dice nada del **tamaño** de los bloques: por eso `λ` y el perfil de tamaños
  siguen siendo medidas con contenido (P1 y P2 sobreviven; ver `UMBRAL_RELATIVO.md`).
- **No** se extiende a un `e` que no sea arco de `L`, ni a la retirada de un conjunto
  de arcos: con dos arcos a la vez la condensación puede tener varias fuentes.
- **No** habla de `G`: el lema es sobre `L`. El "exilio" y el marco externo de la
  convención sellada son un ingrediente aparte (P4), y el lema no los toca.
- **No** dice que `fuentes = 1` sea informativo. Al contrario: convierte ese campo en
  un chequeo de integridad del instrumento, no en un dato sobre software.

## 4. Certificado

`certificado_lema.py` verifica el lema de dos formas independientes.

**(a) Exhaustivo, `n = 2..5`.** Recorre **todos** los digrafos sobre `n` vértices
(`2^(n(n−1))`), se queda con los fuertemente conexos y, para **cada arco**, comprueba
las identidades de bloque. La implementación es propia y deliberadamente distinta de
la del instrumento: clausura transitiva por máscaras de bits (sin Tarjan, sin
diccionarios, sin el código de la medida), y la SCC se lee de la alcanzabilidad
mutua. Se cuentan por separado los puentes, y el enunciado se comprueba en todos los
arcos —también los no críticos—, que es el Teorema 2.

| `n` | digrafos | fuertemente conexos | arcos revisados | puentes | fuente ≠ `[v]` | sumidero ≠ `[u]` | fuentes ≠ 1 | sumideros ≠ 1 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 4 | 1 | 2 | 2 | 0 | 0 | 0 | 0 |
| 3 | 64 | 18 | 78 | 48 | 0 | 0 | 0 | 0 |
| 4 | 4,096 | 1,606 | 11,832 | 4,392 | 0 | 0 | 0 | 0 |
| 5 | 1,048,576 | 565,080 | 6,326,360 | 1,351,120 | 0 | 0 | 0 | 0 |
| **total** | **1,052,740** | **566,705** | **6,338,272** | **1,355,562** | 0 | 0 | 0 | 0 |

Se revisan **todos** los arcos de cada grafo fuertemente conexo (6,338,272 arcos, de
los cuales 1,355,562 son puentes) y en ninguno falla el enunciado: ni una fuente que
no sea `[v]`, ni un sumidero que no sea `[u]`, ni un corte con dos fuentes o dos
sumideros. La tabla de `n = 5` cubre 565,080 grafos, el 99.7 % del total.

`sha256` del script: `1d573cef02e62ea80d62383e325b2aa6d7b5bfc089cc910ea306473c00fbadcf`.

**(b) Con el instrumento real.** Los 408 cortes de T3 medidos con
`geometria.scc_ids` + `geometria.condensacion` —el mismo código que produce
`cortes_t3.json`— dan `fuente == [v]` y `sumidero == [u]` en 408/408.

**Nota de instrumentación.** La primera versión de `revisar_n` calculaba la clausura
transitiva **sin** cierre reflexivo: un vértice con el único arco de entrada
suprimido quedaba en un bloque unitario que `particion` no asignaba (`comp = −1`), y
el verificador reportaba fuentes y sumideros múltiples en `n = 2` (2 fallos) y
`n = 3` (48 fallos) sobre grafos donde el lema se cumple. Se corrigió añadiendo la
diagonal (`R[i] |= 1 << i`, un vértice siempre se alcanza a sí mismo por el camino de
longitud 0) y una aserción de que todo vértice queda asignado; con el arreglo los
fallos son 0 en `n = 2..4` y los recuentos de puentes (`n = 3`: 48) coinciden con una
cuenta por fuerza bruta independiente. El episodio queda escrito porque es justo el
tipo de error que un certificado debe poder exhibir: el verificador también se
verifica.

## 5. Consecuencias para el corte T3

1. **P3 deja de ser predicción.** Pasa de "regularidad medida en 6,367 cortes" a
   "teorema". No cuenta como evidencia a favor de `H_ABANICO`; se retira del cómputo
   de apoyo empírico.
2. **P5 era identidad, con la guarda que T3 ya había publicado.** Doblar `L` (T1)
   sustituye cada bloque `C` de `L − e` por `C ∪ sat(C)`, de tamaño exactamente
   doble y con el mismo nombre mínimo (`sat(x) = x~tw > x`). Por tanto la partición
   de `L − e` se transporta y `Cond(L' − e) ≅ Cond(L − e)`: `λ` y `cadena` se
   conservan siempre; `M` y `dc` se doblan, y `lado` se conserva, **mientras el
   marco externo no compita**, que es exactamente la guarda `M > 0` y `en_L` del
   corte T3 (389 de 408 cortes, 0 fallos allí). Fuera de la guarda quedan las 19
   filas degeneradas que T3 §6 ya publicó —15 anulaciones y 4 exilios—: el marco
   externo no se dobla, así que `L` doblado puede adelantarlo y cambiar `M` de
   dueño. Es un desajuste de escala entre la figura y su marco, no una fragilidad
   del software ni un fallo nuevo de este corte.
3. **El "releva el 100 %" era la compuerta, no el doblado.** T1 no fuerza el
   relevo: lo que hace es que todo bloque perdido pase a tener tamaño par `≥ 2` y
   por tanto entre en `C2` bajo `|C| ≥ 2`. Bajo `|C| ≥ 1`, que admite como bloque
   perdido al más pequeño posible, el relevo ya era
   `408/408` **antes** de doblar, porque todo puente parte `L` en al menos dos
   bloques y siempre hay algún bloque perdido: el bit es constante `1`. Su tasa publicada
   (14/408 en T3) mide el umbral, no el software. `UMBRAL_RELATIVO.md` §8 la
   tabula para 16 compuertas.
4. **Quedan dos leyes empíricas, y una es más delgada de lo que parecía.** P1
   (`λ = 2` en 80–90 % con cola pesada) y P2 (cortes sin cadena 4–7 %, todos con
   `λ ≥ 4`) son las únicas predicciones que podrían fallar y que por tanto informan.
   Se sostienen en T3 (P1: 330/408 = 80.9 %; P2: 23/408 = 5.64 %) y siguen siendo el
   contrato del corte. Pero de las dos mitades de P2 la segunda **no puede fallar**:
   `corte sin cadena ⇒ λ ≥ 4` es teorema (§5.2), así que el único contenido falsable
   de P2 es la tasa. `λ = 4` **sí** existe en T3 —8 cortes, todos con cadena—; lo que
   T3 no tiene es un corte **sin cadena** con `λ = 4`, que es otra afirmación y se
   mide en §5.1. Las tres familias suman 355/6,775 cortes sin cadena (5.24 %), todas
   dentro de la banda 4–7 %.
5. **El artefacto metodológico se localiza.** Lo que el corte T3 llamó "T2 destruye
   el 96.6 % de los bits de relevo" no es una medida de fragilidad: es el efecto de
   una compuerta no homogénea sobre una figura que se dobla de forma equivariante.
   Bajo `|C| ≥ 1` o cualquiera de las 11 compuertas relativas, T2 no rompe **ni una**
   de las 6,775 filas. `UMBRAL_RELATIVO.md` convierte esa atribución en experimento
   controlado y mide el 96.6 % frente a las otras 15 compuertas.

### 5.1 Dónde vive `λ = 4` (control, no una ley nueva)

`control_lam4.py` tabula `λ = 4` contra `cadena` en los 6,775 cortes y contrasta con el
test **exacto** hipergeométrico (`control_lam4.json`; `math.comb` y `Fraction`, sin
`float` y sin `χ²`). El nulo de cada fila es la propia familia, no otra:

| familia | `λ = 4` con cadena | `λ = 4` sin cadena | esperado sin cadena | `P(≤)` |
|---|---:|---:|---:|---:|
| T3 | 8/385 (2.08 %) | **0/23** | 0.45 | **0.626** |
| wheels | 53/5,480 (0.97 %) | 44/300 (14.67 %) | 5.03 | 0.999999 |
| PyPI | 15/555 (2.70 %) | 3/32 (9.38 %) | 0.98 | 0.987 |
| **total** | 76/6,420 (1.18 %) | 47/355 (13.24 %) | 6.45 | — |

Leída así, la "anomalía de T3" se deshace: con su propia tasa se esperan `0.45` cortes
con `λ = 4` entre los 23 sin cadena, y ver cero es el desenlace más probable
(`P = 0.626`), así que no hay carencia que explicar.

El `P = 0.034` que sale al contrastar `0/23` con los `47/332` de Python **no es un nulo
equivocado**: es un test de dos muestras válido sobre la misma estratificación (cortes
sin cadena), y responde a otra pregunta —¿se parece T3 a Python?—, no a la de carencia
—¿es raro `0/23` bajo la tasa propia de T3?—. Las dos lecturas conviven porque miden
cosas distintas, y **ninguna decide**: lo que decide es que la celda `λ = 4` está en el
borde inferior del soporte, y eso es teorema (§5.2).

Lo que el control deja medido es lo inverso: **en Python `λ = 4` se concentra en los
cortes sin cadena**, `44/300` frente a `53/5,480` (wheels: `P(X ≥ 44) = 9.9·10⁻³²`
exacto) y `3/32` frente a `15/555` (PyPI: `P ≥ 3 = 0.069`, no concluyente por
separado). El agregado de las tres familias da `P = 4.1·10⁻³¹`, casi todo wheels. No
es efecto de tamaño: los `λ = 4` de wheels abarcan `|L|` de 7 a 2,283. El nulo de
grados de M1.4 muestra abajo que esa concentración también la produce —y en mayor
grado— la secuencia de grados.

Tres precisiones para no sobreleer el control:

- Es **post-hoc**: el corte no registró este contraste antes de medir, así que no es
  una predicción de P2 ni una ley nueva. Es una pregunta abierta con un dato fuerte.
- La "hipótesis `import type`" no está disponible como *añadir* arcos: el extractor de
  T3 (`extraer_ts.py`, `PATRON_IMPORT`) ya acepta `import type` y `export type`, así
  que esos arcos **ya están** en `grafos_t3.json`. El experimento que queda es el
  inverso —re-extraer sin arcos de tipo—, que cambia el grafo y con él todos los
  números: corte aparte (`LEEME.md` §6).
- El control que decide la pregunta es un **nulo de grados preservados** sobre las SCC
  de cada paquete: si el azar reproduce el 13.24 %, `λ = 4` mide dispersión y no
  arquitectura. No se corrió en M1.2; se corrió en el addenda **M1.4** y se reporta
  abajo.

#### M1.4 — nulo de grados preservados: veredicto

`nulo_grados.py` (`nulo_grados.json`) responde la pregunta con un nulo de
**Maslov–Sneppen** sobre las SCC `L` de cada paquete sin tocar los sellados:

- **Muestra fijada antes del nulo.** Universo de paquetes activos (`n ≥ 2`, `m ≥ 2`
  en `L`), ordenados por `(m, paquete, n)`; tres estratos por terciles y la mitad
  redondeada hacia arriba elegida por Fisher–Yates parcial con `RNG(20261228)`
  (splitmix64 entero): T3 30 → 15, wheels_29 27 → 15, PyPI 90 → 53 → 27. Total 57
  paquetes, 4,183 cortes reales.
- **Grafo nulo.** Cada réplica parte del grafo real de `L` y aplica `10·m` swaps
  aceptados `(a,b),(c,d) → (a,d),(c,b)` que preservan grado de entrada y salida de
  cada vértice, sin auto-lazos ni arcos repetidos; cada lote se acepta sólo si el
  dígrafo sigue siendo fuertemente conexo (si no, se revierte). `R = 64` réplicas por
  paquete; la semilla de cada `(familia, paquete, réplica)` es SHA-256 de
  `20261228|familia|paquete|replica` y el PRNG es entero (`splitmix64`). Se aceptaron
  17,342,720 swaps (39 paquetes alcanzaron su objetivo); 18 paquetes quedaron fijos
  porque su secuencia de grados no admite ningún swap simple (p. ej. `qdrant-client`,
  `nbconvert`, `mistune`), y se documentan en `paquetes_fijos`.
- **Instrumento.** Camino rápido `dominadores Lengauer–Tarjan + Tarjan por corte`,
  validado contra fuerza bruta en 120 dígrafos pequeños (0 fallos) y contra
  `cortes_de_paquete` en los 57 paquetes de la muestra: 4,183/4,183 cortes, multiconjunto
  `(λ, cadena)` idéntico, 0 fallos. En las 64×57 réplicas el teorema §5.2 se cumple:
  `sin λ < 4` = 0.

La muestra no reproduce la tasa de cortes sin cadena del corpus en wheels (2.81 %
frente a 5.19 %; total 3.08 % frente a 5.24 %): el estrato alto muestral de wheels
incluye `anthropic`/`openai`/`mlflow` y deja fuera `twilio`/`stripe`, que concentran
cortes sin cadena. Por eso el contraste que decide es **intra-muestra, real contra
nulo**, y el corpus completo queda como referencia de contexto.

| ámbito | real | nulo medio [mín–máx] | `P(≤)` | `P(≥)` |
|---|---:|---:|---:|---:|
| T3 | `λ=4 sin / sin cadena`: 0.00 % | 26.96 % [8.33–64.28] | **1/65** | 65/65 |
| T3 | `λ=4 sin / cortes`: 0.00 % | 1.68 % [0.41–3.76] | **1/65** | 65/65 |
| T3 | `λ=4 con / cortes`: 2.08 % | 3.11 % [1.22–7.29] | 16/65 | 50/65 |
| T3 | `λ=2 / cortes`: 81.66 % | 75.63 % [70.58–80.49] | 65/65 | **1/65** |
| T3 | `sin cadena / cortes`: 5.83 % | 6.28 % [2.90–9.24] | 22/65 | 44/65 |
| wheels | `λ=4 sin / sin cadena`: 17.14 % | 39.54 % [29.26–50.00] | **1/65** | 65/65 |
| wheels | `λ=4 sin / cortes`: 0.48 % | 0.90 % [0.62–1.30] | **1/65** | 65/65 |
| wheels | `λ=4 con / cortes`: 0.91 % | 1.52 % [1.00–2.00] | **1/65** | 65/65 |
| wheels | `λ=2 / cortes`: 90.40 % | 85.00 % [83.55–86.58] | 65/65 | **1/65** |
| wheels | `sin cadena / cortes`: 2.81 % | 2.28 % [1.81–2.85] | 64/65 | 2/65 |
| PyPI | `λ=4 sin / sin cadena`: 10.00 % | 38.99 % [14.28–75.00] | **1/65** | 65/65 |
| PyPI | `λ=4 sin / cortes`: 0.47 % | 1.74 % [0.47–2.94] | 2/65 | 65/65 |
| PyPI | `λ=4 con / cortes`: 3.79 % | 4.29 % [2.35–8.33] | 24/65 | 44/65 |
| PyPI | `λ=2 / cortes`: 78.19 % | 75.91 % [69.26–80.19] | 53/65 | 13/65 |
| PyPI | `sin cadena / cortes`: 4.73 % | 4.58 % [1.93–8.25] | 40/65 | 26/65 |
| **total** | `λ=4 sin / sin cadena`: 14.72 % | 37.65 % [26.41–47.74] | **1/65** | 65/65 |
| **total** | `λ=4 sin / cortes`: 0.45 % | 0.99 % [0.67–1.37] | **1/65** | 65/65 |
| **total** | `λ=4 con / cortes`: 1.12 % | 1.75 % [1.18–2.44] | **1/65** | 65/65 |
| **total** | `λ=2 / cortes`: 89.28 % | 84.01 % [82.49–85.52] | 65/65 | **1/65** |
| **total** | `sin cadena / cortes`: 3.08 % | 2.63 % [2.18–3.12] | 62/65 | 4/65 |

Los `P` son Monte Carlo exacto `(1 + #{réplicas ≥ real})/65` y su análogo `≤`, con
`R = 64` (suelo `1/65`); los recuentos enteros están en `nulo_grados.json`. En
recuento de `λ = 4` sin cadena: T3 real **0** frente a nulo medio 4.0 [1–9]; wheels
real **18** frente a 33.4 [23–48]; PyPI real **1** frente a 3.7 [1–6]; total real
**19** frente a 41.0 [28–57].

**Veredicto.** El nulo no reproduce el enriquecimiento de `λ = 4` entre cortes sin
cadena: lo **supera**. La secuencia de grados (más conectividad fuerte) ya genera
`38 %` de `λ = 4` entre los cortes sin cadena en el total, frente al `15 %` real, y en
ese enriquecimiento el nulo queda por encima del real en las 64 réplicas de las tres
familias (`P(≤) = 1/65` en T3, wheels, PyPI y total). En el agregado (y en wheels) la
tasa de `λ = 4` global y la de `λ = 4` **con** cadena también quedan por debajo del
nulo (`P(≤) = 1/65` en ambas); en T3 y PyPI el contraste de `λ = 4` con cadena no es
concluyente (`16/65` y `24/65`) y el de `λ = 4` sin cadena en PyPI empata en el mínimo
(`2/65`). En conjunto, los grafos reales **suprimen** `λ = 4` respecto del nulo de
grados, no lo enriquecen. Por tanto, el `13.24 %` observado en el corpus —o el
`14.67 %` de wheels— **no es señal arquitectónica positiva más allá de los grados**:
si acaso es una depresión relativa a lo que los grados predicen.

El `0/23` de T3 tampoco se explica por sus grados: su nulo da 26.96 % de enriquecimiento
y 4.0 cortes `λ = 4` sin cadena de media en la muestra, así que el cero de T3 es una
supresión aún más fuerte (`P(≤) = 1/65`), no una carencia que la dispersión de grados
explique. La diferencia T3↔Python sigue existiendo en real (0 % frente a 17 % en la
muestra), pero ambas familias están por debajo de su propio nulo; el diamante de T3
no vuelve como ley y el "exceso" de Python no pasa el juez de grados.

Lo que el nulo deja en pie:

- **P1 (`λ = 2`)**: el nulo ya produce 75.6–85.0 % de `λ = 2` (la mayor parte de P1 es
  efecto de grados), pero el real queda 4–6 puntos por encima en T3 (81.66 % frente a
  75.63 %, `P(≥) = 1/65`), wheels (90.40 % frente a 85.00 %, `P(≥) = 1/65`) y total
  (89.28 % frente a 84.01 %, `P(≥) = 1/65`); en PyPI no es concluyente (78.19 % frente
  a 75.91 %, `P(≥) = 13/65`). P1 conserva, pues, un residuo arquitectónico real sobre
  grados, pequeño en magnitud.
- **P2 (tasa sin cadena)**: el nulo la reproduce dentro de la muestra en T3
  (`P(≥) = 44/65`), PyPI (`26/65`) y total (`4/65`, no concluyente); sólo wheels queda
  algo alta (`2/65`). En la muestra, la tasa falsable de P2 no separa a los grafos
  reales del nulo de grados, coherente con la lectura de §5.2; pero en la cola pesada
  (M1.5) sí lo hace, y en dirección real > nulo (9.90 % frente a 7.02 %,
  `P(≥) = 1/65`), así que la tasa 4–7 % no es homogénea entre paquetes.

Limitaciones declaradas: `R = 64` fija el suelo del Monte Carlo en `1/65`; la muestra
es la mitad de los paquetes activos y excluye `twilio`/`stripe` en wheels, por lo que
la tasa sin cadena muestral de wheels es menor que la del corpus; 18 paquetes quedan
fijos por rigidez de grados (idénticos en real y nulo). Ninguna de las conclusiones
depende de esos fijos: el sentido y la magnitud del déficit se sostienen en wheels y
en T3, y el teorema §5.2 se cumple en todas las réplicas.

#### M1.5 — sesgo muestral, cola pesada y cruce de P1 con las hojas de Pestaña 7

La muestra de M1.4 (15 de 27 paquetes activos en wheels) dejaba fuera 2,048 cortes de
wheels: 195/2,048 (9.52 %) sin cadena y 24 de los 26 `λ = 4` sin cadena de wheels,
concentrados en `twilio` (120 sin cadena), `stripe` (35), `prefect` (15), `wandb`
(14) y `pinecone` (5); los otros 9 paquetes excluidos aportan 6 sin cadena en 140
cortes. Para que el veredicto no dependa de ese sesgo, M1.5 fija a priori un control
de cola pesada —esos 5 paquetes, el top-5 de wheels por `|sin cadena|`; el control es
condicional a ese conjunto, no una muestra aleatoria— y corre el mismo nulo
Maslov–Sneppen (`R = 64`, `splitmix64`, `10·m` swaps, misma derivación de semilla y
misma validación: 120 casos 0 fallos, 5 paquetes 0 fallos, `sin λ < 4 = 0`): 1,908
cortes reales, 189 sin cadena, 24 `λ = 4` sin cadena, 14 con cadena, 1,581 `λ = 2`
(`control_cola_pesada.py`, `control_cola_pesada.json`).

| ámbito top-5 | real | nulo medio [mín–máx] | `P(≤)` | `P(≥)` |
|---|---:|---:|---:|---:|
| `λ=4 sin / sin cadena` | 12.69 % | 19.17 % [11.94–26.47] | **4/65** | 62/65 |
| `λ=4 sin / cortes` | 1.25 % | 1.34 % [0.84–1.89] | **4/13** | 46/65 |
| `λ=4 con / cortes` | 0.73 % | 2.34 % [1.63–3.23] | **1/65** | 65/65 |
| `λ=2 / cortes` | 82.86 % | 78.36 % [76.53–80.09] | 65/65 | **1/65** |
| `sin cadena / cortes` | 9.90 % | 7.02 % [5.79–8.00] | 65/65 | **1/65** |

En recuento de `λ = 4` sin cadena: real **24** frente a nulo medio 25.47. El déficit
de `λ = 4` sin cadena sobrevive débil en el agregado top-5 (enriquecimiento
`P(≤) = 4/65`; tasa `4/13`; recuento 24 frente a 25.47), y en `twilio` (12 frente a
13.67) y `prefect` (1 frente a 4.23, `P(≤) = 2/65`), pero `stripe` invierte (9 frente
a 4.19, `P(≥) = 2/65`; enriquecimiento 25.71 % frente a 51.03 %). La lectura de M1.4
—los grafos reales suprimen `λ = 4` respecto del nulo— se sostiene como tendencia
agregada, no paquete a paquete.

| paquete | cortes | `λ=2` real vs nulo (`P(≥)`) | `sin cadena` real vs nulo (`P(≥)`) | `λ=4 sin` real / nulo medio | hojas P7 |
|---|---:|---:|---:|---:|---|
| `twilio` | 568 | 69.36 % vs 58.32 % (`1/65`) | 21.12 % vs 17.34 % (`1/65`) | 12 / 13.67 | no |
| `stripe` | 939 | 91.05 % vs 91.53 % (`48/65`) | 3.72 % vs 0.87 % (`1/65`) | 9 / 4.19 | no |
| `prefect` | 211 | 82.46 % vs 76.43 % (`2/65`) | 7.10 % vs 6.60 % (`5/13`) | 1 / 4.23 | sí (39 enlaces) |
| `wandb` | 142 | 80.98 % vs 76.62 % (`6/65`) | 9.85 % vs 5.55 % (`4/65`) | 2 / 2.77 | sí (19 enlaces) |
| `pinecone` | 48 | 89.58 % vs 75.44 % (`1/13`) | 10.41 % vs 8.99 % (`4/13`) | 0 / 0.61 | no |

Aquí P1 (`λ = 2`) sobrevive en el agregado (`P(≥) = 1/65`); por paquete, `twilio`
(`1/65`) y `prefect` (`2/65`) quedan por debajo de 0.05, `wandb` (`6/65`) y
`pinecone` (`1/13` = 5/65) son positivos pero no concluyentes, y `stripe` no muestra
residuo (91.05 % frente a 91.53 %). La tasa sin cadena de P2 **no** es invariante en
la cola pesada: el real (9.90 %) supera al nulo (7.02 %, `P(≥) = 1/65`) y al promedio
del corpus (355/6,775), y esa dirección también aparece en paquetes sueltos
(`twilio`, `stripe`, `wandb`). Es decir, en los paquetes que más cortes sin cadena
concentran los grafos reales **añaden** cortes sin cadena respecto de sus grados; la
"invariante 4–7 %" es un promedio entre paquetes muy heterogéneos, no una tasa que
los grados expliquen.

**Cruce de P1 con las hojas de Pestaña 7.** `cruce_p1_hojas.py`
(`cruce_p1_hojas.json`) lee en solo lectura Pestaña 7 y reconstruye exactamente sus
344 enlaces hoja `F→R idénticos`: 331 cadenas `x→w→y` y 13 2-ciclos `x↔w`
(coincide `total`, `por_tipo`, `por_tipo_pkg` y ejemplos de
`fase2_radiografia_resultado.json`), repartidos en 16 paquetes. Cada enlace es un par
de arcos `a = u→w` (`forward_only`) y `b = w→v` (`return_only`) con `dc = (1,1)`,
`C2 = (0,0)`, `terminal` y `lost = {w}`, luego cada arco es un corte con
`M = L \ {w}` (`n−1` nodos) y `L−e` con exactamente dos SCC: `λ = 2`. Que una hoja
sea `λ = 2` es **definición**, no un hallazgo empírico; lo empírico es el residuo P1
sobre el nulo.

El cruce estructural contra los grafos sellados alcanza a 12 de los 16 paquetes:

- **78 enlaces corpus** (4 paquetes: `dbt-core` 17, `prefect` 39, `sentry-sdk` 3,
  `wandb` 19) usan el mismo `grafos_29.json` que wheels_29 (idéntico byte a byte,
  `sha256 9f8f687e…`): **78/78 enlaces = 156/156 arcos** se confirman como hojas
  (`lam=2`, `cadena`, `dc=1`, `C2=0`, `terminal`, lado esperado).
- **249 enlaces de proyección** (8 paquetes en wheels_29: `openai` 171, `anthropic`
  65, `huggingface_hub` 6, `aiohttp` 2, `httpx` 2; 3 en pypi_90: `anyio` 1, `jinja2`
  1, `typer` 1) usan un grafo de site-packages distinto del sellado: las
  coincidencias son estructurales. Se confirman **137/249 enlaces completos**
  (`openai` 102/171, `anthropic` 29/65, `httpx` 2/2, `huggingface_hub` 2/6,
  `jinja2` 1/1, `typer` 1/1; `aiohttp` 0/2, `anyio` 0/1) y en total **351/498
  arcos** de proyección; el resto es arco no puente, fuera de `L`, ausente en el
  grafo o sin mapear por nombres. Aparte, 17 enlaces de 4 paquetes (`click`,
  `litellm`, `pydantic`, `torch`) no tienen grafo sellado y no se cruzan.
- **Total: 507 arcos hoja distintos confirmados** en grafo sellado (215 enlaces
  completos), el **8.60 %** de los 5,891 cortes `λ = 2` del corpus. La familia de
  hojas de Pestaña 7 pesa, como mucho, un 8.6 % de P1 en el corpus.

**¿Es P1 "las hojas"? No.** El residuo de P1 sobre el nulo es empírico y no se agota
en las hojas:

- En la muestra M1.4, los 6 paquetes con al menos un arco hoja confirmado (`aiohttp`,
  `anthropic`, `anyio`, `dbt-core`, `jinja2`, `openai`) aportan 2,995/4,183 cortes
  (71.59 %) y 2,765/3,735 `λ = 2` (74.02 %), con tasa `λ = 2` 92.32 % frente a
  81.64 % en los 51 paquetes sin enlace P7; pero las hojas confirmadas son
  374/2,765 = 13.52 % de su `λ = 2`. `nulo_grados.json` no guarda nulo `λ = 2` por
  paquete en la muestra (sólo por ámbito), así que ahí no se atribuye el residuo a
  las hojas.
- `T3` no comparte ningún paquete con Pestaña 7 (0 enlaces) y conserva el residuo
  (+6.03 pp, `P(≥) = 1/65`).
- En el control top-5, que sí tiene nulo por paquete, `prefect` y `wandb` (con
  hojas) dan +6.03 pp (`P(≥) = 2/65`) y +4.36 pp (`P(≥) = 6/65`), mientras `twilio`
  (+11.03 pp, `P(≥) = 1/65`) y `pinecone` (+14.14 pp, `P(≥) = 1/13`) no tienen
  hojas y `stripe` (sin hojas) no tiene residuo (−0.48 pp, `P(≥) = 48/65`).

Conclusión de M1.5: P1 conserva un residuo empírico sobre el nulo de grados (+5.28 pp
en la muestra agregada M1.4, `+5.279883` exacto, `P(≥) = 1/65`; +4.49 pp en el
control top-5; +6.03 pp en T3), pero no es la firma de las hojas de Pestaña 7 —éstas
son una clase geométrica de `λ = 2` por definición y explican como mucho el 8.6 % del
`λ = 2` del corpus—; el residuo aparece en paquetes con y sin hojas. La tasa de P2 sí
separa del nulo en la cola pesada (real > nulo, `P(≥) = 1/65`), lo que debilita la
lectura de la tasa 4–7 % como invariante homogénea entre paquetes.

#### M1.6 — anatomía de `λ = 2`: `dc`, firma `(in, out)` y correspondencia con `M`

`residuo_lam2_dc.py` (`residuo_lam2_dc.json`) descompone los 5,891 cortes `λ = 2` de
las tres familias selladas (330 T3, 5,074 wheels_29, 487 pypi_90) por número de nodos
perdidos `dc` y, cuando `dc = 1`, por la firma `(in(w), out(w))` del nodo perdido `w`
en `L` (grados en `L`, no en `L − e`):

- `(1,1)`: `w` se aísla con una sola arista; subtipo `2_ciclo` si `pred(w) == succ(w)`
  y `cadena_simetrica` si `pred(w) != succ(w)`.
- `(1,>1)` y `(>1,1)`: sólo la arista entrante (respectivamente saliente) de `w` es
  puente.
- `(>1,>1)`: imposible retirando una sola arista (comprobado `= 0` en las tres
  familias y en el top-5).

| familia | `λ=2` | `dc=1` | `dc≥2` | `(1,1)` | `(1,>1)` | `(>1,1)` | `(>1,>1)` | nodos `(1,1)` | `2_ciclo` | `cadena_simetrica` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| T3 | 330 | 309 (93.636363 %) | 21 | 156 | 90 | 63 | 0 | 78 | 10 | 68 |
| wheels_29 | 5,074 | 5,065 (99.822625 %) | 9 | 1,934 | 1,275 | 1,856 | 0 | 967 | 21 | 946 |
| pypi_90 | 487 | 459 (94.250513 %) | 28 | 188 | 171 | 100 | 0 | 94 | 11 | 83 |

Tres identidades automáticas, no hallazgos: con `λ = 2, dc = 1` se cumple siempre
`cadena = True`, `terminal = True` y `C2 = 0` bajo `Abs(2)` (los 309/5,065/459 cortes
`dc = 1` de cada familia, y los 1,578 del top-5); `(>1,>1)` no puede aislar `w`
retirando una sola arista; y el nodo perdido es el único `x ∈ g["ln"]` con
`tam2[comp2[x]] == 1`. La descomposición no es uniforme: `dc ≥ 2` pesa 6.36 % en T3 y
5.75 % en PyPI pero sólo 0.18 % (9/5,074) en wheels_29.

**Top-5 de wheels (donde vive el residuo de P1).** En los 5 paquetes de M1.5
(1,908 cortes, 1,581 `λ = 2`), `dc = 1` es 1,578 (99.81 %) y `dc ≥ 2` sólo 3
(`prefect` 1, `wandb` 2); las firmas son `(1,1)` 526, `(1,>1)` 649, `(>1,1)` 403 y
`(>1,>1)` 0. Los 263 nodos `(1,1)` son **todos `cadena_simetrica`** (0 `2_ciclo`), y
los 116 arcos P7 confirmados en el top-5 son todos `cadena_simetrica` (58 enlaces en
`prefect` 39 y `wandb` 19).

| paquete | `λ=2` | `(1,1)` | `(1,>1)` | `(>1,1)` | `dc≥2` | nodos `(1,1)` | arcos P7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `twilio` | 394 | 0 | 391 | 3 | 0 | 0 | 0 |
| `stripe` | 855 | 374 | 131 | 350 | 0 | 187 | 0 |
| `prefect` | 174 | 78 | 66 | 29 | 1 | 39 | 78 |
| `wandb` | 115 | 38 | 56 | 19 | 2 | 19 | 38 |
| `pinecone` | 43 | 36 | 5 | 2 | 0 | 18 | 0 |

En wheels_29 los 21 nodos `2_ciclo` están en 6 paquetes: `qdrant-client` 10,
`uvicorn` 5, `huggingface_hub` 3, `cohere` 1, `dagster` 1 y `mlflow` 1; en T3 los 10
se reparten en `vue` 4, `hono` 2, `query` 2, `astro` 1, `nest` 1; en pypi_90 los 11 en
`tenacity` 4 y `dill`, `jinja2`, `jsonschema`, `pyrsistent`, `quart`, `taskiq`,
`websockets` con 1 cada uno.

**Reconciliación Pestaña 7 (13 `2_cycle`) contra wheels_29 (21 nodos `2_ciclo`).** No
son el mismo universo ni la misma unidad: P7 cuenta **enlaces** hoja (cada enlace es
un par de arcos `a = u→w`, `b = w→v`; 344 enlaces = 331 `chain` + 13 `2_cycle`), y
wheels_29 cuenta **nodos** hoja `(1,1)` `dc = 1`. Los 13 enlaces `2_cycle` de P7 se
reparten en `huggingface_hub` 6 (en wheels_29) y 7 fuera de wheels_29 (`torch` 5,
`jinja2` 1, `litellm` 1); los 21 nodos `2_ciclo` de wheels_29 son 15 forzados por
estrella (`qdrant-client` 10, `uvicorn` 5; un solo hub con `in_L = out_L = n_L − 1`)
y 6 no forzados (`huggingface_hub` 3, `cohere` 1, `dagster` 1, `mlflow` 1). Sólo
`huggingface_hub` coincide en ambos conjuntos: de los 6 enlaces P7 `2_cycle` del
paquete, 2 pares completos se confirman en el grafo sellado
(`huggingface_hub._commit_api`–`huggingface_hub.lfs` y
`huggingface_hub.hf_api`–`huggingface_hub.utils.endpoint_helpers`, 4 arcos) y
coinciden con 2 de los 3 pares `pure2` sellados (el tercero,
`huggingface_hub.utils`–`huggingface_hub.utils._telemetry`, no está en P7); los otros
4 enlaces P7 son proyección sobre el grafo instalado.

En wheels_29, P7 confirma 502 arcos de sus 324 enlaces: **423** sobre
`cadena_simetrica` (212 nodos: 211 con ambos arcos y 1 arco suelto), **4** sobre
`2_ciclo` (2 nodos, ambos arcos) y **75** asimétricos (firmas `(2,1)` 67, `(3,1)` 4,
`(1,2)` 4; `openai` 66, `anthropic` 6, `aiohttp` 2, `huggingface_hub` 1). La
cobertura P7 sobre el `(1,1)` de wheels_29 es **427/1,934 = 22.078593 %** de arcos y
**213/967 = 22.026887 %** de nodos con ambos arcos (211/946 = 22.304439 % de las
cadenas simétricas; 2/21 = 9.523809 % de los `2_ciclo`).

**Correspondencia con `M` de la pestaña de incidencia.** Con
`M_ij = #{w ∈ L_A : pred(w)=i, succ(w)=j}`, `L_A = {w : indeg=outdeg=1 en la SCC base
y base\w fuertemente conexa}`, la validación exacta sobre los 29 paquetes de
wheels_29 (versiones 29/29 idénticas, `grafos_29` `sha256 9f8f687e…` idéntico al
sellado) da:

- `tr(M) = Σ_i M_ii = pure2 = 21` → nodos `2_ciclo`;
- `Σ_{i≠j} M_ij = chains = 946` → nodos `cadena_simetrica`;
- `leaves = chains + pure2 = 967` → nodos `(1,1)` `dc = 1`; `M_entries` 629,
  `max_diag`, `max_secante` (nombres literales del JSON de incidencia) y
  `pairs_pure2` coinciden paquete a paquete. Única salvedad de `base_n`:
  `mercadopago` y `safetensors` tienen `scc_count 0` y `base_n 0` en incidencia; aquí
  `L` es el nodo trivial (`n_L = 1`, 0 cortes, `M` 0/0/0), que coincide.

El nulo Maslov–Sneppen de incidencia (semilla `20261222`, 100 réplicas,
`attempts_factor 10`, distinto del nulo de M1.4: `R = 64`, semilla `20261228`) separa
los dos orígenes de los 21 `2_ciclo`: `qdrant-client` (10) y `uvicorn` (5) quedan
exactamente reproducidos por grados (`10/10` y `5/5`, 100/100 réplicas ≥ real), es
decir son forzados por estrella; los 6 no forzados tienen `pure2` real frente a
media y réplicas ≥ real: `huggingface_hub` 3 / 0.73 / 6, `dagster` 1 / 0.04 / 4,
`mlflow` 1 / 0.19 / 17, `cohere` 1 / 0.81 / 62.

**Lectura de M1.6.** En el top-5, donde M1.5 localizó el residuo de P1 sobre el nulo,
los 526 cortes `(1,1)` son todos `cadena_simetrica`: el residuo de P1 no se explica
por `2_ciclo`. En wheels_29, los 21 `2_ciclo` se concentran en 6 paquetes y 15 de
ellos son forzados por grados (estrella); el nulo de incidencia sólo deja por encima
a `huggingface_hub`, `dagster` y `mlflow` en la cola (`6/100`, `4/100`, `17/100`), y
no a `cohere` (`62/100`). La reconciliación 13 vs 21 queda cerrada: P7 cuenta enlaces
`2_cycle` (13, la mitad fuera de wheels_29 o sobre grafos instalados) y wheels_29
cuenta nodos `2_ciclo` (21, 15 de ellos forzados por estrella), con solapamiento
confirmado de 2 pares completos en `huggingface_hub`.

#### M1.7 — cinco hipótesis pendientes y compuerta B

`hipotesis_m1_7.py` (`hipotesis_m1_7.json`) ejecuta el prerregistro congelado en
`PREREGISTRO_M1_7.md` (commit `21c10bf`) antes de medir. Valida primero: el camino
rápido reproduce `cortes_de_paquete` y `desglose` en los grafos reales, la muestra
M1.4 reproduce exactamente `nulo_grados.json` (estadísticas por familia/agregado,
medias y swaps por paquete, reales y paquetes fijos, 0 fallos) y el corpus reproduce
`umbral_relativo.json` (`6,775` cortes, `6,757` con bloque unitario interno). El
nulo de grados es el de M1.4 (`R = 64`, semilla `20261228`, 57 paquetes); no se mezcla
con el nulo de incidencia (`semilla 20261222`, 100 réplicas).

| # | hipótesis | veredicto | dato clave |
|---|---|---|---|
| 1 | `H_SIGNATURE_M` | `VALIDADA` | 29/29 paquetes, 5 bloques exactos, 0 discrepancias |
| 2 | `H_6_NOFORZADOS` | `NO_FORZADO` | `T = 6` real; nulo media 1.8125, máximo 5; `p_ge = 1/65` |
| 3 | `H_DC2_FAMILIA` | `RECHAZA` | wheels_29 `rho = +0.209609`, `p_le = 3505/4097` |
| 4 | `H_ABS2_NULO` | `FORZADA_POR_GRADOS` | muestra real 99.760937 %; mediana nula 99.9037 % |
| 5 | `H_LAMBDA4_CON` | `DEPENDIENTE_DEL_AMBITO` | M1.4 `RECHAZA`; top-5 `SUPRESION_CONCENTRADA_EN_CON` |
| B | compuerta de firma | `ASIMETRIA_NO_FORZADA_POR_GRADOS` | `D = -809` real, `p_le = 1/65` (abierta por 2 y 3) |

**1. `H_SIGNATURE_M`.** Es una identidad de conteo, no una ley empírica: en los 29
paquetes de wheels_29 se cumple `leaves = tr(M) + Σ_{i≠j} M_ij = chains + pure2 =
967 = 946 + 21`, con `M_entries`, `max_diag`, `max_secante` y `pairs_pure2` idénticos
a la pestaña de incidencia, `firmas.1_1 = 2·leaves` y `firmas.1_mayor/mayor_1`
repartiendo `dc = 1`; controles nominales `stripe` 187/187/0 (`max_secante 17`) y
`qdrant-client` 10/0/10 (`max_diag 10`).

**2. `H_6_NOFORZADOS`.** Sobre `cohere`, `dagster`, `huggingface_hub` y `mlflow`, el
estadístico primario por réplica `T = Σ pure2` da real `6` frente a media nula
`29/16 = 1.8125`, mediana `2`, mínimo `0` y máximo `5`: las 64 réplicas quedan por
debajo (`p_ge = 1/65`, `p_le = 1/1`), así que los seis `2_ciclo` no forzados exceden
lo que permiten los grados. Por paquete (real / media nula / `p_ge`): `cohere`
1 / 0.828125 / `44/65`; `dagster` 1 / 0.046875 / `4/65`; `huggingface_hub`
3 / 0.8125 / `1/13`; `mlflow` 1 / 0.125 / `9/65`. La persistencia replica a réplica
es heterogénea: `cohere.manually_maintained.tokenizers` aparece como `2_ciclo` en
16/64 réplicas (`6/64` con el mismo hub), `huggingface_hub.hf_api`–`endpoint_helpers`
en 7/64 (5/64 mismo hub), y las hojas `huggingface_hub.lfs` (hub `_commit_api`) y
`huggingface_hub.utils._telemetry` (hub `utils`) en 4/64 cada una; `dagster` y
`mlflow` en 0/64. El exceso es del agregado; ningún paquete individual
alcanza `1/65`.

**3. `H_DC2_FAMILIA`.** Spearman exacto entre `base_n = n_L` y `dc ≥ 2 / λ = 2`
(R = 4,096 permutaciones, semilla por familia): T3 `n = 30`, `rho = -0.699104`,
`p_le = 1/4097`; wheels_29 `n = 27`, `rho = +0.209609`, `p_le = 3505/4097`;
pypi_90 `n = 51`, `rho = -0.615707`, `p_le = 1/4097`. El artefacto universal de
talla/PyPI se **rechaza** porque wheels_29 no tiene asociación negativa (signo
positivo, no significativa); T3 y PyPI sí son compatibles con la asociación negativa.

**4. `H_ABS2_NULO`.** En la muestra M1.4 la promoción `1 → 2` bajo `Abs(2)` es
`4,173/4,183 = 0.997609` (99.760937 %), frente a una distribución nula de media
`0.999116`, mediana inferior `1038/1039 = 0.999037` (99.9037 %), mínimo `0.997596`,
máximo `0.999758` y `p_ge = 64/65`. El nulo reproduce la promoción y la supera
ligeramente: el veredicto es `FORZADA_POR_GRADOS`, no `SELECCION` (el margen material
de 1 pp ni siquiera se roza). Por familia, la mediana nula es `1/1` en T3, `104/105`
en pypi_90 y `3699/3700` en wheels_29.

**5. `H_LAMBDA4_CON`.** En el ámbito primario M1.4 (`C = 47`, `S = 19`, `N = 4183`),
`con` da `47/4183 = 1.1235 %` frente a media nula `1.7543 %` (`p_le = 1/65`) y `sin`
`19/4183 = 0.4542 %` frente a `0.9922 %` (`p_le = 1/65`). El cociente de supresión
`R_cs = sup_con / sup_sin = 0.714706 < 1`: el déficit relativo mayor está en `sin`, no
en `con`, y el ámbito primario devuelve `RECHAZA`. El estadístico condicional
`q4 = C/(C+S)` real `47/66` frente a mediana nula `67/105` (`p_le = 12/13`,
`p_ge = 6/65`) se reporta sin cambiar el criterio. En el ámbito secundario top-5
sellado M1.5, en cambio, `con` es `7/954` frente a `0.023417` (`p_le = 1/65`) y `sin`
`2/159` frente a `0.013447` (`p_le = 4/13`): `R_cs = 281004/94129 = 2.985307 > 1`,
`SUPRESION_CONCENTRADA_EN_CON`. Los ámbitos difieren: la supresión concentrada en
`con cadena` **no es universal** (`DEPENDIENTE_DEL_AMBITO`).

**Compuerta B.** Se abre porque `H_6_NOFORZADOS` da `NO_FORZADO` y `H_DC2_FAMILIA`
da `RECHAZA`. Sobre el mismo nulo M1.4, las firmas reales del agregado son
`(1,1)` 1,494, `(1,>1)` 701, `(>1,1)` 1,510, `(>1,>1)` 0; `D = #(1,>1) − #(>1,1) =
-809`, frente a nulo con media `-695.046875`, mediana `-694`, rango `[-727, -662]`:
las 64 réplicas quedan por encima (`p_le = 1/65`, `p_ge = 1/1`). El total asimétrico
`A = 2,211` también supera el máximo nulo `2,070` (`media 2,025.109375`, `p_ge =
1/65`). Veredicto: `ASIMETRIA_NO_FORZADA_POR_GRADOS`. Por familia el exceso se
concentra en wheels_29 (`D = -860` real, nulo medio `-735.984375`, `p_le = 1/65`);
T3 (`D = 22` frente a nulo medio `17.296875`) y pypi_90 (`D = 29` frente a
`23.640625`) quedan dentro del rango nulo (`p_ge = 8/65` y `6/65`). La asimetría
hacia `(>1,1)` no la produce el nulo de grados en el agregado, pero no es un efecto
parejo de las tres familias.

#### M1.8 — residuo doble de M1.7

`hipotesis_m1_8.py` (`hipotesis_m1_8.json`) ejecuta el prerregistro congelado en
`PREREGISTRO_M1_8.md` (commit `a5df7a7`) antes de medir. Antes de contrastar valida:
el instrumento (`autotest_rapido`, 120 casos, 0 fallos), la muestra M1.4 real contra
`nulo_grados.json`, `residuo_lam2_dc.json` e `hipotesis_m1_7.json` (`4,183` cortes,
`3,735` `λ = 2`, `4,173` con bloque unitario, `22` `pure2` totales y `10` residuales,
0 fallos), el nulo de grados M1.4 reproducido exactamente (`R = 64`, semilla
`20261228`, 57 paquetes, estadísticas por familia/agregado, medias y swaps por
paquete, fijos, 0 fallos) y el acuerdo exacto con los resúmenes por paquete de H6 de
M1.7 (`cohere`, `dagster`, `mlflow`, `nulo_media` `0.828125`, `0.046875`, `0.125` y
`p_ge` `44/65`, `4/65`, `9/65`). El ámbito primario son los 39 paquetes libres (57
menos los 18 fijos).

| # | hipótesis | veredicto | dato clave |
|---|---|---|---|
| 1 | `H_PURE2_M14` | `COMPATIBLE_CON_GRADOS` | `T = 9` real; nulo media `557/64 = 8.703125`; rango `[3, 15]`; `p_ge = 31/65` |
| 2 | `H_RESIDUO_LAM2_M14` | `COMPATIBLE_CON_GRADOS` | `T = 10` real; nulo media `117/32 = 3.65625`; rango `[1, 10]`; `p_ge = 2/65` |
| 3 | `H_RESIDUO_PURE2` | `COMPATIBLE_CON_GRADOS` | `J = 28` real; nulo media `337/16 = 21.0625`; rango `[12, 34]`; `p_ge = 9/65` |
| 3 | solape de paquetes | `SOLAPE_NO_EXCESIVO` | `|A| = 9`, `|B| = 5`, `O = 2`; `P(≥) = 2962/9139` |

**1. `H_PURE2_M14`.** Extiende H6 de M1.7 a los 39 paquetes libres de M1.4: el total
de nodos `pure2` real es `9` frente a una media nula de `8.703125` (mínimo `3`,
máximo `15`, mediana inferior `8`, `p_ge = 31/65`, `p_le = 42/65`). No alcanza el
umbral `1/65`: el exceso agregado de `pure2` que H6 localizó en cuatro paquetes de
wheels_29 no se sostiene al ampliar el contraste a los 39 libres de M1.4, porque el
agregado de 57 paquetes (`22` real frente a media `21.703125`, rango `[16, 28]`,
`p_ge = 31/65`) está dominado por los fijos (`qdrant-client` 10, `vue-query` 2,
`jsonschema` 1). Por
familia (real / media nula / `p_ge`): T3 `2 / 1.359375 / 27/65`; pypi_90
`4 / 3.578125 / 33/65`; wheels_29 `3 / 3.765625 / 46/65`.

**2. `H_RESIDUO_LAM2_M14`.** Los 10 cortes `λ = 2` sin bloque unitario (los `dc ≥ 2`,
`M ≥ 2` de M1.6: `vue:packages/reactivity` 2, `mlflow` 3, `openai` 1, `invoke` 1,
`rich-click` 3) tienen real `10` frente a media nula `3.65625` (mínimo `1`, máximo
`10`, mediana inferior `3`, `p_ge = 2/65`, `p_le = 1/1`). El extremo nulo se roza
(máximo nulo igual a 10; `P(≥) = 2/65` no llega a `1/65`), así que el veredicto es
`COMPATIBLE_CON_GRADOS`, no `EXCESO_NO_FORZADO_POR_GRADOS`. Por familia (real / media
nula / `p_ge`): T3 `2 / 0.578125 / 8/65`; pypi_90 `4 / 2.15625 / 9/65`; wheels_29
`4 / 0.921875 / 2/65`. Por paquete, los cinco casos con residuo positivo tienen
`p_ge` entre `1/65` y `7/65`, pero la masa nula por paquete es pequeña (media
`≤ 0.109375`), de modo que un solo paquete no sobrevive a la corrección implícita
del umbral.

**3. `H_RESIDUO_PURE2`.** El estadístico conjunto `J = 2·T_pure2 + T_resid` sobre los
39 libres da `28` real frente a media nula `21.0625` (mínimo `12`, máximo `34`,
mediana inferior `20`, `p_ge = 9/65`, `p_le = 59/65`), `COMPATIBLE_CON_GRADOS`. El
total de 57 paquetes da `J = 54` frente a `47.0625` (`[38, 60]`, `p_ge = 9/65`). Por
familia (real / media nula / `p_ge`): T3 `6 / 3.296875 / 12/65`; pypi_90
`12 / 9.3125 / 12/65`; wheels_29 `10 / 8.453125 / 2/5`. El solape de los conjuntos de
paquetes con `pure2 > 0` (`A`) y con residuo `λ = 2` sin bloque unitario (`B`) es
`O = 2` (`vue:packages/reactivity` y `mlflow`) sobre `|A| = 9`, `|B| = 5` y `N = 39`;
la hipergeométrica exacta da `P(O ≥ 2) = 2962/9139 = 0.324105 > 1/20`, así que
`SOLAPE_NO_EXCESIVO`. Sobre 57 paquetes, `|A| = 12`, `|B| = 5`, `O = 2`,
`P = 1699/6042 = 0.281198`: los dos residuos no se concentran en los mismos paquetes.
En conjunto, M1.8 cierra el residuo doble de M1.7 como **compatible con el nulo de
grados**: ni el exceso de `pure2` en los libres ni el de `λ = 2` sin bloque unitario,
ni su agregado `J`, superan el umbral preregistrado `1/65`, y su solape de paquetes
es compatible con independencia.

#### M1.9 — proyección de segundo nivel de la compuerta B

`hipotesis_m1_9.py` (`hipotesis_m1_9.json`) ejecuta el prerregistro congelado en
`PREREGISTRO_M1_9.md` (commit `55640d1`) antes de medir. Extiende la firma binaria
`(in, out)` de la compuerta B al par exacto de grados `(i, o)` del nodo unitario
perdido `w` en los cortes `λ = 2, dc = 1`, con familias `c_{1,k}`, `c_{k,1}`, niveles
`L_e`, desequilibrio firmado `D_e`, exceso total `E = Σ e·L_e`, asimetría ponderada
`W = Σ e·D_e` y mezcla por paquete `Q = Σ_p D_p²`. Antes de contrastar valida: el
instrumento (`autotest_rapido`, 120 casos, 0 fallos), la muestra M1.4 real contra
`nulo_grados.json`, `residuo_lam2_dc.json` e `hipotesis_m1_7.json` (`4,183` cortes,
`3,735` `λ = 2`, `3,705` firmas `dc = 1` = `3,735 − 30`, `mayor_mayor = 0`, `22`
`pure2` y `10` residuales, partición exacta `c_{i,o}` y `c_{i,o} = 0` si
`i > 1, o > 1`, 0 fallos), el nulo de grados M1.4 reproducido exactamente (`R = 64`,
semilla `20261228`, 57 paquetes, estadísticas, medias, swaps y fijos, 0 fallos), H6 de
M1.7 y las 64 entradas de `compuerta_B > firmas_por_replica` junto con los resúmenes
`D`/`A` globales y por familia de M1.7 (0 fallos). El ámbito primario son los 57
paquetes; se reportan también los 39 libres (los fijos sólo añaden constantes
idénticas en real y nulo).

| # | hipótesis | veredicto | dato clave |
|---|---|---|---|
| 1 | `H_B_EXCESO` | `EXCESO_DE_GRADO_NO_FORZADO_POR_GRADOS` | `E = 6,084` real; nulo media `154793/32 = 4,837.28125`; rango `[4571, 5101]`; `p_ge = 1/65` |
| 2 | `H_B_ASIM_PONDERADA` | `ASIMETRIA_PONDERADA_NO_FORZADA_POR_GRADOS` | `W = -722` real; nulo media `-14345/32 = -448.28125`; rango `[-691, -233]`; `p_le = 1/65` |
| 2 | `D_{e=1}` (secundario) | `EXTREMO_NO_FORZADO_POR_GRADOS` | `-531` real; nulo media `-442.109375`; `p_le = 1/65` |
| 2 | `D_{e≥2}` (secundario) | `COMPATIBLE_CON_GRADOS` | `-278` real; nulo media `-252.9375`; `p_le = 4/65` |
| 3 | `H_B_MEZCLA` | `MEZCLA_CONCENTRADA_NO_FORZADA_POR_GRADOS` | `Q = 736,823` real; nulo media `34442333/64 = 538,161.453125`; rango `[501956, 589553]`; `p_ge = 1/65` |

**1. `H_B_EXCESO`.** El exceso de grado total de los nodos perdidos es `6,084` real
frente a una media nula de `4,837.28125` (mínimo `4,571`, máximo `5,101`, mediana
inferior `4,826`, `p_ge = 1/65`, `p_le = 1/1`): las 64 réplicas quedan por debajo,
`EXCESO_DE_GRADO_NO_FORZADO_POR_GRADOS`. Sobre los 39 libres, `E = 6,079` frente a
`4,832.28125` (`[4566, 5096]`, `p_ge = 1/65`). Por familia (real / media nula /
`p_ge`): T3 `311 / 218.53125 / 1/65`; pypi_90 `217 / 205.046875 / 16/65`;
wheels_29 `5,556 / 4,413.703125 / 1/65`. La tabla exacta muestra que el exceso se
concentra en el nivel de exceso 2 y en las colas largas: `c_{1,5} = 66` (media nula
`57.1875`), `c_{1,9} = 24` (`16.84375`), `c_{1,23} = 3` (`0.359375`), con `c_{1,1} =
1,494` (`1,426.25`).

**2. `H_B_ASIM_PONDERADA`.** `W = -722` real frente a media nula `-448.28125` (mínimo
`-691`, máximo `-233`, mediana inferior `-461`, `p_le = 1/65`, `p_ge = 1/1`):
`ASIMETRIA_PONDERADA_NO_FORZADA_POR_GRADOS`. Sobre los 39 libres, `W = -721` frente a
`-447.28125` (`[-690, -232]`, `p_le = 1/65`). Por familia (real / media nula / `p`):
T3 `73 / 51.96875 / p_le = 11/13`; pypi_90 `75 / 66.765625 / p_le = 10/13`;
wheels_29 `-870 / -567.015625 / p_le = 1/65`. Los contrastes secundarios separan el
nivel 1 de los altos: `D_{e=1} = c_{1,2} - c_{2,1} = -531` frente a `-442.109375`
(`[-467, -419]`, `p_le = 1/65`, `EXTREMO_NO_FORZADO_POR_GRADOS`), mientras
`D_{e≥2} = -278` frente a `-252.9375` (`[-295, -224]`, `p_le = 4/65`,
`COMPATIBLE_CON_GRADOS`). Por familia, `D_{e=1}` es extremo sólo en wheels_29
(`-533 / -446.3125 / p_le = 1/65`), y `D_{e≥2}` sólo en wheels_29
(`-327 / -289.671875 / p_le = 1/65`), mientras T3 (`p_ge = 3/65`) y pypi_90
(`p_ge = 3/65`) quedan dentro. La asimetría de B queda así explicada por el primer
nivel de exceso en el agregado, con wheels_29 cargando ambos niveles.

**3. `H_B_MEZCLA`.** `Q = 736,823` real frente a media nula `538,161.453125` (mínimo
`501,956`, máximo `589,553`, mediana inferior `536,387`, `p_ge = 1/65`):
`MEZCLA_CONCENTRADA_NO_FORZADA_POR_GRADOS`. Sobre los 39 libres, `Q = 736,820` frente
a `538,158.453125` (`p_ge = 1/65`). Por familia (real / media nula / `p_ge`): T3
`384 / 203.640625 / 1/65`; pypi_90 `189 / 129.765625 / 4/65`; wheels_29
`736,250 / 537,828.046875 / 1/65`. Signos de `D_p` en los 57 paquetes: 20 positivos,
9 negativos, 28 ceros (libres: 19/7/13). Contribuyentes por `|D_p|`:
`wheels_29.anthropic` `-780` (nulo medio `-669.640625`), `wheels_29.openai` `-335`
(`-279.5`), `wheels_29.mlflow` `85` (`72.796875`), `wheels_29.dagster` `68`
(`59.375`), `wheels_29.gradio` `54` (`40.09375`), `wheels_29.dbt-core` `24`
(`17.03125`), `T3.astro:packages/astro` `19` (`13.359375`), `wheels_29.sqlalchemy`
`16` (`17.984375`), `pypi_90.coverage` `9` (`7.046875`), `pypi_90.anyio` `7`
(`4.359375`). La asimetría está más concentrada entre paquetes de lo que produce el
nulo de grados, y de nuevo wheels_29 domina `Q`. Ningún contraste de M1.9 se
promueve a ley empírica: P1 y P2 siguen siendo las dos únicas leyes empíricas.

#### M1.10 — selección de cola pesada y `λ = 4`

M1.5 fijó el top-5 (`twilio`, `stripe`, `prefect`, `wandb`, `pinecone`) ordenando
por `(-sin_cadena, -cortes, paquete)` los 14 paquetes de wheels_29 excluidos de la
muestra M1.4, y corrió el nulo sólo sobre ese conjunto fijo. El top-5 no es una
muestra aleatoria: se eligió condicionalmente por la cola real de `sin_cadena`. Los
9 paquetes excluidos no control (`huggingface_hub`, `tokenizers`, `sentry-sdk`,
`httpx`, `uvicorn`, `jupyter_server`, `tornado`, `mercadopago`, `safetensors`; 140
cortes reales, 6 sin cadena, 2 `λ = 4` sin cadena, 5 `λ = 4` con cadena, 119 `λ = 2`)
carecían de nulo. `hipotesis_m1_10.py` (`hipotesis_m1_10.json`) ejecuta el
prerregistro congelado en `PREREGISTRO_M1_10.md` (commit `6835ec5`) antes de medir:
corre el mismo nulo Maslov–Sneppen (`R = 64`, semilla `20261228`, `10·m` swaps
aceptados, lotes fuertemente conexos) sobre los 14 paquetes excluidos. En cada
réplica `r` reordena los 14 por `(-sin_cadena, -cortes, paquete)` y selecciona el
top-5 `T_r`, agregando sus métricas; el observado `T_obs` es el top-5 real con la
misma regla.

Antes de contrastar valida, con 0 fallos: `sha256` de `control_cola_pesada.py` y
`nulo_grados.py` frente a sus JSON; `autotest_rapido` (120 casos); los 14 nombres y
los reales de `anatomia_lam4.json`/`seleccion_detalle` (2,048 cortes, 195 sin cadena,
26 `λ = 4` sin cadena, 19 `λ = 4` con cadena, 1,700 `λ = 2`); la reproducción exacta
del nulo sellado de M1.5 para los 5 paquetes fijos (estadísticas, métricas, swaps,
campos `real_muestra`) y del agregado `control_top5` incluida su `sintesis` y
`sin_lam_menor_4 = 0`; y la consistencia de cada `T_r` (5 paquetes, suma exacta).
Sólo 44/64 réplicas coinciden en conjunto con `T_obs` (3 con el mismo orden);
frecuencias de selección: `twilio` 64, `prefect` 64, `stripe` 63, `wandb` 61,
`pinecone` 48, `huggingface_hub` 19, `jupyter_server` 1 y el resto 0.

| contraste (top-5) | real | nulo fijo M1.5 (media) | nulo emparejado por selección (media, rango) | `p_le` / `p_ge` sel. | veredicto |
|---|---:|---:|---|---|---|
| `tasa_lam4_con_cadena` | `7/954 = 0.007337` | `0.023417` | `0.023561`, `[0.016341, 0.038797]` | `1/65` / `1/1` | `DEFICIT_LAMBDA4_CON_NO_EXPLICADO_POR_SELECCION` |
| `q4 = con/(con+sin)` | `7/19 = 0.368421` | `0.634929` | `0.631717`, `[0.492537, 0.741935]` | `1/65` / `1/1` | `CONCENTRACION_EN_CON_NO_EXPLICADA_POR_SELECCION` |
| `tasa_lam4_sin_cadena` | `2/159 = 0.012578` | `0.013447` | `0.013734`, `[0.008479, 0.024248]` | `21/65` / `9/13` | `COMPATIBLE_CON_SELECCION` |
| `enriquecimiento_lam4_sin` | `8/63 = 0.126984` | `0.191777` | `0.192959`, `[0.119402, 0.264705]` | `3/65` / `63/65` | `COMPATIBLE_CON_SELECCION` |
| `tasa_sin_cadena` (P2) | `21/212 = 0.099056` | `0.070250` | `0.071386`, `[0.057955, 0.137730]` | `64/65` / `2/65` | `COMPATIBLE_CON_SELECCION` |
| `tasa_lam2` (P1) | `527/636 = 0.828616` | `0.783695` | `0.782097`, `[0.680892, 0.800950]` | `1/1` / `1/65` | `EXCESO_NO_EXPLICADO_POR_SELECCION` |

**Lectura.** El déficit de `λ = 4 con cadena` del top-5 **no se explica por la
selección**: las 64 réplicas reseleccionadas quedan por encima del real
(`p_le = 1/65`), y `q4` conserva la concentración en `con` (`p_le = 1/65`). El
cociente de supresión `R_cs_sel = 2.940847` (media nula seleccionada sobre real,
con/sin) supera 1 y el primario tiene `p_le = 1/65`, luego
`SUPRESION_CONCENTRADA_EN_CON_SOSTENIDA`; el conjunto fijo regenerado da
`2.985358` y el sellado de M1.7 `281004/94129 = 2.985307`. Lo que sí cambia es P2:
la tasa de cortes sin cadena deja de ser extrema bajo selección (`p_ge` pasa de
`1/65` fijo a `2/65` emparejado; media `0.071386`), y ni `λ = 4 sin cadena` ni su
enriquecimiento se separan del nulo seleccionado. P1 (`λ = 2`) mantiene su exceso
(`p_ge = 1/65`). Las medias nulas seleccionadas cambian poco respecto del conjunto
fijo (cortes `1880.609375` vs `1893.796875`; sin cadena `133.343750` vs
`133.046875`; `λ = 4 con` `44.109375` vs `44.343750`; `λ = 4 sin` `25.687500` vs
`25.468750`; `λ = 2` `1472.187500` vs `1484.171875`), pero el rango seleccionado es
más ancho porque `T_r` intercambia miembros y la selección condicional sí explica
la cola de P2. Nada de M1.10 se promueve a ley empírica: P1 y P2 siguen siendo las
dos únicas leyes empíricas.

#### M1.11 — polaridad de lado y reversión por escala

El campo `lado` de `marco.desglose` (compuerta `Abs(2)`) es `forward_only` si el
vértice cabeza `u` del puente crítico queda en el bloque dominante `M` de `L − e`,
`return_only` si queda `v`, y `both` en cualquier otro caso (incluido exilio o
empate). Ningún nulo anterior lo había medido. `hipotesis_m1_11.py`
(`hipotesis_m1_11.json`) ejecuta el prerregistro congelado en
`PREREGISTRO_M1_11.md` (commit `597a99e`) antes de correr el nulo: extiende el
mismo nulo Maslov–Sneppen de M1.4 (`R = 64`, semilla `20261228`, `10·m` swaps
aceptados, lotes fuertemente conexos) sobre la misma muestra de 57 paquetes
(4,183 cortes reales: 240 T3, 3,732 wheels_29, 211 pypi_90) registrando `lado`
con el mismo candidato externo `max_out` original y el desempate sellado
`(-tamaño, nombre mínimo)`. Para cada estrato —`all`, `lam2` (`λ = 2` con cadena),
`long` (`λ ≥ 3` con cadena), `sin` (sin cadena)— mide `S_x = F_x − R_x`,
`N_x = F_x + R_x + B_x` y la polaridad `p_x = S_x / N_x`; los contrastes de
reversión son `D_sin = p_sin − p_lam2` y `D_long = p_long − p_lam2`. Los p-valores
son exactos con `R_eff = 64` y umbral `1/65`.

Valida con 0 fallos: `sha256(nulo_grados.py)` contra `nulo_grados.json`;
`autotest_rapido` (120 casos) y autotest extendido de lado (72 casos, 168 cortes,
los tres lados vistos); los 57 paquetes reales contra `marco.cortes_de_paquete`
en el multiconjunto `(lam, cadena, lado)` y en los totales sellados de M1.4
(4,183 cortes); la reproducción exacta del nulo M1.4 por paquete y por ámbito
(0 fallos); y la consistencia `N_lam2 + N_long + N_sin = N_all`, `F+R+B=N`,
`sin_lam_lt4 = 0` en real y las 64 réplicas. Dos corridas consecutivas producen
`hipotesis_m1_11.json` idéntico byte a byte (`cmp` RC 0).

| ámbito / estrato | `F` | `R` | `B` | `N` | `S = F−R` | `p = S/N` |
|---|---:|---:|---:|---:|---:|---:|
| T3 `lam2` | 105 | 83 | 8 | 196 | 22 | `11/98 = 0.112244` |
| wheels_29 `lam2` | 1,256 | 2,116 | 2 | 3,374 | −860 | `−430/1687 = −0.254890` |
| wheels_29 `long` | 98 | 129 | 26 | 253 | −31 | `−31/253 = −0.122529` |
| wheels_29 `sin` | 86 | 16 | 3 | 105 | 70 | `2/3 = 0.666666` |
| pypi_90 `lam2` | 92 | 63 | 10 | 165 | 29 | `29/165 = 0.175757` |
| agregado `lam2` | 1,453 | 2,262 | 20 | 3,735 | −809 | `−809/3735 = −0.216599` |
| agregado `long` | 127 | 143 | 49 | 319 | −16 | `−16/319 = −0.050156` |
| agregado `sin` | 101 | 23 | 5 | 129 | 78 | `26/43 = 0.604651` |

| contraste | real | media nula | rango nulo | `p_le` / `p_ge` | veredicto |
|---|---:|---:|---|---|---|
| `p_lam2` wheels_29 (primario) | `−430/1687` | `−0.234715` | `[−0.244759, −0.223239]` | `1/65` / `1/1` | `POLARIDAD_MAS_RETURN_QUE_GRADOS` |
| `D_sin` wheels_29 | `4664/5061` | `0.424797` | `[0.196210, 0.603264]` | `1/1` / `1/65` | `CONTRASTE_MAYOR_QUE_GRADOS` |
| `D_long` wheels_29 | `56493/426811` | `0.011148` | `[−0.059553, 0.096210]` | `1/1` / `1/65` | `CONTRASTE_MAYOR_QUE_GRADOS` |
| `p_sin` wheels_29 | `2/3` | `0.190081` | `[−0.042857, 0.367816]` | `1/1` / `1/65` | `POLARIDAD_MAS_FORWARD_QUE_GRADOS` |
| `p_long` wheels_29 | `−31/253` | `−0.223567` | `[−0.286637, −0.142857]` | `1/1` / `1/65` | `POLARIDAD_MAS_FORWARD_QUE_GRADOS` |
| `p_lam2` T3 | `11/98` | `0.095413` | `[0.044444, 0.136094]` | `49/65` / `17/65` | `COMPATIBLE_CON_GRADOS` |
| `p_lam2` pypi_90 | `29/165` | `0.142570` | `[0.081761, 0.229813]` | `61/65` / `1/13` | `COMPATIBLE_CON_GRADOS` |
| `p_lam2` agregado | `−809/3735` | `−0.200306` | `[−0.209410, −0.189650]` | `1/65` / `1/1` | `POLARIDAD_MAS_RETURN_QUE_GRADOS` |
| `D_sin` agregado | `131897/160605` | `0.439383` | `[0.275692, 0.566053]` | `1/1` / `1/65` | `CONTRASTE_MAYOR_QUE_GRADOS` |
| `D_long` agregado | `198311/1191465` | `0.050685` | `[−0.027403, 0.122096]` | `1/1` / `1/65` | `CONTRASTE_MAYOR_QUE_GRADOS` |

**Lectura.** En wheels_29 los cortes `λ = 2` se inclinan a `return_only` más de lo
que produce el nulo de grados (`p_lam2 = −430/1687`, `p_le = 1/65`), mientras los
cortes sin cadena se inclinan a `forward_only` (`p_sin = 2/3`, `p_ge = 1/65`) y
`λ ≥ 3` con cadena queda también más a `forward` que el nulo (`p_long = −31/253`,
`p_ge = 1/65`). Las dos reversiones preinscritas `D_sin` y `D_long` superan al
nulo (`p_ge = 1/65` en ambas). T3 y pypi_90, en cambio, tienen `p_lam2` dentro del
rango nulo; el agregado hereda la señal de wheels_29. La asimetría de lado no es
sólo una consecuencia de la secuencia de grados en wheels_29, pero no se extiende
a las otras dos familias en su contraste primario. M1.11 no se promueve a ley
empírica: P1 y P2 siguen siendo las dos únicas leyes empíricas; P3 y P5 son
identidades, y el resultado de lado es una propiedad contrastada de la muestra.

#### M1.12 — polaridad como función de escala y forma, no de familia

M1.11 dejó una pregunta abierta: `p_lam2 = −430/1687` en wheels_29 podía ser una
propiedad de la familia o el efecto de dos paquetes gigantes (`anthropic`,
`openai`) que concentran cortes y grado. `PREREGISTRO_M1_12.md` (commit
`da8b453`) fija la respuesta antes de medir. `hipotesis_m1_12.py`
(`hipotesis_m1_12.json`) corre el nulo Maslov–Sneppen de M1.4 (`R = 64`, semilla
`20261228`, `10·m` swaps aceptados) sobre los 71 paquetes con nulo disponible: los
57 de la muestra M1.4 más los 14 adicionales de M1.10, midiendo `lado` con el
mismo `max_out` y el desempate sellados. Se validan sin fallos la integridad y los
autotests, los 71 reales contra `marco.cortes_de_paquete` (6,231 cortes: 4,183 de
la muestra M1.4 y 2,048 adicionales), la reproducción exacta del nulo M1.4/M1.11 en
los 57 paquetes (por paquete, por ámbito y `side_por_replica`) y la reproducción
exacta de series y totales de M1.10 en los 14 adicionales. Dos corridas producen
`hipotesis_m1_12.json` idéntico byte a byte (`cmp` RC 0).

| contraste de nivel | real | media nula | rango nulo | `p_le` / `p_ge` | veredicto |
|---|---:|---:|---|---|---|
| 13 de wheels_29 sin gigantes (primario) | `127/365 = 0.347945` | `0.300946` | `[0.281027, 0.320588]` | `1/1` / `1/65` | `POLARIDAD_MAS_FORWARD_QUE_GRADOS` |
| gigantes (`anthropic`+`openai`) | `−557/1322 = −0.421331` | `−0.391039` | `[−0.405179, −0.376954]` | `1/65` / `1/1` | `POLARIDAD_MAS_RETURN_QUE_GRADOS` |
| `anthropic` contra su nulo propio | `−1/2 = −0.500000` | `−0.466963` | `[−0.486888, −0.452131]` | `1/65` / `1/1` | `POLARIDAD_MAS_RETURN_QUE_GRADOS` |
| `openai` contra su nulo propio | `−167/542 = −0.308118` | `−0.281415` | `[−0.299798, −0.263473]` | `1/65` / `1/1` | `POLARIDAD_MAS_RETURN_QUE_GRADOS` |
| media igual peso de gigantes | `−219/542 = −0.404059` | `−0.374189` | `[−0.387391, −0.360700]` | `1/65` / `1/1` | `POLARIDAD_MAS_RETURN_QUE_GRADOS` |
| wheels_29 completo (29) | `−289/2537 = −0.113914` | `−0.102170` | `[−0.110640, −0.095519]` | `1/65` / `1/1` | `POLARIDAD_MAS_RETURN_QUE_GRADOS` |
| grandes `n ≥ 500` (6) | `−793/4333 = −0.183014` | `−0.160316` | `[−0.172051, −0.151679]` | `1/65` / `1/1` | `POLARIDAD_MAS_RETURN_QUE_GRADOS` |
| chicos `n < 500` (23) | `215/741 = 0.290148` | `0.238747` | `[0.213352, 0.259776]` | `1/1` / `1/65` | `POLARIDAD_MAS_FORWARD_QUE_GRADOS` |

La prueba exacta de rangos entre los 6 grandes y los 21 chicos con `p_lam2`
definido (`W = 142`, `296,010` combinaciones) da `p_le = 23173/98670 = 0.234853`
y `p_ge = 230147/296010 = 0.777497`: `COMPATIBLE_CON_RANGO`. La separación entre
los agregados es fuerte contra el nulo de grados, pero el rango por paquete no
alcanza el umbral `1/65` con 27 paquetes definidos.

Las permutaciones preinscritas (`R_PERM = 4096`, semilla
`20261229|clave|r`, Kendall `K = C − D`) miden asociación con escala en la
muestra de 57 y en la escalera de 29 paquetes, y concentración de grado en la
muestra de 57:

| prueba (ámbito) | covariable | `k_eff` | `K` | `gamma` | `p_le` / `p_ge` | veredicto |
|---|---|---:|---:|---:|---|---|
| escala 57 | `n` | 55 | 386 | `0.326013` | `4089/4097` / `10/4097` | `ASOCIACION_POSITIVA` |
| escala 57 | `m` | 55 | 393 | `0.329421` | `4090/4097` / `9/4097` | `ASOCIACION_POSITIVA` |
| escala 57 | densidad | 55 | 424 | `0.355704` | `4095/4097` / `3/4097` | `ASOCIACION_POSITIVA` |
| escala 29 | `n` | 27 | 38 | `0.113095` | `3222/4097` / `879/4097` | `COMPATIBLE_CON_PERMUTACION` |
| escala 29 | `m` | 27 | 57 | `0.168141` | `3627/4097` / `501/4097` | `COMPATIBLE_CON_PERMUTACION` |
| escala 29 | densidad | 27 | 131 | `0.386430` | `4093/4097` / `8/4097` | `ASOCIACION_POSITIVA` |
| concentración vs nulo medio 57 | cuota salida | 56 | −443 | `−0.318018` | `5/4097` / `4093/4097` | `CONCENTRACION_ASOCIADA_NEGATIVA` |
| concentración vs nulo medio 57 | cuota entrada | 56 | −499 | `−0.358219` | `1/4097` / `1/1` | `CONCENTRACION_ASOCIADA_NEGATIVA` |
| concentración vs nulo medio 57 | cuota total | 56 | −435 | `−0.311381` | `2/4097` / `4096/4097` | `CONCENTRACION_ASOCIADA_NEGATIVA` |
| concentración vs residuo 57 | cuota salida | 55 | 34 | `0.026356` | `2485/4097` / `1626/4097` | `RESIDUO_ASOCIADO_COMPATIBLE` |
| concentración vs residuo 57 | cuota entrada | 55 | −60 | `−0.046511` | `1340/4097` / `2769/4097` | `RESIDUO_ASOCIADO_COMPATIBLE` |
| concentración vs residuo 57 | cuota total | 55 | −24 | `−0.018575` | `1812/4097` / `2299/4097` | `RESIDUO_ASOCIADO_COMPATIBLE` |

La clasificación por paquete contra su nulo propio (`R = 64`) resume la forma de
la muestra: en los 57 paquetes hay 2 extremos `return` (`anthropic`, `openai`),
3 extremos `forward` (`dagster`, `dbt-core`, `gradio`), 50 compatibles y 2 sin
datos; en los 71 hay 3 `return` (se añade `stripe`, `p_lam2 = −73/285`,
`p_le = 1/65`), 4 `forward` (se añade `twilio`, `p_lam2 = 194/197`,
`p_ge = 1/65`), 60 compatibles y 4 sin datos.

**Lectura.** La polaridad de `lado` en `λ = 2` no es de familia: dentro de
wheels_29 se invierte al quitar los dos gigantes (13 paquetes, `p_ge = 1/65`),
cada gigante es extremo `return` también frente a su propio nulo, el agregado
de los 6 grandes es `return` y el de los 23 chicos es `forward`. La señal no se
reduce a tamaño en el rango por paquete (`COMPATIBLE_CON_RANGO`) y la asociación
con escala es positiva en la muestra de 57 y sólo por densidad en la escalera de
29; en la muestra de 57 la concentración de grado se asocia negativamente con el
nulo medio (`p_le` hasta `1/4097`) pero no con el residuo real menos nulo
(compatible en las tres cuotas). Eso apunta a que parte de la variación entre
paquetes es forma de grados explicada por el nulo y que la polaridad extrema se
concentra en los grandes; sigue siendo un resultado contrastado de esta muestra,
no una ley empírica nueva: P1 y P2 continúan siendo las dos únicas.

#### M1.13 — censo de 149 paquetes, anatomía mecánica de `lado` y cota `dc ≥ 3` en `λ = 4`

M1.12 dejó el nulo en 71 paquetes. `PREREGISTRO_M1_13.md` (commit `7580ff4`)
congela antes de medir el censo completo: `hipotesis_m1_13.py`
(`hipotesis_m1_13.json`) corre el mismo nulo Maslov–Sneppen de grados+lado de
M1.4/M1.11/M1.12 (`R = 64`, semilla `20261228`, `10·m` swaps aceptados) sobre
los **149** paquetes sellados (`T3` 30, `wheels_29` 29, `pypi_90` 90:
`149 × 64 = 9,536` réplicas por paquete). Los 39 inactivos (`n = 1, m = 0`: 2 de
`wheels_29` y 37 de `pypi_90`) no abortan: aportan `N = 0` al censo y el nulo
devuelve el grafo sin cortes. Se validan sin fallos la integridad y los tres
autotests, los 149 reales contra `marco.cortes_de_paquete` (6,775 cortes: 4,183
de la muestra M1.4, 6,231 en los 71 cubiertos, 544 en los 78 nuevos; multiconjunto
`(λ, cadena, lado, dc, firma, subtipo)` exacto y reproducción de
`residuo_lam2_dc.json`), el nulo M1.4/M1.11 en los 57, el nulo M1.10 en los 14,
el nulo M1.12 en los 71 y la consistencia de las 9,536 réplicas. Dos corridas
producen `hipotesis_m1_13.json` idéntico byte a byte (`cmp` RC 0).

| contraste de nivel | real | media nula | rango nulo | `p_le` / `p_ge` | veredicto |
|---|---:|---:|---|---|---|
| censo 149 (primario) | `−479/5891 = −0.081310` | `−0.073993` | `[−0.083104, −0.066472]` | `3/65` / `63/65` | `COMPATIBLE_CON_GRADOS` |
| T3 (30) | `13/165 = 0.078787` | `0.064538` | `[0.016181, 0.110344]` | `56/65` / `2/13` | `COMPATIBLE_CON_GRADOS` |
| wheels_29 (29) | `−289/2537 = −0.113914` | `−0.102170` | `[−0.110640, −0.095519]` | `1/65` / `1/1` | `POLARIDAD_MAS_RETURN_QUE_GRADOS` |
| pypi_90 (90) | `73/487 = 0.149897` | `0.129318` | `[0.098398, 0.161147]` | `62/65` / `4/65` | `COMPATIBLE_CON_GRADOS` |
| nuevos 78 | `2/19 = 0.105263` | `0.091013` | `[0.051597, 0.132701]` | `58/65` / `8/65` | `COMPATIBLE_CON_GRADOS` |
| activos 110 | `−479/5891 = −0.081310` | `−0.073993` | `[−0.083104, −0.066472]` | `3/65` / `63/65` | `COMPATIBLE_CON_GRADOS` |
| muestra 71 | `−527/5435 = −0.096964` | `−0.087457` | `[−0.097081, −0.080110]` | `2/65` / `64/65` | `COMPATIBLE_CON_GRADOS` |
| sin cadena 149 | `49/71 = 0.690140` | `0.529240` | `[0.437956, 0.600719]` | `1/1` / `1/65` | `POLARIDAD_MAS_FORWARD_QUE_GRADOS` |
| `λ ≥ 3` con cadena 149 | `118/529 = 0.223062` | `0.132668` | `[0.075268, 0.179916]` | `1/1` / `1/65` | `POLARIDAD_MAS_FORWARD_QUE_GRADOS` |
| `λ = 4` con cadena 149 | `6/19 = 0.315789` | `0.262813` | `[0.086614, 0.425806]` | `51/65` / `3/13` | `COMPATIBLE_CON_GRADOS` |
| `λ = 4` sin cadena 149 | `27/47 = 0.574468` | `0.412807` | `[0.086206, 0.629629]` | `12/13` / `6/65` | `COMPATIBLE_CON_GRADOS` |

La descomposición mecánica de `λ = 2` en las seis categorías fijadas
(`dc = 1` y firma `(1,1)` separada en `2_ciclo` / `cadena_simetrica`; `(1, >1)`;
`(>1, 1)`; `(>1, >1)`; `dc ≥ 2`) es exacta en los 149 paquetes y en las 9,536
réplicas del nulo: 0 violaciones de las condiciones (a)–(d) y `desviación
mecánica = 0` en todos los agregados.

| categoría `λ = 2` (censo 149) | `N` | `F` | `R` | `B` | `S = F − R` |
|---|---:|---:|---:|---:|---:|
| `dc1_1_1_2ciclo` | 84 | 42 | 42 | 0 | 0 |
| `dc1_1_1_cadena_simetrica` | 2,194 | 1,097 | 1,097 | 0 | 0 |
| `dc1_1_mayor` | 1,536 | 1,536 | 0 | 0 | 1,536 |
| `dc1_mayor_1` | 2,019 | 0 | 2,019 | 0 | −2,019 |
| `dc1_mayor_mayor` | 0 | 0 | 0 | 0 | 0 |
| `dc_ge2` | 58 | 11 | 7 | 40 | 4 |
| **total** | **5,891** | **2,686** | **3,165** | **40** | **−479** |

La identidad mecánica `S_mecanico_esperado = (N−B)_{dc1_1_mayor} −
(N−B)_{dc1_mayor_1} + S_{dc_ge2}` coincide exactamente con `S_lam2` en cada
paquete y en los agregados (`T3`: `90 − 63 − 1 = 26`; `wheels_29`:
`1275 − 1856 + 3 = −578`; `pypi_90`: `171 − 100 + 2 = 73`; censo:
`1536 − 2019 + 4 = −479`). En las 9,536 réplicas del nulo tampoco hay
`dc1_mayor_mayor` ni desviación. La cota `λ = 4 ⇒ dc ≥ 3` se sostiene en real
(123 cortes, `dc_min = 3`, 0 violaciones) y en el nulo (13,448 cortes `λ = 4`,
`dc_min = 3`, 0 violaciones; media 210.125 por réplica).

La clasificación de cada paquete frente a sus 64 réplicas propias da en el censo
149: 3 extremos `return` (todos de `wheels_29`: `anthropic`, `openai`, `stripe`),
4 extremos `forward` (todos de `wheels_29`: `dagster`, `dbt-core`, `gradio`,
`twilio`), 101 compatibles y 41 sin datos (los 39 inactivos más `funcy` y
`marshmallow`, que tienen `N_lam2 = 0`). En los 78 nuevos no hay ningún extremo
(41 compatibles, 37 sin datos); los 71 cubiertos reproducen exactamente M1.12
(3/4/60/4).

**Lectura.** El censo completo no mueve el veredicto agregado de `λ = 2`:
`p_lam2 = −479/5891` queda dentro del rango nulo (`p_le = 3/65`), y la señal
`return` de `wheels_29` (`p_le = 1/65`) sigue siendo de esa familia, no del censo
ni de los 78 nuevos. Sin cadena (`49/71`) y `λ ≥ 3` con cadena (`118/529`) del
censo completo sí quedan más `forward` que el nulo (`p_ge = 1/65`), y `λ = 4`
con y sin cadena son compatibles. La asimetría de `lado` en `λ = 2` deja de ser
un residuo a explicar: es una **identidad mecánica exacta** —pares `(1,1)`
balanceados, `(1, >1)` sólo `forward`, `(>1, 1)` sólo `return` y el resto en
`dc ≥ 2`— que se cumple igual en real y en nulo; y `dc ≥ 3` para `λ = 4` se
comporta como cota estructural también bajo el nulo. Anatomía e identidad, no
ley empírica nueva: P1 y P2 siguen siendo las dos únicas.

#### M1.15 — re-extracción solo-valor de T3: P1 y P2 falsadas en la variante

`PREREGISTRO_M1_15.md` (commit `d1b25b3`) congela antes de medir una corrección
metodológica de extracción: re-extraer exactamente las mismas 30 unidades T3 y el
mismo universo de 4,486 nodos bajo una variante **solo-valor**, sin aristas que
provengan únicamente de matches de tipo (`import type`, `export type`, listas
`{ type A }`). El extractor nuevo `extraer_t3_valor.py` conserva `PATRON_IMPORT`,
resolución y universo sellados de `extraer_ts.py`, clasifica cada ocurrencia como
`tipo` o `valor` y escribe `grafos_t3_valor.json`; `hipotesis_m1_15.py` mide
antes/después con `marco.py` y `Abs(2)` y produce `hipotesis_m1_15.json`. No se
toca `~/investigacion-relevo-t3` ni `grafos_t3.json`.

Validaciones con 0 fallos: integridad de hashes de fuentes selladas y clones
(`HEAD` exacto, `sucios=0`), autotests del clasificador 27/27, nodos y contención
de aristas (`Σ E_T3 = 10,039`; `E_valor ⊆ E_T3`), reproducción exacta del estado
antes (408 cortes, 0 discrepancias campo a campo, P1/P2 sellados `SOBREVIVE`) y
determinismo (`cmp` RC 0 en dos corridas). El grafo solo-valor tiene
`E_valor = 7,983` de 10,039 aristas (79.52 %), `E_solo_tipo = 2,056` y
`E_mixta = 329`; sobre 20,025 ocurrencias clasificadas, 3,510 son `tipo` y
16,515 `valor` (R01 3,140 `tipo`; R02 363 `tipo`; R03 7 `tipo` / 13,712 `valor`;
R05 169 `valor`; R07 337 `valor`; R08 2,297 `valor`). En SCC, `L_max` baja de
144 a 61, `scc_ge2` de 65 a 41 y 13 paquetes pierden `|L| ≥ 2` (`astro-rss`,
`integrations/mdx`, `integrations/sitemap`, `markdown/satteri`,
`vite-plugin-astro` de astro; `platform-node` de nest; `query-core`,
`query-devtools`, `vue-query` de query; `openapi`, `react-query`, `server` de
trpc; `compiler-core` de vue).

Los cortes pasan de 408 a 194: 87 de los 408 permanecen con todos sus campos
idénticos, 61 permanecen pero cambian, 260 desaparecen y aparecen 46 nuevos. El
histograma de `λ` después es `2→146, 3→27, 4→5, 5→7, 6→4, 9→1, 10→1, 16→2,
27→1` (antes `2→330, 3→42, 4→8, 5→7, 6→9, 7→1, 8→1, 9→4, 10→2, 17→1, 27→1,
29→2`); `λ = 4` queda en 5 (2 con cadena, 3 sin cadena); `lado` global queda en
`F = 87, R = 80, B = 27, S = 7, p = 7/194 = 0.036082` (antes `F = 210, R = 164,
B = 34, S = 46, p = 23/204 = 0.112745`); `regimen` pasa a abanico 178 /
anulación 10 / exilio 6 (antes 389/15/4); `relay` 10 (antes 14); `fuentes` y
`sumideros` siguen siendo 1 en 194/194 cortes.

Con los umbrales sellados de P1 y P2, sin ajustar nada:

| ley | antes (408 cortes, grafo T3 sellado) | después (194 cortes, solo-valor) | veredicto |
|---|---|---|---|
| **P1**: `λ = 2` en 80–90 % y cola pesada (`max λ > 20`) | `330/408 = 80.88 %`, `λ_max = 29` | `146/194 = 73/97 = 75.25 %` (fuera de banda), `λ_max = 27` (cola sí) | **`FALSADA`** |
| **P2**: sin cadena 4–7 % y todos `λ ≥ 4` | `23/408 = 5.64 %`, `λ_min = 5` | `17/194 = 8.76 %` (fuera de banda), `λ_min = 4`, todos `λ ≥ 4` | **`FALSADA`** |

El veredicto global es **`T3_CAMBIA_CON_LEY_FALSADA`**. La vista fija 30 es la
primaria; la vista viva secundaria (17 paquetes con `|L| ≥ 2` y al menos un corte,
194 cortes) da exactamente los mismos veredictos `P1 FALSADA` y `P2 FALSADA`.

**Lectura.** Es un hallazgo negativo de robustez: al eliminar las aristas que sólo
provienen de importaciones de tipo, T3 cambia (10,039 → 7,983 aristas; 408 → 194
cortes) y las dos únicas leyes empíricas del corte M1 dejan de sostenerse en la
vista fija 30. No se reinterpreta el resultado, no se promueve ninguna ley nueva y
no se ajustan umbrales, definiciones, clasificación ni variantes: conforme a la
regla de parada del prerregistro, la corrida oficial es única, el resultado se
documenta tal cual y el corte se detiene. El grafo sellado de T3 y los artefactos
M1.1–M1.14 permanecen intactos; no se abre una segunda variante.

#### M2 OOS — validación fuera de muestra de P1 y P2: ambas falsadas

`PREREGISTRO_M2_OOS.md` (commit `e99e817`) congela antes de medir una prueba
fuera de muestra con paquetes que no pertenecen a T3, wheels_29 ni pypi_90:
los 9 estados `cohorte:*` retenidos de `fuente_estados65_min.json.gz` cuyo `pkg`
no está en el corpus sellado (`urllib3`, `click`, `flask`, `werkzeug`, `requests`,
`poetry`, `pydantic`, `rich`, `textual`); se excluyen `cohorte:aiohttp` y
`cohorte:httpx` porque sus paquetes están en wheels_29. `hipotesis_m2_oos.py`
lee la fuente en solo lectura, conserva los nodos `pkg`/`pkg.*` y las aristas
intra-paquete (`a != b`), forma `G_all` (`import`+`deferred`+`type`, primario) y
`G_valor` (`import`+`deferred`, secundario), mide con `marco.cortes_de_paquete`
y `Abs(2)` usando los umbrales sellados de P1 y P2, y escribe
`hipotesis_m2_oos.json`. No toca T3, M1.15 ni los perímetros externos.

Validaciones con 0 fallos: integridad de hashes (fuente y núcleo), muestra (65
estados, 11 `cohorte:*`, 9 presentes y fuera del corpus sellado), grafo bien
formado (`E_valor ⊆ E_all`, sin auto-aristas, nodos y aristas ordenados sin
duplicados), guarda del lema 182/182 cortes en `G_all` y 133/133 en `G_valor`
(315 comprobados, 0 fallos), P2 estructural (`todos_lam_ge4 = true` en ambos y
mínimo sin cadena 4) y determinismo (`cmp` RC 0 en dos corridas). Grafo primario
`G_all`: 9 paquetes, 725 nodos, 2,229 aristas, 18 SCC de tamaño ≥ 2,
`L_total = 273`, `L_max = 117`, 182 cortes. Grafo secundario `G_valor`: 2,009
aristas, 13 SCC de tamaño ≥ 2, `L_total = 170`, `L_max = 50`, 133 cortes
(`requests` aporta 0 cortes en `G_valor` y se reporta).

| ley | primario `G_all` (182 cortes) | secundario `G_valor` (133 cortes) | veredicto |
|---|---|---|---|
| **P1**: `λ = 2` en 80–90 % y cola pesada (`max λ > 20`) | `141/182 = 77.47 %`, `λ_max = 14` (`poetry`) | `85/133 = 63.90 %`, `λ_max = 18` (`poetry`) | **`FALSADA`** en ambos |
| **P2**: sin cadena 4–7 % y todos `λ ≥ 4` | `15/182 = 8.24 %`, sin cadena con `λ` 4–14, mínimo 4 | `17/133 = 12.78 %`, sin cadena con `λ` 4–18, mínimo 4 | **`FALSADA`** en ambos |

El veredicto global primario es **`NINGUNA_SOBREVIVE`** y el secundario coincide
(`NINGUNA_SOBREVIVE`). Por paquete en `G_all` (cortes, `λ = 2`, `no_cadena`):
`urllib3` 11, 10, 0; `click` 2, 2, 0; `flask` 11, 6, 0; `werkzeug` 5, 4, 1;
`requests` 3, 3, 0; `poetry` 40, 28, 5; `pydantic` 17, 14, 1; `rich` 12, 7, 2;
`textual` 81, 67, 6. La cola pesada de P1 no aparece (`λ_max = 14 < 20` en
`G_all`, 18 en `G_valor`), la tasa de `λ = 2` queda por debajo de 80 % en ambos
grafos y la tasa sin cadena supera 7 % en ambos; la mitad `λ ≥ 4` de P2 se
cumple como obliga el Teorema 5.

**Lectura y límites.** Es un resultado negativo fuera de muestra: P1 y P2 no
sobreviven en esta muestra nueva, ni en la extracción primaria ni en la
secundaria. No cambia el estado de P1/P2 en T3 ni en M1.15, no declara ley
nueva y no abre variantes; corrida oficial única y regla de parada aplicadas.
Límite de comparabilidad: los grafos de `estados65` incluyen docs, tests y
ejemplos y el filtro a nodos/aristas del paquete no reproduce byte a byte la
extracción sellada de T3; por eso M2 OOS se lee como validación externa de las
leyes bajo su propia extracción congelada, no como una re-medición celda a celda
de T3. La muestra se limita a los 9 paquetes retenidos prerregistrados.

### 5.2 Por qué `λ = 4` es el mínimo (teorema, no regularidad)

`control_lam4.py` encontró **0/6,775** cortes sin cadena con `λ < 4`. Eso no era una
regularidad afortunada: es una obligación. `teorema_diamante.py` lo demuestra y lo
censa (`teorema_diamante.json`).

> **Teorema 5.** Sea `D = Cond(L − e)`, un DAG de `k` bloques, y `D'` el digrafo `D`
> más el arco `[u] → [v]` (la imagen de `e`). Entonces `D'` es fuertemente conexo,
> porque `L` lo es y todo camino de `L` se proyecta en `D'`. Si `k ≤ 3`, `D` es una
> cadena. Luego **corte sin cadena ⇒ `λ ≥ 4`**, y `λ = 4` es alcanzable.

Por casos, con `D` acíclico y un solo arco añadido a la condensación:

- `k = 1`: una sola SCC; la condensación trivial es cadena.
- `k = 2`: el único cierre fuerte con un arco es el 2-ciclo, y el DAG de dos nodos con
  un arco es un camino. Con cero arcos, `D'` no puede ser fuerte.
- `k = 3`: `D'` fuerte exige un ciclo que toque los tres bloques, es decir un camino
  de dos arcos (cadena) cerrado por `e`. Cualquier otra forma deja dos fuentes o dos
  sumideros, y un arco no arregla ambas cosas sin fusionar bloques.
- `k = 4`: aparece el primer testigo, el **diamante** `0→1, 0→2, 1→3, 2→3` cerrado con
  `3→0`: dos bloques intermedios incomparables, uno arriba y uno abajo.

| censo | qué enumera | `λ < 4` sin cadena | primer `λ` no cadena |
|---|---|---:|---:|
| digrafos `n ≤ 4` | 11,912 cortes `(L, e)` | **0** | 4 (24 testigos) |
| abstracto `k ≤ 5` | DAG + 1 arco fuerte: 2/12/216/10,600 pares | **0** en `k ≤ 3` | 4 (24/216) |
| corpus | 6,775 cortes de T3, wheels y PyPI | **0** | 4 |

Los tres censos se calcularon con implementaciones independientes: el del corpus usa
`marco.cortes_de_paquete` (el mismo código de los cortes sellados) y se contrasta campo
a campo contra `control_lam4.json`, abortando si no coincide.

**Lo que esto cambia es P2, no T3.** Con `λ ≥ 4` garantizado por estructura, P2 se queda
con una sola mitad falsable: la tasa de cortes sin cadena. Y esa tasa **no distingue
familias**:

| familia | sin cadena | tasa | mínimo `λ` | mediana `λ` |
|---|---:|---:|---:|---:|
| T3 | 23/408 | 5.64 % | 5 | 7 |
| PyPI | 32/587 | 5.45 % | 4 | 6 |
| wheels | 300/5,780 | 5.19 % | 4 | 7 |
| **total** | 355/6,775 | 5.24 % | 4 | 7 |

Test exacto de homogeneidad T3 contra Python (23/408 frente a 332/6,367):
`P(≥) = 0.388`, `P(≤) = 0.695`. Indistinguibles.

De ahí la lectura correcta de §5.1: el `0/23` de T3 no es una carencia, es la ausencia
del **testigo mínimo** —T3 no tiene ningún corte sin cadena con cuatro bloques, y el
mínimo de los suyos es `λ = 5`— mientras esos 23 cortes se reparten en `λ = 5…29` con
mediana 7, igual que wheels y a un paso de PyPI (6). La diferencia de `λ = 4` es una
celda de borde, no una ley.

Una precisión para no pasarse de largo: `λ = 4` **con** cadena sí es común en T3 (8
cortes, escaleras de cuatro bloques). Lo que T3 no tiene es el diamante. El nulo de
grados de M1.4 (§5.1) responde: la dispersión de grados por sí sola produce más
`λ = 4`, con y sin cadena, del que muestran los grafos reales; la ausencia del diamante
en T3 queda como supresión relativa al nulo, no como carencia explicada por grados.
Este teorema no cambia: fija el mínimo, no la frecuencia.

## 6. Reproducción

```sh
cd ~/investigacion-relevo-marco
python3.14 -B certificado_lema.py           # exhaustivo n=2..5 + T3; escribe certificado_lema.json
python3.14 -B certificado_lema.py --n 4     # atajo (~0.2 s) para revisar el método
python3.14 -B umbral.py --calibrar          # 6,775 cortes sellados, campo a campo
python3.14 -B control_lam4.py               # tabla lambda=4 x cadena (~21 s)
python3.14 -B teorema_diamante.py           # teorema del mínimo + censo n<=4 (~28 s)
python3.14 -B anatomia_lam4.py              # anatomía de los 123 cortes lambda=4
python3.14 -B nulo_grados.py                # nulo de grados, 64 réplicas (~4.5–5.5 min)
python3.14 -B control_cola_pesada.py        # nulo en la cola pesada top-5 de wheels
python3.14 -B cruce_p1_hojas.py             # P1 contra las 344 hojas de Pestaña 7 (solo lectura)
python3.14 -B residuo_lam2_dc.py            # anatomía de lambda=2 (dc, firma) y cruce con P7/incidencia (~46 s CPU)
python3.14 -B hipotesis_m1_7.py             # prerregistro M1.7: cinco hipótesis y compuerta B (~8 min, 8 procesos)
python3.14 -B hipotesis_m1_8.py             # prerregistro M1.8: residuo doble de M1.7 (~4–8 min, 8 procesos)
python3.14 -B hipotesis_m1_9.py             # prerregistro M1.9: segundo nivel de B y mezcla (~4–8 min, 8 procesos)
python3.14 -B hipotesis_m1_10.py            # prerregistro M1.10: selección de cola pesada y lambda=4 (~4–8 min, 8 procesos)
python3.14 -B hipotesis_m1_11.py            # prerregistro M1.11: polaridad de lado y nulo de grados extendido (~4–6 min, 8 procesos)
python3.14 -B hipotesis_m1_12.py            # prerregistro M1.12: escala, concentración y unidad de paquete (~7 min, 8 procesos)
python3.14 -B hipotesis_m1_13.py            # prerregistro M1.13: censo de 149 paquetes y anatomía de lado (~35-45 min, 8 procesos)
python3.14 -B extraer_t3_valor.py           # M1.15: re-extracción T3 solo-valor; escribe grafos_t3_valor.json
python3.14 -B hipotesis_m1_15.py            # prerregistro M1.15: corte import type; escribe hipotesis_m1_15.json
python3.14 -B hipotesis_m2_oos.py           # prerregistro M2 OOS: validación fuera de muestra P1/P2; escribe hipotesis_m2_oos.json
python3.14 -B cli_fragilidad.py --self-test # CLI (contrato M1.1): guarda sintética + T3
python3.14 -B cli_fragilidad.py             # CLI: P1/P2 y guarda en 6,775 cortes; escribe cli_fragilidad.json (~1.7 min)
```

`extraer_t3_valor.py`, `hipotesis_m1_15.py`, `hipotesis_m2_oos.py`,
`cli_fragilidad.py`, `hipotesis_m1_8.py`,
`hipotesis_m1_9.py`, `hipotesis_m1_10.py`, `hipotesis_m1_11.py`,
`hipotesis_m1_12.py` e `hipotesis_m1_13.py` son deterministas (dos corridas, `cmp`
RC 0) y no escriben fuera de este directorio.
`certificado_lema.py` no lee ningún JSON sellado salvo `datos/grafos_t3.json`
(`13336a38…d074dce`), y no escribe nada fuera de su propio directorio.
