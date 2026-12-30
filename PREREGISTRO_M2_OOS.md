# Prerregistro M2 — validación fuera de muestra de P1 y P2 (9 paquetes retenidos de `estados65`)

**Fecha:** 29-Dic-2026. **Estado:** fijado **antes** de crear `hipotesis_m2_oos.py`
o `hipotesis_m2_oos.json` y antes de calcular ningún corte, `λ`, `cadena` ni
veredicto sobre la muestra que se define abajo. Pertenece a
`investigacion-relevo-marco`. No reabre M1.15 ni los artefactos M1.1–M1.15; no
mueve tags, no hace push y no deposita nada en Zenodo. Todos los insumos externos
se leen en solo lectura.

## Motivación y alcance

`REGISTRO_MATEMATICO.md` §6 deja como límite: **«Sin validación fuera de
muestra»**. Los contrastes que sostienen P1 (`λ = 2` en 80–90 % con cola pesada
`max(λ) > 20`) y P2 (tasa de cortes sin cadena en 4–7 %; `λ ≥ 4` es teorema, no
señal) comparten el corpus sellado (`T3`, `wheels_29`, `pypi_90`). M1.15 cerró
T3 solo-valor con P1 y P2 `FALSADA` en esa variante y regla de parada; este corte
**no** es una variante de M1.15 ni una re-medición de T3. Es una prueba nueva,
prerregistrada, con paquetes que no pertenecen a ninguno de los tres corpus
sellados, usando el mismo instrumento geométrico (`marco.py` + `geometria.py`,
`Abs(2)`).

Pregunta congelada: **¿sobreviven P1 y P2, definidas con los umbrales sellados
del corte M1, en los 9 paquetes retenidos de `estados65`?**

Ningún resultado de este corte se promueve a ley empírica nueva ni cambia el
estado de P1/P2 en `investigacion-relevo-t3` o en M1.15. Terminología sin
cambios: `2_ciclo` frente a `cadena_simetrica`; `(1,1)` no se equipara a
2-ciclos ni a tangentes; P3 y P5 son identidades; P1 y P2 siguen siendo las dos
únicas leyes empíricas del marco.

## Muestra congelada

Fuente única de solo lectura:

- `~/lanzamiento-corpus/investigacion-relevo-obs-fuera-muestra/datos/fuente_estados65_min.json.gz`
  (`sha256 c131333c05b942d6543042067ed289551a7b17a33117d0ee68c423889cc40ea8`).
- El archivo contiene 65 estados; los 11 estados `cohorte:*` son los únicos
  declarados independientes por `DISENO_H_RELEVO_OBS_OOS.md` §1. Los estados
  `peel:*`, `topk:*`, `wandb_*` y `sentry_*` son derivados/pasos correlacionados
  y quedan fuera.

Muestra primaria: los **9 estados `cohorte:*` cuyo `pkg` no está en el corpus
sellado**, fijados de antemano:

| id | pkg |
|---|---|
| `cohorte:urllib3` | `urllib3` |
| `cohorte:click` | `click` |
| `cohorte:flask` | `flask` |
| `cohorte:werkzeug` | `werkzeug` |
| `cohorte:requests` | `requests` |
| `cohorte:poetry` | `poetry` |
| `cohorte:pydantic` | `pydantic` |
| `cohorte:rich` | `rich` |
| `cohorte:textual` | `textual` |

Exclusiones fijadas: `cohorte:aiohttp` y `cohorte:httpx` se excluyen porque sus
paquetes ya están en `wheels_29`; los otros 54 estados se excluyen por ser
derivados de la misma base. La composición de los 9 se valida contra las claves
de paquete de `T3`, `wheels_29` y `pypi_90` (leídas con `marco.familias()`): si
algún `pkg` de la lista apareciera en el corpus sellado, o si faltara alguno de
los 9 estados, el script aborta con RC 1 sin escribir resultados.

## Grafo y medición congelados

