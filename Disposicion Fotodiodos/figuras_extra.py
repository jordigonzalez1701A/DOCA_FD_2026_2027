"""
Figuras adicionales para el informe:
  - disposicion_configuraciones: vista en planta de cada configuración (posición y normal
    de cada fotodiodo).
  - error_elevacion: error RMS de elevación frente a la elevación (mediana en azimut).

Se ejecuta directamente: python figuras_extra.py  (usa los parámetros de main.py).
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import configuraciones as cfgs
from estilo import aplicar_estilo, guardar, t
from geometria import malla, normales, posiciones
from main import PARAMETROS, CARPETA_RESULTADOS
from simulacion import barrido


def disposicion(nombres, umbral):
    fig, axs = plt.subplots(2, 3, figsize=(6.3, 4.6))
    estilos = cfgs.estilos()
    for ax, nombre in zip(axs.ravel(), nombres):
        c = cfgs.construir(nombre, umbral)
        N, P = normales(c), posiciones(c)
        color = estilos[nombre][0]
        ax.add_patch(Rectangle((-50, -50), 100, 100, fill=False, lw=1.0, color="0.3"))
        for n, p in zip(N, P):
            if abs(n[2]) > 0.99:            # fotodiodo en +Z: punto rodeado (sale del papel)
                ax.plot(p[0], p[1], "o", ms=7, mfc="white", mec=color, mew=1.3)
                ax.plot(p[0], p[1], ".", ms=4, color=color)
            else:
                ax.plot(p[0], p[1], "o", ms=4, color=color)
                ax.annotate("", xy=(p[0] + 38 * n[0], p[1] + 38 * n[1]), xytext=(p[0], p[1]),
                            arrowprops=dict(arrowstyle="-|>", color=color, lw=1.2))
        ax.annotate("", xy=(78, 0), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color="0.6", lw=0.6, ls="--"))
        ax.text(80, 4, t("+X"), fontsize=8, color="0.4")
        ax.annotate("", xy=(0, 78), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color="0.6", lw=0.6, ls="--"))
        ax.text(4, 80, t("+Y"), fontsize=8, color="0.4")
        ax.set_xlim(-95, 100); ax.set_ylim(-95, 100)
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(t(nombre), fontsize=9)
    fig.tight_layout()
    return fig


def error_elevacion(nombres, p):
    az = np.arange(0, 360, 2.0)
    el = np.arange(0, 90.1, 2.0)
    AZ, EL, S = malla(az, el)
    fig, ax = plt.subplots(figsize=(6.3, 3.2))
    estilos = cfgs.estilos()
    for nombre in nombres:
        n = len(cfgs.construir(nombre, p["umbral_deg"]))
        C_k_real = np.random.default_rng(p["semilla"]).normal(1.0, p["sigma_ck"], n)
        res = barrido(cfgs.construir(nombre, p["umbral_deg"]), S, C_k_real, np.ones(n),
                      p["sigma_nu"], p["n_rep_barrido"], np.random.default_rng(p["semilla"] + 1))
        e = res["err_el"]
        with np.errstate(all="ignore"):
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                mediana = np.nanmedian(e, axis=1)
        color, marcador, linea = estilos[nombre]
        ax.plot(el, mediana, color=color, ls=linea, marker=marcador, ms=3, lw=1.3, label=t(nombre))
    ax.set_xlabel(t("Elevación de la luz (º)"))
    ax.set_ylabel(t("Error de elevación RMS (º)"))
    ax.set_ylim(bottom=0)
    ax.grid(alpha=0.3)
    ax.legend(fontsize="x-small", ncol=2)
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    p = PARAMETROS
    aplicar_estilo(p["usar_latex"], p["tamano_letra"], p["dpi"])
    carpeta = CARPETA_RESULTADOS / p["nombre_ejecucion"] / "comparacion"
    guardar(disposicion(p["configuraciones"], p["umbral_deg"]),
            carpeta / "disposicion_configuraciones", p["formatos"], True)
    guardar(error_elevacion(p["configuraciones"], p), carpeta / "error_elevacion", p["formatos"], True)
