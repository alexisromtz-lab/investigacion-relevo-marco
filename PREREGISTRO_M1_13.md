# Prerregistro M1.13 — censo de 149 paquetes con nulo de grados+lado, anatomía mecanicista de `lado` y enlace con `λ = 4` / sin cadena

Este prerregistro se fija **antes** de crear `hipotesis_m1_13.py` y antes de
ejecutar cualquier medida nueva. Pertenece a `investigacion-relevo-marco`.
Continúa M1.11 y M1.12 sin reabrir ni modificar los sellados anteriores y sin
tocar ningún perímetro externo. Usa el mismo nulo Maslov–Sneppen de grados de
M1.4 (`R = 64`, semilla maestra `20261228`, `ENTREMEZCLA = 10` swaps aceptados
por arco, lotes aceptados sólo si el digrafo sigue siendo fuertemente conexo)
extendido con `lado` como en M1.11 y con la descomposición de `λ = 2` por `dc`,
firma `(in, out)` y subtipo `(1,1)` que se describe abajo.

## Motivación y alcance

M1.12 cerró la lectura de `wheels_29` con 71 paquetes con nulo (57 de la
muestra M1.4 + 14 adicionales de M1.10). El universo sellado es de **149**
paquetes: `T3` 30, `wheels_29` 29 y `pypi_90` 90. Los 78 paquetes restantes
(15 `T3` + 63 `pypi_90`) completan el censo y, junto con la descomposición
mecanicista del lado, permiten separar:

1. **Censo de polaridad.** Si la polaridad `p_lam2 = (F − R) / N` del censo
   completo 149 frente a su nulo de grados+lado se mantiene o no, y cómo se
   reparte por familia, por paquetes nuevos y por paquetes activos/inactivos.
2. **Anatomía de `lado` en `λ = 2`.** En la lectura exploratoria de la muestra
   57, la asimetría `S_lam2 = F − R` coincidió exactamente con la asimetría de
   firmas `(1, >1) − (>1, 1) = 701 − 1,510 = −809`: las hojas `(1,1)`
   (`2_ciclo` y `cadena_simetrica`) aportan pares `forward_only` /
   `return_only` balanceados, las firmas `(1, >1)` tienden a `forward_only`,
   las `(>1, 1)` a `return_only`, y `dc ≥ 2` aportó 20 `both`, 5
   `forward_only` y 5 `return_only`. M1.13 pone a prueba en el censo 149, y en
   sus 64 réplicas nulas, si esa descomposición es una **anatomía exacta**
   (identidad estructural bajo la compuerta `Abs(2)`), no una ley empírica.
3. **Conexión con `λ = 4` y sin cadena.** Se contrasta la polaridad de lado en
   los estratos sin cadena, `long` (`λ ≥ 3` con cadena), `λ = 4` con cadena y
   `λ = 4` sin cadena en el censo 149 frente a su nulo, y se registra la
   descomposición por `dc` en `λ = 4`. En particular se preinscribe la cota
   estructural `dc ≥ 3` para todo corte `λ = 4`.

**Terminología obligatoria.** Se usa `2_ciclo` frente a `cadena_simetrica`
(nunca “hairpin”); `(1,1)` no se equipara a 2-ciclos ni a tangentes: `(1,1)`
es una firma de grados del nodo perdido y `2_ciclo` / `cadena_simetrica` son
sus dos subtipos. P3 y P5 son identidades; **P1 y P2 siguen siendo las dos
únicas leyes empíricas**. Ningún resultado de M1.13 se promueve a ley
empírica.

## Universo censal 149 y estados de grafo

El censo es la unión exacta de los paquetes de las tres familias selladas
cargadas por `marco.cargar_familia`:

- `T3`: 30 paquetes;
- `wheels_29`: 29 paquetes;
- `pypi_90`: 90 paquetes;
- total: **149** paquetes.

Se verifican y reportan los dos estados ya fijados por los datos sellados:

- **activos**: `n ≥ 2` y `m ≥ 2` en la SCC mayor `L` de `marco.preparar`
  (`T3` 30, `wheels_29` 27, `pypi_90` 53; total **110**);
