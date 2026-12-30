# Nota M3 theta — reducción transitiva, exceso `μ` y familia theta

Nota de cierre de la línea **M3 theta** de `investigacion-relevo-marco`. El
prerregistro congelado `PREREGISTRO_M3_THETA.md` (commit `61c71df`, sha256
`d87b85b5a22074f281c79c41c5a64ae917cb3684cc81e20df226cdc398838f21`) fija las
definiciones, el corpus, las tres hipótesis y la regla de parada **antes** de
crear el script y de medir. Este documento demuestra las proposiciones teóricas,
reporta el resultado oficial tal cual y no reabre M1.15, M2 OOS ni los
artefactos M1.1–M1.15/M2.

- Script: `hipotesis_m3_theta.py`, sha256
  `d6841ca39c6976d83d5b3e9631cf3a1eee8d5fade9c525b4e82b7b63ffb35eab`.
- Salida oficial: `hipotesis_m3_theta.json`, sha256
  `88cf7bab2bcf0f9a8a6c0cc02f97e7124648eaae7de4b4c95f79f572fa1cc47f`.
- Corrida oficial única; dos ejecuciones consecutivas dan el mismo JSON byte a
  byte (`cmp` RC 0). Sólo `int` y `Fraction`; cero `float`, cero red, cero
  reloj, cero rutas absolutas locales.
- El tag `corte-m1-v1` (`9523ed7`) no se mueve y ningún perímetro sellado
  externo se toca.

---

## 1. Definiciones congeladas

Para cada corte sellado `(L, e)` con `e = (u, v)`, compuerta `Abs(2)` y
`D = Cond(L − e)`:

1. **Poset de alcanzabilidad:** `A ≤ B` si `A = B` o hay camino dirigido de `A`
   a `B` en `D`. Por el Lema 1, `D` es un DAG con fuente única `[v]` y sumidero
   único `[u]`.
2. **Reducción transitiva `H`:** el diagrama de Hasse de ese poset. Un arco
   `A → B` de `D` está en `H` si no existe `C ∉ {A, B}` con `A` alcanza `C` y
   `C` alcanza `B` en `D`. `H` es único, tiene los mismos vértices que `D` y la
   misma relación de alcanzabilidad, con `λ − 1` aristas como mínimo (si `λ ≥ 1`).
3. **Exceso de bifurcación:** `μ = |E(H)| − (λ − 1)`, con
   `λ = |V(D)| = |V(H)|`.
4. **Familia theta:** un corte pertenece a la familia theta si `μ = 1`. En ese
   caso `H` tiene exactamente un vértice con grado de salida 2 (`fork`) y
   exactamente un vértice con grado de entrada 2 (`merge`), todos los demás
   vértices no fuente/no sumidero tienen grado de entrada y salida 1, y `H`
   consta de una cadena fuente→fork, dos cadenas internamente disjuntas
   fork→merge y una cadena merge→sumidero. La clase `μ = 0` es la cadena;
   `μ ≥ 2` es multi-bifurcación (sólo se reporta su histograma).

Terminología: `2_ciclo` frente a `cadena_simetrica` se conserva; `(1,1)` no se
equipara a 2-ciclos ni a tangentes; P3 y P5 son identidades; P1 y P2 siguen
siendo las dos únicas leyes empíricas del corte M1 sellado, sin cambios. `theta`
describe sólo la forma del Hasse de la condensación.

---

## 2. Proposiciones teóricas y demostración

Sea `H` un DAG finito con `n = |V(H)| ≥ 1`, fuente única `s` (grado de entrada 0)
y sumidero único `t` (grado de salida 0). Para todo corte de puente, el Lema 1
garantiza estas hipótesis para `H` (la reducción transitiva conserva fuentes y
sumideros). Escribimos `d⁺(x)` y `d⁻(x)` para grados de salida y entrada en `H`.

**Proposición 1 (`μ ≥ 0` e identidades de exceso).**
`μ = |E(H)| − (n − 1) ≥ 0`, y además
`μ = Σ_v max(d⁺(v) − 1, 0) = Σ_v max(d⁻(v) − 1, 0)`.

*Demostración.* En un DAG finito con sumidero único, todo `v ≠ t` tiene
`d⁺(v) ≥ 1`: si `d⁺(v) = 0`, entonces `v` es sumidero y `v = t`. Sólo `t` tiene
`d⁺(t) = 0`. Por tanto

`Σ_v max(d⁺(v) − 1, 0) = Σ_{v ≠ t} (d⁺(v) − 1)
= Σ_v d⁺(v) − (n − 1) = |E(H)| − (n − 1) = μ`,

