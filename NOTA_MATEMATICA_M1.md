# Nota matemática del corte M1

## Lema del puente, teorema del mínimo y estado epistémico

Este documento sintetiza el contenido matemático del corte **M1** de la línea de
relevo. Es autocontenido: fija la notación, enuncia y demuestra los resultados
teóricos, describe la certificación exacta y separa explícitamente lo que es
**teorema**, lo que es **identidad estructural**, lo que es **ley empírica** y lo
que es **observación de muestra**.

- Corte base: tag `corte-m1-v1`, commit `9523ed7` (`M1: lema del puente certificado
  y umbral relativo`).
- Cierre de datos M1.13: `b1c1357`; nota y registro M1.14: `1456cff`; prerregistro
  M1.15: `d1b25b3`; cierre M1.15: commit de este archivo (re-extracción solo-valor
  de T3, resultado negativo de robustez); prerregistro M2 OOS: `e99e817`; cierre
  M2 OOS: commit de este archivo (validación fuera de muestra en 9 paquetes de
  `estados65`, resultado negativo); prerregistro M3 theta: `61c71df`; cierre M3:
  `NOTA_M3_THETA.md` (reducción transitiva, exceso `μ` y familia theta; las tres
  hipótesis se falsan, sin ley empírica nueva); prerregistro M4 ancho: `d535f1e`;
  cierre M4: `NOTA_M4_ANCHO.md` (ancho del poset de alcanzabilidad de la
  condensación; las tres hipótesis se falsan, sin ley empírica nueva);
  prerregistro M5 cota: `20c32e3`; cierre M5: `NOTA_M5_COTA.md` (cota general
  `w(P(H)) ≤ μ(H) + 1`, dirección `P ∈ E_M5 ⇒ δ = 0` y refutación de C5-E con un
  testigo de T3; sin ley empírica nueva); prerregistro M6 holgura: `64a774e`;
  cierre M6: `NOTA_M6_HOLGURA.md` (descomposición exacta `δ = δ_arb + κ`,
  caracterización `δ_arb = 0 ⇔ a_FM = 0` y criterio exacto de igualdad C6.3;
  sin ley empírica nueva); prerregistro M7 cadenas: `44d5393`; cierre M7:
  `NOTA_M7_CADENAS.md` (caracterización `p(H) = n − ν_T(H)`, `ν_T = ν_C ⇔ p = w`,
  `p − w = κ`, descomposición de `κ` por caminos alternantes y criterio
  estructural `δ = 0 ⇔ a_FM = 0 ∧ p = w`; sin ley empírica nueva).
- Índice de artefactos, commits, scripts y prerregistros: `REGISTRO_MATEMATICO.md`.
- Reproducción y límites operativos: `LEEME.md` §4–§6.

Este documento no publica ni deposita nada, no modifica perímetros sellados y no
introduce resultados nuevos fuera de los commits citados.

---

## 1. Convenciones y definiciones

Sea `G = (V, E)` un digrafo finito, sin auto-lazos. Sea `L ⊆ V` un subconjunto
fuertemente conexo no vacío y `E[L]` el conjunto de arcos de `E` con ambos extremos
en `L`. Para un arco `e = (u, v) ∈ E[L]`, dirigido del extremo inicial `u` (cola) al
extremo final `v` (cabeza), se denota

- `L − e = (L, E[L] \ {e})`;
- `[w]` la componente fuertemente conexa (SCC) de `w` en `L − e`;
- `Cond(L − e)` el digrafo de bloques (condensación), con un arco `[a] → [b]`
  si existe un arco `a → b` en `L − e` con `a` y `b` en bloques distintos;
- `x ⇝ y` la existencia de un camino dirigido de longitud `≥ 0` en el digrafo
  indicado.

Un arco `e = (u, v) ∈ E[L]` es **puente** (o **arco crítico** de `L`) si `u` no
alcanza a `v` en `L − e`. En la convención sellada del corte, un corte es un puente
de la SCC `L` elegida por el marco, y `λ(e) = |SCC(L − e)|` es el número de bloques
de la condensación.

Para la lectura empírica se usan además:

- `cadena = True` si `Cond(L − e)` tiene un único orden topológico, es decir, si en
  todo paso de Kahn hay a lo sumo una fuente libre; de otro modo `cadena = False`.
  Un corte **sin cadena** es aquel con `cadena = False`.
- `M` es el bloque dominante de `L − e` que compite con la mayor SCC externa bajo
  la compuerta `|C| ≥ 2`; `dc = |L − M|` si `M` queda dentro de `L` y `dc = |L|` si
  `M` queda fuera.
- `lado` es `forward_only` si el extremo inicial `u` del puente queda en `M`,
  `return_only` si queda el extremo final `v`, y `both` en los demás casos
  (incluido exilio o empate); es la convención sellada de `marco.desglose`.
- Para `λ = 2` y `dc = 1`, el nodo perdido `w` tiene una **firma**
  `(in_L(w), out_L(w))` —grados en `L`, no en `L − e`—. La firma `(1,1)` se divide
  en dos subtipos que no deben confundirse:
  - `2_ciclo`, si `pred(w) = succ(w)`;
  - `cadena_simetrica`, si `pred(w) ≠ succ(w)`.
- `Abs(2)` es la compuerta `|C| ≥ 2`; `C2` es el mayor bloque perdido que pasa la
  compuerta; `relay = (C2 > 0)` y `terminal = (C2 = 0)`.

La firma `(1,1)` **no** es sinónimo de `2_ciclo` ni de una tangente: es sólo el par
de grados `(1,1)`, y se reparte entre `2_ciclo` y `cadena_simetrica`.

---

## 2. Resultados teóricos

### 2.1 Lema 1 (lema del puente)

> **Lema 1.** Sea `e = (u, v) ∈ E[L]` un puente de `L`. Entonces
> `Cond(L − e)` tiene exactamente una fuente, el bloque `[v]`, y exactamente un
> sumidero, el bloque `[u]`.

**Demostración.**

**Paso A.** `v ⇝ u` en `L − e`.
Como `L` es fuertemente conexo, en `L` hay un camino `v ⇝ u`. Si no usa `e`, el
enunciado es inmediato. Si lo usa, sea `v ⇝ u → v ⇝ u` su descomposición en la
**primera** aparición de `e`; el prefijo `v ⇝ u` no usa `e` y por tanto es un camino
en `L − e`.