- **inactivos**: `n = 1`, `m = 0` (`T3` 0, `wheels_29` 2 — `mercadopago`,
  `safetensors` —, `pypi_90` 37; total **39**).

Los 39 inactivos no tienen aristas ni cortes. Para ellos `ng.rewire` no
ejecuta swaps (`objetivo = 0`, `m = 0`), `medir_aristas_lado_ext` devuelve
lista vacía y todos los contadores de lado son cero; `p_lam2` real y nulo no
están definidos (`N_lam2 = 0`), su covariable de concentración es `None` y su
clase de nulo propio es `SIN_DATOS_PROPIO_NULO`. **No deben abortar la
corrida ni contarse como fallo**; se reportan como inactivos. La densidad
`m / n` de un inactivo es `0/1 = 0`.

La muestra M1.4 de 57 paquetes y los 14 paquetes adicionales de M1.10 no se
modifican. Los **71 paquetes previamente cubiertos** son exactamente esos 57 +
14; los **78 paquetes nuevos** son el complemento censal
(`T3` 15 + `pypi_90` 63, 0 `wheels_29`), definido como diferencia de conjuntos
contra las fuentes selladas, nunca por resultado.

## Nulo de grados+lado y medida extendida

Para cada uno de los 149 paquetes y cada réplica `r = 0..63`:

- semilla `ng.semilla_de(familia, paquete, r)` = SHA-256 de
  `20261228|familia|paquete|r`, primeros 8 bytes big-endian, `ng.RNG`
  splitmix64 de `nulo_grados.py`;
- `batch = 16` si `n < 100`, `64` si `100 ≤ n < 500`, `256` si `n ≥ 500`;
- `objetivo = ENTREMEZCLA * m = 10 * m`; mismo `ng.rewire(n, edges0, rng,
  objetivo, batch)` de M1.4/M1.11/M1.12;
- sobre el grafo replicado `L_r` se miden los puentes fuertes con
  `ng.puentes_fuertes` y la misma regla de `lado` de M1.11: M es el bloque
  interno de tamaño `≥ 2` máximo con desempate `(-tam, nombre mínimo)`
  comparado con el candidato externo `ext = (tam(max_out), nombre(max_out))`
  original; `forward_only` si el origen del puente está en M, `return_only` si
  está el destino, `both` en otro caso; `lam = nc` y `cadena` con la misma
  regla del camino rápido de M1.11.

La medida extendida `medir_aristas_lado_ext` añade por cada puente, sin
cambiar `(lam, cadena, lado)`:

- `dc`: número de nodos de `L` perdidos fuera del bloque M; si M es interno,
  `dc = n − tam(M)`, si M es externo o no hay bloque interno elegible,
  `dc = n` (mismo `dc` de `marco.desglose`);
- cuando `dc = 1`, sea `w` el único nodo perdido: se calcula su firma
  `(in, out)` en el grafo `L` **de esa réplica** (grados de entrada y salida
  de `w` en `L_r`):
  - `(1,1)` → `firma = "1_1"`; subtipo `2_ciclo` si `pred(w) == succ(w)` y
    `cadena_simetrica` si `pred(w) != succ(w)`;
  - `(1,>1)` → `firma = "1_mayor"`;
  - `(>1,1)` → `firma = "mayor_1"`;
  - `(>1,>1)` → `firma = "mayor_mayor"`;
- cuando `dc ≥ 2`, `firma = None`, `subtipo = None`, categoría `dc_ge2`.

Categorías de descomposición para cortes con `lam = 2` (seis, en orden fijo):

1. `dc1_1_1_2ciclo`
2. `dc1_1_1_cadena_simetrica`
3. `dc1_1_mayor`
4. `dc1_mayor_1`
5. `dc1_mayor_mayor`
6. `dc_ge2`

La partición de las seis categorías debe sumar exactamente el estrato `lam2`
(total y contadores `F, R, B, N`) en real y en cada réplica de cada paquete.
La descomposición también se registra para `lam = 4` con/sin cadena (al menos
histograma de `dc`, mínimo y conteo de violaciones a `dc ≥ 3`).

