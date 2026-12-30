# investigacion-relevo-marco — corte M1 (marco, invariantes y umbral)

Cuarto corte de la línea de relevo. No mide una familia nueva de software: ordena lo
que la línea ya midió. Concretamente:

1. Demuestra y certifica el **lema del puente** (`fuente = [v]`, `sumidero = [u]`,
   únicos) para todo digrafo, y con ello **reclasifica P3 y P5**: no son hallazgos
   sobre software, son identidades. Quedan **P1 y P2 como las dos únicas leyes
   empíricas** de `H_ABANICO` sobre el grafo T3 sellado (M1.15 las falsa en la
   variante solo-valor; ver la nota al final del resumen de veredictos).
2. Convierte la frase "T2 destruye el 96.6 % del relevo" en un experimento con
   compuerta parametrizable (`|C| ≥ k` y `|C| ≥ ⌈τ·|L|⌉`) y mide si la destrucción
   sobrevive al mover el umbral, o si era toda del umbral.

- Estado: **publicado y depositado** (2026-12-29) como corte propio con tag
  `corte-m1-v1` intacto en `9523ed7`: repositorio
  https://github.com/alexisromtz-lab/investigacion-relevo-marco, DOI de versión
  `10.5281/zenodo.25775024` (concepto `10.5281/zenodo.25775023`), archivo
  `investigacion-relevo-marco-v1.0.0.tar.gz` (sellado `90e7f8b`). El `.zenodo.json`
  de `~/investigacion-relevo-t3` sigue `PREPARADO` / `NO DEPOSITADO`.
