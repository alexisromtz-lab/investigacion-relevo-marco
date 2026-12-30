# Registro matemático del corte M1

Índice de resultados, commits, scripts certificadores, prerregistros y salidas del
corte **M1** (`investigacion-relevo-marco`). Acompaña a `NOTA_MATEMATICA_M1.md`
(contenido matemático y estado epistémico) y a `LEMA_PUENTE_FUENTE_SUMIDERO.md`
(desarrollo completo y comandos).

- Corte base: tag `corte-m1-v1` → commit `9523ed7` (`M1: lema del puente certificado y
  umbral relativo`, 2026-12-28).
- Addendas M1.1–M1.15: commits `c687e2f` … `d1b25b3` (2026-12-28 / 2026-12-29);
  M1.14 (`1456cff`) es la nota matemática y este registro; el cierre M1.15 incluye
  `extraer_t3_valor.py`, `grafos_t3_valor.json`, `hipotesis_m1_15.py`,
  `hipotesis_m1_15.json` y la actualización documental.
- Addenda M2 OOS: prerregistro en `e99e817` (`M2 OOS: prerregistro de validacion
  fuera de muestra de P1/P2`); cierre M2 con `hipotesis_m2_oos.py`,
  `hipotesis_m2_oos.json` y la actualización documental.
- Addenda M3 theta: prerregistro congelado en `61c71df` (`PREREGISTRO_M3_THETA.md`,
  reducción transitiva, exceso `μ` y familia theta); cierre M3 con
  `hipotesis_m3_theta.py`, `hipotesis_m3_theta.json`, `NOTA_M3_THETA.md` y la
  actualización documental.
- Addenda M4 ancho: prerregistro congelado en `d535f1e` (`PREREGISTRO_M4_ANCHO.md`,
  ancho del poset de alcanzabilidad de `Cond(L − e)`); cierre M4 con
  `hipotesis_m4_ancho.py`, `hipotesis_m4_ancho.json`, `NOTA_M4_ANCHO.md` y la
  actualización documental.
- Addenda M5 cota: prerregistro congelado en `20c32e3` (`PREREGISTRO_M5_COTA.md`,
  cota `w(P(H)) ≤ μ(H) + 1` y caracterización de igualdad `E_M5`); cierre M5 con
  `hipotesis_m5_cota.py`, `hipotesis_m5_cota.json`, `NOTA_M5_COTA.md` y la
  actualización documental.
- Addenda M6 holgura: prerregistro congelado en `64a774e` (`PREREGISTRO_M6_HOLGURA.md`,
  descomposición exacta `δ = δ_arb + κ`, caracterización de `δ_arb = 0` y criterio
  de igualdad C6.3); cierre M6 con `hipotesis_m6_holgura.py`,
  `hipotesis_m6_holgura.json`, `NOTA_M6_HOLGURA.md` y la actualización documental.
- Addenda M7 cadenas: prerregistro congelado en `44d5393` (`PREREGISTRO_M7_CADENAS.md`,
  caminos de Hasse y cubrimiento `p`, caracterización `ν_T = ν_C ⇔ p = w` y
  descomposición de `κ` por caminos alternantes); cierre M7 con
  `hipotesis_m7_cadenas.py`, `hipotesis_m7_cadenas.json`, `NOTA_M7_CADENAS.md` y la
  actualización documental.
- CLI de fragilidad: implementación del contrato de M1.1 (`CONTRATO_CLI.md`) en
  `cli_fragilidad.py` / `cli_fragilidad.json`, con guarda del lema siempre activa
  y aceptación sobre los 6,775 cortes sellados.
- `HEAD` de referencia de este registro: `44d5393` (`M7 cadenas: prerregistro de
  la caracterizacion por cadenas saturadas`), más los commits de cierre M2, CLI,
  M3, M4, M5, M6 y M7 que contienen este archivo.
- Estado: **publicado y depositado** (2026-12-29) en
  https://github.com/alexisromtz-lab/investigacion-relevo-marco, DOI de versión
  `10.5281/zenodo.25775024` (concepto `10.5281/zenodo.25775023`), versión `1.0.0`
  (sellado `90e7f8b`; el `.zenodo.json` de `~/investigacion-relevo-t3` sigue
  `PREPARADO` / `NO DEPOSITADO`).
- El tag `corte-m1-v1` **no** se mueve y ningún perímetro sellado externo se toca.

Todos los hashes `sha256` son de archivo completo, salvo los que se citan abreviados
donde se indica. La verificación global es `PYTHONDONTWRITEBYTECODE=1 python3.14 -B
sellar.py --check` (RC 0) sobre `MANIFIESTO.sha256`.

---

## 1. Resultados teóricos y certificados

| resultado | estado | script / JSON | evidencia principal |
|---|---|---|---|
| Lema 1 (lema del puente): `Cond(L − e)` tiene fuente única `[v]` y sumidero único `[u]` | **teorema demostrado** | `certificado_lema.py` / `certificado_lema.json` | certificado exhaustivo `n = 2..5`: 1,052,740 digrafos, 6,338,272 arcos, 1,355,562 puentes, 0 fallos, veredicto `VERDE`; T3 408/408 |
| Teorema 2: el lema vale para todo arco, crítico o no | **teorema demostrado** | `certificado_lema.py` / `certificado_lema.json` | los 6,338,272 arcos incluyen los no críticos; 0 fallos |
| Corolario 3: `λ(e) ≥ 2` para todo puente | **teorema demostrado** | `certificado_lema.py` | `[u] ≠ [v]` en todo puente; certificado exhaustivo |
| Corolario 4: todo bloque está en un camino `[v] ⇝ [u]` | **teorema demostrado** | `certificado_lema.py` | fuente y sumidero únicos en DAG finito |
| Teorema 5: corte sin cadena ⇒ `λ ≥ 4`; `λ = 4` alcanzable | **teorema demostrado** | `teorema_diamante.py` / `teorema_diamante.json` | `k ≤ 3` sin cadena = 0; `k = 4`: 24/216 con testigo diamante; `n ≤ 4`: 11,912 cortes, 0 con `λ < 4` sin cadena; corpus 6,775 cortes, 0 |
| Equivarianza de T2 | **teorema + verificación exacta** | `umbral.py` / `umbral_relativo.json` | `G'` con satélite mutuo por vértice; 149 paquetes, 21,672 nodos, 11,796 SCC, 0 fallos; calibración 6,775/6,775 bajo `Abs(2)` |
| P3 (fuente/sumidero únicos, 100 %) | **identidad estructural** (Lema 1) | `certificado_lema.json` | ya no cuenta como evidencia empírica |
| P5 (doblar `L` conserva `λ`/`cadena`/`lado`; fuerza relevo) | **identidad con guarda** | `umbral_relativo.json`, `tasa_relay.json` | identidad en la guarda `M > 0 ∧ en_L`; `relay` es compuerta `\|C\| ≥ 2` |

**Tabla del certificado (`certificado_lema.json`).**

| `n` | digrafos | fuertemente conexos | arcos | puentes | fallos |
|---:|---:|---:|---:|---:|---:|
| 2 | 4 | 1 | 2 | 2 | 0 |
| 3 | 64 | 18 | 78 | 48 | 0 |
| 4 | 4,096 | 1,606 | 11,832 | 4,392 | 0 |
| 5 | 1,048,576 | 565,080 | 6,326,360 | 1,351,120 | 0 |
| **total** | **1,052,740** | **566,705** | **6,338,272** | **1,355,562** | **0** |

En T3, los 408 cortes cumplen `fuente == [v]` y `sumidero == [u]` con el instrumento
real (`geometria.scc_ids` y `geometria.condensacion`).

**Umbral relativo (`umbral_relativo.json`, `tasa_relay.json`).**

- 16 compuertas: 12 homogéneas (`|C| ≥ 1` y 11 relativas `|C| ≥ ⌈τ|L|⌉`, `τ` de
  `1/100` a `1/2`) y 4 absolutas `|C| ≥ 2, 3, 4, 5`.
- Bajo las 12 homogéneas, T2 no rompe ninguna de las 6,775 filas y dobla exactamente
  los cuatro escalares.
- Bajo `|C| ≥ 2`, T2 rompe 6,700/6,775 filas (98.89 %; T3 394/408 = 96.56 %); bajo
  `|C| ≥ 3, 4, 5` rompe 74, 105 y 56 filas.
- `relay` base: 6,775/6,775 bajo `|C| ≥ 1` (T3 408); 75 bajo `|C| ≥ 2` (T3 14); 42 bajo
  `|C| ≥ 1/2|L|`.
