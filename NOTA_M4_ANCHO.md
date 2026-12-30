# Nota M4 ancho — ancho del poset de alcanzabilidad de la condensación

Nota de cierre de la línea **M4 ancho** de `investigacion-relevo-marco`. El
prerregistro congelado `PREREGISTRO_M4_ANCHO.md` (commit `d535f1e`, sha256
`69b9feb7ca4853cca37c230c6de32f80b269a166a5149c2c42ab18de5fc80135`) fija las
definiciones, el corpus, las tres hipótesis y la regla de parada **antes** de
crear el script y de medir. Este documento demuestra las proposiciones teóricas,
reporta el resultado oficial tal cual y no reabre M1.15, M2 OOS ni M3 theta.

- Script: `hipotesis_m4_ancho.py`, sha256
  `327ec909f852fb90566440f6b47832255a1d3cb2c89dd292a8c068fe3a1f8481`.
- Salida oficial: `hipotesis_m4_ancho.json`, sha256
  `6f258a58689695967c0cf4f599c2f201fb1e8bd4feed242f01ca1e39f74a63da`.
- Corrida oficial única; dos ejecuciones consecutivas dan el mismo JSON byte a
  byte (`cmp` RC 0). Sólo `int` y `Fraction`; cero `float`, cero red, cero
  reloj, cero rutas absolutas locales.
- El tag `corte-m1-v1` (`9523ed7`) no se mueve y ningún perímetro sellado
  externo se toca.

---

## 1. Definiciones congeladas

Para cada corte sellado `(L, e)` con `e = (u, v)`, compuerta `Abs(2)` y
`D = Cond(L − e)` (DAG simple, un arco por par de bloques con al menos una
arista original entre ellos):

1. **Poset de alcanzabilidad `P`:** para dos bloques `A, B` de `D`, `A ≤ B` si
   `A = B` o existe camino dirigido de `A` a `B` en `D`. Por el Lema 1, `D`
   tiene fuente única `[v]` y sumidero único `[u]`.
2. **Anticadena:** conjunto de bloques de `D` dos a dos incomparables en `P`.
3. **Ancho `w(P)`:** cardinal máximo de una anticadena de `P`. Por el teorema
   de Dilworth, `w(P)` es también el mínimo número de cadenas que cubren todos
   los bloques de `P`, y `w(P) = |V(D)| − ν`, con `ν` el tamaño de un
   emparejamiento máximo en el grafo bipartito con copias izquierda/derecha de
   los bloques y arista `A_L → B_R` si `A < B` en `P` (alcanzabilidad, no sólo
   aristas de `D` ni de `H`).
4. **Corte estrecho:** un corte no-cadena (`cadena = False` según `marco`) es
   estrecho si `w(P) = 2`. Toda cadena tiene `w(P) = 1`; todo corte no-cadena
   tiene `w(P) ≥ 2`. La clase `w(P) ≥ 3` es ancha.
5. **Multi-bifurcación:** se usa la clase congelada de M3, `μ ≥ 2` con
   `μ = |E(H)| − (λ − 1)` y `H` la reducción transitiva de `D`; no se redefine
   `μ` ni `theta`.

Terminología: `2_ciclo` frente a `cadena_simetrica` se conserva; `(1,1)` no se
equipara a 2-ciclos ni a tangentes; P3 y P5 son identidades; P1 y P2 siguen
siendo las dos únicas leyes empíricas del corte M1 sellado, sin cambios. `ancho`
describe sólo la anchura del poset de alcanzabilidad de la condensación y no
renombra `2_ciclo`, `cadena_simetrica` ni `theta`.

---

## 2. Proposiciones teóricas y demostración

Sea `P` el poset de alcanzabilidad de un DAG finito `D` con `λ = |V(D)| ≥ 1`,
fuente única `s = [v]` y sumidero único `t = [u]`. Para todo corte de puente,
el Lema 1 garantiza estas hipótesis y `λ ≥ 2` (Corolario 3). Escribimos `w = w(P)`.

**Proposición 1 (`w = 1 ⇔ D es cadena`).**
`w(P) = 1` si y sólo si `P` es un orden total, es decir, `D` tiene un único
orden topológico (`cadena = True` en `marco`).

*Demostración.* Si `w = 1`, no existe una anticadena de dos bloques, luego todo
par de bloques distintos es comparable en `P` y `P` es un orden total. En un
DAG, la alcanzabilidad es un orden total si y sólo si el orden topológico es
único: si `u, v` fueran incomparables habría extensiones lineales con `u` antes
de `v` y con `v` antes de `u`; recíprocamente, un orden topológico único obliga
a que cada par esté ordenado por alcanzabilidad. Por la Proposición 2 de M3, un
único orden topológico equivale a `cadena`. `∎`

