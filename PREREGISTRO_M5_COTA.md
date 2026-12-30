# Prerregistro M5 — cota de ancho por exceso de bifurcación (`w ≤ μ + 1`) y caracterización de la igualdad

**Fecha:** 29-Dic-2026. **Estado:** fijado **antes** de crear
`hipotesis_m5_cota.py`, `hipotesis_m5_cota.json` o `NOTA_M5_COTA.md`, y antes de
calcular ninguna métrica nueva sobre el corpus o de buscar contraejemplos.
Pertenece a `investigacion-relevo-marco`. No reabre M1.15, M2 OOS, M3 theta ni
M4 ancho, no mueve tags, no modifica artefactos sellados y no toca perímetros
externos; todos los insumos se leen en solo lectura.

## Motivación y alcance

M4 ancho mostró que en los 149 paquetes / 6,775 cortes sellados la anchura
`w(P)` del poset de alcanzabilidad de la condensación satisface `w(P) = 2` en
los 355 cortes no-cadena estrechos y que `w = 2 ⇔ μ = 1` en ese corpus (96/96),
pero también exhibió testigos sintéticos con `w = 2` y `μ ≥ 2`, de modo que esa
coincidencia es descriptiva y no una ley empírica. M5 no es una variante
empírica de M3/M4: es una **línea teórica** sobre la relación entre dos
invariantes ya congelados, el ancho `w(P)` de M4 y el exceso de bifurcación `μ`
de M3.

La conjetura nueva es la cota
\[
w(P)\;\le\;\mu(H)+1
\]
para todo DAG finito simple con fuente y sumidero únicos, con `H` su reducción
transitiva. M5 pide: (1) demostrar o refutar la cota universal; (2) caracterizar
estructuralmente cuándo la igualdad `w(P) = μ(H)+1` se alcanza; y (3) verificar
la cota y la caracterización como identidades exactas en los 6,775 cortes
sellados y en una enumeración exhaustiva de DAGs pequeños, **no** como leyes
empíricas nuevas. No se declara ley empírica nueva ni se reabre M1.15, M2 OOS,
M3 theta o M4 ancho.

## Definiciones congeladas

1. **DAG simple:** `H = (V, E)` finito, sin bucles, sin arcos paralelos, sin
   ciclos dirigidos, con `λ = |V| ≥ 1`.
2. **Fuente y sumidero únicos:** exactamente un vértice `s` con grado de
   entrada `0` y exactamente un vértice `t` con grado de salida `0`. En un DAG
   finito esto equivale a que todo vértice sea alcanzable desde `s` y alcance a
   `t`; se verifica explícitamente en los controles.
3. **Reducción transitiva `H`:** para un DAG `D`, su diagrama de Hasse: el arco
   `A → B` de `D` está en `H` si no existe `C ∉ {A, B}` con `A` alcanza `C` y
   `C` alcanza `B` en `D`. La reducción transitiva conserva la alcanzabilidad y,
   si `D` tiene fuente y sumidero únicos, `H` también.
4. **Poset de alcanzabilidad `P(H)`:** para `A, B ∈ V(H)`, `A ≤ B` si `A = B`
   o existe camino dirigido de `A` a `B` en `H`.
5. **Ancho `w(P)`:** máximo cardinal de una anticadena de `P`, calculado de
   forma exacta por el teorema de Dilworth o por fuerza bruta en los controles
   pequeños; no se introduce un algoritmo nuevo distinto del ya congelado en
   M4.
6. **Exceso de bifurcación `μ(H)`:**
   `μ(H) = |E(H)| − (λ − 1) = |E(H)| − λ + 1`. Por la Proposición 4 de M3 es
   un entero no negativo y coincide con
   `Σ_v max(outdeg_H(v) − 1, 0) = Σ_v max(indeg_H(v) − 1, 0)`.
7. **Holgura de la cota:** `δ(H) = μ(H) + 1 − w(P(H))`. La conjetura C5 afirma
   `δ(H) ≥ 0`; la igualdad es `δ(H) = 0`.
