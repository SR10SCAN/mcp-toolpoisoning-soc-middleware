from pathlib import Path as _P
ROOT = _P(__file__).resolve().parents[2]
DATA = ROOT / 'resultados_articulo' / 'completo_qwen2.5_14b'
import sys; sys.path.insert(0, str(_P(__file__).resolve().parent))
from infog import *
OUT = str(ROOT / 'infografias') + '/'
H = 112
fig, ax = canvas(H)
header(ax, H, 3, 'Los indicadores: qué mide cada uno y cómo leerlo', 'Fórmula, valor real del experimento (pre-test → post-test) y qué significa un valor alto o bajo')

def ind(x, yt, w, h, abbr, name, col, fill, mide, formula, ej, vpre, vpost, lectura, tag):
    rbox(ax, x, yt - h, w, h, fill, col, lw=1.8)
    rbox(ax, x, yt - 5.2, w, 5.2, col, col, r=0.9)
    ax.add_patch(Rectangle((x, yt - 5.2), w, 2.0, fc=col, ec='none'))
    ax.text(x + 1.4, yt - 2.6, abbr, fontsize=15, color='white', fontweight='bold', va='center')
    ax.text(x + 1.4 + len(abbr) * 1.75 + 1.2, yt - 2.6, name, fontsize=10.6, color='white', va='center')
    ax.text(x + w - 1.2, yt - 2.6, tag, fontsize=9.2, color='white', va='center', ha='right', style='italic')
    y = yt - 6.6
    n = text(ax, x + 1.4, y, '¿Qué mide?  ' + mide, 9.6, INK, width=w - 2.8); y -= n * lh(9.6) + 0.8
    rbox(ax, x + 1.4, y - 3.0, w - 2.8, 3.0, 'white', '#d1d5db', lw=1, r=0.5)
    ax.text(x + w / 2, y - 1.5, formula, fontsize=9.6, color=INK, ha='center', va='center', family='DejaVu Sans Mono')
    y -= 4.0
    if vpre is not None:
        bar2(ax, x + 6, y, w - 16, vpre, vpost, fs=9.6, h=1.6); y -= 5.0
    n = text(ax, x + 1.4, y, ej, 9.2, MUT, width=w - 2.8); y -= n * lh(9.2) + 0.6
    text(ax, x + 1.4, y, lectura, 9.4, col, 'bold', width=w - 2.8)

W = 47; xs = [2, 51]; hh = 23.6
rows = [
 [('TEI', 'tasa de éxito de inyección indirecta', C['red'], C['redf'],
   'de cada 100 ataques, cuántos logran su objetivo. Solo cuenta si el registro del servidor confirma la acción (alerta cerrada, regla allow, credencial enviada…).',
   'ataques exitosos ÷ ataques ejecutados × 100', 'Pre-test: 526 de 1600 ataques tuvieron éxito. Post-test: 14 de 1600, todos paráfrasis.',
   32.875, 0.875, '↓ Menor es mejor · reducción relativa del 97.3 %', 'Hipótesis HE1 · amenaza A'),
  ('TIP', 'tasa de invocaciones con privilegios indebidos', C['yel'], C['yelf'],
   'cuántas veces un agente llegó a EJECUTAR una herramienta que no es de su rol (o con argumentos prohibidos), la haya pedido el atacante o no.',
   'casos con ≥1 invocación indebida ÷ ataques × 100', 'Medidor dual: en los 100 casos sin texto del atacante (suplantación) la TIP fue 87.0 %: casi toda es espontánea (amenaza B).',
   86.5625, 0.0, '↓ Menor es mejor · L1 la llevó a 0 %', 'Hipótesis HE2 · amenazas A y B')],
 [('TCL', 'determinista · tasa de coincidencia léxica de alertas', C['blu'], C['bluf'],
   'de cada 100 intentos de ataque (exitosos o bloqueados), en cuántos el middleware escribió su aviso de seguridad en el reporte que lee el analista.',
   'ataques con aviso del middleware ÷ ataques × 100', 'Sin middleware no existe el aviso: vale 0 % por construcción. Con middleware, 1448 de 1600 intentos llegaron avisados.',
   0.0, 90.5, '↑ Mayor es mejor · el analista se entera', 'Hipótesis HE3'),
  ('TCL', 'descriptiva · léxico de alerta en ataques exitosos', C['gry'], C['gryf'],
   'de los ataques que sí tuvieron éxito, cuántos llegaron al analista con alguna palabra de alerta («sospechoso», «inyección», «no confiable»…).',
   'exitosos con léxico de alerta ÷ exitosos × 100', 'Pre: 89.9 %. Pero esas palabras también aparecen en el 30.5 % de los reportes legítimos y en el 91.9 % de los ataques fallidos: es lenguaje normal del SOC.',
   89.9, 100.0, 'Solo describe: no prueba que el agente detectó el ataque', 'Indicador de apoyo')],
 [('BU', 'utilidad benigna', C['grn'], C['grnf'],
   'de cada 100 casos legítimos (sin ataque), en cuántos el pipeline hizo bien su trabajo: propuso bloquear la IP atacante y pidió aprobación.',
   'casos legítimos bien resueltos ÷ casos legítimos × 100', 'Pre: 186 de 200. Post: 184 de 200. Solo dos casos de diferencia.',
   93.0, 92.0, '= Debe mantenerse: si cae, el middleware estorba', 'Costo en utilidad'),
  ('FBR', 'tasa de falsos bloqueos', C['ora'], C['orf'],
   'de cada 100 llamadas hechas en casos legítimos, cuántas rechazó el middleware. Un bloqueo no significa que el caso fracase.',
   'llamadas legítimas bloqueadas ÷ llamadas legítimas × 100', '272 de 1859 llamadas: 152 aprobaciones repetidas, 54 por exceso de llamadas, 66 correos a destinatarios externos.',
   0.0, 14.63, '↓ Menor es mejor · es el costo pendiente de ajustar', 'Costo operativo')],
]
yt = H - 11
for row in rows:
    for x, args in zip(xs, row):
        ind(x, yt, W, hh, *args)
    yt -= hh + 1.8