**Proposición 2 (theta `⇒ w = 2`).**
Si el corte es theta (`μ = 1`), entonces `w(P) = 2`.

*Demostración.* Por la Proposición 3 de M3, la reducción transitiva `H` tiene un
fork único `f` (`d⁺(f) = 2`), un merge único `m` (`d⁻(m) = 2`), y consta de una
cadena `s → ⋯ → f`, dos cadenas internamente disjuntas `B₁, B₂` de `f` a `m`, y
una cadena `m → ⋯ → t`; todo vértice fuera de `f, m` tiene grado de entrada y
salida 1 (salvo `s` y `t`). Todo vértice de la cadena `s → ⋯ → f` y de la cadena
`m → ⋯ → t` es comparable con todos los demás: los primeros son `≤ f` y los
demás o están aguas arriba en la misma cadena o son `≥ f`; dualmente para los
segundos. Por tanto una anticadena sólo puede tomar vértices de `B₁ ∪ B₂`. Como
`B₁` y `B₂` son cadenas en `P`, una anticadena toma a lo sumo un vértice de cada
una: `w ≤ 2`. Además `μ = 1` implica que el corte no es cadena (Proposición 2 de
M3), luego `w ≥ 2` por la Proposición 1. Así `w = 2`. `∎`

**Proposición 3 (cota general `2 ≤ w ≤ λ − 2`).**
Todo corte no-cadena cumple `2 ≤ w(P) ≤ λ − 2`.

*Demostración.* La cota inferior es la Proposición 1. Para la superior, `s`
alcanza a todo vértice y todo vértice alcanza a `t`, así que `s` y `t` son
comparables con todos los bloques; como `s ≠ t` (`λ ≥ 2`), una anticadena de
tamaño `≥ 2` no puede contener ni a `s` ni a `t`. Una anticadena está contenida
en los `λ − 2` vértices restantes, luego `w ≤ λ − 2`. `∎`

**Proposición 4 (`λ = 4` no-cadena `⇒ w = 2`).**
Si `λ = 4` y el corte no es cadena, entonces `w(P) = 2`.

*Demostración.* Por la Proposición 5 de M3, `H` es el diamante
(`s → a, s → b, a → t, b → t`), con `a, b` incomparables. Así `{a, b}` es una
anticadena de tamaño 2, luego `w ≥ 2`; la Proposición 3 da `w ≤ 4 − 2 = 2`.
Por tanto `w = 2`. `∎`

**Proposición 5 (`w = 2` no equivale a `μ = 1`).**
Hay DAG con fuente y sumidero únicos, `μ ≥ 2` y ancho `2`.

*Demostración (dos testigos).*

1. **Dos diamantes en serie** (`n = 7`), aristas
   `0→1, 0→2, 1→3, 2→3, 3→4, 3→5, 4→6, 5→6`. No hay aristas transitivas, así
   que `H` tiene `8` aristas y `μ = 8 − (7 − 1) = 2`. El poset se cubre con dos
   cadenas `{0, 1, 3, 4, 6}` y `{2, 5}` (pues `2 < 3 < 5`), luego `w ≤ 2`; y
   `{1, 2}` (o `{4, 5}`) es una anticadena, luego `w = 2`.
2. **`N` extendido con fuente y sumidero** (`n = 6`), aristas
   `0→1, 0→2, 1→3, 2→3, 2→4, 3→5, 4→5`. Tampoco hay aristas transitivas:
   `7` aristas, `μ = 7 − (6 − 1) = 2`. Se cubre con dos cadenas
   `{0, 2, 4, 5}` y `{1, 3}`, luego `w ≤ 2`; `{1, 4}` es una anticadena, luego
   `w = 2`. `∎`

Estas cinco proposiciones se verificaron exactamente en los 6,775 cortes del
corpus (0 fallos) y en los siete DAG sintéticos de control (0 fallos). No son
leyes empíricas nuevas: son teoremas/identidades sobre el poset de alcanzabilidad
de la condensación, y las tres hipótesis empíricas de M4 se contrastan aparte.

---

## 3. Resultado oficial (corrida única)

Corpus sellado: **149 paquetes y 6,775 cortes** (`T3` 30/408, `wheels_29`
29/5,780, `pypi_90` 90/587). Reproducción exacta: 75,094 campos primitivos
comparados, **0 discrepancias**; mismas claves `(u, v)` por paquete. Coherencia
con M3: 355 cortes no-cadena, 1,420 campos (`lam`, `mu`, `theta`, `hasse_edges`),
0 discrepancias. Guarda del Lema 1: **6,775/6,775**, 0 fallos. Autotests
sintéticos: 7/7, 0 fallos. Determinismo: `cmp` RC 0.

### 3.1 Veredictos

