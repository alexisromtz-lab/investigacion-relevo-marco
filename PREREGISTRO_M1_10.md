# Prerregistro M1.10 — selección de cola pesada y `λ=4`: nulo emparejado por selección

Este prerregistro se fija **antes** de crear `hipotesis_m1_10.py` y antes de
ejecutar cualquier nulo nuevo. Pertenece a `investigacion-relevo-marco`.
Continúa la línea de M1.5 (control de cola pesada) y M1.7 (`H_LAMBDA4_CON`), sin
reabrir ni modificar los sellados anteriores.

## Motivación sellada y laguna de selección

M1.5 fijó a priori el control top-5 de `wheels_29` fuera de la muestra M1.4
ordenando los 14 paquetes excluidos por
`(-sin_cadena, -cortes, paquete)` sobre `anatomia_lam4.json`. El conjunto
resultante fue `twilio`, `stripe`, `prefect`, `wandb`, `pinecone`, con 1,908
cortes reales, 189 sin cadena, 24 `λ=4` sin cadena, 14 `λ=4` con cadena y
1,581 `λ=2`. Su nulo Maslov–Sneppen sellado (`R = 64`, semilla `20261228`)
dio, en el agregado top-5 fijo:

| estadístico | real | nulo medio | `P(≤)` | `P(≥)` |
|---|---:|---:|---:|---:|
| `λ=4 con / cortes` | 14/1908 = 0.007337 | 0.023417 | 1/65 | 1/1 |
| `λ=4 sin / cortes` | 24/1908 = 0.012578 | 0.013447 | 4/13 | 46/65 |
| `λ=4 sin / sin cadena` | 24/189 = 0.126984 | 0.191777 | 4/65 | 62/65 |
| `λ=2 / cortes` | 1581/1908 = 0.828616 | 0.783695 | 1/1 | 1/65 |
| `sin cadena / cortes` | 189/1908 = 0.099056 | 0.070250 | 1/1 | 1/65 |

M1.7, en su ámbito secundario `control_top5`, usó esos mismos campos sellados
para declarar `SUPRESION_CONCENTRADA_EN_CON` (`R_cs = 2.985307 > 1`,
`p_le(con) = 1/65`).

Sin embargo, el top-5 **no es una muestra aleatoria**: se eligió condicionalmente
por la cola real de `sin_cadena` y `cortes` antes de generar su nulo. El nulo
de M1.5, calculado sobre ese conjunto fijo, no responde qué ocurriría si en cada
réplica nula se aplicara la misma regla de selección a los 14 paquetes excluidos.
Además, M1.5 sólo corrió el nulo sobre los 5 paquetes del control; los otros 9
paquetes excluidos (`huggingface_hub`, `tokenizers`, `sentry-sdk`, `httpx`,
`uvicorn`, `jupyter_server`, `tornado`, `mercadopago`, `safetensors`; 140 cortes
reales, 6 sin cadena, 2 `λ=4` sin cadena, 5 `λ=4` con cadena, 119 `λ=2`) no
tienen nulo generado. Este experimento cierra esa laguna con un **nulo
emparejado por selección** sobre los 14 paquetes excluidos.

## Reglas comunes

- **Universo de selección.** Los 14 paquetes de `wheels_29` fuera de la muestra
  estratificada M1.4, determinados a partir de `nulo_grados.json > muestra` y
  `anatomia_lam4.json` y verificados contra
  `control_cola_pesada.json > seleccion_detalle > excluidos_wheels`. No se añade
  ni quita ningún paquete, ni se cambia la muestra M1.4 ni el corpus.
- **Nulo de grados.** Mismo protocolo M1.4/M1.5: Maslov–Sneppen sobre la SCC
  mayor `L`, `R = 64` réplicas por paquete, `ENTREMEZCLA = 10` swaps aceptados
  por arco, lotes aceptados sólo si el grafo sigue fuertemente conexo, PRNG
  splitmix64 con semilla
  `int.from_bytes(sha256("20261228|wheels_29|paquete|replica")[:8], "big")`,
  mismos tamaños de lote de `nulo_grados.py`, y métricas por replica calculadas
  con `nulo_grados.medir_aristas`/`metricas_de` (camino rápido validado en
  `autotest_rapido`). No se mezcla con el nulo de incidencia (`seed 20261222`,
  100 réplicas). Los paquetes con grados rígidos pueden quedar fijos en todas
  las réplicas; se reportan sus contadores de swaps como en M1.5.
