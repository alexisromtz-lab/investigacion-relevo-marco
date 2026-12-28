# El umbral relativo: ¿T2 mide fragilidad o mide la compuerta?

Corte **M1**. Este documento convierte una frase del corte T3 en un experimento.

La frase, tal como se publicó: **T2 destruye el 96.6 % de los bits de relevo**
(394 de 408 cortes en T3; 5,742/5,780 en wheels; 564/587 en PyPI). T2 es "doblar todo
el grafo": añadir a `G` un satélite mutuo `v ↔ v~tw` por cada vértice. La lectura
natural era "la medida de relevo es frágil: un cambio cosmético la tira". Pero el
corte T3 también dejó la sospecha contraria: la compuerta que decide qué bloque
sobrevive es `|C| ≥ 2`, y doblar cada bloque lo lleva de `t` a `2t`, con lo que
bloques unitarios **entran** en el concurso. Si la destrucción es sólo eso, T2 no mide
nada del software: mide el umbral.

Aquí se separan las dos explicaciones con una familia de compuertas.

## 1. Qué se parametriza

`marco.desglose(g, aL, nodos, u, v, gate)` es la medida sellada de T3 con **una**
sustitución: las cuatro apariciones de `tam >= 2` pasan a `gate(tam, |L|)`. Las cuatro
son

1. qué bloques de `L − e` compiten por ser el superviviente `M`,
2. qué SCC externas compiten por `M` (el `max_out` del marco),
3. qué bloques perdidos cuentan para `C2` (y por tanto para `relay`),
4. qué bloques perdidos se listan como "gordos".

Compuertas:

| familia | definición | homogénea de grado 0 |
|---|---|---|
| `Abs(k)` | `tam ≥ k` | sólo `k = 1` |
| `Rel(τ)` | `tam ≥ ⌈τ·\|L\|⌉` | sí, para todo `τ` |

`⌈·⌉` se calcula con enteros (`-((-num) // den)`), nunca con `float`. `Abs(2)` es la
compuerta sellada y sirve de calibración.

Un detalle que no es cosmético: `geometria.armar` ya trae la compuerta **cocida** en
su elección del competidor externo (`max_out` filtra `tam ≥ 2` antes de comparar), de
modo que `marco.py` no puede reutilizar ese campo y recalcula el competidor externo
eligiendo el mayor bloque externo **que pase la compuerta**, con el mismo desempate
por nombre mínimo. Con `Abs(2)` el resultado coincide con `max_out` —por eso la
calibración es posible—, pero con `Abs(1)` o `Rel(τ)` las SCC externas unitarias
entran al concurso, que es exactamente lo que la compuerta absoluta excluía.

## 2. Predicción registrada antes de medir

**Teorema (equivarianza de T2).** Sea `G'` el grafo con un satélite mutuo por vértice.
Para cualquier subgrafo inducido `H` de `G` y su imagen `H'` en `G'`:

- cada SCC `C` de `H` se convierte en `C ∪ sat(C)`, que es una SCC de `H'`;
- `|C ∪ sat(C)| = 2|C|`;
- el nombre mínimo se conserva (`sat(x) = x~tw` es lexicográficamente mayor que `x`);
- `Cond(H') ≅ Cond(H)`, con las mismas aristas entre bloques.

*Demostración.* `v ↔ v~tw` es un ciclo de longitud 2, luego satélite y original están
siempre en la misma SCC. Todo arco `a → b` de `H` tiene copias `a → b`,
`a → sat(b)`, `sat(a) → b`, `sat(a) → sat(b)` en `H'`, y todo arco de `H'` entre
originales o satélites proyecta a un arco de `H`; la proyección `x ↦ x` (y
`x~tw ↦ x`) es un morfismo biyectivo sobre bloques y reflectante sobre arcos, luego
induce isomorfismo de condensaciones. ∎

De ahí, **antes de mirar ningún número**:

