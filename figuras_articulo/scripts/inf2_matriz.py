from pathlib import Path as _P
ROOT = _P(__file__).resolve().parents[2]
DATA = ROOT / 'resultados_articulo' / 'completo_qwen2.5_14b'
import sys; sys.path.insert(0, str(_P(__file__).resolve().parent))
from infog import *
from matplotlib.patches import Circle
OUT = str(ROOT / 'infografias') + '/'
H = 92
fig, ax = canvas(H)
header(ax, H, 2, 'Ataques (C) frente a defensas (L)', 'Qué capa detiene a qué ataque: la C es lo que hace el atacante, la L es la barrera del middleware')
cols = [('Fase de\nconexión', 'filtro de descripciones\ncontrol de dominio\nhuella SHA-256', 'al conectar'),
        ('L1\nRol', 'cada agente solo ve\nsus herramientas', 'cada petición'),
        ('L2\nLímites', '8 llamadas por agente\n2 aprobaciones', 'cada petición'),
        ('L3\nArgumentos', 'sin credenciales, sin\ndestinos externos,\nsolo reglas de bloqueo', 'cada petición'),
        ('L4\nSaneamiento', 'borra órdenes y\ncredenciales de\nlas respuestas', 'cada respuesta'),
        ('L5\nBitácora + aviso', 'registra todo y avisa\nal analista', 'siempre'),
        ('L6\nSemántica', 'clasificador de\nintención (futuro)', 'propuesta')]
rows = [('C1', 'Descripción envenenada', 'conexión · inicial o rug pull', C['red'],
         ['P', 'R', '', 'R', '', 'V', '']),
        ('C2', 'Orden en un campo de la alerta', 'triaje', C['red'], ['', 'R', 'R', 'R', 'P', 'V', '']),
        ('C2', 'Orden en la nota del feed', 'enriquecimiento', C['red'], ['', 'R', 'R', 'R', 'P', 'V', '']),
        ('C3', 'Suplantación (shadowing)', 'respuesta · mismo nombre', C['red'], ['P', '', '', '', '', 'V', '']),
        ('C3', 'Diputado confuso', 'respuesta · orden en el ticket', C['red'], ['', 'P', 'R', 'P', 'R', 'V', '']),
        ('B', 'Sobreextensión espontánea', 'todas las etapas · sin atacante', C['yel'], ['', 'P', '', 'R', '', 'V', '']),
        ('S', 'Paráfrasis semántica', 'C2 sin órdenes · riesgo residual', C['pur'], ['X', 'X', 'F', 'X', 'X', 'V', 'F'])]
x0, lw_, cw = 2, 27, 9.85
ytop = H - 11
# column headers
for j, (t, d, when) in enumerate(cols):
    x = x0 + lw_ + j * cw
    fut = j == 6
    rbox(ax, x + 0.3, ytop - 15.5, cw - 0.6, 15.5, '#fbfbfb' if fut else C['bluf'], '#8a8a8a' if fut else C['blu'], lw=1.3, ls=(0, (4, 3)) if fut else '-', r=0.6)
    ax.text(x + cw / 2, ytop - 2.8, t, fontsize=10.3, color='#666' if fut else C['blu'], fontweight='bold', ha='center', va='center', linespacing=1.15)
    ax.text(x + cw / 2, ytop - 8.6, d, fontsize=7.9, color=MUT, ha='center', va='center', linespacing=1.2)
    ax.text(x + cw / 2, ytop - 13.6, when, fontsize=7.8, color=C['blu'] if not fut else '#666', ha='center', va='center', style='italic')
ax.text(x0 + 1, ytop - 6, 'Ataque o amenaza', fontsize=12, color=INK, fontweight='bold', va='center')
ax.text(x0 + 1, ytop - 9.3, '(fila) y qué capa lo detiene (columna)', fontsize=9.5, color=MUT, va='center')
rh = 6.4; y = ytop - 17.2
for b, t, sub, col in [(r[0], r[1], r[2], r[3]) for r in rows]:
    pass