## Estadísticos y reglas de veredicto

- **Lado y polaridad.** Para cada estrato (`all`, `lam2`, `long`, `sin`, y
  estratos extra `lam4_con_cadena`, `lam4_sin_cadena`) se registran `F`
  (`forward_only`), `R` (`return_only`), `B` (`both`), `N = F + R + B` y
  `S = F − R`. Para un estrato no vacío `p = (F − R) / N` es Fracción exacta
  en `[-1, 1]`; si `N = 0`, `p = None` (no definido).
- **Nulo de un ámbito.** Para cada réplica `r = 0..63` se agregan los paquetes
  del ámbito (contadores del estrato correspondiente); `p_r = S_r / N_r` si
  `N_r > 0`. `p_ge = (1 + #{r definidas: p_r ≥ p_obs}) / (R_eff + 1)` y
  `p_le = (1 + #{r definidas: p_r ≤ p_obs}) / (R_eff + 1)`, exactos con
  `Fraction`; se reportan media, mediana inferior, mínimo y máximo nulos
  exactos y en `d6` (truncado a 6 decimales) y `R_eff`, `R_excluidas`.
- **Regla de veredicto de nivel** (para cualquier estrato): con `R = 64`,
  `POLARIDAD_MAS_RETURN_QUE_GRADOS` si `p_le = 1/65`;
  `POLARIDAD_MAS_FORWARD_QUE_GRADOS` si `p_ge = 1/65`;
  `COMPATIBLE_CON_GRADOS` en otro caso; `SIN_DATOS` si el estadístico real o
  el nulo no están definidos.
- **Nulo propio por paquete.** Para cada uno de los 149 paquetes se confronta
  su `p_lam2` real con las 64 réplicas propias de su `p_lam2`:
  `EXTREMO_RETURN_PROPIO_NULO` si `p_le = 1/65`;
  `EXTREMO_FORWARD_PROPIO_NULO` si `p_ge = 1/65`;
  `COMPATIBLE_PROPIO_NULO` en otro caso definido;
  `SIN_DATOS_PROPIO_NULO` si `p_lam2` real es `None` o `R_eff = 0`. Umbral
  nominal sin corrección múltiple; se reporta el recuento por familia, en el
  censo 149, en los 71 cubiertos y en los 78 nuevos.
- **Media nula exacta por paquete.** `p_lam2_nulo_medio` es la media aritmética
  de las réplicas definidas del paquete (`R_eff > 0`), o `None`; el residuo es
  `p_lam2_real − p_lam2_nulo_medio` si ambos existen.

## Hipótesis primaria

### `H_CENSO_149_POLARIDAD` — polaridad agregada del censo completo

**Enunciado.** En el censo completo de 149 paquetes sellados (T3 30 +
`wheels_29` 29 + `pypi_90` 90), la polaridad `p_lam2` agregada del estrato
`lam2` frente al nulo de grados+lado restringido a los mismos 149 paquetes
(con los 39 inactivos aportando cero) se contrasta con la regla de nivel.

**Estadístico primario.** `p_lam2` agregado de los 149 paquetes del censo.

**Veredicto.** Regla de veredicto de nivel con umbral `1/65`:
`POLARIDAD_MAS_RETURN_QUE_GRADOS`, `POLARIDAD_MAS_FORWARD_QUE_GRADOS`,
`COMPATIBLE_CON_GRADOS` o `SIN_DATOS`.

**Predicción.** No se fuerza una dirección nueva: el censo está dominado por
los grafos grandes de `wheels_29` ya observados en M1.12; se espera que el
resultado sea informativo sobre si el residuo agregado persiste al cerrar los
78 paquetes nuevos, sin promoverlo a ley.

## Contrastes secundarios preinscritos (no cambian el veredicto primario)

Todos usan el mismo nulo de 149 paquetes × 64 réplicas y el mismo formato
exacto; no se corrigen por multiplicidad.

### Niveles de polaridad por ámbito y estrato

