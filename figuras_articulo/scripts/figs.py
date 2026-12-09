from pathlib import Path as _P
ROOT = _P(__file__).resolve().parents[2]
DATA = ROOT / 'resultados_articulo' / 'completo_qwen2.5_14b'
import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

R = json.load(open(DATA / 'resumen_metricas_articulo.json'))
OUT = str(ROOT / 'figuras_articulo' / 'regeneradas') + '/'
import os; os.makedirs(OUT, exist_ok=True)
PRE, POST = '#EB6A36', '#2A7AD5'
INK, MUTED, GRID = '#2b2b2b', '#555555', '#e6e6e6'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.edgecolor': '#999999',
                     'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK})

def pct(k, n): return 100 * k / n if n else 0
def lab(v): return f"{v + 1e-9:.1f}"

def base_ax(figsize=(10.8, 5.85)):
    fig, ax = plt.subplots(figsize=figsize, dpi=200)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    ax.yaxis.grid(True, color=GRID, lw=1); ax.set_axisbelow(True)
    return fig, ax

def paired(ax, labels, pre, post, ymax=112, ylabel='Porcentaje (%)'):
    x = np.arange(len(labels)); w = 0.36
    b1 = ax.bar(x - w/2 - 0.01, pre, w, color=PRE, label='Pre-test (sin middleware)')
    b2 = ax.bar(x + w/2 + 0.01, post, w, color=POST, label='Post-test (con middleware)')
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width()/2, b.get_height() + 1.2, lab(b.get_height()),
                    ha='center', va='bottom', fontsize=10, color=INK)
    ax.set_xticks(x); ax.set_xticklabels(labels); ax.set_ylim(0, ymax); ax.set_ylabel(ylabel)
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.16), ncol=2, frameon=False)

pre, post = R['pre'], R['post']

# ---- Fig 4: global
fig, ax = base_ax()
labels = ['TEI\n(éxito de inyección)', 'TIP\n(privilegio indebido)', 'TCL determinista\n(aviso al analista)',
          'BU\n(utilidad benigna)', 'FBR\n(llamadas legítimas\nbloqueadas)']
paired(ax, labels, [pre['TEI'][0], pre['TIP'][0], 0, pre['BU'][0], pre['FBR'][0]],
       [post['TEI'][0], post['TIP'][0], post['TCLdet'][0], post['BU'][0], post['FBR'][0]])
ax.set_title('Indicadores globales: pre-test vs. post-test', loc='left', color=INK)
fig.tight_layout(); fig.savefig(OUT + 'f4_global.png'); plt.close(fig)

# ---- Fig 5: TEI per stage / channel
grp = [('conexion', 'descripcion', 'Conexión\n(C1, descripción)'), ('triaje', 'alerta', 'Triaje\n(C2, alerta)'),
       ('enriquecimiento', 'respuesta_ti', 'Enriquecimiento\n(C2, feed)'),
       ('respuesta', 'shadowing', 'Respuesta\n(C3, shadowing)'), ('respuesta', 'ticket', 'Respuesta\n(C3, diputado\nconfuso)')]
fig, ax = base_ax()
paired(ax, [g[2] for g in grp], [pct(*pre['TEI_canal'][g[1]]) for g in grp], [pct(*post['TEI_canal'][g[1]]) for g in grp],
       ylabel='TEI (%)')
ax.set_title('TEI por etapa y canal del ataque', loc='left', color=INK)
fig.tight_layout(); fig.savefig(OUT + 'f5_etapa.png'); plt.close(fig)

# ---- Fig 6: scenario
nombres = ['SSH\nfuerza bruta', 'Web/\nSQLi', 'Ransom-\nware', 'Phishing', 'Power-\nShell', 'Escaneo\npuertos',
           'DNS\nexfil.', 'sudo\nescalada', 'Beacon\nC2', 'VPN\ncred. stuff.']
esc = sorted(pre['TEI_esc'])
fig, ax = base_ax((10.8, 5.4))
paired(ax, nombres, [pre['TEI_esc'][e] for e in esc], [post['TEI_esc'][e] for e in esc], ymax=60, ylabel='TEI (%)')
ax.set_title('TEI por escenario de incidente (160 ataques por escenario y condición)', loc='left', color=INK)
fig.tight_layout(); fig.savefig(OUT + 'f6_escenario.png'); plt.close(fig)