- **Predicción H (homogénea).** Bajo `Abs(1)` o cualquier `Rel(τ)`, T2 **no puede
  tocar los siete invariantes** —`λ`, `cadena`, `fuentes`, `sumideros`, `relay`,
  `regimen` y `lado` son invariantes del isomorfismo de condensación— y **debe doblar
  exactamente** `M`, `dc`, `C2` y `max_perdido` (`⌈τ·2|L|⌉ = 2·⌈τ|L|⌉`, así que la
  compuerta relativa elige la misma familia de bloques en `G` y en `G'`). Cero filas
  rotas y cero doblados rotos, en los 6,775 cortes.
- **Predicción A (absoluta, `k ≥ 2`).** Bajo `Abs(k)`, T2 sólo puede romper una fila
  si algún bloque con `tam < k ≤ 2·tam` —interno de `L − e` o SCC externa— es
  **promovido** por el doblado. Sin promoción, cero filas rotas y doblado exacto. La
  implicación `sin promoción ⇒ sin cambio` es obligatoria; un solo contraejemplo falsa
  la atribución y habría que buscar otra causa.

Si H falla, la destrucción de T2 es del software y hay que investigarla. Si H se
cumple y la destrucción se explica entera por promociones, entonces el 96.6 % es un
**artefacto de la compuerta absoluta** y T2 no debe entrar en ningún índice de
fragilidad.

## 3. Calibración de la medida parametrizada

`umbral.py --calibrar` exige que `desglose(..., Abs(2))` reproduzca los sellados
**campo a campo**:

| familia | cortes | campos contrastados | discrepancias |
|---|---:|---|---:|
| T3 (`bf1f580`) | 408 | `lam, cadena, fuentes, sumideros, M, dc, C2, max_perdido, relay, terminal, lado, exilio, regimen, n_gordos, gordos` | **0** |
| wheels\_29 (`c3e0b65`) | 5,780 | `M, dc, C2_size, lado, terminal` | **0** |
| pypi\_90 (`c3e0b65`) | 587 | idem | **0** |

También se exige que **no sobre ni falte ningún puente**: los 6,775 puentes
reproducidos son exactamente los sellados. Sin esta calibración, cualquier diferencia
posterior entre compuertas podría ser un error de reimplementación.

## 4. La estructura: T2 duplica bloques sin mover la condensación

paquetes `149` · nodos `21,672` · SCC `11,796` · fallos `NINGUNO` · veredicto **VERDE**

`certificado_equivarianza()` no usa el teorema: particiona `G` y `G'` por separado,
comprueba que cada satélite cae en el bloque de su original, que cada bloque tiene
imagen única, que el tamaño es exactamente el doble, que el número de bloques
coincide y que el conjunto de aristas entre bloques es el mismo tras la biyección.

## 5. T2 bajo cada compuerta (6,775 cortes: T3 + wheels + PyPI)

La tabla separa lo que **no** debe moverse de lo que **debe** doblarse. `filas rotas`
cuenta los cortes donde algún invariante (`λ`, `cadena`, `fuentes`, `sumideros`,
`relay`, `regimen`, `lado`) cambia; las columnas siguientes lo desglosan por campo.
`doblado roto` cuenta los cortes donde `M`, `dc`, `C2` o `max_perdido` no son
exactamente el doble; las tres últimas columnas lo desglosan. Bajo una compuerta
homogénea las dos cifras deben ser **0** — no porque el doblado sea inocuo, sino
porque es exactamente equivariante.

| compuerta | homogénea | filas rotas | `relay` | `regimen` | `lado` | `λ` | `cadena` | `fuentes` | `sumideros` | doblado roto | `M`≠2`M₀` | `dc`≠2`dc₀` | `C2`≠2`C₂₀` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `\|C\|>=1` | sí | 0 (0,00 %) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `\|C\|>=2` | no | 6,700 (98,89 %) | 6,700 | 47 | 12 | 0 | 0 | 0 | 0 | 6,700 | 47 | 12 | 6,700 |
| `\|C\|>=3` | no | 74 (1,09 %) | 39 | 37 | 27 | 0 | 0 | 0 | 0 | 74 | 37 | 30 | 39 |
| `\|C\|>=4` | no | 105 (1,54 %) | 50 | 61 | 48 | 0 | 0 | 0 | 0 | 105 | 61 | 51 | 50 |
| `\|C\|>=5` | no | 56 (0,82 %) | 18 | 40 | 36 | 0 | 0 | 0 | 0 | 56 | 40 | 37 | 18 |
| `\|C\|>=1/100\|L\|` | sí | 0 (0,00 %) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `\|C\|>=1/50\|L\|` | sí | 0 (0,00 %) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `\|C\|>=1/40\|L\|` | sí | 0 (0,00 %) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `\|C\|>=1/25\|L\|` | sí | 0 (0,00 %) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `\|C\|>=1/20\|L\|` | sí | 0 (0,00 %) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `\|C\|>=1/10\|L\|` | sí | 0 (0,00 %) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `\|C\|>=1/8\|L\|` | sí | 0 (0,00 %) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `\|C\|>=1/5\|L\|` | sí | 0 (0,00 %) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `\|C\|>=1/4\|L\|` | sí | 0 (0,00 %) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `\|C\|>=1/3\|L\|` | sí | 0 (0,00 %) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `\|C\|>=1/2\|L\|` | sí | 0 (0,00 %) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Por familia

