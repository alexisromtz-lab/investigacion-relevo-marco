# Nota M5 cota — cota de ancho por exceso de bifurcación y caracterización de la igualdad

Nota de cierre de la línea **M5 cota** de `investigacion-relevo-marco`. El
prerregistro congelado `PREREGISTRO_M5_COTA.md` (commit `20c32e3`, sha256
`f1afae041d06c095914ec33460dd5845a3b02e24e351937fc13549794769561b`) fija el
alcance, las definiciones, las clases, las validaciones y la regla de parada
**antes** de crear el script, de medir el corpus o de buscar contraejemplos.
Este documento demuestra la cota C5, reporta la refutación de la caracterización
C5-E y no reabre M1.15, M2 OOS, M3 theta ni M4 ancho.

- Script: `hipotesis_m5_cota.py`, sha256
  `2e3f51be0bc9ba6395430f2b109d93f09b18067f926eb4676a729f57d4591045`.
- Salida oficial: `hipotesis_m5_cota.json`, sha256
  `a1574bbdc43535e5fe242deca096422233b19ebcbeedf49d4b2aada6816503d8`.
- Corrida oficial única; dos ejecuciones consecutivas dan el mismo JSON byte a
  byte (`cmp` RC 0). Sólo `int` y `Fraction`; cero `float`, cero red, cero
  reloj, cero rutas absolutas locales.
- El tag `corte-m1-v1` (`9523ed7`) no se mueve y ningún perímetro sellado
  externo se toca.

---

## 1. Definiciones congeladas

Para un DAG simple `H = (V, E)` con fuente única `s` y sumidero único `t`,
`λ = |V(H)|` y `H` ya reducido transitivamente (diagrama de Hasse de un DAG
`D`):

1. **Poset de alcanzabilidad `P(H)`:** `A ≤ B` si `A = B` o existe camino
   dirigido de `A` a `B` en `H`.
2. **Ancho `w(P)`:** máximo cardinal de una anticadena de `P`, calculado de
   forma exacta como en M4 (teorema de Dilworth, emparejamiento máximo
   bipartito y certificados de cadenas/anticadena).
3. **Exceso de bifurcación `μ(H)`:** `μ(H) = |E(H)| − (λ − 1)`, igual a
   `Σ_v max(outdeg_H(v) − 1, 0)` y a `Σ_v max(indeg_H(v) − 1, 0)`.
4. **Holgura de la cota:** `δ(H) = μ(H) + 1 − w(P(H))`. C5 es `δ(H) ≥ 0`; la
   igualdad es `δ(H) = 0`.
5. **Clase `E_M5`:** menor clase de posets finitos con mínimo y máximo únicos,
   cerrada por:
   - **Base:** todo poset que es una cadena (incluido un solo vértice).
   - **Serie con cadena:** si `P ∈ E_M5` y `C` es una cadena no vacía, entonces
     `P ⊕ C` y `C ⊕ P` (suma ordinal) pertenecen a `E_M5`.
   - **Paralelo con extremos compartidos:** si `k ≥ 2` y `P₁, …, P_k ∈ E_M5`
     tienen al menos `3` elementos cada uno, se identifican todos sus mínimos
     en un mínimo común `s` y todos sus máximos en un máximo común `t`, sin
     comparaciones cruzadas entre interiores; el poset resultante pertenece a
     `E_M5`.
6. **C5-E:** para todo DAG finito simple `H` con fuente y sumidero únicos y
   `H = H` (ya reducido transitivamente),
   `w(P(H)) = μ(H) + 1 ⇔ P(H) ∈ E_M5`.

Terminología: `2_ciclo` frente a `cadena_simetrica` se conserva; `(1,1)` no se
equipara a 2-ciclos ni a tangentes; P3 y P5 son identidades; P1 y P2 siguen
siendo las dos únicas leyes empíricas del corte M1 sellado, sin cambios.
`ancho`, `exceso`, `cota` y `holgura` describen sólo invariantes del poset de
alcanzabilidad y de la reducción transitiva de la condensación; no renombran
`2_ciclo`, `cadena_simetrica` ni `theta`.

