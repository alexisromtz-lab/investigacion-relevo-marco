# Prerregistro M1.12 — escala, concentración de grado y unidad de paquete

Este prerregistro se fija **antes** de crear `hipotesis_m1_12.py` y antes de
ejecutar cualquier medida nueva. Pertenece a `investigacion-relevo-marco`.
Continúa M1.11 (`PREREGISTRO_M1_11.md`, `hipotesis_m1_11.json`) sin reabrir ni
modificar los sellados anteriores: mismo nulo Maslov–Sneppen de grados de M1.4
(`R = 64`, semilla `20261228`, `ENTREMEZCLA = 10` swaps aceptados por arco,
lotes aceptados sólo si el digrafo sigue fuertemente conexo) extendido con
`lado` como en M1.11.

## Motivación: el efecto wheels está confundido con dos gigantes

El diagnóstico por paquete de M1.11 muestra que el resultado primario de
`wheels_29` (`p_lam2 = −430/1687 = −0.254890`, `POLARIDAD_MAS_RETURN_QUE_GRADOS`,
`p_le = 1/65`) no se reparte por la familia:

| subconjunto de la muestra M1.4 de `wheels_29` | paquetes | `F` | `R` | `B` | `N` | `p_lam2` |
|---|---:|---:|---:|---:|---:|---:|
| `anthropic` + `openai` | 2 | 765 | 1,879 | 0 | 2,644 | `−557/1322` |
| los otros 13 | 13 | 491 | 237 | 2 | 730 | `+127/365` |
| total | 15 | 1,256 | 2,116 | 2 | 3,374 | `−430/1687` |

Los dos grafos gigantes (`anthropic`: `n = 2,283`, `m = 8,172`; `openai`:
`n = 1,432`, `m = 5,649`) aportan 78.4 % de los cortes `λ = 2` de la familia y
los otros 13 invierten el signo. Las otras dos familias de la muestra son
íntegramente pequeñas (`T3`: `n ≤ 144`; `pypi_90`: `n ≤ 55`), así que la única
estrato con grafos gigantes es también la única con polaridad negativa. El nulo
de grados ya produce `p_lam2 = −0.234715` en `wheels_29`, muy cerca del real.

La teoría que se pone a prueba en M1.12 no es una familia nueva: es que **la
polaridad de lado es una función de escala y forma del grafo** (en particular de
la concentración de grados), que el efecto `wheels_29` de M1.11 es un efecto de
dos grafos gigantes, y que la unidad de inferencia adecuada es el **paquete**,
no el corte.

## Universo y escalera ampliada

- **Muestra base M1.4** (`nulo_grados.json > muestra`): exactamente 57 paquetes
  (15 T3, 15 `wheels_29`, 27 `pypi_90`) y 4,183 cortes reales (T3 240,
  `wheels_29` 3,732, `pypi_90` 211). No se añade ni quita ningún paquete de
  esta muestra para los contrastes sobre 57 paquetes.
- **Escalera ampliada de `wheels_29`**: los 29 paquetes sellados de
  `wheels_29`, es decir la unión de los 15 de la muestra M1.4 y los 14 paquetes
  `httpx`, `huggingface_hub`, `jupyter_server`, `mercadopago`, `pinecone`,
  `prefect`, `safetensors`, `sentry-sdk`, `stripe`, `tokenizers`, `tornado`,
  `twilio`, `uvicorn`, `wandb` ya fijados en
  `hipotesis_m1_10.json > nulo_seleccionado > paquetes`. La unión debe tener
  exactamente 29 nombres y no puede solaparse con el complemento.
- **Subconjuntos preinscritos de `wheels_29`** (por metadatos `n`, `m` de la SCC
  sellada, nunca por el resultado):
  - **gigantes**: `anthropic`, `openai` (los dos de mayor `n`; 2 paquetes);
  - **grandes**: los paquetes de `wheels_29` con `n ≥ 500` (metadatos ya
    fijados: `anthropic`, `openai`, `stripe`, `twilio`, `mlflow`, `dagster`;
    si el censo exacto no diera 6, se reporta el conjunto real por `n ≥ 500` y
    el recuento);
  - **chicos**: los restantes de `wheels_29` con `n < 500` (esperado 23);
  - **sin gigantes**: los 13 paquetes de la muestra M1.4 de `wheels_29` que no
    son `anthropic` ni `openai`.
