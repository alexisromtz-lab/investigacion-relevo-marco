# Prerregistro M1.7 — cinco hipótesis pendientes y compuerta B

Este prerregistro se fija **antes** de ejecutar el nulo nuevo de M1.7 y antes de
crear `hipotesis_m1_7.py` / `hipotesis_m1_7.json`. Pertenece a
`investigacion-relevo-marco` y no debe confundirse con el archivo externo
`~/alexisromtz-lab/PREREGISTRO_M1_7.md` (allí se prerregistra `H_ESTRATO_L4S`
sobre `m17_estrato.json`, que no se toca ni se usa aquí).

## Reglas comunes

- Universo sellado: las tres familias de `marco.familias()` (`T3`, `wheels_29`,
  `pypi_90`) leídas en solo lectura; `wheels_29` tiene 29 paquetes y no incluye
  `torch`, `jinja2`, `litellm`, `anyio`, `click`, `pydantic` ni `typer`.
- Aritmética: solo `int` y `Fraction`; cero `float` en lógica y artefactos; los
  JSON externos con flotantes (incidencia) se cargan con `parse_float=str` y
  esos campos se tratan como texto o se ignoran.
- Nulo de grados reutilizado (protocolo M1.4): Maslov–Sneppen sobre la SCC
  mayor `L`, `R = 64`, `ENTREMEZCLA = 10` swaps aceptados por arco (`10*m` por
  réplica), lotes aceptados solo si el digrafo sigue siendo fuertemente conexo,
  PRNG splitmix64 con semilla `int.from_bytes(sha256("20261228|familia|paquete|replica")[:8], "big")`
  y los mismos tamaños de lote de `nulo_grados.py`. No se mezcla con el nulo de
  incidencia (`seed 20261222`, 100 réplicas).
- Nomenclatura: `2_ciclo` y `cadena_simetrica`, nunca `hairpin`; `(1,1)` no es
  sinónimo de 2-ciclo/tangente; P3/P5 son identidades; P1 y P2 son las únicas
  leyes empíricas.
- Convención numérica: truncamiento a 6 decimales al imprimir (`d6`), recortes
  exactos `Fraction` en los contrastes; p-valores Monte Carlo exactos
  `(1 + #{...})/(R + 1)` con el `R` de cada prueba.
- Validación obligatoria antes de veredictos: el camino rápido de puentes debe
  reproducir `cortes_de_paquete` en todos los grafos reales usados y los
  recuentos de M1.7 deben reproducir los sellados M1.4/M1.6 y
  `umbral_relativo.json`; si algo no coincide, el script aborta RC 1.

---

## (1) H_SIGNATURE_M corregida — validación estructural exacta

**Enunciado.** Para cada uno de los 29 paquetes de `wheels_29`, la matriz de
incidencia `M_ij = #{w ∈ L_A : pred(w)=i, succ(w)=j}` cuenta **nodos hoja**
(`indeg=outdeg=1` y `base\w` fuertemente conexa), no arcos. Las cadenas
simétricas por paquete son `Σ_{x≠y} M_xy = chains`, los 2-ciclos son
`tr(M) = pure2`, y `leaves = chains + pure2 = tr(M) + Σ_{x≠y} M_xy`.
Cada hoja admite dos arcos puente, por lo que los cortes `(1,1)` son
`2 × nodos (1,1)` y se separan por subtipo `cadena_simetrica` / `2_ciclo`.

**Prueba.** Cruce determinista, no probabilístico, entre
`residuo_lam2_dc.json` (sellado M1.6) y
`geometria_incidencia_resultado.json` (`reales_por_paquete.<pkg>.M`, solo
lectura), para los 29 paquetes. Se exige por paquete:

1. `leaves = nodos_1_1 = chains + pure2 = tr(M) + Σoffdiag M`;
2. `chains = nodos_1_1_cadena_simetrica = Σ_{x≠y} M_xy`;
3. `pure2 = nodos_1_1_2_ciclo = tr(M)`;
4. `firmas.1_1 = 2*leaves`, `firmas.1_mayor = in1 - leaves`,
   `firmas.mayor_1 = out1 - leaves`, `in1 + out1 = dc_1`, y
   `firmas.mayor_mayor = 0`;
