"""
Efecto de usar una fuente cercana (linterna del móvil) en lugar de luz lejana.

Con la fuente a distancia D del centro del cubo:
  - Paralaje: cada fotodiodo ve la linterna desde su posición, con un ángulo algo distinto.
  - 1/r²: los fotodiodos más cercanos a la linterna reciben más luz.
El algoritmo sigue suponiendo rayos paralelos, así que estos efectos aparecen como error.
No se modela el patrón del haz: el LED del móvil es aproximadamente lambertiano y el cubo
ocupa pocos grados vistos desde la linterna, así que la variación es de ~1-2 %.

Se evalúa solo el plano XY (lo que controla el servo).
Se ejecuta desde main.py (o directamente: python efecto_linterna.py).
"""
import csv

import numpy as np

import configuraciones as cfgs
import graficas as gr
from estilo import guardar
from geometria import dif_angular, malla
from simulacion import barrido


def ejecutar(p, carpeta, formatos=("png",), cerrar=True):
    res_deg = p["resolucion_linterna_deg"]
    az = np.arange(-180, 180, res_deg)
    AZ, _, S = malla(az, np.array([0.0]))
    cerca = np.abs(dif_angular(AZ, 0.0)) < p["sector_x_deg"]
    psi = p["umbral_deg"]

    tabla = {}
    for nombre in p["configuraciones"]:
        n = len(cfgs.construir(nombre, psi))
        C_k_real = np.random.default_rng(p["semilla"]).normal(1.0, p["sigma_ck"], n)
        for d in p["distancias_mm"]:
            res = barrido(cfgs.construir(nombre, psi), S, C_k_real, np.ones(n),
                          p["sigma_nu"], p["n_rep_linterna"],
                          np.random.default_rng(p["semilla"] + 1),
                          distancia=d, ambiente=p["ambiente"])
            tabla[(nombre, d)] = (100 * res["frac_az"].mean(),
                                  np.nanpercentile(np.abs(res["err_az"]), 99),
                                  np.nanpercentile(np.abs(res["err_az"][cerca]), 99),
                                  np.nanmax(np.abs(res["err_az_medio"][cerca])))

    carpeta.mkdir(parents=True, exist_ok=True)
    with open(carpeta / "efecto_linterna.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["configuracion", "distancia_mm", "az_valido_xy_pct", "err_az_xy_p99_deg",
                    "err_az_cerca_x_p99_deg", "sesgo_max_cerca_x_deg"])
        for (nombre, d), fila in tabla.items():
            w.writerow([nombre, "lejana" if d is None else d] + [f"{v:.4f}" for v in fila])

    titulo = f"Efecto de una fuente cercana ($\\psi$ = {psi:.0f}º)" if p["titulos"] else None
    fig = gr.efecto_linterna(tabla, p["configuraciones"], p["distancias_mm"], cfgs.estilos(),
                             p["sector_x_deg"], titulo)
    guardar(fig, carpeta / "efecto_linterna", formatos, cerrar)


if __name__ == "__main__":
    from main import PARAMETROS, ejecutar as ejecutar_main
    ejecutar_main(dict(PARAMETROS, mapas=False, barrido_umbral=False))