- El tag `corte-m1-v1` apunta al sello `9523ed7` (16 archivos). Encima van catorce
  addendas sin tocar datos ni el tag: **M1.1**, sólo documental (`CONTRATO_CLI.md` y dos
  precisiones: mínimo de `λ` en P2 y truncado de `d2`), **M1.2**, un control nuevo
  sobre los mismos 6,775 cortes (`control_lam4.py`: dónde aparece `λ = 4`), **M1.3**,
  el teorema que explica ese control (`teorema_diamante.py`: `λ ≥ 4` es obligación, no
  regularidad), **M1.4**, la anatomía de los 47 cortes `λ = 4` sin cadena
  (`anatomia_lam4.py`) y el nulo de grados preservados (`nulo_grados.py`) que cierra la
  pregunta abierta de `LEMA` §5.1: el enriquecimiento de `λ = 4` entre cortes sin
  cadena queda **por debajo** del nulo de grados (`P(≤) = 1/65` en T3, wheels, PyPI y
  total), no es señal arquitectónica positiva; sólo P1 (`λ = 2`) deja un residuo real
  de 4–6 puntos sobre el nulo. **M1.5** añade el control de cola pesada
  (`control_cola_pesada.py`: los 5 paquetes de wheels con más cortes sin cadena,
  1,908 cortes, mismo nulo; P1 sobrevive en el agregado top-5, el déficit de
  `λ = 4` sin cadena se sostiene débil y la tasa sin cadena de P2 supera al nulo en la
  cola pesada) y el cruce de P1 con las 344 hojas de Pestaña 7
  (`cruce_p1_hojas.py`: 507 arcos hoja confirmados en grafo sellado, 8.60 % del
  `λ = 2` del corpus; el residuo de P1 no se agota en las hojas). **M1.6** descompone
  los 5,891 cortes `λ = 2` por `dc` y firma `(in, out)` del nodo perdido
  (`residuo_lam2_dc.py`: `dc = 1` domina en wheels_29 con 99.82 %; en el top-5 las
  263 hojas `(1,1)` son todas `cadena_simetrica`, 0 `2_ciclo`), reconcilia los 13
  enlaces `2_cycle` de Pestaña 7 con los 21 nodos `2_ciclo` de wheels_29 (15 forzados
  por estrella, 6 no forzados; 2 pares completos de `huggingface_hub` coinciden) y
  valida exactamente la correspondencia `tr(M) = pure2 = 21`,
  `Σ_{i≠j} M_ij = chains = 946`, `leaves = 967` con la pestaña de incidencia.
  **M1.7** (`PREREGISTRO_M1_7.md`, `hipotesis_m1_7.py`) contrasta en orden fijo las
  cinco hipótesis pendientes y la compuerta B: `H_SIGNATURE_M` `VALIDADA` (29/29
  paquetes, identidad estructural); `H_6_NOFORZADOS` `NO_FORZADO` (`T = 6` real,
  media nula 1.8125, `p_ge = 1/65`); `H_DC2_FAMILIA` `RECHAZA` el artefacto universal
  de talla (`wheels_29` `rho = +0.209609`, `p_le = 3505/4097`); `H_ABS2_NULO`
  `FORZADA_POR_GRADOS` (muestra real 99.760937 %, mediana nula 99.9037 %);
  `H_LAMBDA4_CON` `DEPENDIENTE_DEL_AMBITO` (`RECHAZA` en M1.4, concentrado en `con`
  en el top-5); y la compuerta B abierta da `ASIMETRIA_NO_FORZADA_POR_GRADOS`
  (`D = -809` real frente a nulo medio -695.046875, `p_le = 1/65`). **M1.8**
  (`PREREGISTRO_M1_8.md`, `hipotesis_m1_8.py`) contrasta el residuo doble de M1.7
  sobre los 39 paquetes libres de M1.4 con el mismo nulo de grados validado
  exactamente contra `nulo_grados.json` y H6: `H_PURE2_M14` `COMPATIBLE_CON_GRADOS`
  (`T = 9` real, media nula 8.703125, `p_ge = 31/65`), `H_RESIDUO_LAM2_M14`
  `COMPATIBLE_CON_GRADOS` (`T = 10` real, media nula 3.65625, `p_ge = 2/65`),
  `H_RESIDUO_PURE2` `COMPATIBLE_CON_GRADOS` (`J = 28` real, media nula 21.0625,
  `p_ge = 9/65`) y solape de paquetes `SOLAPE_NO_EXCESIVO` (`O = 2`,
  `P = 2962/9139`): ni el exceso de `pure2` ni el residuo `λ = 2` sin bloque
  unitario superan el umbral `1/65`, y no se concentran en los mismos paquetes.
  **M1.9** (`PREREGISTRO_M1_9.md`, `hipotesis_m1_9.py`) proyecta la compuerta B al
  par exacto de grados `(in, out)` del nodo perdido en `λ = 2, dc = 1`, con niveles
  `L_e`, desequilibrio `D_e`, exceso total `E`, asimetría ponderada `W` y mezcla
  `Q = Σ_p D_p²` sobre el mismo nulo validado exactamente contra `nulo_grados.json`,
  H6 y la compuerta B: `H_B_EXCESO` `EXCESO_DE_GRADO_NO_FORZADO_POR_GRADOS`
  (`E = 6,084` real, media nula `4,837.28125`, `p_ge = 1/65`),
  `H_B_ASIM_PONDERADA` `ASIMETRIA_PONDERADA_NO_FORZADA_POR_GRADOS` (`W = -722` real,
  media nula `-448.28125`, `p_le = 1/65`; `D_{e=1}` extremo `p_le = 1/65`,
  `D_{e≥2}` compatible `p_le = 4/65`) y `H_B_MEZCLA`
  `MEZCLA_CONCENTRADA_NO_FORZADA_POR_GRADOS` (`Q = 736,823` real, media nula
  `538,161.453125`, `p_ge = 1/65`); la señal se concentra en wheels_29.
  **M1.10** (`PREREGISTRO_M1_10.md`, `hipotesis_m1_10.py`) cierra la laguna de
  selección de M1.5/M1.7 con un nulo de grados emparejado por selección: corre el
  mismo nulo sobre los 14 paquetes de wheels_29 excluidos de M1.4, reproduce
  exactamente los resúmenes sellados de M1.5 sobre el top-5 fijo y, en cada
  réplica, reordena los 14 por `(-sin_cadena, -cortes, paquete)` para seleccionar
  un top-5 `T_r` (sólo 44/64 réplicas coinciden en conjunto con `T_obs`, 3 en
  orden). El déficit de `λ = 4 con cadena` persiste
  (`DEFICIT_LAMBDA4_CON_NO_EXPLICADO_POR_SELECCION`: real `7/954 = 0.007337`,
  media nula seleccionada `0.023561`, rango `[0.016341, 0.038797]`, `p_le = 1/65`);
  `q4` sigue concentrado en `con` (`p_le = 1/65`), `R_cs_sel = 2.940847`
  (`SUPRESION_CONCENTRADA_EN_CON_SOSTENIDA`). En cambio la tasa sin cadena de P2
  deja de ser extrema bajo selección (media `0.071386`, `p_ge = 2/65`,
  `COMPATIBLE_CON_SELECCION`), `λ = 4 sin cadena` y su enriquecimiento son
  compatibles, y P1 (`λ = 2`) mantiene el exceso (`p_ge = 1/65`). La selección
  condicional explica la cola de P2, no el déficit de `λ = 4 con cadena`.
  **M1.13** (`PREREGISTRO_M1_13.md`, `hipotesis_m1_13.py`) completa el censo:
  corre el nulo de grados+lado sobre los **149** paquetes sellados (`T3` 30,
  `wheels_29` 29, `pypi_90` 90; `149 × 64 = 9,536` réplicas; los 39 inactivos
  `n = 1, m = 0` aportan `N = 0` sin abortar), reproduce exactos los 6,775
  cortes reales y los nulos M1.4/M1.11 (57 paquetes), M1.10 (14) y M1.12 (71).
  El primario `H_CENSO_149_POLARIDAD` da `COMPATIBLE_CON_GRADOS` (`p_lam2 =
  −479/5891 = −0.081310`, media nula `−0.073993`, rango `[−0.083104,
  −0.066472]`, `p_le = 3/65`); la señal `wheels_29` sigue siendo
  `POLARIDAD_MAS_RETURN_QUE_GRADOS` (`p_le = 1/65`), y en el censo completo
  `sin cadena` (`49/71`) y `λ ≥ 3 con cadena` (`118/529`) son
  `POLARIDAD_MAS_FORWARD_QUE_GRADOS` (`p_ge = 1/65`), mientras `λ = 4` con y
  sin cadena son compatibles. La anatomía de `λ = 2` es identidad mecánica
  exacta en los 149 y en las 9,536 réplicas (0 violaciones, desviación 0): los
  pares `(1,1)` se balancean, `(1, >1)` sólo es `forward`, `(>1, 1)` sólo
  `return` y `B` sólo aparece en `dc ≥ 2`; la cota `λ = 4 ⇒ dc ≥ 3` se sostiene
  en real (123 cortes) y en el nulo (13,448 cortes `λ = 4`, 0 violaciones). No
  es ley empírica nueva: P1 y P2 siguen siendo las dos únicas.
  **M1.15** (`PREREGISTRO_M1_15.md`, commit `d1b25b3`) re-extrae T3 sin aristas
  solo-tipo (`extraer_t3_valor.py` → `grafos_t3_valor.json`; `hipotesis_m1_15.py`
  → `hipotesis_m1_15.json`): mismas 30 unidades y 4,486 nodos, 10,039 aristas
  selladas → 7,983 aristas de valor (79.52 %) y 2,056 solo-tipo (329 mixtas);
  autotests 27/27 y validaciones 0 fallos, incluida la reproducción exacta de
  los 408 cortes de antes. El estado después tiene 194 cortes (destino de los
  408: 87 iguales, 61 cambian, 260 ausentes, 46 nuevos), 13 paquetes pierden
  `|L| ≥ 2`, `L_max` baja de 144 a 61 y `scc_ge2` de 65 a 41. En la vista fija
  30 (primaria): **P1 `FALSADA`** (`λ = 2`: 146/194 = 73/97 = 75.25 %, fuera de
  80–90 %; la cola pesada sí se cumple, `λ_max = 27`), **P2 `FALSADA`** (sin
  cadena 17/194 = 8.76 %, fuera de 4–7 %; `λ ≥ 4` se cumple, mínimo 4) y
  `veredicto_global = T3_CAMBIA_CON_LEY_FALSADA`; la vista viva secundaria (17
  paquetes, 194 cortes) da los mismos veredictos. Es un hallazgo negativo de
  robustez bajo extracción solo-valor: se documenta tal cual, no se promueve
  ley nueva y se aplica la regla de parada (corrida oficial única; sin ajustar
  umbrales, definiciones, clasificación ni abrir variantes).
  **M2 OOS** (`PREREGISTRO_M2_OOS.md`, commit `e99e817`) prueba fuera de
  muestra P1 y P2 sobre los 9 paquetes retenidos de `estados65` que no están en
  ninguno de los tres corpus sellados (`urllib3`, `click`, `flask`, `werkzeug`,
  `requests`, `poetry`, `pydantic`, `rich`, `textual`), con nodos y aristas
  intra-paquete, compuerta `Abs(2)`, primario `G_all` (`import`+`deferred`+
  `type`) y secundario `G_valor` (`import`+`deferred`). Validaciones 0 fallos
  (integridad, muestra, grafo bien formado, guarda del lema 182/182 en `G_all`
  y 133/133 en `G_valor`, P2 estructural, determinismo). Primario `G_all`: 725
  nodos, 2,229 aristas, 182 cortes; **P1 `FALSADA`** (`λ = 2`: 141/182 = 77.47 %
  fuera de 80–90 %, `λ_max = 14`, sin cola > 20); **P2 `FALSADA`** (sin cadena
  15/182 = 8.24 % fuera de 4–7 %; `λ ≥ 4` se cumple, mínimo 4); global
  `NINGUNA_SOBREVIVE`. Secundario `G_valor`: 2,009 aristas, 133 cortes; **P1
  `FALSADA`** (85/133 = 63.90 %, `λ_max = 18`), **P2 `FALSADA`** (17/133 =
  12.78 %, mínimo 4); global `NINGUNA_SOBREVIVE`. Es un resultado negativo fuera
  de muestra que no cambia el estado de P1/P2 en T3 ni en M1.15, no declara ley
  nueva y no abre variantes; además, la extracción de `estados65` no es byte a
  byte comparable con la de T3 (incluye docs/tests/ejemplos; el filtro conserva
  sólo nodos y aristas del paquete). Corrida oficial única y regla de parada
  aplicadas.
  **CLI de fragilidad** (contrato M1.1, `CONTRATO_CLI.md`) se implementa en
  `cli_fragilidad.py` → `cli_fragilidad.json`: P1 y P2 con su valor observado y
  denominador, T2/`relay` fuera y la guarda *fail-closed* del lema del puente
  siempre activa. Sobre los 6,775 cortes sellados: T3 `λ = 2` 330/408 = 80.88 %,
  sin cadena 23/408 = 5.63 %, mínimo `λ = 5`, guarda 408/408; wheels_29
  5,074/5,780 = 87.78 %, sin cadena 300/5,780 = 5.19 %, mínimo `λ = 4`, guarda
  5,780/5,780; pypi_90 487/587 = 82.96 %, sin cadena 32/587 = 5.45 %, mínimo
  `λ = 4`, guarda 587/587; total 5,891/6,775 = 86.95 %, sin cadena 355/6,775 =
  5.23 %, `λ_max = 2051`, guarda 6,775/6,775 con 0 fallos. P1 y P2 `CUMPLE` en
  las tres familias y en el total; `λ ≥ 4` es teorema y se reporta sólo como
  mínimo observado. Validaciones 0 fallos y salida determinista byte a byte.
  **M3 theta** (`PREREGISTRO_M3_THETA.md`, commit `61c71df`) estudia la reducción
  transitiva `H` de `D = Cond(L − e)`, el exceso `μ = |E(H)| − (λ − 1)` y la
  familia theta (`μ = 1`) sobre los 149 paquetes / 6,775 cortes sellados;
  validaciones 0 fallos (integridad, reproducción 75,094 campos sin
  discrepancias, guarda 6,775/6,775, teorema `μ` 6,775/6,775, autotests 5/5,
  determinismo). Resultado oficial de corrida única: 96 theta en 355 no-cadena
  (`96/355 = 27.04 %`); por familia `T3` 8/23 = 34.78 %, `wheels_29` 79/300 =
  26.33 %, `pypi_90` 9/32 = 28.12 %; restringido a `λ ≥ 5`, 49/308 = 15.90 %.
  Las tres hipótesis quedan falsadas (`NO_DOMINA_THETA`,
  `NO_DOMINA_EN_NINGUNA`, `NO_DOMINA_THETA`); no se declara ley nueva, no se
  reabre M1.15 ni M2 OOS y no se abre variante. Detalle en `NOTA_M3_THETA.md`.
  **M4 ancho** (`PREREGISTRO_M4_ANCHO.md`, commit `d535f1e`) estudia el ancho
  `w(P)` del poset de alcanzabilidad de `D = Cond(L − e)` en los mismos 149
  paquetes / 6,775 cortes; validaciones 0 fallos (integridad, reproducción
  75,094 campos sin discrepancias, coherencia M3 355 cortes / 1,420 campos,
  guarda 6,775/6,775, identidades y certificados de ancho 355, autotests 7/7,
  determinismo). Resultado oficial de corrida única: en los 355 cortes
  no-cadena, `w = 2` en 96 (`96/355 = 27.04 %`), `w_max = 1,134`, por familia
  `T3` 8/23 = 34.78 %, `wheels_29` 79/300 = 26.33 %, `pypi_90` 9/32 = 28.12 %;
  en los 259 cortes con `μ ≥ 2`, `w = 2` en 0. Las tres hipótesis quedan
  falsadas (`NO_DOMINA_ANCHO2`, `NO_DOMINA_EN_NINGUNA`, `NO_DOMINA_ANCHO2`); no
  se declara ley nueva y no se abre variante. Detalle en `NOTA_M4_ANCHO.md`.
  **M5 cota** (`PREREGISTRO_M5_COTA.md`, commit `20c32e3`) demuestra la cota
  general `w(P(H)) ≤ μ(H) + 1` para todo DAG finito simple con fuente y
  sumidero únicos (Proposición 1) y contrasta la caracterización de igualdad
  `w = μ + 1 ⇔ P(H) ∈ E_M5` (C5-E) sobre los mismos 149 paquetes / 6,775 cortes
  y en la enumeración exhaustiva de DAGs válidos `1 ≤ n ≤ 5`; validaciones 0
  fallos (integridad, reproducción 75,094 campos sin discrepancias, coherencia
  M3 y M4 355 cortes / 1,420 campos cada una, guarda 6,775/6,775, identidades
  `μ = μ_out = μ_in` 6,775/6,775, autotests 10/10, determinismo). Resultado
  oficial de corrida única: `C5_CORPUS = IDENTIDAD_VERIFICADA` (6,775/6,775, 0
  violaciones, `holgura_min = 0`, `holgura_max = 1,114`, `w_max = 1,134`,
  `μ_max = 2,247`); `C5_DAGS_N5 = SIN_CONTRAEJEMPLO` (10,831 DAGs válidos, 0
  violaciones); `C5_E_DAGS_N5 = CONFIRMADA` (10,831/10,831); `C5_E_CORPUS =
  REFUTADA` (6,747 igualdades, 6,746 en `E_M5`, 6,774 aciertos, 0 falsos
  positivos, 1 falso negativo: el testigo `T3:nest:packages/common:index.ts→
  pipes/index.ts`, `λ = 17`, `μ = 9`, `w = 10`, `δ = 0`, `P ∉ E_M5`). La
  dirección `P ∈ E_M5 ⇒ δ = 0` queda demostrada (Proposición 2); `E_M5` no se
  modifica tras ver los datos, no se abre variante ad hoc y no se declara ley
  empírica nueva. Detalle en `NOTA_M5_COTA.md`.
  **M6 holgura** (`PREREGISTRO_M6_HOLGURA.md`, commit `64a774e`) demuestra la
  descomposición exacta `δ = δ_arb + κ` con `L*(H) = n − ν_T(H)`,
  `δ_arb = μ + 1 − L*` y `κ = ν_C − ν_T` (T6.1), la caracterización
  `δ_arb = 0 ⇔ a_FM = 0` (T6.2) y el criterio exacto de igualdad
  `δ = 0 ⇔ a_FM = 0 ∧ ν_T = ν_C` (C6.3) sobre los mismos 149 paquetes / 6,775
  cortes y en la enumeración exhaustiva `1 ≤ n ≤ 5`; validaciones 0 fallos
  (integridad, reproducción 75,094 campos sin discrepancias, coherencia M3/M4
  1,420 campos cada una y M5 2,130 campos, guarda 6,775/6,775, T6.1 6,775
  identidades y 6,775 arborescencias certificadas, T6.2 26 con `F→M` / 6,749
  sin `F→M`, C6.3 6,747/6,747 criterio y 6,775 aciertos, `n≤5` 10,831/10,831,
  autotests 11/11, determinismo). Resultado oficial de corrida única:
  `T6_1_CORPUS = IDENTIDAD_VERIFICADA`, `T6_1_DAGS_N5 = IDENTIDAD_VERIFICADA`,
  `T6_2_CORPUS = CONFIRMADA`, `T6_2_DAGS_N5 = CONFIRMADA`,
  `C6_3_CORPUS = CONFIRMADA`, `C6_3_DAGS_N5 = CONFIRMADA`; `δ` varía en
  `0..1,114` (`δ_arb` `0..944`, `κ` `0..170`, `ν_T` `1..747`), 26 cortes con
  `F→M` y 6 cortes con `κ > 0`; los 10,831 DAGs válidos `n ≤ 5` tienen todos
  `δ = 0`. T6.1, T6.2 y C6.3 son teoremas demostrados; no se declara ley nueva,
  no se reabre M1.15/M2 OOS/M3/M4/M5 y no se abre variante. Detalle en
  `NOTA_M6_HOLGURA.md`.
  **M7 cadenas** (`PREREGISTRO_M7_CADENAS.md`, commit `44d5393`) demuestra la
  caracterización de `ν_T = ν_C` por cadenas saturadas `p(H) = n − ν_T(H)`,
  `ν_T = ν_C ⇔ p = w`, `p − w = κ` (T7.1), la descomposición de `κ` por
  caminos alternantes `|A_+| − |A_-| = κ`, `|A_+| ≥ κ`, salto en cada camino
  de `A_+` y `κ > 0 ⇔ |A_+| > 0` (T7.2), y el criterio estructural de igualdad
  `δ = 0 ⇔ a_FM = 0 ∧ p = w` (C7.1) sobre los mismos 149 paquetes / 6,775
  cortes y en la enumeración exhaustiva `1 ≤ n ≤ 5`; validaciones 0 fallos
  (integridad, reproducción 75,094 campos sin discrepancias, coherencia
  M3/M4/M5/M6 355 cortes con 1,420/1,420/2,130/4,970 campos, guarda
  6,775/6,775, T7.1 6,775 identidades y 6,775 cubrimientos certificados, T7.2
  6,775 confirmados con 178 caminos `A_+` y 0 `A_-`, C7.1 6,747/6,747 criterio
  y 6,775 aciertos, `n≤5` 10,831/10,831, autotests 11/11, determinismo).
  Resultado oficial de corrida única: `T7_1_CORPUS =
  IDENTIDAD_VERIFICADA`, `T7_1_DAGS_N5 = IDENTIDAD_VERIFICADA`,
  `T7_2_CORPUS = IDENTIDAD_VERIFICADA`, `T7_2_DAGS_N5 = IDENTIDAD_VERIFICADA`,
  `C7_1_CORPUS = CONFIRMADA`, `C7_1_DAGS_N5 = CONFIRMADA`; 6,769 cortes
  saturados (`ν_T = ν_C`) y 6 no saturados (`κ > 0`, los 6 de M6: `wheels_29`
  5 y `pypi_90` 1), `p` varía en `1..1,304`, 6,747 igualdades y 22 cortes
  saturados con `a_FM > 0`; los 10,831 DAGs válidos `n ≤ 5` tienen todos
  `κ = 0` y `p = w`. T7.1, T7.2 y C7.1 son teoremas demostrados; la anatomía
  de los 6 cortes `κ > 0` es descriptiva; no se declara ley nueva, no se
  reabre M1.15/M2 OOS/M3/M4/M5/M6 y no se abre variante. Detalle en
  `NOTA_M7_CADENAS.md`.