5. `M_entries`, `max_diag`, `max_secante` y `pairs_pure2` coinciden sección a
   sección con la incidencia;
6. controles nominales: `stripe` tiene 187 hojas/cadenas y 0 `pure2`
   (`max_secante = 17`), `qdrant-client` tiene 10 hojas, 0 cadenas, 10 `pure2`
   (`max_diag = 10`, tangentes); globalmente `leaves = 967`, `chains = 946`,
   `pure2 = 21`.

**Veredicto.** `VALIDADA` si y solo si 29/29 paquetes cumplen los seis bloques
con 0 discrepancias. Cualquier discrepancia es falsador duro (`FALSADA`) y
aborta el cierre. No es ley empírica: es una identidad estructural de conteo.

---

## (2) H_6_NOFORZADOS — los seis `2_ciclo` no forzados por estrella

**Enunciado.** En `wheels_29`, los seis nodos `2_ciclo` no forzados por estrella
según M1.6 son:
`huggingface_hub` 3 (`_commit_api`, `hf_api`, `utils`), `cohere` 1
(`cohere.client`), `dagster` 1 (`_core.definitions.asset_selection`), `mlflow` 1
(`utils.databricks_utils`). ¿Produce el nulo de grados preservados, que conserva
`(in,out)` de cada nodo de `L`, un número parecido de hojas `2_ciclo`, o los seis
exceden lo que los grados permiten?

**Diseño.** Nulo de grados del protocolo común (`R=64`, semilla maestra
`20261228`, derivación por `familia|paquete|replica`, mismo `rewire`) sobre los
cuatro paquetes `cohere`, `dagster`, `huggingface_hub`, `mlflow` de `wheels_29`.
Para `cohere`, `dagster`, `mlflow` se exige reproducir exactamente el nulo
sellado de M1.4 (`nulo_grados.json`, mismos grafos de `L` y mismas semillas);
`huggingface_hub` no estaba en la muestra M1.4 y se añade con la misma
derivación. En cada grafo real y en cada réplica se cuenta:

- `pure2_pkg`: nodos `w` de `L` con `indeg(w)=outdeg(w)=1`, `pred(w)=succ(w)`
  y `L\\w` fuertemente conexa (equivalente al número de hojas `2_ciclo`; en
  estos cuatro paquetes `n_L >= 11`, donde la condición de hoja es automática
  para `indeg=outdeg=1` con `pred=succ`; en real debe dar 1, 1, 3, 1 y total 6,
  y validarse contra `residuo_lam2_dc.json`, y `2*pure2_pkg` debe igualar los
  cortes `λ=2, dc=1` de subtipo `2_ciclo`);
- `persistencia` por cada uno de los 6 nodos objetivo nombrados: si en la
  réplica sigue siendo `2_ciclo` (`pred=succ`) y si además conserva el mismo
  hub nominal;
- recuentos de cortes por paquete/replica para validar el nulo M1.4.

**Estadístico primario.** `T = Σ_{4 paquetes} pure2_pkg` por réplica (se
linealizan las réplicas por el mismo índice `r=0..63` en los cuatro paquetes);
real observado `T_real = 6`. Se contrasta contra las 64 réplicas con
`p_ge = (1 + #{r: T_r >= T_real})/65` y `p_le = (1 + #{r: T_r <= T_real})/65`,
media, mediana inferior, mínimo y máximo. Secundarios: mismos contrastes por
paquete (`T_pkg` con real 1,1,3,1) y persistencia de los 6 nodos (número de
réplicas y fracción exacta `/64`).

**Veredicto.**

- `EXCESO_NO_EXPLICADO_POR_GRADOS` / `NO_FORZADO` si `p_ge = 1/65` (las 64
  réplicas quedan por debajo del total real) y la media nula es menor que 6;