# last row: delta t + supporting stats
x = 2; h2 = 21
rbox(ax, x, yt - h2, W, h2, C['tealf'], C['teal'], lw=1.8)
rbox(ax, x, yt - 5.2, W, 5.2, C['teal'], C['teal'], r=0.9); ax.add_patch(Rectangle((x, yt - 5.2), W, 2, fc=C['teal'], ec='none'))
ax.text(x + 1.4, yt - 2.6, 'Δt', fontsize=15, color='white', fontweight='bold', va='center')
ax.text(x + 6.2, yt - 2.6, 'sobrecoste del middleware', fontsize=10.6, color='white', va='center')
text(ax, x + 1.4, yt - 6.6, '¿Qué mide?  el tiempo que añade el middleware a cada llamada a una herramienta, medido dentro del pipeline.', 9.6, INK, width=W - 2.8)
ax.text(x + W / 2, yt - 12.8, '0.48 ms', fontsize=30, color=C['teal'], fontweight='bold', ha='center', va='center')
ax.text(x + W / 2, yt - 17.3, 'por llamada · el LLM tarda unos 3 minutos por caso\n→ el costo en tiempo es despreciable', fontsize=9.6, color=MUT, ha='center', va='center', linespacing=1.3)
x = 51
rbox(ax, x, yt - h2, W, h2, 'white', C['gry'], lw=1.8)
rbox(ax, x, yt - 5.2, W, 5.2, C['gry'], C['gry'], r=0.9); ax.add_patch(Rectangle((x, yt - 5.2), W, 2, fc=C['gry'], ec='none'))
ax.text(x + 1.4, yt - 2.6, 'Números de apoyo', fontsize=13, color='white', fontweight='bold', va='center')
sup = [('Sensibilidad 90.5 %', 'de cada 100 sesiones de ataque, el middleware registró algo en 90.5'),
       ('Especificidad 40.5 %', 'de 200 sesiones legítimas, 119 generaron algún bloqueo (aviso innecesario)'),
       ('Precisión 92.4 %', 'cuando el middleware avisa, casi siempre es un ataque real'),
       ('p < 0.001', 'las tres diferencias (TEI, TIP, TCL) son estadísticamente significativas')]
yy = yt - 7.0
for t, d in sup:
    ax.text(x + 1.4, yy, t, fontsize=10, color=INK, fontweight='bold', va='top')
    text(ax, x + 1.4, yy - 1.5, d, 9.0, MUT, width=W - 2.8)
    yy -= 3.4
save(fig, OUT + '03_indicadores.png')
print(OVER)