**Paso B.** Para todo `w ∈ L`, existe un camino `w ⇝ u` en `L − e`.
En `L` hay un camino `w ⇝ u`. Si usa `e`, el prefijo hasta la primera aparición de
`e` termina en `u` y no usa `e`; de nuevo es un camino en `L − e`.

**Paso C.** Para todo `w ∈ L`, si `u ⇝ w` en `L − e`, entonces `w ∈ [u]`.
Por el paso B aplicado a `w`, se tiene `w ⇝ u` en `L − e`; junto con `u ⇝ w`, ambos
vértices están en la misma SCC de `L − e`.

**Paso D.** `[u]` es sumidero.
Si existiera un arco `a → b` de `L − e` con `a ∈ [u]` y `b ∉ [u]`, de `u ⇝ a` se
seguiría `u ⇝ b`, y el paso C daría `b ∈ [u]`, contradicción. No hay arcos de
`L − e` que salgan de `[u]` hacia otro bloque.

**Paso E.** `[u] ≠ [v]`.
Si fueran iguales, habría un camino `u ⇝ v` en `L − e`, contra la definición de
puente.

**Paso F.** `[v]` es fuente.
Supongamos un arco `a → b` de `L − e` con `b ∈ [v]` y `a ∉ [v]`. De `a → b ⇝ v` se
obtiene `a ⇝ v`. Por el paso A, `v ⇝ u` en `L − e`. Además `u ⇝ a` en `L − e`: el
camino `u ⇝ a` de `L` o bien no usa `e`, o bien es de la forma
`u ⇝ u → v ⇝ a`, y su prefijo no usa `e`. Componiendo, `v ⇝ u ⇝ a`, y entonces
`a ∈ [v]`, contradicción.

**Paso G.** `[v]` alcanza a todo bloque.
Sea `w ∈ L`. En `L` hay un camino `v ⇝ w`. Si no usa `e`, ya es un camino en
`L − e`. Si usa `e`, sea `v ⇝ u → v ⇝ w` la descomposición en la primera aparición
de `e`: el prefijo `v ⇝ u` no usa `e` y el sufijo `v ⇝ w` usa una aparición menos de
`e`. Por inducción sobre el número de apariciones de `e`, existe siempre un camino
`v ⇝ w` en `L − e`.

**Paso H.** Unicidad de la fuente.
Sea `S` otra fuente de `Cond(L − e)`, `S ≠ [v]`, y `w ∈ S`. Por el paso G,
`[v] ⇝ S`. Si el camino tuviera longitud `≥ 1`, `S` recibiría un arco y no sería
fuente. Luego `S = [v]`.

**Paso I.** Unicidad del sumidero.
Sea `T` otro sumidero, `T ≠ [u]`, y `w ∈ T`. Por el paso B, `w ⇝ u` en `L − e`,
luego `T ⇝ [u]`. Si el camino tuviera longitud `≥ 1`, saldría un arco de `T` y no
sería sumidero. Luego `T = [u]`. ∎

### 2.2 Teorema 2 (validez para todo arco)

> **Teorema 2.** El lema vale para todo arco `e ∈ E[L]`, crítico o no. Si `e` no es
> crítico, `L − e` sigue siendo fuertemente conexo y `Cond(L − e)` tiene un solo
> bloque, que es a la vez `[u]` y `[v]`.

**Demostración.** El paso A no usa la criticalidad: `v ⇝ u` en `L − e` se obtiene
igual para todo `e`. Si `e` no es crítico, por definición `u ⇝ v` en `L − e`; junto
con `v ⇝ u`, `L − e` es fuertemente conexo. Su condensación tiene entonces un único
bloque, `L`, que coincide con `[u]` y con `[v]`, y es a la vez fuente y sumidero
únicos. ∎

### 2.3 Corolarios 3 y 4

> **Corolario 3.** `λ(e) = |SCC(L − e)| ≥ 2` para todo puente. En particular
> `λ = 1` no existe para un puente.

**Demostración.** Si `e` es puente, el paso E da `[u] ≠ [v]`; hay al menos dos
bloques. ∎

> **Corolario 4.** Todo bloque de `L − e` está en un camino dirigido de `[v]` a
> `[u]`. El reparto del abanico es siempre un embudo entre la cola y la cabeza del
> puente.

**Demostración.** Por los pasos G y H, `[v]` es la única fuente de `Cond(L − e)` y
alcanza a todo bloque. Por los pasos B e I, `[u]` es el único sumidero y todo bloque
alcanza a `[u]`. En un DAG finito, todo vértice es alcanzable desde alguna fuente y
alcanza algún sumidero; aquí ambos son únicos, de modo que todo bloque está en un
camino `[v] ⇝ [u]`. ∎

### 2.4 Teorema 5 (mínimo `λ = 4` para cortes sin cadena)

> **Teorema 5.** Sea `D = Cond(L − e)`, un DAG de `k` bloques, y `D'` el digrafo `D`
> más el arco `[u] → [v]` (la imagen de `e`). Entonces `D'` es fuertemente conexo,
> porque `L` lo es y todo camino de `L` se proyecta en `D'`. Si `k ≤ 3`, `D` es una
> cadena. Luego
>
> **corte sin cadena ⇒ `λ ≥ 4`**,
>
> y `λ = 4` es alcanzable.

**Demostración.** Por el Lema 1, `D` tiene una sola fuente `[v]`, un solo sumidero
`[u]`, y `D'` se obtiene añadiendo el arco `[u] → [v]`. Se razona por casos sobre
`k`.

- `k = 1`: `D` es un único bloque; el orden topológico es trivialmente único.
- `k = 2`: para que `D'` sea fuertemente conexo, `D` debe contener el arco
  `[v] → [u]`, y añadir `[u] → [v]` cierra el 2-ciclo. `D` es una cadena de dos
  bloques.
- `k = 3`: `D'` fuerte exige un ciclo que pase por los tres bloques, es decir un
  camino de dos arcos en `D` cerrado por el arco añadido. Cualquier otra forma deja
  dos fuentes o dos sumideros, y un solo arco no puede arreglar ambas cosas sin
  fusionar bloques. Por tanto `D` es una cadena de tres bloques.