- Conclusión: la "destrucción del 96.6 % del relevo" es un artefacto de la compuerta
  absoluta `|C| ≥ 2`, no una medida de fragilidad.

---

## 2. Línea de commits y adds

| hito | commit(s) | aporte | prerregistro | estado epistémico |
|---|---|---|---|---|
| **M1** | `9523ed7` (tag `corte-m1-v1`) | Lema 1, certificado exhaustivo, umbral relativo, contrato de medida | — | teorema + identidad + artefacto metodológico |
| **M1.1** | `c687e2f` | `CONTRATO_CLI.md`; precisión del mínimo `λ` de P2 y del truncado de `d2` | — | documental |
| **M1.2** | `e456554` | `control_lam4.py/json`: dónde aparece `λ = 4` y con qué frecuencia (6,775 cortes; 123 `λ = 4`: 76 con cadena, 47 sin; T3 8 con cadena, 0 sin; test exacto hipergeométrico) | — | control empírico descriptivo |
| **M1.3** | `1587fba` | `teorema_diamante.py/json`: teorema del mínimo (`sin cadena ⇒ λ ≥ 4`) y tres censos independientes | — | **teorema demostrado** + verificación exacta |
| **M1.4** | `f7a060a` | `anatomia_lam4.py/json`: anatomía de los 47 `λ = 4` sin cadena y 76 con cadena; `nulo_grados.py/json`: nulo Maslov–Sneppen de grados preservados (57 paquetes, `R = 64`, semilla 20261228, `10·m` swaps) | — (control documentado en `LEMA` §5.1) | contraste empírico |
| **M1.5** | `83c6a66` | `control_cola_pesada.py/json`: top-5 de wheels_29 (`twilio`, `stripe`, `prefect`, `wandb`, `pinecone`; 1,908 cortes) contra el nulo; `cruce_p1_hojas.py/json`: 344 enlaces de Pestaña 7, 507 arcos hoja confirmados en grafo sellado (8.60 % del `λ = 2` del corpus) | — (control documentado en `LEMA` §5.1) | contraste empírico |
| **M1.6** | `806ac76` | `residuo_lam2_dc.py/json`: 5,891 cortes `λ = 2` por `dc` y firma `(in, out)`; reconciliación P7 vs wheels_29; correspondencia exacta con `M` de incidencia (`tr(M) = pure2 = 21`, `Σ_{i≠j} M_ij = chains = 946`, `leaves = 967`) | — (control documentado en `LEMA` §5.1) | contraste empírico + identidad de conteo |
| **M1.7** | `21c10bf` → `43b1cc9` | cinco hipótesis pendientes y compuerta B | `PREREGISTRO_M1_7.md` | contrastes prerregistrados |
| **M1.8** | `a5df7a7` → `1e7ad7f` | residuo doble de M1.7 sobre los 39 paquetes libres de M1.4 | `PREREGISTRO_M1_8.md` | contrastes prerregistrados |
| **M1.9** | `55640d1` → `9801e32` | segundo nivel de la compuerta B: grados exactos `(i,o)`, `L_e`, `D_e`, `E`, `W`, `Q` | `PREREGISTRO_M1_9.md` | contrastes prerregistrados |
| **M1.10** | `6835ec5` → `b77caec` | nulo emparejado por selección sobre los 14 paquetes de wheels_29 excluidos de M1.4 | `PREREGISTRO_M1_10.md` | contraste prerregistrado |
| **M1.11** | `597a99e` → `ec33ef6` | polaridad de `lado` y reversión por escala en 57 paquetes (4,183 cortes reales) | `PREREGISTRO_M1_11.md` | contraste prerregistrado |
| **M1.12** | `da8b453` → `abf6f32` | nulo extendido a 71 paquetes; escala, concentración de grado y unidad de paquete | `PREREGISTRO_M1_12.md` | contraste prerregistrado |
| **M1.13** | `7580ff4` → `b1c1357` | censo de los 149 paquetes (9,536 réplicas), anatomía mecánica de `lado` en `λ = 2`, cota `λ = 4 ⇒ dc ≥ 3` | `PREREGISTRO_M1_13.md` | identidades/cotas exactas + contrastes de muestra |
| **M1.15** | `d1b25b3` → cierre M1.15 | re-extracción T3 solo-valor: 10,039 → 7,983 aristas, 408 → 194 cortes, destino de los 408, SCC, P1/P2 y polaridad antes/después; P1 y P2 `FALSADA`, global `T3_CAMBIA_CON_LEY_FALSADA` | `PREREGISTRO_M1_15.md` | corte metodológico de extracción; hallazgo negativo de robustez; regla de parada aplicada |
| **M2 OOS** | `e99e817` → cierre M2 | validación fuera de muestra de P1/P2 en 9 paquetes retenidos de `estados65`: `G_all` 182 cortes y `G_valor` 133 cortes; P1 y P2 `FALSADA` en ambos, global `NINGUNA_SOBREVIVE`; guarda 315/315 | `PREREGISTRO_M2_OOS.md` | contraste fuera de muestra prerregistrado; hallazgo negativo; regla de parada aplicada |
| **M3 theta** | `61c71df` → cierre M3 | reducción transitiva `H` de `Cond(L − e)`, exceso `μ = |E(H)| − (λ − 1)` y familia theta (`μ = 1`) sobre 149 paquetes / 6,775 cortes: 96 theta en 355 no-cadena (`27.04 %`); tres hipótesis falsadas (`NO_DOMINA_THETA`, `NO_DOMINA_EN_NINGUNA`, `NO_DOMINA_THETA`); Proposiciones 1–5 verificadas 6,775/6,775 | `PREREGISTRO_M3_THETA.md` | contraste prerregistrado; teoremas/identidades + resultado empírico negativo; regla de parada aplicada |
| **M4 ancho** | `d535f1e` → cierre M4 | ancho `w(P)` del poset de alcanzabilidad de `Cond(L − e)` sobre 149 paquetes / 6,775 cortes: 96 ancho 2 en 355 no-cadena (`27.04 %`), 0/259 con `μ ≥ 2`; tres hipótesis falsadas (`NO_DOMINA_ANCHO2`, `NO_DOMINA_EN_NINGUNA`, `NO_DOMINA_ANCHO2`); Proposiciones 1–5 y 355 certificados de ancho | `PREREGISTRO_M4_ANCHO.md` | contraste prerregistrado; teoremas/identidades + resultado empírico negativo; regla de parada aplicada |
| **M5 cota** | `20c32e3` → cierre M5 | cota `w(P(H)) ≤ μ(H) + 1` y holgura `δ = μ + 1 − w` sobre 149 paquetes / 6,775 cortes y DAGs válidos `1 ≤ n ≤ 5` (10,831): `C5_CORPUS = IDENTIDAD_VERIFICADA` (0 violaciones), `C5_DAGS_N5 = SIN_CONTRAEJEMPLO`, `C5_E_DAGS_N5 = CONFIRMADA`, `C5_E_CORPUS = REFUTADA` (1 falso negativo en T3); Proposiciones 1–3 | `PREREGISTRO_M5_COTA.md` | teorema/identidad + refutación prerregistrada; sin ley empírica nueva; regla de parada aplicada |
| **M6 holgura** | `64a774e` → cierre M6 | descomposición exacta `δ = δ_arb + κ` con `L* = n − ν_T` (T6.1), `δ_arb = 0 ⇔ a_FM = 0` (T6.2) y `δ = 0 ⇔ a_FM = 0 ∧ ν_T = ν_C` (C6.3) sobre 149 paquetes / 6,775 cortes y DAGs válidos `1 ≤ n ≤ 5` (10,831): `T6_1_CORPUS`/`T6_1_DAGS_N5 = IDENTIDAD_VERIFICADA`, `T6_2_CORPUS`/`T6_2_DAGS_N5 = CONFIRMADA`, `C6_3_CORPUS`/`C6_3_DAGS_N5 = CONFIRMADA` (6,775/6,775, 6,747/6,747, 10,831/10,831); Proposiciones 1–3 | `PREREGISTRO_M6_HOLGURA.md` | teoremas demostrados + certificados exactos; sin ley empírica nueva; regla de parada aplicada |
| **M7 cadenas** | `44d5393` → cierre M7 | caracterización `p(H) = n − ν_T`, `ν_T = ν_C ⇔ p = w`, `p − w = κ` (T7.1), descomposición de `κ` por caminos alternantes `|A_+| − |A_-| = κ`, `|A_+| ≥ κ`, salto en cada `A_+` y `κ > 0 ⇔ |A_+| > 0` (T7.2), y criterio `δ = 0 ⇔ a_FM = 0 ∧ p = w` (C7.1) sobre 149 paquetes / 6,775 cortes y DAGs válidos `1 ≤ n ≤ 5` (10,831): `T7_1_CORPUS`/`T7_1_DAGS_N5 = IDENTIDAD_VERIFICADA`, `T7_2_CORPUS`/`T7_2_DAGS_N5 = IDENTIDAD_VERIFICADA`, `C7_1_CORPUS`/`C7_1_DAGS_N5 = CONFIRMADA` (6,775/6,775, 178 `A_+`, 6,747/6,747, 10,831/10,831); Proposiciones 1–3 | `PREREGISTRO_M7_CADENAS.md` | teoremas demostrados + certificados exactos; anatomía descriptiva de 6 cortes `κ > 0`; sin ley empírica nueva; regla de parada aplicada |
| **CLI** | cierre CLI | `cli_fragilidad.py/json`: implementación de `CONTRATO_CLI.md` (M1.1): P1 y P2 con denominador, guarda *fail-closed* del lema siempre activa, T2/`relay` fuera; aceptación 6,775 cortes y guarda 6,775/6,775 (T3 408/408) | — (contrato en M1.1, `c687e2f`) | implementación del contrato; sin hipótesis nueva ni cambio de P1/P2 |