- **Nulo emparejado por selección.** Para cada réplica `r = 0..63` y cada uno
  de los 14 paquetes `p` se obtienen sus métricas nulas
  `N_{p,r} = cortes`, `S_{p,r} = sin_cadena`,
  `L4s_{p,r} = lam4_sin_cadena`, `L4c_{p,r} = lam4_con_cadena`,
  `L2_{p,r} = lam2`. En esa misma réplica `r` se ordenan los 14 paquetes por
  `(-S_{p,r}, -N_{p,r}, paquete)` con desempate lexicográfico ascendente por
  nombre de paquete, y se selecciona el top-5 `T_r`. Sobre `T_r` se agregan
  `N_r = Σ_{p∈T_r} N_{p,r}`, `S_r = Σ S_{p,r}`, `L4s_r = Σ L4s_{p,r}`,
  `L4c_r = Σ L4c_{p,r}`, `L2_r = Σ L2_{p,r}`.
- **Observado.** El conjunto real observado `T_obs` se obtiene aplicando la
  misma regla de ordenación a las métricas reales de los 14 paquetes; debe
  coincidir exactamente con `control_cola_pesada.json >
  seleccion_detalle > control_top5`. Sobre `T_obs` se calculan los agregados
  reales; deben coincidir con
  `control_cola_pesada.json > ambitos.control_top5.real_muestra`.
- **Referencia de conjunto fijo.** Además del nulo emparejado por selección se
  reconstruye la serie nula sobre el conjunto fijo `T_obs` (agregando las 64
  réplicas de sus 5 paquetes) y se exige que reproduzca exactamente los
  resúmenes sellados de M1.5. Esta referencia se reporta junto al contraste
  principal, pero **el contraste primario y los secundarios usan `T_r`**, no el
  conjunto fijo.
- **Aritmética y p-valores.** Sólo `int` y `Fraction`; cero `float` en lógica y
  artefactos; truncamiento a 6 decimales (`d6`) al imprimir. Para cada
  estadístico derivado `x` (cociente exacto con denominador positivo) se
  calcula el valor observado `x_obs` sobre `T_obs` y los 64 valores `x_r` sobre
  `T_r`. Si algún denominador fuera cero en una réplica, esa réplica se excluye
  para ese estadístico y se reporta `R_eff`; los p-valores exactos son
  `p_ge = (1 + #{r definidas: x_r >= x_obs}) / (R_eff + 1)` y
  `p_le = (1 + #{r definidas: x_r <= x_obs}) / (R_eff + 1)`. Se reportan
  también media, mediana inferior, mínimo, máximo exactos y en `d6`.
- **Nomenclatura.** `2_ciclo` y `cadena_simetrica`, nunca `hairpin`;
  `(1,1)` no es sinónimo de 2-ciclo/tangente; P3/P5 son identidades; P1 y P2
  son las únicas leyes empíricas. Este contraste no promueve ningún resultado
  a ley empírica.

## Validaciones obligatorias antes de veredictos

Cualquier fallo de cualquiera de estos puntos aborta con RC 1 y no escribe el
JSON de salida:

1. **Integridad de fuentes y autotest.** Comprobar que
   `sha256(control_cola_pesada.py)` coincide con
   `control_cola_pesada.json > sha256_script` y que
   `sha256(nulo_grados.py)` coincide con `nulo_grados.json > sha256_script`.
   Ejecutar `nulo_grados.autotest_rapido()`: 120 casos, 0 fallos.
2. **Conjunto de selección y reales.** Verificar que los 14 paquetes excluidos
   son exactamente los 14 nombres sellados en
   `seleccion_detalle > excluidos_wheels` (y los mismos que resultan de
   `anatomia_lam4.json` menos la muestra M1.4). Reproducir para los 14 paquetes,
   con el camino rápido validado en (1), los campos reales sellados
   `n_L`, `aristas_L`, `cortes`, `lam2`, `sin_cadena`, `lam4_sin_cadena`,
   `lam4_con_cadena`, y su marca `en_control`. Verificar que el top-5 real
   ordenado por `(-sin_cadena, -cortes, paquete)` es exactamente
   `["twilio", "stripe", "prefect", "wandb", "pinecone"]` y que los agregados
   reales de `T_obs` y de los 14 excluidos coinciden con
   `seleccion_detalle > cobertura` (`control_top5`: 5 paquetes, 1,908 cortes,
   189 sin cadena, 24 `λ=4` sin cadena, 14 `λ=4` con cadena, 1,581 `λ=2`;
   `excluidos_no_control`: 9 paquetes, 140 cortes, 6 sin cadena, 2 `λ=4` sin
   cadena, 5 `λ=4` con cadena, 119 `λ=2`; `excluidos_todos`: 14 paquetes, 2,048
   cortes, 195 sin cadena, 26 `λ=4` sin cadena, 19 `λ=4` con cadena, 1,700
   `λ=2`).
