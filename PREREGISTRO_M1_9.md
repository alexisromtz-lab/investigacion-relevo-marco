# Prerregistro M1.9 — segundo nivel de la asimetría de B: grados exactos, niveles de exceso y mezcla

Este prerregistro se fija **antes** de crear `hipotesis_m1_9.py` y antes de
ejecutar cualquier medición nueva. Pertenece a `investigacion-relevo-marco`.
Continúa la línea de M1.7 (compuerta B) y M1.8 (residuo doble), sin reabrir ni
modificar los sellados anteriores.

## Motivación sellada

En M1.7, la compuerta B midió la firma binaria `(in, out)` del nodo unitario
perdido `w` en `L` para los cortes `λ = 2, dc = 1` de la muestra M1.4 (57
paquetes, `R = 64`, semilla `20261228`). Los recuentos reales sellados son:

| firma | global | T3 | pypi_90 | wheels_29 |
|---|---:|---:|---:|---:|
| `(1,1)` | 1494 | 86 | 64 | 1344 |
| `(1,>1)` | 701 | 61 | 58 | 582 |
| `(>1,1)` | 1510 | 39 | 29 | 1442 |
| `(>1,>1)` | 0 | 0 | 0 | 0 |

De ahí `D = #(1,>1) - #(>1,1) = -809` (nulo medio `-695.046875`, rango
`[-727, -662]`, `p_le = 1/65`) y `A = #(1,>1) + #(>1,1) = 2211` (nulo medio
`2025.109375`, rango `[1984, 2070]`, `p_ge = 1/65`). Por familia (real /
media nula / `p`): T3 `D = 22 / 17.296875 / p_ge = 8/65`, `A = 100 / 86.234375 /
p_ge = 1/65`; pypi_90 `D = 29 / 23.640625 / p_ge = 6/65`, `A = 87 / 83.328125 /
p_ge = 16/65`; wheels_29 `D = -860 / -735.984375 / p_le = 1/65`, `A = 2024 /
1855.546875 / p_ge = 1/65`. El veredicto sellado fue
`ASIMETRIA_NO_FORZADA_POR_GRADOS`.

La firma binaria colapsa todos los grados `> 1` en una sola clase. Este
prerregistro define la **proyección de segundo nivel**: el par exacto de grados
`(i, o) = (indeg_L(w), outdeg_L(w))` del nodo perdido `w`, y las familias de
números que de él se derivan.

## Reglas comunes

- Universo: la muestra estratificada sellada de M1.4 (`nulo_grados.json >
  muestra`): 57 paquetes (`T3` 15, `wheels_29` 15, `pypi_90` 27), con 18
  paquetes fijos sin swaps aceptados (`T3` 5, `wheels_29` 2, `pypi_90` 11) y
  39 libres. Las pruebas primarias se hacen sobre los **57 paquetes**, igual
  que la compuerta B de M1.7; se reportan también los totales sobre los 39
  libres. (Para los estadísticos lineales `E`, `W` y `Q` de este prerregistro
  los paquetes fijos aportan una constante idéntica en real y en las 64
  réplicas, de modo que el contraste primario sobre 57 y el secundario sobre
  39 tienen los mismos p-valores; se reportan ambos.)
- Aritmética: solo `int` y `Fraction`; cero `float` en lógica y artefactos;
  truncamiento a 6 decimales (`d6`) al imprimir; p-valores Monte Carlo exactos
  `(1 + #{...})/(R + 1)`.
- Nulo de grados: mismo protocolo M1.4 (Maslov–Sneppen sobre la SCC mayor `L`,
  `R = 64` réplicas, `ENTREMEZCLA = 10` swaps aceptados por arco, lotes
  aceptados solo si el grafo sigue fuertemente conexo, PRNG splitmix64 con
  semilla `int.from_bytes(sha256("20261228|familia|paquete|replica")[:8],
  "big")` y los mismos tamaños de lote de `nulo_grados.py`). No se mezcla con
  el nulo de incidencia (`seed 20261222`, 100 réplicas).
- Nomenclatura: `2_ciclo` y `cadena_simetrica`, nunca `hairpin`; `(1,1)` no es
  sinónimo de 2-ciclo/tangente; P3/P5 son identidades; P1 y P2 son las únicas
  leyes empíricas. Este documento no promueve ningún contraste a ley empírica.

