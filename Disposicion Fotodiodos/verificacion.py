"""
Verificación frente a los códigos de Jordi (carpeta "Codigos Jordi").

Se cargan sus funciones SIN ejecutar sus scripts (solo imports, constantes, funciones
y clases) y se comparan con las de esta carpeta usando las mismas semillas:

  1. Geometría: normales idénticas para sus dos configuraciones.
  2. pinv frente a su obtener_d (versión del barrido) para todas las combinaciones
     posibles de fotodiodos válidos.
  3. Barrido (disposicion_fotodiodos_barrido.py): mapas de error idénticos y KPI
     idénticos calculados con SU función calcular_kpi.
  4. Script original (disposicion_fotodiodos.py): mapas idénticos salvo en los puntos
     donde su obtener_d antiguo devolvía None (3+ fotodiodos coplanares), que se
     comprueba que son exactamente los puntos marcados como "redundante".

Ejecutar desde esta carpeta:  python verificacion.py
"""
import ast
import itertools
import warnings
from pathlib import Path

import numpy as np

import configuraciones as cfgs
from geometria import malla, normales
from simulacion import barrido

CARPETA_JORDI = Path(__file__).resolve().parent.parent / "Codigos Jordi"
SCRIPT_ORIGINAL = CARPETA_JORDI / "disposicion_fotodiodos.py"
SCRIPT_BARRIDO = CARPETA_JORDI / "disposicion_fotodiodos_barrido.py"
TOL = 1e-6   # [deg] diferencias de redondeo admitidas


GLOBALES_NECESARIAS = ("cb_cara_global", "rng", "HALF_ANGLE_DEG")


def cargar_definiciones(ruta):
    """Ejecuta solo imports, funciones, clases y las pocas variables globales que usan."""
    arbol = ast.parse(Path(ruta).read_text(encoding="utf-8"))

    def es_constante(nodo):
        return (isinstance(nodo, ast.Assign)
                and all(isinstance(t, ast.Name) and t.id in GLOBALES_NECESARIAS
                        for t in nodo.targets))

    cuerpo = [n for n in arbol.body
              if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef))
              or es_constante(n)]
    ns = {"__name__": "jordi"}
    exec(compile(ast.Module(body=cuerpo, type_ignores=[]), str(ruta), "exec"), ns)
    return ns


def comparar_mapas(a, b):
    """(nº de puntos con distinto patrón de NaN, máx. diferencia donde ambos existen)."""
    nan_distinto = np.isnan(a) != np.isnan(b)
    ambos = np.isfinite(a) & np.isfinite(b)
    dif = np.max(np.abs(a[ambos] - b[ambos])) if ambos.any() else 0.0
    return int(nan_distinto.sum()), float(dif)


def ok(condicion):
    return "OK" if condicion else "FALLO"


# -----------------------------------------------------------------------------
def test_geometria(jb):
    print("\n1) Geometría (normales)")
    for nombre_j, nombre in [("configuracion_pentagonal", "Pentagonal"),
                             ("configuracion_par_x", "Par en +X (35º)")]:
        Nj = np.array([f.n_glob for f in jb[nombre_j](75.0)])
        N = normales(cfgs.construir(nombre, 75.0))
        dif = np.abs(Nj - N).max()
        print(f"   {nombre:18s} máx. diferencia = {dif:.1e}  {ok(dif < 1e-12)}")


def test_pinv(jb):
    print("\n2) pinv frente a obtener_d de Jordi (todas las combinaciones de fotodiodos)")
    rng = np.random.default_rng(123)
    for nombre in ["Pentagonal", "Par en +X (35º)"]:
        N = normales(cfgs.construir(nombre, 75.0))
        n, n_casos, n_none, max_dif = len(N), 0, 0, 0.0
        for m in range(1, n + 1):
            for idx in itertools.combinations(range(n), m):
                H = N[list(idx)]
                V = rng.uniform(0.1, 1.0, len(idx))
                dj = jb["obtener_d"](H, V)
                d = np.linalg.pinv(H) @ V
                n_casos += 1
                if dj is None:
                    n_none += 1
                else:
                    max_dif = max(max_dif, np.abs(dj - d).max())
        print(f"   {nombre:18s} {n_casos} combinaciones, su función no resuelve {n_none}, "
              f"máx. diferencia = {max_dif:.1e}  {ok(max_dif < 1e-9)}")