- Sin red en la medición, sin `float` en ninguna decisión (`int` y `Fraction`), sin
  reloj dentro de los artefactos.
- **No** reescribe `43c2378` (abanico), `bf1f580` (T3), `salida-4/5/6` ni
  `custodia-toolkit`. Todo se lee en solo lectura y se cita por commit.

## 1. Qué cambia respecto del corte T3

El corte T3 cerró con **5 `SOBREVIVE` + 1 `SIN POTENCIA`**. Este corte no mueve ese
veredicto, lo **adelgaza**: de las cinco predicciones que sobrevivían, dos (P3 y P5)
no eran falsables, porque se siguen de la definición. El cómputo honesto queda

| predicción | enunciado | estado tras M1 |
|---|---|---|
| **P1** | `λ = 2` en 80–90 % con cola pesada | **ley empírica** (T3: 330/408 = 80.9 %) |
| **P2** | sin cadena 4–7 %, siempre con `λ ≥ 4` | **ley empírica a medias** (T3: 23/408 = 5.64 %, mínimo `λ = 5`): el `λ ≥ 4` es **teorema** (`LEMA` §5.2), sólo la tasa es falsable y resulta invariante entre familias (5.19–5.64 %, `P = 0.39`); `λ = 4` sí aparece en T3, pero nunca sin cadena (ver `LEMA` §5.1) |
| **P3** | fuente y sumidero únicos, 100 % | **teorema** (`LEMA_PUENTE_FUENTE_SUMIDERO.md` §2) |
| **P4** | exilios ≤ 2 %, sólo con SCC externa | consecuencia del marco externo, no ley |
| **P5** | doblar `L` conserva `λ`/cadena/lado y fuerza relevo | **identidad**: equivarianza de la figura en la guarda `M>0 ∧ en_L`; el "relevo 100 %" es `\|C\| ≥ 2` |
| **P6** | total por paquete dentro de 2σ | `SIN POTENCIA` en T3, sigue sin potencia |

