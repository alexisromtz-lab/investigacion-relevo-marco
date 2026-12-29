# Prerregistro M1.8 — residuo doble de M1.7: bloques pequeños no forzados por grados

Este prerregistro se fija **antes** de crear `hipotesis_m1_8.py` y antes de
ejecutar el nulo de grados M1.4 extendido que usa M1.8. Pertenece a
`investigacion-relevo-marco`.

## Aclaración previa sobre la hipótesis propuesta en conversación

En la conversación se propuso seguir `H_RESIDUO_PURE2` diciendo que «los 10
arcos residuales» de `H_ABS2_NULO` podrían coincidir con los 12 arcos de los 6
pares `pure2`. Al revisar los artefactos ya sellados antes de medir nada nuevo,
esa formulación literal queda corregida:

- Los 6 nodos `pure2` no forzados de M1.7 (`H_6_NOFORZADOS`) son nodos hoja
  `indeg = outdeg = 1`, `pred = succ`; cada uno produce 2 cortes `λ = 2`,
  `dc = 1`, subtipo `2_ciclo` (12 arcos en total en wheels_29; 3 de esos nodos,
  `cohere`, `dagster`, `mlflow`, caen dentro de la muestra M1.4).
- Los 10 cortes residuales de `H_ABS2_NULO` en la muestra M1.4 (los únicos
  cortes sin bloque unitario en `L-e`) no son `dc = 1` ni `2_ciclo`: son
  cortes `λ = 2`, `dc ≥ 2`, con bloque principal de tamaño `M ≥ 2` y bloque
  perdido de tamaño `dc ≥ 2` (perfil sin ningún `1`). Son 10 cortes en
  `vue:packages/reactivity` (2), `mlflow` (3), `openai` (1), `invoke` (1) y
  `rich-click` (3). Ninguno de los 10 puede ser uno de los 12 arcos `2_ciclo`
  porque `dc ≥ 2 ≠ 1`.

Por tanto la pregunta que sí queda abierta, y que este prerregistro contrasta,
es si los **dos residuos** de M1.7 —el exceso de nodos `pure2` sobre el nulo de
grados (`H_6_NOFORZADOS`) y los cortes `λ = 2` sin bloque unitario
(`H_ABS2_NULO`)— son manifestaciones de un mismo componente residual no
forzado por grados, o si son fenómenos separados. No se prueba la identidad
literal de arcos (ya refutada por `dc`).

## Reglas comunes

- Universo primario: la muestra estratificada sellada de M1.4 (`nulo_grados.json`
  > `muestra`): 57 paquetes (`T3` 15, `wheels_29` 15, `pypi_90` 27). De ellos
  18 son paquetes fijos sin swaps aceptados (`T3` 5, `wheels_29` 2, `pypi_90`
  11, lista `nulo_grados.json > paquetes_fijos`) y 39 son paquetes libres
  (con al menos un swap aceptado). Las pruebas primarias se hacen sobre los 39
  paquetes libres, para no mezclar constantes fijas que el nulo no puede mover;
  se reportan también los totales sobre los 57.
- Aritmética: solo `int` y `Fraction`; cero `float` en lógica y artefactos;
  truncamiento a 6 decimales (`d6`) al imprimir; p-valores Monte Carlo exactos
  `(1 + #{...})/(R + 1)`.
- Nulo de grados: mismo protocolo M1.4 (Maslov–Sneppen sobre la SCC mayor `L`,
  `R = 64` réplicas, `ENTREMEZCLA = 10` swaps aceptados por arco, lotes
  aceptados solo si el grafo sigue fuertemente conexo, PRNG splitmix64 con
  semilla `int.from_bytes(sha256("20261228|familia|paquete|replica")[:8],
  "big")` y los mismos tamaños de lote de `nulo_grados.py`). No se mezcla con
  el nulo de incidencia (`seed 20261222`, 100 réplicas). El nulo M1.7 de
  `hipotesis_m1_7.py` usó la misma derivación; sus resúmenes por paquete de
  `cohere`, `dagster` y `mlflow` (los tres de los 4 paquetes de H6 presentes en
  M1.4) se usan como validación cruzada exacta.
- Nomenclatura: `2_ciclo` y `cadena_simetrica`, nunca `hairpin`; `(1,1)` no es
  sinónimo de 2-ciclo/tangente; P3/P5 son identidades; P1 y P2 son las únicas
  leyes empíricas.