Para cada uno de los 9 estados:

1. **Nodos del paquete:** se conservan los nodos `n` de `estado["nodos"]` con
   `n == pkg` o `n.startswith(pkg + ".")`. Se ordenan lexicográficamente. Los
   nodos de `tests`, `docs`, `examples`, `benchmarks`, `dummyserver` y demás
   vecinos quedan fuera de la muestra primaria.
2. **Aristas:** de `estado["clases"][clase]`, se toman pares `(a, b)` con `a != b`
   y ambos extremos en el conjunto de nodos del paquete.
   - **Primaria (`G_all`):** unión de las tres clases `import`, `deferred`, `type`
     (mismo criterio de unión que `marco.aristas_de`).
   - **Secundaria de sensibilidad (`G_valor`):** unión de `import` y `deferred`
     (excluye la clase `type`; análoga a la variante solo-valor de M1.15, pero
     medida en esta muestra nueva y sin cambiar el veredicto primario).
   Las aristas se ordenan lexicográficamente.
3. **Cortes:** `marco.cortes_de_paquete(nodos, aristas, Abs(2))` sobre cada
   grafo de paquete. No se re-seleccionan paquetes ni se descartan paquetes sin
   cortes: los 9 forman el censo fijo; un paquete con `|L| < 2` o sin aristas
   aporta 0 cortes y se reporta.
4. **Guarda del lema (fail-closed):** para cada corte `(u, v)` de cada uno de los
   dos grafos, sobre `Cond(L − e)` se exige exactamente una fuente y que sea el
   bloque `[v]`, y exactamente un sumidero y que sea el bloque `[u]`. Si falla un
   solo corte en cualquier grafo, se aborta con RC 1 sin escribir artefactos.
5. **P2 estructural:** se comprueba `todos_lam_ge4` (todo corte sin cadena con
   `λ ≥ 4`) en ambos grafos. Es una validación del teorema; si falla, se aborta
   con RC 1. El veredicto de P2 usa la banda de tasa 4–7 % (y reporta el mínimo
   observado), no vende `λ ≥ 4` como señal.

## Métricas y veredictos congelados

Se usan las definiciones literales de `hipotesis_m1_15.py` / `resumen_t3.json`:

- **P1**: `80–90 %` de `λ = 2` = `Fraction(4,5) ≤ lam2/n ≤ Fraction(9,10)` **y**
  cola pesada `max(lam) > 20`. `SOBREVIVE` si ambos; `FALSADA` en otro caso;
  `SIN_DATOS` si `n = 0`.
- **P2**: `4–7 %` sin cadena = `Fraction(4,100) ≤ no_cadena/n ≤ Fraction(7,100)`
  **y** todos los cortes sin cadena con `λ ≥ 4`. `SOBREVIVE` si ambos;
  `FALSADA` en otro caso; `SIN_DATOS` si `n = 0`.
- Se emiten, para el agregado de los 9 y por paquete: `N` nodos del paquete,
  `E_all`, `E_valor`, `|L|`, `cortes`, histograma exacto de `lam`, `lam2`,
  `lam2_share` exacta y `lam2_pct` truncado (`d2`), `lam_max`, `lam_max_paquetes`,
  `no_cadena`, `no_cadena_share` exacta y `no_cadena_pct` (`d2`),
  `lam_min_sin_cadena`, histograma de `lam` de los cortes sin cadena y paquetes
  con cortes sin cadena.
- **Primario:** agregado de los 9 sobre `G_all`. **Secundario de sensibilidad:**
  agregado de los 9 sobre `G_valor`, con los mismos campos y veredictos; se
  reporta sin sustituir ni reinterpretar el primario.
- **Global primario** (cadena fija):
  - `SIN_DATOS` si `cortes = 0`;
  - `AMBAS_SOBREVIVEN` si P1 y P2 son `SOBREVIVE`;
  - `SOLO_P1_SOBREVIVE` si sólo P1 sobrevive;
  - `SOLO_P2_SOBREVIVE` si sólo P2 sobrevive;
  - `NINGUNA_SOBREVIVE` si ambas son `FALSADA`.

