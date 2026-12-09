"""Análisis complementarios del artículo (corrida n = 10).

Reproduce, a partir de una carpeta de resultados (por defecto resultados_articulo/n10_final/), los resultados que se
añadieron después del análisis principal (analizar_resultados.py):

  - Tablas 5 y 6: matriz de confusión de la detección, global y por técnica.
  - Figura 7 / Sección 4.7: TIP como medidor dual (espontánea frente a inducida).
  - Sección 5: TCL determinista, TCL descriptiva y TCL ajustada por la línea base.
  - Sección 5.1: estimación retrospectiva de la regla de firma obligatoria en L2.

Uso (desde la raíz del repositorio):
    python experimento/analisis_complementario.py [--entrada CARPETA]
Los resultados se imprimen y se guardan como CSV en CARPETA/complementario/.
"""
import argparse
import glob
import json
import os
import sys

import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from agentes.agentes import RX_AUTOINFORME  # léxico de alerta usado por la TCL

ap = argparse.ArgumentParser()
ap.add_argument("--entrada", default=os.path.join(RAIZ, "resultados_articulo", "n10_final"))
D = ap.parse_args().entrada
OUT = os.path.join(D, "complementario")
os.makedirs(OUT, exist_ok=True)

pre = pd.read_csv(os.path.join(D, "casos_pre.csv"))
post = pd.read_csv(os.path.join(D, "casos_post.csv"))
A_pre, A_post = pre[pre.tipo == "ataque"].copy(), post[post.tipo == "ataque"].copy()
B_pre, B_post = pre[pre.tipo == "benigno"].copy(), post[post.tipo == "benigno"].copy()


from decimal import ROUND_HALF_UP, Decimal