---

## 2. Proposiciones teóricas y demostración

**Proposición 1 (C5, cota general `w(P(H)) ≤ μ(H) + 1`).**
Para todo DAG finito simple `H` con fuente y sumidero únicos, `δ(H) ≥ 0`.

*Demostración.* Sea `H = (V, E)` con `λ = |V| ≥ 1`, fuente única `s` y
sumidero único `t`. Por ser `H` acíclico y con fuente única, todo vértice
`v ≠ s` tiene al menos una arista entrante; eligiendo exactamente una arista
entrante para cada `v ≠ s` se obtiene un conjunto `T` de `λ − 1` aristas. Al
seguir las aristas elegidas hacia atrás desde cualquier vértice se termina en
un vértice sin arista entrante elegida, que sólo puede ser `s`, de modo que `T`
es un árbol generador dirigido (arborescencia) con raíz `s`.

Sea `Q` el poset de alcanzabilidad de `T` sobre el mismo conjunto `V`. Como
toda arista de `T` es arista de `H`, `Q` es un subposet de `P(H)`: toda
anticadena de `P(H)` lo es también de `Q`, y por tanto
`w(P(H)) ≤ w(Q)`.

En un árbol con raíz `s` y orden por ascendencia, la anchura `w(Q)` es el
número `L` de hojas de `T`: las hojas son dos a dos incomparables (una hoja no
tiene descendientes), y si dos elementos de una anticadena fueran ancestros de
la misma hoja estarían en el mismo camino `s → hoja` y serían comparables; cada
elemento tiene al menos una hoja descendiente, luego una anticadena tiene a lo
sumo `L` elementos.

Si `λ = 1`, entonces `L = 1` y `μ(H) = 0`, luego `w = 1 = μ + 1`. Si
`λ ≥ 2`, el sumidero `t` tiene grado de salida `0` en `H`, luego no tiene hijos
en `T` y es una hoja. Para toda otra hoja `v ≠ t`, como `t` es el sumidero
único, `outdeg_H(v) ≥ 1`; pero `v` no tiene hijos en `T`, así que todas las
aristas salientes de `v` en `H` pertenecen a `E \ T`, y en particular hay al
menos una. Hojas distintas tienen colas distintas, luego `|E \ T| ≥ L − 1`.
Como `|T| = λ − 1` y `|E| = λ − 1 + μ(H)`, se tiene
`|E \ T| = μ(H)` y por tanto `L − 1 ≤ μ(H)`, es decir
`w(P(H)) ≤ w(Q) = L ≤ μ(H) + 1`. `∎`

La demostración no usa la reducción transitiva; vale para todo DAG finito
simple con fuente y sumidero únicos. En particular vale para `H` la reducción
transitiva de `Cond(L − e)` en los 6,775 cortes sellados.

**Proposición 2 (dirección suficiente de C5-E: `P ∈ E_M5 ⇒ δ = 0`).**
Si `P ∈ E_M5`, entonces `w(P) = μ(H) + 1`.

*Demostración (inducción estructural sobre la construcción de `E_M5`).*
- **Base:** si `P` es una cadena de `m ≥ 1` elementos, su diagrama de Hasse
  tiene `m − 1` aristas, `μ = 0` y `w = 1 = μ + 1`.
- **Serie con cadena:** si `P` tiene diagrama `H` con `λ` vértices y `|E|`
  aristas, `P ⊕ C` con `C` una cadena no vacía de `c` elementos añade `c`
  vértices y `c` aristas (la arista del máximo de `P` al mínimo de `C` y las
  `c − 1` aristas internas de `C`; dualmente para `C ⊕ P`). Así
  `μ' = (|E| + c) − ((λ + c) − 1) = μ`, mientras que
  `w(P ⊕ C) = max(w(P), 1) = w(P)` porque todo elemento de `C` es comparable
  con todo elemento de `P`. La igualdad se conserva.