y cada sumando es no negativo, luego `μ ≥ 0`. Dualmente, con fuente única `s`,
todo `v ≠ s` tiene `d⁻(v) ≥ 1`, y
`Σ_v max(d⁻(v) − 1, 0) = |E(H)| − (n − 1) = μ`. `∎`

**Proposición 2 (`μ = 0 ⇔ D es cadena`).**
`μ = 0` si y sólo si el poset de alcanzabilidad es total, es decir, `D` tiene un
único orden topológico.

*Demostración.* Si `μ = 0`, por la Proposición 1 todos los sumandos
`max(d⁺(v) − 1, 0)` son cero: `d⁺(v) = 1` para todo `v ≠ t` y `d⁺(t) = 0`.
Partiendo de la fuente única `s`, la arista de salida es única en cada vértice
hasta llegar a `t`; como `H` es acíclico y todos los vértices son alcanzables
desde `s`, ese recorrido visita los `n` vértices: `H` es la cadena
`s → ⋯ → t`, y la alcanzabilidad es un orden total. Recíprocamente, si `D` tiene
un único orden topológico, dos vértices cualesquiera son comparables por
alcanzabilidad (en un DAG, un orden topológico único equivale a que todo par de
vértices sea comparable); el Hasse de un orden total es una cadena con `n − 1`
aristas, luego `μ = (n − 1) − (n − 1) = 0`. `∎`

**Proposición 3 (`μ = 1 ⇔ H es theta`).**
Si `H` cumple la definición de la familia theta, `μ = 1`; recíprocamente, si
`μ = 1`, entonces `H` tiene la forma theta descrita.

*Demostración.* (`⇒`) En una theta, cuenten las aristas de las cuatro piezas:
`a` aristas de la cadena `s→f`, `b₁` y `b₂` de las dos cadenas internamente
disjuntas `f→m` (`b₁, b₂ ≥ 1`), y `c` de la cadena `m→t`. El número de vértices
es `(a + 1) + (b₁ − 1) + (b₂ − 1) + 1 + c = a + b₁ + b₂ + c = |E(H)|`,
luego `μ = |E(H)| − (n − 1) = 1`.

(`⇐`) Si `μ = 1`, por la Proposición 1 exactamente un vértice `f ≠ t` tiene
`d⁺(f) = 2`, todos los demás `v ≠ t` tienen `d⁺(v) = 1`; y exactamente un
vértice `m ≠ s` tiene `d⁻(m) = 2`, todos los demás `v ≠ s` tienen
`d⁻(v) = 1`. Veamos que `f ≠ m`. Si `f = m`, sean `p₁ ≠ p₂` sus dos
predecesores. Cada `p_i` tiene `d⁺(p_i) = 1` (sólo `f` tiene salida 2) y es
alcanzable desde `s` por un camino que no pasa por `f` (si pasara, `f`
alcanzaría a `p_i` y habría un ciclo). Dos caminos `s→p₁` y `s→p₂` distintos
deben divergir en algún vértice `w` con `d⁺(w) ≥ 2`, pero el único vértice con
salida 2 es `f`, que no está en esos caminos: contradicción. Luego `f ≠ m`.

De `s` sale un único camino hasta `f`: todo vértice anterior a `f` en un camino
desde `s` que no sea `f` tiene salida 1, y no hay otro vértice con salida 2.
Recíprocamente, de `m` sale un único camino hasta `t`: por lo mismo, y si ese
camino pasara por `f`, como veremos que `f` alcanza a `m`, se formaría un ciclo.
Las dos aristas que salen de `f` llegan a dos vértices distintos que alcanzan
`t` (sumidero único). Siguiendo la arista de salida única desde cada uno de
esos dos vértices, se obtienen dos caminos que no pueden volver a `f` (sería un
ciclo) y que deben encontrarse antes de `t`; sea `z` el primer vértice común.
Entonces `z` tiene dos aristas entrantes distintas, luego `z = m`. Los dos
caminos `f→m` son internamente disjuntos por construcción de `z`; `s→f` no
puede cruzarse con ellos (todo vértice fuera de `f` tiene salida 1 y las dos
ramas salen de `f`), y `m→t` tampoco (sólo `m` tiene entrada 2 y las ramas
terminan en `m`). Por tanto `H` es exactamente una theta, con `f` fork único y
`m` merge único. `∎`

**Proposición 4 (no-cadena `⇒ λ ≥ 4`).**
Todo corte no-cadena tiene `λ ≥ 4`.