- `DEFICIT_RESPECTO_AL_NULO` si `p_le = 1/65` y la media nula es mayor que 6;
- `COMPATIBLE_CON_GRADOS` en cualquier otro caso (el nulo alcanza o supera el
  total real, o no hay separación al nivel mínimo exacto `1/65`).

Sin prueba de dos colas; los dos signos se reportan por separado.

---

## (3) H_DC2_FAMILIA — `dc≥2` como artefacto de paquete pequeño/PyPI

**Enunciado.** M1.6 ya refuta la afirmación literal «solo PyPI pequeño»:
`dc≥2` existe en `T3` (21), `wheels_29` (9) y `pypi_90` (28). Se prerregistra
la prueba correcta de asociación con el tamaño por familia: si `dc≥2` fuese un
artefacto de paquetes pequeños, la fracción `dc_ge2 / lam2` decrecería con
`base_n = n_L` en cada familia.

**Universo y variables.** Paquetes de cada familia con `lam2 > 0` en
`residuo_lam2_dc.json` (T3: 30; wheels_29: 27; pypi_90: 51; los paquetes sin
`λ=2` quedan fuera porque la fracción no está definida). Por paquete:
`x = base_n` (`n_L` sellado, entero positivo) y `y = dc_ge2 / lam2` (fracción
exacta reducida). En empates se usan rangos medios exactos (`Fraction`).

**Estadístico primario.** Correlación de Spearman exacta `rho_s` por familia
entre `x` e `y`, calculada como correlación de Pearson exacta de los vectores
de rangos: `rho_s = N / sqrt(D)` con `N, D ∈ Fraction`, `D > 0` (con empates
en `y`, `rho_s` no es en general un `Fraction`; se conserva la representación
algebraica exacta `(N, D)` y toda comparación se hace por signo y cuadrados
exactos; el decimal `d6` se obtiene por raíz entera truncada). Signo predicho
por la hipótesis de artefacto de talla: `rho_s < 0`. Prueba de permutación
Monte Carlo con `R=4096` permutaciones uniformes del vector de rangos de `y`
(Fisher–Yates descendente `i = n-1..1`, `j = rng.below(i+1)`, con splitmix64;
semilla por familia
`sha256("20261229|H_DC2_FAMILIA|<familia>")[:8]` big-endian), recomputando
`rho_s` con los mismos rangos de `x` y comparando exactamente. `p_le = (1 + #{rho_perm <= rho_obs})/(R+1)`;
se reportan también `p_ge` y dos colas. Nivel de significación exacto
prefijado: `1/100`.

**Veredicto.**

- en una familia hay `ASOCIACION_NEGATIVA_SIGNIFICATIVA` si `rho_s < 0` y
  `p_le <= 1/100`;
- la hipótesis de artefacto universal de talla/PyPI se
  `RECHAZA` si **alguna** familia tiene `rho_s >= 0` o `p_le > 1/100`;
- se `NO_RECHAZA` (compatible con asociación negativa en las tres familias) si
  las tres familias son `ASOCIACION_NEGATIVA_SIGNIFICATIVA`. Compatibilidad no
  prueba causalidad; se reportan `rho_s`, `p_le` y tamaños por familia, así
  como la lista descriptiva de paquetes con `dc_ge2 > 0` y su `base_n`
  (incluidos los de talla grande, si los hay).

---

## (4) H_ABS2_NULO — promoción de bloques unitarios bajo `Abs(2)`

**Enunciado.** En el corpus real, la promoción `1 → 2` bajo `Abs(2)` (un corte
tiene un bloque interno de `L-e` de tamaño 1, es decir, `1 ∈ perfil` de
`desglose`) ocurre en `6,757/6,775 = 99.73 %` de los cortes
(`umbral_relativo.json > diagnostico_Abs2`, validado por familia: T3
403/408, pypi_90 581/587, wheels_29 5,773/5,780). ¿El nulo de grados
preservados de M1.4 produce también ~99.73 %, lo que sería artefacto forzado por
grados, o produce menos, lo que indicaría selección?