La frase con la que se puede publicar el corte: **un teorema, dos leyes y un artefacto
metodológico localizado** — con la precisión de M1.3: de P2 sólo la tasa es ley, y esa
tasa no separa familias; la otra mitad es la misma clase de identidad que P3.

Nota M1.15: esta tabla describe el estado del corte M1 sobre el grafo T3 **sellado**
(con `import type`). Bajo la re-extracción solo-valor de M1.15, P1 y P2 resultan
`FALSADA` en la vista fija 30 (`veredicto_global = T3_CAMBIA_CON_LEY_FALSADA`); el
resultado se documenta sin reinterpretarlo, no se declara ley nueva y el corte se
detiene conforme a la regla de parada.

## 2. Artefactos

| archivo | qué es |
|---|---|
| `geometria.py` | núcleo de la medida, vendorizado **byte a byte** desde T3 (`bf1f580`), `sha256 b905415e…36ef` |
| `exacto.py` | aritmética exacta de presentación (`d2`, `pct`), vendorizado igual, `sha256 68a38bff…00f8d` |
| `marco.py` | `desglose(..., gate)`: la medida de T3 con la compuerta de tamaño parametrizada |
| `certificado_lema.py` | verificador exhaustivo `n ≤ 5` (implementación propia) + re-verificación de los 408 cortes T3 con el instrumento real |
| `certificado_lema.json` | su salida: recuentos, fallos y `sha256` del script |
| `umbral.py` | calibración contra los sellados y experimento de compuertas bajo T2 (y T1) |
| `umbral_relativo.json` | su salida |
| `tasa_relay.py` | tasa **base** de `relay` por compuerta (qué dice el umbral antes de doblar nada) |
| `tasa_relay.json` | su salida |
| `control_lam4.py` | control de `λ = 4`: tabla `λ=4 × cadena` por familia y test exacto hipergeométrico |
| `control_lam4.json` | su salida (`LEMA` §5.1) |
| `teorema_diamante.py` | teorema del mínimo: censo de digrafos `n ≤ 4`, censo abstracto `k ≤ 5` y recuento propio del corpus, contrastado con `control_lam4.json` |
| `teorema_diamante.json` | su salida (`LEMA` §5.2) |
| `anatomia_lam4.py` | anatomía de los 47 cortes `λ = 4` sin cadena (formas, tamaños, rango de `L`, paquetes) y de los 76 con cadena, por familia |
| `anatomia_lam4.json` | su salida (`LEMA` §5.1, M1.4) |
| `nulo_grados.py` | nulo Maslov–Sneppen de grados preservados sobre SCC selladas: muestra estratificada fija, 64 réplicas por paquete, PRNG entero y contraste con `control_lam4.json`/`anatomia_lam4.json` |
| `nulo_grados.json` | su salida: tasas reales vs nulo por familia y agregado, con `P` exactos (`LEMA` §5.1, M1.4) |
| `control_cola_pesada.py` | control de cola pesada: nulo de grados sobre el top-5 de wheels fuera de la muestra (`twilio`, `stripe`, `prefect`, `wandb`, `pinecone`), con `control_cruzado` contra `anatomia_lam4.json`/`nulo_grados.json` |
| `control_cola_pesada.json` | su salida: 1,908 cortes reales, nulo por ámbito y por paquete, `P` exactos (`LEMA` §5.1, M1.5) |
| `cruce_p1_hojas.py` | cruce en solo lectura de P1 con las hojas de Pestaña 7: reconstruye los 344 enlaces, confirma los arcos hoja en los grafos sellados y mide la categoría con/sin hoja en la muestra M1.4 y en el top-5 |
| `cruce_p1_hojas.json` | su salida: 507 arcos hoja confirmados (8.60 % del `λ = 2` del corpus), cruce estructural y residuo P1 por categoría (`LEMA` §5.1, M1.5) |
| `residuo_lam2_dc.py` | descomposición de `λ = 2` por `dc` y firma `(in, out)` del nodo perdido; reconciliación P7 (13 enlaces `2_cycle`) vs wheels_29 (21 nodos `2_ciclo`) y correspondencia exacta con `M` de la pestaña de incidencia (solo lectura) |
| `residuo_lam2_dc.json` | su salida: familias, control top-5, reconciliación P7 y subsección `M` con nulo de incidencia (`LEMA` §5.1, M1.6) |
| `PREREGISTRO_M1_7.md` | prerregistro congelado antes de ejecutar M1.7: cinco hipótesis, umbrales, semillas y compuerta B (commit `21c10bf`) |
| `hipotesis_m1_7.py` | contraste prerregistrado de las cinco hipótesis y compuerta B; validaciones exactas contra M1.4, M1.6 y `umbral_relativo.json`, sólo `int`/`Fraction` |
| `hipotesis_m1_7.json` | su salida: veredictos en orden fijo, nulos reproducidos, persistencia de los 6 `2_ciclo`, firmas y `sha256_script` (`LEMA` §5.1, M1.7) |
| `PREREGISTRO_M1_8.md` | prerregistro congelado antes de ejecutar M1.8: residuo doble de M1.7, umbrales, ámbito de 39 libres y solape (`commit a5df7a7`) |
| `hipotesis_m1_8.py` | contraste prerregistrado del residuo doble: `H_PURE2_M14`, `H_RESIDUO_LAM2_M14`, `H_RESIDUO_PURE2` y solape; valida M1.4, el nulo y H6; sólo `int`/`Fraction` |
| `hipotesis_m1_8.json` | su salida: veredictos, nulos validados, totales de 57 paquetes, solape hipergeométrico exacto y `sha256_script` (`LEMA` §5.1, M1.8) |
| `PREREGISTRO_M1_9.md` | prerregistro congelado antes de ejecutar M1.9: grados exactos `(i,o)`, niveles `L_e`/`D_e`, exceso `E`, asimetría ponderada `W`, mezcla `Q` y umbrales (`commit 55640d1`) |
| `hipotesis_m1_9.py` | contraste prerregistrado de la proyección de segundo nivel de B; valida M1.4/M1.6, el nulo, H6 y la compuerta B nula; sólo `int`/`Fraction` |
| `hipotesis_m1_9.json` | su salida: tres veredictos, tablas exactas `c_{1,k}`/`c_{k,1}`/`L_e`/`D_e`, `D_p` por paquete, validaciones y `sha256_script` (`LEMA` §5.1, M1.9) |
| `PREREGISTRO_M1_10.md` | prerregistro congelado antes de ejecutar M1.10: nulo emparejado por selección sobre los 14 paquetes excluidos de wheels_29, estadísticos y reglas de veredicto (`commit 6835ec5`) |
| `hipotesis_m1_10.py` | contraste prerregistrado de selección de cola pesada y `λ = 4`; valida fuentes, reales, reproducción exacta de M1.5 por paquete y agregada, y selección emparejada; sólo `int`/`Fraction` |
| `hipotesis_m1_10.json` | su salida: nulo de los 14 paquetes, series, frecuencias de selección, veredicto primario, seis secundarios, validaciones y `sha256_script` (`LEMA` §5.1, M1.10) |
| `PREREGISTRO_M1_11.md` | prerregistro congelado antes de ejecutar M1.11: polaridad de lado por estrato (`lam2`, `long`, `sin`), estadísticos `p_x`/`D_sin`/`D_long`, reproducción del nulo M1.4 extendido y reglas de veredicto (`commit 597a99e`) |
| `hipotesis_m1_11.py` | contraste prerregistrado de polaridad de lado y reversión por escala; extiende el camino rápido con `lado`, valida reales y reproduce exacto el nulo M1.4; sólo `int`/`Fraction` |
| `hipotesis_m1_11.json` | su salida: validaciones 0 fallos, reales y nulo por ámbito y estrato, diagnóstico por paquete, primario `H_LADO_LAMBDA2_WHEELS`, nueve secundarios, veredictos y `sha256_script` (`LEMA` §5.1, M1.11) |
| `PREREGISTRO_M1_12.md` | prerregistro congelado antes de ejecutar M1.12: nulo extendido a 71 paquetes, polaridad sin gigantes, escala, concentración, rangos exactos y permutaciones (`commit da8b453`) |
| `hipotesis_m1_12.py` | contraste prerregistrado de escala, concentración y unidad de paquete; extiende el nulo de grados a los 71 paquetes y reproduce exactos M1.4, M1.10 y M1.11; sólo `int`/`Fraction` |
| `hipotesis_m1_12.json` | su salida: validaciones 0 fallos, 71 paquetes con nulo y contraste propio, primario `H_WHEELS_SIN_GIGANTES`, doce secundarios, permutaciones, extremos y `sha256_script` (`LEMA` §5.1, M1.12) |
| `PREREGISTRO_M1_13.md` | prerregistro congelado antes de ejecutar M1.13: censo de 149 paquetes, descomposición mecánica de `lado` en `λ = 2`, anatomía en real y nulo, cota `dc ≥ 3` en `λ = 4` y reproducciones (`commit 7580ff4`) |
| `hipotesis_m1_13.py` | contraste prerregistrado del censo 149; extiende el nulo de grados+lado a 149 paquetes (`149 × 64`), descompone `λ = 2` por `dc`/firma/subtipo y reproduce exactos M1.4, M1.10, M1.11 y M1.12; sólo `int`/`Fraction` |
| `hipotesis_m1_13.json` | su salida: validaciones 0 fallos, censo 149, descomposición mecánica real y nula, resumen de extremos, primario `H_CENSO_149_POLARIDAD`, catorce secundarios, veredictos y `sha256_script` (`LEMA` §5.1, M1.13) |
| `PREREGISTRO_M1_15.md` | prerregistro congelado antes de ejecutar M1.15: re-extracción T3 solo-valor, clasificación lexical tipo/valor, autotests C01–C27, métricas, validaciones, veredicto y regla de parada (`commit d1b25b3`) |
| `extraer_t3_valor.py` | extractor de la variante solo-valor: conserva `PATRON_IMPORT`, resolución y universo sellados de T3; clasifica cada ocurrencia como `tipo` o `valor`, escribe `grafos_t3_valor.json` y emite auditoría por regla; autotest 27/27 |
| `grafos_t3_valor.json` | grafo T3 solo-valor: 30 paquetes, 4,486 nodos, 7,983 aristas de valor (`E_T3 = 10,039`, `E_solo_tipo = 2,056`, `E_mixta = 329`) y auditoría de ocurrencias por regla |
| `hipotesis_m1_15.py` | contraste prerregistrado del corte `import type`: antes/después de grafo, SCC, cortes, P1/P2, polaridad y destino de los 408; sólo `int`/`Fraction` |
| `hipotesis_m1_15.json` | su salida: validaciones 0 fallos, 408→194 cortes, P1 `FALSADA`, P2 `FALSADA`, `veredicto_global = T3_CAMBIA_CON_LEY_FALSADA` y `sha256_script` (`LEMA` §5.1, M1.15) |
| `PREREGISTRO_M2_OOS.md` | prerregistro congelado antes de ejecutar M2 OOS: 9 paquetes retenidos de `estados65`, filtro intra-paquete, `G_all`/`G_valor`, guarda del lema, P2 estructural, umbrales sellados y regla de parada (`commit e99e817`) |
| `hipotesis_m2_oos.py` | validación fuera de muestra de P1/P2 sobre los 9 paquetes retenidos de `estados65`; lee la fuente en solo lectura, valida integridad/muestra/grafo/guarda/P2 y escribe `hipotesis_m2_oos.json`; sólo `int`/`Fraction` |
| `hipotesis_m2_oos.json` | su salida: validaciones 0 fallos, `G_all` 182 cortes con P1 y P2 `FALSADA`, `G_valor` 133 cortes con P1 y P2 `FALSADA`, global `NINGUNA_SOBREVIVE`, métricas por paquete y `sha256_script` (`LEMA` §5.1, M2 OOS) |
| `PREREGISTRO_M3_THETA.md` | prerregistro congelado antes de ejecutar M3: reducción transitiva `H` de `Cond(L − e)`, exceso `μ`, familia theta (`μ = 1`), tres hipótesis, validaciones y regla de parada (`commit 61c71df`, sha256 `d87b85b5…88f21`) |
| `hipotesis_m3_theta.py` | contraste prerregistrado de M3: reconstruye los 149 paquetes / 6,775 cortes sellados, calcula `H` por bitsets, `μ`, theta, teoremas e identidades; sólo `int`/`Fraction`, escribe `hipotesis_m3_theta.json` (sha256 `d6841ca3…35eab`) |
| `hipotesis_m3_theta.json` | su salida: validaciones 0 fallos, 96 theta / 355 no-cadena, tres hipótesis `NO_DOMINA_THETA` / `NO_DOMINA_EN_NINGUNA` / `NO_DOMINA_THETA`, histograma de `μ`, tablas por familia y paquete y `sha256_script` (sha256 `88cf7bab…cc47f`) |
| `NOTA_M3_THETA.md` | nota de cierre M3: definiciones congeladas, demostraciones de `μ ≥ 0`, `μ = 0 ⇔ cadena`, `μ = 1 ⇔ theta`, `λ ≥ 4`, diamante en `λ = 4`, resultado oficial y límites |
| `PREREGISTRO_M4_ANCHO.md` | prerregistro congelado antes de ejecutar M4: ancho del poset de alcanzabilidad de `Cond(L − e)`, tres hipótesis, validaciones y regla de parada (`commit d535f1e`, sha256 `69b9feb7…c80135`) |
| `hipotesis_m4_ancho.py` | contraste prerregistrado de M4: reconstruye los 149 paquetes / 6,775 cortes sellados, calcula el ancho por emparejamiento máximo y certificados de cadenas/anticadena, identidades y coherencia con M3; sólo `int`/`Fraction`, escribe `hipotesis_m4_ancho.json` (sha256 `327ec909…1f8481`) |
| `hipotesis_m4_ancho.json` | su salida: validaciones 0 fallos, 96 ancho 2 / 355 no-cadena, tres hipótesis `NO_DOMINA_ANCHO2` / `NO_DOMINA_EN_NINGUNA` / `NO_DOMINA_ANCHO2`, histogramas de `w` y `μ`, tablas por `λ`, familia y paquete y `sha256_script` (sha256 `6f258a58…7a63da`) |
| `NOTA_M4_ANCHO.md` | nota de cierre M4: definiciones congeladas, demostraciones de `w = 1 ⇔ cadena`, `theta ⇒ w = 2`, `2 ≤ w ≤ λ − 2`, `λ = 4 ⇒ w = 2`, `w = 2 ⇏ μ = 1`, resultado oficial y límites |
| `PREREGISTRO_M5_COTA.md` | prerregistro congelado antes de ejecutar M5: cota `w(P(H)) ≤ μ(H) + 1`, holgura `δ = μ + 1 − w`, clase recursiva `E_M5`, caracterización de igualdad C5-E, validaciones y regla de parada (`commit 20c32e3`, sha256 `f1afae04…69561b`) |
| `hipotesis_m5_cota.py` | contraste prerregistrado de M5: reconstruye los 149 paquetes / 6,775 cortes sellados, calcula `H`, `μ`, `w` por emparejamiento máximo y `δ`, decide `E_M5`, verifica C5 y C5-E en corpus y en DAGs `1 ≤ n ≤ 5`; sólo `int`/`Fraction`, escribe `hipotesis_m5_cota.json` (sha256 `2e3f51be…591045`) |
| `hipotesis_m5_cota.json` | su salida: validaciones 0 fallos, `C5_CORPUS = IDENTIDAD_VERIFICADA`, `C5_DAGS_N5 = SIN_CONTRAEJEMPLO`, `C5_E_DAGS_N5 = CONFIRMADA`, `C5_E_CORPUS = REFUTADA` (1 falso negativo), histogramas de `δ` y `w`, tablas por familia, paquete y `n≤5`, autotests 10/10 y `sha256_script` (sha256 `a1574bbd…16503d8`) |
| `NOTA_M5_COTA.md` | nota de cierre M5: definiciones congeladas, demostración de C5, dirección suficiente de C5-E, testigo T3 que refuta C5-E, resultado oficial, validaciones, límites y reproducción |
| `PREREGISTRO_M6_HOLGURA.md` | prerregistro congelado antes de ejecutar M6: `L* = n − ν_T`, descomposición `δ = δ_arb + κ`, caracterización `δ_arb = 0 ⇔ a_FM = 0`, criterio exacto C6.3, validaciones y regla de parada (`commit 64a774e`, sha256 `acd8156b…eca886e`) |
| `hipotesis_m6_holgura.py` | contraste prerregistrado de M6: reconstruye los 149 paquetes / 6,775 cortes sellados, calcula `H`, `μ`, `w`, `ν_T`, `ν_C`, `L*`, `δ_arb`, `κ` y `a_FM`, certifica una arborescencia mínima y verifica T6.1, T6.2 y C6.3 en corpus y en `n ≤ 5`; sólo `int`/`Fraction`, escribe `hipotesis_m6_holgura.json` (sha256 `d6c091c4…6ee92beb`) |
| `hipotesis_m6_holgura.json` | su salida: validaciones 0 fallos, `T6_1_CORPUS`/`T6_1_DAGS_N5 = IDENTIDAD_VERIFICADA`, `T6_2_CORPUS`/`T6_2_DAGS_N5 = CONFIRMADA`, `C6_3_CORPUS`/`C6_3_DAGS_N5 = CONFIRMADA`, resúmenes por corpus, familia y paquete, 355 cortes no-cadena con `ν_T`, `L*`, `δ_arb`, `κ`, `a_FM`, autotests 11/11 y `sha256_script` (sha256 `4c9f7b0f…7e92e`) |
| `NOTA_M6_HOLGURA.md` | nota de cierre M6: definiciones congeladas, demostraciones de T6.1, T6.2 y C6.3, testigos de separación, resultado oficial, enumeración `n ≤ 5`, validaciones, límites y reproducción |
| `PREREGISTRO_M7_CADENAS.md` | prerregistro congelado antes de ejecutar M7: caminos de Hasse y cubrimiento `p`, emparejamientos `M_T`/`M_C`, caminos alternantes `A_+`/`A_-`, T7.1, T7.2 y C7.1, validaciones y regla de parada (`commit 44d5393`, sha256 `0a960013…af953c7a`) |
| `hipotesis_m7_cadenas.py` | contraste prerregistrado de M7: reconstruye los 149 paquetes / 6,775 cortes sellados, calcula `H`, `μ`, `w`, `ν_T`, `ν_C`, `p`, `L*`, `δ_arb`, `κ`, `a_FM` y la descomposición de `X = M_T △ M_C`, certifica un cubrimiento por caminos de Hasse y verifica T7.1, T7.2 y C7.1 en corpus y en `n ≤ 5`; sólo `int`/`Fraction`, escribe `hipotesis_m7_cadenas.json` (sha256 `a44424ad…793f9c`) |
| `hipotesis_m7_cadenas.json` | su salida: validaciones 0 fallos, `T7_1_CORPUS`/`T7_1_DAGS_N5 = IDENTIDAD_VERIFICADA`, `T7_2_CORPUS`/`T7_2_DAGS_N5 = IDENTIDAD_VERIFICADA`, `C7_1_CORPUS`/`C7_1_DAGS_N5 = CONFIRMADA`, resúmenes por corpus, familia y paquete, 355 cortes no-cadena con `p_cubrimiento`, `brecha_saturacion` y `particion_w_saturada`, `anatomia_kappa` de los 6 cortes `κ > 0`, autotests 11/11 y `sha256_script` (sha256 `c114d890…c3ddc5`) |
| `NOTA_M7_CADENAS.md` | nota de cierre M7: definiciones congeladas 15–19, demostraciones de T7.1, T7.2 y C7.1, censo y anatomía de los 6 cortes `κ > 0`, resultado oficial, enumeración `n ≤ 5`, validaciones, límites y reproducción |
| `LEMA_PUENTE_FUENTE_SUMIDERO.md` | el teorema, la demostración para todo digrafo, el certificado y las consecuencias |
| `UMBRAL_RELATIVO.md` | el experimento: qué se predijo antes de medir, qué se midió, qué decide |
| `informe_umbral.py` | renderiza las tablas Markdown de ambos certificados (nada se copia a mano) |
| `CONTRATO_CLI.md` | qué entra y qué no en el CLI de fragilidad (decisión fijada en M1; implementada en `cli_fragilidad.py`) |
| `cli_fragilidad.py` | CLI de fragilidad: P1 y P2 con denominador, guarda *fail-closed* del lema siempre activa, T2/`relay` fuera; `--self-test` y artefacto determinista |
| `cli_fragilidad.json` | su salida: P1/P2 por paquete, familia y total, guarda 6,775/6,775 (T3 408/408), validaciones 0 fallos y `sha256_script` (`LEMA` §6; contrato M1.1) |
| `NOTA_MATEMATICA_M1.md` | nota matemática autocontenida: Lema 1, Teorema 2, Corolarios 3–4, Teorema 5, certificados, estado epistémico y alcance de la novedad |
| `REGISTRO_MATEMATICO.md` | índice de resultados, commits, hashes, prerregistros, scripts y salidas del corte M1 |
| `sellar.py` | escribe y verifica `MANIFIESTO.sha256` (`--check`) |
| `LEEME.md` | este documento |
| `MANIFIESTO.sha256` | hashes de todo lo anterior |