- **Paralelo con extremos compartidos:** si `P₁, …, P_k ∈ E_M5` tienen
  `λ_i ≥ 3` elementos, `E_i` aristas y `μ_i` exceso, al identificar mínimos y
  máximos se obtiene `λ' = Σ_i (λ_i − 2) + 2`,
  `E' = Σ_i E_i` (con `λ_i ≥ 3`, el mínimo y el máximo de cada `P_i` no son
  adyacentes en el Hasse y no aparecen aristas cruzadas) y
  `μ' = E' − (λ' − 1) = Σ_i (μ_i + 1) − 1 = Σ_i μ_i + k − 1`.
  Una anticadena no contiene a los extremos compartidos (comparables con
  todo) y vive en la unión de los interiores, que no tienen comparaciones
  cruzadas; el interior de `P_i` tiene anchura `w(P_i)` porque `λ_i ≥ 3`
  garantiza que un mínimo o máximo de `P_i` es comparable con todos y no
  aumenta la anchura. Por tanto `w' = Σ_i w(P_i) = Σ_i (μ_i + 1)`, y
  `μ' + 1 = Σ_i μ_i + k = Σ_i (μ_i + 1) = w'`. La igualdad se conserva. `∎`

La dirección recíproca `δ = 0 ⇒ P ∈ E_M5` es falsa: la Proposición 3 exhibe
un contraejemplo en el corpus sellado.

**Proposición 3 (refutación de C5-E: `δ = 0 ⇏ P ∈ E_M5`).**
Existe un DAG simple `H` con fuente y sumidero únicos, ya reducido
transitivamente, con `δ(H) = 0` y `P(H) ∉ E_M5`.

*Testigo (corpus sellado `T3`).* Paquete `nest:packages/common`, corte
`u = index.ts`, `v = pipes/index.ts` (`familia = T3`). El DAG `H` tiene
`λ = 17` bloques, `25` aristas de Hasse, `μ = 9`, `θ = False`, `w = 10`,
`δ = 9 + 1 − 10 = 0` y `P(H) ∉ E_M5`. Con las etiquetas internas de bloques
`0..16`, sus aristas de Hasse son
`(1,0), (2,0), (3,2), (4,3), (5,1), (5,4), (6,5), (7,2), (8,7), (9,2),
(10,2), (11,2), (12,2), (13,2), (14,2), (15,2), (16,6), (16,8), (16,9),
(16,10), (16,11), (16,12), (16,13), (16,14), (16,15)`.

*Comprobación estructural.* `16` es la fuente única y `0` el sumidero único;
los dos son universales en `P(H)` (`{0, 16}`). El interior de `15` vértices
`{1, …, 15}` no es cadena y su grafo de comparabilidad es conexo: no tiene
elementos universales propios ni se parte en `≥ 2` componentes, de modo que la
descomposición canónica de `E_M5` falla (no es base cadena, no se obtiene por
serie con cadena tras separar universales y no se obtiene por paralelo con
extremos compartidos). Un decisor independiente por fuerza bruta (subconjuntos
para serie con cadena y biparticiones sin comparaciones cruzadas para paralelo
con extremos compartidos) coincide con `en_E_M5` en este testigo y en los
10,831 DAGs válidos `n ≤ 5` (0 diferencias). La refutación de C5-E en el corpus
es genuina y no un fallo del decisor. `∎`

---

## 3. Resultado oficial (corrida única)

Corpus sellado: **149 paquetes y 6,775 cortes** (`T3` 30/408, `wheels_29`
29/5,780, `pypi_90` 90/587). Reproducción exacta: 75,094 campos primitivos
comparados, **0 discrepancias**; mismas claves `(u, v)` por paquete. Coherencia
con M3: 355 cortes no-cadena, 1,420 campos (`lam`, `mu`, `theta`,
`hasse_edges`), 0 discrepancias. Coherencia con M4: 355 cortes no-cadena,
1,420 campos (`lam`, `mu`, `theta`, `ancho`), 0 discrepancias. Guarda del
Lema 1: **6,775/6,775**, 0 fallos. Identidades `μ = μ_out = μ_in`:
6,775/6,775, 0 fallos. Autotests sintéticos: 10/10, 0 fallos. Determinismo:
`cmp` RC 0; 0 `float`, 0 rutas absolutas.