*Demostración.* Por la Proposición 2, no-cadena equivale a `μ ≥ 1`. Para
`n ≤ 3` con fuente y sumidero únicos: `n = 1` no es un puente (`λ ≥ 2` por el
Corolario 3); `n = 2` obliga a una sola arista `s→t` (cadena); `n = 3`, con
vértice restante `x`, `s` alcanza `x` y `t` y `x` alcanza `t` (sumidero único),
de modo que `s < x < t` es un orden total (cadena). Por tanto si `n ≤ 3` el
corte es cadena, y no-cadena exige `n = λ ≥ 4`. `∎`

**Proposición 5 (`λ = 4` no-cadena `⇒ μ = 1`, diamante).**
Si un corte no-cadena tiene `λ = 4`, entonces `H` es el diamante
(`s→a, s→b, a→t, b→t`) y `μ = 1`.

*Demostración.* Con `n = 4` y fuente `s` y sumidero `t` únicos, los otros dos
vértices `a, b` no son fuentes ni sumideros. En `H`, `s` no puede cubrir a `t`
(si `s→t` fuera arista de cobertura, no habría vértice entre ambos, pero `a`
está entre `s` y `t` por alcanzabilidad). Si `a` y `b` fueran comparables,
`H` sería una cadena y el corte sería cadena. Luego `a` y `b` son incomparables;
ambos reciben arista de `s` y ambos envían arista a `t` (no hay otro vértice
fuente/sumidero y `H` es reducción transitiva). Así `H` es el diamante, con
`|E(H)| = 4` y `μ = 4 − (4 − 1) = 1`. `∎`

Estas cinco proposiciones se verificaron exactamente en los 6,775 cortes del
corpus (0 fallos) y en los cinco DAG sintéticos de control (0 fallos). No son
leyes empíricas nuevas: son teoremas/identidades sobre la condensación, y las
tres hipótesis empíricas de M3 se contrastan aparte.

---

## 3. Resultado oficial (corrida única)

Corpus sellado: **149 paquetes y 6,775 cortes** (`T3` 30/408, `wheels_29`
29/5,780, `pypi_90` 90/587). Reproducción exacta: 75,094 campos primitivos
comparados, **0 discrepancias**; mismas claves `(u, v)` por paquete. Guarda del
Lema 1: **6,775/6,775**, 0 fallos. Teorema `μ`: **6,775/6,775**, 0 fallos.
Autotests sintéticos: 5/5, 0 fallos. Determinismo: `cmp` RC 0.

### 3.1 Veredictos

| hipótesis | regla | dato | veredicto |
|---|---|---|---|
| `H_M3_THETA_CORPUS` | `2·theta > no_cadena` en los 149 paquetes | `theta = 96`, `no_cadena = 355` (`96/355 = 0.270422`, 27.04 %) | **`NO_DOMINA_THETA`** |
| `H_M3_THETA_FAMILIAS` | misma regla en cada familia | `T3` 8/23 = 34.78 %; `wheels_29` 79/300 = 26.33 %; `pypi_90` 9/32 = 28.12 % | **`NO_DOMINA_EN_NINGUNA`** |
| `H_M3_THETA_SIN_LAMBDA4` | `2·theta > no_cadena` con `λ ≥ 5` en los 149 paquetes | `theta = 49`, `no_cadena = 308` (`7/44 = 0.159090`, 15.90 %) | **`NO_DOMINA_THETA`** |

Las tres hipótesis quedan falsadas en la corrida oficial. No se ajustan
definiciones, corpus, reducción transitiva ni umbral `1/2`, y no se abre una
segunda variante (regla de parada).

### 3.2 Censo descriptivo

| familia | paquetes | cortes | cadenas | no-cadenas | theta | theta/no-cadena | `μ_max` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `T3` | 30 | 408 | 385 | 23 | 8 | 8/23 = 0.347826 | 16 |
| `wheels_29` | 29 | 5,780 | 5,480 | 300 | 79 | 79/300 = 0.263333 | 2,247 |
| `pypi_90` | 90 | 587 | 555 | 32 | 9 | 9/32 = 0.281250 | 19 |
| **total** | **149** | **6,775** | **6,420** | **355** | **96** | **96/355 = 0.270422** | **2,247** |

La cola de `μ` fuera de theta es larga: salvo cinco cortes de `wheels_29`,
`μ ≤ 44`; en esos cinco alcanza 416 (`stripe`), 1,274 (`twilio`, dos cortes) y
2,247 (`anthropic`), muy lejos de `μ = 1`. Los 124 cortes no-cadena con
`λ ≥ 10` tienen todos `μ > 1` (0 theta). Theta no domina en ninguna familia ni
en el agregado.