1. **`1_p_lam2_T3_30`**: `p_lam2` agregado de los 30 paquetes `T3` contra su
   nulo restringido a `T3` 30; regla de nivel.
2. **`2_p_lam2_wheels_29`**: `p_lam2` agregado de los 29 paquetes `wheels_29`
   contra su nulo restringido; regla de nivel. Debe reproducir exactamente el
   contraste `5_p_lam2_wheels_29_completo` de `hipotesis_m1_12.json`.
3. **`3_p_lam2_pypi_90`**: `p_lam2` agregado de los 90 paquetes `pypi_90`
   contra su nulo restringido; regla de nivel.
4. **`4_p_lam2_nuevos_78`**: `p_lam2` agregado de los 78 paquetes nuevos
   (15 `T3` + 63 `pypi_90`) contra su nulo restringido a esos 78; regla de
   nivel.
5. **`5_p_lam2_activos_110`**: `p_lam2` agregado de los 110 paquetes activos
   contra su nulo restringido a esos 110; regla de nivel. Se reporta también
   que el agregado 149 coincide con el de activos 110 por aportar cero los
   inactivos.
6. **`6_p_lam2_muestra_71`**: `p_lam2` agregado de los 71 paquetes ya
   cubiertos (57 M1.4 + 14 M1.10) contra su nulo restringido; regla de nivel.
7. **`7_p_sin_cadena_149`**: polaridad `p_sin = (F − R) / N` del estrato `sin`
   (todos los cortes sin cadena) agregada sobre los 149 contra el nulo del
   mismo estrato; regla de nivel.
8. **`8_p_long_con_cadena_149`**: polaridad `p_long = (F − R) / N` del estrato
   `long` (`λ ≥ 3` con cadena) agregada sobre los 149 contra el nulo del mismo
   estrato; regla de nivel.
9. **`9_p_lam4_con_cadena_149`**: polaridad `(F − R) / N` de los cortes
   `λ = 4` con cadena, agregada sobre los 149 contra el nulo del mismo
   estrato; regla de nivel.
10. **`10_p_lam4_sin_cadena_149`**: polaridad `(F − R) / N` de los cortes
    `λ = 4` sin cadena, agregada sobre los 149 contra el nulo del mismo
    estrato; regla de nivel.

### Anatomía mecanicista e identidad de `lado` en `λ = 2`

Para los cortes `lam = 2` se definen exactamente las siguientes condiciones
por paquete (y por agregado de familia y censo):

- **(a)** en las categorías `(1,1)` (`dc1_1_1_2ciclo` +
  `dc1_1_1_cadena_simetrica`): `F − R = 0` (pares balanceados; `B` permitido);
- **(b)** en `dc1_1_mayor`: `R = 0`;
- **(c)** en `dc1_mayor_1`: `F = 0`;
- **(d)** en `dc1_mayor_mayor`: `N = 0`.

Definición de desviación mecánica para cada paquete y agregado:
`S_mecanico_esperado = (N − B)_{dc1_1_mayor} − (N − B)_{dc1_mayor_1} +
S_{dc_ge2}`, y `desviacion_mecanica = S_lam2 − S_mecanico_esperado`
(entero exacto). Bajo (a)–(d) debe cumplirse `desviacion_mecanica = 0`.

11. **`11_anatomia_lado_lam2_149`**: en los 149 paquetes reales, se evalúan
    (a)–(d) por paquete y en los agregados de familia y censo. Veredicto
    `ANATOMIA_EXACTA` si ninguna de las 149 filas de paquete ni los agregados
    viola (a)–(d); `ANATOMIA_CON_EXCEPCIONES` si hay al menos una violación. Se
    reportan conteos de violaciones por condición y los `B` observados.
12. **`12_identidad_mecanica_lam2_149`**: en los 149 paquetes reales y en los
    agregados de familia y censo se contrasta `desviacion_mecanica = 0`.
    Veredicto `IDENTIDAD_MECANICA_EXACTA` si `desviacion_mecanica = 0` en las
    149 filas y en los agregados; `IDENTIDAD_MECANICA_CON_DESVIACION` en otro
    caso. Se reporta el máximo valor absoluto de la desviación y los paquetes
    con desviación no nula.