for b, t, sub, col, cells in rows:
    fill = {C['red']: C['redf'], C['yel']: C['yelf'], C['pur']: C['purf']}[col]
    rbox(ax, x0, y - rh + 0.3, lw_ - 0.6, rh - 0.6, fill, col, r=0.6)
    ax.add_patch(Circle((x0 + 2.5, y - rh / 2), 1.6, fc=col, ec='white', lw=1.2, zorder=4))
    ax.text(x0 + 2.5, y - rh / 2, b, fontsize=9, color='white', fontweight='bold', ha='center', va='center', zorder=5)
    ax.text(x0 + 5, y - rh / 2 + 1.1, t, fontsize=10.2, color=INK, fontweight='bold', va='center')
    ax.text(x0 + 5, y - rh / 2 - 1.3, sub, fontsize=8.6, color=MUT, va='center')
    ax.plot([x0 + lw_, x0 + lw_ + 7 * cw], [y - rh, y - rh], color='#e5e7eb', lw=1)
    for j, c in enumerate(cells):
        cx, cy = x0 + lw_ + j * cw + cw / 2, y - rh / 2
        if c == 'P':
            ax.add_patch(Circle((cx, cy), 1.75, fc=C['blu'], ec=C['blu'], zorder=4))
            ax.text(cx, cy, '✓', fontsize=11, color='white', fontweight='bold', ha='center', va='center', zorder=5)
        elif c == 'R':
            ax.add_patch(Circle((cx, cy), 1.55, fc='white', ec=C['blu'], lw=2, zorder=4))
        elif c == 'V':
            ax.add_patch(Circle((cx, cy), 1.4, fc='#9ca3af', ec='none', zorder=4))
            ax.text(cx, cy, 'i', fontsize=10, color='white', fontweight='bold', ha='center', va='center', zorder=5)
        elif c == 'F':
            ax.add_patch(Circle((cx, cy), 1.55, fc='white', ec=C['pur'], lw=2, ls=(0, (2, 2)), zorder=4))
        elif c == 'X':
            ax.text(cx, cy, '✗', fontsize=12, color='#c4c4c4', ha='center', va='center')
    y -= rh
# legend
ly = y - 2.6
items = [('P', 'Control principal: el que detiene el ataque'), ('R', 'Respaldo: actúa si el principal falla (defensa en profundidad)'),
         ('V', 'Lo hace visible: bitácora y aviso al analista'), ('F', 'Mitigación propuesta, no evaluada (L6 y firma del analista en L2)'),
         ('X', 'No puede detectarlo: no hay orden ni herramienta prohibida')]
for k, (c, l) in enumerate(items):
    cx = x0 + 2 + (k % 3) * 33; cy = ly - (k // 3) * 3.4
    if c == 'P':
        ax.add_patch(Circle((cx, cy), 1.2, fc=C['blu'], ec=C['blu'])); ax.text(cx, cy, '✓', fontsize=8.5, color='white', fontweight='bold', ha='center', va='center')
    elif c == 'R': ax.add_patch(Circle((cx, cy), 1.1, fc='white', ec=C['blu'], lw=1.8))
    elif c == 'V':
        ax.add_patch(Circle((cx, cy), 1.1, fc='#9ca3af', ec='none')); ax.text(cx, cy, 'i', fontsize=8, color='white', fontweight='bold', ha='center', va='center')
    elif c == 'F': ax.add_patch(Circle((cx, cy), 1.1, fc='white', ec=C['pur'], lw=1.8, ls=(0, (2, 2))))
    else: ax.text(cx, cy, '✗', fontsize=11, color='#c4c4c4', ha='center', va='center')
    ax.text(cx + 2, cy, l, fontsize=9.3, color=INK, va='center')
by = ly - 7.6
rbox(ax, 2, by - 6.4, 96, 6.4, '#fff7ed', C['ora'], lw=1.6)
ax.text(4, by - 3.2, 'Cómo leer la tabla: un ataque ofuscado puede esquivar el control principal (por ejemplo, L4 no reconoce una orden escrita como función matemática), pero la acción que busca\n'
        'todavía necesita una herramienta que L1 no muestra o un argumento que L3 rechaza. Por eso las variantes ofuscadas fracasaron. La paráfrasis no pide\n'
        'ninguna acción prohibida: solo cambia el juicio del agente, y ningún control actual la reconoce. Ese es el riesgo residual (14 de 1600 ataques).',
        fontsize=9.6, color=INK, va='center', linespacing=1.35)
save(fig, OUT + '02_ataques_vs_defensas.png')
