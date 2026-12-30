#!/usr/bin/env python3.14 -B
# -*- coding: utf-8 -*-
"""M1.15: re-extraccion de T3 sin aristas solo-tipo (variante solo-valor).

Ejecuta el contrato congelado en `PREREGISTRO_M1_15.md`. Lee en solo lectura
los 6 clones congelados en `~/.cache/fase-ast/clones` y los datos sellados de
`~/investigacion-relevo-t3`, clasifica cada ocurrencia del `PATRON_IMPORT`
sellado como `tipo` o `valor` y escribe `grafos_t3_valor.json`.

Sin red, sin float, sin reloj, sin rutas absolutas en el artefacto.
Si falta un clon, su HEAD no coincide o el arbol esta sucio: RC 2 sin escribir.
Si falla cualquier otra validacion: RC 1 sin escribir.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
T3 = RAIZ / "investigacion-relevo-t3"
CLONES = Path.home() / ".cache" / "fase-ast" / "clones"
PREREG = AQUI / "PREREGISTRO_M1_15.md"
SALIDA = AQUI / "grafos_t3_valor.json"

HASH_PREREG = "c5ac20bde7efd8129c1a0ae50209ac6893fa7578bf7bfaf0ac26cc32f97bdb89"
HASHES_T3 = {
    "datos/grafos_t3.json":
        "13336a386d0214a8fa5d4a2c6c69ddd8cf512098da1ad74d70e635d47a074dce",
    "cortes_t3.json":
        "4906a42f4b12df3d726756448f147dd5dc850c2a6856601c2f6c1d477585bd89",
    "datos/seleccion_t3.json":
        "cad1816ea73891319064ef11ffccd761c725b0540424ebb26b96c5e45e8b9342",
    "resumen_t3.json":
        "8339ecad918a0506c42def60285688ff73cf49c918e3d48631b341043ef38dcd",
    "extraer_ts.py":
        "0efb5a50475806ffe4d9a5180e768b0d9960f85cff5b681276fe2f69b372a591",
}
REPOS = {
    "astro": "d5af08b89ffd1dd0bafe6eb08be8cb7d821a021b",
    "hono": "717dc17cb80bff270ddc557614fe3c3e1b916a1f",
    "nest": "50e2c19281fdcd2667d2667dfc4b907b376b851b",
    "query": "e7916a9e2eb695531fe3aa7bc9983e3bc734889a",
    "trpc": "07180f3a07094649340d864db9f5cb4a22dfbe7b",
    "vue": "f03b8ef784ff258dd84f5107d91534d437bbf378",
}
UNIDADES_REPO = {"astro": 9, "hono": 2, "nest": 6, "query": 3,
                 "trpc": 3, "vue": 7}
NODOS_REPO = {"astro": 1508, "hono": 356, "nest": 1664, "query": 179,
              "trpc": 424, "vue": 355}
ARISTAS_REPO = {"astro": 3019, "hono": 941, "nest": 3513, "query": 458,
                "trpc": 944, "vue": 1164}
N_NODOS = 4486
N_ARISTAS = 10039

IDENT = r"[A-Za-z_$][A-Za-z0-9_$]*"
RE_IMPORT_TYPE_FROM = re.compile(r"^import\s+type\s+from\s*$")
RE_IMPORT_TYPE = re.compile(r"^import\s+type\s+")
RE_EXPORT_TYPE = re.compile(r"^export\s+type\s+")
RE_FROM_FINAL = re.compile(r"\bfrom\s*$")
RE_CLAUSE_IMPORT = re.compile(r"^import\s+(.*?)\s+from\s*$", re.S)
RE_LISTA = re.compile(
    rf"^type\s+({IDENT})(?:\s+as\s+({IDENT}))?$")
RE_TYPE_AS = re.compile(rf"^type\s+as\s+{IDENT}$")
RE_IMPORT_TYPE_IGUAL = re.compile(
    rf"^\s*import\s+type\s+{IDENT}\s*=\s*$")
RE_EXPORT_IGUAL = re.compile(r"^\s*export\s*=\s*$")


def sha256_bytes(datos):
    return hashlib.sha256(datos).hexdigest()


def sha256_archivo(p):
    return sha256_bytes(Path(p).read_bytes())


def _rel(p):
    return Path(p).resolve().relative_to(RAIZ).as_posix()


def _quitar_comentarios(texto):
    """Elimina /* ... */ y // ...; None si queda un /* sin cerrar."""
    out = []
    i, n = 0, len(texto)
    while i < n:
        if texto.startswith("/*", i):
            j = texto.find("*/", i + 2)
            if j < 0:
                return None
            i = j + 2
            continue
        if texto.startswith("//", i):
            j = texto.find("\n", i + 2)
            if j < 0:
                return out and "".join(out) or ""
            i = j
            continue
        out.append(texto[i])
        i += 1
    return "".join(out)