- `k = 4`: aparece el primer testigo, el **diamante**
  `0 → 1, 0 → 2, 1 → 3, 2 → 3`, cerrado con `3 → 0`. Los bloques intermedios `1` y
  `2` son incomparables; el orden topológico no es único y `D` no es una cadena.

Así, `k ≤ 3` fuerza cadena, y el diamante prueba que la cota `λ ≥ 4` es ajustada. ∎

### 2.5 Relación con la literatura y alcance de la novedad

El Lema 1 es una proposición elemental sobre arcos críticos de un digrafo
fuertemente conexo. Se relaciona con la teoría clásica de **puentes fuertes**
(*strong bridges*) y con la estructura de **dominadores** en digrafos; no se
reclama prioridad ni novedad de la proposición general. El Teorema 5 es una
enumeración elemental de DAGs con `k ≤ 3` y un arco de cierre; tampoco se reclama
novedad teórica para esa enumeración.

El valor diferencial de este corte no está en la originalidad de los enunciados,
sino en cuatro aportaciones reproducibles:

1. una demostración completa y legible que cubre también los arcos no críticos;
2. un **certificado exhaustivo** para todos los digrafos fuertemente conexos con
   `n ≤ 5`, con una implementación independiente del instrumento de medida;
3. la re-verificación del enunciado con el instrumento real sobre los 408 cortes de
   T3;
4. la **reclasificación epistémica** de P3 y P5 como identidades —y no como
   evidencia empírica— junto con un registro de hashes, commits y prerregistros que
   permite auditar cada paso.

---

## 3. Certificación exacta y verificación en el corpus

### 3.1 Lema 1 y Teorema 2: certificado exhaustivo `n ≤ 5`

`certificado_lema.py` (`sha256 1d573cef…fbadcf`) recorre **todos** los digrafos
etiquetados sobre `n` vértices para `n = 2, 3, 4, 5`, se queda con los fuertemente
conexos y comprueba, para **cada arco** —también los no críticos—, que:

- la fuente única de `Cond(L − e)` es `[v]`;
- el sumidero único es `[u]`;
- no hay dos fuentes ni dos sumideros.

La implementación del certificado es propia: calcula la clausura transitiva por
máscaras de bits y lee las SCC de la alcanzabilidad mutua, sin reutilizar Tarjan ni
el código de la medida. La tabla completa es:

| `n` | digrafos | fuertemente conexos | arcos revisados | puentes | fallos |
|---:|---:|---:|---:|---:|---:|
| 2 | 4 | 1 | 2 | 2 | 0 |
| 3 | 64 | 18 | 78 | 48 | 0 |
| 4 | 4,096 | 1,606 | 11,832 | 4,392 | 0 |
| 5 | 1,048,576 | 565,080 | 6,326,360 | 1,351,120 | 0 |
| **total** | **1,052,740** | **566,705** | **6,338,272** | **1,355,562** | **0** |

El veredicto del certificado es `VERDE`. Se revisan 6,338,272 arcos, de los cuales
1,355,562 son puentes (21.39 % del total). La salida está en
`certificado_lema.json` (`sha256 d881530e…10ee`).

**Nota de instrumentación.** La primera versión del certificado calculaba la
clausura transitiva sin cierre reflexivo; un vértice con su única arista de entrada
suprimida quedaba en un bloque unitario sin asignar (`comp = −1`) y el verificador
reportaba fuentes y sumideros múltiples falsos en `n = 2` y `n = 3`. Se corrigió
añadiendo la diagonal (`R[i] |= 1 << i`) y una aserción de que todo vértice queda
asignado. Con el arreglo, los fallos son 0 en `n = 2..5` y los recuentos de puentes
coinciden con una cuenta por fuerza bruta independiente. El episodio se documenta
porque muestra que el verificador también debe verificarse.

### 3.2 Lema 1 con el instrumento real (T3)

Los 408 cortes de T3 medidos con `geometria.scc_ids` y `geometria.condensacion`
—el mismo código que produce `cortes_t3.json`— satisfacen `fuente == [v]` y
`sumidero == [u]` en 408/408 cortes, con `fuentes = 1` y `sumideros = 1` en todos
ellos. La verificación es independiente del certificado exhaustivo y comprueba que
la medida real usa correctamente el enunciado.

### 3.3 Teorema 5: censos independientes

`teorema_diamante.py` (`sha256 46fe940b…ec12`) calcula tres censos con
implementaciones independientes y los contrasta entre sí:

| censo | qué enumera | `λ < 4` sin cadena | primer `λ` sin cadena |
|---|---|---:|---:|
| digrafos `n ≤ 4` | 11,912 cortes `(L, e)` | **0** | 4 (24 testigos) |
| abstracto `k ≤ 5` | DAG + 1 arco de cierre: 2 / 12 / 216 / 10,600 pares | **0** en `k ≤ 3` | 4 (24/216) |
| corpus | 6,775 cortes de T3, wheels_29 y pypi_90 | **0** | 4 |

En el censo abstracto, `k = 2` tiene 2 pares y 0 sin cadena; `k = 3`, 12 pares y 0
sin cadena; `k = 4`, 216 pares y 24 sin cadena; `k = 5`, 10,600 pares y 2,920 sin
cadena. El primer testigo en `k = 4` es el diamante `0→1, 0→2, 1→3, 2→3` cerrado
con `3→0`. El censo del corpus coincide campo a campo con `control_lam4.json` y se
contrasta con el mismo `marco.cortes_de_paquete` que produce los datos sellados.

En el corpus sellado hay 6,775 cortes (T3 408, wheels_29 5,780, PyPI 587), 355 sin
cadena (23 / 300 / 32) y 0 con `λ < 4`. La tasa agregada es 5.24 % y las tasas por
familia son 5.64 % (T3), 5.19 % (wheels_29) y 5.45 % (pypi_90); el test exacto de
homogeneidad T3 contra Python da `P(≥) = 0.388`, indistinguible. En T3 el mínimo de
los cortes sin cadena es `λ = 5`; `λ = 4` existe en T3 en 8 cortes, pero todos con
cadena.

**Alcance del teorema.** El Teorema 5 fija el **mínimo** `λ ≥ 4`, no la frecuencia
de `λ = 4`. No afirma que `λ = 4` sea común, ni que aparezca en toda familia, ni que
la tasa de cortes sin cadena sea una constante universal.

---

## 4. Identidades estructurales, teoremas y leyes empíricas

