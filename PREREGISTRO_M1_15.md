# Prerregistro M1.15 — corte `import type`: re-extracción de T3 sin aristas solo-tipo

Este prerregistro se fija **antes** de crear `extraer_t3_valor.py`,
`grafos_t3_valor.json`, `hipotesis_m1_15.py` o `hipotesis_m1_15.json` y antes de
ejecutar cualquier re-extracción. Pertenece a `investigacion-relevo-marco`.
Continúa M1.1–M1.14 sin reabrir ni modificar sus artefactos ni sus datos. **No
toca** `~/investigacion-relevo-t3` (`bf1f580`, tag `corte-t3-v1`): sus archivos se
leen en solo lectura y quedan byte-idénticos. No usa red, no mueve tags, no hace
push y no deposita nada en Zenodo.

## Motivación y alcance

El extractor sellado de T3 (`extraer_ts.py`, `sha256 0efb5a50475806ffe4d9a5180e768b0d9960f85cff5b681276fe2f69b372a591`)
acepta `import type` y `export type` en `PATRON_IMPORT`, pero colapsa todos los
matches en un único conjunto de aristas. Como consecuencia, `datos/grafos_t3.json`
guarda las 10,039 aristas en `clases.import` con `clases.type = []` y `clases.deferred = []`,
y no permite distinguir un import de valor de uno solo de tipo. `LEEME.md` §6 y
`REGISTRO_MATEMATICO.md` dejan este arreglo como corte aparte precisamente porque
cambia el grafo T3 y, con él, todos los números medidos sobre T3.

M1.15 es un **corte metodológico de corrección de extracción**, no una ley nueva.
Su objetivo es re-extraer exactamente las mismas 30 unidades T3 y el mismo universo
de 4,486 nodos bajo una variante **solo-valor** (sin aristas que provengan
únicamente de matches de tipo), y medir antes/después el efecto sobre:

1. el grafo (aristas totales, aristas solo-tipo, aristas mixtas);
2. la estructura de SCC (`L`, `scc_ge2`, paquetes que perderían `|L| ≥ 2`);
3. los cortes sellados de T3 (los 408 originales: cuáles permanecen, cambian o
   desaparecen; cuáles aparecen nuevos), con `λ`, `cadena`, `lado`, `dc` y régimen;
4. las dos únicas leyes empíricas, **P1** y **P2**, con las mismas definiciones y
   umbrales sellados de `~/investigacion-relevo-t3/evaluar_t3.py`
   (`hipotesis_abanico.md` §7).

**Terminología obligatoria.** Se mantiene `2_ciclo` frente a `cadena_simetrica`
(nunca “hairpin”); `(1,1)` no se equipara a 2-ciclos ni a tangentes. P3 y P5 son
identidades; **P1 y P2 siguen siendo las dos únicas leyes empíricas**. Ningún
resultado de M1.15 se promueve a ley empírica.

## Universo congelado e insumos de solo lectura

La re-extracción usa exactamente las 30 unidades ya fijadas por T3, sin volver a
ejecutar el embudo de selección ni re-seleccionar paquetes:

- claves de paquete: las 30 claves de `datos/grafos_t3.json > paquetes` (idénticas
  a las de `datos/seleccion_t3.json > paquetes[].pkg`);
- repos y commits congelados (los mismos de `fijar_t3.py`):
  - `astro`: `d5af08b89ffd1dd0bafe6eb08be8cb7d821a021b`
  - `hono`: `717dc17cb80bff270ddc557614fe3c3e1b916a1f`
  - `nest`: `50e2c19281fdcd2667d2667dfc4b907b376b851b`
  - `query`: `e7916a9e2eb695531fe3aa7bc9983e3bc734889a`
  - `trpc`: `07180f3a07094649340d864db9f5cb4a22dfbe7b`
  - `vue`: `f03b8ef784ff258dd84f5107d91534d437bbf378`
- clones locales de solo lectura en `~/.cache/fase-ast/clones/<repo>`;
- paquetes por repo: `astro` 9, `hono` 2, `nest` 6, `query` 3, `trpc` 3, `vue` 7;
- nodos: **4,486**; aristas selladas: **10,039**; cortes sellados: **408**.