def test_barrido(jb):
    print("\n3) Barrido de sensibilidad (malla 6º, 3 repeticiones, misma semilla)")
    az = np.arange(0, 360, 6.0)
    el = np.arange(0, 90 + 3.0, 6.0)
    AZ, EL, _ = malla(az, el)
    for nombre_j, nombre in [("configuracion_pentagonal", "Pentagonal"),
                             ("configuracion_par_x", "Par en +X (35º)")]:
        for psi in (65.0, 75.0, 85.0):
            cfg_j = jb[nombre_j](psi)
            Ckr = np.random.default_rng(0).normal(1.0, 0.02, 6)
            Cke = np.ones(6)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                ea_j, et_j = jb["barrido"](cfg_j, AZ, EL, Ckr, Cke, 0.05, 3,
                                           np.random.default_rng(1))
            _, _, S = malla(az, el)
            res = barrido(cfgs.construir(nombre, psi), S, Ckr, Cke, 0.05, 3,
                          np.random.default_rng(1))
            na, da = comparar_mapas(ea_j, res["err_az"])
            nt, dt = comparar_mapas(et_j, res["err_tot"])
            kj = jb["calcular_kpi"](ea_j, et_j, AZ, EL)
            km = jb["calcular_kpi"](res["err_az"], res["err_tot"], AZ, EL)
            dk = max(abs(kj[k] - km[k]) for k in kj if np.isfinite(kj[k]))
            bien = na == 0 and nt == 0 and da < TOL and dt < TOL and dk < TOL
            print(f"   {nombre:18s} ψ={psi:4.1f}  NaN distintos az/tot = {na}/{nt}  "
                  f"máx. dif. az/tot = {da:.1e}/{dt:.1e}  máx. dif. KPI = {dk:.1e}  {ok(bien)}")


def test_original(jo, jb):
    print("\n4) Script original (malla 6º, esfera completa, 5 repeticiones, semilla 0)")
    az = np.arange(0, 360 + 6.0, 6.0)
    el = np.arange(-90, 90 + 6.0, 6.0)
    AZ, EL, S = malla(az, el)
    cfg = jb["configuracion_pentagonal"](75.0)
    n_rep = 5

    # Su bucle, tal cual (usa el rng global del script)
    jo["rng"] = np.random.default_rng(seed=0)
    Ckr = jo["rng"].normal(1.0, 0.02, len(cfg))
    Cke = np.ones(len(cfg))
    ea_j = np.full(AZ.shape, np.nan)
    et_j = np.full(AZ.shape, np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for i in range(len(el)):
            for j in range(len(az)):
                r = np.array([jo["simular_determinacion"](S[i, j], cfg, Ckr, Cke)
                              for _ in range(n_rep)])
                rms = np.sqrt(np.nanmean(r ** 2, axis=0))
                ea_j[i, j], et_j[i, j] = rms[0], rms[2]

    rng = np.random.default_rng(seed=0)
    Ckr2 = rng.normal(1.0, 0.02, len(cfg))
    res = barrido(cfgs.construir("Pentagonal", 75.0), S, Ckr2, Cke, 0.05, n_rep, rng)

    distinto = (np.isnan(ea_j) != np.isnan(res["err_az"])) | \
               (np.isfinite(ea_j) & np.isfinite(res["err_az"])
                & (np.abs(ea_j - res["err_az"]) > TOL))
    fuera = distinto & ~res["redundante"]
    _, dt = comparar_mapas(et_j, res["err_tot"])
    print(f"   Error total: máx. diferencia = {dt:.1e}  {ok(dt < TOL)}")
    print(f"   Azimut: {distinto.sum()} de {distinto.size} puntos distintos; "
          f"todos son casos de fotodiodos coplanares: {ok(fuera.sum() == 0)}")
    print("   (en esos puntos su obtener_d antiguo devolvía None o perdía alguna repetición)")


if __name__ == "__main__":
    jb = cargar_definiciones(SCRIPT_BARRIDO)
    jo = cargar_definiciones(SCRIPT_ORIGINAL)
    test_geometria(jb)
    test_pinv(jb)
    test_barrido(jb)
    test_original(jo, jb)