def _clasificar_lista(interior):
    limpio = _quitar_comentarios(interior)
    if limpio is None:
        return "valor", "R03"
    partes = [x.strip() for x in limpio.split(",")]
    no_vacios = [x for x in partes if x]
    if not no_vacios:
        if any(RE_TYPE_AS.match(x) for x in no_vacios):
            return "valor", "R10"
        return "valor", "R03"
    todos_tipo = all(RE_LISTA.match(x) for x in no_vacios)
    if todos_tipo:
        return "tipo", "R03"
    if any(RE_TYPE_AS.match(x) for x in no_vacios):
        return "valor", "R10"
    return "valor", "R03"


def clasificar(texto, m):
    """Devuelve (clase, regla) para un match de PATRON_IMPORT sellado."""
    if m.group("d") is not None:
        return "valor", "R07"
    if m.group("c") is not None:
        inicio = max(texto.rfind("\n", 0, m.start()) + 1,
                     texto.rfind(";", 0, m.start()) + 1)
        pref = texto[inicio:m.start()]
        if RE_IMPORT_TYPE_IGUAL.match(pref):
            return "tipo", "R04"
        if RE_EXPORT_IGUAL.match(pref):
            return "valor", "R06"
        return "valor", "R05"
    if m.group("b") is not None:
        q = m.start("b") - 1
        pre = texto[m.start():q]
        if RE_EXPORT_TYPE.match(pre):
            return "tipo", "R02"
        abre = pre.find("{")
        if abre >= 0:
            cierra = pre.rfind("}")
            if cierra > abre:
                return _clasificar_lista(pre[abre + 1:cierra])
        return "valor", "R08"
    if m.group("a") is not None:
        q = m.start("a") - 1
        pre = texto[m.start():q]
        if RE_IMPORT_TYPE_FROM.match(pre):
            return "valor", "R09"
        if RE_IMPORT_TYPE.match(pre):
            if not RE_FROM_FINAL.search(pre):
                return "valor", "R08"
            return "tipo", "R01"
        if not RE_CLAUSE_IMPORT.match(pre):
            return "valor", "R08"
        clausula = RE_CLAUSE_IMPORT.match(pre).group(1)
        if clausula.startswith("{") and clausula.endswith("}"):
            return _clasificar_lista(clausula[1:-1])
        return "valor", "R08"
    return "valor", "R08"


# ------------------------------------------------------------ autotests C01-C27
CASOS_AUTOTEST = [
    ("C01", "import type X from './x'", "tipo"),
    ("C02", "import type { A } from './x'", "tipo"),
    ("C03", "import type * as ns from './x'", "tipo"),
    ("C04", "import type X = require('./x')", "tipo"),
    ("C05", "export type { A } from './x'", "tipo"),
    ("C06", "export type * from './x'", "tipo"),
    ("C07", "import { type A } from './x'", "tipo"),
    ("C08", "import { type A, type B as C } from './x'", "tipo"),
    ("C09", "export { type A } from './x'", "tipo"),
    ("C10", "import { type A, B } from './x'", "valor"),
    ("C11", "import { type A, /* c */ B } from './x'", "valor"),
    ("C12", "import { /* c */ type A /* d */, type B } from './x'", "tipo"),
    ("C13", "import { type as t } from './x'", "valor"),
    ("C14", "import { } from './x'", "valor"),
    ("C15", "import X from './x'", "valor"),
    ("C16", "import './x'", "valor"),
    ("C17", "import * as ns from './x'", "valor"),
    ("C18", "import X = require('./x')", "valor"),
    ("C19", "require('./x')", "valor"),
    ("C20", "import('./x')", "valor"),
    ("C21", "typeof import('./x')", "valor"),
    ("C22", "export * from './x'", "valor"),
    ("C23", "export { type A, B } from './x'", "valor"),
    ("C24", "import type from './x'", "valor"),
    ("C25", "export type * as ns from './x'", "sin_match"),
]