### 2.1 Resumen de veredictos M1.7–M1.15, M2 OOS, M3 theta, M4 ancho, M5 cota, M6 holgura y M7 cadenas

Los ids son los del campo `veredictos` de cada `hipotesis_m1_N.json`.

- **M1.7** (`43b1cc9`): `H_SIGNATURE_M` `VALIDADA` (29/29 paquetes, identidad de
  conteo); `H_6_NOFORZADOS` `NO_FORZADO` (`T = 6`, media nula 1.8125, `p_ge = 1/65`);
  `H_DC2_FAMILIA` `RECHAZA` (`wheels_29` `rho = +0.209609`, `p_le = 3505/4097`);
  `H_ABS2_NULO` `FORZADA_POR_GRADOS` (real 99.760937 %, mediana nula 99.9037 %);
  `H_LAMBDA4_CON` `DEPENDIENTE_DEL_AMBITO`; compuerta B
  `ASIMETRIA_NO_FORZADA_POR_GRADOS` (`D = −809` real, nulo medio `−695.046875`,
  `p_le = 1/65`).
- **M1.8** (`1e7ad7f`): `H_PURE2_M14` `COMPATIBLE_CON_GRADOS` (`T = 9`, media nula
  8.703125, `p_ge = 31/65`); `H_RESIDUO_LAM2_M14` `COMPATIBLE_CON_GRADOS` (`T = 10`,
  media nula 3.65625, `p_ge = 2/65`); `H_RESIDUO_PURE2` `COMPATIBLE_CON_GRADOS`
  (`J = 28`, media nula 21.0625, `p_ge = 9/65`); solape `SOLAPE_NO_EXCESIVO`
  (`O = 2`, `P = 2962/9139`).
- **M1.9** (`9801e32`): `H_B_EXCESO` `EXCESO_DE_GRADO_NO_FORZADO_POR_GRADOS`
  (`E = 6,084` real, media nula 4,837.28125, `p_ge = 1/65`); `H_B_ASIM_PONDERADA`
  `ASIMETRIA_PONDERADA_NO_FORZADA_POR_GRADOS` (`W = −722` real, media nula
  `−448.28125`, `p_le = 1/65`; `D_{e=1}` extremo `p_le = 1/65`, `D_{e≥2}`
  compatible `p_le = 4/65`); `H_B_MEZCLA`
  `MEZCLA_CONCENTRADA_NO_FORZADA_POR_GRADOS` (`Q = 736,823` real, media nula
  538,161.453125, `p_ge = 1/65`). Señal concentrada en wheels_29.
- **M1.10** (`b77caec`): `1` `DEFICIT_LAMBDA4_CON_NO_EXPLICADO_POR_SELECCION`
  (real `7/954 = 0.007337`, media nula seleccionada 0.023561, rango
  `[0.016341, 0.038797]`, `p_le = 1/65`); `2`
  `CONCENTRACION_EN_CON_NO_EXPLICADA_POR_SELECCION` (`p_le = 1/65`);
  `3`–`5` `COMPATIBLE_CON_SELECCION` (entre ellos la tasa sin cadena de P2:
  media nula seleccionada 0.071386, `p_ge = 2/65`); `6`
  `EXCESO_NO_EXPLICADO_POR_SELECCION` (P1, `p_ge = 1/65`); `7`
  `SUPRESION_CONCENTRADA_EN_CON_SOSTENIDA` (`R_cs_sel = 2.940847`). Sólo 44/64
  réplicas coinciden en conjunto con el top-5 observado, 3 en orden.
- **M1.11** (`ec33ef6`): primario `H_LADO_LAMBDA2_WHEELS`
  `POLARIDAD_MAS_RETURN_QUE_GRADOS`; secundarios `1_D_sin_wheels_29` y
  `2_D_long_wheels_29` `CONTRASTE_MAYOR_QUE_GRADOS`; `3_p_sin_wheels_29` y
  `4_p_long_wheels_29` `POLARIDAD_MAS_FORWARD_QUE_GRADOS`; `5_p_lam2_T3` y
  `6_p_lam2_pypi_90` `COMPATIBLE_CON_GRADOS`; `7_p_lam2_agregado`
  `POLARIDAD_MAS_RETURN_QUE_GRADOS`; `8_D_sin_agregado` y `9_D_long_agregado`
  `CONTRASTE_MAYOR_QUE_GRADOS`.
- **M1.12** (`abf6f32`): primario `H_WHEELS_SIN_GIGANTES`
  `POLARIDAD_MAS_FORWARD_QUE_GRADOS`; gigantes `anthropic`/`openai`
  `POLARIDAD_MAS_RETURN_QUE_GRADOS`; wheels_29 completo
  `POLARIDAD_MAS_RETURN_QUE_GRADOS`; wheels chicos (23) `POLARIDAD_MAS_FORWARD_QUE_GRADOS`;
  rango grandes vs chicos `COMPATIBLE_CON_RANGO`; asociación de escala positiva en
  57 paquetes (`n`, `m`, densidad) y en wheels_29 para densidad
  (`ASOCIACION_POSITIVA`), compatible con permutación para `n`/`m` en wheels_29;
  concentración vs nulo `CONCENTRACION_ASOCIADA_NEGATIVA` (3 covariables);
  concentración vs residuo `RESIDUO_ASOCIADO_COMPATIBLE` (3 covariables).
- **M1.13** (`b1c1357`): primario `H_CENSO_149_POLARIDAD`
  `COMPATIBLE_CON_GRADOS` (`p_lam2 = −479/5891 = −0.081310`, media nula
  `−0.073993`, rango `[−0.083104, −0.066472]`, `p_le = 3/65`); `2_p_lam2_wheels_29`
  `POLARIDAD_MAS_RETURN_QUE_GRADOS` (`p_le = 1/65`); `7_p_sin_cadena_149`
  (`49/71`) y `8_p_long_con_cadena_149` (`118/529`)
  `POLARIDAD_MAS_FORWARD_QUE_GRADOS` (`p_ge = 1/65`); `9`/`10` (`λ = 4` con/sin
  cadena) `COMPATIBLE_CON_GRADOS`; `11_anatomia_lado_lam2_149` `ANATOMIA_EXACTA`;
  `12_identidad_mecanica_lam2_149` `IDENTIDAD_MECANICA_EXACTA`;
  `13_anatomia_lado_lam2_nulo_149` `ANATOMIA_EN_NULO_EXACTA`;
  `14_anatomia_lambda4_dc_ge3_149` `COTA_DC_LAMBDA4_EXACTA` (real: 123 cortes
  `λ = 4`, `dc_min = 3`, 0 violaciones; nulo: 13,448 cortes `λ = 4`, `dc_min = 3`,
  0 violaciones). Todos los `1`–`6` de polaridad `λ = 2` por ámbito son compatibles
  salvo wheels_29. El resto de secundarios y los agregados exactos están en
  `hipotesis_m1_13.json`; `validaciones` y `secundarios` no tienen fallos.
