# Prerregistro M1.11 — polaridad de lado del bloque dominante y reversión por escala

Este prerregistro se fija **antes** de crear `hipotesis_m1_11.py` y antes de
ejecutar cualquier nulo nuevo con la métrica de lado. Pertenece a
`investigacion-relevo-marco`. Continúa la línea del nulo de grados M1.4
(`nulo_grados.py`, `R = 64`, semilla `20261228`) sin reabrir ni modificar los
sellados anteriores.

## Motivación: una asimetría observada sólo en datos reales

La medida sellada ya registra, para cada corte, el campo `lado` de
`marco.desglose` con compuerta `Abs(2)`:

- `forward_only` si `u` pertenece al bloque superviviente `M` de `L − e`;
- `return_only` si es `v` quien pertenece a `M`;
- `both` en cualquier otro caso (incluido `M` externo, empate o bloque que no
  contiene a ninguno de los dos extremos).

En una exploración estrictamente real (sin nulo de lado) de la muestra
estratificada M1.4 fijada en `nulo_grados.json` —57 paquetes: 15 de T3, 15 de
`wheels_29` y 27 de `pypi_90`; 4,183 cortes reales— aparece una asimetría de
polaridad en `wheels_29`: en los 3,732 cortes de su muestra,

| estrato | `forward_only` | `return_only` | `both` | `N` | `S = F − R` | `p = S/N` |
|---|---:|---:|---:|---:|---:|---:|
| todos | 1,440 | 2,261 | 31 | 3,732 | −821 | −821/3732 |
| `λ=2` (con cadena) | 1,256 | 2,116 | 2 | 3,374 | −860 | −430/1687 |
| `λ≥3` con cadena | 98 | 129 | 26 | 253 | −31 | −31/253 |
| sin cadena | 86 | 16 | 3 | 105 | +70 | 2/3 |

Es decir, los cortes `λ=2` de `wheels_29` se inclinan a `return_only`,
mientras los cortes sin cadena se inclinan a `forward_only`; la categoría
`λ≥3` con cadena queda cerca del empate. La pregunta falsable es si esa
polaridad y su reversión sobreviven al nulo de grados que preserva la
composición exacta de paquetes, o si son consecuencia de la distribución de
grados de esos grafos. El nulo de M1.4 nunca midió `lado`; este corte lo
extiende sin cambiar el protocolo de rewire.

## Reglas comunes

- **Universo.** Exactamente la muestra estratificada de M1.4 registrada en
  `nulo_grados.json > muestra`: 15 paquetes de T3, 15 de `wheels_29` y 27 de
  `pypi_90` (57 paquetes, 4,183 cortes reales: T3 240, `wheels_29` 3,732,
  `pypi_90` 211). No se añade ni quita ningún paquete ni corte. Los reales
  deben reproducir `nulo_grados.json > muestra > <familia> > paquetes` y
  `ambitos > <familia> > real_muestra` campo a campo.
- **Compuerta y definiciones.** Se usa `Abs(2)` y la misma definición de
  `lam`, `cadena` y `lado` que `marco.desglose`/`marco.cortes_de_paquete`.
  El bloque externo candidato es el `max_out` original del grafo (SCC externa
  mayor con `|C| ≥ 2`, desempate por nombre mínimo); como el nulo sólo
  reordena aristas dentro de `L`, ese candidato externo y los nombres de los
  vértices se conservan. El desempate de `M` entre bloques internos y externo
  es el sellado: `(-tamaño, nombre mínimo)`.
- **Nulo de grados extendido.** Mismo protocolo M1.4/M1.5: Maslov–Sneppen
  sobre la SCC mayor `L`, `R = 64` réplicas por paquete, semilla
  `int.from_bytes(sha256("20261228|familia|paquete|replica")[:8], "big")`,
  PRNG splitmix64, `ENTREMEZCLA = 10` swaps aceptados por arco, lotes
  aceptados sólo si el digrafo sigue fuertemente conexo, mismos tamaños de
  lote de `nulo_grados.py`. La única extensión es registrar también el lado
  de cada puente fuerte en el camino rápido, con la misma selección de `M`.
- **Estratos de lado.** Para cada ámbito (familia o agregado de las tres) y
  cada réplica se agregan los contadores:
  - `all`: todos los cortes;
  - `lam2`: cortes con `lam = 2` y `cadena = True`;
  - `long`: cortes con `lam ≥ 3` y `cadena = True`;
  - `sin`: cortes con `cadena = False`.
  Para cada estrato `x` se registran `F_x` (`forward_only`), `R_x`
  (`return_only`), `B_x` (`both`) y `N_x = F_x + R_x + B_x`, con
  `S_x = F_x − R_x`. Se exige la partición
  `N_lam2 + N_long + N_sin = N_all` y `sin_lam_lt4 = 0` en real y nulo
  (todo `lam = 2` debe tener cadena; si no, es fallo).