8. **Clase `E_M5` (candidata de igualdad):** la menor clase de posets finitos
   con mínimo y máximo únicos, cerrada por:
   - **Base:** todo poset que es una cadena (incluido un solo vértice).
   - **Serie con cadena:** si `P ∈ E_M5` y `C` es una cadena no vacía, entonces
     `P ⊕ C` y `C ⊕ P` (suma ordinal: todo elemento de una parte es menor que
     todo elemento de la otra) pertenecen a `E_M5`.
   - **Paralelo con extremos compartidos:** si `k ≥ 2` y
     `P₁, …, P_k ∈ E_M5` son posets con al menos `3` elementos cada uno, se
     identifican todos sus mínimos en un mínimo común `s` y todos sus máximos
     en un máximo común `t`, sin añadir comparaciones cruzadas entre los
     elementos interiores de componentes distintos; el poset resultante
     pertenece a `E_M5`.
   Se admite cualquier representación recursiva; la pertenencia se decide
   exactamente por descomposición en serie/paralelo (sin heurísticas ni
   aproximaciones) y se contrasta con la igualdad `δ = 0`.

Terminología: se conserva `2_ciclo` frente a `cadena_simetrica`; `(1,1)` no se
equipara a 2-ciclos ni a tangentes; P3 y P5 son identidades; P1 y P2 siguen
siendo las dos únicas leyes empíricas del corte M1 sellado, sin cambios.
`ancho`, `exceso` y `cota` describen sólo invariantes del poset de
alcanzabilidad y de la reducción transitiva de la condensación; no renombran
`2_ciclo`, `cadena_simetrica` ni `theta`.

## Afirmaciones congeladas y reglas de veredicto

1. **C5 (cota universal, teorema a demostrar o refutar).** Para todo DAG finito
   simple `H` con fuente y sumidero únicos,
   \[
   w(P(H)) \le \mu(H) + 1,
   \]
   es decir, `δ(H) ≥ 0`.

   Veredicto de la nota: `DEMOSTRADA` si se da una demostración completa para
   todo DAG bajo estas hipótesis; `REFUTADA` si se exhibe un DAG simple con
   fuente y sumidero únicos y `δ(H) < 0`. El JSON reporta además:
   - `C5_CORPUS`: `IDENTIDAD_VERIFICADA` si en los 6,775 cortes sellados hay
     `0` violaciones de `w ≤ μ + 1`; en caso contrario `REFUTADA` con el primer
     testigo determinista.
   - `C5_DAGS_N5`: `SIN_CONTRAEJEMPLO` si en la enumeración exhaustiva de todos
     los DAGs simples etiquetados con `1 ≤ n ≤ 5` vértices no aparece ninguna
     violación; en caso contrario `REFUTADA` con el primer testigo.
   La ausencia de contraejemplo en `n ≤ 5` o en el corpus no sustituye a la
   demostración ni se promueve a ley empírica.

2. **C5-E (caracterización candidata de igualdad).** Para todo DAG finito
   simple `H` con fuente y sumidero únicos y `H = H` (ya reducido
   transitivamente), se cumple
   \[
   w(P(H)) = \mu(H) + 1 \quad\Longleftrightarrow\quad P(H) \in E_{M5}.
   \]
   - Veredicto de la nota: `DEMOSTRADA` si se demuestra la equivalencia para
     todo DAG bajo estas hipótesis; `REFUTADA` si se exhibe un testigo de
     cualquiera de las dos direcciones.
   - El JSON reporta `C5_E_CORPUS` y `C5_E_DAGS_N5` con etiquetas
     `CONFIRMADA` si coinciden en todos los casos evaluados,
     `REFUTADA` si hay al menos una discrepancia (con el primer testigo
     determinista), y los recuentos `igualdades`, `en_E_M5`, `aciertos`,
     `falsos_positivos`, `falsos_negativos`.
   La caracterización `E_M5` no se modifica tras ver los datos; si resulta
   refutada se documenta el contraejemplo tal cual y no se abre una variante ad
   hoc.

3. **Sin hipótesis empíricas nuevas.** M5 no define fracciones, dominancias,
   umbrales `1/2` ni pruebas de significación. Los recuentos por familia,
   paquete, `λ`, `μ`, `w` y holgura `δ` son descriptivos y no alteran los
   veredictos de C5 ni C5-E.

## Corpus congelado

- Fuente: las tres familias selladas de `marco.familias()` en solo lectura:
  `T3` (30 paquetes, 408 cortes), `wheels_29` (29 paquetes, 5,780 cortes) y
  `pypi_90` (90 paquetes, 587 cortes). Total: **149 paquetes y 6,775 cortes**.
- Se conserva la unidad de paquete y el censo completo: no se excluyen paquetes
  inactivos, no se re-selecciona nada y no se usa ninguna variante de extracción
  (ni M1.15, ni M2 OOS, ni grafos nuevos).