- **M1.15** (cierre M1.15): `veredicto_global = T3_CAMBIA_CON_LEY_FALSADA`;
  `P1 = FALSADA` (`λ = 2`: 146/194 = 73/97 = 75.25 %, fuera de la banda 80–90 %;
  cola pesada `λ_max = 27` sí); `P2 = FALSADA` (sin cadena 17/194 = 8.76 %, fuera
  de la banda 4–7 %; `λ ≥ 4` se cumple, mínimo 4). Validaciones 0 fallos:
  integridad, autotests del clasificador 27/27, nodos y contención, reproducción
  exacta de los 408 cortes de antes (0 discrepancias) y determinismo. Grafo:
  `E_T3 = 10,039` → `E_valor = 7,983` (79.52 %), `E_solo_tipo = 2,056`,
  `E_mixta = 329`; SCC: `L_max 144 → 61`, `scc_ge2 65 → 41`, 13 paquetes pierden
  `|L| ≥ 2`. Cortes: 408 → 194; destino de los 408: 87 iguales, 61 cambian, 260
  ausentes, 46 nuevos; vista viva secundaria 17 paquetes con 194 cortes y mismos
  veredictos. Resultado negativo de robustez bajo extracción solo-valor: no se
  reinterpreta, no se abre variante y el corte se detiene según la regla de parada.
- **M2 OOS** (cierre M2): `veredicto_primario = NINGUNA_SOBREVIVE`;
  `P1_primario = FALSADA` (`λ = 2`: 141/182 = 77.47 %, fuera de 80–90 %;
  `λ_max = 14`, sin cola > 20); `P2_primario = FALSADA` (sin cadena 15/182 =
  8.24 %, fuera de 4–7 %; `λ ≥ 4` se cumple, mínimo 4). Secundario `G_valor`:
  `P1 = FALSADA` (85/133 = 63.90 %, `λ_max = 18`) y `P2 = FALSADA` (17/133 =
  12.78 %, mínimo 4), `veredicto = NINGUNA_SOBREVIVE`. Grafo primario: 9
  paquetes, 725 nodos, 2,229 aristas `G_all` (2,009 en `G_valor`), 18 SCC de
  tamaño ≥ 2 (`G_valor` 13), `L_total = 273` (`G_valor` 170), `L_max = 117`
  (`G_valor` 50). Guarda del lema: 182/182 en `G_all` y 133/133 en `G_valor`
  (315 comprobados, 0 fallos); P2 estructural `todos_lam_ge4 = true` en ambos.
  Validaciones 0 fallos (integridad, muestra, grafo, guarda, P2 estructural y
  determinismo). Resultado negativo fuera de muestra: no cambia P1/P2 en T3 ni
  en M1.15, no declara ley nueva y no abre variante; la extracción de
  `estados65` no es comparable byte a byte con la sellada de T3.
- **M3 theta** (cierre M3): `H_M3_THETA_CORPUS = NO_DOMINA_THETA`
  (`96/355 = 0.270422`, 27.04 %; `μ_max = 2247`),
  `H_M3_THETA_FAMILIAS = NO_DOMINA_EN_NINGUNA` (`T3` 8/23 = 34.78 %,
  `wheels_29` 79/300 = 26.33 %, `pypi_90` 9/32 = 28.12 %) y
  `H_M3_THETA_SIN_LAMBDA4 = NO_DOMINA_THETA` (`49/308 = 0.159090`, 15.90 % con
  `λ ≥ 5`). Validaciones 0 fallos: integridad (hashes de `marco.py`,
  `geometria.py`, `exacto.py` y prerregistro), reproducción sellada 149
  paquetes / 6,775 cortes / 75,094 campos con 0 discrepancias, guarda del Lema 1
  6,775/6,775, teorema `μ` 6,775/6,775, autotests sintéticos 5/5 y determinismo
  (0 `float`, 0 rutas absolutas). Las Proposiciones 1–5 (`μ ≥ 0` e identidades
  de exceso de salida/entrada, `μ = 0 ⇔ cadena`, `μ = 1 ⇔ theta`, no-cadena
  `⇒ λ ≥ 4`, `λ = 4` no-cadena `⇒` diamante) son teoremas/identidades sobre
  `Cond(L − e)`; las tres hipótesis empíricas quedan falsadas en corrida única y
  no se declara ley nueva ni se abre variante.
- **M4 ancho** (cierre M4): `H_M4_ANCHO2_CORPUS = NO_DOMINA_ANCHO2`
  (`96/355 = 0.270422`, 27.04 %; `ancho_max = 1134`),
  `H_M4_ANCHO2_FAMILIAS = NO_DOMINA_EN_NINGUNA` (`T3` 8/23 = 34.78 %,
  `wheels_29` 79/300 = 26.33 %, `pypi_90` 9/32 = 28.12 %) y
  `H_M4_ANCHO2_MULTI = NO_DOMINA_ANCHO2` (`0/259 = 0.000000` con `μ ≥ 2`).
  Validaciones 0 fallos: integridad (hashes de `marco.py`, `geometria.py`,
  `exacto.py`, M3 y prerregistro), reproducción sellada 149 paquetes / 6,775
  cortes / 75,094 campos con 0 discrepancias, coherencia M3 355 cortes /
  1,420 campos, guarda del Lema 1 6,775/6,775, identidades y certificados de
  ancho 355 (descomposición en `w` cadenas y anticadena testigo), autotests
  sintéticos 7/7 y determinismo (0 `float`, 0 rutas absolutas). Las
  Proposiciones 1–5 (`w = 1 ⇔ cadena`, `theta ⇒ w = 2`, no-cadena
  `2 ≤ w ≤ λ − 2`, `λ = 4` no-cadena `⇒ w = 2`, y `w = 2 ⇏ μ = 1` con dos
  testigos sintéticos) son teoremas/identidades sobre `Cond(L − e)`; las tres
  hipótesis empíricas quedan falsadas en corrida única y no se declara ley
  nueva ni se abre variante. En el corpus `w = 2` coincide exactamente con
  `theta` (96/96) y todos los cortes con `μ ≥ 2` tienen `w ≥ 3`; es observación
  descriptiva, no una ley (la Proposición 5 exhibe DAG con `μ ≥ 2` y `w = 2`
  fuera de la muestra).
- **M5 cota** (cierre M5): `C5_CORPUS = IDENTIDAD_VERIFICADA` (6,775/6,775
  cortes, 0 violaciones; `holgura_min = 0`, `holgura_max = 1,114`, `w_max =
  1,134`, `μ_max = 2,247`); `C5_DAGS_N5 = SIN_CONTRAEJEMPLO` (10,831 DAGs
  válidos `1 ≤ n ≤ 5`, 0 violaciones); `C5_E_DAGS_N5 = CONFIRMADA`
  (10,831/10,831); `C5_E_CORPUS = REFUTADA` (6,747 igualdades, 6,746 en
  `E_M5`, 6,774 aciertos, 0 falsos positivos, 1 falso negativo: el testigo
  `T3:nest:packages/common:index.ts→pipes/index.ts`, `λ = 17`, `μ = 9`,
  `w = 10`, `δ = 0`, `P ∉ E_M5`). Validaciones 0 fallos: integridad (hashes de
  `marco.py`, `geometria.py`, `exacto.py`, M3, M4 y prerregistro), reproducción
  sellada 149 paquetes / 6,775 cortes / 75,094 campos, coherencia M3 y M4
  (355 cortes / 1,420 campos cada una), guarda del Lema 1 6,775/6,775,
  identidades `μ = μ_out = μ_in` 6,775/6,775, autotests sintéticos 10/10 y
  determinismo (0 `float`, 0 rutas absolutas). Las Proposiciones 1–3 (cota
  general `w(P(H)) ≤ μ(H) + 1`, dirección `P ∈ E_M5 ⇒ δ = 0` y refutación de
  C5-E con el testigo T3) son teorema/identidad + refutación; `E_M5` no se
  modifica tras ver los datos, no se abre variante ad hoc y no se declara ley
  empírica nueva. La confirmación de C5-E en `n ≤ 5` es una observación finita,
  no una equivalencia general.