Antes de extraer, el script verificará para cada repo que el clon existe, que
`git rev-parse HEAD` es exactamente el commit congelado y que
`git status --porcelain` está vacío. Si falta un clon o no coincide, **aborta con
RC 2 sin escribir artefactos** (bloqueo de insumos, no resultado científico). Si
cualquier otra validación falla, aborta con RC 1 sin escribir artefactos. No se
descarga nada.

Hashes sellados que se verifican antes de medir (solo lectura):

- `datos/grafos_t3.json`: `13336a386d0214a8fa5d4a2c6c69ddd8cf512098da1ad74d70e635d47a074dce`
- `cortes_t3.json`: `4906a42f4b12df3d726756448f147dd5dc850c2a6856601c2f6c1d477585bd89`
- `datos/seleccion_t3.json`: `cad1816ea73891319064ef11ffccd761c725b0540424ebb26b96c5e45e8b9342`
- `resumen_t3.json`: `8339ecad918a0506c42def60285688ff73cf49c918e3d48631b341043ef38dcd`
- `extraer_ts.py`: `0efb5a50475806ffe4d9a5180e768b0d9960f85cff5b681276fe2f69b372a591`

## Contrato exacto de la variante solo-valor

La variante nueva vive únicamente como script nuevo en este directorio
(`extraer_t3_valor.py`). Conserva **sin cambios** el contrato de universo,
resolución y extracción de `extraer_ts.py` sellado:

- mismas extensiones `EXTS`, mismos `EXCLUIDOS`, mismo `NO_PUBLICABLES` (no
  aplicado como filtro nuevo porque las 30 raíces ya están fijadas), mismo
  `_dentro_de_subpaquete`, mismo `universo`;
- mismas reglas de resolución `resolver`: `base+ext` en orden `EXTS`, `base` tal
  cual, `base/index+ext`, respaldo `.js`/`.mjs`/`.cjs`/`.jsx` → `.ts`/`.tsx`/`.mts`/`.cts`,
  con recorte de `?…` y `#…`;
- solo especificadores relativos (prefijo `.`); externos y no resueltos se publican
  exactamente como antes y no son aristas; se excluyen auto-aristas (`destino == n`);
- **el mismo `PATRON_IMPORT`** del extractor sellado: la lista de ocurrencias
  `(fichero, span, especificador, destino)` hallada en cada paquete debe ser
  exactamente la que produce el patrón sellado. La única novedad es que cada
  ocurrencia se clasifica además como `tipo` o `valor`, y el grafo solo-valor usa
  únicamente las ocurrencias `valor`.

### Clasificación de cada ocurrencia (`tipo` vs `valor`)

La clasificación se aplica a cada match del `PATRON_IMPORT` sellado, de forma
lexical y determinista, sin usar el resultado de la medición. Un `<ident>` es un
tokens `[A-Za-z_$][A-Za-z0-9_$]*`. Ante cualquier duda sintáctica no cubierta
explícitamente, la ocurrencia se clasifica como **`valor`** (conservadora: conserva
la arista y nunca borra una arista por una suposición). Reglas exactas:

1. **`import type … from '<spec>'`** (con `…` distinto de `from` como nombre por
   defecto, p. ej. `import type X from`, `import type { A } from`,
   `import type * as ns from`): **`tipo`**.
2. **`export type … from '<spec>'`** (`export type { A } from`,
   `export type * from`): **`tipo`**. `export type * as ns from` no es capturado
   por el patrón sellado (residual heredado; ver abajo).
3. **Listas con llaves `import { … } from` y `export { … } from`**:
   - se toma el texto entre `{` y `}`;
   - se eliminan comentarios `/* … */` y `// …` (hasta fin de línea) de forma
     determinista; si queda un comentario no cerrado, la ocurrencia es **`valor`**;
   - se divide por comas de primer nivel y se recortan espacios; una lista vacía
     es **`valor`**;
   - es **`tipo`** si **todos** los especificadores no vacíos tienen la forma
     `type <ident>` o `type <ident> as <ident>`;
   - si hay al menos un especificador sin `type` (lista mixta) o alguno no encaja
     exactamente, es **`valor`**.