3. **Reproducción exacta del nulo M1.5 por paquete.** Para cada uno de los 5
   paquetes del control (`twilio`, `stripe`, `prefect`, `wandb`, `pinecone`),
   el nulo regenerado con la misma semilla debe reproducir exactamente:
   `nulo.replicas = 64`; los cinco bloques de `nulo.estadisticas`
   (`cortes`, `sin_cadena`, `lam4_sin_cadena`, `lam4_con_cadena`, `lam2`) con
   sus campos `min`, `max`, `suma`, `media`, `mediana_inferior` y
   `real_muestra`; los cinco bloques de `nulo.metricas`
   (`tasa_sin_cadena`, `enriquecimiento_lam4_sin_cadena`,
   `tasa_lam4_sin_cadena`, `tasa_lam4_con_cadena`, `tasa_lam2`) con todos sus
   campos (`real_muestra`, `real_muestra_exacta`, `nulo_min`, `nulo_max`,
   `nulo_media`, `nulo_mediana_inferior`, `p_ge`, `p_ge_exacta`, `p_le`,
   `p_le_exacta`); y los contadores reales `n`, `m`, `objetivo_swaps`,
   `swaps_aceptados_total`, `intentos_total`, `rechazos_total`,
   `rollbacks_total`, `paquetes`, además de las tasas `d6` reales de
   `real_muestra`. Cualquier discrepancia es fallo.
4. **Reproducción exacta del nulo M1.5 agregado `control_top5`.** Agregando las
   series regeneradas de los 5 paquetes fijos por réplica, reproducir
   exactamente `ambitos.control_top5.nulo.replicas`,
   `nulo.estadisticas`, `nulo.metricas`, `real_muestra` y el campo
   `sintesis` de `control_cola_pesada.json`, además de
   `sin_lam_menor_4 = 0`. Cualquier discrepancia es fallo.
5. **Consistencia de selección emparejada.** En cada réplica `r`, `T_r` debe
   tener exactamente 5 paquetes distintos del conjunto de 14, sin duplicados,
   y las sumas agregadas `N_r, S_r, L4s_r, L4c_r, L2_r` deben igualar la suma
   de los cinco paquetes seleccionados en esa réplica. Se reportan las
   frecuencias de selección de cada paquete en las 64 réplicas, el número de
   réplicas en que `T_r = T_obs`, el tamaño de la intersección `|T_r ∩ T_obs|`
   y el número de réplicas con cada tamaño de intersección.

## (1) `H_LAMBDA4_SELECCION` — supresión de `λ=4 con cadena` bajo selección replicada

**Enunciado.** La supresión de `λ=4 con cadena` del top-5 fijo de M1.5/M1.7
(`14/1908`, déficit extremo frente al nulo del conjunto fijo) ¿persiste cuando
el nulo reselecciona en cada réplica el top-5 de los 14 paquetes excluidos con
la misma regla `(-sin_cadena, -cortes, paquete)`, o es compatible con la
selección condicional de la cola pesada?

**Estadístico primario.** `tasa_lam4_con_cadena = lam4_con_cadena / cortes`
sobre el top-5 agregado (real `T_obs`: `14/1908 = 7/954`; nulo emparejado por
selección: `L4c_r / N_r` sobre `T_r`). Se reportan `p_le`, `p_ge`, media,
mediana inferior, mínimo, máximo y `R_eff`.

**Veredicto.**

- `DEFICIT_LAMBDA4_CON_NO_EXPLICADO_POR_SELECCION` si `p_le = 1/65` (el real
  queda por debajo de las 64 réplicas emparejadas por selección);
- `EXCESO_LAMBDA4_CON_NO_EXPLICADO_POR_SELECCION` si `p_ge = 1/65`;
- `COMPATIBLE_CON_SELECCION` en cualquier otro caso.

## Contrastes secundarios preinscritos (no cambian el veredicto primario)