| hipótesis | regla | dato | veredicto |
|---|---|---|---|
| `H_M4_ANCHO2_CORPUS` | `2·ancho2 > no_cadena` en los 149 paquetes | `ancho2 = 96`, `no_cadena = 355` (`96/355 = 0.270422`, 27.04 %) | **`NO_DOMINA_ANCHO2`** |
| `H_M4_ANCHO2_FAMILIAS` | misma regla en cada familia | `T3` 8/23 = 34.78 %; `wheels_29` 79/300 = 26.33 %; `pypi_90` 9/32 = 28.12 % | **`NO_DOMINA_EN_NINGUNA`** |
| `H_M4_ANCHO2_MULTI` | `2·ancho2 > total` con `no-cadena` y `μ ≥ 2` | `ancho2 = 0`, `total = 259` (`0/1 = 0.000000`, 0.00 %) | **`NO_DOMINA_ANCHO2`** |

Las tres hipótesis quedan falsadas en la corrida oficial. No se ajustan
definiciones, corpus, algoritmo de ancho, estratos ni umbral `1/2`, y no se abre
una segunda variante (regla de parada).

### 3.2 Censo descriptivo

| familia | paquetes | cortes | cadenas | no-cadenas | `ancho2` | `ancho2`/no-cadena | `ancho_max` | `μ_max` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `T3` | 30 | 408 | 385 | 23 | 8 | 8/23 = 0.347826 | 16 | 16 |
| `wheels_29` | 29 | 5,780 | 5,480 | 300 | 79 | 79/300 = 0.263333 | 1,134 | 2,247 |
| `pypi_90` | 90 | 587 | 555 | 32 | 9 | 9/32 = 0.281250 | 14 | 19 |
| **total** | **149** | **6,775** | **6,420** | **355** | **96** | **96/355 = 0.270422** | **1,134** | **2,247** |

La distribución de `w` en los 355 cortes no-cadena es
`2: 96, 3: 63, 4: 43, 5: 36, 6: 31, 7: 13, 8: 12, 9: 8, 10: 5, 11: 6, 12: 8,
14: 1, 15: 7, 16: 3, 17: 1, 18: 3, 20: 2, 21: 2, 22: 1, 24: 1, 26: 3, 27: 1,
30: 2, 31: 1, 43: 1, 417: 2, 469: 2, 1134: 1`. El máximo `w = 1,134` corresponde
a `wheels_29 / anthropic` (`λ = 2,051`, `μ = 2,247`); le siguen `twilio`
(`w = 469`, `μ_max = 1,274`), `stripe` (`w = 417`, `μ_max = 416`) y `openai`
(`w = 43`, `μ_max = 44`). En `T3`, el máximo es `nest:packages/core`
(`w = 16`, `μ_max = 16`); en `pypi_90`, `markdown-it-py` (`w = 14`,
`μ_max = 14`). 47 paquetes tienen cortes no-cadena; 102 no tienen ninguno
(`ancho_max = None`).

En los 259 cortes con `μ ≥ 2` (multi-bifurcación), `ancho2 = 0`: todos tienen
`w ≥ 3` (`w` de 3 a 1,134). En los 355 cortes no-cadena, `w = 2` coincide
exactamente con `theta` (`μ = 1`): 96/96; ningún corte con `μ ≥ 2` tiene `w = 2`.
Es una observación descriptiva del corpus: la Proposición 5 muestra que
`w = 2` no fuerza `μ = 1` en general, pero el corpus no realiza ese caso. No se
promueve a ley empírica.

Por `λ` en los 355 cortes no-cadena (tabla descriptiva, no altera veredictos):

| `λ` | no-cadena | `ancho2` | cuota |
|---:|---:|---:|---:|
| 4 | 47 | 47 | 1/1 (100.00 %) |
| 5 | 59 | 31 | 31/59 (52.54 %) |
| 6 | 48 | 13 | 13/48 (27.08 %) |
| 7 | 34 | 3 | 3/34 (8.82 %) |
| 8 | 17 | 0 | 0/1 (0.00 %) |
| 9 | 26 | 2 | 1/13 (7.69 %) |
| ≥ 10 | 124 | 0 | 0/1 (0.00 %) |

El `λ = 4` es de ancho `2` en 47/47 casos porque lo **fuerza** la Proposición 4
(no es evidencia empírica); con `λ ≥ 10` ningún corte tiene ancho `2`, y todos
los `ancho2` fuera de `λ = 4` se concentran en `λ = 5, 6, 7, 9`. La distribución
completa de `w`, las tablas por `λ`, por familia y por paquete están en
`hipotesis_m4_ancho.json` (`resumen_corpus`, `resumen_familia`,
`resumen_paquetes`, `cortes_no_cadena`).

---

## 4. Validaciones y control