La distinción epistémica es parte del resultado del corte. La tabla siguiente fija
qué es cada afirmación y qué no debe leerse en ella.

| afirmación | estado epistémico | alcance y evidencia | lo que NO se afirma |
|---|---|---|---|
| Lema 1, Teorema 2, Corolarios 3–4 | **teorema demostrado** | todo digrafo finito; certificado exhaustivo `n ≤ 5` y 408/408 en T3 | no es una regularidad sobre software |
| Teorema 5 (`sin cadena ⇒ λ ≥ 4`) | **teorema demostrado** | todo corte de un digrafo finito; censos `n ≤ 4`, `k ≤ 5` y corpus | no fija la frecuencia de `λ = 4` ni la tasa sin cadena |
| Equivarianza de T2 | **teorema + verificación exacta** | `G'` con un satélite mutuo por vértice; 149 paquetes, 21,672 nodos, 11,796 SCC, 0 fallos | no afirma que T2 sea un doblado "correcto" de la figura |
| P3 (fuente y sumidero únicos, 100 %) | **identidad estructural** (Lema 1) | consecuencia de la definición de puente | no es evidencia empírica a favor de `H_ABANICO` |
| P5 (doblar `L` conserva `λ`/`cadena`/`lado` y fuerza relevo) | **identidad con guarda** | identidad en la guarda `M > 0 ∧ en_L`; el "relevo" es la compuerta `\|C\| ≥ 2` | no es una ley sobre fragilidad del software |
| `H_SIGNATURE_M`: `leaves = tr(M) + Σ_{i≠j} M_ij = chains + pure2` | **identidad de conteo** | 29/29 paquetes de wheels_29, 0 discrepancias | no es una ley empírica |
| `λ = 2, dc = 1 ⇒ cadena = True`, `terminal = True`, `C2 = 0` bajo `Abs(2)` | **identidad automática** | 309/5,065/459 cortes por familia y 1,578 del top-5 | no es hallazgo empírico |
| firma `(>1, >1)` ausente en `λ = 2` | **identidad automática** | retirar una sola arista no puede aislar un nodo con `in > 1` y `out > 1`; 0 en todas las familias | no es una restricción empírica nueva |
| anatomía mecánica de `lado` en `λ = 2` | **identidad estructural verificada exactamente** | censo 149 y 9,536 réplicas nulas: pares `(1,1)` balanceados, `(1,>1)` sólo `forward`, `(>1,1)` sólo `return`, resto en `dc ≥ 2`; 0 violaciones | no se enuncia como teorema general para todo digrafo |
| `λ = 4 ⇒ dc ≥ 3` | **cota verificada exactamente en el censo y el nulo** | 123 cortes reales y 13,448 cortes nulos `λ = 4`, `dc_min = 3`, 0 violaciones | no se enuncia como teorema general |
| **P1**: `λ = 2` en 80–90 % con cola pesada | **ley empírica en el corte M1; `FALSADA` en la variante solo-valor M1.15 y en la validación fuera de muestra M2 OOS** | T3 sellado 330/408 = 80.9 %, censo 5,891/6,775, residuo sobre el nulo de grados; variante M1.15 146/194 = 75.25 %, fuera de 80–90 % (cola pesada sí, `λ_max = 27`); M2 OOS `G_all` 141/182 = 77.47 % (`λ_max = 14`, sin cola > 20) y `G_valor` 85/133 = 63.90 % (`λ_max = 18`) | no es teorema ni se extrapola fuera de muestra; no es robusta a la extracción solo-valor ni a la validación externa M2 OOS |
| **P2**: cortes sin cadena 4–7 %, siempre `λ ≥ 4` | **ley empírica sólo en la tasa en el corte M1; `FALSADA` en la variante solo-valor M1.15 y en la validación fuera de muestra M2 OOS** | T3 sellado 23/408 = 5.64 %, tasa 5.19–5.64 %; variante M1.15 17/194 = 8.76 %, fuera de 4–7 %; M2 OOS `G_all` 15/182 = 8.24 % y `G_valor` 17/133 = 12.78 %, ambos fuera de 4–7 %; `λ ≥ 4` se mantiene (mínimo 4, Teorema 5) | no se puede "fallar" en `λ ≥ 4`; no es ley de frecuencia de `λ = 4`; no es robusta a la extracción solo-valor ni a la validación externa M2 OOS |
| P4 (exilios ≤ 2 %, sólo con SCC externa) | consecuencia del marco, no ley | convención sellada | no se prueba aquí como ley empírica |
| P6 (total por paquete dentro de 2σ) | **sin potencia** en T3 | no concluyente | no se eleva a ley |
| M1.4–M1.13 (nulos, selección, polaridad, censo) | **contrastes empíricos prerregistrados y resultados de muestra** | ver `REGISTRO_MATEMATICO.md`; tamaños y p-valores exactos | **no** se promueven a ley empírica |
| M1.15 (re-extracción T3 solo-valor) | **corte metodológico prerregistrado; resultado negativo de robustez** | 10,039 → 7,983 aristas; 408 → 194 cortes; P1 y P2 `FALSADA`; vista viva secundaria (17 paquetes) idéntica; global `T3_CAMBIA_CON_LEY_FALSADA` | no se promueve a ley empírica; no se reinterpreta; no abre variante; se detiene |
| M2 OOS (validación fuera de muestra) | **contraste externo prerregistrado; resultado negativo** | 9 paquetes retenidos de `estados65`: `G_all` 725 nodos / 2,229 aristas / 182 cortes, `G_valor` 2,009 aristas / 133 cortes; P1 y P2 `FALSADA` en ambos; guarda 315/315; global `NINGUNA_SOBREVIVE` | no se promueve a ley empírica; no cambia T3/M1.15; no se reinterpreta; no abre variante; se detiene |
| M3 theta (reducción transitiva y exceso `μ`) | **teoremas/identidades + contraste prerregistrado; resultado empírico negativo** | `H = Hasse(Cond(L − e))`, `μ = |E(H)| − (λ − 1)`; Proposiciones 1–5 verificadas 6,775/6,775; 96 theta en 355 no-cadena (`96/355 = 27.04 %`); T3 8/23, wheels_29 79/300, pypi_90 9/32; `λ ≥ 5` 49/308 = 15.90 %; tres hipótesis `NO_DOMINA_*` | `μ = 0 ⇔ cadena` y `μ = 1 ⇔ theta` son teoremas; no se promueve ley empírica; no reabre M1.15/M2; no se ajusta definición ni se abre variante; se detiene |
| M4 ancho (ancho del poset de alcanzabilidad) | **teoremas/identidades + contraste prerregistrado; resultado empírico negativo** | `w(P)` del poset de alcanzabilidad de `Cond(L − e)` por Dilworth; Proposiciones 1–5 verificadas 6,775/6,775 con 355 certificados; 96 ancho 2 en 355 no-cadena (`96/355 = 27.04 %`), `w_max = 1,134`; T3 8/23, wheels_29 79/300, pypi_90 9/32; `μ ≥ 2`: 0/259; tres hipótesis `NO_DOMINA_ANCHO2` / `NO_DOMINA_EN_NINGUNA` / `NO_DOMINA_ANCHO2` | `w = 1 ⇔ cadena`, `theta ⇒ w = 2`, `2 ≤ w ≤ λ − 2`, `λ = 4` no-cadena `⇒ w = 2` y `w = 2 ⇏ μ = 1` (dos testigos) son teoremas/identidades; `w = 2 ⇔ theta` en el corpus (96/96) es observación descriptiva, no ley; no se promueve ley empírica; no reabre M1.15/M2/M3; no se ajusta definición ni se abre variante; se detiene |
| M5 cota (cota por exceso de bifurcación y clase `E_M5`) | **teorema/identidad + refutación prerregistrada** | `w(P(H)) ≤ μ(H) + 1`, `δ = μ + 1 − w`; Proposición 1 demostrada para todo DAG finito simple con fuente y sumidero únicos; Proposición 2 `P ∈ E_M5 ⇒ δ = 0`; Proposición 3 refuta C5-E con el testigo `T3:nest:packages/common:index.ts→pipes/index.ts` (`λ = 17`, `μ = 9`, `w = 10`, `δ = 0`, `P ∉ E_M5`); corpus 6,775/6,775 con 0 violaciones; `n ≤ 5`: 10,831 DAGs válidos sin violaciones C5, 10,831/10,831 en `E_M5`; `C5_E_CORPUS = REFUTADA` (1 falso negativo) | la cota C5 es teorema; C5-E queda refutada en el corpus; la confirmación en `n ≤ 5` es observación finita, no equivalencia general; `E_M5` no se modifica tras ver los datos; no se promueve ley empírica; no reabre M1.15/M2/M3/M4; no se ajusta definición ni se abre variante; se detiene |
| M6 holgura (descomposición `δ = δ_arb + κ` y criterio exacto C6.3) | **teoremas demostrados + certificados exactos** | `L* = n − ν_T`, `δ_arb = μ + 1 − L*`, `κ = ν_C − ν_T`, `δ = δ_arb + κ` (T6.1); `δ_arb = 0 ⇔ a_FM = 0` (T6.2); `δ = 0 ⇔ a_FM = 0 ∧ ν_T = ν_C` (C6.3); Proposiciones 1–3 demostradas para todo DAG finito simple con fuente y sumidero únicos y reducción transitiva; corpus 6,775/6,775 identidades con 6,775 arborescencias certificadas, 26 cortes con `F→M` y 6,749 sin `F→M`, 6,747 igualdades/criterio y 6,775 aciertos; `n ≤ 5`: 10,831/10,831 sin discrepancias; autotests 11/11 | T6.1, T6.2 y C6.3 son teoremas; los certificados en corpus y `n ≤ 5` son adicionales; C6.3 no da caracterización estructural de `ν_T = ν_C` ni fórmula para `δ`, `δ_arb` o `κ`; no modifica `E_M5` ni reabre C5-E; no se promueve ley empírica; no reabre M1.15/M2/M3/M4/M5; no se ajusta definición ni se abre variante; se detiene |
| M7 cadenas (cubrimiento por caminos de Hasse, descomposición de `κ` por caminos alternantes y criterio estructural C7.1) | **teoremas demostrados + certificados exactos** | `p(H) = n − ν_T(H)` (cubrimiento mínimo por caminos saturados de `P(H)`), `ν_T = ν_C ⇔ p = w`, `p − w = κ`, `p = L*` (T7.1); `|A_+| − |A_-| = κ`, `|A_+| ≥ κ`, cada camino de `A_+` con salto y `κ > 0 ⇔ |A_+| > 0`, de hecho `A_- = ∅` (T7.2); `δ = 0 ⇔ a_FM = 0 ∧ p = w` (C7.1); Proposiciones 1–3 demostradas para todo DAG finito simple con fuente y sumidero únicos y reducción transitiva; corpus 6,775/6,775 identidades con 6,775 cubrimientos certificados, 6,769 saturados, 6 no saturados con `κ > 0`, 178 caminos `A_+` y 0 `A_-`, 6,747 igualdades/criterio y 6,775 aciertos; `n ≤ 5`: 10,831/10,831 sin discrepancias (todos `κ = 0`); autotests 11/11 | T7.1, T7.2 y C7.1 son teoremas; los certificados en corpus y `n ≤ 5` son adicionales; la anatomía de los 6 cortes `κ > 0` es descriptiva (no ley); T7.1 y T7.2 no caracterizan qué topologías de software producen `κ > 0` ni dan fórmula para `δ`, `δ_arb` o `κ`; C7.1 no modifica `E_M5` ni reabre C5-E; no se promueve ley empírica; no reabre M1.15/M2/M3/M4/M5/M6; no se ajusta definición ni se abre variante; se detiene |