`marco.py` sólo cambia **una** cosa de `medir_t3.desglose`: las cuatro apariciones de
`tam >= 2` pasan a `gate(tam, |L|)`. Los campos, el orden topológico, la elección de
`M` (con su desempate por nombre mínimo) y la convención sellada de `lado` quedan
intactos, y `--calibrar` lo exige: con `Abs(2)` reproduce los **6,775** cortes sellados
(408 T3 + 5,780 wheels + 587 PyPI) **campo a campo, 0 discrepancias**.

## 3. El teorema que usa el experimento

**Equivarianza de T2.** Si `G'` es `G` con un satélite mutuo `v ↔ v~tw` para **cada**
`v`, entonces cada SCC `C` de cualquier subgrafo inducido se convierte en
`C ∪ sat(C)`, con

- el mismo nombre mínimo (`v~tw > v` lexicográficamente),
- tamaño exactamente `2·|C|`,
- la condensación **isomorfa** (mismas aristas entre bloques).

Comprobado en los 149 paquetes de las tres familias, sin usar el teorema en la
comprobación: 21,672 nodos, 11,796 SCC, `fallos: NINGUNO` (`umbral_relativo.json` →
`estructura`). Consecuencia inmediata: **una compuerta homogénea de grado 0**
(`|C| ≥ 1`, `|C| ≥ ⌈τ|L|⌉`) no puede ver el doblado, y una compuerta absoluta
`|C| ≥ k`, `k ≥ 2`, sólo puede cambiar donde el doblado **promueve** un bloque de
tamaño `< k` a `≥ k`. `⌈τ·2|L|⌉ = 2·⌈τ|L|⌉` para todo `τ` racional, así que la
compuerta relativa es exactamente equivariante: sin `float`, sin error de redondeo.

