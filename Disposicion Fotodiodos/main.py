"""
PUNTO DE ENTRADA. Cambia aquí los datos de la simulación y ejecuta:

    python main.py

Los resultados se guardan en  resultados/<nombre_ejecucion>/ :

    parametros.json            datos con los que se generó todo lo de la carpeta
    resumen_kpi.csv / .tex     KPI de todas las configuraciones (la .tex, lista para el informe)
    <configuración>/           mapas de cobertura, rango y error, geometría 3D y kpi.csv
    comparacion/               figuras con todas las configuraciones superpuestas:
                                 error_azimut_xy, sensibilidad_umbral, efecto_linterna

Para no sobrescribir una ejecución anterior, cambia "nombre_ejecucion".
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# =============================================================================
# DATOS DE LA SIMULACIÓN
# =============================================================================
PARAMETROS = {
    # --- Ejecución -----------------------------------------------------------
    "nombre_ejecucion": "psi75_lejana_v2",     # subcarpeta de resultados/
    "configuraciones": [                     # claves de configuraciones.CONFIGURACIONES
        "Esquinas opuestas",
        "Pentágono con vértice en +X",
        "Pentágono con lado en +X",
        "Par frontal a ±35º",
        "Par frontal adelantado",
        "Abanico frontal",
    ],

    # --- Modelo de sensor y de medida -------------------------------------------
    "umbral_deg": 75.0,          # ángulo umbral ψ (FOV útil) [deg] - provisional
    "sigma_nu": 0.05,            # ruido de medida (fracción de la lectura de frente) - paper
    "sigma_ck": 0.02,            # error de calibración individual (2 %) - paper
    "semilla": 0,                # semilla del generador aleatorio (reproducibilidad)
    "distancia_mm": None,        # None = fuente lejana; p. ej. 500 = linterna a 50 cm
    "ambiente": 0.0,             # luz ambiente uniforme (fracción del fondo de escala)
    "sector_x_deg": 30.0,        # "cerca de +X" = ±30º alrededor de +X

    # --- Qué análisis ejecutar -------------------------------------------------
    "mapas": True,               # mapas de cada configuración + comparación en XY
    "barrido_umbral": True,      # sensibilidad de los KPI frente a ψ
    "efecto_linterna": True,     # efecto de la distancia de la linterna

    # --- Resolución de cada análisis ------------------------------------------
    "resolucion_mapas_deg": 1.0,
    "n_rep_mapas": 10,
    "n_rep_xy": 200,             # repeticiones de la curva comparativa del plano XY
    "umbrales_barrido_deg": np.arange(55.0, 85.1, 2.5),
    "resolucion_barrido_deg": 2.0,
    "n_rep_barrido": 20,
    "distancias_mm": [None, 1000.0, 500.0, 300.0, 200.0],   # None = lejana
    "resolucion_linterna_deg": 0.5,
    "n_rep_linterna": 100,

    # --- Figuras ---------------------------------------------------------------
    "usar_latex": True,          # tipografía LaTeX (si no hay LaTeX, se usa una parecida)
    "tamano_letra": 11,          # pt; mismo tamaño que el texto del informe
    "formatos": ("png",),        # ("png",) o ("pdf", "png"); el PDF es vectorial pero pesa más
    "dpi": 300,                  # resolución de los PNG
    "titulos": False,            # False: sin título (el informe pone el pie de figura)
    "escala_error_total_deg": 15.0,    # misma escala de color en todas las configuraciones
    "escala_error_azimut_deg": 15.0,   # (None = automática)
    "mostrar": False,            # True: abre las figuras al terminar
}

CARPETA_RESULTADOS = Path(__file__).resolve().parent / "resultados"


# =============================================================================
# EJECUCIÓN
# =============================================================================
def ejecutar(p):
    import barrido_umbral
    import configuraciones as cfgs
    import efecto_linterna
    import graficas as gr
    import mapas
    from estilo import aplicar_estilo, guardar
    from resultados import guardar_kpi_csv, guardar_kpi_latex, guardar_parametros

    desconocidas = [c for c in p["configuraciones"] if c not in cfgs.CONFIGURACIONES]
    if desconocidas:
        raise ValueError(f"Configuraciones desconocidas: {desconocidas}. "
                         f"Disponibles: {list(cfgs.CONFIGURACIONES)}")

    con_latex = aplicar_estilo(p["usar_latex"], p["tamano_letra"], p["dpi"])
    print(f"Tipografía: {'LaTeX' if con_latex else 'alternativa sin LaTeX'}")

    carpeta = CARPETA_RESULTADOS / p["nombre_ejecucion"]
    comparacion = carpeta / "comparacion"
    guardar_parametros(p, carpeta / "parametros.json")
    kw = {"formatos": p["formatos"], "cerrar": not p["mostrar"]}

    if p["mapas"]:
        print("Mapas por configuración")
        kpis, curvas = {}, {}
        for nombre in p["configuraciones"]:
            print(f"  {nombre}")
            kpis[nombre], curvas[nombre] = mapas.analizar(
                nombre, p, carpeta / cfgs.nombre_carpeta(nombre), **kw)
        guardar_kpi_csv(kpis, carpeta / "resumen_kpi.csv")
        guardar_kpi_latex(kpis, carpeta / "resumen_kpi.tex", p["umbral_deg"])
        titulo = "Error de azimut en el plano XY" if p["titulos"] else None
        guardar(gr.error_azimut_xy(curvas, cfgs.estilos(), titulo),
                comparacion / "error_azimut_xy", **kw)
        _imprimir_resumen(kpis)

    if p["barrido_umbral"]:
        print("Sensibilidad frente al ángulo umbral")
        barrido_umbral.ejecutar(p, comparacion, **kw)

    if p["efecto_linterna"]:
        print("Efecto de la linterna")
        efecto_linterna.ejecutar(p, comparacion, **kw)

    print(f"\nResultados en {carpeta}")
    if p["mostrar"]:
        plt.show()


def _imprimir_resumen(kpis):
    cortas = {"az_valido_xy_pct": "Az válido %", "err_az_xy_p99_deg": "P99 az XY",
              "err_az_cerca_x_p99_deg": "P99 az +X", "rango3_sup_pct": "Rango 3 %",
              "err_tot_mediana_deg": "Med. total", "err_tot_p99_deg": "P99 total"}
    print("\n" + " " * 30 + "".join(f"{c:>12s}" for c in cortas.values()))
    for nombre, kpi in kpis.items():
        print(f"{nombre:30s}" + "".join(f"{kpi[k]:12.2f}" for k in cortas))
    print()


if __name__ == "__main__":
    ejecutar(PARAMETROS)