4. **`import type <ident> = require('<spec>')`**: **`tipo`**. Se reconoce cuando el
   texto inmediatamente anterior al `require` del match coincide, desde el inicio
   de línea o del último `;`, con `import type <ident> =` (espacios permitidos).
   `import <ident> = require('<spec>')` es **`valor`**.
5. **`require('<spec>')`** (sin el prefijo de importación de tipo anterior):
   **`valor`**.
6. **`export = require('<spec>')`** u otras llamadas `require`: **`valor`**.
7. **`import('<spec>')` dinámico**: **`valor`**, incluso cuando aparece en posición
   de tipo como `typeof import('<spec>')`. Es un residual declarado: no se intenta
   distinguir `import()` de tipo de `import()` de ejecución en este corte.
8. **`import '<spec>'`** (side-effect), `import X from`, `import * as ns from`,
   `export * from`, `export { A } from`: **`valor`**.
9. **`import type from '<spec>'`**: ambiguo (nombre por defecto `type` frente a
   palabra clave seguida de `from`); se clasifica como **`valor`**.
10. **`import { type as t } from '<spec>'`** y `export { type as t } from`:
    **`valor`** (no encaja en `type <ident>` seguido de `as <ident>` porque `as`
    ya ocupa el lugar de `<ident>`).

Residuales y ambigüedades documentados (no se “arreglan” en este corte porque
cambiarían los matches respecto del sellado y romperían `E_valor ⊆ E_T3`):

- `typeof import('./x')` y `import('./x')` en posición de tipo se quedan como
  `valor`;
- comentarios o cadenas de texto fuera de las llaves: el patrón es lexical, no un
  parser de TypeScript; si un texto en comentario/string coincide con el patrón,
  se clasifica con estas mismas reglas y, si solo hay coincidencias de tipo, su
  arista puede quedar en `E_solo_tipo`; se reporta en los diagnósticos;
- `export * as ns from` y `export type * as ns from` no son capturados por el
  patrón sellado (no producen arista ni antes ni después);
- `import { type "nombre" }` con especificador de cadena o identificadores no
  ASCII caen en `valor` por la regla `<ident>` y la regla conservadora;
- una ocurrencia `type` y otra `valor` que resuelvan a la misma arista `(n, d)`
  dejan la arista en el grafo solo-valor (clase `mixta`), no en `E_solo_tipo`.

### Conjuntos de aristas

Para cada paquete, con `E_T3` = conjunto sellado de aristas leído de
`grafos_t3.json` (union de todas las clases):

- `E_valor` = aristas con al menos una ocurrencia clasificada `valor`;
- `E_tipo` = aristas con al menos una ocurrencia clasificada `tipo`;
- `E_solo_tipo` = `E_T3 \ E_valor` (aristas que existían solo por matches de tipo);
- `E_mixta` = `E_valor ∩ E_tipo`.

Validaciones algebraicas obligatorias en cada paquete:

- `E_valor ⊆ E_T3`, `E_tipo ⊆ E_T3`;
- `E_T3 = E_valor ∪ E_tipo`;
- `E_solo_tipo = E_T3 \ E_valor`;
- `|E_T3| = |E_valor| + |E_solo_tipo|`;
- `|E_valor| + |E_tipo| = |E_T3| + |E_mixta|`;
- los nodos de cada paquete son exactamente los nodos sellados (suma 4,486);
- `Σ |E_T3| = 10,039` y `Σ |E_valor| + Σ |E_solo_tipo| = 10,039`.

El artefacto de grafo nuevo será `grafos_t3_valor.json`, con las mismas 30 claves
de paquete y el esquema compatible con `marco.py`:
`{"paquetes": {pkg: {"nodos": [...], "clases": {"import": E_valor_ordenado,
"type": [], "deferred": []}}}, "auditoria_tipo": ...}`. `clases.import` contiene
**solo** `E_valor` (ordenado lexicográficamente como pares `[a, b]`), para que
`marco.aristas_de` lea únicamente aristas de valor. `auditoria_tipo` publica por
paquete los recuentos de ocurrencias por regla, `|E_T3|`, `|E_valor|`, `|E_tipo|`,
`|E_solo_tipo|`, `|E_mixta|`, y las listas ordenadas `E_solo_tipo` y `E_mixta`.
Incluye metadatos sin valores absolutos ni reloj (`preregistro`, `sha256_script`,
`fuentes` con rutas relativas `_rel`).

