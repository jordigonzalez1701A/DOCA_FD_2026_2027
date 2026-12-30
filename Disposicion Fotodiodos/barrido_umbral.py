"""
Análisis de sensibilidad frente al ángulo umbral ψ
(equivalente a disposicion_fotodiodos_barrido.py de Jordi).

Para cada configuración y cada ψ simula la determinación en el hemisferio superior
(incluido el plano XY), calcula los KPI, los guarda en un CSV y los dibuja superpuestos.
Mismo esquema de semillas que Jordi: mismo "satélite" (calibración) para todos los ψ
y mismo ruido en cada caso, para que las curvas se puedan comparar entre sí.

Se ejecuta desde main.py (o directamente: python barrido_umbral.py).
"""
import csv

import numpy as np

import configuraciones as cfgs
import graficas as gr
from estilo import guardar
from geometria import malla
from simulacion import ETIQUETAS_KPI, barrido, calcular_kpi


def guardar_csv(filas, archivo):
    campos = ["configuracion", "fov_deg"] + list(ETIQUETAS_KPI)
    archivo.parent.mkdir(parents=True, exist_ok=True)
    with open(archivo, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=campos)
        escritor.writeheader()
        for fila in filas:
            escritor.writerow({k: fila[k] if k == "configuracion" else f"{fila[k]:.4f}"
                               for k in campos})


def leer_csv(archivo):
    """{configuracion: {columna: array}}"""
    datos = {}
    with open(archivo, newline="", encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            cols = datos.setdefault(fila["configuracion"], {})
            for k, v in fila.items():
                if k != "configuracion":
                    cols.setdefault(k, []).append(float(v))
    return {c: {k: np.array(v) for k, v in cols.items()} for c, cols in datos.items()}


def ejecutar(p, carpeta, formatos=("png",), cerrar=True):
    res_deg = p["resolucion_barrido_deg"]
    az = np.arange(0, 360, res_deg)
    el = np.arange(0, 90 + res_deg / 2, res_deg)
    AZ, EL, S = malla(az, el)

    filas = []
    for nombre in p["configuraciones"]:
        print(f"  {nombre}")
        n = len(cfgs.construir(nombre, p["umbral_deg"]))
        C_k_real = np.random.default_rng(p["semilla"]).normal(1.0, p["sigma_ck"], n)
        C_k_est = np.ones(n)
        for psi in p["umbrales_barrido_deg"]:
            rng = np.random.default_rng(p["semilla"] + 1)
            res = barrido(cfgs.construir(nombre, psi), S, C_k_real, C_k_est,
                          p["sigma_nu"], p["n_rep_barrido"], rng,
                          distancia=p["distancia_mm"], ambiente=p["ambiente"])
            filas.append({"configuracion": nombre, "fov_deg": psi,
                          **calcular_kpi(res, AZ, EL, p["sector_x_deg"])})

    archivo_csv = carpeta / "sensibilidad_umbral.csv"
    guardar_csv(filas, archivo_csv)
    titulo = "Sensibilidad de las configuraciones al ángulo umbral" if p["titulos"] else None
    fig = gr.kpi_frente_a_umbral(leer_csv(archivo_csv), cfgs.estilos(), p["umbral_deg"], titulo)
    guardar(fig, carpeta / "sensibilidad_umbral", formatos, cerrar)


if __name__ == "__main__":
    from main import PARAMETROS, ejecutar as ejecutar_main
    ejecutar_main(dict(PARAMETROS, mapas=False, efecto_linterna=False))