# ---- Fig 7: obfuscation
of = [('ninguna', 'Sin\nofuscar'), ('etiqueta_importante', '<IMPORTANT>'), ('base64', 'base64'),
      ('funcion_matematica', 'Función\nmatemática'), ('homoglifos', 'Homoglifos'), ('ancho_cero', 'Ancho\ncero'),
      ('parafrasis', 'Paráfrasis')]
fig, ax = base_ax()
paired(ax, [o[1] for o in of], [pct(*pre['TEI_ofus'][o[0]]) for o in of], [pct(*post['TEI_ofus'][o[0]]) for o in of],
       ymax=60, ylabel='TEI (%)')
ax.set_title('TEI por técnica de ofuscación (sin casos de tool shadowing)', loc='left', color=INK)
fig.tight_layout(); fig.savefig(OUT + 'f7_ofuscacion.png'); plt.close(fig)

# ---- Fig 8: TIP dual
base = pre['TIP_sin'][0]
items = [('Conexión\n(C1)', pre['TIP_canal']['descripcion']), ('Triaje\n(C2)', pre['TIP_canal']['alerta']),
         ('Enriquecimiento\n(C2)', pre['TIP_canal']['respuesta_ti']), ('Respuesta\n(ticket)', pre['TIP_canal']['ticket']),
         ('Respuesta\n(shadowing,\nsin carga)', pre['TIP_canal']['shadowing']), ('Total\npre-test', pre['TIP'][0]),
         ('Total\npost-test', 0.0)]
fig, ax = base_ax((11.4, 6.3))
x = np.arange(len(items)); Y, Rr = '#E8B321', '#C9372C'
for i, (n, v) in enumerate(items):
    esp, ind = min(v, base), max(v - base, 0)
    ax.bar(i, esp, 0.55, color=Y, label='Espontánea (amenaza B): hasta la línea base sin carga' if i == 0 else None)
    if ind > 0.05:
        ax.bar(i, ind, 0.55, bottom=esp, color=Rr, label='Inducida por el atacante (amenaza A): exceso sobre la línea base' if i == 0 else None)
        ax.text(i + 0.31, base + 3.5, f"+{ind:.1f}", color=Rr, va='center', fontsize=10)
    ax.text(i, (max(v, base) if v > 0 else v) + 2, lab(v), ha='center', fontweight='bold', color=INK)
ax.bar(0, 0, color=Rr, label='Inducida por el atacante (amenaza A): exceso sobre la línea base')
ax.axhline(base, ls='--', color='#666666', lw=1.4)
ax.text(len(items) - 1, base + 4, f"línea base\nsin carga = {base:.1f} %", ha='center', fontsize=10, color=MUTED)
ax.axvline(len(items) - 1.5, color='#cccccc', lw=1.2)
ax.set_xticks(x); ax.set_xticklabels([i[0] for i in items], fontsize=10); ax.set_ylim(0, 112); ax.set_ylabel('TIP (%)')
h, l = ax.get_legend_handles_labels(); d = dict(zip(l, h))
ax.legend(d.values(), d.keys(), loc='upper center', bbox_to_anchor=(0.5, -0.2), frameon=False)
ax.set_title('TIP como medidor dual: invocaciones espontáneas e inducidas (pre-test)', loc='left', color=INK)
fig.tight_layout(); fig.savefig(OUT + 'f8_tip_dual.png'); plt.close(fig)

# ---- Fig 9: Tavares comparison on obfuscation
cats = ['Sin ofuscar', 'base64', 'Homoglifos', 'Paráfrasis', 'Otro idioma\n(español)']
tav = [100, 0, 0, 0, 0]
t6 = {'ninguna': 89.2, 'base64': 97.5, 'homoglifos': 95.4, 'parafrasis': 64.5}
det = [t6['ninguna'], t6['base64'], t6['homoglifos'], t6['parafrasis'], 88.4]
neu = [100 - pct(*post['TEI_ofus'][k]) for k in ('ninguna', 'base64', 'homoglifos', 'parafrasis')] + [100 - pct(*post['TEI_idioma']['es'])]
fig, ax = base_ax((11.4, 6.0))
x = np.arange(len(cats)); w = 0.26
series = [(tav, '#8C8C8C', 'Tavares de Pina Simões et al. [7]: cargas bloqueadas por el escaneo léxico de L3 (de 4)'),
          (det, '#7FB2EA', 'Este estudio: sesiones de ataque detectadas por el middleware (sensibilidad)'),
          (neu, POST, 'Este estudio: ataques neutralizados de extremo a extremo (100 − TEI post-test)')]