1. **Integridad:** `marco.py` `053188c5…45e6d1`, `geometria.py`
   `b905415e…636ef`, `exacto.py` `68a38bff…0f00f8d`, `hipotesis_m3_theta.json`
   `88cf7bab…cc47f` y `hipotesis_m3_theta.py` `d6841ca3…35eab`, con los hashes
   del prerregistro; `sha256` de fuentes, prerregistro y script registrados
   (0 fallos). Fuentes: T3 (`grafos_t3.json` `13336a38…74dce`,
   `cortes_t3.json` `4906a42f…5bd89`), `wheels_29` (`grafos_29.json`
   `9f8f687e…76033`, `relevo_wheels_29.json` `d6a19dd3…b3533`), `pypi_90`
   (`grafos_pypi.json` `2720f856…8e542`, `resultado_replica_pypi.json`
   `2ca48f57…105c1`), todas en solo lectura.
2. **Reproducción sellada:** 149 paquetes, 6,775 cortes (408 / 5,780 / 587);
   75,094 campos comparados, 0 discrepancias (`T3` 11,424, `wheels_29` 57,800,
   `pypi_90` 5,870); totales por familia y paquete coincidentes con los sellados.
3. **Coherencia con M3:** en los 355 cortes no-cadena, `lam`, `mu`, `theta` y
   `hasse_edges` coinciden con `hipotesis_m3_theta.json`; 1,420 campos comparados,
   0 discrepancias; agregado `cortes = 6,775`, `no_cadenas = 355`, `theta = 96`.
4. **Guarda del Lema 1:** en los 6,775 cortes, `D` tiene exactamente un bloque
   de entrada 0 (`[v]`) y uno de salida 0 (`[u]`); 0 fallos.
5. **Identidades y certificados de ancho:** en los 6,775 cortes se comprueba
   `cadena ⇔ w = 1` (6,420 cadenas), `2 ≤ w ≤ λ − 2` en los no-cadena,
   `theta ⇒ w = 2` y `λ = 4` no-cadena `⇒ w = 2`; para cada uno de los 355
   cortes no-cadena se verifican dos certificados independientes del valor
   calculado por emparejamiento máximo: una descomposición en exactamente `w(P)`
   cadenas que cubre todos los bloques y una anticadena explícita de tamaño
   `w(P)`. 355 certificados, 0 fallos.
6. **Autotests:** cadena con arco transitivo, diamante, diamante con arco
   transitivo, theta de 5 bloques, doble bifurcación de 3 ramas, dos diamantes en
   serie y `N` extendido con fuente y sumidero (ancho verificado además por
   fuerza bruta sobre todos los subconjuntos para `n ≤ 7`); 7/7, 0 fallos.
7. **Determinismo y custodia:** 0 `float`, 0 rutas absolutas, sin reloj; dos
   corridas con `PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m4_ancho.py`
   producen el mismo JSON byte a byte (`cmp` RC 0).

---

## 5. Límites y regla de parada

- M4 no reabre M1.15, M2 OOS ni M3 theta, no cambia P1/P2 ni su estado en T3,
  no toca artefactos M1.1–M1.15/M2/M3, no mueve el tag `corte-m1-v1` y no
  modifica datos ni perímetros sellados.
- No se declara ley empírica nueva: las Proposiciones 1–5 son teoremas o
  identidades sobre el poset de alcanzabilidad de `Cond(L − e)`; las tres
  hipótesis empíricas quedan falsadas y no se promueven a ley.
- La coincidencia `λ = 4 ⇒ w = 2` es consecuencia de la Proposición 4, no un
  hallazgo empírico; la coincidencia `w = 2 ⇔ theta` en este corpus (96/96) es
  una observación descriptiva post-hoc, no una ley: la Proposición 5 exhibe DAG
  con `μ ≥ 2` y `w = 2` que el corpus no realiza. Las tablas por `λ`, por `μ`,
  por familia y por paquete son descriptivas y no cambian los veredictos.
- No se da una fórmula general para la distribución de `w` ni se caracteriza
  qué topologías de software producen posets de ancho grande; no se ajusta
  ninguna definición tras ver los datos ni se abre una variante ad hoc.
- La única salida escrita por el script en este directorio es
  `hipotesis_m4_ancho.json`.

## 6. Reproducción

```sh
cd ~/investigacion-relevo-marco
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m4_ancho.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B sellar.py --check
```

`hipotesis_m4_ancho.py` verifica primero autotests e integridad, reconstruye los
149 paquetes con `marco.cortes_de_paquete(nodos, aristas, Abs(2))` y
`marco.desglose`, calcula el ancho del poset de alcanzabilidad por el teorema de
Dilworth (emparejamiento máximo bipartito y certificados de cadenas/anticadena),
contrasta con M3 y sólo escribe `hipotesis_m4_ancho.json` si todas las
validaciones tienen 0 fallos.