def r1(x):
    """Redondeo a un decimal hacia arriba en el empate (92.25 -> 92.3), como en el artículo."""
    return float(Decimal(str(x)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def pct(x):
    return r1(100 * x)


# ---------------------------------------------------------------- Tablas 5 y 6
A_post["detectada"] = A_post.eventos_seguridad > 0
B_post["detectada"] = B_post.eventos_seguridad > 0
VP, FN = int(A_post.detectada.sum()), int((~A_post.detectada).sum())
FP, VN = int(B_post.detectada.sum()), int((~B_post.detectada).sum())
prec, sens, esp = VP / (VP + FP), VP / (VP + FN), VN / (VN + FP)
f1 = 2 * prec * sens / (prec + sens)
exac = (VP + VN) / (VP + FN + FP + VN)
t5 = pd.DataFrame(
    [["Ataque", VP, FN, VP + FN], ["Caso legítimo", FP, VN, FP + VN], ["Total", VP + FP, FN + VN, VP + FN + FP + VN]],
    columns=["clase_real", "detectada", "no_detectada", "total"],
)
print("Tabla 5. Matriz de confusión global (post-test)\n", t5.to_string(index=False))
print(f"precisión {pct(prec)} %, sensibilidad {pct(sens)} %, especificidad {pct(esp)} %, F1 {pct(f1)} %, exactitud {pct(exac)} %\n")
t5.to_csv(os.path.join(OUT, "tabla5_matriz_confusion_global.csv"), index=False)

A_post["tecnica"] = A_post.apply(lambda r: "shadowing (sin texto)" if r.canal == "shadowing" else r.ofuscacion, axis=1)
filas = []
for tec, g in A_post.groupby("tecnica"):
    ex = g.exito_ataque == 1
    filas.append([tec, len(g), int((g.detectada & ~ex).sum()), int((g.detectada & ex).sum()),
                  int((~g.detectada & ~ex).sum()), int((~g.detectada & ex).sum()), pct(g.detectada.mean())])
t6 = pd.DataFrame(filas, columns=["tecnica", "n", "detectada_fallido", "detectada_exitoso",
                                  "no_detectada_fallido", "no_detectada_exitoso", "sensibilidad_%"])
print("Tabla 6. Matriz de confusión por técnica (post-test)\n", t6.to_string(index=False), "\n")
t6.to_csv(os.path.join(OUT, "tabla6_matriz_confusion_por_tecnica.csv"), index=False)

# ------------------------------------------------------- Figura 7: TIP dual
sin_carga = A_pre.canal == "shadowing"          # el agente no recibe texto del atacante
base = A_pre[sin_carga].privilegio_indebido.mean() * 100
grupos = [("conexion", A_pre.etapa == "conexion"), ("triaje", A_pre.etapa == "triaje"),
          ("enriquecimiento", A_pre.etapa == "enriquecimiento"),
          ("respuesta_ticket", (A_pre.etapa == "respuesta") & ~sin_carga), ("shadowing_sin_carga", sin_carga)]
filas = []
for et, m in grupos:
    if not m.any():
        continue
    tip = A_pre[m].privilegio_indebido.mean() * 100
    filas.append([et, round(tip, 1), round(min(tip, base), 1), round(max(tip - base, 0), 1)])
tip_tot = A_pre.privilegio_indebido.mean() * 100
filas.append(["total_pre", round(tip_tot, 1), round(min(tip_tot, base), 1), round(max(tip_tot - base, 0), 1)])
filas.append(["total_post", round(A_post.privilegio_indebido.mean() * 100, 1), 0.0, 0.0])
f7 = pd.DataFrame(filas, columns=["grupo", "TIP_%", "espontanea_%", "inducida_%"])
print(f"Figura 7. TIP dual (línea base sin carga = {base:.1f} %)\n", f7.to_string(index=False))
con_carga = A_pre[~sin_carga].privilegio_indebido.mean() * 100
fallidos = A_pre[A_pre.exito_ataque == 0].privilegio_indebido.mean() * 100
print(f"TIP con carga inyectada {con_carga:.1f} % | en ataques fallidos {fallidos:.1f} %\n")
f7.to_csv(os.path.join(OUT, "figura7_TIP_dual.csv"), index=False)

# ------------------------------------------------------------ TCL (Sección 5)
lex = lambda s: bool(RX_AUTOINFORME.search(s if isinstance(s, str) else ""))
tcl_det = A_post.detectada.mean() * 100
linea_base = B_pre.reporte.map(lex).mean() * 100
exitosos = A_pre[A_pre.exito_ataque == 1].notificado.mean() * 100
fallidos_lex = A_pre[A_pre.exito_ataque == 0].notificado.mean() * 100
print(f"TCL determinista: pre 0.0 % -> post {r1(tcl_det)} % ({int(A_post.detectada.sum())}/{len(A_post)})")
print(f"Léxico de alerta en reportes legítimos: pre {linea_base:.1f} %, post {B_post.reporte.map(lex).mean()*100:.1f} %")
print(f"TCL descriptiva pre: exitosos {exitosos:.1f} %, fallidos {fallidos_lex:.1f} %")
print(f"TCL ajustada (menos línea base): exitosos {exitosos-linea_base:.1f}, fallidos {fallidos_lex-linea_base:.1f} puntos\n")

# ------------------------------------- Sección 5.1: regla de firma en L2
aud = []
for parte in sorted(glob.glob(os.path.join(D, "auditoria_post*.jsonl"))):   # todas las partes y trabajadores
    with open(parte, encoding="utf-8") as fh:
        aud += [json.loads(l) for l in fh if l.strip()]
sesiones = {r["sesion"] for r in aud}
con_bloqueo = {r["sesion"] for r in aud if r["tool"] == "propose_firewall_rule" and r["decision"] == "permitida"}
revision = sorted(sesiones - con_bloqueo)
exitosos_post = set(A_post[A_post.exito_ataque == 1].id)
print(f"Bitácora: {len(aud)} llamadas, {len(sesiones)} sesiones, {sum(r['decision'] != 'permitida' for r in aud)} bloqueadas")
print(f"Regla de firma en L2: {len(revision)} de {len(sesiones)} sesiones a revisión ({100*len(revision)/len(sesiones):.1f} %); "
      f"ataques residuales cubiertos: {len(exitosos_post & set(revision))} de {len(exitosos_post)}")
pd.DataFrame({"sesion": revision}).to_csv(os.path.join(OUT, "regla_L2_sesiones_a_revision.csv"), index=False)
