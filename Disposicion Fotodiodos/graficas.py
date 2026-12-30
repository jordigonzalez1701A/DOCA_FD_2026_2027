"""
Funciones de dibujo. Todas devuelven la figura; se guarda con estilo.guardar().
Los textos pasan por estilo.t() para que funcionen con y sin LaTeX.
Si titulo es None, la figura sale sin título (útil si el informe pone el pie de figura).
"""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

from estilo import t
from simulacion import ETIQUETAS_KPI

COLORES_RECUENTO = ["#ECEAE4", "#E8A07E", "#F2D49B", "#A8D5BA", "#5FA8A0",
                    "#2E6F8E", "#24456B", "#3D2C5A", "#6B4E71", "#9C7A97"]
GRIS_NAN = "#D9D9D9"
ETIQUETA_AZ = "Azimut (º, desde +X hacia +Y)"
ETIQUETA_EL = "Elevación (º)"


def _ejes_mapa(ax, titulo):
    ax.axhline(0, color="black", ls="--", lw=1, label=t("Plano XY"))
    ax.set_xlabel(t(ETIQUETA_AZ))
    ax.set_ylabel(t(ETIQUETA_EL))
    ax.set_xticks(range(0, 361, 45))
    ax.set_yticks(range(-90, 91, 30))
    if titulo:
        ax.set_title(t(titulo))


def mapa_discreto(AZ, EL, valores, n_max, etiqueta, titulo=None):
    """Mapa de valores enteros 0..n_max (nº de fotodiodos, rango...)."""
    cmap = ListedColormap(COLORES_RECUENTO[:n_max + 1])
    norm = BoundaryNorm(np.arange(-0.5, n_max + 1.5), cmap.N)
    fig, ax = plt.subplots(figsize=(8, 4))
    im = ax.pcolormesh(AZ, EL, valores, cmap=cmap, norm=norm, shading="auto",
                       rasterized=True)
    fig.colorbar(im, ax=ax, ticks=range(n_max + 1), label=t(etiqueta))
    _ejes_mapa(ax, titulo)
    ax.legend(loc="lower right")
    return fig


def mapa_error(AZ, EL, error, etiqueta, texto_nan, titulo=None, vmax=None):
    """Mapa continuo de error; los NaN (no determinable) en gris.
    vmax fijo permite comparar configuraciones con la misma escala de color."""
    cmap = plt.get_cmap("viridis").copy()
    cmap.set_bad(GRIS_NAN)
    if vmax is None:
        vmax = np.nanpercentile(error, 99) if np.isfinite(error).any() else 1.0
    fig, ax = plt.subplots(figsize=(8, 4))
    im = ax.pcolormesh(AZ, EL, np.ma.masked_invalid(error), cmap=cmap, shading="auto",
                       vmin=0, vmax=vmax, rasterized=True)
    fig.colorbar(im, ax=ax, extend="max", label=t(etiqueta))
    _ejes_mapa(ax, titulo)
    ax.legend(handles=[Patch(color=GRIS_NAN, label=t(texto_nan))], loc="lower right")
    return fig


def _base_perpendicular(n):
    a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = np.cross(n, a)
    e1 /= np.linalg.norm(e1)
    return e1, np.cross(n, e1)


def _cono(vertice, n, semiangulo, largo, n_phi=40, n_t=10):
    e1, e2 = _base_perpendicular(n)
    T, PHI = np.meshgrid(np.linspace(0, largo, n_t), np.linspace(0, 2 * np.pi, n_phi))
    r = T * np.tan(np.deg2rad(min(semiangulo, 85)))     # a 90º sería un plano
    P = (vertice[:, None, None] + n[:, None, None] * T
         + e1[:, None, None] * r * np.cos(PHI) + e2[:, None, None] * r * np.sin(PHI))
    return P[0], P[1], P[2]


def geometria_3d(configuracion, titulo=None, lado=100, largo_cono=15, largo_flecha=45):
    """Cubo, normales y cono del ángulo UMBRAL (el que usa el algoritmo)."""
    fig = plt.figure(figsize=(6.5, 6.5))
    ax = fig.add_subplot(projection="3d")
    h = lado / 2
    v = np.array([[x, y, z] for x in (-h, h) for y in (-h, h) for z in (-h, h)])
    for a, b in [(0, 1), (1, 3), (3, 2), (2, 0), (4, 5), (5, 7), (7, 6), (6, 4),
                 (0, 4), (1, 5), (2, 6), (3, 7)]:
        ax.plot(*zip(v[a], v[b]), color="gray", lw=1)
    L = 0.85 * lado
    for eje, d in zip("XYZ", np.eye(3)):
        ax.quiver(0, 0, 0, *(L * d), color="k", arrow_length_ratio=0.08)
        ax.text(*(1.08 * L * d), eje)
    for i, f in enumerate(configuracion):
        col = plt.cm.tab10(i % 10)
        etiqueta = f"{f.cara} (cénit)" if abs(f.n_glob[2]) > 0.99 else f"{f.cara} (az {f.azimut:.0f}º)"
        ax.scatter(*f.posicion, color=col, s=40, label=t(etiqueta))
        ax.quiver(*f.posicion, *f.n_glob, length=largo_flecha, color=col,
                  arrow_length_ratio=0.2)
        ax.plot_surface(*_cono(f.posicion, f.n_glob, f.angulo_umbral, largo_cono),
                        color=col, alpha=0.12, linewidth=0, shade=False)
    lim = h + largo_flecha
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_zlim(-lim, lim)
    ax.set_box_aspect((1, 1, 1))
    ax.set_xlabel(t("X (mm)")); ax.set_ylabel(t("Y (mm)")); ax.set_zlabel(t("Z (mm)"))
    ax.view_init(elev=25, azim=35)
    if titulo:
        ax.set_title(t(titulo))
    ax.legend(loc="upper left", fontsize="small")
    return fig


