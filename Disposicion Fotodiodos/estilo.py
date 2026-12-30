"""
Estilo de las figuras: tipografía LaTeX para que encajen con el informe.

- Si hay LaTeX instalado (MiKTeX o TeX Live) y dvipng, matplotlib compone TODO el texto con
  LaTeX (text.usetex).
- Si no hay LaTeX o falla, se usa la alternativa de matplotlib: fuente serif y fórmulas en
  Computer Modern (mathtext), que se parece mucho.

Los textos de las figuras se escriben normal ("Elevación (º)", "±Y", "%") y pasan por t(),
que los adapta al modo activo (en LaTeX "%" es un comentario, "º" no es el símbolo de grado...).
"""
import io
import shutil
import warnings

import matplotlib as mpl
import matplotlib.pyplot as plt

_USETEX = False

PREAMBULO = r"\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{amsmath}"


def usa_latex():
    return _USETEX


def t(texto):
    """Adapta un texto plano al modo de composición activo."""
    if texto is None:
        return None
    s = texto.replace("º", r"$^\circ$").replace("±", r"$\pm$")
    if _USETEX:
        s = s.replace("%", r"\%").replace("&", r"\&").replace("#", r"\#")
    return s


def _prueba_latex():
    """Compone una figura pequeña con LaTeX; devuelve True si funciona."""
    fig = plt.figure(figsize=(1, 1))
    fig.text(0.1, 0.5, t(r"Ángulo $\psi$ = 75º, ±Y, 100 %"))
    try:
        fig.savefig(io.BytesIO(), format="pdf")
        return True
    except Exception as e:                                  # noqa: BLE001
        warnings.warn(f"LaTeX no funciona ({type(e).__name__}); se usa la alternativa.")
        return False
    finally:
        plt.close(fig)


def aplicar_estilo(usar_latex=True, tamano_letra=11, dpi=300):
    """Configura matplotlib. Devuelve True si se compone con LaTeX."""
    global _USETEX
    mpl.rcParams.update({
        "font.size": tamano_letra,
        "axes.titlesize": tamano_letra,
        "axes.labelsize": tamano_letra,
        "legend.fontsize": tamano_letra - 2,
        "xtick.labelsize": tamano_letra - 1,
        "ytick.labelsize": tamano_letra - 1,
        "savefig.bbox": "tight",
        "savefig.dpi": dpi,
    })
    _USETEX = False
    # Para PNG con LaTeX hace falta dvipng (viene con MiKTeX y TeX Live)
    if usar_latex and shutil.which("latex") and shutil.which("dvipng"):
        mpl.rcParams.update({"text.usetex": True, "font.family": "serif",
                             "text.latex.preamble": PREAMBULO})
        _USETEX = True
        if _prueba_latex():
            return True
        _USETEX = False
    # Alternativa sin LaTeX: Computer Modern en fórmulas, serif en el texto
    mpl.rcParams.update({"text.usetex": False, "font.family": "serif",
                         "font.serif": ["CMU Serif", "Latin Modern Roman", "DejaVu Serif"],
                         "mathtext.fontset": "cm", "axes.unicode_minus": False})
    if usar_latex:
        print("Aviso: LaTeX no disponible; se usa tipografía tipo Computer Modern de matplotlib.")
    return False


def formatos_posibles(formatos):
    """Con LaTeX, el PNG necesita dvipng; si no está, se guarda solo lo que se pueda."""
    if _USETEX and "png" in formatos and not shutil.which("dvipng"):
        print("Aviso: falta dvipng (necesario para PNG con LaTeX); se guarda solo en PDF.")
        return tuple(f for f in formatos if f != "png") or ("pdf",)
    return tuple(formatos)


def guardar(fig, ruta_sin_extension, formatos=("png",), cerrar=True):
    """Guarda la figura en cada formato (y la cierra, salvo que se quiera mostrar)."""
    ruta_sin_extension.parent.mkdir(parents=True, exist_ok=True)
    for f in formatos_posibles(formatos):
        fig.savefig(ruta_sin_extension.with_suffix(f".{f}"))
    if cerrar:
        plt.close(fig)