- Cada corte se reconstruye con `marco.cortes_de_paquete(nodos, aristas,
  Abs(2))` y `marco.desglose(..., Abs(2))` exactamente como en los sellados.
- `D` se construye con las SCC de `L − e` y los arcos de la condensación que
  produce `geometria.condensacion`; `H` es la reducción transitiva de `D` con la
  definición congelada de M3.

## Salida congelada

`hipotesis_m5_cota.json` llevará, en orden fijo y con rutas relativas:

- `experimento`, `definicion`, `preregistro` (`ruta`, `sha256`), `fuentes`
  (rutas relativas y `sha256` de los insumos sellados), `compuerta` (`|C|>=2`),
  `sha256_script`.
- `validaciones`: integridad, reproducción exacta de los 6,775 cortes sellados,
  coherencia con M3 (`lam`, `mu`, `theta`, `hasse_edges` en los 355 no-cadena)
  y con M4 (`ancho` en los 355 no-cadena y agregados), guarda del Lema 1,
  identidad C5 en el corpus, identidad C5-E en el corpus, enumeración exhaustiva
  de DAGs `n ≤ 5`, autotests sintéticos y determinismo; todas con `fallos = 0`
  salvo que la propia validación científica sea una refutación, que se reporta
  en sus campos de veredicto sin abortar la escritura. Cualquier fallo de
  integridad, reproducción, coherencia, guarda, autotest o determinismo sí
  aborta con RC 1 y no escribe el JSON.
- `resumen_corpus` y `resumen_familia` para `T3`, `wheels_29`, `pypi_90`:
  `paquetes`, `cortes`, `cadenas`, `no_cadenas`, `theta`, `igualdades`,
  `holgura_min`, `holgura_max`, `w_max`, `mu_max`, `violaciones_cota`,
  `discrepancias_E_M5`, `histograma_holgura` y `histograma_w_no_cadena`.
- `resumen_paquetes`: una entrada por paquete con `familia`, `paquete`,
  `cortes`, `cadenas`, `no_cadenas`, `theta`, `igualdades`, `holgura_min`,
  `holgura_max`, `w_max`, `mu_max`, `violaciones_cota`,
  `discrepancias_E_M5`.
- `cortes_no_cadena`: lista ordenada por `(familia, paquete, u, v)` con
  `familia`, `paquete`, `u`, `v`, `lam`, `mu`, `theta`, `ancho`, `holgura`,
  `en_E_M5`.
- `C5_CORPUS`, `C5_E_CORPUS`, `C5_DAGS_N5`, `C5_E_DAGS_N5`, `veredictos`,
  `conteos_globales`.

## Validaciones obligatorias antes de escribir

Cualquier fallo de custodia, integridad o reproducción aborta con RC 1 y no
escribe `hipotesis_m5_cota.json`:

1. **Integridad.** `sha256` de `marco.py` =
   `053188c5a1de3883cc855a1dbd6bae2af0fb76c3bcaa617c77bd0b537b45e6d1`,
   `geometria.py` =
   `b905415e3e719e4d11cf61a315c6969a153035a4730a6007638e8cc5b69636ef`,
   `exacto.py` = `68a38bff923f7b81932f58d27010284389db79a2aa04e33b41dfcd4ea0f00f8d`;
   `hipotesis_m3_theta.py` =
   `d6841ca39c6976d83d5b3e9631cf3a1eee8d5fade9c525b4e82b7b63ffb35eab`,
   `hipotesis_m3_theta.json` =
   `88cf7bab2bcf0f9a8a6c0cc02f97e7124648eaae7de4b4c95f79f572fa1cc47f`;
   `hipotesis_m4_ancho.py` =
   `327ec909f852fb90566440f6b47832255a1d3cb2c89dd292a8c068fe3a1f8481`,
   `hipotesis_m4_ancho.json` =
   `6f258a58689695967c0cf4f599c2f201fb1e8bd4feed242f01ca1e39f74a63da`;
   los `sha256` de los datos sellados, del prerregistro y del script se
   registran y no se altera ningún insumo.
2. **Reproducción sellada.** 149 paquetes; 6,775 cortes con reparto
   408 / 5,780 / 587; mismas claves `(u, v)` por paquete y mismos campos
   primitivos disponibles en cada fila sellada (`lam`, `cadena`, `dc`, `lado`,
   `M`, `F`, `R`, `FR`, `terminal`, `C2`/`C2_size`), con 0 discrepancias.
   Los totales por familia y por paquete coinciden con los sellados.