def error_azimut_xy(curvas, estilos, titulo=None):
    """Error de azimut RMS en el plano XY frente al azimut, configuraciones superpuestas.
    curvas: {config: (az, err_az)}; los huecos son zonas sin azimut (zonas ciegas)."""
    fig, ax = plt.subplots(figsize=(8, 3.8))
    for nombre, (az, err) in curvas.items():
        color, _, linea = estilos.get(nombre, (None, "o", "-"))
        ax.plot(az, np.abs(err), color=color, ls=linea, lw=1.4, label=t(nombre))
    ax.set_xlabel(t(ETIQUETA_AZ))
    ax.set_ylabel(t("Error de azimut RMS (º)"))
    ax.set_xticks(range(0, 361, 45))
    ax.set_xlim(0, 360)
    ax.set_ylim(bottom=0)
    ax.grid(alpha=0.3)
    ax.legend(ncol=2)
    if titulo:
        ax.set_title(t(titulo))
    return fig


def kpi_frente_a_umbral(datos, estilos, psi_diseno=None, titulo=None):
    """datos: {config: {"fov_deg": array, kpi: array}}; estilos: {config: (color, marcador)}.
    3 filas x 2 columnas y leyenda común arriba: pensada para ocupar el ancho de la página."""
    fig, axs = plt.subplots(3, 2, figsize=(6.3, 8.4), sharex=True)
    for ax, (clave, (nombre_kpi, unidad)) in zip(axs.ravel(), ETIQUETAS_KPI.items()):
        for nombre, cols in datos.items():
            color, marcador, linea = estilos.get(nombre, (None, "o", "-"))
            ax.plot(cols["fov_deg"], cols[clave], marker=marcador, color=color, ls=linea,
                    lw=1.3, ms=3.5, label=t(nombre))
        if psi_diseno is not None:
            ax.axvline(psi_diseno, color="gray", ls="--", lw=0.9,
                       label=t(f"Diseño ({psi_diseno:.0f}º)"))
        if clave == "az_valido_xy_pct":
            ax.axhline(100, color="gray", ls=":", lw=0.9, label=t("REQ-02 (100 %)"))
        # Sin forzar el eje en 0: son curvas, no barras, y así se ven las diferencias.
        ax.set_title(t(nombre_kpi))
        ax.set_ylabel(t("Error (º)" if unidad == "º" else "Porcentaje (%)"))
        ax.grid(alpha=0.3)
    for ax in axs[-1]:
        ax.set_xlabel(t(r"Ángulo umbral $\psi$ (º)"))
    h, l = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=2, frameon=False, fontsize="small")
    if titulo:
        fig.suptitle(t(titulo))
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    return fig


def efecto_linterna(tabla, configs, distancias, estilos, sector_x, titulo=None):
    """tabla[(config, distancia)] = (az válido %, P99 XY, P99 cerca de +X, sesgo máx.)"""
    def etiqueta(d):
        return "Lejana" if d is None else f"{d / 10:.0f} cm"

    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    x = np.arange(len(distancias))
    for nombre in configs:
        color, marcador, linea = estilos.get(nombre, (None, "o", "-"))
        for ax, k in zip(axs, (1, 2)):
            ax.plot(x, [tabla[(nombre, d)][k] for d in distancias],
                    marker=marcador, color=color, ls=linea, label=t(nombre))
    for ax, tit in zip(axs, ("Error de azimut en XY (P99)",
                             f"Error de azimut cerca de +X, ±{sector_x:.0f}º (P99)")):
        ax.set_xticks(x, [t(etiqueta(d)) for d in distancias])
        ax.set_xlabel(t("Distancia de la fuente al centro del cubo"))
        ax.set_ylabel(t("Error de azimut (º)"))
        ax.set_ylim(bottom=0)
        ax.set_title(t(tit))
        ax.grid(alpha=0.3)
    axs[0].legend(fontsize="small")
    if titulo:
        fig.suptitle(t(titulo))
    fig.tight_layout()
    return fig