- **M6 holgura** (cierre M6): `T6_1_CORPUS = IDENTIDAD_VERIFICADA` y
  `T6_1_DAGS_N5 = IDENTIDAD_VERIFICADA` (6,775/6,775 cortes con `L* = n − ν_T`,
  `δ = δ_arb + κ`, `δ_arb ≥ 0`, `κ ≥ 0`, `w = n − ν_C` y 6,775 arborescencias
  certificadas; 10,831/10,831 DAGs válidos `1 ≤ n ≤ 5`); `T6_2_CORPUS =
  CONFIRMADA` y `T6_2_DAGS_N5 = CONFIRMADA` (26 cortes con `F→M`, 6,749 sin
  `F→M`, 6,775/6,775 confirmados; 10,831/10,831 en `n ≤ 5`); `C6_3_CORPUS =
  CONFIRMADA` y `C6_3_DAGS_N5 = CONFIRMADA` (6,747 igualdades, 6,747 criterio,
  6,775 aciertos, 0 FP, 0 FN; 10,831/10,831 en `n ≤ 5`, todos con `δ = 0`).
  Globales: `δ` `0..1,114`, `δ_arb` `0..944`, `κ` `0..170`, `ν_T` `1..747`;
  26 cortes con `F→M` y 6 cortes con `κ > 0`. Validaciones 0 fallos:
  integridad, reproducción 75,094 campos, coherencia M3 y M4 (355 cortes /
  1,420 campos cada una), coherencia M5 (355 cortes / 2,130 campos), guarda
  del Lema 1 6,775/6,775, autotests sintéticos 11/11 y determinismo (0 `float`,
  0 rutas absolutas). Las Proposiciones 1–3 (descomposición exacta,
  caracterización de `δ_arb = 0` y criterio exacto C6.3) son teoremas
  demostrados; no se reabre M1.15/M2/M3/M4/M5 y no se declara ley empírica
  nueva.
- **M7 cadenas** (cierre M7): `T7_1_CORPUS = IDENTIDAD_VERIFICADA` y
  `T7_1_DAGS_N5 = IDENTIDAD_VERIFICADA` (6,775/6,775 cortes con `p = n − ν_T`,
  `p = w + κ`, `p = L*`, `ν_T = ν_C ⇔ p = w` y 6,775 cubrimientos certificados;
  10,831/10,831 DAGs válidos `1 ≤ n ≤ 5`); `T7_2_CORPUS =
  IDENTIDAD_VERIFICADA` y `T7_2_DAGS_N5 = IDENTIDAD_VERIFICADA` (6,775/6,775
  confirmados, 178 caminos `A_+`, 0 `A_-`, cada `A_+` con salto; 10,831/10,831
  en `n ≤ 5` con `A_+ = A_- = ∅`); `C7_1_CORPUS = CONFIRMADA` y
  `C7_1_DAGS_N5 = CONFIRMADA` (6,747 igualdades, 6,747 criterio, 6,775
  aciertos, 0 FP, 0 FN; 10,831/10,831 en `n ≤ 5`). Globales: 6,769 cortes
  saturados (`ν_T = ν_C`) y 6 no saturados (`κ > 0`, los 6 de M6: `wheels_29`
  5 y `pypi_90` 1), `p` `1..1,304`, 6,747 igualdades y 22 cortes saturados con
  `a_FM > 0`. Validaciones 0 fallos: integridad, reproducción 75,094 campos,
  coherencia M3/M4 (355 cortes / 1,420 campos cada una), M5 (355 / 2,130), M6
  (355 / 4,970), guarda del Lema 1 6,775/6,775, autotests sintéticos 11/11 y
  determinismo (0 `float`, 0 rutas absolutas). Las Proposiciones 1–3
  (caracterización por cadenas saturadas, descomposición de `κ` por caminos
  aumentantes y criterio estructural C7.1) son teoremas demostrados; la anatomía
  de los 6 cortes `κ > 0` es descriptiva; no se reabre M1.15/M2/M3/M4/M5/M6 y
  no se declara ley empírica nueva.

- **CLI de fragilidad** (contrato M1.1, cierre CLI): `cli_fragilidad.py`
  implementa `CONTRATO_CLI.md` sin cambiar el contrato ni medir una hipótesis
  nueva. Aceptación sobre los 6,775 cortes sellados (T3 408 + wheels_29 5,780 +
  pypi_90 587): P1 `CUMPLE` en las tres familias y en el total (`λ = 2`:
  T3 330/408 = 80.88 %, wheels 5,074/5,780 = 87.78 %, PyPI 487/587 = 82.96 %,
  total 5,891/6,775 = 86.95 %; `λ_max` total 2051 > 20); P2 `CUMPLE` por su
  única señal, la tasa sin cadena (T3 23/408 = 5.63 %, wheels 300/5,780 = 5.19 %,
  PyPI 32/587 = 5.45 %, total 355/6,775 = 5.23 %; mínimo observado `λ = 5` en
  T3 y `λ = 4` en wheels, PyPI y total; `λ ≥ 4` es teorema y no se reporta como
  señal). Guarda del lema *fail-closed* en todos los cortes: 6,775/6,775
  comprobados, 0 fallos (T3 408/408); validaciones 0 fallos (integridad,
  aceptación, guarda, P2 estructural, determinismo, 0 `float`, 0 rutas
  absolutas). `λ` no depende de la compuerta; `T2`, `relay`, P3 y P5 quedan
  fuera de la salida.

Ninguno de M1.4–M1.15, M2 OOS, M3 theta, M4 ancho, M5 cota, M6 holgura ni M7
cadenas se promueve a ley empírica. Tras M1.15 no se declara ley empírica nueva: P1 y P2,
que eran las dos únicas leyes empíricas del corte M1 sobre el grafo T3 sellado
(P2 sólo en su tasa; `λ ≥ 4` es el Teorema 5), quedan `FALSADA` en la variante
de extracción solo-valor de M1.15 y el corte se detiene. M2 OOS mantiene el
resultado negativo fuera de muestra, M3 theta añade teoremas/identidades sobre
el Hasse de `Cond(L − e)` junto con la falsación de sus tres hipótesis empíricas,
M4 ancho añade teoremas/identidades sobre el ancho del poset de alcanzabilidad
junto con la falsación de sus tres hipótesis, M5 cota demuestra la cota general
`w(P(H)) ≤ μ(H) + 1` (Proposición 1) y refuta la caracterización de igualdad
C5-E con un testigo de T3, y M6 holgura demuestra la descomposición exacta
`δ = δ_arb + κ`, la caracterización `δ_arb = 0 ⇔ a_FM = 0` y el criterio exacto
de igualdad C6.3, y M7 cadenas demuestra la caracterización `p(H) = n − ν_T(H)`
con `ν_T = ν_C ⇔ p = w` y `p − w = κ` (T7.1), la descomposición de `κ` por
caminos alternantes (T7.2) y el criterio estructural `δ = 0 ⇔ a_FM = 0 ∧ p = w`
(C7.1), sin reabrir M1.15/M2/M3/M4/M5/M6 ni declarar ley nueva.

---

## 3. Hashes de scripts y salidas

### 3.1 Núcleo y certificados base

| archivo | sha256 | commit de origen |
|---|---|---|
| `geometria.py` | `b905415e3e719e4d11cf61a315c6969a153035a4730a6007638e8cc5b69636ef` | `9523ed7` |
| `exacto.py` | `68a38bff923f7b81932f58d27010284389db79a2aa04e33b41dfcd4ea0f00f8d` | `9523ed7` |
| `marco.py` | `053188c5a1de3883cc855a1dbd6bae2af0fb76c3bcaa617c77bd0b537b45e6d1` | `9523ed7` |
| `certificado_lema.py` | `1d573cef02e62ea80d62383e325b2aa6d7b5bfc089cc910ea306473c00fbadcf` | `9523ed7` |
| `certificado_lema.json` | `d881530e35f534659ca15206772dd55bfdef7f5183c8808a3d63c254205810ee` | `9523ed7` |
| `umbral.py` | `3fd2fbcdb1e3020e43e484d9269f86058519a0ab9e9d56d989d7d4b94e49365f` | `9523ed7` |
| `umbral_relativo.json` | `255a31a175635f70b58eeaa5fedb2dcb5a7635bc301d720ecb7eb300c8390ae9` | `9523ed7` |
| `tasa_relay.py` | `e39cb653a659f51c5bae6753fff592bf6950b5fc89011d33c83dd26318f6d1dd` | `9523ed7` |
| `tasa_relay.json` | `b89c0e01d6c4076d15e417e83cc1ca4958a77a596caec709d18999996da01d5f` | `9523ed7` |
| `t1_fugas.py` | `478a7d04d938019de04d06ac8a5b2027af091cf17fd8ad438e9f5293d36db9ab` | `9523ed7` |
| `t1_fugas.json` | `f1fa0a2d654895794e75399fab13bed16c963caf7619d4403365578099400033` | `9523ed7` |
| `informe_umbral.py` | `1937db74fdafd30fe3063ae3e037ce5fb83160df4e20c6610b7f674c4a151c1d` | `9523ed7` |
| `sellar.py` | `42038224c99ac45eceeab6dbb7b0a7423d2b51c80d453a7ee4d6a2e312130003` | `9523ed7` |
| `control_lam4.py` | `d6900a00e55e50cdf0adb558b67cec8df123f3a75afad312ca22189f5aa1b612` | `e456554` |
| `control_lam4.json` | `5e250eca457c7ae0de82d5bd6c131540e5ccc5a41e2976fafd6d3859912f492e` | `e456554` |
| `teorema_diamante.py` | `46fe940bc967d58996f35650702278cbc0999ab4f261c1c70fd13baded4aec12` | `1587fba` |
| `teorema_diamante.json` | `c89c837cca64562f66cc1dff9a5e788ce05ab53e1b58bcaa70cd135bec80e5ee` | `1587fba` |
| `anatomia_lam4.py` | `b8ad68c4dbe741ef814041dc8fa0e7c7cd7678644afb1bf90f1b4af2f13f6c07` | `f7a060a` |
| `anatomia_lam4.json` | `696d284da1fec4415743a19b39ebc2059058ad1fbf79cb3aa84b7ffabe44be4f` | `f7a060a` |
| `nulo_grados.py` | `3dc69e6103df918ea113e91eacdbcaf7779029ea2c708598a0b1d467a4a73504` | `f7a060a` |
| `nulo_grados.json` | `f1f82d328e59f385046b5fc3bd9795cc20ea31227a2300f2e2c6344fd1d43674` | `f7a060a` |
| `control_cola_pesada.py` | `3a0f50835f6500739429e4e8875102b02fcc9b6386994df46a42a13b90073d68` | `83c6a66` |
| `control_cola_pesada.json` | `d95e9ae3d4137eea7bd8258903f87e7db3962dc42e228df413a633311f846d38` | `83c6a66` |
| `cruce_p1_hojas.py` | `e93b2aebd194033ec4a4718ba4c01bf46be2365cc2e07a8983d2375a452e12c2` | `83c6a66` |
| `cruce_p1_hojas.json` | `baf8f02ffc0c9846c3a2f173d1dbf463aabf4c480de98f03e053e6ea590685b3` | `83c6a66` |
| `residuo_lam2_dc.py` | `08dd3113a38aca691104d3a415aa6cca6b40f488061ba2fc2d60caeed793be4d` | `806ac76` |
| `residuo_lam2_dc.json` | `85287810227abcbce7bccf476da38747717e5482b3190283ada02701291d44bb` | `806ac76` |