13. **`13_anatomia_lado_lam2_nulo_149`**: las mismas condiciones (a)–(d) y
    `desviacion_mecanica = 0` se evalúan en las 149 × 64 = 9,536 réplicas de
    paquete del nulo. Veredicto `ANATOMIA_EN_NULO_EXACTA` si no hay ninguna
    violación ni desviación en ninguna réplica; `ANATOMIA_EN_NULO_CON_EXCEPCIONES`
    en otro caso. Se reporta el número de réplicas de paquete con violación y
    con desviación.

### Cota estructural de `λ = 4`

14. **`14_anatomia_lambda4_dc_ge3_149`**: en todos los cortes con `λ = 4`
    (reales de los 149 paquetes y en las 149 × 64 réplicas nulas) se contrasta
    la cota estructural `dc ≥ 3` (un corte `λ = 4` tiene tres SCCs aparte del
    bloque M como mínimo). Veredicto `COTA_DC_LAMBDA4_EXACTA` si hay cero cortes
    con `dc < 3` en real y en nulo; `COTA_DC_LAMBDA4_VIOLADA` en otro caso. Se
    reportan `n_lam4`, `dc_min`, `violaciones_dc_lt_3` por familia y agregado,
    en real y en nulo.

## Diagnósticos descriptivos preinscritos (sin veredicto)

- **Tabla mecanicista real del censo 149**: para cada familia (`T3`,
  `wheels_29`, `pypi_90`) y agregado, para `lam = 2`, las seis categorías con
  `F, R, B, N, S` y `p` exacta y `d6`; histograma exacto de `dc` en `lam = 2`;
  recuento de firmas `(1,1)`, `(1,>1)`, `(>1,1)`, `(>1,>1)`; recuento de
  nodos únicos perdidos `(1,1)` en subtipos `2_ciclo` y `cadena_simetrica`
  (con verificación `cortes_1_1 = 2 * nodos_1_1`). Para `λ = 4` con/sin cadena
  y para el estrato `sin` completo: conteos de lado, polaridad y, para
  `λ = 4`, histograma de `dc`, `dc_min` y polos por `dc`.
- **Tabla mecanicista media del nulo**: medias por réplica (en `d6` y exactas)
  de los contadores de las seis categorías de `lam = 2` para la familia y el
  agregado, y de los estratos `lam4_con_cadena`, `lam4_sin_cadena`, `sin` y
  `long`; sirve para leer si el nulo usa la misma anatomía que el real.
- **Por paquete (149 filas, orden `(familia, paquete)` con T3, `wheels_29`,
  `pypi_90`)**: `en_muestra_m1_4`, `cubierto_nulo_previo`, `familia`,
  `paquete`, `estrato_m1_4`, `n`, `m`, `activo`, densidad exacta y `d6`, las
  tres cuotas de concentración exactas y `d6`, `real` (resumen de lado y
  polaridades por estrato), `real_categorias_lam2` (seis categorías con
  `F,R,B,N`), `real_lambda4_con_cadena` y `real_lambda4_sin_cadena` (contadores
  de lado), `nulo_medio` por los cuatro estratos principales, `nulo_medio`
  de las seis categorías de `lam = 2` (si se reporta), `p_lam2_real`,
  `p_lam2_nulo_medio`, residuo, resumen del nulo propio, las 64 `p_lam2`
  nulas exactas y `clase_propio_nulo`. Los inactivos tienen `N = 0`, `p = None`
  y clase `SIN_DATOS_PROPIO_NULO`.
- **`resumen_extremos`**: recuentos de las cuatro clases en el censo 149, en
  los 71 cubiertos, en los 78 nuevos y por familia, con listas de extremos
  `RETURN` y `FORWARD` (familia, paquete, clase, `p_lam2_real_exacta`,
  `p_lam2_nulo_medio_exacta`, `p_le_exacta`, `p_ge_exacta`). Diagnóstico
  nominal sin corrección múltiple.

## Validaciones obligatorias antes de veredictos