## Métricas antes/después (fijadas de antemano)

Se comparan dos estados con las mismas 30 unidades y las mismas convenciones de
`marco.py` (`Abs(2)`, convención sellada):

- **Antes**: grafo T3 sellado (`grafos_t3.json`, 10,039 aristas) y `cortes_t3.json`
  (408 cortes).
- **Después**: grafo solo-valor `grafos_t3_valor.json` (`E_valor`).

Para ambos estados se registran, por paquete, por repo y agregado:

1. **Grafo**: `N` nodos, `E` aristas, `|E_T3|`, `|E_valor|`, `|E_tipo|`,
   `|E_solo_tipo|`, `|E_mixta|`, fracción `|E_valor| / |E_T3|` exacta y en `d6`.
2. **SCC**: `|L|` (tamaño de la SCC mayor de `geometria.armar`), `scc_ge2` y
   `L_sin_nodos`; lista exacta de `paquetes_perdidos_L` = paquetes cuyo `|L|`
   nuevo queda `< 2` (si los hay). No se descarta ningún paquete del censo fijo de
   30: la **vista fija 30** es la primaria y los paquetes con `|L| < 2` aportan
   cero cortes; la **vista viva** (subconjunto con `|L| ≥ 2` y al menos un corte)
   se reporta como secundaria. Si `paquetes_perdidos_L` es vacío, ambas vistas
   coinciden.
3. **Cortes**: `marco.cortes_de_paquete(nodos, aristas, Abs(2))` y las mismas
   reglas de `desglose`/`lado`/`regimen`/`relay`/`dc` del instrumento sellado.
   Se reportan: total de cortes; cortes por paquete y por repo; histograma exacto
   de `lam`; `λ = 2` (conteo y cuota exacta y `d6`); `λ = 4` (total, con cadena,
   sin cadena); `λ` máximo y paquetes del máximo; `cadena` (`True`/`False`);
   `sin_cadena` (conteo, cuota exacta y `d6`, mínimo `lam`, histograma de `lam`
   de los sin cadena, lista de paquetes); `lado` (`F` `forward_only`, `R`
   `return_only`, `B` `both`, `N`, `S = F − R` y polaridad `p = (F − R)/N` exacta
   y `d6`) para `all`, `lam2`, `long = (λ ≥ 3 con cadena)` y `sin`; `dc`
   (histograma exacto global y por `lam = 2`, `lam = 4` con/sin cadena, `sin`, y
   `dc = 1` vs `dc ≥ 2`); `regimen` (abanico/anulación/exilio); `relay`; y la
   comprobación de identidad `fuentes = sumideros = 1` en todos los cortes.
4. **Suerte de los 408 cortes originales**: cada corte sellado se identifica por
   `(pkg, u, v)`. Se reportan: `presentes_iguales` (mismo `(pkg,u,v)` en el estado
   después y todos los campos primitivos de la fila sellada idénticos campo a
   campo), `presentes_cambian` (mismo `(pkg,u,v)` con diferencias, con lista de
   campos cambiados y valores antes/después), `ausentes` (ya no son aritméticos
   críticos o ya no existen como arista), y `nuevos` (cortes del estado después
   cuyo `(pkg,u,v)` no estaba en los 408 sellados, con su fila completa). Se
   compara campo a campo la fila sellada con la fila nueva; la identidad de la
   fila se define por igualdad exacta de todos sus campos primitivos (incluidos
   `lam`, `cadena`, `lado`, `dc`, `regimen`, `fuentes`, `sumideros`, `M`,
   `M_ind`, `dc_ind`, `F`, `R`, `C2`, `C2_ind`, `max_perdido`, `n_gordos`,
   `relay`, `terminal`, y las listas ordenadas `perfil`/`gordos`).