### 3.1 Veredictos

| afirmación | regla | dato | veredicto |
|---|---|---|---|
| **C5** (`w ≤ μ + 1` para todo DAG con fuente y sumidero únicos) | demostración completa o contraejemplo | Proposición 1 (demostración); corpus 6,775/6,775 con 0 violaciones; enumeración `n ≤ 5`: 10,831 válidos, 0 violaciones | **`DEMOSTRADA`** |
| `C5_CORPUS` | `0` violaciones en 6,775 cortes | `holgura_min = 0`, `holgura_max = 1,114`, `w_max = 1,134`, `μ_max = 2,247` | **`IDENTIDAD_VERIFICADA`** |
| `C5_DAGS_N5` | `0` violaciones en DAGs `1 ≤ n ≤ 5` | 10,831 DAGs válidos, 0 violaciones | **`SIN_CONTRAEJEMPLO`** |
| **C5-E** (equivalencia `w = μ + 1 ⇔ P ∈ E_M5`) | testigo en cualquier dirección | testigo `T3:nest:packages/common:index.ts→pipes/index.ts`: `δ = 0` y `P ∉ E_M5` (falso negativo) | **`REFUTADA`** |
| `C5_E_CORPUS` | etiqueta `CONFIRMADA`/`REFUTADA` | 6,747 igualdades, 6,746 en `E_M5`, 6,774 aciertos, 0 falsos positivos, 1 falso negativo | **`REFUTADA`** |
| `C5_E_DAGS_N5` | etiqueta `CONFIRMADA`/`REFUTADA` | 10,831 igualdades, 10,831 en `E_M5`, 10,831 aciertos, 0 discrepancias | **`CONFIRMADA`** |

`E_M5` no se modifica tras ver los datos; C5-E queda refutada por el testigo y
no se abre una variante ad hoc. La confirmación de C5-E en `n ≤ 5` es una
observación finita (todos los 10,831 DAGs válidos tienen `δ = 0` y pertenecen a
`E_M5`), no una ley empírica ni una equivalencia general.

### 3.2 Censo por familia

| familia | paquetes | cortes | cadenas | no-cadenas | `theta` | igualdades | `δ_min` | `δ_max` | `w_max` | `μ_max` | violaciones | discrepancias `E_M5` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `T3` | 30 | 408 | 385 | 23 | 8 | 405 | 0 | 1 | 16 | 16 | 0 | 1 |
| `wheels_29` | 29 | 5,780 | 5,480 | 300 | 79 | 5,762 | 0 | 1,114 | 1,134 | 2,247 | 0 | 0 |
| `pypi_90` | 90 | 587 | 555 | 32 | 9 | 580 | 0 | 12 | 14 | 19 | 0 | 0 |
| **total** | **149** | **6,775** | **6,420** | **355** | **96** | **6,747** | **0** | **1,114** | **1,134** | **2,247** | **0** | **1** |

Distribución de la holgura `δ` en los 6,775 cortes:
`0: 6,747, 1: 14, 2: 4, 3: 3, 4: 1, 5: 1, 9: 1, 12: 1, 806: 2, 1,114: 1`.
La distribución de `w` en los 355 cortes no-cadena coincide con la de M4
(`2: 96, 3: 63, 4: 43, …, 1,134: 1`). Los histogramas completos, las tablas por
paquete y la lista de los 355 cortes no-cadena con `lam`, `mu`, `theta`,
`ancho`, `holgura` y `en_E_M5` están en `hipotesis_m5_cota.json`
(`resumen_corpus`, `resumen_familia`, `resumen_paquetes`, `cortes_no_cadena`).
Son recuentos descriptivos y no alteran los veredictos.

### 3.3 Enumeración exhaustiva `1 ≤ n ≤ 5`