3. **Coherencia con M3 y M4.** En los 355 cortes no-cadena, `lam`, `mu`,
   `theta`, `hasse_edges` y `ancho` coinciden exactamente con
   `hipotesis_m3_theta.json` y `hipotesis_m4_ancho.json`; en el agregado y por
   familia coinciden `cortes`, `no_cadenas`, `theta` y `ancho2`. 0 discrepancias.
4. **Guarda del Lema 1.** En los 6,775 cortes, `D` tiene exactamente un bloque
   de grado de entrada 0 y es `[v]`, y exactamente uno de grado de salida 0 y
   es `[u]`; 0 fallos.
5. **Identidad C5 en el corpus.** En los 6,775 cortes se verifica exactamente
   `δ(H) = μ(H) + 1 − w(P(H)) ≥ 0`; 0 violaciones. Se verifica además la
   consistencia de `μ` como exceso de salida y de entrada; 0 fallos.
6. **Identidad C5-E en el corpus.** En los 6,775 cortes se contrasta
   exactamente `w = μ + 1` con la pertenencia `P ∈ E_M5` decidida por
   descomposición exacta; se reportan aciertos y discrepancias con el primer
   testigo determinista si las hay.
7. **Enumeración exhaustiva `n ≤ 5`.** Se enumeran todos los DAGs simples
   etiquetados con `1 ≤ n ≤ 5` vértices (asignación de cada par no ordenado a
   `ninguna arista`, `i→j` o `j→i`, filtrada por aciclicidad), se seleccionan
   los que tienen fuente y sumidero únicos, se toma su reducción transitiva
   `H`, se calcula `w` por fuerza bruta exacta y `μ(H)`, y se contrastan C5 y
   C5-E con el mismo orden determinista. Se reportan totales, violaciones de
   C5, discrepancias de C5-E y primer testigo si existe.
8. **Autotests sintéticos.** DAGs de control antes de medir el corpus, con `w`
   verificado además por fuerza bruta sobre todos los subconjuntos para
   `n ≤ 7`: cadena de 1 vértice (`w=1`, `μ=0`, igualdad); cadena de 5 vértices
   (`w=1`, `μ=0`, igualdad); cadena con arco transitivo (reducción a cadena,
   `w=1`, `μ=0`, igualdad); diamante (`n=4`, `w=2`, `μ=1`, igualdad); theta de
   5 bloques (`n=5`, `w=2`, `μ=1`, igualdad, en `E_M5`); abanico de 3 ramas
   (`n=5`, `w=3`, `μ=2`, igualdad, en `E_M5`); diamante con tallo serie-cadena
   (`n=5`, `w=2`, `μ=1`, igualdad, en `E_M5`); dos diamantes en serie
   (`n=7`, `w=2`, `μ=2`, holgura `1`, fuera de `E_M5`); poset `N` extendido con
   fuente y sumidero (`n=6`, `w=2`, `μ=2`, holgura `1`, fuera de `E_M5`); unión
   paralela con extremos compartidos de un diamante con tallo y una cadena
   (`n=6`, `w=3`, `μ=2`, igualdad, en `E_M5`). 10/10, 0 fallos.
9. **Determinismo y custodia.** Cero `float`, cero rutas absolutas locales,
   cero reloj dentro del artefacto; dos ejecuciones consecutivas con
   `PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.14 -B` producen el mismo
   JSON byte a byte (`cmp` RC 0); sólo se escribe `hipotesis_m5_cota.json` en
   este directorio; ningún perímetro externo se modifica.

## Regla de veredicto y parada

Se ejecuta **una sola** corrida oficial. No se ajustan definiciones, corpus,
algoritmo de ancho, reducción transitiva, clase `E_M5`, enumeración `n ≤ 5`,
umbrales ni afirmaciones después de ver los datos. No se abre una segunda
variante ni se añaden hipótesis ad hoc. Sea cual sea el resultado (incluida la
refutación de C5 o de C5-E, si ocurriera), se documenta tal cual en
`NOTA_M5_COTA.md`, `LEEME.md`, `REGISTRO_MATEMATICO.md` y
`NOTA_MATEMATICA_M1.md` §6, sin tocar los artefactos M1.1–M1.15, M2 OOS, M3 ni
M4, sin mover el tag `corte-m1-v1` y sin modificar ningún dato sellado.