5. **P1 y P2 sobre el estado después** (vista fija 30 primaria; vista viva
   secundaria), con las constantes selladas literales:
   - **P1**: `80–90 %` de `λ = 2` = `Fraction(4,5) ≤ λ2n / n ≤ Fraction(9,10)` y
     cola pesada `max(lam) > 20`. `SOBREVIVE` si ambos conjunctos se cumplen,
     `FALSADA` en otro caso; `SIN_DATOS` si `n = 0`.
   - **P2**: `4–7 %` sin cadena = `Fraction(4,100) ≤ nc / n ≤ Fraction(7,100)` y
     todos los cortes sin cadena con `lam ≥ 4`. `SOBREVIVE` si ambos conjunctos
     se cumplen, `FALSADA` en otro caso; `SIN_DATOS` si `n = 0`.
   Se reportan los campos completos análogos a `resumen_t3.json > P1/P2`
   (`lam_hist`, porcentajes truncados a 2 decimales como en `d2`, `no_cadena_*`,
   etc.) y el veredicto. No se cambia ningún umbral ni definición.
6. **Polaridad antes/después**: además de `lado`, se reporta el cambio exacto
   `ΔF, ΔR, ΔB, ΔN, ΔS` y `Δp` en cada estrato (`all`, `lam2`, `long`, `sin`) y
   por paquete cuando exista.

No se re-selecciona nada por el resultado: los 30 paquetes siguen siendo la
unidad experimental. Los paquetes que pierdan `|L| ≥ 2` se reportan, no se
eliminan del censo ni se compensan con paquetes nuevos.

## Validaciones obligatorias antes de escribir resultados

Cualquier fallo de estos puntos aborta con RC 1 y **no** escribe
`hipotesis_m1_15.json` ni deja artefactos parciales (el clon ausente o sucio y el
HEAD incorrecto abortan con RC 2 como bloqueo de insumos):

1. **Integridad de fuentes y precondiciones.**
   - hashes de `datos/grafos_t3.json`, `cortes_t3.json`, `datos/seleccion_t3.json`,
     `resumen_t3.json` y `extraer_ts.py` iguales a los fijados arriba;
   - los 6 clones existen, HEAD exacto de la tabla, `git status --porcelain` vacío;
   - `sha256(PREREGISTRO_M1_15.md)` y `sha256(extraer_t3_valor.py)` /
     `sha256(hipotesis_m1_15.py)` se registran en la salida;
   - `marco.py` y `geometria.py` locales son los vendors sellados
     (`geometria.py b905415e…36ef`, `marco.py 053188c5…e6d1`).
2. **Autotests de clasificación (antes de medir).** Tabla fija de casos con
   etiqueta esperada `tipo`/`valor`/`sin_match`; todos deben pasar:
   - C01 `import type X from './x'` → `tipo`
   - C02 `import type { A } from './x'` → `tipo`
   - C03 `import type * as ns from './x'` → `tipo`
   - C04 `import type X = require('./x')` → `tipo`
   - C05 `export type { A } from './x'` → `tipo`
   - C06 `export type * from './x'` → `tipo`
   - C07 `import { type A } from './x'` → `tipo`
   - C08 `import { type A, type B as C } from './x'` → `tipo`
   - C09 `export { type A } from './x'` → `tipo`
   - C10 `import { type A, B } from './x'` → `valor`
   - C11 `import { type A, /* c */ B } from './x'` → `valor`
   - C12 `import { /* c */ type A /* d */, type B } from './x'` → `tipo`
   - C13 `import { type as t } from './x'` → `valor`
   - C14 `import { } from './x'` → `valor`
   - C15 `import X from './x'` → `valor`
   - C16 `import './x'` → `valor`
   - C17 `import * as ns from './x'` → `valor`
   - C18 `import X = require('./x')` → `valor`
   - C19 `require('./x')` → `valor`
   - C20 `import('./x')` → `valor`
   - C21 `typeof import('./x')` → `valor`
   - C22 `export * from './x'` → `valor`
   - C23 `export { type A, B } from './x'` → `valor`
   - C24 `import type from './x'` → `valor` (caso ambiguo, conservador)
   - C25 `export type * as ns from './x'` → `sin_match` (residual del patrón)
   - C26 una arista con dos ocurrencias, `import type A from './x'` y
     `import B from './x'`, queda en `E_valor` y en `E_mixta`, no en
     `E_solo_tipo`.
   - C27 una arista con dos ocurrencias, `import type A from './x'` y
     `import type B from './x'`, queda en `E_tipo` y en `E_solo_tipo`, no en
     `E_valor`.