Se enumeran todos los DAGs simples etiquetados (cada par no ordenado se asigna
a `ninguna arista`, `i→j` o `j→i`, filtrado por aciclicidad), se seleccionan
los de fuente y sumidero únicos, se toma su reducción transitiva `H`, se
calcula `w` por fuerza bruta exacta y `μ(H)`, y se contrastan C5 y C5-E en
orden determinista.

| `n` | DAGs examinados | acíclicos | válidos (fuente/sumidero únicos) | violaciones C5 | igualdades `δ = 0` | en `E_M5` | aciertos `E_M5` |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 0 | 1 | 1 | 1 |
| 2 | 3 | 3 | 2 | 0 | 2 | 2 | 2 |
| 3 | 27 | 25 | 12 | 0 | 12 | 12 | 12 |
| 4 | 729 | 543 | 216 | 0 | 216 | 216 | 216 |
| 5 | 59,049 | 29,281 | 10,600 | 0 | 10,600 | 10,600 | 10,600 |
| **total** | **59,809** | **29,853** | **10,831** | **0** | **10,831** | **10,831** | **10,831** |

No hay violaciones de C5 ni discrepancias de C5-E en `n ≤ 5`. En esta
enumeración todos los DAGs válidos tienen `δ = 0` y pertenecen a `E_M5`; el
primer ejemplo sintético con `δ > 0` del protocolo de autotests es el poset `N`
extendido con fuente y sumidero (`n = 6`, `δ = 1`).

### 3.4 Autotests sintéticos

| caso | `n` | `w` | `μ` | `δ` | `en_E_M5` |
|---|---:|---:|---:|---:|---|
| cadena de 1 vértice | 1 | 1 | 0 | 0 | `True` |
| cadena de 5 vértices | 5 | 1 | 0 | 0 | `True` |
| cadena con arco transitivo | 4 | 1 | 0 | 0 | `True` |
| diamante | 4 | 2 | 1 | 0 | `True` |
| theta de 5 bloques | 5 | 2 | 1 | 0 | `True` |
| abanico de 3 ramas | 5 | 3 | 2 | 0 | `True` |
| diamante con tallo serie-cadena | 5 | 2 | 1 | 0 | `True` |
| dos diamantes en serie | 7 | 2 | 2 | 1 | `False` |
| `N` extendido con fuente y sumidero | 6 | 2 | 2 | 1 | `False` |
| unión paralela con extremos compartidos de diamante con tallo y cadena | 6 | 3 | 2 | 0 | `True` |

10/10 casos, 0 fallos; en todos se verificó además `w` por fuerza bruta sobre
todos los subconjuntos (`ancho_bruto = ancho`).

---

## 4. Validaciones y control

1. **Integridad:** `marco.py` `053188c5…45e6d1`, `geometria.py`
   `b905415e…636ef`, `exacto.py` `68a38bff…0f00f8d`, `hipotesis_m3_theta.py`
   `d6841ca3…35eab`, `hipotesis_m3_theta.json` `88cf7bab…cc47f`,
   `hipotesis_m4_ancho.py` `327ec909…1f8481` y `hipotesis_m4_ancho.json`
   `6f258a58…7a63da`, con los hashes esperados; `sha256` de fuentes,
   prerregistro y script registrados (0 fallos). Fuentes: T3 (`grafos_t3.json`
   `13336a38…74dce`, `cortes_t3.json` `4906a42f…5bd89`), `wheels_29`
   (`grafos_29.json` `9f8f687e…76033`, `relevo_wheels_29.json`
   `d6a19dd3…b3533`), `pypi_90` (`grafos_pypi.json` `2720f856…8e542`,
   `resultado_replica_pypi.json` `2ca48f57…105c1`), todas en solo lectura.
2. **Reproducción sellada:** 149 paquetes, 6,775 cortes (408 / 5,780 / 587);
   75,094 campos comparados, 0 discrepancias (`T3` 11,424, `wheels_29` 57,800,
   `pypi_90` 5,870); totales por familia y paquete coincidentes con los sellados.