## 4. Reproducción

```sh
cd ~/investigacion-relevo-marco     # o donde esté el clon; las rutas de los artefactos son relativas
python3.14 -B umbral.py --calibrar        # 6,775 cortes sellados, campo a campo  (~22 s)
python3.14 -B umbral.py --medir           # compuertas, T2 y T1, escribe umbral_relativo.json
python3.14 -B tasa_relay.py               # tasa base por compuerta, escribe tasa_relay.json
python3.14 -B control_lam4.py            # λ = 4 contra cadena, test exacto (~21 s)
python3.14 -B teorema_diamante.py        # teorema del mínimo + censos (~28 s)
python3.14 -B anatomia_lam4.py           # anatomía de los 123 cortes λ = 4 (~30–50 s)
python3.14 -B nulo_grados.py             # nulo de grados, 64 réplicas (~4.5–5.5 min, 8 procesos)
python3.14 -B control_cola_pesada.py      # nulo en el top-5 de wheels fuera de la muestra (M1.5)
python3.14 -B cruce_p1_hojas.py           # P1 contra las 344 hojas de Pestaña 7, solo lectura (~23 s)
python3.14 -B residuo_lam2_dc.py          # λ=2 por dc y firma; P7 vs wheels_29 y M de incidencia (~46 s CPU, M1.6)
python3.14 -B hipotesis_m1_7.py           # cinco hipótesis y compuerta B, escribe hipotesis_m1_7.json (~8 min, 8 procesos)
python3.14 -B hipotesis_m1_8.py           # residuo doble de M1.7, escribe hipotesis_m1_8.json (~4–8 min, 8 procesos)
python3.14 -B hipotesis_m1_9.py           # proyección de segundo nivel de B, escribe hipotesis_m1_9.json (~4–8 min, 8 procesos)
python3.14 -B hipotesis_m1_10.py          # selección de cola pesada y lambda=4, escribe hipotesis_m1_10.json (~4–8 min, 8 procesos)
python3.14 -B hipotesis_m1_11.py          # polaridad de lado y nulo de grados extendido, escribe hipotesis_m1_11.json (~4–6 min, 8 procesos)
python3.14 -B hipotesis_m1_12.py          # escala, concentración y unidad de paquete, escribe hipotesis_m1_12.json (~7 min, 8 procesos)
python3.14 -B hipotesis_m1_13.py          # censo de 149 paquetes y anatomía de lado, escribe hipotesis_m1_13.json (~35–45 min, 8 procesos)
python3.14 -B extraer_t3_valor.py         # re-extracción T3 solo-valor (M1.15), escribe grafos_t3_valor.json
python3.14 -B hipotesis_m1_15.py          # corte import type (M1.15), escribe hipotesis_m1_15.json
python3.14 -B hipotesis_m2_oos.py         # validación fuera de muestra P1/P2 (M2 OOS), escribe hipotesis_m2_oos.json
python3.14 -B hipotesis_m3_theta.py       # reducción transitiva, μ y familia theta (M3), escribe hipotesis_m3_theta.json (~50 s)
python3.14 -B hipotesis_m4_ancho.py       # ancho del poset de alcanzabilidad (M4), escribe hipotesis_m4_ancho.json
python3.14 -B hipotesis_m5_cota.py        # cota por exceso de bifurcación y E_M5 (M5), escribe hipotesis_m5_cota.json
python3.14 -B hipotesis_m6_holgura.py     # descomposición δ = δ_arb + κ y criterio C6.3 (M6), escribe hipotesis_m6_holgura.json
python3.14 -B cli_fragilidad.py --self-test  # CLI: guarda sintética + T3 (contrato M1.1)
python3.14 -B cli_fragilidad.py           # CLI: P1/P2 y guarda en 6,775 cortes, escribe cli_fragilidad.json (~1.7 min)
python3.14 -B certificado_lema.py         # exhaustivo n=2..5 + T3, escribe certificado_lema.json
python3.14 -B informe_umbral.py           # tablas Markdown de los tres JSON
```