- Se correrá el nulo de M1.4 (mismas semillas y rewire, `R = 64`) sobre los 14
  paquetes adicionales de `wheels_29`; los 57 paquetes de la muestra M1.4 se
  regeneran igual que en M1.11. Total: 71 paquetes con nulo (`57 + 14`).

## Definiciones y estadísticos

- **Compuerta y medida.** La misma de M1.11: compuerta `Abs(2)`, `lado` con
  `M` y desempate `(-tamaño, nombre mínimo)` y candidato externo `max_out`
  original; `lam` y `cadena` de `marco.desglose`.
- **Estratos.** `all`, `lam2` (`λ = 2` con cadena), `long` (`λ ≥ 3` con
  cadena), `sin` (sin cadena). Para cada estrato se registran `F` (`forward_only`),
  `R` (`return_only`), `B` (`both`), `N = F + R + B`, `S = F − R`.
- **Polaridad por paquete o ámbito.** `p_lam2 = S_lam2 / N_lam2` (Fracción
  exacta en `[-1, 1]`; valores menores indican más `return_only`). Si
  `N_lam2 = 0`, el estadístico no está definido y se trata como `None`; los
  p-valores se calculan con `R_eff` (réplicas con `N_lam2 > 0`).
- **Nulo de un ámbito.** Para cada réplica `r = 0..63` se agregan los paquetes
  del ámbito (contadores de `lam2`); `p_lam2_r = S_r / N_r` si `N_r > 0`. Los
  p-valores son `p_ge = (1 + #{r definidas: p_lam2_r ≥ p_obs}) / (R_eff + 1)` y
  `p_le = (1 + #{r definidas: p_lam2_r ≤ p_obs}) / (R_eff + 1)`, exactos con
  `Fraction`, y se reportan también los resúmenes nulo (`media`,
  `mediana_inferior`, `min`, `max`) exactos y en `d6` (truncado a 6 decimales).
- **Regla de veredicto de nivel.** Para un estadístico de nivel con nulo de
  `R = 64`: `POLARIDAD_MAS_RETURN_QUE_GRADOS` si `p_le = 1/65`;
  `POLARIDAD_MAS_FORWARD_QUE_GRADOS` si `p_ge = 1/65`;
  `COMPATIBLE_CON_GRADOS` en cualquier otro caso; `SIN_DATOS` si el estadístico
  real o el nulo no están definidos.
- **Nulo propio por paquete.** Para cada uno de los 71 paquetes, se confronta su
  `p_lam2` real con las 64 réplicas de su propio nulo (no con el agregado).
  Clasificación: `EXTREMO_RETURN_PROPIO_NULO` si `p_le = 1/65`;
  `EXTREMO_FORWARD_PROPIO_NULO` si `p_ge = 1/65`;
  `COMPATIBLE_PROPIO_NULO` en otro caso definido; `SIN_DATOS_PROPIO_NULO` si
  `p_lam2` real es `None` o `R_eff = 0`. Es un diagnóstico por paquete con
  umbral nominal `1/65`, sin corrección múltiple; se reporta el recuento de
  extremos en los 57 de la muestra M1.4 y en los 71 paquetes.
- **Media nula exacta por paquete.** `p_lam2_nulo_medio` es la media aritmética
  de las réplicas definidas del paquete (`R_eff > 0`); si no hay réplicas
  definidas queda `None`. El **residuo de paquete** es
  `p_lam2_real − p_lam2_nulo_medio` (sólo definido si ambos lo están).
- **Covariables de escala y concentración** (calculadas sobre la SCC real `L`
  sellada, antes de cualquier nulo):
  - `n` = número de vértices de `L`; `m` = número de arcos de `L`;
    `densidad = m / n` (Fracción exacta);
  - `cuota_salida = max_i outdeg(i) / m`;
  - `cuota_entrada = max_i indeg(i) / m`;
  - `cuota_total = max_i (outdeg(i) + indeg(i)) / (2m)`.
  Las tres cuotas quedan `None` si `m = 0`. El nulo de grados preserva cada
  grado individual, así que estas cuotas son constantes en las 64 réplicas de
  un mismo paquete.