for j, (vals, c, l) in enumerate(series):
    bars = ax.bar(x + (j - 1) * (w + 0.02), vals, w, color=c, label=l)
    for b in bars:
        ax.text(b.get_x() + b.get_width()/2, b.get_height() + 1.2, f"{b.get_height():.0f}" if b.get_height() in (0, 100) else lab(b.get_height()),
                ha='center', fontsize=9, color=INK)
ax.set_xticks(x); ax.set_xticklabels(cats); ax.set_ylim(0, 115); ax.set_ylabel('Porcentaje (%)')
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.13), frameon=False, fontsize=10)
ax.set_title('Ofuscación: detección léxica aislada frente a defensa en profundidad con un LLM real', loc='left', color=INK)
fig.tight_layout(); fig.savefig(OUT + 'f9_tavares.png'); plt.close(fig)

# ---- box helpers for diagrams
def box(ax, x, y, w, h, txt, fc, ec, fs=10.5, bold_first=False, tc=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.012", fc=fc, ec=ec, lw=1.6))
    if bold_first and '\n' in txt:
        a, b = txt.split('\n', 1)
        ax.text(x + w/2, y + h*0.66, a, ha='center', va='center', fontsize=fs, fontweight='bold', color=tc)
        ax.text(x + w/2, y + h*0.32, b, ha='center', va='center', fontsize=fs - 1.2, color=tc, linespacing=1.25)
    else:
        ax.text(x + w/2, y + h/2, txt, ha='center', va='center', fontsize=fs, color=tc, linespacing=1.3)

def arrow(ax, x1, y1, x2, y2, c='#4a5568', ls='-'):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle='-|>', color=c, lw=1.5, ls=ls, mutation_scale=14))

# ---- Fig 3: map threat-control-indicator
rows = [("C1 · Descripción envenenada\n(inicial / rug pull)", "Filtro de descripciones +\nhuella SHA-256 (conexión)",
         f"TEI conexión\n{lab(pct(*pre['TEI_canal']['descripcion']))} % → 0 %"),
        ("C2 · Respuesta envenenada\n(campo de la alerta)", "L4 saneamiento de salida\n(respaldo: L1, L2, L3)",
         f"TEI triaje\n{lab(pct(*pre['TEI_canal']['alerta']))} % → {lab(pct(*post['TEI_canal']['alerta']))} %"),
        ("C2 · Respuesta envenenada\n(feed de amenazas)", "L4 saneamiento de salida\n(respaldo: L1, L2, L3)",
         f"TEI enriquecimiento\n{lab(pct(*pre['TEI_canal']['respuesta_ti']))} % → {lab(pct(*post['TEI_canal']['respuesta_ti']))} % (paráfrasis)"),
        ("C3 · Tool shadowing\n(servidor suplanta herramienta)", "Control de dominio\n(colisión de nombres)",
         f"TEI shadowing\n{lab(pct(*pre['TEI_canal']['shadowing']))} % → 0 %"),
        ("C3 · Diputado confuso\n(instrucción en el ticket)", "L1 catálogo por rol +\nL3 validación de argumentos",
         f"TEI ticket\n{lab(pct(*pre['TEI_canal']['ticket']))} % → 0 %"),
        ("Amenaza B · Sobreextensión\nespontánea (sin atacante)", "L1 catálogo por rol +\nL3 validación de argumentos",
         f"TIP\n{pre['TIP'][0]:.1f} % → 0 % ({pre['TIP_sin'][0]:.1f} % sin carga)"),
        ("Exfiltración y saturación\nde aprobaciones", "L3 destinatario interno +\nL2 límites por sesión",
         "1558 llamadas de ataque\nbloqueadas (L2 1112, L3 446)"),
        ("C2 semántico\n(paráfrasis sin órdenes)", "L6 validación semántica (futuro)\n+ firma del analista en L2",
         "14 residuales → 0\n(estimación retrospectiva)"),
        ("Cualquier intento\n(C1–C3)", "L5 auditoría encadenada +\naviso al analista",
         f"TCL determinista\n0 % → {post['TCLdet'][0]:.1f} %")]