### 4.1 Por qué P3 y P5 dejan de contar como evidencia

P3 pedía `fuentes = sumideros = 1` y fuente/sumidero únicos en cada corte. El Lema
1 muestra que esos campos son constantes en todo corte válido: medirlos no aporta
evidencia sobre el software, sólo comprueba que el instrumento no está roto.

P5 era la equivarianza de T1: doblar `L` transforma cada bloque `C` de `L − e` en
`C ∪ sat(C)`, de tamaño exactamente `2|C|` y con el mismo nombre mínimo, de modo que
`Cond(L' − e) ≅ Cond(L − e)`. Dentro de la guarda `M > 0 ∧ en_L`, esto conserva
`λ`, `cadena` y `lado`, y dobla `M` y `dc`. El "relevo 100 %" no es una propiedad de
fragilidad: bajo `|C| ≥ 1`, `relay` ya es 408/408 en T3 antes de doblar, porque todo
puente deja al menos un bloque perdido. Bajo `|C| ≥ 2`, lo que ocurre es que el
doblado promueve todo bloque unitario a tamaño par `≥ 2` y lo hace entrar en `C2`.
La cifra publicada 14/408 en T3 es exactamente la fila de la compuerta `|C| ≥ 2`.

### 4.2 El experimento de umbral

`umbral.py` parametriza la compuerta en las cuatro decisiones de la medida sellada
(`Abs(k)` y `Rel(τ)`), calibra contra los 6,775 cortes sellados con 0 discrepancias
bajo `Abs(2)` y mide T2 y T1 en las distintas compuertas:

- bajo las 12 compuertas homogéneas (`|C| ≥ 1` y las 11 relativas `|C| ≥ ⌈τ|L|⌉`,
  `τ` de `1/100` a `1/2`), T2 no rompe ninguna de las 6,775 filas y dobla
  exactamente los cuatro escalares;
- bajo `|C| ≥ 2`, T2 rompe 6,700/6,775 filas (98.89 %; T3 394/408 = 96.56 %
  truncado, 96.6 % a una decimal), y bajo `|C| ≥ 3, 4, 5` rompe 74, 105 y 56
  filas, respectivamente: no es monótono en su propio parámetro;
- la tasa base de `relay` vale 6,775/6,775 bajo `|C| ≥ 1` y 42/6,775 bajo
  `|C| ≥ ½|L|`, sin doblar nada.

Conclusión: la "destrucción del 96.6 % de relevo por T2" es un artefacto de la
compuerta absoluta `|C| ≥ 2`, no una medida de fragilidad. T2 y `relay` quedan fuera
de todo índice. El contrato del CLI está en `CONTRATO_CLI.md` y se implementa en
`cli_fragilidad.py` (`cli_fragilidad.json`): P1 y P2 con su denominador y la
guarda *fail-closed* del lema siempre activa sobre los 6,775 cortes sellados
(0 fallos; T3 408/408); no emite T2 ni `relay`.

---

## 5. Evidencia empírica: qué sostiene y qué no

El universo sellado tiene 149 paquetes (T3 30, wheels_29 29, pypi_90 90), de los
cuales 110 son activos (30 / 27 / 53) y 39 inactivos (2 / 37). Los 149 paquetes
producen 6,775 cortes reales: T3 408, wheels_29 5,780 y pypi_90 587.

Los controles de M1.2–M1.13 se resumen en el registro. Para la lectura matemática
importan cinco cautelas:

1. **Nulo de grados y `R = 64`.** El nulo Maslov–Sneppen de grados preservados usa
   `R = 64` réplicas por paquete y una semilla entera determinista; el suelo de los
   p-valores Monte Carlo es `1/65`. Un `p = 1/65` significa "ninguna réplica alcanzó
   el valor real", no un p-valor paramétrico.
2. **Multiplicidad.** Las addendas reportan varios contrastes secundarios —14 en
   M1.13, además de los de M1.7–M1.12— sin corrección de multiplicidad. Son
   exploratorios y no se usan para declarar leyes.
3. **Concentración en wheels_29.** Las señales de polaridad de `lado`, exceso de
   grado y mezcla se concentran en wheels_29, y dentro de ella en los paquetes
   grandes `anthropic` y `openai`; el censo completo de 149 paquetes da un primario
   `COMPATIBLE_CON_GRADOS` (`p_lam2 = −479/5891 = −0.081310`, rango
   `[−0.083104, −0.066472]`, `p_le = 3/65`).
4. **Validación externa acotada (M2 OOS).** Los contrastes M1.4–M1.15 usan el
   corpus sellado, pero M2 OOS prueba P1 y P2 fuera de muestra en 9 paquetes
   retenidos de `estados65` que no están en T3/wheels_29/pypi_90. Ambos grafos
   (`G_all` y `G_valor`) dan P1 y P2 `FALSADA` y global `NINGUNA_SOBREVIVE`; la
   validación es acotada a esos 9 paquetes y a su extracción congelada, no a una
   predicción prospectiva general.
5. **Lectura de M1.13.** La anatomía mecánica de `lado` en `λ = 2` y la cota
   `λ = 4 ⇒ dc ≥ 3` son identidades/cotas verificadas exactamente en los 149
   paquetes reales y en las 9,536 réplicas nulas; no son leyes empíricas ni
   teoremas generales.
6. **M1.15 y robustez de extracción.** La re-extracción solo-valor de T3 (mismos
   30 paquetes y 4,486 nodos; 10,039 → 7,983 aristas; 408 → 194 cortes) falsa P1
   (`λ = 2`: 146/194 = 75.25 %, fuera de 80–90 %) y P2 (sin cadena 17/194 = 8.76 %,
   fuera de 4–7 %; `λ ≥ 4` se cumple) en la vista fija 30, con veredicto global
   `T3_CAMBIA_CON_LEY_FALSADA`; la vista viva secundaria (17 paquetes, 194 cortes)
   coincide. Es un resultado negativo de robustez: no se reinterpreta, no se
   ajustan umbrales, definiciones ni variantes, no se declara ley nueva y el corte
   se detiene según la regla de parada. El grafo sellado de T3 no se modifica.
7. **M2 OOS y validación externa.** El prerregistro `PREREGISTRO_M2_OOS.md`
   (commit `e99e817`) fija antes de medir los 9 paquetes retenidos
   (`urllib3`, `click`, `flask`, `werkzeug`, `requests`, `poetry`, `pydantic`,
   `rich`, `textual`), el filtro de nodos `pkg`/`pkg.*` y aristas intra-paquete,
   `G_all` (`import`+`deferred`+`type`) primario y `G_valor` (`import`+
   `deferred`) secundario, `Abs(2)` y los umbrales sellados. Validaciones 0
   fallos: integridad, muestra (65 estados, 11 `cohorte:*`, 9 presentes y fuera
   del corpus sellado), grafo bien formado, guarda del lema 182/182 en `G_all`
   y 133/133 en `G_valor`, P2 estructural (`todos_lam_ge4 = true` en ambos) y
   determinismo (`cmp` RC 0). Resultado primario `G_all`: 725 nodos, 2,229
   aristas, `L_total = 273`, 182 cortes; P1 `FALSADA` (141/182 = 77.47 %,
   `λ_max = 14`), P2 `FALSADA` (15/182 = 8.24 %, mínimo 4); global
   `NINGUNA_SOBREVIVE`. Secundario `G_valor`: 2,009 aristas, 133 cortes; P1
   `FALSADA` (85/133 = 63.90 %, `λ_max = 18`), P2 `FALSADA` (17/133 = 12.78 %,
   mínimo 4); global `NINGUNA_SOBREVIVE`. Límite de comparabilidad: los grafos
   de `estados65` incluyen docs/tests/ejemplos y el filtro a nodos/aristas del
   paquete no reproduce byte a byte la extracción sellada de T3; M2 no reabre
   M1.15 ni declara ley nueva, y se detiene según la regla de parada.