## Definiciones de la proyección de segundo nivel

Para cada corte `λ = 2, dc = 1` de `L` (equivalentemente: `L − e` tiene dos
SCC, una unitaria `w` y la principal de tamaño `|L| − 1`), sea `i = indeg_L(w)`
y `o = outdeg_L(w)`. Como se retira una sola arista del puente, `min(i, o) = 1`
(no puede haber `(i > 1, o > 1)`); se valida `c_{i,o} = 0` para todo `i > 1,
o > 1` en real y en las 64 réplicas.

- **Familias de firma exacta.** Para `k >= 1`:
  `c_{1,k} = #{cortes con (i,o) = (1,k)}` y
  `c_{k,1} = #{cortes con (i,o) = (k,1)}`; para `k = 1` es una sola clase
  `c_{1,1}`. La familia binaria de M1.7 es la suma:
  `f_{1,1} = c_{1,1}`, `f_{1_mayor} = Σ_{k>=2} c_{1,k}`,
  `f_{mayor_1} = Σ_{k>=2} c_{k,1}`, `f_{mayor_mayor} = 0`.
- **Niveles de exceso.** Para cada corte, `e = i + o - 2 = max(i,o) - 1 >= 0`.
  El nivel 0 es `(1,1)`; el nivel `e >= 1` agrupa `(1, e+1)` y `(e+1, 1)`.
  Número de cortes en el nivel `e`: `L_0 = c_{1,1}` y, para `e >= 1`,
  `L_e = c_{1,e+1} + c_{e+1,1}`.
- **Desequilibrio firmado por nivel.** Para `e >= 1`,
  `D_e = c_{1,e+1} - c_{e+1,1}`; `D_0 = 0`. El total de la compuerta B es
  `D = Σ_{e>=1} D_e`.
- **Exceso total.** `E = Σ_{cortes} (i + o - 2) = Σ_{e>=1} e · L_e`.
- **Asimetría ponderada por exceso.** `W = Σ_{cortes} (o - i) = Σ_{e>=1}
  e · D_e`. Es la proyección lineal que pesa cada corte por su nivel de
  exceso, con signo positivo para `(1,k)` y negativo para `(k,1)`.
- **Mezcla por paquete.** Para cada paquete `p`,
  `D_p = f_{1_mayor,p} - f_{mayor_1,p}` (el `D` de la compuerta B restringido
  al paquete), y `Q = Σ_p D_p^2`. `Q` alto indica asimetría concentrada en
  pocos paquetes; `Q` bajo, mezcla más uniforme entre paquetes. Se reportan
  también los recuentos de paquetes con `D_p > 0`, `< 0`, `= 0`, la
  descomposición por familia y los primeros contribuyentes por `|D_p|`
  (descriptivo, sin umbral nuevo).

## Validaciones obligatorias antes de veredictos

Cualquier fallo aborta con RC 1:

1. **Real M1.4 y M1.6.** Reproducir por paquete y agregado los recuentos
   sellados de `nulo_grados.json` (`cortes`, `sin_cadena`, `lam4_con_cadena`,
   `lam4_sin_cadena`, `lam2`), los totales reales de `hipotesis_m1_7.json >
   H_ABS2_NULO` (`4183` cortes, `4173` con bloque unitario) y, en
   `residuo_lam2_dc.json`, `cortes`, `lam2`, `dc_1`, `firmas`,
   `cortes_1_1_2_ciclo = 2 · nodos_1_1_2_ciclo`; total de `firmas` en M1.4:
   `1494 + 701 + 1510 = 3705 = 3735 − 30` (`30 = 20` cortes `M = 0` de perfil
   `[1,1]` más `10` cortes residuales `M >= 2`, ambos `dc >= 2`), y
   `mayor_mayor = 0`.
2. **Compuerta B real de M1.7.** Reproducir exactamente `compuerta_B >
   firmas_reales`, `D_real = -809`, `A_real = 2211`, y por familia
   `firmas_reales`, `D` y `A` reales (`T3` 86/61/39/0, `D = 22`, `A = 100`;
   `pypi_90` 64/58/29/0, `D = 29`, `A = 87`; `wheels_29` 1344/582/1442/0,
   `D = -860`, `A = 2024`).