### 3.2 Addendas prerregistradas (M1.7–M1.15, M2 OOS, M3 theta, M4 ancho, M5 cota, M6 holgura y M7 cadenas)

| hito | prerregistro | commit prerreg. | sha256 prerregistro | script | sha256 script | JSON | sha256 JSON | commit resultado |
|---|---|---|---|---|---|---|---|---|
| M1.7 | `PREREGISTRO_M1_7.md` | `21c10bf` | `f7351362bec2b6a37605b9c94593e07eefee0fc0701b2f8117c0bbc820bed800` | `hipotesis_m1_7.py` | `20505595ad2a3ed01770f5aa30eeb2f04b0d061d0a55140ad2e4c95946dba476` | `hipotesis_m1_7.json` | `2967721de353e8a004455ee692368ab7a232f8d5cb59ef5cb6c548e271183182` | `43b1cc9` |
| M1.8 | `PREREGISTRO_M1_8.md` | `a5df7a7` | `192268ff7e0c9887493044ecbbe88b70db528464c4e6e4f5ba09f732a7b43090` | `hipotesis_m1_8.py` | `70c9d8dd46099e8bc41c81b1177e9e0f2df17befefd2c1390d0133959da8fd24` | `hipotesis_m1_8.json` | `4ac1175591a71089d233c4e22bfb5bff844c1898e633abbf9af7b7808a29034c` | `1e7ad7f` |
| M1.9 | `PREREGISTRO_M1_9.md` | `55640d1` | `21aab602004b6887417116eb9300dfd449ba32cf9b2659a590dfa8ddd47ab0c9` | `hipotesis_m1_9.py` | `5b5e53c9eda6bb3b0d98f626e75d6448fbccddd1e76614e5ad18c80c40997903` | `hipotesis_m1_9.json` | `868e7dc19f28e1e2e1f45e91b9362bea379e5e15c46523c355c5ccdd1d82b795` | `9801e32` |
| M1.10 | `PREREGISTRO_M1_10.md` | `6835ec5` | `6ff6d854716aeb25a5568f95bd870b11526a39844b3d2d0e057daeafd2ad09d0` | `hipotesis_m1_10.py` | `56eb49f856cefa6bdbebaa41156985acd356181b4f0ae19bbee81de672a19301` | `hipotesis_m1_10.json` | `9141c755ae42ea75855ca838e232b2e468aa2c69c6a07243a58ed8cba7573724` | `b77caec` |
| M1.11 | `PREREGISTRO_M1_11.md` | `597a99e` | `bc6d096855994bc068f1657bd23747f8dc52bce5acc1367aa271215c7204098d` | `hipotesis_m1_11.py` | `983e5cdc096c2befef70b72f8332b743d29fa36df9e2f2a78251e6a0e4740c8f` | `hipotesis_m1_11.json` | `089458c5f27e15fad93d09e8429e8dc2758a5d27970c577609f5ff3450f2533c` | `ec33ef6` |
| M1.12 | `PREREGISTRO_M1_12.md` | `da8b453` | `2a9e39e637b129736889104a7ca07dc2e5f035d1725b0ec8141edbbc9591ae31` | `hipotesis_m1_12.py` | `2e28bcfde6f7f2aaf3955d555ddf6cd95d6ab5dfbbf42df33f90a5f59513546d` | `hipotesis_m1_12.json` | `7e817a7c8c3168448466341883904ed1edb03a8b9507e86f52d0bba29aff801a` | `abf6f32` |
| M1.13 | `PREREGISTRO_M1_13.md` | `7580ff4` | `faf87aaf7ed6b1c59ed6ffbdb35b89984f639706077d9f1211c3a8acb53251e6` | `hipotesis_m1_13.py` | `32ba91bbedca2bcc4016d14c30c41b08bf745fd5ceb54f73c1a3a47fead7e853` | `hipotesis_m1_13.json` | `1859147f73d3ce2e3e3b25a0b260d237314d0fd2b683fe1a51efaddcabc6f824` | `b1c1357` |
| M1.15 | `PREREGISTRO_M1_15.md` | `d1b25b3` | `c5ac20bde7efd8129c1a0ae50209ac6893fa7578bf7bfaf0ac26cc32f97bdb89` | `hipotesis_m1_15.py` | `50afa919cbf32bca3f9b7f5686985071841aaf417f51f5e857cf090bfb605e7b` | `hipotesis_m1_15.json` | `92557e9508a7d8590ec559df7f1019dfccaa7af479fc9513ae56a08a87caf58e` | cierre M1.15 |
| M2 OOS | `PREREGISTRO_M2_OOS.md` | `e99e817` | `21a035657c0dbb8f5fd4cca69fb24c433ed730e5dabb21915c74b8452a48c644` | `hipotesis_m2_oos.py` | `b7da45a5fe296e7de3bce6d8cc1379da8c51f538e8ad138d278738473f325cc7` | `hipotesis_m2_oos.json` | `b22fc0708ba87181fa6841c29c81d6838cdffa896d1eb94ea613425f455cfb55` | cierre M2 |
| M3 theta | `PREREGISTRO_M3_THETA.md` | `61c71df` | `d87b85b5a22074f281c79c41c5a64ae917cb3684cc81e20df226cdc398838f21` | `hipotesis_m3_theta.py` | `d6841ca39c6976d83d5b3e9631cf3a1eee8d5fade9c525b4e82b7b63ffb35eab` | `hipotesis_m3_theta.json` | `88cf7bab2bcf0f9a8a6c0cc02f97e7124648eaae7de4b4c95f79f572fa1cc47f` | cierre M3 |
| M4 ancho | `PREREGISTRO_M4_ANCHO.md` | `d535f1e` | `69b9feb7ca4853cca37c230c6de32f80b269a166a5149c2c42ab18de5fc80135` | `hipotesis_m4_ancho.py` | `327ec909f852fb90566440f6b47832255a1d3cb2c89dd292a8c068fe3a1f8481` | `hipotesis_m4_ancho.json` | `6f258a58689695967c0cf4f599c2f201fb1e8bd4feed242f01ca1e39f74a63da` | cierre M4 |
| M5 cota | `PREREGISTRO_M5_COTA.md` | `20c32e3` | `f1afae041d06c095914ec33460dd5845a3b02e24e351937fc13549794769561b` | `hipotesis_m5_cota.py` | `2e3f51be0bc9ba6395430f2b109d93f09b18067f926eb4676a729f57d4591045` | `hipotesis_m5_cota.json` | `a1574bbdc43535e5fe242deca096422233b19ebcbeedf49d4b2aada6816503d8` | cierre M5 |
| M6 holgura | `PREREGISTRO_M6_HOLGURA.md` | `64a774e` | `acd8156b27490e854ded6479114caa20126c7f2695f86cf01f335ae1aeca886e` | `hipotesis_m6_holgura.py` | `d6c091c4276eeaec3d043fbfebe3d2b5963f5dd7869a152a16ee43e26ee92beb` | `hipotesis_m6_holgura.json` | `4c9f7b0f80c647156d33bd21a91044ca58209cae3bdf2d3597ff9a411097e92e` | cierre M6 |
| M7 cadenas | `PREREGISTRO_M7_CADENAS.md` | `44d5393` | `0a960013b5cb22d62f05c7133087e87d4d1e2bcacacc25734e5df5f4af953c7a` | `hipotesis_m7_cadenas.py` | `a44424ad544193d8961cae897d97fde06930834cc299aa38afd35ea379793f9c` | `hipotesis_m7_cadenas.json` | `c114d890d709b2170111c0c4a05946913a56f574127a5b37c868bdd825c3ddc5` | cierre M7 |