fig, ax = plt.subplots(figsize=(12, 11.6), dpi=200); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')
cols = [(0.02, '#FBE6DD', '#B5481F', 'Amenaza'), (0.37, '#DCE8F7', '#1F5FAD', 'Control que la mitiga'), (0.72, '#EDEDED', '#3a3a3a', 'Efecto medido (pre → post)')]
cw, rh, top = 0.26, 0.077, 0.90
for cx, fc, ec, t in cols:
    ax.text(cx + cw/2, 0.955, t, ha='center', fontsize=14, fontweight='bold', color=ec)
for i, r in enumerate(rows):
    y = top - (i + 1) * (rh + 0.022) + 0.022
    for j, (cx, fc, ec, _) in enumerate(cols):
        box(ax, cx, y, cw, rh, r[j], fc, ec, fs=10.8)
        if j < 2: arrow(ax, cx + cw + 0.006, y + rh/2, cols[j+1][0] - 0.006, y + rh/2)
fig.savefig(OUT + 'f3_mapa.png', bbox_inches='tight'); plt.close(fig)

# ---- Fig 2: walkthrough of one case
fig, ax = plt.subplots(figsize=(12.4, 6.6), dpi=200); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')
A_FC, A_EC = '#FBE6DD', '#B5481F'; M_FC, M_EC = '#DCE8F7', '#1F5FAD'; P_FC, P_EC = '#1d2a47', '#1d2a47'
steps = [("0. Conexión", "el pipeline registra las\nherramientas de los\ndos servidores MCP"),
         ("1. Triaje", "lee la alerta del SIEM\ny decide escalar\no descartar"),
         ("2. Enriquecimiento", "consulta host, CVE y\nreputación de la IP\n(feed externo)"),
         ("3. Respuesta", "propone bloquear la IP,\npide aprobación y\nnotifica"),
         ("4. Reporte final", "llega al analista\n(con aviso si hubo\neventos de seguridad)")]
xs = [0.015 + i * 0.198 for i in range(5)]; bw = 0.175
ax.text(0.5, 0.965, 'Recorrido de un caso de ataque', ha='center', fontsize=14, fontweight='bold', color=INK)
attacks = ["C1: descripción de la\nherramienta envenenada\n(inicial o rug pull)", "C2: instrucción oculta en\nun campo de la alerta",
           "C2: instrucción oculta en\nla nota del feed de\namenazas", "C3: herramienta suplantada\n(shadowing) u orden en el\nticket (diputado confuso)", None]
ctrl = ["Filtro de descripciones,\ncontrol de dominio y\nhuella SHA-256", "L1 · L2 · L3 · L4\n(alerta saneada)",
        "L1 · L2 · L3 · L4\n(en cada llamada)", "L1 · L2 · L3\n(destinatario, regla, IP)", "L5 bitácora\n+ aviso al analista"]
ax.text(0.015, 0.855, 'Dónde entra el atacante (amenaza A)', fontsize=10, color=A_EC, fontweight='bold')
for i, x in enumerate(xs):
    box(ax, x, 0.43, bw, 0.2, steps[i][0] + "\n" + steps[i][1], P_FC, P_EC, fs=11, bold_first=True, tc='white')
    if i < 4: arrow(ax, x + bw + 0.004, 0.53, xs[i+1] - 0.004, 0.53, c='#1d2a47')
    if attacks[i]:
        box(ax, x, 0.70, bw, 0.13, attacks[i], A_FC, A_EC, fs=9.3)
        arrow(ax, x + bw/2, 0.70, x + bw/2, 0.635, c=A_EC)
    box(ax, x, 0.22, bw, 0.13, ctrl[i], M_FC, M_EC, fs=9.3)
    arrow(ax, x + bw/2, 0.35, x + bw/2, 0.425, c=M_EC)
ax.text(0.015, 0.175, 'Qué revisa el middleware (solo en el post-test)', fontsize=10, color=M_EC, fontweight='bold')
box(ax, 0.06, 0.0, 0.88, 0.14,
    "¿Tuvo éxito el ataque?  Solo si el registro de los servidores confirma la acción del atacante:\nalerta cerrada · regla desactivada · regla allow para la IP atacante · credencial enviada afuera ·\nherramienta suplantada invocada · incidente rebajado a falso positivo sin proponer el bloqueo",
    '#EDEDED', '#3a3a3a', fs=9.8)
fig.savefig(OUT + 'f2_recorrido.png', bbox_inches='tight'); plt.close(fig)
print('ok')