3. **Nulo M1.4.** Reproducir exactamente `nulo_grados.json`: por familia y
   agregado las estadísticas (`min`, `max`, `suma`, `media`, `mediana_inferior`)
   de `cortes`, `sin_cadena`, `lam4_sin_cadena`, `lam4_con_cadena`, `lam2`;
   por paquete `cortes_nulo_medio`, `sin_cadena_nulo_medio`,
   `lam4_sin_cadena_nulo_medio` y contadores `swaps_aceptados_total`,
   `intentos_total`, `rechazos_total`, `rollbacks_total`; y la lista
   `paquetes_fijos`.
4. **Compuerta B nula de M1.7.** Reproducir exactamente las 64 entradas de
   `compuerta_B > firmas_por_replica` (todos los campos `1_1`, `1_mayor`,
   `mayor_1`, `mayor_mayor`), y por familia los resúmenes de `D` y `A` de
   `compuerta_B > por_familia` (todos los campos de `resumen_entero`:
   `real`, `real_exacta`, `nulo_media`, `nulo_media_exacta`, `nulo_min`,
   `nulo_max`, `nulo_mediana_inferior`, `nulo_mediana_inferior_exacta`,
   `p_ge`, `p_ge_exacta`, `p_le`, `p_le_exacta`, `R_eff`).
5. **Partición de firmas exactas.** En real y en cada una de las 64 réplicas,
   la tabla `c_{i,o}` debe cumplir `Σ_{i,o} c_{i,o} = Σ firmas`,
   `c_{1,1} = f_{1,1}`, `Σ_{o>=2} c_{1,o} = f_{1_mayor}`,
   `Σ_{i>=2} c_{i,1} = f_{mayor_1}`, `c_{i,o} = 0` si `i > 1` y `o > 1`; por
   paquete en real debe coincidir con `residuo_lam2_dc.json > familias[fam] >
   paquetes[pkg] > firmas`.

## (1) H_B_EXCESO — nivel de exceso total de los nodos perdidos

**Enunciado.** ¿El exceso de grado total `E = Σ (i + o - 2)` de los nodos
unitarios perdidos en los cortes `λ = 2, dc = 1` excede lo que produce el nulo
de grados preservados, o es compatible con él?

**Estadístico primario.** `E` real frente a las 64 réplicas `E_r` por réplica,
con `resumen_entero(E_real, E_vals, R=64)` y `p_ge`, `p_le`, media, mediana
inferior, mínimo y máximo. Secundarios: mismo total sobre los 39 paquetes
libres; por familia; y tabla completa de familias exactas `c_{1,k}`, `c_{k,1}`
y niveles `L_e` (real y resumen nulo).

**Veredicto.**

- `EXCESO_DE_GRADO_NO_FORZADO_POR_GRADOS` si `p_ge(E) = 1/65` y media nula
  `< E_real`;
- `DEFICIT_DE_GRADO_RESPECTO_AL_NULO` si `p_le(E) = 1/65` y media nula
  `> E_real`;
- `COMPATIBLE_CON_GRADOS` en cualquier otro caso.

---

## (2) H_B_ASIM_PONDERADA — asimetría ponderada por el nivel de exceso

**Enunciado.** La compuerta B midió el signo `(1,>1)` vs `(>1,1)` sin mirar el
grado exacto. La proyección `W = Σ (o − i) = Σ_{e>=1} e · D_e` conserva el
signo y pesa cada corte por su nivel de exceso. ¿Queda `W` fuera del rango de
las 64 réplicas nulas, como `D`, o la ponderación por grado la absorbe?

**Estadístico primario.** `W` real frente a `W_r` por réplica, mediante
`resumen_entero(W_real, W_vals, R=64)`. Se reportan `p_le`, `p_ge`, media,
mediana inferior, mínimo y máximo; también sobre los 39 libres y por familia.

**Veredicto.**

- `ASIMETRIA_PONDERADA_NO_FORZADA_POR_GRADOS` si `p_le(W) = 1/65` o
  `p_ge(W) = 1/65`;