## Prueba de asociación por permutación determinista

Para pares `(x_i, y_i)`, `i = 1..k`, con `x_i` una covariable y `y_i` el
estadístico de paquete (`p_lam2`, `p_lam2_nulo_medio` o residuo):

- Se cuentan pares `i < j`: `C` si `(x_i − x_j)` y `(y_i − y_j)` tienen el
  mismo signo estricto; `D` si tienen signo opuesto estricto; los empates en
  cualquiera de las dos coordenadas no suman. Estadístico `K = C − D` (entero).
  Se reporta `gamma = (C − D) / (C + D)` exacto si `C + D > 0`, o `None`.
- Cada prueba usa `R_PERM = 4096` permutaciones deterministas de los `y_i`
  (no de `x`). Para la réplica `r = 0..4095` de la prueba con clave textual
  `clave`:
  `semilla = int.from_bytes(sha256(f"20261229|{clave}|{r}".encode()).digest()[:8], "big")`;
  `rng = ng.RNG(semilla)`; se parte de `idx = [0..k−1]` y se aplica
  Fisher–Yates descendente `for i in range(k−1, 0, −1): j = rng.below(i+1);
  idx[i], idx[j] = idx[j], idx[i]`; la réplica usa `y_perm[i] = y[idx[i]]`.
  Se cuentan `K_r` con la misma regla y
  `p_ge = (1 + #{r: K_r ≥ K_obs}) / (R_PERM + 1)`,
  `p_le = (1 + #{r: K_r ≤ K_obs}) / (R_PERM + 1)`, exactos con `Fraction`.
  Sólo entran en cada prueba los paquetes con `x` e `y` definidos; se reporta
  `k_eff`.
- **Regla de veredicto de asociación** (umbral `≤ 1/65`, no igualdad, porque
  los p-valores son múltiplos de `1/4097`): `ASOCIACION_NEGATIVA` si
  `p_le ≤ 1/65` (mayor covariable asociada a menor `y`); `ASOCIACION_POSITIVA`
  si `p_ge ≤ 1/65`; `COMPATIBLE_CON_PERMUTACION` en otro caso;
  `NO_DEFINIDA` si no hay pares o `C + D = 0`. Para las pruebas de
  concentración se usarán los sufijos léxicos exactos
  `RESIDUO_ASOCIADO_NEGATIVA`/`POSITIVA`/`COMPATIBLE` y
  `CONCENTRACION_ASOCIADA_NEGATIVA`/`POSITIVA`/`COMPATIBLE`, con la misma
  regla y umbral.

## Prueba exacta de rango para `grandes` frente a `chicos` (`wheels_29`)

Sobre los paquetes de `wheels_29` con `p_lam2` real definido (`N_lam2 > 0`):

- Se asignan rangos con empates por rango medio multiplicado por 2 para que
  sean enteros: si un grupo de `t` valores iguales ocupa las posiciones
  `1`-indexadas `a..a+t−1` en el orden ascendente, cada uno recibe
  `rango2 = 2a + t − 1`.
- Grupo `grande`: metadatos `n ≥ 500`; grupo `chico`: metadatos `n < 500`. Los
  paquetes sin `p_lam2` real definido se excluyen de la prueba y se reportan
  (`k_eff_grande`, `k_eff_chico`).
- Estadístico `W = Σ rango2` sobre los paquetes del grupo `grande`. Bajo la
  hipótesis de intercambio de etiquetas con los valores fijos, la distribución
  exacta de `W` es la de la suma de `m_A = k_eff_grande` elementos elegidos sin
  reemplazo del multiconjunto de `k` rangos `rango2`; se calcula por DP entero
  `dp[j][s]` (número de subconjuntos de tamaño `j` con suma `s`), con
  `total = comb(k, m_A)`. Los p-valores son exactos:
  `p_le = Σ_{s ≤ W} dp[m_A][s] / total`,
  `p_ge = Σ_{s ≥ W} dp[m_A][s] / total` (Fracciones con `Fraction`).
- Veredicto con umbral `≤ 1/65`: `GRANDES_MENOR_POLARIDAD` si
  `p_le ≤ 1/65`; `GRANDES_MAYOR_POLARIDAD` si `p_ge ≤ 1/65`;
  `COMPATIBLE_CON_RANGO` en otro caso; `NO_DEFINIDA` si faltan grupos.

