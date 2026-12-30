"""
Mapas de UNA configuración (equivalente a disposicion_fotodiodos.py de Jordi).

Figuras que guarda en la carpeta de la configuración:
  cobertura          cuántos fotodiodos ven cada dirección (criterio geométrico)
  rango_geometrico   qué se podría determinar si supiéramos qué fotodiodos ven la luz
  rango_efectivo     lo que obtiene el algoritmo con las medidas que pasan el filtro
  error_total        error angular total RMS
  error_azimut       error de azimut RMS
  geometria          vista 3D del cubo con normales y conos del ángulo umbral
y un kpi.csv con las métricas.

Se ejecuta desde main.py (o directamente: python mapas.py, con los parámetros de main.py).
"""
import numpy as np

import configuraciones as cfgs
import graficas as gr
from estilo import guardar
from geometria import malla
from resultados import guardar_kpi_csv
from simulacion import barrido, calcular_kpi, cobertura_geometrica


def analizar(nombre, p, carpeta, formatos=("png",), cerrar=True):
    """
    Simula la configuración `nombre` con los parámetros p (diccionario de main.py),
    guarda figuras y KPI en `carpeta` y devuelve (kpi, (az, error de azimut en XY)).
    """
    configuracion = cfgs.construir(nombre, p["umbral_deg"])
    n = len(configuracion)
    res_deg = p["resolucion_mapas_deg"]
    az = np.arange(0, 360 + res_deg, res_deg)
    el = np.arange(-90, 90 + res_deg, res_deg)
    AZ, EL, S = malla(az, el)

    rng = np.random.default_rng(p["semilla"])
    C_k_real = rng.normal(1.0, p["sigma_ck"], n)     # un "satélite" concreto
    C_k_est = np.ones(n)                              # el algoritmo los supone iguales

    recuento, rango_geo = cobertura_geometrica(configuracion, S)
    res = barrido(configuracion, S, C_k_real, C_k_est, p["sigma_nu"], p["n_rep_mapas"],
                  rng, distancia=p["distancia_mm"], ambiente=p["ambiente"])
    kpi = calcular_kpi(res, AZ, EL, p["sector_x_deg"])
    guardar_kpi_csv({nombre: kpi}, carpeta / "kpi.csv")

    # Títulos (None si se prefieren las figuras sin título para el informe)
    def tit(texto):
        return f"{nombre}: {texto}" if p["titulos"] else None

    psi = p["umbral_deg"]
    figuras = {
        "cobertura": gr.mapa_discreto(AZ, EL, recuento, n, "Número de fotodiodos que ven la fuente",
                                      tit(f"cobertura ($\\psi$ = {psi:.0f}º)")),
        "rango_geometrico": gr.mapa_discreto(AZ, EL, rango_geo, 3, "Rango",
                                             tit(f"rango geométrico ($\\psi$ = {psi:.0f}º)")),
        "rango_efectivo": gr.mapa_discreto(AZ, EL, res["rango_efectivo"], 3, "Rango",
                                           tit(f"rango efectivo tras el filtro ($\\psi$ = {psi:.0f}º)")),
        "error_total": gr.mapa_error(AZ, EL, res["err_tot"], "Error angular total RMS (º)",
                                     "Rango < 3 (sin vector completo)",
                                     tit("error angular total"), p["escala_error_total_deg"]),
        "error_azimut": gr.mapa_error(AZ, EL, np.abs(res["err_az"]), "Error de azimut RMS (º)",
                                      "Azimut no determinable",
                                      tit("error de azimut"), p["escala_error_azimut_deg"]),
        "geometria": gr.geometria_3d(configuracion, nombre if p["titulos"] else None),
    }
    for nombre_fig, fig in figuras.items():
        guardar(fig, carpeta / nombre_fig, formatos, cerrar)

    # Curva del plano XY para la comparación entre configuraciones: barrido aparte
    # con muchas más repeticiones, para que el error RMS no salga tan ruidoso
    _, _, S_xy = malla(az, np.array([0.0]))
    res_xy = barrido(configuracion, S_xy, C_k_real, C_k_est, p["sigma_nu"], p["n_rep_xy"],
                     np.random.default_rng(p["semilla"] + 2),
                     distancia=p["distancia_mm"], ambiente=p["ambiente"])
    return kpi, (az, res_xy["err_az"][0])


if __name__ == "__main__":
    from main import PARAMETROS, ejecutar
    ejecutar(dict(PARAMETROS, barrido_umbral=False, efecto_linterna=False))