- Validación obligatoria antes de veredictos (cualquier fallo aborta RC 1):
  1. Reproducir exactamente los recuentos reales por paquete y agregados de
     `nulo_grados.json` (`cortes`, `sin_cadena`, `lam2`, `lam4_con_cadena`,
     `lam4_sin_cadena`), los totales reales 4183 cortes / 3735 `λ=2` / 4173
     `unit_int` de `hipotesis_m1_7.json > H_ABS2_NULO`, y los recuentos
     `pure2` sellados en `residuo_lam2_dc.json` (`nodos_1_1_2_ciclo` y
     `2*nodos = cortes_1_1_2_ciclo`).
  2. Para cada paquete de los 57, el número de cortes residuales
     `lam2_sin_unit` medido por el camino rápido debe igualar el número de
     entradas de `residuo_lam2_dc.json > familias[fam].paquetes[pkg].dc_ge2_detalle`
     con `M >= 2` (los `dc ≥ 2` con `M = 0`, como los grafos de `n = 2`, tienen
     perfil `[1, 1]` con bloques unitarios y **no** son residuales). El total
     real debe ser 10, en los 5 paquetes nombrados arriba.
  3. En las 64 réplicas del nulo, reproducir exactamente las estadísticas
     selladas de M1.4 (`nulo_grados.json`): por familia y agregado para
     `cortes`, `sin_cadena`, `lam2`, `lam4_con_cadena`, `lam4_sin_cadena`;
     medias nulas por paquete y contadores de swaps/intentos/rechazos/rollbacks;
     y la lista de paquetes fijos.
  4. Para `cohere`, `dagster` y `mlflow`, reproducir exactamente los resúmenes
     nulos por paquete de `hipotesis_m1_7.json > H_6_NOFORZADOS > por_paquete`
     (real 1 cada uno; media, mediana inferior, mínimo, máximo, `p_ge` y `p_le`
     exactos).
  5. Las métricas extendidas del nulo se calculan con el mismo camino rápido
     validado en (1)-(2): `pure2_pkg` (nodos `w` de `L` con
     `indeg = outdeg = 1`, `pred = succ` y `L\w` fuertemente conexa, igual que
     H6) y `lam2_sin_unit_pkg` (cortes con `λ = 2` cuyo perfil no contiene
     ningún bloque de tamaño 1; equivale a `λ = 2, dc ≥ 2` con bloque principal
     `M ≥ 2`).

## Recuentos reales sellados que motivan M1.8 (sin nulo nuevo)

- En los 57 paquetes de M1.4: `pure2` total 22 nodos (44 cortes `2_ciclo`), de
  los cuales 13 nodos están en paquetes fijos (`qdrant-client` 10, `vue-query`
  2, `jsonschema` 1) y 9 en paquetes libres (`nest:packages/testing`,
  `vue:packages/reactivity`, `cohere`, `mlflow`, `dagster`, `websockets`,
  `taskiq`, `jinja2`, `quart`, 1 cada uno). Paquetes con `pure2 > 0`: 12 en
  total, 9 libres.
- Cortes residuales `λ = 2` sin bloque unitario: 10 en total, todos en paquetes
  libres y en 5 paquetes (`vue:packages/reactivity` 2, `mlflow` 3, `openai` 1,
  `invoke` 1, `rich-click` 3).
- Solape de paquetes con `pure2 > 0` y paquetes con residual `> 0`: 2 paquetes
  (`vue:packages/reactivity`, `mlflow`) tanto en los 39 libres (9 y 5 paquetes
  respectivamente) como en los 57 (12 y 5).

---

## (1) H_PURE2_M14 — extensión de H6 a la muestra M1.4

**Enunciado.** ¿El exceso de nodos `pure2` sobre el nulo de grados que H6 midió
en 4 paquetes de wheels_29 aparece también al sumar los 39 paquetes libres de la
muestra estratificada M1.4 (las tres familias)?

**Estadístico primario.** `T_pure2 = Σ_{39 paquetes libres} pure2_pkg` por
réplica; real observado `9`. Se contrasta contra las 64 réplicas con `p_ge`,
`p_le`, media, mediana inferior, mínimo y máximo. Secundarios: mismo total
sobre los 57 paquetes (real 22), por familia y por paquete.

**Veredicto.**

- `EXCESO_NO_FORZADO_POR_GRADOS` si `p_ge = 1/65` y media nula `< 9`;
- `DEFICIT_RESPECTO_AL_NULO` si `p_le = 1/65` y media nula `> 9`;
- `COMPATIBLE_CON_GRADOS` en cualquier otro caso.

---

## (2) H_RESIDUO_LAM2_M14 — los 10 cortes `λ = 2` sin bloque unitario

