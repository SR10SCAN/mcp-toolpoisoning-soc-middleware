"""Helpers para infografías (lienzo en unidades iguales en x e y)."""
import textwrap, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
plt.rcParams.update({'font.family': 'DejaVu Sans'})

INK = '#1f2937'; MUT = '#4b5563'; LIG = '#6b7280'
C = dict(red='#b5481f', redf='#fbe6dd', blu='#1f5fad', bluf='#e6eef9', grn='#23705a', grnf='#dcefe8',
         ora='#EB6A36', orf='#fff1e8', bar='#2A7AD5', barf='#e8f1fc', gry='#4b5563', gryf='#eeeeee',
         yel='#a36f00', yelf='#fbf0d4', pur='#6d28d9', purf='#efe7fd', dark='#16233f', teal='#0f766e', tealf='#d9f2ef')
U = 11.52      # puntos por unidad (lienzo de 16 pulgadas = 100 unidades)
OVER = []

def canvas(H, W=100):
    fig, ax = plt.subplots(figsize=(16 * W / 100, 16 * H / 100), dpi=200)
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off'); fig.subplots_adjust(0, 0, 1, 1)
    return fig, ax

def save(fig, path):
    fig.savefig(path, facecolor='white'); plt.close(fig)

def rbox(ax, x, y, w, h, fc, ec, lw=1.5, ls='-', r=0.9, z=1):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))

def wrap(s, w, fs):
    n = max(8, int(w * 20.9 / fs * 1.0))
    out = []
    for para in s.split('\n'):
        out.append(textwrap.fill(para, n) if para else '')
    return '\n'.join(out)

def lh(fs, sp=1.28): return fs * sp / U

def text(ax, x, y, s, fs=10, c=INK, w='normal', ha='left', va='top', st='normal', fam=None, sp=1.28, z=3, width=None):
    if width: s = wrap(s, width, fs)
    t = ax.text(x, y, s, fontsize=fs, color=c, fontweight=w, ha=ha, va=va, style=st, family=fam, linespacing=sp, zorder=z)
    return s.count('\n') + 1

def card(ax, x, y, w, h, title, body, col, fill, fs=9.6, tfs=11, badge=None, mono=None, sp=1.28, titlec=None):
    """y = borde superior. Devuelve la altura usada por el texto."""
    rbox(ax, x, y - h, w, h, fill, col)
    tx = x + 1.2
    if badge:
        ax.add_patch(Circle((x + 2.4, y - 2.2), 1.45, fc=col, ec='white', lw=1.2, zorder=4))
        ax.text(x + 2.4, y - 2.2, badge, fontsize=8.6 if len(badge) < 3 else 7.2, color='white', fontweight='bold', ha='center', va='center', zorder=5)
        tx = x + 4.5
    n = text(ax, tx, y - 1.1, title, tfs, titlec or col, 'bold', width=w - (tx - x) - 1)
    yy = y - 1.1 - n * lh(tfs) - 0.6
    used = 0
    if body:
        nb = text(ax, x + 1.2, yy, body, fs, INK, width=w - 2.4, sp=sp)
        used = nb * lh(fs, sp)
    if mono:
        ym = yy - used - 0.5
        nm = text(ax, x + 1.2, ym, mono, fs - 1, '#7c2d12', fam='DejaVu Sans Mono', width=w - 2.4)
        used += 0.5 + nm * lh(fs - 1)
    need = (y - yy) + used + 0.8
    if need > h + 0.05: OVER.append((title[:40], round(need, 1), h))
    return need

def arrow(ax, x1, y1, x2, y2, c=MUT, lw=1.8, ms=13, ls='-'):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle='-|>', color=c, lw=lw, ls=ls, mutation_scale=ms, shrinkA=0, shrinkB=0), zorder=2)

def header(ax, H, num, title, sub, col=C['dark']):
    ax.add_patch(Rectangle((0, H - 8.2), 100, 8.2, fc=col, ec='none', zorder=0))
    ax.add_patch(Circle((5, H - 4.1), 2.6, fc='white', ec='none', zorder=1))
    ax.text(5, H - 4.1, str(num), fontsize=17, color=col, fontweight='bold', ha='center', va='center', zorder=2)
    ax.text(9.2, H - 2.9, title, fontsize=19, color='white', fontweight='bold', ha='left', va='center')
    ax.text(9.2, H - 6.0, sub, fontsize=11, color='#c7d2fe', ha='left', va='center')

def section(ax, x, y, s, col, w=None):
    ax.text(x, y, s, fontsize=12.5, color=col, fontweight='bold', ha='left', va='center')
    if w: ax.plot([x, x + w], [y - 1.4, y - 1.4], color=col, lw=1.1, alpha=0.6)

def bar2(ax, x, y, w, vpre, vpost, fs=9.2, h=1.5):
    for k, (v, col, lab) in enumerate([(vpre, C['ora'], 'pre'), (vpost, C['bar'], 'post')]):
        yy = y - k * (h + 0.8)
        ax.add_patch(Rectangle((x, yy - h), w, h, fc='#ececec', ec='none'))
        ax.add_patch(Rectangle((x, yy - h), w * v / 100, h, fc=col, ec='none'))
        ax.text(x - 0.6, yy - h / 2, lab, fontsize=fs - 1, color=MUT, ha='right', va='center')
        ax.text(x + w + 0.6, yy - h / 2, f"{v + 1e-9:.1f} %", fontsize=fs, color=col if v else MUT, fontweight='bold', ha='left', va='center')