- **Estadísticos.** Para cada estrato con `N_x > 0`:
  `p_x = S_x / N_x` (Fracción exacta en `[-1, 1]`; valores menores indican
  más `return_only`). Los contrastes de reversión son
  `D_sin = p_sin − p_lam2` y `D_long = p_long − p_lam2`. Si en una réplica
  algún denominador es cero para el estadístico, esa réplica se excluye para
  ese estadístico y se reporta `R_eff`; los p-valores exactos son
  `p_ge = (1 + #{r definidas: x_r ≥ x_obs}) / (R_eff + 1)` y
  `p_le = (1 + #{r definidas: x_r ≤ x_obs}) / (R_eff + 1)`. Se reportan
  además media, mediana inferior, mínimo y máximo exactos y en `d6`
  (truncamiento a 6 decimales), junto con el observado exacto y `d6`.
- **Aritmética y determinismo.** Sólo `int` y `Fraction`; cero `float` en
  lógica y artefactos; cero red; cero reloj; rutas relativas `_rel` en el
  JSON; dos ejecuciones consecutivas deben producir bytes idénticos.
- **Nomenclatura.** `2_ciclo` y `cadena_simetrica`, nunca “hairpin”; P3/P5
  son identidades; P1 y P2 siguen siendo las dos únicas leyes empíricas.
  Ningún resultado de M1.11 se promueve a ley empírica.

## Hipótesis primaria

### `H_LADO_LAMBDA2_WHEELS` — polaridad de lado de los cortes `λ=2` en `wheels_29`

**Enunciado.** En la muestra M1.4 de `wheels_29`, la polaridad
`p_lam2 = (#forward_only − #return_only) / N_lam2` de los cortes `λ=2` no es
compatible con el nulo de grados preservados, o sí lo es.

**Estadístico primario.** `p_lam2` sobre los 15 paquetes de `wheels_29`
agregados por réplica; observado real `−860/3374 = −430/1687`.

**Veredicto.**

- `POLARIDAD_MAS_RETURN_QUE_GRADOS` si `p_le = 1/65` (el real queda por
  debajo de las 64 réplicas nulas);
- `POLARIDAD_MAS_FORWARD_QUE_GRADOS` si `p_ge = 1/65` (el real queda por
  encima de las 64 réplicas nulas);
- `COMPATIBLE_CON_GRADOS` en cualquier otro caso.

## Contrastes secundarios preinscritos (no cambian el veredicto primario)

Todos usan el mismo nulo de grados extendido y el mismo formato exacto de
p-valores, sin corrección múltiple y sin colapsarlos en una sola etiqueta.
Para cualquier estadístico de nivel `p_x` se aplica la regla:
`POLARIDAD_MAS_RETURN_QUE_GRADOS` si `p_le = 1/65`,
`POLARIDAD_MAS_FORWARD_QUE_GRADOS` si `p_ge = 1/65`,
`COMPATIBLE_CON_GRADOS` en otro caso. Para cualquier contraste
`D = p_a − p_b`: `CONTRASTE_MAYOR_QUE_GRADOS` si `p_ge = 1/65`,
`CONTRASTE_MENOR_QUE_GRADOS` si `p_le = 1/65`,
`COMPATIBLE_CON_GRADOS` en otro caso.

1. **`D_sin` en `wheels_29`**: `p_sin − p_lam2`; mide la reversión entre
   cortes sin cadena y `λ=2` (real `2/3 − (−430/1687) = 4664/5061`).
2. **`D_long` en `wheels_29`**: `p_long − p_lam2`; mide la reversión entre
   `λ≥3` con cadena y `λ=2` (real `−31/253 + 430/1687 = 56493/426811`).
3. **`p_sin` en `wheels_29`**: nivel de polaridad de los cortes sin cadena.
4. **`p_long` en `wheels_29`**: nivel de polaridad de `λ≥3` con cadena.
5. **`p_lam2` en T3**.
6. **`p_lam2` en `pypi_90`**.
7. **`p_lam2` en el agregado de las tres familias**.
8. **`D_sin` en el agregado de las tres familias**.
9. **`D_long` en el agregado de las tres familias**.

**Diagnóstico descriptivo por paquete (sin veredicto).** Se reportan, para
cada uno de los 57 paquetes, sus contadores reales `F, R, B, N, S` por
estrato, su `p_lam2` real exacto, y la media nula de `S` y `N` por estrato,
para mostrar si el agregado depende de unos pocos paquetes. Este diagnóstico
no añade hipótesis ni p-valores.

## Validaciones obligatorias antes de veredictos

Cualquier fallo de cualquiera de estos puntos aborta con RC 1 y no escribe el
JSON de salida:

1. **Integridad de fuentes y autotest base.** `sha256(nulo_grados.py)` debe
   coincidir con `nulo_grados.json > sha256_script`; registrar
   `sha256(PREREGISTRO_M1_11.md)` y `sha256(hipotesis_m1_11.py)`. Ejecutar
   `nulo_grados.autotest_rapido()`: 120 casos, 0 fallos.
2. **Autotest del instrumento extendido con lado.** Sobre digrafos pequeños
   fuertemente conexos generados de forma determinista (semilla entera fija,
   `n` entre 2 y 7; con y sin candidato externo sintético) comparar el camino
   rápido extendido contra fuerza bruta por corte (quitar la arista, SCC,
   bloques `|C| ≥ 2`, candidato externo, desempate `(-tamaño, nombre)`,
   `lado`); exigir `fallos = 0` en todos los casos y en los tres valores de
   `lado` cuando aparezcan.
3. **Validación real contra el instrumento sellado.** Para los 57 paquetes de
   la muestra, `marco.cortes_de_paquete` (gate `Abs(2)`) debe coincidir
   exactamente con el camino rápido extendido en el multiconjunto de
   `(lam, cadena, lado)`, en el total de cortes y en los contadores base
   `cortes`, `sin_cadena`, `lam4_sin_cadena`, `lam4_con_cadena`, `lam2`,
   `sin_lam_lt4`. El total debe ser 4,183 cortes (T3 240, `wheels_29` 3,732,
   `pypi_90` 211) y coincidir con los reales sellados de `muestra` y
   `ambitos`.
4. **Reproducción exacta del nulo M1.4.** Con las mismas 57 semillas y el
   mismo rewire, el nulo regenerado debe reproducir exactamente:
   - por paquete en `nulo_grados.json > muestra`: `n`, `m`,
     `objetivo_swaps`, `swaps_aceptados_total`, `intentos_total`,
     `rechazos_total`, `rollbacks_total`, `cortes_reales`,
     `sin_cadena_reales`, `lam4_sin_cadena_reales`,
     `lam4_con_cadena_reales`, `lam2_reales`, `cortes_nulo_medio`,
     `sin_cadena_nulo_medio`, `lam4_sin_cadena_nulo_medio`;
   - por familia y en el agregado: `ambitos > <ámbito> > real_muestra`,
     `nulo > sin_lam_menor_4`, y para los cinco campos `cortes`,
     `sin_cadena`, `lam4_sin_cadena`, `lam4_con_cadena`, `lam2` todos los
     campos de `nulo > estadisticas` (`min`, `max`, `suma`, `media`,
     `mediana_inferior`, `real_muestra`) y de `nulo > metricas`
     (`real_muestra`, `real_muestra_exacta`, `nulo_min`, `nulo_max`,
     `nulo_media`, `nulo_mediana_inferior`, `p_ge`, `p_ge_exacta`, `p_le`,
     `p_le_exacta` y campos de corpus cuando existan).
5. **Consistencia interna del lado.** Comprobar en real y en todas las
   réplicas: `N_lam2 + N_long + N_sin = N_all`, `F_x + R_x + B_x = N_x`,
   `S_x = F_x − R_x`, los 57 paquetes presentes en cada réplica, y
   `sin_lam_lt4 = 0`. Cualquier fallo o réplica incompleta aborta.

## Orden de salida y cierre

El JSON `hipotesis_m1_11.json` llevará, en orden fijo: metadatos
(`experimento`, `definicion`, `semilla_maestra`, `replicas`, `entremezcla`,
`derivacion_semilla`, `p_valores`, `compuerta`, `fuentes` con rutas
relativas `_rel`), `preregistro`, `sha256_script`, `validaciones` (autotest
base, autotest extendido, validación real, reproducción M1.4, consistencia de
lado; todas con `fallos = 0`), `real_muestra` (contadores y proporciones por
ámbito y estrato; reales exactos), `nulo` (series/summaries por ámbito y
estadístico con `R_eff`, p-valores y resúmenes), `diagnostico_por_paquete`,
`H_LADO_LAMBDA2_WHEELS` (primario), `secundarios` (puntos 1–9) y
`veredictos` con el primario primero. Cero rutas absolutas en el JSON.

El script será determinista: dos ejecuciones consecutivas con
`PYTHONDONTWRITEBYTECODE=1 python3.14 -B` deben producir archivos idénticos
byte a byte (`cmp` RC 0). No se moverán commits anteriores ni la etiqueta
`corte-m1-v1`; no habrá push ni depósito Zenodo. El cierre actualizará
`LEMA_PUENTE_FUENTE_SUMIDERO.md` y `LEEME.md`, regenerará `MANIFIESTO.sha256`
con `sellar.py --check` RC 0, dejará el árbol limpio y cero `__pycache__` /
`*.pyc`, y commiteará el cierre de M1.11.