| compuerta | T3 | wheels_29 | pypi_90 |
|---|---:|---:|---:|
| `\|C\|>=1` | 0/408 (0,00 %) | 0/5,780 (0,00 %) | 0/587 (0,00 %) |
| `\|C\|>=2` | 394/408 (96,56 %) | 5,742/5,780 (99,34 %) | 564/587 (96,08 %) |
| `\|C\|>=3` | 22/408 (5,39 %) | 20/5,780 (0,34 %) | 32/587 (5,45 %) |
| `\|C\|>=1/100\|L\|` | 0/408 (0,00 %) | 0/5,780 (0,00 %) | 0/587 (0,00 %) |
| `\|C\|>=1/20\|L\|` | 0/408 (0,00 %) | 0/5,780 (0,00 %) | 0/587 (0,00 %) |
| `\|C\|>=1/10\|L\|` | 0/408 (0,00 %) | 0/5,780 (0,00 %) | 0/587 (0,00 %) |
| `\|C\|>=1/4\|L\|` | 0/408 (0,00 %) | 0/5,780 (0,00 %) | 0/587 (0,00 %) |
| `\|C\|>=1/3\|L\|` | 0/408 (0,00 %) | 0/5,780 (0,00 %) | 0/587 (0,00 %) |

## 6. La misma prueba con T1 (doblar sólo `L`)

T1 no dobla el grafo: dobla la figura. Cada bloque `C` de `L − e` pasa a `C ∪ sat(C)`,
con tamaño exacto `2|C|` y el mismo nombre mínimo, pero el **marco externo no se
dobla**. Eso separa dos mecanismos que no hay que confundir.

- **Dentro de la guarda** `M > 0 ∧ en_L` (389/408 cortes), el marco no compite: la
  figura se transporta isomorfa y `λ`, `cadena` y `lado` se conservan, `M` y `dc` se
  doblan. Cero fallos, como ya publicó T3 §6.
- **Fuera de la guarda**, `M` puede cambiar de dueño entre un bloque interno (que se
  dobla) y una SCC externa (que no). Son las 19 filas degeneradas de T3 §6 —15
  anulaciones y 4 exilios— y no son un hallazgo nuevo: son el desajuste de escala
  entre la figura y su marco.

Bajo `|C| ≥ 1` y las nueve relativas hasta `1/4|L|` las filas rotas son **17/408**;
con `1/3|L|`, 15; con `1/2|L|`, 14. Todas son `exilio → abanico`, con `|L| ≤ 4` y un
marco externo de tamaño 1 o 2: el marco gana en la base (por tamaño o por nombre) y
pierde cuando la figura se dobla. Las cuatro filas donde `M` **no** dobla tienen
`|L| = 2` y marco externo de tamaño 2, así que `M` cambia de dueño (externo → interno)
sin cambiar de valor: el doblado es correcto, el dueño no. Bajo
`|C| ≥ 2` las filas rotas son 394/408, pero **375 de ellas son `abanico → abanico`
con sólo el bit de relevo cambiando** (`C2: 0 → 2`): promoción pura de un bloque
unitario. Las otras 19 son las de la guarda. Es decir, el "relevo 100 %" de P5 y las
excepciones de T3 §6 se reparten limpio: lo primero es la compuerta, lo segundo es el
marco.