## Hipótesis primaria

### `H_WHEELS_SIN_GIGANTES` — polaridad de los 13 paquetes sin gigantes

**Enunciado.** En la muestra M1.4 de `wheels_29` sin `anthropic` ni `openai`
(13 paquetes), la polaridad `p_lam2` se invierte y deja de ser compatible con
el nulo de grados restringido a esos mismos 13 paquetes.

**Estadístico primario.** `p_lam2` agregado de los 13 paquetes
`wheels_29_sin_gigantes`, con el nulo de las 64 réplicas restringido a esos 13
paquetes (mismas series que M1.11, sin volver a ponderar por los gigantes).

**Veredicto (regla de nivel):** `POLARIDAD_MAS_FORWARD_QUE_GRADOS` si
`p_ge = 1/65`; `POLARIDAD_MAS_RETURN_QUE_GRADOS` si `p_le = 1/65`;
`COMPATIBLE_CON_GRADOS` en otro caso; `SIN_DATOS` si no definido.

Predicción de la teoría: el real observado es `+127/365 = +0.347945` y el
veredicto esperado es `POLARIDAD_MAS_FORWARD_QUE_GRADOS` (o al menos
`COMPATIBLE_CON_GRADOS`, nunca `POLARIDAD_MAS_RETURN_QUE_GRADOS`).

## Contrastes secundarios preinscritos (no cambian el veredicto primario)

Todos usan el mismo nulo extendido con `lado` y el mismo formato exacto; no se
corrigen por multiplicidad ni se colapsan en una sola etiqueta.

1. **`1_p_lam2_gigantes`**: `p_lam2` agregado de `anthropic` + `openai`
   (2 paquetes de la muestra M1.4) contra su nulo restringido; regla de nivel.
   Pregunta: ¿la polaridad combinada de los gigantes supera a su propio nulo?
2. **`2_p_lam2_anthropic_propio_nulo`**: `p_lam2` real de `anthropic` contra
   sus 64 réplicas propias; regla de nivel con `p_le`/`p_ge = 1/65`.
3. **`3_p_lam2_openai_propio_nulo`**: igual para `openai`.
4. **`4_media_p_lam2_gigantes`**: media de igual peso por paquete
   `(p_lam2(anthropic) + p_lam2(openai)) / 2`, real contra la misma media
   calculada en cada réplica `r` (sólo réplicas donde ambos `p_lam2` están
   definidos; `R_eff` reportado); regla de nivel. Contrasta con el punto 1,
   que pondera por cortes.
5. **`5_p_lam2_wheels_29_completo`**: `p_lam2` agregado de los 29 paquetes de
   `wheels_29` (muestra M1.4 + 14 excluidos) contra su nulo de 29 paquetes;
   regla de nivel.
6. **`6_p_lam2_wheels_grandes_6`**: `p_lam2` agregado de los paquetes de
   `wheels_29` con `n ≥ 500` contra su nulo restringido; regla de nivel.
7. **`7_p_lam2_wheels_chicos_23`**: `p_lam2` agregado de los paquetes de
   `wheels_29` con `n < 500` contra su nulo restringido; regla de nivel.
8. **`8_rango_grandes_vs_chicos_wheels`**: prueba exacta de rango descrita
   arriba sobre `p_lam2` real de los 29 paquetes de `wheels_29`; veredicto
   `GRANDES_MENOR_POLARIDAD` / `GRANDES_MAYOR_POLARIDAD` /
   `COMPATIBLE_CON_RANGO` / `NO_DEFINIDA`.
9. **`9_asociacion_escala_57`**: tres pruebas de permutación (claves
   `9_asociacion_escala_57|n`, `9_asociacion_escala_57|m`,
   `9_asociacion_escala_57|densidad`) entre `p_lam2` real y `n`, `m`, `m/n` en
   los 57 paquetes de la muestra M1.4 (sólo `p_lam2` definido; `k_eff`
   reportado por covariable). Interpretación: mayor escala debería dar menor
   `p_lam2` (`ASOCIACION_NEGATIVA`).