Por `λ` en los 355 cortes no-cadena (tabla descriptiva, no altera veredictos):

| `λ` | no-cadena | theta | cuota |
|---:|---:|---:|---:|
| 4 | 47 | 47 | 1/1 (100.00 %) |
| 5 | 59 | 31 | 31/59 (52.54 %) |
| 6 | 48 | 13 | 13/48 (27.08 %) |
| 7 | 34 | 3 | 3/34 (8.82 %) |
| 8 | 17 | 0 | 0/1 (0.00 %) |
| 9 | 26 | 2 | 1/13 (7.69 %) |
| ≥ 10 | 124 | 0 | 0/1 (0.00 %) |

El `λ = 4` es theta en 47/47 casos porque lo **fuerza** la Proposición 5 (no es
evidencia empírica); `λ = 5` queda apenas por encima de `1/2` en el desglose
descriptivo, pero la hipótesis prerregistrada `λ ≥ 5` da 49/308 y `λ ≥ 10` no
tiene ningún theta. El `μ_max` de 2,247 corresponde a `wheels_29 / anthropic`
(`λ = 2,051`, `u = anthropic._types`, `v = anthropic._response`).

La distribución completa de `μ`, las tablas por `λ`, por familia y por paquete
están en `hipotesis_m3_theta.json` (`resumen_corpus`, `resumen_familia`,
`resumen_paquetes`, `cortes_no_cadena`).

---

## 4. Validaciones y control

1. **Integridad:** `marco.py` `053188c5…5e6d1`, `geometria.py`
   `b905415e…636ef`, `exacto.py` `68a38bff…0f00f8d`, con los hashes del
   prerregistro; `sha256` de fuentes, prerregistro y script registrados.
2. **Reproducción sellada:** 149 paquetes, 6,775 cortes (408/5,780/587);
   75,094 campos comparados, 0 discrepancias; totales por familia y paquete
   coincidentes con los sellados.
3. **Guarda del Lema 1:** en los 6,775 cortes, `D` tiene exactamente un bloque
   de entrada 0 (`[v]`) y uno de salida 0 (`[u]`); 0 fallos.
4. **Teorema `μ`:** 6,775 comprobados; 0 fallos en `μ ≥ 0`, identidades de
   exceso de salida y entrada, `cadena ⇔ μ = 0`, criterio `μ = 1 ⇔ theta`,
   no-cadena `⇒ λ ≥ 4`, `λ = 4` no-cadena `⇒ μ = 1`, `theta ⇒ ¬cadena`.
5. **Autotests:** cadena con arco transitivo, diamante, diamante con arco
   transitivo, theta de 5 bloques y doble bifurcación de 3 ramas; 5/5, 0 fallos.
6. **Determinismo y custodia:** 0 `float`, 0 rutas absolutas, sin reloj; dos
   corridas con `PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m3_theta.py`
   producen el mismo JSON byte a byte (`cmp` RC 0).

---

## 5. Límites y regla de parada

- M3 no reabre M1.15 ni M2 OOS, no cambia P1/P2 ni su estado en T3, no toca
  artefactos M1.1–M1.15/M2, no mueve el tag `corte-m1-v1` y no modifica datos
  ni perímetros sellados.
- No se declara ley empírica nueva: las Proposiciones 1–5 son teoremas o
  identidades sobre `Cond(L − e)`; las tres hipótesis empíricas quedan falsadas
  y no se promueven a ley.
- La coincidencia `λ = 4 ⇒ theta` es consecuencia de la Proposición 5, no un
  hallazgo empírico; las tablas por `λ`, familia y paquete son descriptivas y
  no cambian los veredictos.
- No se da una fórmula general para la distribución de `μ` ni se caracteriza
  qué topologías de software producen multi-bifurcación; no se ajusta ninguna
  definición tras ver los datos ni se abre una variante ad hoc.
- La única salida escrita por el script en este directorio es
  `hipotesis_m3_theta.json`.

## 6. Reproducción

```sh
cd ~/investigacion-relevo-marco
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m3_theta.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B sellar.py --check
```

`hipotesis_m3_theta.py` verifica primero autotests e integridad, reconstruye los
149 paquetes con `marco.cortes_de_paquete(nodos, aristas, Abs(2))` y
`marco.desglose`, calcula `H` por reducción transitiva con bitsets en orden
topológico inverso y sólo escribe `hipotesis_m3_theta.json` si todas las
validaciones tienen 0 fallos.