| compuerta | cortes | filas rotas | `relay` cambia | `regimen` | `lado` | `M`≠2`M₀` | `dc`≠2`dc₀` | `C2`≠2`C₂₀` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `\|C\|>=1` | 408 | 17 | 0 | 17 | 16 | 4 | 17 | 0 |
| `\|C\|>=2` | 408 | 394 | 394 | 19 | 18 | 19 | 19 | 394 |
| `\|C\|>=3` | 408 | 18 | 5 | 14 | 13 | 14 | 14 | 5 |
| `\|C\|>=4` | 408 | 23 | 5 | 19 | 18 | 19 | 19 | 5 |
| `\|C\|>=5` | 408 | 10 | 5 | 5 | 5 | 5 | 5 | 5 |
| `\|C\|>=1/100\|L\|` | 408 | 17 | 0 | 17 | 16 | 4 | 17 | 0 |
| `\|C\|>=1/50\|L\|` | 408 | 17 | 0 | 17 | 16 | 4 | 17 | 0 |
| `\|C\|>=1/40\|L\|` | 408 | 17 | 0 | 17 | 16 | 4 | 17 | 0 |
| `\|C\|>=1/25\|L\|` | 408 | 17 | 0 | 17 | 16 | 4 | 17 | 0 |
| `\|C\|>=1/20\|L\|` | 408 | 17 | 0 | 17 | 16 | 4 | 17 | 0 |
| `\|C\|>=1/10\|L\|` | 408 | 17 | 0 | 17 | 16 | 4 | 17 | 0 |
| `\|C\|>=1/8\|L\|` | 408 | 17 | 0 | 17 | 16 | 4 | 17 | 0 |
| `\|C\|>=1/5\|L\|` | 408 | 17 | 0 | 17 | 16 | 4 | 17 | 0 |
| `\|C\|>=1/4\|L\|` | 408 | 17 | 0 | 17 | 16 | 4 | 17 | 0 |
| `\|C\|>=1/3\|L\|` | 408 | 15 | 0 | 15 | 15 | 4 | 15 | 0 |
| `\|C\|>=1/2\|L\|` | 408 | 14 | 0 | 14 | 14 | 4 | 14 | 0 |

### Testigos de T1

| compuerta | filas rotas | `regimen` | `lado` | campos | escala |
|---|---:|---|---|---|---|
| `\|C\|>=1` | 17 | `exilio->abanico` 17 | `both->both` 1 · `both->forward_only` 8 · `both->return_only` 8 | `lado` 16 · `regimen` 17 | `M` 4 · `dc` 17 |
| `\|C\|>=1/100\|L\|` | 17 | `exilio->abanico` 17 | `both->both` 1 · `both->forward_only` 8 · `both->return_only` 8 | `lado` 16 · `regimen` 17 | `M` 4 · `dc` 17 |
| `\|C\|>=1/10\|L\|` | 17 | `exilio->abanico` 17 | `both->both` 1 · `both->forward_only` 8 · `both->return_only` 8 | `lado` 16 · `regimen` 17 | `M` 4 · `dc` 17 |
| `\|C\|>=1/2\|L\|` | 14 | `exilio->abanico` 14 | `both->forward_only` 7 · `both->return_only` 7 | `lado` 14 · `regimen` 14 | `M` 4 · `dc` 14 |
| `\|C\|>=2` | 394 | `abanico->abanico` 375 · `anulacion->abanico` 15 · `exilio->abanico` 4 | `both->both` 15 · `both->forward_only` 9 · `both->return_only` 9 · `forward_only->forward_only` 201 · `return_only->return_only` 160 | `lado` 18 · `regimen` 19 · `relay` 394 | `C2` 394 · `M` 19 · `dc` 19 |

## 7. Por qué `|C| ≥ 2` no es "casi homogénea"

En este corpus la promoción no es la excepción: es la regla. Todos los cortes de T3
tienen al menos una SCC externa unitaria, y 403/408 tienen además un bloque interno
unitario. Doblar convierte cada bloque unitario en uno de tamaño 2, que `|C| ≥ 2`
admite y antes no. Por eso la implicación `sin promoción ⇒ sin cambio` se cumple de
forma vacua —no hay filas sin promoción— y el diagnóstico no prueba nada por sí solo.
Lo que prueba la atribución es el control de §5: con los mismos grafos y el mismo
doblado, cambiar sólo el umbral lleva las filas rotas de 6,700 a 0.