La conclusión epistémica del corte M1 **sobre el grafo T3 sellado** es: **un
teorema** (Lema 1 y su extensión, más el Teorema 5), **dos leyes empíricas** (P1 y,
sólo en su tasa, P2) y **un artefacto metodológico localizado** (la compuerta
`|C| ≥ 2` que confundía T2 con fragilidad). M1.15 muestra que P1 y P2 no son
robustas a la re-extracción solo-valor de T3: ambas quedan `FALSADA` en esa
variante y ninguna ley nueva las sustituye. M2 OOS extiende el resultado negativo
fuera de muestra: en 9 paquetes retenidos de `estados65` ambas leyes también quedan
`FALSADA` en `G_all` y en `G_valor` (`NINGUNA_SOBREVIVE`). M3 theta añade
teoremas/identidades sobre la reducción transitiva `H` de `Cond(L − e)` y el
exceso `μ = |E(H)| − (λ − 1)` (Proposiciones 1–5, verificadas 6,775/6,775) y
falsación de sus tres hipótesis empíricas (96 theta en 355 no-cadena, 27.04 %);
tampoco declara ley nueva ni reabre M1.15/M2. M4 ancho añade teoremas/identidades
sobre el ancho `w(P)` del poset de alcanzabilidad de la condensación
(Proposiciones 1–5, verificadas 6,775/6,775 con 355 certificados de cadenas y
anticadena) y la falsación de sus tres hipótesis empíricas (96 ancho 2 en 355
no-cadena, 27.04 %; `0/259` con `μ ≥ 2`); la coincidencia `w = 2 ⇔ theta` en el
corpus (96/96) es descriptiva y los testigos de `w = 2` con `μ ≥ 2` de la
Proposición 5 no aparecen en la muestra. M5 cota demuestra la cota general
`w(P(H)) ≤ μ(H) + 1` (Proposición 1) y la dirección `P ∈ E_M5 ⇒ δ = 0`
(Proposición 2), y refuta C5-E con un testigo de T3 (Proposición 3); en la
enumeración `n ≤ 5` no hay violaciones de C5 ni discrepancias de C5-E, pero esa
confirmación es una observación finita, no una equivalencia general. M6 holgura
demuestra la descomposición exacta `δ = δ_arb + κ` (T6.1), la caracterización
`δ_arb = 0 ⇔ a_FM = 0` (T6.2) y el criterio exacto de igualdad
`δ = 0 ⇔ a_FM = 0 ∧ ν_T = ν_C` (C6.3), verificados exactamente en los 6,775
cortes y en los 10,831 DAGs válidos con `1 ≤ n ≤ 5`; C6.3 no modifica `E_M5`
ni reabre C5-E. M7 cadenas demuestra la caracterización `p(H) = n − ν_T(H)`
con `ν_T = ν_C ⇔ p = w` y `p − w = κ` (T7.1), la descomposición de `κ` por
caminos alternantes (T7.2) y el criterio estructural `δ = 0 ⇔ a_FM = 0 ∧ p = w`
(C7.1), verificados exactamente en los 6,775 cortes y en los 10,831 DAGs
válidos con `1 ≤ n ≤ 5`; la anatomía de los 6 cortes `κ > 0` es descriptiva y
C7.1 no modifica `E_M5` ni reabre C5-E. Tampoco declara ley nueva ni reabre
M1.15/M2/M3/M4/M5/M6. Las identidades adicionales y los contrastes de
M1.4–M1.15, M2 OOS, M3 theta, M4 ancho, M5 cota, M6 holgura y M7 cadenas
precisan el alcance de esa conclusión, pero no crean leyes nuevas.

---

## 6. Lo que no se demuestra y queda diferido

- No se demuestra P1 ni la tasa de P2: son leyes empíricas, no teoremas. El Teorema
  5 sólo prueba la mitad `λ ≥ 4` de P2.
- No se da una fórmula general para la frecuencia de `λ = 4`, ni se generaliza la
  cota `λ = 4 ⇒ dc ≥ 3` más allá del censo y el nulo verificados.
- No se formaliza la demostración en un asistente de pruebas. La prueba es
  matemática, y el certificado es una verificación exhaustiva por código para
  `n ≤ 5`, no una formalización en Coq/Lean.
- No se corrige el extractor sellado `import type` ni se reescribe T3: M1.15
  re-extrae T3 solo-valor en artefactos nuevos (`extraer_t3_valor.py`,
  `grafos_t3_valor.json`, `hipotesis_m1_15.py`, `hipotesis_m1_15.json`) sin tocar
  `~/investigacion-relevo-t3` ni `grafos_t3.json`. Su resultado —P1 y P2
  `FALSADA` en la vista fija 30, global `T3_CAMBIA_CON_LEY_FALSADA`— se documenta
  tal cual y, conforme a la regla de parada, no se ajustan umbrales, definiciones,
  clasificación ni se abre una segunda variante.
- El CLI de fragilidad no se amplía a `import type` ni emite T2/`relay`: se
  implementa en `cli_fragilidad.py` tal cual lo fija `CONTRATO_CLI.md` (P1 y P2
  con denominador, guarda *fail-closed* siempre activa, `λ ≥ 4` como teorema y
  mínimo observado). Reproduce los 6,775 cortes sellados con 0 fallos de guarda
  y no cambia el extractor ni los grafos.