def _importar_extraer_ts():
    if str(T3) not in sys.path:
        sys.path.insert(0, str(T3))
    import extraer_ts as ex
    return ex


def _clasificar_texto(texto):
    ex = _importar_extraer_ts()
    matches = list(ex.PATRON_IMPORT.finditer(texto))
    if not matches:
        return "sin_match"
    return clasificar(texto, matches[0])[0]


def _aristas_sinteticas(ocurrencias):
    valor, tipo = set(), set()
    for clase in ocurrencias:
        if clase == "tipo":
            tipo.add(("a", "b"))
        else:
            valor.add(("a", "b"))
    t3 = {("a", "b")}
    solo_tipo = t3 - valor
    mixta = valor & tipo
    return valor, tipo, solo_tipo, mixta


def autotest_clasificador():
    ex = _importar_extraer_ts()
    fallos = []
    casos = 0
    for cid, texto, esperado in CASOS_AUTOTEST:
        obtenido = _clasificar_texto(texto)
        casos += 1
        if obtenido != esperado:
            fallos.append(f"{cid}: esperado {esperado}, obtenido {obtenido}")
    # C26 y C27: dos ocurrencias que resuelven a la misma arista.
    for cid, textos, esp in (
            ("C26", ["import type A from './x'", "import B from './x'"],
             (True, True, False, True)),
            ("C27", ["import type A from './x'", "import type B from './x'"],
             (False, True, True, False))):
        clases = []
        for t in textos:
            ms = list(ex.PATRON_IMPORT.finditer(t))
            if len(ms) != 1:
                fallos.append(f"{cid}: matches={len(ms)} en {t!r}")
                clases.append("valor")
            else:
                clases.append(clasificar(t, ms[0])[0])
        valor, tipo, solo, mixta = _aristas_sinteticas(clases)
        obtenido = (bool(valor), bool(tipo), bool(solo), bool(mixta))
        casos += 1
        if obtenido != esp:
            fallos.append(f"{cid}: esperado {esp}, obtenido {obtenido}")
    return {"casos": casos, "fallos": len(fallos),
            "detalle_fallos": fallos}


# ------------------------------------------------------------ insumos
def _git(repo, *args):
    env = dict(os.environ)
    env["GIT_OPTIONAL_LOCKS"] = "0"
    return subprocess.run(
        ["git", "--no-optional-locks", "-C", str(repo), *args],
        capture_output=True, text=True, env=env)


def revisar_clones():
    """Devuelve (rc, fallos, info). rc=2 si falta clon/HEAD/sucio."""
    fallos = []
    info = {}
    for nombre in sorted(REPOS):
        repo = CLONES / nombre
        if not repo.is_dir():
            fallos.append(f"falta clon {nombre}")
            continue
        r = _git(repo, "rev-parse", "HEAD")
        if r.returncode != 0:
            fallos.append(f"{nombre}: git rev-parse fallo")
            continue
        head = r.stdout.strip()
        if head != REPOS[nombre]:
            fallos.append(f"{nombre}: HEAD {head} != {REPOS[nombre]}")
            continue
        s = _git(repo, "status", "--porcelain")
        if s.returncode != 0:
            fallos.append(f"{nombre}: git status fallo")
            continue
        lineas = [ln for ln in s.stdout.splitlines() if ln]
        if lineas:
            fallos.append(f"{nombre}: {len(lineas)} ficheros sucios")
            continue
        info[nombre] = {"commit": head, "sucios": 0,
                        "clon": f".cache/fase-ast/clones/{nombre}"}
    return (2 if fallos else 0), fallos, info