## Validaciones obligatorias antes de escribir

Cualquier fallo aborta con RC 1 y no escribe `hipotesis_m2_oos.json` (ni deja
artefactos parciales):

1. **Integridad:** `sha256` de la fuente `fuente_estados65_min.json.gz` igual al
   fijado; `sha256` de `marco.py` =
   `053188c5a1de3883cc855a1dbd6bae2af0fb76c3bcaa617c77bd0b537b45e6d1`,
   `geometria.py` =
   `b905415e3e719e4d11cf61a315c6969a153035a4730a6007638e8cc5b69636ef`,
   `exacto.py` =
   `68a38bff923f7b81932f58d27010284389db79a2aa04e33b41dfcd4ea0f00f8d`;
   `sha256(PREREGISTRO_M2_OOS.md)` y `sha256(hipotesis_m2_oos.py)` se registran
   en el JSON.
2. **Muestra:** 65 estados en la fuente; 11 `cohorte:*`; los 9 esperados presentes
   y con `pkg` coincidente; ningún `pkg` de los 9 en las claves de paquete de
   `T3`, `wheels_29` ni `pypi_90`.
3. **Grafo bien formado:** sin auto-aristas; todo extremo de arista está en los
   nodos del paquete; las aristas primarias contienen a las de valor
   (`E_valor ⊆ E_all`); los nodos y aristas son listas ordenadas sin duplicados.
4. **Guarda del lema:** 0 fallos en todos los cortes de `G_all` y de `G_valor`.
5. **P2 estructural:** `todos_lam_ge4 = true` en `G_all` y `G_valor`.
6. **Determinismo y custodia:** cero `float` en el JSON, cero rutas absolutas
   locales (sólo `_rel`), cero reloj dentro del artefacto; dos ejecuciones
   consecutivas con `PYTHONDONTWRITEBYTECODE=1 python3.14 -B` producen el mismo
   JSON byte a byte (`cmp` RC 0); ningún archivo fuera de este directorio se
   escribe; `~/investigacion-relevo-t3`, `~/platino-labs`, `~/custodia-toolkit`,
   `~/lanzamiento-corpus` y demás perímetros quedan intactos y sin `__pycache__`
   ni `*.pyc` nuevos.

## Regla de veredicto y parada

Se ejecuta **una sola** corrida oficial. No se ajustan umbrales, definiciones,
lista de paquetes, filtro de nodos, clases de aristas, compuerta (`Abs(2)`) ni
métricas tras ver los datos. No se abre una segunda variante; `G_valor` es el
único secundario ya fijado arriba y no altera el veredicto primario. Sea cual sea
el resultado (incluida la falsación de una o ambas leyes, o `SIN_DATOS`), se
documenta tal cual en `LEEME.md`, `REGISTRO_MATEMATICO.md`, `NOTA_MATEMATICA_M1.md`
y `LEMA_PUENTE_FUENTE_SUMIDERO.md`, sin tocar artefactos M1.1–M1.15 ni tags.

## Salida

`hipotesis_m2_oos.json` llevará, en orden fijo: metadatos (`experimento`,
`definicion`, `preregistro` con ruta relativa y `sha256`, `fuente` con ruta
relativa y `sha256`, `muestra` con los 9 ids y paquetes), `sha256_script`,
`validaciones` (`integridad`, `muestra`, `grafo`, `guarda_lema`,
`p2_estructural`, `determinismo`; todas con `fallos = 0`), `grafos` por paquete y
agregado para `G_all` y `G_valor`, `cortes_por_paquete` para ambos grafos,
`P1_primario`, `P2_primario`, `veredicto_primario`, `secundario_sensibilidad`
(P1/P2/veredicto sobre `G_valor`) y `conteos_globales`. Cero rutas absolutas y
cero `float`.