**Enunciado.** `H_ABS2_NULO` mostró que 4,173/4,183 cortes de M1.4 tienen bloque
unitario interno (`unit_int`), con tasa global compatible con el nulo de grados.
Quedan 10 cortes que no lo tienen: todos `λ = 2, dc ≥ 2`. ¿Son esos 10 cortes
residuales un artefacto forzado por los grados (el nulo produce una cantidad
parecida) o exceden al nulo?

**Estadístico primario.** `T_resid = Σ_{39 paquetes libres} lam2_sin_unit_pkg`
por réplica; real observado `10`. Se contrasta contra las 64 réplicas con `p_ge`,
`p_le`, media, mediana inferior, mínimo y máximo. Secundarios: total sobre los 57
paquetes (real 10; los fijos aportan 0), por familia y por paquete.

**Veredicto.**

- `EXCESO_NO_FORZADO_POR_GRADOS` si `p_ge = 1/65` y media nula `< 10`;
- `DEFICIT_RESPECTO_AL_NULO` si `p_le = 1/65` y media nula `> 10`;
- `COMPATIBLE_CON_GRADOS` en cualquier otro caso.

---

## (3) H_RESIDUO_PURE2 — ¿un solo componente residual no forzado?

**Enunciado.** Si los dos residuos de M1.7 son un mismo fenómeno, entonces
(a) su combinación debe exceder también al nulo de grados y (b) deben aparecer
juntos en los mismos paquetes más de lo esperado por azar. Si la combinación es
compatible con grados o no hay co-localización, son fenómenos separados aunque
uno o ambos excedan individualmente.

**Estadístico primario conjunto (`H_RESIDUO_PURE2`).** Por réplica,
`J = 2·T_pure2 + T_resid` sobre los 39 paquetes libres (unidades de corte
`λ = 2`: cada nodo `pure2` aporta sus 2 cortes `2_ciclo`; cada residual aporta
su corte `λ = 2` sin bloque unitario). Real observado:
`J_real = 2·9 + 10 = 28`. Se contrasta contra las 64 réplicas con `p_ge`, `p_le`,
media, mediana inferior, mínimo y máximo. Veredicto:

- `EXCESO_CONJUNTO_NO_FORZADO_POR_GRADOS` si `p_ge(J) = 1/65` y media nula
  `< 28`;
- `DEFICIT_CONJUNTO` si `p_le(J) = 1/65` y media nula `> 28`;
- `COMPATIBLE_CON_GRADOS` en cualquier otro caso.

**Contraste de co-localización (secundario preinscrito).** Sobre los 39
paquetes libres, sea `A` el conjunto de paquetes con `pure2 > 0` (`|A| = 9`) y
`B` el de paquetes con `lam2_sin_unit > 0` (`|B| = 5`); observado `O = |A ∩ B|
= 2`. Bajo asignación aleatoria uniforme de los 5 paquetes de `B` entre los 39,
`P(O ≥ 2) = Σ_{k=2}^{5} C(9,k)·C(30,5-k) / C(39,5) = 2962/9139`. Se reporta
también el análogo sobre los 57 paquetes (`|A| = 12`, `|B| = 5`, `O = 2`,
`P(O ≥ 2) = 1699/6042`). Nivel exacto prefijado `1/20`:

- `SOLAPE_EXCESIVO` si `P(O ≥ obs) ≤ 1/20`;
- `SOLAPE_NO_EXCESIVO` en otro caso.

**Lectura prefijada (sin cambiar veredictos).** Se reportan por separado los
resultados de (1), (2), (3) conjunta y el solape; no se colapsan en una sola
etiqueta. Si `J` excede pero el solape no, la lectura es «exceso agregado de
bloques `λ = 2` pequeños no localizado en los mismos paquetes»; si `J` es
compatible con grados, no hay evidencia de un componente conjunto. El resultado
no se promueve a ley empírica: P1 y P2 siguen siendo las únicas leyes empíricas,
y este contraste solo mide el residuo frente al nulo de grados.

---

## Orden de salida y cierre

El JSON `hipotesis_m1_8.json` llevará `veredictos` en el orden fijo
`1 H_PURE2_M14`, `2 H_RESIDUO_LAM2_M14`, `3 H_RESIDUO_PURE2`, con validaciones
cruzadas, recuentos exactos, fuentes relativas (`_rel`), `sha256_script` y cero
rutas absolutas. El script será determinista: dos ejecuciones consecutivas con
`PYTHONDONTWRITEBYTECODE=1 python3.14 -B` deben producir archivos idénticos
(`cmp` RC 0). El cierre actualizará `LEMA_PUENTE_FUENTE_SUMIDERO.md` y
`LEEME.md`, regenerará `MANIFIESTO.sha256` con `sellar.py --check` RC 0 y
commiteará sin mover commits anteriores, sin push y sin Zenodo.
