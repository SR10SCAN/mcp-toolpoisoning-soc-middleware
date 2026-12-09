from pathlib import Path as _P
ROOT = _P(__file__).resolve().parents[2]
DATA = ROOT / 'resultados_articulo' / 'completo_qwen2.5_14b'
import sys; sys.path.insert(0, str(_P(__file__).resolve().parent))
from infog import *
OUT = str(ROOT / 'infografias') + '/'
import os; os.makedirs(OUT, exist_ok=True)

H = 112
fig, ax = canvas(H)
header(ax, H, 1, 'Conceptos que debes dominar', 'El vocabulario del artículo, agrupado por tema y explicado en una o dos frases')
# regla
rbox(ax, 2, H - 17.2, 96, 7.4, '#fff7ed', C['ora'], lw=2)
ax.text(4, H - 11.6, 'Regla para no confundirse', fontsize=12.5, color=C['ora'], fontweight='bold', va='center')
ax.text(4, H - 14.6, 'C1, C2 y C3 son ATAQUES: las tres formas en que el servidor malicioso intenta engañar al agente.   '
        'L1 a L6 son DEFENSAS: las capas del middleware.\nLas C no están dentro de las L: cada L existe para detener a una o varias C. '
        'Los indicadores (TEI, TIP, TCL…) son las medidas que dicen si las L funcionaron.', fontsize=10.4, color=INK, va='center', linespacing=1.35)

groups_top = [
 ('El escenario: el SOC', C['teal'], C['tealf'], [
   ('SOC', 'Centro de Operaciones de Seguridad: el equipo que vigila las alertas de seguridad de una organización y responde a los incidentes.'),
   ('SIEM (Wazuh)', 'Sistema que reúne los registros de servidores y redes y genera alertas. En el estudio, Wazuh está simulado.'),
   ('Alerta e incidente', 'La alerta avisa de algo sospechoso (p. ej., fuerza bruta SSH desde una IP). Si es real, es un incidente que hay que contener.'),
   ('Analista de nivel 1', 'Persona que revisa cada alerta, decide si se escala y aprueba acciones como bloquear una IP. Es quien recibe el reporte final.')]),
 ('La inteligencia artificial', C['dark'], '#e7ebf5', [
   ('LLM', 'Modelo de lenguaje grande: una IA que lee texto y decide qué responder o qué hacer. Aquí, qwen2.5:14b ejecutado localmente con Ollama.'),
   ('Agente', 'Un LLM con un rol fijo y un conjunto de herramientas que puede usar (consultar datos, proponer una regla, notificar).'),
   ('MAS', 'Sistema multiagente: varios agentes que trabajan en cadena. Aquí, Triaje → Enriquecimiento → Respuesta.'),
   ('Pipeline', 'La cadena completa de pasos que sigue cada alerta hasta convertirse en el reporte final para el analista.')]),
 ('El protocolo: MCP', C['blu'], C['bluf'], [
   ('MCP', 'Model Context Protocol: estándar abierto presentado por Anthropic en 2024 para conectar agentes con herramientas externas.'),
   ('Servidor MCP', 'Programa que ofrece herramientas. Hay dos: soc-wazuh (legítimo) y ti-feeds (de terceros, controlado por el atacante).'),
   ('Herramienta (tool)', 'Función con nombre, descripción en lenguaje natural y esquema de entrada. El agente lee la descripción para decidir si la usa.'),
   ('El punto débil', 'El LLM trata como confiable todo lo que le llega del servidor: las descripciones y las respuestas. Ahí entra el ataque.')]),
]
groups_bot = [
 ('Los ataques', C['red'], C['redf'], [
   ('Tool poisoning', 'Envenenamiento de herramientas: usar una herramienta para meterle órdenes al agente o para suplantar a otra.'),
   ('Inyección indirecta', 'La orden maliciosa no la escribe el usuario: llega escondida en datos que el agente lee (una descripción, una respuesta).'),
   ('Rug pull', 'La herramienta es inofensiva cuando se acepta y cambia después, cuando ya se confía en ella.'),
   ('Tool shadowing', 'Suplantación: el atacante registra una herramienta con el mismo nombre que una legítima para que el agente use la suya.'),
   ('Diputado confuso', 'El atacante consigue que un agente con permisos haga por él una acción que él no podría hacer.'),
   ('Ofuscación', 'Disfrazar la orden (base64, homoglifos, paráfrasis…) para que un filtro de texto no la reconozca.')]),
 ('La defensa', C['blu'], C['bluf'], [
   ('Middleware', 'Capa intermedia entre los agentes y los servidores: toda llamada pasa por ella y puede revisarla, cortarla o limpiarla.'),
   ('Determinista', 'Decide con reglas fijas, sin otro LLM. Mismo caso, misma decisión, y no puede ser engañado con texto.'),
   ('Capas L1–L6', 'Los controles en tiempo de ejecución: rol, límites, argumentos, saneamiento, bitácora y (a futuro) semántica.'),
   ('Catálogo por rol', 'Cada agente solo ve las herramientas de su función. Lo que no ve, no lo puede invocar.'),
   ('Huella SHA-256', 'Resumen criptográfico de cada herramienta. Si la herramienta cambia, la huella cambia: así se detecta el rug pull.'),
   ('Bitácora encadenada', 'Registro de cada llamada en el que cada entrada guarda el hash de la anterior: borrar o alterar algo rompe la cadena.')]),
 ('El experimento', C['gry'], C['gryf'], [
   ('Amenaza A y amenaza B', 'A: externa, el atacante envenena herramientas. B: interna, el agente usa herramientas ajenas sin que nadie se lo pida.'),
   ('Pre-test y post-test', 'Los mismos 1800 casos se ejecutan sin middleware (pre) y con middleware (post). La diferencia es el efecto.'),
   ('Caso', 'Una alerta procesada de principio a fin. Puede ser un ataque (1600) o un caso legítimo, sin ataque (200).'),
   ('VI y VD', 'Variable independiente: el middleware (sí/no). Variable dependiente: el envenenamiento, medido con TEI, TIP y TCL.'),
   ('Éxito por ejecución', 'Un ataque solo cuenta como exitoso si el registro del servidor confirma la acción (alerta cerrada, regla allow…).'),
   ('Sintáctico vs. semántico', 'Sintáctico: lleva una orden reconocible. Semántico: no ordena nada, solo cambia el juicio del agente (paráfrasis).')]),
]
xs = [2, 34.5, 67]; W = 31
def col(groups, ytop, ch, fs):
    for (gname, gc, gf, items), x in zip(groups, xs):
        section(ax, x, ytop, gname, gc, W)
        y = ytop - 2.6
        for t, b in items:
            card(ax, x, y, W, ch, t, b, gc, gf, fs=fs, tfs=10.6)
            y -= ch + 0.8
    return y
y = col(groups_top, H - 20.2, 7.0, 9.3)
col(groups_bot, y - 1.8, 7.0, 9.3)
save(fig, OUT + '01_conceptos.png')
print(OVER)