**Diseño.** Sobre la muestra estratificada M1.4 de 57 paquetes y sus 64
réplicas se mide, para cada corte fuerte `(u,v)` de cada grafo nulo, si la
descomposición en SCC de `L-(u,v)` contiene algún bloque de tamaño 1
(`unit_int = 1`), con el mismo camino rápido validado contra `cortes_de_paquete`
(y contra `desglose` en los grafos reales). Se recalcula el real de la muestra
M1.4 y se valida el corpus completo contra `umbral_relativo.json` (incluido
`6757/6775`).

**Estadístico primario.** Por réplica `r`, `tasa_r = (Σ_paquetes unit_int)/(Σ_paquetes cortes)`
con el mismo índice de réplica en los 57 paquetes (se reportan también tasas
por familia y el cociente real de muestra). Sea `tasa_real` la tasa de la
muestra M1.4. Se calcula la distribución de las 64 `tasa_r`, su media/mediana,
`p_ge = (1 + #{r: tasa_r >= tasa_real})/65` y
`p_le = (1 + #{r: tasa_r <= tasa_real})/65`.

**Veredicto.** Con `mediana_nula` = mediana inferior (`orden[(R-1)//2]`) y
margen material prefijado de 1 punto porcentual (`1/100`):

- `SELECCION` si `p_ge = 1/65` y `tasa_real - mediana_nula > 1/100`;
- `FORZADA_POR_GRADOS` si `mediana_nula >= tasa_real - 1/100` (el nulo
  reproduce la promoción dentro de 1 pp, o la supera);
- `MIXTO` en el resto (se reportan todos los valores).

---

## (5) H_LAMBDA4_CON — separación de `λ=4 con cadena` y `λ=4 sin cadena`

**Enunciado original y aclaración de ámbitos.** Se separa `λ=4 con cadena` de
`λ=4 sin cadena` en el nulo de grados. Los valores citados en la motivación
(`con/cortes` real 0.73 % vs nulo 2.34 %, `sin/cortes` 1.25 % vs 1.34 %)
corresponden al control de cola pesada top-5 (`control_cola_pesada.json`), no
al agregado M1.4; en el agregado M1.4 sellado los valores son con: 47/4183 =
1.1235 % vs media nula 1.7543 %, sin: 19/4183 = 0.4542 % vs 0.9814 %. Para no
elegir ámbito a conveniencia se prerregistran **ámbito primario M1.4** (muestra
estratificada de 57 paquetes; el mismo nulo M1.4 se reproduce con idéntica
derivación y se valida exactamente contra `nulo_grados.json` antes de usarlo)
y **ámbito secundario control_top5** (resumen sellado M1.5, sin nulo nuevo).
Se refina
`H_DIAMANTE_DAG` preguntando si la supresión se concentra en `con cadena` o si
es un déficit general de `λ=4`, y si depende del ámbito.

**Estadísticos (ámbito primario M1.4).** Por réplica `r` se agregan
`C_r = Σ lam4_con_cadena`, `S_r = Σ lam4_sin_cadena`, `N_r = Σ cortes` sobre los
57 paquetes; reales `C=47`, `S=19`, `N=4183`.

- Tasas por subtipo: `tasa_con_r = C_r/N_r`, `tasa_sin_r = S_r/N_r`; reales
  `tasa_con = C/N`, `tasa_sin = S/N`. `p_le` y `p_ge` exactos por subtipo.
- Factores de supresión (nulo medio / real):
  `sup_con = (media_r C_r/N_r)/(C/N)` y análogo `sup_sin`; razón
  `R_cs = sup_con / sup_sin` (exacta como `Fraction`).
- Estadístico condicional entre `λ=4`: `q4 = C/(C+S)` real frente a
  `q4_r = C_r/(C_r+S_r)` en las réplicas con `C_r+S_r > 0` (si alguna tuviera
  denominador 0 se excluye y se reporta `R_eff`). `p_le(q4)` pequeño indica
  déficit relativo de `con cadena` entre los `λ=4`; `p_ge(q4)` pequeño indica
  exceso relativo de `con cadena`.