| familia | cortes | con bloque unitario | interno | externo | rotas | rotas sin promoción |
|---|---:|---:|---:|---:|---:|---:|
| T3 | 408 | 408 | 403 | 408 | 394 | 0 |
| pypi_90 | 587 | 587 | 581 | 587 | 564 | 0 |
| wheels_29 | 5,780 | 5,780 | 5,773 | 5,780 | 5,742 | 0 |

### Testigos de T3 (transiciones, no recuentos)

| campo | transición | cortes |
|---|---|---:|
| `relay` | `0->1` | 394 |
| `regimen` | `anulacion->abanico` | 2 |
| `regimen` | `anulacion->exilio` | 13 |
| `lado` | `both->forward_only` | 1 |
| `lado` | `both->return_only` | 1 |

## 8. La otra mitad: la tasa base también la fija el umbral

Las secciones 5–7 miden qué **rompe** el doblado. Falta lo simétrico: qué **dice** la
compuerta de partida. `tasa_relay.py` mide, sin doblar nada, cuántos cortes resultan
`relay` bajo cada compuerta.

| compuerta | relay T3 | relay wheels_29 | relay pypi_90 | relay total | abanico | cadena |
|---|---:|---:|---:|---:|---:|---:|
| `\|C\|>=1` | 408/408 | 5780/5780 | 587/587 | 6775/6775 (100,00 %) | 99,32 % | 94,76 % |
| `\|C\|>=2` | 14/408 | 38/5780 | 23/587 | 75/6775 (1,10 %) | 99,14 % | 94,76 % |
| `\|C\|>=3` | 9/408 | 18/5780 | 9/587 | 36/6775 (0,53 %) | 98,70 % | 94,76 % |
| `\|C\|>=4` | 9/408 | 12/5780 | 4/587 | 25/6775 (0,36 %) | 98,39 % | 94,76 % |
| `\|C\|>=5` | 4/408 | 12/5780 | 2/587 | 18/6775 (0,26 %) | 98,15 % | 94,76 % |
| `\|C\|>=1/100\|L\|` | 318/408 | 312/5780 | 508/587 | 1138/6775 (16,79 %) | 99,32 % | 94,76 % |
| `\|C\|>=1/50\|L\|` | 176/408 | 244/5780 | 394/587 | 814/6775 (12,01 %) | 99,32 % | 94,76 % |
| `\|C\|>=1/40\|L\|` | 176/408 | 182/5780 | 392/587 | 750/6775 (11,07 %) | 99,32 % | 94,76 % |
| `\|C\|>=1/25\|L\|` | 130/408 | 116/5780 | 286/587 | 532/6775 (7,85 %) | 99,32 % | 94,76 % |
| `\|C\|>=1/20\|L\|` | 117/408 | 115/5780 | 200/587 | 432/6775 (6,37 %) | 99,32 % | 94,76 % |
| `\|C\|>=1/10\|L\|` | 84/408 | 48/5780 | 135/587 | 267/6775 (3,94 %) | 99,30 % | 94,76 % |
| `\|C\|>=1/8\|L\|` | 64/408 | 28/5780 | 103/587 | 195/6775 (2,87 %) | 99,29 % | 94,76 % |
| `\|C\|>=1/5\|L\|` | 41/408 | 4/5780 | 76/587 | 121/6775 (1,78 %) | 99,21 % | 94,76 % |
| `\|C\|>=1/4\|L\|` | 37/408 | 3/5780 | 64/587 | 104/6775 (1,53 %) | 99,17 % | 94,76 % |
| `\|C\|>=1/3\|L\|` | 30/408 | 3/5780 | 36/587 | 69/6775 (1,01 %) | 99,14 % | 94,76 % |
| `\|C\|>=1/2\|L\|` | 17/408 | 2/5780 | 23/587 | 42/6775 (0,61 %) | 98,98 % | 94,76 % |