M1.15 añade además el extractor y el grafo solo-valor (`sha256` completos):

| archivo | sha256 | commit de origen |
|---|---|---|
| `extraer_t3_valor.py` | `95278337c49b197d8f5d1d53b43e1383721e66d6f839e2d5c500bf34e70c1461` | cierre M1.15 |
| `grafos_t3_valor.json` | `b76552564f84c351bae83d852d8e665aefe47d828d9889a9a517a40bfd5dbd67` | cierre M1.15 |

### 3.3 CLI de fragilidad (contrato M1.1)

| archivo | sha256 | origen |
|---|---|---|
| `cli_fragilidad.py` | `44c5e4e841db2d836155d0c9cd027ae44b4aa77d699714ee2b164c35fd87df57` | cierre CLI |
| `cli_fragilidad.json` | `3caabd13ae9db825d6551916b68345007d98d5168a31cb6819368e59520e7120` | cierre CLI |

`cli_fragilidad.json` embebe en `sha256_script` el hash de `cli_fragilidad.py` y en
`validaciones.integridad.contrato` el de `CONTRATO_CLI.md` (contrato fijado en
`c687e2f`); dos corridas dan el mismo JSON byte a byte (`cmp` RC 0).

El extractor sellado de T3 (`~/investigacion-relevo-t3/extraer_ts.py`) permanece
intacto con `sha256 0efb5a50475806ffe4d9a5180e768b0d9960f85cff5b681276fe2f69b372a591`.

Cada `hipotesis_m1_N.json` embebe el `sha256` de su script en `sha256_script` y cita
su prerregistro en `preregistro.sha256`. Las validaciones de cada addenda reproducen
exactamente los JSON previos que reutilizan y terminan con 0 fallos. Los JSON de
`anatomia_lam4`, `nulo_grados`, `control_cola_pesada`, `cruce_p1_hojas`,
`residuo_lam2_dc`, `teorema_diamante` y `certificado_lema` también embeben
`sha256_script`; los JSON base del sello `9523ed7` (`umbral_relativo`, `tasa_relay`,
`t1_fugas`, `control_lam4`) se verifican vía `MANIFIESTO.sha256`.

Los hashes completos de los `.md` (`LEMA_PUENTE_FUENTE_SUMIDERO.md`,
`UMBRAL_RELATIVO.md`, `CONTRATO_CLI.md`, `LEEME.md`, `NOTA_MATEMATICA_M1.md`,
`REGISTRO_MATEMATICO.md`) y de este mismo archivo se consultan en
`MANIFIESTO.sha256`; el sello cubre todos los archivos versionables del directorio.

---

## 4. Convenciones de verificación y sellado

1. **Aritmética exacta.** Sólo `int` y `fractions.Fraction` en scripts y JSON; cero
   `float`, cero `decimal`, cero red en la medición, cero reloj dentro de los
   artefactos.
2. **Determinismo.** Cada script de addenda produce byte a byte el mismo JSON en dos
   corridas (incluido `sha256_script`); sin rutas absolutas locales en los JSON
   (todas las fuentes se citan por ruta relativa).
3. **Prerregistro.** Toda hipótesis nueva (M1.7–M1.15, M2 OOS, M3 theta, M4 ancho,
   M5 cota, M6 holgura, M7 cadenas) se escribió y commiteó antes de medir
   (`PREREGISTRO_M1_N.md` o su prerregistro propio en un commit anterior al del
   contraste).
4. **Sello.** `MANIFIESTO.sha256` cubre todos los archivos versionables salvo
   `.gitignore` y el propio manifiesto; se escribe con
   `PYTHONDONTWRITEBYTECODE=1 python3.14 -B sellar.py` y se verifica con
   `sellar.py --check` (RC 0).
5. **Perímetros.** Sólo lectura sobre los frentes externos; no se escriben hits,
   tags ni commits fuera de `~/investigacion-relevo-marco`. El tag `corte-m1-v1`
   permanece en `9523ed7`.
6. **Estado epistémico.** Tabla completa en `NOTA_MATEMATICA_M1.md` §4. Los
   contrastes de M1.4–M1.15 son resultados de muestra/prerregistrados. P1 y P2 eran
   las dos únicas leyes empíricas del corte M1 sobre el grafo T3 sellado (P2 sólo en
   su tasa); M1.15 las da `FALSADA` en la variante solo-valor y no declara ley nueva.
   M3 theta, M4 ancho y M5 cota añaden teoremas/identidades y refutaciones
   prerregistradas sin declarar ley empírica nueva; M6 holgura añade los
   teoremas T6.1, T6.2 y C6.3 y sus certificados exactos; M7 cadenas añade los
   teoremas T7.1, T7.2 y C7.1 y sus certificados exactos, sin ley empírica nueva.

## 5. Reproducción