Todos usan el mismo nulo emparejado por selección `T_r`; se reportan con el
mismo formato exacto y sus propios p-valores `p_le`/`p_ge`, sin corrección
múltiple y sin colapsarlos en una sola etiqueta. Para los cuatro primeros se
aplica la regla descriptiva: `EXCESO_NO_EXPLICADO_POR_SELECCION` si
`p_ge = 1/65`, `DEFICIT_NO_EXPLICADO_POR_SELECCION` si `p_le = 1/65`,
`COMPATIBLE_CON_SELECCION` en otro caso; para la composición condicional se
usan las etiquetas específicas indicadas.

1. **Composición condicional de `λ=4`.** `q4 = lam4_con_cadena /
   (lam4_con_cadena + lam4_sin_cadena)` (real `T_obs`: `14/38 = 7/19`).
   `CONCENTRACION_EN_CON_NO_EXPLICADA_POR_SELECCION` si `p_le = 1/65`;
   `CONCENTRACION_EN_SIN_NO_EXPLICADA_POR_SELECCION` si `p_ge = 1/65`;
   `COMPATIBLE_CON_SELECCION` en otro caso.
2. **Tasa de `λ=4 sin cadena`.** `tasa_lam4_sin_cadena = lam4_sin_cadena /
   cortes` (real `24/1908 = 2/159`).
3. **Enriquecimiento de `λ=4 sin cadena` entre cortes sin cadena.**
   `enriquecimiento_lam4_sin_cadena = lam4_sin_cadena / sin_cadena` (real
   `24/189 = 8/63`).
4. **Tasa de cortes sin cadena (P2).** `tasa_sin_cadena = sin_cadena / cortes`
   (real `189/1908 = 21/212`).
5. **Tasa de `λ=2` (P1).** `tasa_lam2 = lam2 / cortes` (real
   `1581/1908 = 527/636`).
6. **Cociente de supresión con/sin cadena bajo selección.** Con las medias
   nulas emparejadas por selección de las tasas de los subtipos de `λ=4` y las
   tasas reales del top-5 observado, se define exactamente
   `R_cs_sel = (media_nula_sel(tasa_lam4_con) / tasa_real_lam4_con) /
   (media_nula_sel(tasa_lam4_sin) / tasa_real_lam4_sin)`. Se reporta exacto y
   en `d6`, junto al `R_cs` sellado de M1.7 (calculado con el nulo del conjunto
   fijo regenerado y validado). Lectura preinscrita de M1.7:
   `SUPRESION_CONCENTRADA_EN_CON_SOSTENIDA` si `R_cs_sel > 1` y el estadístico
   primario tiene `p_le = 1/65`; `NO_SOSTENIDA` en otro caso. No se usa para
   modificar el veredicto primario.
7. **Diagnóstico de selección.** Frecuencias de selección por paquete en las
   64 réplicas, número de réplicas con `T_r = T_obs`, distribución de
   `|T_r ∩ T_obs|`, y comparación descriptiva de los agregados nulos
   emparejados por selección frente a los del conjunto fijo `T_obs` (medias
   nulas de `cortes`, `sin_cadena`, `lam4_sin_cadena`, `lam4_con_cadena`,
   `lam2`) para mostrar qué cambia al seleccionar.

## Orden de salida y cierre

El JSON `hipotesis_m1_10.json` llevará, en orden fijo: metadatos
(`experimento`, `definicion`, `semilla_maestra`, `replicas`, `entremezcla`,
`derivacion_semilla`, `p_valores`, `fuentes` con rutas relativas `_rel`),
`sha256_script`, `seleccion` (conjunto de 14, regla, top-5 real, 9 no control),
`validaciones` (autotest, reales, reproducción M1.5 por paquete y agregada,
selección emparejada, todas con `fallos = 0`), `nulo_seleccionado` (series y
resúmenes por paquete de los 14 paquetes y diagnóstico de selección),
`H_LAMBDA4_SELECCION` (primario), `secundarios` (puntos 1–6) y `veredictos`
con el primario primero. Cero rutas absolutas en el JSON.

El script será determinista: dos ejecuciones consecutivas con
`PYTHONDONTWRITEBYTECODE=1 python3.14 -B` deben producir archivos idénticos
byte a byte (`cmp` RC 0). No se moverán commits anteriores ni la etiqueta
`corte-m1-v1`; no habrá push ni depósito Zenodo. El cierre actualizará
`LEMA_PUENTE_FUENTE_SUMIDERO.md` y `LEEME.md`, regenerará `MANIFIESTO.sha256`
con `sellar.py --check` RC 0, dejará el árbol limpio y cero `__pycache__` /
`*.pyc`, y commiteará el cierre de M1.10.