10. **`10_asociacion_escala_wheels_29`**: las mismas tres permutaciones
    (claves `10_asociacion_escala_wheels_29|n`, `...|m`, `...|densidad`) sobre
    los 29 paquetes de `wheels_29` con `p_lam2` real definido.
11. **`11_concentracion_vs_nulo_57`**: tres permutaciones entre
    `p_lam2_nulo_medio` y las cuotas de concentración `cuota_salida`,
    `cuota_entrada`, `cuota_total` en los 57 paquetes de la muestra (sólo
    paquetes con `p_lam2_nulo_medio` y cuota definidos; claves
    `11_concentracion_vs_nulo_57|cuota_salida`, `...|cuota_entrada`,
    `...|cuota_total`). Pregunta: ¿la concentración de grado ya predice la
    polaridad que produce el nulo?
12. **`12_concentracion_vs_residuo_57`**: las mismas tres permutaciones
    (claves `12_concentracion_vs_residuo_57|cuota_salida`, `...|cuota_entrada`,
    `...|cuota_total`) entre el residuo de paquete
    `p_lam2_real − p_lam2_nulo_medio` y las mismas cuotas. Pregunta: ¿queda
    asociación de concentración en lo que el nulo de grados no explica?

**Diagnóstico descriptivo por paquete (sin veredicto).** Para los 71 paquetes
(57 muestra M1.4 + 14 de `wheels_29` excluidos) se reportan, en orden fijo:
`en_muestra_m1_4`, `familia`, `paquete`, `n`, `m`, `densidad` exacta y `d6`,
las tres cuotas de concentración exactas y `d6`, contadores reales y medios
nulos `F, R, B, N, S, p` por los cuatro estratos (`all`, `lam2`, `long`, `sin`)
para el real y la media nula, el resumen de `p_lam2` real contra su nulo propio
(`R_eff`, `p_le`, `p_ge`, `p_lam2_nulo_medio`, rango nulo), las 64
`p_lam2` nulas exactas de ese paquete y la clase `clase_propio_nulo`. Se añade
un resumen de recuentos de clases en los 57 y en los 71 paquetes con las listas
de paquetes extremos. No cambia ningún veredicto.

## Validaciones obligatorias antes de veredictos

Cualquier fallo de cualquiera de estos puntos aborta con RC 1 y no escribe
`hipotesis_m1_12.json`:

1. **Integridad de fuentes y autotests.** `sha256(nulo_grados.py)` debe
   coincidir con `nulo_grados.json > sha256_script`;
   `sha256(hipotesis_m1_11.py)` debe coincidir con
   `hipotesis_m1_11.json > sha256_script`; registrar
   `sha256(PREREGISTRO_M1_12.md)` y `sha256(hipotesis_m1_12.py)`.
   `nulo_grados.autotest_rapido()`: 120 casos, 0 fallos.
   `hipotesis_m1_11.autotest_lado()`: 72 casos, 168 cortes, 0 fallos.
2. **Validación real contra el instrumento sellado.** Para los 57 paquetes de
   la muestra M1.4, `marco.cortes_de_paquete` (compuerta `Abs(2)`) debe
   coincidir con el camino rápido extendido en el multiconjunto de
   `(lam, cadena, lado)`, total de cortes y contadores base `cortes`,
   `sin_cadena`, `lam4_sin_cadena`, `lam4_con_cadena`, `lam2`,
   `sin_lam_lt4`; el total debe ser 4,183 (T3 240, `wheels_29` 3,732,
   `pypi_90` 211) y reproducir `nulo_grados.json > muestra` y
   `hipotesis_m1_11.json > diagnostico_por_paquete` (campos reales). Para los
   14 paquetes adicionales de `wheels_29`, el multiconjunto `(lam, cadena,
   lado)` contra `marco.cortes_de_paquete` debe coincidir y los reales deben
   reproducir `hipotesis_m1_10.json > nulo_seleccionado > paquetes > <pkg> >
   real` (campos `n`, `m`, `objetivo_swaps`, `cortes`, `sin_cadena`,
   `lam4_sin_cadena`, `lam4_con_cadena`, `lam2`, `sin_lam_lt4`). La unión debe
   ser exactamente 29 paquetes de `wheels_29` y 71 paquetes totales.