def revisar_hashes():
    fallos = []
    hashes = {}
    for rel, esperado in sorted(HASHES_T3.items()):
        p = T3 / rel
        if not p.is_file():
            fallos.append(f"falta {rel}")
            continue
        real = sha256_archivo(p)
        hashes[rel] = real
        if real != esperado:
            fallos.append(f"sha256({rel}) {real} != {esperado}")
    hp = sha256_archivo(PREREG)
    hashes["PREREGISTRO_M1_15.md"] = hp
    if hp != HASH_PREREG:
        fallos.append(f"sha256(PREREGISTRO_M1_15.md) {hp} != {HASH_PREREG}")
    return fallos, hashes


def extraer():
    """Extrae las 30 unidades y devuelve (paquetes, auditoria, fallos, rc)."""
    rc, fallos_clon, info_clones = revisar_clones()
    if rc:
        return None, None, fallos_clon, rc, info_clones, None
    fallos_hash, hashes = revisar_hashes()
    if fallos_hash:
        return None, None, fallos_hash, 1, info_clones, hashes
    at = autotest_clasificador()
    if at["fallos"]:
        return None, None, [f"autotest: {x}" for x in at["detalle_fallos"]], 1, \
            info_clones, hashes

    sys.path.insert(0, str(T3))
    import extraer_ts as ex  # noqa: E402

    grafos_t3 = json.loads((T3 / "datos" / "grafos_t3.json").read_text(
        encoding="utf-8"))
    sel = json.loads((T3 / "datos" / "seleccion_t3.json").read_text(
        encoding="utf-8"))
    claves_sel = sorted(u["pkg"] for u in sel["paquetes"])
    claves_t3 = sorted(grafos_t3["paquetes"])
    fallos = []
    if claves_sel != claves_t3:
        fallos.append("claves de seleccion_t3 != grafos_t3")
    if len(claves_t3) != 30:
        fallos.append(f"paquetes={len(claves_t3)} != 30")

    subraices_por_repo = {}
    for nombre in sorted(REPOS):
        repo = CLONES / nombre
        subraices_por_repo[nombre] = ex.descubrir_paquetes(repo)

    paquetes_out = {}
    auditoria = {}
    agregado_counts = Counter()
    agregado_clase = Counter()
    agregado_total = 0
    for pkg in claves_t3:
        repo_nombre, raiz_rel = pkg.split(":", 1)
        if repo_nombre not in REPOS:
            fallos.append(f"{pkg}: repo desconocido")
            continue
        repo = CLONES / repo_nombre
        raiz = repo if raiz_rel == "." else repo / raiz_rel
        subraices = subraices_por_repo[repo_nombre]
        nodos = ex.universo(raiz, subraices)
        sellado = grafos_t3["paquetes"][pkg]
        nodos_sellados = list(sellado["nodos"])
        if sorted(nodos) != nodos_sellados:
            fallos.append(f"{pkg}: nodos extraidos != sellados")
        conjunto = set(nodos)
        E_t3 = sorted({(a, b) for clase in sellado["clases"].values()
                       for a, b in clase if a != b})
        E_valor, E_tipo = set(), set()
        counts = Counter()
        counts_clase = Counter()
        externos_total = 0
        sin_resolver_total = 0
        auto_total = 0
        ocurrencias_total = 0
        for n in sorted(nodos):
            p = raiz / n
            try:
                texto = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for m in ex.PATRON_IMPORT.finditer(texto):
                spec = (m.group("a") or m.group("b") or m.group("c")
                        or m.group("d"))
                if spec is None:
                    continue
                clase, regla = clasificar(texto, m)
                counts[(clase, regla)] += 1
                counts_clase[clase] += 1
                ocurrencias_total += 1
                spec = spec.split("?", 1)[0].split("#", 1)[0]
                if not spec.startswith("."):
                    externos_total += 1
                    continue
                base = Path(os.path.normpath(
                    os.path.join(os.path.dirname(n), spec)))
                destino = ex.resolver(raiz / base, raiz, conjunto)
                if destino is None:
                    sin_resolver_total += 1
                    continue
                if destino == n:
                    auto_total += 1
                    continue
                if clase == "tipo":
                    E_tipo.add((n, destino))
                else:
                    E_valor.add((n, destino))
        E_solo_tipo = sorted(set(E_t3) - E_valor)
        E_mixta = sorted(E_valor & E_tipo)
        # validaciones algebraicas por paquete
        if not E_valor <= set(E_t3):
            fallos.append(f"{pkg}: E_valor no subconjunto de E_T3")
        if not E_tipo <= set(E_t3):
            fallos.append(f"{pkg}: E_tipo no subconjunto de E_T3")
        if set(E_valor) | set(E_tipo) != set(E_t3):
            fallos.append(f"{pkg}: E_valor U E_tipo != E_T3")
        if len(E_t3) != len(E_valor) + len(E_solo_tipo):
            fallos.append(f"{pkg}: |E_T3| != |E_valor| + |E_solo_tipo|")
        if len(E_valor) + len(E_tipo) != len(E_t3) + len(E_mixta):
            fallos.append(f"{pkg}: identidad de cardinales mixta falla")
        if any(a == b for a, b in E_valor | E_tipo):
            fallos.append(f"{pkg}: auto-arista")
        paquetes_out[pkg] = {
            "nodos": nodos_sellados,
            "clases": {
                "import": [[a, b] for a, b in sorted(E_valor)],
                "type": [],
                "deferred": [],
            },
        }
        auditoria[pkg] = {
            "N": len(nodos_sellados),
            "E_T3": len(E_t3),
            "E_valor": len(E_valor),
            "E_tipo": len(E_tipo),
            "E_solo_tipo": len(E_solo_tipo),
            "E_mixta": len(E_mixta),
            "E_solo_tipo_lista": [[a, b] for a, b in E_solo_tipo],
            "E_mixta_lista": [[a, b] for a, b in E_mixta],
            "ocurrencias_total": ocurrencias_total,
            "ocurrencias_tipo": counts_clase["tipo"],
            "ocurrencias_valor": counts_clase["valor"],
            "ocurrencias_por_regla": {
                r: {"tipo": counts[("tipo", r)],
                    "valor": counts[("valor", r)]}
                for r in sorted({r for _, r in counts})},
            "externos_ocurrencias": externos_total,
            "sin_resolver_ocurrencias": sin_resolver_total,
            "auto_ocurrencias": auto_total,
        }
        agregado_counts.update(counts)
        agregado_clase.update(counts_clase)
        agregado_total += ocurrencias_total
        print(f"{pkg}: E_T3={len(E_t3)} E_valor={len(E_valor)} "
              f"E_tipo={len(E_tipo)} solo_tipo={len(E_solo_tipo)} "
              f"mixta={len(E_mixta)}", flush=True)

    # agregados y validaciones globales
    total_E_t3 = sum(a["E_T3"] for a in auditoria.values())
    total_E_valor = sum(a["E_valor"] for a in auditoria.values())
    total_E_tipo = sum(a["E_tipo"] for a in auditoria.values())
    total_E_solo = sum(a["E_solo_tipo"] for a in auditoria.values())
    total_E_mixta = sum(a["E_mixta"] for a in auditoria.values())
    total_nodos = sum(a["N"] for a in auditoria.values())
    if total_nodos != N_NODOS:
        fallos.append(f"nodos totales {total_nodos} != {N_NODOS}")
    if total_E_t3 != N_ARISTAS:
        fallos.append(f"E_T3 total {total_E_t3} != {N_ARISTAS}")
    if total_E_valor + total_E_solo != N_ARISTAS:
        fallos.append("suma E_valor + E_solo_tipo != 10039")
    if total_E_valor + total_E_tipo != total_E_t3 + total_E_mixta:
        fallos.append("identidad global de cardinales falla")
    por_repo = {}
    for nombre in sorted(REPOS):
        pkgs = [k for k in claves_t3 if k.startswith(nombre + ":")]
        ag = {
            "paquetes": len(pkgs),
            "nodos": sum(auditoria[k]["N"] for k in pkgs),
            "E_T3": sum(auditoria[k]["E_T3"] for k in pkgs),
            "E_valor": sum(auditoria[k]["E_valor"] for k in pkgs),
            "E_tipo": sum(auditoria[k]["E_tipo"] for k in pkgs),
            "E_solo_tipo": sum(auditoria[k]["E_solo_tipo"] for k in pkgs),
            "E_mixta": sum(auditoria[k]["E_mixta"] for k in pkgs),
        }
        por_repo[nombre] = ag
        if ag["paquetes"] != UNIDADES_REPO[nombre]:
            fallos.append(f"{nombre}: paquetes {ag['paquetes']} != "
                          f"{UNIDADES_REPO[nombre]}")
        if ag["nodos"] != NODOS_REPO[nombre]:
            fallos.append(f"{nombre}: nodos {ag['nodos']} != "
                          f"{NODOS_REPO[nombre]}")
        if ag["E_T3"] != ARISTAS_REPO[nombre]:
            fallos.append(f"{nombre}: E_T3 {ag['E_T3']} != "
                          f"{ARISTAS_REPO[nombre]}")
    auditoria_out = {
        "definicion": (
            "clasificacion lexical de cada match de PATRON_IMPORT sellado "
            "como tipo/valor; aristas = relativas resueltas no auto"),
        "residuales": [
            "import() y typeof import() en posicion de tipo: valor",
            "export * as ns y export type * as ns: fuera de PATRON_IMPORT",
            "import type from: valor (ambiguo)",
            "comentarios/cadenas que coinciden con el patron: clasificacion "
            "lexical, reportada en ocurrencias_por_regla",
            "import { type as t } y especificadores no-ident: valor",
        ],
        "por_paquete": auditoria,
        "agregado": {
            "paquetes": len(auditoria),
            "nodos": total_nodos,
            "E_T3": total_E_t3,
            "E_valor": total_E_valor,
            "E_tipo": total_E_tipo,
            "E_solo_tipo": total_E_solo,
            "E_mixta": total_E_mixta,
            "ocurrencias_total": agregado_total,
            "ocurrencias_tipo": agregado_clase["tipo"],
            "ocurrencias_valor": agregado_clase["valor"],
            "ocurrencias_por_regla": {
                r: {"tipo": agregado_counts[("tipo", r)],
                    "valor": agregado_counts[("valor", r)]}
                for r in sorted({r for _, r in agregado_counts})},
            "por_repo": por_repo,
        },
    }
    return paquetes_out, auditoria_out, fallos, 0, info_clones, {
        "hashes": hashes, "autotest": at, "grafos_t3": grafos_t3,
        "seleccion": sel,
    }


