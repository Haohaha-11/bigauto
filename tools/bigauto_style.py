"""BigAuto v1 figure helpers: column widths, style loading, panel labels, Okabe-Ito roles."""
from pathlib import Path
import matplotlib.pyplot as plt

STYLE = Path(__file__).resolve().parent.parent / "styles" / "bigauto.mplstyle"

# Column widths in inches (text-block widths of the actual templates used by the four papers)
WIDTHS = {
    "cas-sc-full": 164.6 / 25.4,     # Elsevier CAS single-column layout (IJAR, CN, SMPT)
    "cas-sc-half": 164.6 / 25.4 / 2 - 0.1,
    "sn-jnl-full": 122.0 / 25.4,     # Springer sn-jnl (JIIS)
    "sn-jnl-half": 122.0 / 25.4 / 2 - 0.08,
}

OKABE_ITO = {
    "blue": "#0072B2", "vermilion": "#D55E00", "green": "#009E73", "orange": "#E69F00",
    "purple": "#CC79A7", "skyblue": "#56B4E9", "yellow": "#F0E442", "black": "#000000",
    "gray": "#7F7F7F", "lightgray": "#BFBFBF",
}

def use_style():
    plt.style.use(str(STYLE))

def figure(width_key="cas-sc-full", height_ratio=0.45, *, width_inches=None, **kw):
    """Create a figure whose width equals the template column width."""
    use_style()
    w = WIDTHS[width_key] if width_inches is None else width_inches
    kw.setdefault("layout", "constrained")
    return plt.subplots(figsize=(w, w * height_ratio), **kw)

def panel_label(ax, text, dx=-0.02, dy=1.02):
    ax.text(dx, dy, f"({text})", transform=ax.transAxes, fontweight="bold", fontsize=8,
            ha="right", va="bottom")

def despine_all(axes):
    if hasattr(axes, "spines"):
        items = [axes]
    elif hasattr(axes, "flat"):
        items = axes.flat
    else:
        items = axes
    for ax in items:
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