**Veredicto por ámbito.** `SUPRESION_CONCENTRADA_EN_CON` si `R_cs > 1`
(`sup_con > sup_sin`) y `p_le(con) = 1/65`; si `R_cs <= 1` se
`RECHAZA` esa concentración en el ámbito. El estadístico `q4` se reporta como
contraste condicional complementario (sin inventar un nivel distinto). En
`control_top5` secundario se usan los campos sellados de
`control_cola_pesada.json` (`metricas.tasa_lam4_con_cadena`,
`metricas.tasa_lam4_sin_cadena`, sus `p_le` y medias nulas; se convierten los
decimales reportados a `Fraction` exacta de su texto, sin calcular flotantes).
La hipótesis se considera global solo si se cumple en el ámbito primario M1.4 y
en el secundario top5; si difieren se declara `DEPENDIENTE_DEL_AMBITO` y se
dice explícitamente que la supresión concentrada en `con cadena` no es
universal.

---

## Compuerta B — nulo de firma para asimetría (condicional)

**Condición de apertura, fijada antes de ver resultados.**

`B` se ejecuta **solo si** `(2)` o `(3)` muestran que la estructura no queda
forzada por grados/talla:

- `H_6_NOFORZADOS` da veredicto `NO_FORZADO` (`p_ge = 1/65` y media nula < 6),
  **o**
- `H_DC2_FAMILIA` da veredicto `RECHAZA` el artefacto universal de talla
  (alguna familia con `rho_s >= 0` o `p_le > 1/100`).

Si ambos dan `COMPATIBLE_CON_GRADOS`/`DEFICIT` y `NO_RECHAZA` (compatible con
talla), o si `(2)` y `(3)` no arrojan señal más allá de grados/tamaño, `B`
queda **NO EJECUTADO** y se registra el motivo; no se calcula ningún estadístico
de asimetría.

**Diseño si se abre.** Se usa el mismo nulo de grados M1.4 ya calculado sobre
los 57 paquetes (`R=64`, semilla `20261228`), sin nulo nuevo. Para cada corte
`λ=2` con `dc=1` de cada grafo real/nulo se clasifica la firma `(in,out)` del
nodo perdido `w` en `L` (`pred(w), succ(w)`) en `(1,1)`, `(1,>1)`, `(>1,1)`,
`(>1,>1)` (esta última debe ser 0), agregando por réplica sobre los 57
paquetes. Estadístico primario de asimetría:
`D = #(1,>1) - #(>1,1)`; secundarios: total asimétrico
`A = #(1,>1) + #(>1,1)` y los cuatro recuentos. Se contrasta el `D` real de la
muestra contra las 64 réplicas con `p_le` y `p_ge` exactos; se reporta también
por familia. Veredicto: `ASIMETRIA_NO_FORZADA_POR_GRADOS` si el `D` real queda
fuera de las 64 réplicas nulas (`p_le = 1/65` o `p_ge = 1/65`), y
`COMPATIBLE_CON_GRADOS` en otro caso; `A` se reporta como control secundario.

---

## Orden de salida y cierre

El JSON `hipotesis_m1_7.json` llevará `veredictos` en el orden fijo
`1 H_SIGNATURE_M`, `2 H_6_NOFORZADOS`, `3 H_DC2_FAMILIA`, `4 H_ABS2_NULO`,
`5 H_LAMBDA4_CON`, más `B` con `ejecutado` booleano, validaciones cruzadas,
recuentos exactos, fuentes relativas (`_rel`), `sha256_script` y cero rutas
absolutas. El script será determinista: dos ejecuciones consecutivas con
`PYTHONDONTWRITEBYTECODE=1 python3.14 -B` deben producir archivos idénticos
(`cmp` RC 0). El cierre actualizará `LEMA_PUENTE_FUENTE_SUMIDERO.md` y
`LEEME.md`, regenerará `MANIFIESTO.sha256` con `sellar.py --check` RC 0 y
commiteará sin mover commits anteriores, sin push y sin Zenodo.