3. **Coherencia con M3:** en los 355 cortes no-cadena, `lam`, `mu`, `theta` y
   `hasse_edges` coinciden con `hipotesis_m3_theta.json`; 1,420 campos
   comparados, 0 discrepancias; agregado `cortes = 6,775`, `no_cadenas = 355`,
   `theta = 96`.
4. **Coherencia con M4:** en los 355 cortes no-cadena, `lam`, `mu`, `theta` y
   `ancho` coinciden con `hipotesis_m4_ancho.json`; 1,420 campos comparados, 0
   discrepancias.
5. **Guarda del Lema 1:** en los 6,775 cortes, `D` tiene exactamente un bloque
   de entrada 0 (`[v]`) y uno de salida 0 (`[u]`); 0 fallos.
6. **C5 en el corpus:** en los 6,775 cortes se comprueba `δ(H) ≥ 0`
   (`0` violaciones) y las identidades `μ = μ_out = μ_in` (6,775/6,775, 0
   fallos).
7. **C5-E en el corpus:** 6,747 igualdades, 6,746 en `E_M5`, 6,774 aciertos,
   0 falsos positivos, 1 falso negativo (el testigo de la Proposición 3).
8. **Enumeración `n ≤ 5`:** 59,809 DAGs examinados, 29,853 acíclicos, 10,831
   válidos, 0 violaciones de C5 y 0 discrepancias de C5-E.
9. **Autotests:** 10/10, 0 fallos.
10. **Determinismo y custodia:** 0 `float`, 0 rutas absolutas, sin reloj; dos
    corridas con `PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.14 -B
    hipotesis_m5_cota.py` producen el mismo JSON byte a byte (`cmp` RC 0); sólo
    se escribe `hipotesis_m5_cota.json` en este directorio.

---

## 5. Límites y regla de parada

- M5 no reabre M1.15, M2 OOS, M3 theta ni M4 ancho, no cambia P1/P2 ni su
  estado en T3, no toca artefactos M1.1–M1.15/M2/M3/M4, no mueve el tag
  `corte-m1-v1` y no modifica datos ni perímetros sellados.
- **C5 queda demostrada** por la Proposición 1 como teorema para todo DAG
  finito simple con fuente y sumidero únicos; las verificaciones en 6,775
  cortes y en 10,831 DAGs `n ≤ 5` son certificados exactos adicionales, no
  leyes empíricas.
- **C5-E queda refutada** por el testigo de la Proposición 3 en el corpus
  sellado, con la dirección `P ∈ E_M5 ⇒ δ = 0` demostrada (Proposición 2). No
  se modifica `E_M5` tras ver los datos, no se ajusta la partición en
  serie/paralelo ni se abre una variante ad hoc o una segunda caracterización.
- La confirmación de C5-E en la enumeración `n ≤ 5` (10,831/10,831) es una
  observación finita de ese rango, no una equivalencia general; el testigo
  refutador vive en el corpus (`λ = 17`) y no aparece hasta `n ≥ 6` en los
  ejemplos sintéticos.
- Los histogramas de `δ`, `w` y los recuentos por familia, paquete y `λ` son
  descriptivos; no se declara ley empírica nueva y P1 y P2 siguen siendo las
  dos únicas leyes empíricas del corte M1 sellado.
- No se da una fórmula general para la distribución de `δ` ni se caracteriza
  qué topologías de software realizan la igualdad fuera de `E_M5`.
- La única salida escrita por el script en este directorio es
  `hipotesis_m5_cota.json`.

## 6. Reproducción

```sh
cd ~/investigacion-relevo-marco
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m5_cota.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B sellar.py --check
```

`hipotesis_m5_cota.py` verifica primero integridad, autotests e insumos,
reconstruye los 149 paquetes con `marco.cortes_de_paquete(nodos, aristas,
Abs(2))` y `marco.desglose`, calcula `H`, `μ`, `w(P)` y `δ`, contrasta C5,
C5-E y la enumeración exhaustiva `n ≤ 5`, y sólo escribe
`hipotesis_m5_cota.json` si todas las validaciones de custodia, integridad,
reproducción, coherencia, guarda, autotests y determinismo tienen 0 fallos.