```sh
cd ~/investigacion-relevo-marco
PYTHONDONTWRITEBYTECODE=1 python3.14 -B certificado_lema.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B teorema_diamante.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B umbral.py --calibrar
PYTHONDONTWRITEBYTECODE=1 python3.14 -B umbral.py --medir
PYTHONDONTWRITEBYTECODE=1 python3.14 -B tasa_relay.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B control_lam4.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B anatomia_lam4.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B nulo_grados.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B control_cola_pesada.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B cruce_p1_hojas.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B residuo_lam2_dc.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m1_7.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m1_8.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m1_9.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m1_10.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m1_11.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m1_12.py
PYTHONDONTWRITEBYTECODE=1 python3.14 -B hipotesis_m1_13.py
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

`certificado_lema.py --n 4` permite revisar el certificado exhaustivo en ~0.2 s;
`--n 5` es el paso caro (`2^20` digrafos). Los tiempos de referencia de cada
addenda están en `LEEME.md` §4. Antes de re-ejecutar una addenda, verificar que el
`PREREGISTRO_M1_N.md` y su script sigan teniendo los hashes de §3.2.

## 6. Límites y diferidos

- **Publicado y depositado (2026-12-29).** Repositorio público
  https://github.com/alexisromtz-lab/investigacion-relevo-marco; DOI de versión
  `10.5281/zenodo.25775024` (concepto `10.5281/zenodo.25775023`), archivo
  `investigacion-relevo-marco-v1.0.0.tar.gz` (`sha256
  dd6f212be2f9709c7895cb47f0ae88c4962cc4eb43c5c0c1546c2c3c9474b6a5`, `725,121`
  bytes) sobre el sellado `90e7f8b`. El tag `corte-m1-v1` no se movió (`9523ed7`).
- **`import type` re-extraído aparte (M1.15), sin reescribir T3.** El extractor
  sellado `extraer_ts.py` sigue intacto y `grafos_t3.json`/`cortes_t3.json`/
  `resumen_t3.json` de T3 no se modifican. M1.15 produce el grafo solo-valor nuevo
  (`grafos_t3_valor.json`: 7,983 de 10,039 aristas; 408 → 194 cortes), con P1 y P2
  `FALSADA` en la vista fija 30 y `veredicto_global = T3_CAMBIA_CON_LEY_FALSADA`.
  Es un resultado negativo de robustez: no se reinterpreta, no se ajustan umbrales
  ni definiciones y no se abre una segunda variante (regla de parada).
- **CLI implementado dentro del contrato.** `cli_fragilidad.py` /
  `cli_fragilidad.json` implementan `CONTRATO_CLI.md` (M1.1): P1 y P2 con
  denominador, guarda *fail-closed* siempre activa, `T2`/`relay`/P3/P5 fuera,
  `λ ≥ 4` como teorema y mínimo observado. Aceptación 0 fallos sobre los 6,775
  cortes (guarda 6,775/6,775; T3 408/408) y salida determinista byte a byte. No
  implementa `import type` ni cambia el extractor o los grafos (eso es M1.15,
  fuera del CLI).
- **Validación fuera de muestra limitada (M2 OOS).** M2 prueba P1 y P2 en 9
  paquetes retenidos de `estados65` que no están en T3/wheels_29/pypi_90, con
  extracción congelada propia (nodos `pkg`/`pkg.*` y aristas intra-paquete de
  `import`+`deferred`+`type`; secundario `import`+`deferred`) y `Abs(2)`. P1 y
  P2 resultan `FALSADA` en `G_all` (182 cortes) y en `G_valor` (133 cortes),
  global `NINGUNA_SOBREVIVE`. Límites: los grafos de `estados65` incluyen
  docs/tests/ejemplos y no son comparables byte a byte con la extracción sellada
  de T3; la muestra se limita a esos 9 paquetes; no se extiende a una nueva
  familia ni se reinterpreta M1.15. Los contrastes de M1.4–M1.13 comparten el
  corpus sellado y el nulo de grados tiene `R = 64` (suelo `1/65`); los
  secundarios no llevan corrección de multiplicidad. M2 OOS no declara ley
  nueva ni abre variante (regla de parada).
- **M3 theta no declara ley empírica.** `hipotesis_m3_theta.py` /
  `hipotesis_m3_theta.json` y `NOTA_M3_THETA.md` estudian la reducción transitiva
  `H` de `Cond(L − e)`, el exceso `μ = |E(H)| − (λ − 1)` y la familia theta
  (`μ = 1`) sobre los mismos 149 paquetes / 6,775 cortes sellados. Las
  Proposiciones 1–5 (`μ ≥ 0` e identidades de exceso de salida/entrada,
  `μ = 0 ⇔ cadena`, `μ = 1 ⇔ theta`, no-cadena `⇒ λ ≥ 4`, `λ = 4` no-cadena
  `⇒` diamante) son teoremas/identidades y se verifican 6,775/6,775; las tres
  hipótesis prerregistradas se falsan (`96/355 = 27.04 %`; ninguna familia supera
  `1/2`; con `λ ≥ 5`, `49/308 = 15.90 %`). Límites: no da una fórmula para la
  distribución de `μ`, no caracteriza topologías de software que producen
  multi-bifurcación, no reabre M1.15/M2 OOS, no cambia P1/P2 ni sus estados, no
  mueve el tag `corte-m1-v1` y no abre variante (regla de parada).
- **M4 ancho no declara ley empírica.** `hipotesis_m4_ancho.py` /
  `hipotesis_m4_ancho.json` y `NOTA_M4_ANCHO.md` estudian el ancho `w(P)` del
  poset de alcanzabilidad de `Cond(L − e)` sobre los mismos 149 paquetes /
  6,775 cortes sellados. Las Proposiciones 1–5 (`w = 1 ⇔ cadena`,
  `theta ⇒ w = 2`, no-cadena `2 ≤ w ≤ λ − 2`, `λ = 4` no-cadena `⇒ w = 2`,
  `w = 2 ⇏ μ = 1`) son teoremas/identidades y se verifican 6,775/6,775 con 355
  certificados de ancho; las tres hipótesis prerregistradas se falsan
  (`96/355 = 27.04 %`; ninguna familia supera `1/2`; `0/259` con `μ ≥ 2`).
  Límites: no da una fórmula para la distribución de `w`, no caracteriza
  topologías de software que producen posets anchos, no reabre M1.15/M2/M3, no
  cambia P1/P2 ni sus estados, no mueve el tag `corte-m1-v1` y no abre variante
  (regla de parada). La coincidencia `w = 2 ⇔ theta` en el corpus (96/96) es
  descriptiva, no ley: los testigos de la Proposición 5 no aparecen en la
  muestra.
- **M5 cota no declara ley empírica.** `hipotesis_m5_cota.py` /
  `hipotesis_m5_cota.json` y `NOTA_M5_COTA.md` estudian la cota
  `w(P(H)) ≤ μ(H) + 1` y la holgura `δ = μ + 1 − w` sobre los mismos 149
  paquetes / 6,775 cortes sellados y sobre DAGs válidos `1 ≤ n ≤ 5`. La
  Proposición 1 demuestra la cota para todo DAG finito simple con fuente y
  sumidero únicos; la Proposición 2 demuestra `P ∈ E_M5 ⇒ δ = 0`; la
  Proposición 3 refuta C5-E con el testigo de `T3`. En el corpus C5 se verifica
  6,775/6,775 (0 violaciones) y C5-E queda `REFUTADA` (6,747 igualdades, 6,746
  en `E_M5`, 6,774 aciertos, 1 falso negativo); en `n ≤ 5`, 10,831 DAGs
  válidos sin violaciones de C5 ni discrepancias de C5-E. Límites: la
  confirmación de C5-E en `n ≤ 5` es una observación finita, no una equivalencia
  general; `E_M5` no se modifica tras ver los datos, no se abre variante ad hoc,
  no se declara ley empírica nueva y no se reabre M1.15/M2/M3/M4; el tag
  `corte-m1-v1` no se mueve.
- **M6 holgura no declara ley empírica.** `hipotesis_m6_holgura.py` /
  `hipotesis_m6_holgura.json` y `NOTA_M6_HOLGURA.md` estudian la descomposición
  `δ = δ_arb + κ` con `L* = n − ν_T`, la caracterización `δ_arb = 0 ⇔ a_FM = 0`
  y el criterio exacto de igualdad `δ = 0 ⇔ a_FM = 0 ∧ ν_T = ν_C`. Las
  Proposiciones 1–3 son teoremas demostrados para todo DAG finito simple con
  fuente y sumidero únicos y reducción transitiva; en el corpus se verifican
  6,775/6,775 identidades con arborescencias certificadas, 26 cortes con `F→M`
  y 6,749 sin `F→M`, y 6,747 igualdades con criterio y 6,775 aciertos; en
  `n ≤ 5`, 10,831 DAGs válidos sin discrepancias. Límites: C6.3 no caracteriza
  estructuralmente la condición `ν_T = ν_C`, no da una fórmula para la
  distribución de `δ`, `δ_arb` o `κ`, no caracteriza topologías de software, no
  modifica `E_M5` ni reabre C5-E, no se declara ley empírica nueva y no se
  reabre M1.15/M2/M3/M4/M5; el tag `corte-m1-v1` no se mueve.
- **M7 cadenas no declara ley empírica.** `hipotesis_m7_cadenas.py` /
  `hipotesis_m7_cadenas.json` y `NOTA_M7_CADENAS.md` estudian la caracterización
  `p(H) = n − ν_T(H)`, `ν_T = ν_C ⇔ p = w`, `p − w = κ` (T7.1), la
  descomposición de `κ` por caminos alternantes (T7.2) y el criterio estructural
  de igualdad `δ = 0 ⇔ a_FM = 0 ∧ p = w` (C7.1). Las Proposiciones 1–3 son
  teoremas demostrados para todo DAG finito simple con fuente y sumidero únicos y
  reducción transitiva; en el corpus se verifican 6,775/6,775 identidades con
  6,775 cubrimientos certificados, 6,769 cortes saturados, 6 no saturados con
  `κ > 0`, 178 caminos `A_+` (0 `A_-`), 6,747 igualdades con criterio y 6,775
  aciertos; en `n ≤ 5`, 10,831 DAGs válidos sin discrepancias. La anatomía de
  los 6 cortes `κ > 0` es descriptiva. Límites: T7.1 y T7.2 no caracterizan qué
  topologías de software producen `κ > 0`, no dan fórmula para la distribución
  de `δ`, `δ_arb` o `κ` y no cuantifican la frecuencia de saltos; C7.1 no
  modifica `E_M5` ni reabre C5-E; no se declara ley empírica nueva y no se
  reabre M1.15/M2/M3/M4/M5/M6; el tag `corte-m1-v1` no se mueve.
- **Identidades de M1.13.** La anatomía mecánica de `lado` en `λ = 2` y la cota
  `λ = 4 ⇒ dc ≥ 3` se verificaron exactamente en censo y nulo, pero no se enuncian
  como teoremas generales para todo digrafo.
- **Pendiente externo.** La corrección `25 → 40` en `~/platino-labs/AGENTS.md` sigue
  diferida y fuera de este corte.