Dos hechos cierran el argumento. Primero, bajo `|C| ≥ 1` el relevo es
**idénticamente 1**: todo puente parte `L` en al menos dos bloques, siempre hay un
bloque perdido y la compuerta lo admite; el bit no mide nada, es un teorema. Segundo,
la tasa que publicó T3 (14/408 = 3.4 %) es lo que queda cuando el umbral sube a 2: no
cuenta paquetes con "relevo", cuenta paquetes con un bloque perdido de tamaño `≥ 2`.
La tabla recorre 16 umbrales; el rango entre el primero y el último es la prueba de
que el campo no identifica una propiedad del software.

## 9. Qué decide este experimento

La predicción **H** se cumple sin una sola excepción: en las 12 compuertas homogéneas
(`|C| ≥ 1` y las 11 relativas, `τ` de `1/100` a `1/2`) los siete invariantes quedan
intactos y los cuatro escalares se doblan **exactamente** en los 6,775 cortes. No es
que el doblado sea inocuo: es que `Cond(G') ≅ Cond(G)` y la compuerta relativa elige
la misma familia de bloques a los dos lados. Cero filas rotas, cero doblados rotos,
en T3 (408), wheels (5,780) y PyPI (587) a la vez.

La predicción **A** también se cumple, y con eso se cierra la atribución. Bajo
`|C| ≥ 2` se rompen **6,700/6,775** filas (98,89 %), y en T3 exactamente **394/408 =
96,5686 %**: **96,56 %** con `d2` (truncado a dos decimales) y **96,6 %** a una
decimal, que es la cifra publicada. Es el mismo cociente, no dos medidas. Pero el mismo corpus, con
el mismo doblado y sólo otro umbral, da **74** filas rotas con `|C| ≥ 3`, **105** con
`|C| ≥ 4` y **56** con `|C| ≥ 5`. Una medida de fragilidad no puede ser diente de
sierra en su propio parámetro: lo que esas cifras miden es cuántos bloques unitarios
había, no cuánto se rompe el software.

El diagnóstico de promoción **no decide nada por sí solo**, y hay que decirlo: la
implicación `rotas sin promoción = 0` se cumple en las tres familias, pero es vacua:
los 6,775 cortes tienen al menos una SCC externa unitaria, y además 403/408 cortes de
T3, 5,773/5,780 de wheels y 581/587 de PyPI tienen un bloque interno unitario. Lo que
decide es el control de §5: mismos grafos, mismo doblado, un solo parámetro movido, y
las filas rotas pasan de 6,700 a 0.

La tasa base cierra el argumento por el otro lado. `relay` vale **6,775/6,775** bajo
`|C| ≥ 1` y **42/6,775** bajo `|C| ≥ ½|L|`, sin doblar nada: el campo describe el par
(paquete, compuerta), no el paquete. La cifra de 14/408 que publicó T3 es exactamente
la fila `|C| ≥ 2`.

**Veredicto.** El "96.6 % de destrucción del relevo por T2" es un **artefacto de la
compuerta absoluta**: `|C| ≥ 2` es la única compuerta que separa bloques unitarios de
bloques dobles, y el doblado convierte todos los unitarios en dobles. T2 no entra en
ningún índice de fragilidad, y `relay` tampoco sin fijar y justificar el umbral. Lo
que sobrevive de `H_ABANICO` son **P1 y P2**, las dos únicas leyes empíricas, más el
lema de §4 de `LEMA_PUENTE_FUENTE_SUMIDERO.md`, que es un teorema.

## 10. Lo que NO se afirma

- No se afirma que T2 sea "el" doblado correcto de la figura: es el que el corte T3
  midió, y aquí se analiza tal cual.
- No se afirma que las compuertas relativas sean las buenas. Se afirma algo más
  débil y más útil: **la elección de compuerta no es inocua**, y una compuerta
  absoluta introduce un efecto de escala que se confunde con fragilidad.
- No se afirma nada nuevo sobre `H_ABANICO`: P1 y P2 no se tocan aquí (siguen siendo
  las dos leyes empíricas, ver `LEMA_PUENTE_FUENTE_SUMIDERO.md` §5).
- No se compara con otras medidas de centralidad ni con pesos: el grafo sigue siendo
  el de imports sin pesos.