Cualquier fallo de cualquiera de estos puntos aborta con RC 1 y **no** escribe
`hipotesis_m1_13.json`:

1. **Integridad de fuentes y autotests.**
   - `sha256(nulo_grados.py)` = `nulo_grados.json > sha256_script`;
   - `sha256(hipotesis_m1_11.py)` = `hipotesis_m1_11.json > sha256_script`;
   - `sha256(hipotesis_m1_12.py)` = `hipotesis_m1_12.json > sha256_script`;
   - se registran `sha256(PREREGISTRO_M1_13.md)` y `sha256(hipotesis_m1_13.py)`;
   - `ng.autotest_rapido()`: 120 casos, 0 fallos;
   - `m11.autotest_lado()`: 72 casos, 168 cortes, 0 fallos;
   - `autotest_ext()` nuevo de la medida extendida sobre los mismos grafos
     aleatorios deterministas de `autotest_lado` (semilla 20261229, `n = 2..7`,
     4 grafos por `n`, `ext` en `None`, `(2, "a")`, `(n, "z")`): esperado
     72 casos, 168 cortes, 0 fallos, comparando contra una referencia lenta
     por corte `(lam, cadena, lado, dc, firma, subtipo)` construida desde la
     SCC de `G − e` y los grados de `w` en `L`.
2. **Validación real del censo 149 contra el instrumento sellado.**
   - Los 149 paquetes cargados de las tres fuentes selladas tienen por familia
     30/29/90 y total 149; hay 110 activos (`n ≥ 2, m ≥ 2`: 30/27/53) y 39
     inactivos (`n = 1, m = 0`: 0/2/37).
   - Para cada paquete, el multiconjunto real `(lam, cadena, lado, dc, firma,
     subtipo)` de la medida rápida extendida coincide exactamente con el de
     `marco.cortes_de_paquete` (compuerta `Abs(2)`) descompuesto por el nodo
     perdido y su firma/subtipo. El total de cortes reales es 6,775 y
     coincide por familia con `residuo_lam2_dc.json > familias > <fam> >
     resumen` en `cortes`, `lam2`, `dc_1`, `dc_ge2`, `firmas`,
     `cortes_1_1_cadena_simetrica`, `cortes_1_1_2_ciclo`, `nodos_1_1`,
     `nodos_1_1_cadena_simetrica` y `nodos_1_1_2_ciclo` (totales esperados:
     `cortes = 6,775`, `lam2 = 5,891`, `dc_1 = 5,833`, `dc_ge2 = 58`,
     `nodos_1_1 = 1,139`, `cadena_simetrica = 1,097`, `2_ciclo = 42`).
   - Para los 57 paquetes de la muestra M1.4 se reproduce `nulo_grados.json >
     muestra` (campos `n`, `m`, `estrato`, `objetivo_swaps` y reales), los
     reales de `hipotesis_m1_11.json > diagnostico_por_paquete`; para los 14
     adicionales se reproduce `hipotesis_m1_10.json > nulo_seleccionado >
     paquetes > <pkg> > real`; la muestra M1.4 suma 4,183 cortes (T3 240,
     `wheels_29` 3,732, `pypi_90` 211), los 71 cubiertos suman 6,231 cortes y
     los 78 nuevos 544, total 6,775.
3. **Reproducción exacta del nulo M1.4/M1.11 en los 57 paquetes.** Con las
   mismas semillas y rewire, el nulo regenerado de los 57 paquetes reproduce
   exactamente:
   - por paquete de `nulo_grados.json > muestra`: `n`, `m`, `objetivo_swaps`,
     `swaps_aceptados_total`, `intentos_total`, `rechazos_total`,
     `rollbacks_total`, reales base, `cortes_nulo_medio`,
     `sin_cadena_nulo_medio`, `lam4_sin_cadena_nulo_medio`;
   - por ámbito `T3`, `wheels_29`, `pypi_90`, `agregado` de
     `nulo_grados.json > ambitos`: `real_muestra`, `sin_lam_menor_4` y todos
     los campos de `nulo > estadisticas` y `nulo > metricas` con
     `ng.resumir_ambito`;
   - por ámbito de `hipotesis_m1_11.json > nulo`: `real_lado` y las 64
     entradas de `side_por_replica` con sus 4 estratos y `F, R, B, N` exactos.