3. **Mismos nodos y contención de aristas.**
   - las 30 claves de paquete y sus listas de nodos son idénticas a las selladas;
     suma de nodos 4,486; por repo 1,508 / 356 / 1,664 / 179 / 424 / 355;
   - `Σ |E_T3| = 10,039` y por repo 3,019 / 941 / 3,513 / 458 / 944 / 1,164;
   - `E_valor ⊆ E_T3`, `E_tipo ⊆ E_T3`, `E_T3 = E_valor ∪ E_tipo`, y las
     identidades de cardinales de la sección de conjuntos se cumplen en cada
     paquete y en el total;
   - ninguna auto-arista; externos/no resueltos no se cuentan como arista.
4. **Reproducción exacta del estado antes (calibración del instrumento).**
   - `marco.cortes_de_paquete` con `Abs(2)` sobre el grafo sellado reproduce
     `cortes_t3.json` en los 408 cortes, campo a campo, 0 discrepancias; los 408
     `(pkg,u,v)` son únicos;
   - valores fijados del sellado: 30 paquetes, 4,486 nodos, 10,039 aristas,
     408 cortes; `lam`: `2→330`, `3→42`, `4→8`, `5→7`, `6→9`, `7→1`, `8→1`,
     `9→4`, `10→2`, `17→1`, `27→1`, `29→2`; `sin_cadena=23`, mínimo `lam=5`,
     todos `lam ≥ 5`; `λ=4` con cadena 8 y sin cadena 0; `lado` `F=210`, `R=164`,
     `B=34`; `regimen` abanico 389 / anulación 15 / exilio 4; `relay=14`;
     `fuentes=1` y `sumideros=1` en 408/408; `P1` y `P2` exactamente
     `SOBREVIVE` con sus campos de `resumen_t3.json` reproducidos campo a campo
     (P1 `lam2=330`, `lam2_share=55/68`, `lam2_pct=80.88`, `lam_max=29`;
     P2 `no_cadena=23`, `no_cadena_share=23/408`, `no_cadena_pct=5.63`,
     `lam_min_sin_cadena=5`).
5. **Determinismo, piping y custodia.**
   - dos ejecuciones consecutivas con
     `PYTHONDONTWRITEBYTECODE=1 python3.14 -B` producen
     `grafos_t3_valor.json` e `hipotesis_m1_15.json` idénticos byte a byte
     (`cmp` RC 0, mismo `sha256`);
   - cero `float` en lógica y artefactos (solo `int` y `Fraction`; los valores
     racionales se serializan como cadenas exactas o `d6`/`d2` truncados),
     cero red, cero reloj/marcas de tiempo variables, cero rutas absolutas
     locales en los JSON (solo `_rel`);
   - `~/investigacion-relevo-t3` queda limpio y sin `__pycache__` / `*.pyc`
     nuevos; los clones quedan intactos y limpios; ningún archivo fuera de este
     directorio se escribe.

## Regla de veredicto y parada

El veredicto es mecánico y se fija antes de medir. Se emiten siempre los campos
independientes: `nodos=4486`, `aristas_antes=10039`, `aristas_valor`,
`aristas_solo_tipo`, `aristas_mixtas`, `paquetes_perdidos_L`, `cortes_antes=408`,
`cortes_valor`, `comunes_iguales`, `comunes_cambian`, `ausentes`, `nuevos`,
`P1_despues`, `P2_despues` (vista fija 30 primaria; vista viva secundaria).
El veredicto global se asigna por prioridad fija:

1. **`T3_INVARIANTE`** si `|E_solo_tipo| = 0` (el grafo solo-valor es idéntico al
   sellado; todas las métricas después deben coincidir exactamente con antes y
   P1/P2 siguen `SOBREVIVE`).
2. **`T3_CAMBIA_CON_LEY_FALSADA`** si `|E_solo_tipo| > 0` y P1 o P2 en la vista
   fija 30 es `FALSADA` o `SIN_DATOS` (con las reglas de arriba).
3. **`T3_CAMBIA_CON_PERDIDA_UNIDAD`** si no se cumple (1) ni (2) y
   `paquetes_perdidos_L` no es vacío.
4. **`T3_ROBUSTO`** si `|E_solo_tipo| > 0`, no hay pérdida de unidad, P1 y P2 son
   `SOBREVIVE`, y se conservan exactamente los 408 `(pkg,u,v)` con todos sus
   campos primitivos idénticos y el mismo `|L|` por paquete.
5. **`T3_CAMBIA_LEYES_INTACTAS`** en el resto (hay cambios en cortes, `L`, `λ`,
   `cadena`, `lado`, `dc` o línea base, sin perder unidad ni falsar P1/P2).

**Regla de parada.** Se ejecuta **una sola** corrida oficial del corte, con una
sola definición de variante (la de arriba). No se ajustan umbrales, definiciones,
clasificación ni selección tras ver datos; no se añaden variantes ni sintaxis
nuevas al clasificador (p. ej. distinguir `export * as ns`, `import()` de tipo o
strings) después de medir: cualquier seguimiento requiere un prerregistro nuevo y
commiteado antes de medir. Si una validación falla, se detiene y se informa; no se
parchea el dato sellado. Si el resultado cambia números o falsa P1/P2, se documenta
tal cual y se detiene, sin editar `~/investigacion-relevo-t3` ni los artefactos
M1.1–M1.14, sin tocar tags (`corte-t3-v1`, `corte-m1-v1`) y sin abrir una segunda
variante. Si faltan los clones congelados, se detiene como bloqueo de insumos.

## Orden de salida y contrato de cierre

`hipotesis_m1_15.json` llevará, en orden fijo: metadatos (`experimento`,
`definicion`, `preregistro`, `repos` con commits congelados, `fuentes` con rutas
relativas `_rel`, `compuerta: Abs(2)`), `sha256_script`, `validaciones` (integridad,
autotests C01–C27, nodos/contención, reproducción exacta de antes, determinismo;
cada una con `fallos = 0`), `grafos` (tabla antes/después por paquete, repo y
agregado con `E`, `E_valor`, `E_tipo`, `E_solo_tipo`, `E_mixta`, auditoría de
ocurrencias), `scc` (por paquete con `|L|` antes/después, `scc_ge2`,
`paquetes_perdidos_L`), `cortes_antes`, `cortes_despues` (mismos campos que el
resumen sellado más `dc` y polaridades por estrato), `destino_408`
(`presentes_iguales`, `presentes_cambian`, `ausentes`, `nuevos` con filas),
`P1_despues`, `P2_despues`, `polaridad_antes_despues`, `vista_viva_secundaria`,
`veredicto_global` y `veredictos` (`P1`, `P2`, `global`). Cero rutas absolutas en
el JSON.

Al ejecutar el corte (después de este commit), el script será determinista: dos
ejecuciones con `PYTHONDONTWRITEBYTECODE=1 python3.14 -B` deben dar archivos
idénticos byte a byte (`cmp` RC 0). El cierre posterior actualizará los documentos
(`LEEME.md`, `REGISTRO_MATEMATICO.md`, `LEMA_PUENTE_FUENTE_SUMIDERO.md` y
`NOTA_MATEMATICA_M1.md` si procede), regenerará `MANIFIESTO.sha256`,
exigirá `python3.14 -B sellar.py --check` RC 0, árbol limpio y cero
`__pycache__` / `*.pyc`, y commiteará el cierre sin cambiar tags, sin push y sin
depósito Zenodo. Este commit presente solo fija `PREREGISTRO_M1_15.md` y actualiza
`MANIFIESTO.sha256`; no crea scripts de medida ni ejecuta la re-extracción.