`anatomia_lam4.py`, `nulo_grados.py`, `control_cola_pesada.py`, `cruce_p1_hojas.py`,
`residuo_lam2_dc.py`, `hipotesis_m1_7.py`, `hipotesis_m1_8.py`, `hipotesis_m1_9.py`,
`hipotesis_m1_10.py`, `hipotesis_m1_11.py`, `hipotesis_m1_12.py`, `hipotesis_m1_13.py`,
`extraer_t3_valor.py`, `hipotesis_m1_15.py`, `hipotesis_m2_oos.py`,
`hipotesis_m3_theta.py`, `hipotesis_m4_ancho.py`, `hipotesis_m5_cota.py`,
`hipotesis_m6_holgura.py` y `cli_fragilidad.py` son deterministas:
dos corridas producen JSON idénticos byte a byte (`sha256_script` embebido incluido). `cruce_p1_hojas.py`,
`residuo_lam2_dc.py`, `hipotesis_m1_7.py`, `hipotesis_m1_8.py`, `hipotesis_m1_9.py`,
`hipotesis_m1_10.py` e `hipotesis_m1_11.py` leen Pestaña 7 y/o la pestaña de
incidencia en solo lectura; `extraer_t3_valor.py` lee los clones sellados de
`~/.cache/fase-ast/clones`, `hipotesis_m1_15.py` lee T3 en solo lectura y
`hipotesis_m2_oos.py` lee en solo lectura `fuente_estados65_min.json.gz` de
`~/lanzamiento-corpus/investigacion-relevo-obs-fuera-muestra/`;
`hipotesis_m3_theta.py` e `hipotesis_m4_ancho.py` leen en solo lectura los
grafos y cortes sellados de T3, wheels_29 y pypi_90 (M4 lee además
`hipotesis_m3_theta.json` como referencia); ninguno escribe fuera de este
directorio.

`certificado_lema.py --n 5` es el único paso caro (recorre los `2^20` digrafos de 5
vértices y revisa cada arco de cada fuertemente conexo); el resto es de segundos.
`--n 4` sirve para revisar el método en 0.2 s.

## 5. Contrato de cierre

1. `MANIFIESTO.sha256` verificado tras el commit, con `python3.14 -B sellar.py --check`
   (RC 0; comprueba también que no sobre ni falte ningún archivo).
2. Árbol limpio (`git status --short` vacío) y cero `__pycache__` / `*.pyc`
   (`python3.14 -B` los impide).
3. Sin rutas absolutas en los JSON: las fuentes se citan como rutas relativas al
   directorio padre, y el `sha256` de cada script va dentro de su propio certificado.
4. Nada de este corte escribe fuera de su directorio. Los perímetros sellados
   (`43c2378`, `bf1f580`, `salida-4/5/6`, `platino-labs`) se leen, nunca se tocan.

## 6. Lo que este corte NO hace (y queda para el siguiente)

- **No** arregla `extraer_ts.py` ni reescribe T3: su `PATRON_IMPORT` acepta
  `import type`, y los arcos sólo de tipo inflan la SCC gigante de `nest`/`trpc`.
  M1.15 re-extrajo T3 solo-valor en artefactos nuevos (`extraer_t3_valor.py`,
  `grafos_t3_valor.json`, `hipotesis_m1_15.py`, `hipotesis_m1_15.json`) sin tocar
  `~/investigacion-relevo-t3` ni `grafos_t3.json`: 408→194 cortes, P1 y P2
  `FALSADA` en la vista fija 30 y `veredicto_global = T3_CAMBIA_CON_LEY_FALSADA`.
  Conforme a la regla de parada del prerregistro, el resultado se documenta tal
  cual y no se abre una segunda variante ni se ajustan definiciones.
- **No** convierte M2 OOS en una validación de la extracción sellada de T3:
  `hipotesis_m2_oos.py` prueba P1 y P2 en una muestra nueva y externa (9
  paquetes retenidos de `estados65`, no presentes en T3/wheels_29/pypi_90) con
  su propio filtro congelado de nodos y aristas intra-paquete. Da P1 y P2
  `FALSADA` en `G_all` y en `G_valor` (global `NINGUNA_SOBREVIVE`), pero los
  grafos de `estados65` incluyen docs/tests/ejemplos y no reproducen byte a byte
  los grafos sellados; por eso el resultado no se compara celda a celda con T3
  ni reabre M1.15. No se declara ley nueva ni se abre variante.
- **No** convierte M3 theta en ley empírica ni reabre M1.15/M2 OOS:
  `hipotesis_m3_theta.py` estudia la reducción transitiva `H` de `Cond(L − e)`,
  el exceso `μ = |E(H)| − (λ − 1)` y la familia theta (`μ = 1`) sobre los 6,775
  cortes sellados. Las Proposiciones 1–5 (`μ ≥ 0` e identidades de exceso,
  `μ = 0 ⇔ cadena`, `μ = 1 ⇔ theta`, no-cadena `⇒ λ ≥ 4`, `λ = 4` no-cadena
  `⇒` diamante) son teoremas/identidades; las tres hipótesis empíricas quedan
  falsadas (`96/355 = 27.04 %` en el corpus, 8/23 T3, 79/300 wheels_29, 9/32
  pypi_90, 49/308 con `λ ≥ 5`). No se ajustan definiciones, corpus ni umbral
  `1/2` tras ver los datos, no se declara ley nueva y no se abre variante.