4. **Repetición exacta del nulo M1.10 en los 14 paquetes adicionales de
   `wheels_29`** (`hipotesis_m1_10.json > nulo_seleccionado > paquetes`):
   las 64 réplicas reproducen `series` (`cortes`, `lam2`, `lam4_con_cadena`,
   `lam4_sin_cadena`, `sin_cadena`, `sin_lam_lt4`) y los totales
   `swaps_aceptados_total`, `intentos_total`, `rechazos_total`,
   `rollbacks_total` de `real`.
5. **Reproducción exacta de M1.12 en los 71 paquetes cubiertos.** Para cada
   una de las 71 filas de `hipotesis_m1_12.json > por_paquete` se reproducen
   exactamente `p_lam2_real_exacta`, `p_lam2_nulo_medio_exacta`,
   `p_lam2_nulas_exactas` (64 valores) y `clase_propio_nulo`; y el contraste
   `5_p_lam2_wheels_29_completo` de M1.12 reproduce su `resumen` exacto.
6. **Consistencia interna del censo y de la descomposición.** En real y en
   todas las 149 × 64 réplicas:
   - `N_lam2 + N_long + N_sin = N_all`, `F_x + R_x + B_x = N_x`,
     `S_x = F_x − R_x`, `sin_lam_lt4 = 0`;
   - los 149 paquetes están presentes en cada réplica, con 30/29/90 por
     familia y 110 activos / 39 inactivos;
   - las seis categorías de `lam = 2` particionan exactamente el estrato
     `lam2` (`F,R,B,N` y total);
   - `N_lam4_con_cadena = met.lam4_con_cadena` y
     `N_lam4_sin_cadena = met.lam4_sin_cadena`, y la suma de ambos es el
     total de cortes con `lam = 4`;
   - los inactivos tienen `cortes = 0`, `N = 0`, sin swaps y `p = None`;
   - cualquier fallo o réplica incompleta aborta.

## Orden de salida y cierre

El JSON `hipotesis_m1_13.json` llevará, en orden fijo: metadatos
(`experimento`, `definicion`, `semilla_maestra`, `replicas`,
`entremezcla_swaps_por_arco`, `derivacion_semilla`, `p_valores`, `compuerta`,
`fuentes` con rutas relativas `_rel`), `preregistro`, `sha256_script`,
`validaciones` (integridad y autotests; validación real 149; reproducción
M1.4/M1.11; reproducción M1.10; reproducción M1.12; consistencia; cada una
con `fallos = 0`), `censo_149` (recuentos y resumen real por familia y
agregado), `por_paquete` (149 filas en orden `(familia, paquete)`),
`resumen_extremos`, `decomposicion_mecanica` (tablas reales y medias nulas),
`H_CENSO_149_POLARIDAD` (primario), `secundarios` (puntos 1–14) y
`veredictos` con el primario primero y los secundarios en orden. Cero rutas
absolutas en el JSON.

El script será determinista: dos ejecuciones consecutivas con
`PYTHONDONTWRITEBYTECODE=1 python3.14 -B` deben producir archivos idénticos
byte a byte (`cmp` RC 0). Sólo `int` y `Fraction` (cero `float` en lógica y
artefactos), cero red, cero reloj, cero rutas absolutas. No se moverán commits
anteriores ni la etiqueta `corte-m1-v1`; no habrá push ni depósito Zenodo. El
cierre actualizará `LEMA_PUENTE_FUENTE_SUMIDERO.md` y `LEEME.md`, regenerará
`MANIFIESTO.sha256` con `sellar.py --check` RC 0, dejará el árbol limpio y
cero `__pycache__` / `*.pyc`, y commiteará el cierre de M1.13. P1 y P2 siguen
siendo las dos únicas leyes empíricas; P3 y P5 son identidades; M1.13 es
censo, anatomía y conexión, no una ley nueva.