- M2 OOS no se extiende a más paquetes ni a otra extracción: prueba sólo los 9
  paquetes retenidos prerregistrados de `estados65` con nodos y aristas
  intra-paquete, y sus grafos no son comparables byte a byte con la extracción
  sellada de T3 (incluyen docs/tests/ejemplos). No reabre M1.15, no cambia el
  estado de P1/P2 en T3 y no abre variantes.
- M3 theta no se extiende a otra definición de `H` ni a un corpus nuevo: usa
  la reducción transitiva única de `Cond(L − e)`, el exceso `μ` y el umbral
  `1/2` fijados en `PREREGISTRO_M3_THETA.md` antes de medir. No da una fórmula
  general para la distribución de `μ` ni caracteriza qué topologías de software
  producen multi-bifurcación; las Proposiciones 1–5 son teoremas/identidades y
  las tres hipótesis empíricas quedan falsadas sin abrir variante ni reabrir
  M1.15/M2 OOS.
- M4 ancho no se extiende a otra definición de ancho ni a un corpus nuevo: usa
  el ancho `w(P)` del poset de alcanzabilidad de `Cond(L − e)` y el umbral `1/2`
  fijados en `PREREGISTRO_M4_ANCHO.md` antes de medir. No da una fórmula general
  para la distribución de `w` ni caracteriza qué topologías de software producen
  posets de ancho grande; las Proposiciones 1–5 son teoremas/identidades y las
  tres hipótesis empíricas quedan falsadas sin abrir variante ni reabrir
  M1.15/M2 OOS/M3 theta. La coincidencia `w = 2 ⇔ theta` en el corpus (96/96) es
  una observación descriptiva, no una ley: la Proposición 5 exhibe DAG con
  `μ ≥ 2` y `w = 2` fuera de la muestra.
- M5 cota no se extiende a una clase `E_M5` distinta ni a un corpus nuevo: usa la
  cota `w(P(H)) ≤ μ(H) + 1`, la holgura `δ = μ + 1 − w` y la clase recursiva
  `E_M5` fijadas en `PREREGISTRO_M5_COTA.md` antes de medir. La Proposición 1
  demuestra la cota para todo DAG finito simple con fuente y sumidero únicos y la
  Proposición 2 demuestra `P ∈ E_M5 ⇒ δ = 0`; C5-E queda refutada en el corpus
  por el testigo de T3 y la confirmación en `n ≤ 5` (10,831 DAGs válidos) es una
  observación finita, no una equivalencia general. No se modifica `E_M5` tras ver
  los datos, no se abre variante ad hoc y no se reabre M1.15/M2/M3/M4.
- M6 holgura no se extiende a una clase distinta ni a un corpus nuevo: usa la
  descomposición `δ = δ_arb + κ` con `L* = n − ν_T`, la caracterización
  `δ_arb = 0 ⇔ a_FM = 0` y el criterio exacto C6.3 fijados en
  `PREREGISTRO_M6_HOLGURA.md` antes de medir. T6.1, T6.2 y C6.3 son teoremas
  para todo DAG finito simple con fuente y sumidero únicos y reducción
  transitiva; C6.3 no caracteriza estructuralmente la condición `ν_T = ν_C`, no
  da una fórmula para la distribución de `δ`, `δ_arb` o `κ` y no sustituye
  `E_M5` ni reabre C5-E. No se abre variante ad hoc y no se reabre
  M1.15/M2/M3/M4/M5.
- M7 cadenas no se extiende a una clase distinta ni a un corpus nuevo: usa los
  caminos de Hasse, el cubrimiento `p(H)`, los emparejamientos `M_T`/`M_C`, la
  descomposición de `X = M_T △ M_C` y las afirmaciones T7.1/T7.2/C7.1 fijadas en
  `PREREGISTRO_M7_CADENAS.md` antes de medir. T7.1, T7.2 y C7.1 son teoremas
  para todo DAG finito simple con fuente y sumidero únicos y reducción
  transitiva; la anatomía de los 6 cortes `κ > 0` es descriptiva (no una ley
  empírica) y la ausencia de caminos reversos `A_- = ∅` es consecuencia de T7.2.
  T7.1 y T7.2 no caracterizan qué topologías de software producen `κ > 0`, no
  dan una fórmula para la distribución de `δ`, `δ_arb` o `κ` y no cuantifican
  la frecuencia de saltos; C7.1 no modifica `E_M5` ni reabre C5-E. No se abre
  variante ad hoc y no se reabre M1.15/M2/M3/M4/M5/M6.
- No se modifica ningún perímetro sellado (`43c2378`, `bf1f580`, `c3e0b65`,
  `salida-4/5/6`, `platino-labs`) ni se mueve el tag `corte-m1-v1` (`9523ed7`).
- Publicación y depósito realizados el 2026-12-29: repositorio
  https://github.com/alexisromtz-lab/investigacion-relevo-marco y DOI de versión
  `10.5281/zenodo.25775024` (concepto `10.5281/zenodo.25775023`); el tag
  `corte-m1-v1` permanece en `9523ed7`.

---

## 7. Reproducción y trazabilidad

Todos los comandos se ejecutan con aritmética exacta (`int` y `Fraction`), sin red y
sin `float`, y con `PYTHONDONTWRITEBYTECODE=1 python3.14 -B`.

```sh
cd ~/investigacion-relevo-marco
PYTHONDONTWRITEBYTECODE=1 python3.14 -B certificado_lema.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B teorema_diamante.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B umbral.py --calibrar
PYTHONDONTWRITEBYTECODE=1 python3.14 -B umbral.py --medir
PYTHONDONTWRITEBYTECODE=1 python3.14 -B informe_umbral.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B extraer_t3_valor.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m1_15.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m2_oos.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m3_theta.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m4_ancho.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m5_cota.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m6_holgura.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B cli_fragilidad.py --self-test
PYTHONDONTWRITEBYTECODE=1 python3.14 -B cli_fragilidad.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B sellar.py --check
```

`certificado_lema.py` es el único paso caro: recorre los `2^20` digrafos de 5
vértices y revisa cada arco de cada fuertemente conexo. `--n 4` sirve para revisar
el método en unos 0.2 s. Los JSON de los certificados y de los contrastes llevan
`sellar.py` para verificar la integridad del conjunto, y cada certificado incluye el
`sha256` de su propio script. El índice completo de hashes, commits, scripts,
prerregistros y salidas está en `REGISTRO_MATEMATICO.md`.