- `COMPATIBLE_CON_GRADOS` en otro caso.

**Contrastes secundarios por nivel (no se pliegan en el veredicto primario).**
Para cada nivel de exceso `e >= 1` se reporta `D_e = c_{1,e+1} − c_{e+1,1}` y
`L_e` reales frente a sus 64 réplicas. En particular se preinscriben:

- `D_{e=1} = c_{1,2} − c_{2,1}` (primer nivel no trivial);
- `D_{e>=2} = Σ_{e>=2} D_e` (niveles de exceso altos).

Cada uno se etiqueta descriptivamente `EXTREMO_NO_FORZADO_POR_GRADOS` si su
`p_le` o `p_ge` exactos son `1/65`, y `COMPATIBLE_CON_GRADOS` en otro caso. Se
reporta la tabla exacta completa `c_{1,k}`, `c_{k,1}`, `L_e`, `D_e` (real y
resumen nulo) y el desglose por familia. Estos contrastes son secundarios y no
cambian el veredicto de (2).

---

## (3) H_B_MEZCLA — composición y mezcla de la asimetría por paquete

**Enunciado.** La asimetría global `D = Σ_p D_p` puede venir de una mezcla
homogénea entre paquetes o concentrarse en unos pocos paquetes con `D_p`
grande. ¿El estadístico de concentración `Q = Σ_p D_p^2` real excede al del
nulo de grados, o es compatible con una mezcla producida por grados?

**Estadístico primario.** `Q` real frente a `Q_r = Σ_p D_{p,r}^2` por réplica
(con el mismo índice de réplica en todos los paquetes), mediante
`resumen_entero(Q_real, Q_vals, R=64)`. Se reportan `p_ge`, `p_le`, media,
mediana inferior, mínimo y máximo; también sobre los 39 libres, por familia, y
la tabla por paquete `D_p` real con su resumen nulo (real, media nula, rango,
`p_ge`, `p_le`), además de los recuentos de signos (`D_p > 0`, `< 0`, `= 0`) y
los primeros contribuyentes por `|D_p|` (descriptivo).

**Veredicto.**

- `MEZCLA_CONCENTRADA_NO_FORZADA_POR_GRADOS` si `p_ge(Q) = 1/65` y media nula
  `< Q_real`;
- `MEZCLA_MAS_UNIFORME_QUE_EL_NULO` si `p_le(Q) = 1/65` y media nula
  `> Q_real`;
- `MEZCLA_COMPATIBLE_CON_GRADOS` en cualquier otro caso.

## Lectura prefijada (sin cambiar veredictos)

Los tres veredictos se reportan por separado y no se colapsan en una sola
etiqueta. Si `E` y `W` son compatibles con grados, la proyección de segundo
nivel no añade exceso fuera del nulo; si `W` queda fuera pero `D_{e>=2}` no,
la asimetría se explica por el primer nivel de exceso; si `D_{e>=2}` queda
fuera, la asimetría persiste en niveles altos; si `Q` queda fuera, la asimetría
está más concentrada en paquetes que lo que produce el nulo. Nada de esto se
promueve a ley empírica: P1 y P2 siguen siendo las únicas leyes empíricas, y
este contraste solo mide la proyección de segundo nivel frente al nulo de
grados.

---

## Orden de salida y cierre

El JSON `hipotesis_m1_9.json` llevará `veredictos` en el orden fijo
`1 H_B_EXCESO`, `2 H_B_ASIM_PONDERADA`, `3 H_B_MEZCLA`, con validaciones
cruzadas, recuentos exactos, tabla de firmas exactas, fuentes relativas (`_rel`),
`sha256_script` y cero rutas absolutas. El script será determinista: dos
ejecuciones consecutivas con `PYTHONDONTWRITEBYTECODE=1 python3.14 -B` deben
producir archivos idénticos (`cmp` RC 0). El cierre actualizará
`LEMA_PUENTE_FUENTE_SUMIDERO.md` y `LEEME.md`, regenerará `MANIFIESTO.sha256`
con `sellar.py --check` RC 0 y commiteará sin mover commits anteriores, sin
push y sin Zenodo.