- **No** convierte M4 ancho en ley empírica ni reabre M1.15/M2 OOS/M3 theta:
  `hipotesis_m4_ancho.py` estudia el ancho `w(P)` del poset de alcanzabilidad de
  `Cond(L − e)` sobre los 6,775 cortes sellados. Las Proposiciones 1–5
  (`w = 1 ⇔ cadena`, `theta ⇒ w = 2`, no-cadena `2 ≤ w ≤ λ − 2`, `λ = 4`
  no-cadena `⇒ w = 2`, y `w = 2 ⇏ μ = 1` con dos testigos sintéticos) son
  teoremas/identidades; las tres hipótesis empíricas quedan falsadas
  (`96/355 = 27.04 %` en el corpus, 8/23 T3, 79/300 wheels_29, 9/32 pypi_90,
  0/259 con `μ ≥ 2`). La coincidencia `w = 2 ⇔ theta` en el corpus (96/96) es
  descriptiva, no ley: los testigos de la Proposición 5 no aparecen en la
  muestra. No se ajustan definiciones, corpus ni umbral `1/2` tras ver los
  datos, no se declara ley nueva y no se abre variante.
- **No** convierte M5 cota en ley empírica ni reabre M1.15/M2 OOS/M3 theta/M4
  ancho: `hipotesis_m5_cota.py` demuestra la cota general `w(P(H)) ≤ μ(H) + 1`
  (Proposición 1) y contrasta la caracterización de igualdad C5-E con la clase
  recursiva `E_M5` congelada en `PREREGISTRO_M5_COTA.md`. Sobre los 6,775 cortes
  sellados, C5 se cumple sin violaciones (`holgura_min = 0`, `holgura_max =
  1,114`); C5-E queda refutada por un falso negativo en `T3` (`λ = 17`, `μ = 9`,
  `w = 10`, `δ = 0`, `P ∉ E_M5`), mientras que en la enumeración exhaustiva de
  DAGs válidos `1 ≤ n ≤ 5` (10,831) no hay violaciones ni discrepancias. La
  confirmación en `n ≤ 5` es una observación finita, no una equivalencia
  general. No se modifica `E_M5` tras ver los datos, no se ajustan definiciones
  ni se abre variante ad hoc; se detiene según la regla de parada.
- **No** convierte M6 holgura en ley empírica ni reabre M1.15/M2 OOS/M3 theta/M4
  ancho/M5 cota: `hipotesis_m6_holgura.py` demuestra la descomposición exacta
  `δ = δ_arb + κ` con `L* = n − ν_T` (T6.1), la caracterización
  `δ_arb = 0 ⇔ a_FM = 0` (T6.2) y el criterio exacto de igualdad
  `δ = 0 ⇔ a_FM = 0 ∧ ν_T = ν_C` (C6.3). Sobre los 6,775 cortes sellados las
  tres afirmaciones se verifican sin discrepancias (6,775 identidades y 6,775
  arborescencias certificadas; 26 cortes con `F→M` y 6,749 sin `F→M`; 6,747
  igualdades, 6,747 criterio y 6,775 aciertos), y en la enumeración exhaustiva
  `1 ≤ n ≤ 5` (10,831 DAGs válidos) tampoco hay discrepancias; la confirmación
  en `n ≤ 5` es una observación finita, no una premisa de la demostración. C6.3
  no modifica `E_M5` ni reabre C5-E: el testigo T3 de M5 satisface C6.3 con
  `a_FM = 0` y `ν_T = ν_C = 7` y sigue fuera de `E_M5`. No se declara ley nueva,
  no se ajustan definiciones ni se abre variante ad hoc; se detiene según la
  regla de parada.
- **No** cambia el contrato del CLI ni implementa `import type`: el contrato de
  `CONTRATO_CLI.md` (P1 y P2 como métricas, lema del puente como guarda
  *fail-closed*, T2/`relay` fuera por depender de la compuerta) se implementa tal
  cual en `cli_fragilidad.py`; la guarda es siempre activa y aborta sin emitir
  P1/P2 si falla un corte. Sobre los 6,775 cortes sellados reproduce los recuentos
  de `UMBRAL_RELATIVO.md` §5/§9 con 0 fallos de guarda (408/408 en T3 y
  6,775/6,775 en total); no toca grafos ni extractor, y `import type` sigue fuera
  del CLI (M1.15, re-extracción de T3).
- **No** amplía el nulo de M1.4 a todos los paquetes ni a más réplicas: el nulo se
  corrió sobre una muestra estratificada fija (57 paquetes, 64 réplicas, 10·m swaps)
  y ya decide la pregunta de `LEMA` §5.1 (el enriquecimiento observado queda por debajo
  del nulo de grados; P1 conserva un residuo de 4–6 puntos). Quedan fuera la muestra
  completa y los paquetes con grados rígidos, documentados en `nulo_grados.json`.
- **No** convierte el control de cola pesada M1.5 en una muestra aleatoria: el top-5
  de wheels (`twilio`, `stripe`, `prefect`, `wandb`, `pinecone`) se fija a priori por
  ser la cola que concentra cortes sin cadena y el control es condicional a ese
  conjunto. M1.10 cierra la laguna de selección corriendo el nulo sobre los 14
  paquetes excluidos y reseleccionando el top-5 con la misma regla en cada réplica
  (incluidos los 9 no control, 140 cortes reales), pero no hace aleatoria la
  selección ni amplía el nulo a los 57 paquetes de M1.4 o al corpus completo.
  M1.11 reutiliza exactamente esa muestra M1.4 y sus 64 réplicas, extendiendo el
  camino rápido con la polaridad `lado`; no amplía la muestra ni convierte la
  asimetría observada en ley empírica (P1 y P2 siguen siendo las dos únicas).
  M1.12 reejecuta el nulo sobre 71 paquetes (los 57 de M1.4 más los 14 de M1.10)
  para separar escala y composición dentro de wheels_29; no llega a los 149
  paquetes del corpus ni a más réplicas, y la inversión de polaridad al quitar
  los gigantes no se promueve a ley empírica. M1.13 sí llega a los 149 paquetes
  con 64 réplicas cada uno, pero mantiene el mismo `R` y semilla del nulo de
  grados; su anatomía de `lado` en `λ = 2` y su cota `dc ≥ 3` en `λ = 4` son
  identidades estructurales verificadas también en el nulo, no leyes empíricas
  nuevas (P1 y P2 siguen siendo las dos únicas).
  Tampoco cruza los 17 enlaces de Pestaña 7 cuyos 4 paquetes (`click`, `litellm`,
  `pydantic`, `torch`) no tienen grafo sellado, ni convierte las hojas en hallazgo:
  `hoja ⇒ λ = 2` es definición (`LEMA` §5.1, M1.5).
- **No** mezcla el nulo de incidencia (semilla `20261222`, 100 réplicas) con el nulo
  de grados M1.4 (`R = 64`, semilla `20261228`): M1.7 usa sólo este último para los
  6 `2_ciclo` no forzados (4 paquetes de wheels_29), `H_ABS2_NULO`,
  `H_LAMBDA4_CON` y la compuerta B; M1.8 lo reutiliza validándolo exactamente contra
  `nulo_grados.json` y H6 para `H_PURE2_M14`, `H_RESIDUO_LAM2_M14` y
  `H_RESIDUO_PURE2`; la señal de B se concentra en wheels_29, y T3 y
  PyPI quedan dentro del rango nulo. M1.8 no amplía la muestra ni las réplicas: los
  39 libres de M1.4 no superan el umbral `1/65` en ninguno de los tres contrastes y
  su solape de paquetes es compatible con independencia; M1.9 reutiliza el mismo nulo
  validado contra `nulo_grados.json`, H6 y la compuerta B, y extiende la firma al par
  exacto de grados sin ampliar muestra ni réplicas. Sus tres contrastes superan el
  umbral en el agregado pero la señal se concentra en wheels_29 (T3 y pypi_90 quedan
  dentro del rango nulo en `E`, `W` y `Q` salvo el `p_ge = 16/65` de PyPI en `E`) y
  nada se promueve a ley empírica. El cruce P7 se limita a los grafos sellados y
  no convierte los 13 enlaces `2_cycle` en 13 nodos: P7 cuenta enlaces (pares de
  arcos) y wheels_29 nodos hoja.
- **Publicado y depositado** el 2026-12-29: repositorio
  https://github.com/alexisromtz-lab/investigacion-relevo-marco y DOI de versión
  `10.5281/zenodo.25775024` (concepto `10.5281/zenodo.25775023`); el tag
  `corte-m1-v1` no se movió (`9523ed7`). Lo publicado no modifica datos ni
  perímetros sellados.