3. **Reproducción exacta del nulo M1.4/M1.11 en los 57 paquetes.** Con las
   mismas 57 semillas y el mismo rewire, el nulo regenerado debe reproducir:
   - por paquete en `nulo_grados.json > muestra`: `n`, `m`, `objetivo_swaps`,
     `swaps_aceptados_total`, `intentos_total`, `rechazos_total`,
     `rollbacks_total`, `cortes_reales`, `sin_cadena_reales`,
     `lam4_sin_cadena_reales`, `lam4_con_cadena_reales`, `lam2_reales`,
     `cortes_nulo_medio`, `sin_cadena_nulo_medio`,
     `lam4_sin_cadena_nulo_medio`;
   - por ámbito de `nulo_grados.json`: `ambitos > <ámbito> > real_muestra`,
     `sin_lam_menor_4`, y todos los campos de `nulo > estadisticas` y
     `nulo > metricas` para los cinco campos base;
   - por ámbito (`T3`, `wheels_29`, `pypi_90`, `agregado`) en
     `hipotesis_m1_11.json > nulo > <ámbito>`: `real_lado` y las 64 entradas de
     `side_por_replica` con sus 4 estratos y contadores `F, R, B, N` exactos.
4. **Repetición exacta del nulo M1.10 en los 14 paquetes adicionales.** Para
   cada uno de los 14 paquetes, las 64 réplicas regeneradas deben reproducir
   exactamente `hipotesis_m1_10.json > nulo_seleccionado > paquetes > <pkg> >
   series` (campos `cortes`, `lam2`, `lam4_con_cadena`, `lam4_sin_cadena`,
   `sin_cadena`, `sin_lam_lt4`) y los totales `swaps_aceptados_total`,
   `intentos_total`, `rechazos_total`, `rollbacks_total` de `real`.
5. **Consistencia interna del lado y de los ámbitos.** En real y en todas las
   réplicas de los 71 paquetes: `N_lam2 + N_long + N_sin = N_all`,
   `F_x + R_x + B_x = N_x`, `S_x = F_x − R_x`, `sin_lam_lt4 = 0`, los 71
   paquetes presentes en cada réplica, la muestra M1.4 con 57 paquetes y la
   escalera `wheels_29` con 29. Cualquier fallo o réplica incompleta aborta.

## Orden de salida y cierre

El JSON `hipotesis_m1_12.json` llevará, en orden fijo: metadatos
(`experimento`, `definicion`, `semilla_maestra`, `replicas`,
`entremezcla_swaps_por_arco`, `derivacion_semilla`, `p_valores`,
`permutaciones`, `compuerta`, `fuentes` con rutas relativas `_rel`),
`preregistro`, `sha256_script`, `validaciones` (integridad y autotests,
validación real 57+14, reproducción M1.4/M1.11, reproducción M1.10,
consistencia de lado; todas con `fallos = 0`), `muestra_m1_4` (resumen de
reales de la muestra base), `escalera_wheels_29` (nombres y recuento 29),
`por_paquete` (71 filas en orden `(familia, paquete)`, con T3, `wheels_29`,
`pypi_90` y los 14 adicionales en su lugar de `wheels_29`),
`resumen_extremos`, `H_WHEELS_SIN_GIGANTES` (primario), `secundarios`
(puntos 1–12) y `veredictos` con el primario primero y los secundarios en
orden. Cero rutas absolutas en el JSON.

El script será determinista: dos ejecuciones consecutivas con
`PYTHONDONTWRITEBYTECODE=1 python3.14 -B` deben producir archivos idénticos
byte a byte (`cmp` RC 0). Sólo `int` y `Fraction` (cero `float` en lógica y
artefactos), cero red, cero reloj, cero rutas absolutas. No se moverán commits
anteriores ni la etiqueta `corte-m1-v1`; no habrá push ni depósito Zenodo. El
cierre actualizará `LEMA_PUENTE_FUENTE_SUMIDERO.md` y `LEEME.md`, regenerará
`MANIFIESTO.sha256` con `sellar.py --check` RC 0, dejará el árbol limpio y
cero `__pycache__` / `*.pyc`, y commiteará el cierre de M1.12. Ningún resultado
de M1.12 se promueve a ley empírica: P1 y P2 siguen siendo las dos únicas
leyes empíricas; P3 y P5 son identidades.