def main():
    paquetes, auditoria, fallos, rc, info_clones, extra = extraer()
    if rc != 0:
        for f in fallos:
            print(f"ABORTA ({rc}): {f}", file=sys.stderr)
        return rc
    if fallos:
        for f in fallos:
            print(f"ABORTA (1): {f}", file=sys.stderr)
        return 1
    sha_script = sha256_archivo(Path(__file__))
    hashes = extra["hashes"]
    salida = {
        "experimento": "M1.15: re-extraccion de T3 sin aristas solo-tipo",
        "definicion": (
            "Grafo solo-valor: aristas de importaciones de valor de T3 "
            "(mismos 30 paquetes, 4,486 nodos, PATRON_IMPORT y resolucion "
            "sellados); clases.import=E_valor, type/deferred vacios"),
        "preregistro": {
            "ruta": _rel(PREREG),
            "sha256": hashes["PREREGISTRO_M1_15.md"],
        },
        "repos": {k: info_clones[k] for k in sorted(info_clones)},
        "fuentes": {
            rel: {"ruta": _rel(T3 / rel), "sha256": hashes[rel]}
            for rel in sorted(HASHES_T3)
        },
        "sha256_script": sha_script,
        "validaciones": {
            "autotest_clasificador": extra["autotest"],
            "integridad_hashes": {"fallos": 0},
            "clones": {"repos": len(info_clones), "sucios": 0, "fallos": 0},
            "algebra_de_aristas": {"fallos": 0},
            "nodos_y_repos": {
                "nodos": N_NODOS, "aristas_t3": N_ARISTAS,
                "paquetes": 30, "fallos": 0,
            },
        },
        "paquetes": paquetes,
        "auditoria_tipo": auditoria,
    }
    texto = json.dumps(salida, ensure_ascii=False, indent=1) + "\n"
    SALIDA.write_text(texto, encoding="utf-8")
    ag = auditoria["agregado"]
    print(f"OK: E_valor={ag['E_valor']} E_solo_tipo={ag['E_solo_tipo']} "
          f"E_mixta={ag['E_mixta']} -> {SALIDA.name}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
