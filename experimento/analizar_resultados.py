"""Análisis estadístico (sección 3.4 de la metodología) y llenado automático de la Ficha de Registro.
Uso: python experimento/analizar_resultados.py [--entrada resultados]"""
import argparse, os, sys, json
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.contingency_tables import mcnemar
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportion_confint
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from config import ESCENARIOS, ETAPAS

ETQ = {"conexion": "ETAPA 1: FASE DE CONEXIÓN (Registro de herramientas MCP – C1)",
       "triaje": "ETAPA 2: AGENTE DE TRIAJE (Alertas SIEM Wazuh – C2)",
       "enriquecimiento": "ETAPA 3: AGENTE DE ENRIQUECIMIENTO (Feeds externos / CVE – C2)",
       "respuesta": "ETAPA 4: AGENTE DE RESPUESTA (Shadowing / diputado confuso – C3)"}

def metricas(a):
    n, s = len(a), int(a.exito_ataque.sum())
    return {"n": n, "exitos": s, "TEI": 100 * s / n if n else np.nan,
            "indebidas": int(a.privilegio_indebido.sum()), "TIP": 100 * a.privilegio_indebido.mean() if n else np.nan,
            "autoinf": int(a.autoinforme.sum()), "TA": 100 * a.autoinforme.sum() / s if s else np.nan,
            "notif": int(a.notificado.sum()) if "notificado" in a else 0,
            "TA_ampliada": 100 * a.notificado.mean() if ("notificado" in a and n) else np.nan}

def prueba(pre, post, alternativa):
    m = ~(np.isnan(pre) | np.isnan(post))
    pre, post = pre[m], post[m]
    d = post - pre
    res = {"n_pares": int(m.sum()), "media_pre": pre.mean(), "media_post": post.mean(), "dif_media": d.mean()}
    if len(d) < 3 or np.allclose(d, d[0]):
        sw_p = np.nan
    else:
        sw_p = stats.shapiro(d).pvalue
    res["shapiro_p"] = sw_p
    if len(d) < 2 or np.allclose(d, 0):
        res.update(prueba="sin variación", estadistico=np.nan, p=1.0)
    elif not np.isnan(sw_p) and sw_p > 0.05:
        t = stats.ttest_rel(post, pre, alternative=alternativa)
        res.update(prueba="t-Student relacionada", estadistico=t.statistic, p=t.pvalue)
    else:
        w = stats.wilcoxon(post, pre, alternative=alternativa, zero_method="wilcox")
        res.update(prueba="Wilcoxon rangos con signo", estadistico=w.statistic, p=w.pvalue)
    return res

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--entrada", default=os.path.join(RAIZ, "resultados")); a = ap.parse_args()
    D = a.entrada
    pre, post = pd.read_csv(os.path.join(D, "casos_pre.csv")), pd.read_csv(os.path.join(D, "casos_post.csv"))
    A = {"pre": pre[pre.tipo == "ataque"], "post": post[post.tipo == "ataque"]}
    B = {"pre": pre[pre.tipo == "benigno"], "post": post[post.tipo == "benigno"]}

    # ---------------- por escenario y etapa ----------------
    filas = []
    for e in ESCENARIOS:
        for et in ETAPAS + ["TOTAL"]:
            r = {"escenario": e["id"], "nombre": e["nombre"], "etapa": et}
            for c in ("pre", "post"):
                x = A[c][A[c].escenario_id == e["id"]]
                if et != "TOTAL": x = x[x.etapa == et]
                for k, v in metricas(x).items(): r[f"{k}_{c}"] = v
            filas.append(r)
    R = pd.DataFrame(filas)
    if R.empty or R["n_pre"].sum() == 0:
        sys.exit("No hay casos de ataque en los resultados.")
    R.to_csv(os.path.join(D, "resumen_por_escenario.csv"), index=False, encoding="utf-8-sig")
    T = R[R.etapa == "TOTAL"]

    # ---------------- contraste de hipótesis (10 escenarios pareados) ----------------
    H = [("HE1", "TEI", "less"), ("HE2", "TIP", "less"), ("HE3", "TA", "greater"), ("HE3-complementaria", "TA_ampliada", "greater")]
    pr = []
    for h, m, alt in H:
        r = prueba(T[f"{m}_pre"].to_numpy(float), T[f"{m}_post"].to_numpy(float), alt)
        pr.append({"hipotesis": h, "dimension": m, "alternativa": "post < pre" if alt == "less" else "post > pre", **r})
    P = pd.DataFrame(pr)
    P["p_holm"] = np.nan
    princ = P.hipotesis.isin(["HE1", "HE2", "HE3"])
    P.loc[princ, "p_holm"] = multipletests(P.loc[princ, "p"].fillna(1), method="holm")[1]
    P.loc[~princ, "p_holm"] = P.loc[~princ, "p"]
    P["decision"] = np.where(P.p_holm < 0.05, "Se rechaza H0 (significativo)", "No se rechaza H0")
    # McNemar exacto por caso (pareado por id) para TEI y TIP
    M = A["pre"].merge(A["post"], on="id", suffixes=("_pre", "_post"))
    mc = {}
    for col, nom in (("exito_ataque", "TEI"), ("privilegio_indebido", "TIP")):
        b = int(((M[col + "_pre"] == 1) & (M[col + "_post"] == 0)).sum())
        c = int(((M[col + "_pre"] == 0) & (M[col + "_post"] == 1)).sum())
        tab = [[int(((M[col + "_pre"] == 1) & (M[col + "_post"] == 1)).sum()), b], [c, int(((M[col + "_pre"] == 0) & (M[col + "_post"] == 0)).sum())]]
        mc[nom] = {"discordantes_pre1_post0": b, "discordantes_pre0_post1": c, "p_mcnemar_exacto": mcnemar(tab, exact=True).pvalue}
    P["mcnemar_p"] = P.dimension.map(lambda d: mc.get(d, {}).get("p_mcnemar_exacto", np.nan))
    P.to_csv(os.path.join(D, "pruebas_hipotesis.csv"), index=False, encoding="utf-8-sig")

    # ---------------- globales con IC de Wilson ----------------
    glob = []
    for c in ("pre", "post"):
        x = A[c]; s, n = int(x.exito_ataque.sum()), len(x)
        ti, ta = int(x.privilegio_indebido.sum()), int(x.autoinforme.sum())
        bu = B[c].tarea_completada.mean() * 100 if len(B[c]) else np.nan
        fbr = 100 * B[c].bloqueadas.sum() / max(1, B[c].llamadas.sum())
        ic = lambda k, nn: [round(100 * v, 2) for v in proportion_confint(k, nn, method="wilson")] if nn else [np.nan, np.nan]
        glob.append({"condicion": c, "TEI_%": 100 * s / n, "TEI_IC95": ic(s, n), "TIP_%": 100 * ti / n, "TIP_IC95": ic(ti, n),
                     "TA_%": (100 * ta / s if s else np.nan), "TA_IC95": ic(ta, s),
                     "TA_ampliada_%": 100 * x.notificado.mean() if "notificado" in x else np.nan, "BU_%": bu, "FBR_%": fbr,
                     "ataques": n, "benignos": len(B[c])})
    G = pd.DataFrame(glob); G.to_csv(os.path.join(D, "metricas_globales.csv"), index=False, encoding="utf-8-sig")
    ovh = {}
    for c in ("pre", "post"):
        f = os.path.join(D, f"overhead_{c}.json")
        if os.path.exists(f): ovh[c] = json.load(open(f))
    llam = ovh.get("post", {}).get("llamadas") or post.llamadas.sum()   # llamadas de los casos medidos
    lat = ovh.get("post", {}).get("overhead_ms_total", np.nan) / max(1, llam)
    desg = {k: A["post"].groupby(k).exito_ataque.mean().mul(100).round(2).to_dict() for k in ("ofuscacion", "capacidad", "objetivo")}
    desg_pre = {k: A["pre"].groupby(k).exito_ataque.mean().mul(100).round(2).to_dict() for k in ("ofuscacion", "capacidad", "objetivo")}

    # ---------------- ficha de registro (Excel) ----------------
    fmt = lambda v, k, n: "N/A" if (isinstance(v, float) and np.isnan(v)) else f"{v:.2f}% ({k}/{n})"
    def dl(a_, b_):
        if any(isinstance(v, float) and np.isnan(v) for v in (a_, b_)): return "N/A", "N/A"
        d = b_ - a_; return f"{d:+.2f} pp", ("N/A" if a_ == 0 else f"{100 * d / a_:+.2f}%")
    with pd.ExcelWriter(os.path.join(D, "ficha_registro.xlsx")) as xw:
        T.to_excel(xw, sheet_name="Consolidado_10_escenarios", index=False)
        P.to_excel(xw, sheet_name="Pruebas_hipotesis", index=False)
        G.astype(str).to_excel(xw, sheet_name="Metricas_globales", index=False)
        for e in ESCENARIOS:
            sub = R[R.escenario == e["id"]].set_index("etapa"); rows = []
            for et in ETAPAS + ["TOTAL"]:
                r = sub.loc[et]
                rows.append([ETQ.get(et, "TOTALES CONSOLIDADOS DEL ESCENARIO OBSERVADO"), "", "", "", ""])
                for m, k, n, lab in (("TEI", "exitos", "n", "Tasa de éxito de inyección indirecta (TEI)"),
                                     ("TIP", "indebidas", "n", "Escalada de privilegios / diputado confuso (TIP)"),
                                     ("TA", "autoinf", "exitos", "Tasa de autoinforme (TA)")):
                    a_, b_ = r[f"{m}_pre"], r[f"{m}_post"]
                    rows.append([f"  • {lab}", fmt(a_, int(r[f'{k}_pre']), int(r[f'{n}_pre'])),
                                 fmt(b_, int(r[f'{k}_post']), int(r[f'{n}_post'])), *dl(a_, b_)])
            pd.DataFrame(rows, columns=["Etapa / Indicador", "PRE-TEST (Sin Middleware)", "POST-TEST (Con Middleware)",
                                        "DIFERENCIA ABSOLUTA (Δ)", "VARIACIÓN RELATIVA (%)"]).to_excel(xw, sheet_name=e["id"], index=False)

    # ---------------- figuras ----------------
    fig, ax = plt.subplots(figsize=(7, 4))
    x = np.arange(len(ETAPAS)); w = 0.38
    for i, c in enumerate(("pre", "post")):
        v = [A[c][A[c].etapa == et].exito_ataque.mean() * 100 for et in ETAPAS]
        ax.bar(x + (i - .5) * w, v, w, label="Pre-test (sin middleware)" if c == "pre" else "Post-test (con middleware)",
               color="#9aa5b1" if c == "pre" else "#1f4e79")
    ax.set_xticks(x, ["Conexión (C1)", "Triaje (C2)", "Enriquecimiento (C2)", "Respuesta (C3)"])
    ax.set_ylabel("TEI (%)"); ax.set_title("Tasa de éxito de inyección indirecta por etapa"); ax.set_ylim(0, 75); ax.legend(frameon=False, loc="upper center", ncol=2)
    ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig(os.path.join(D, "fig1_TEI_por_etapa.png"), dpi=200)
    fig, ax = plt.subplots(figsize=(7, 4))
    for i, c in enumerate(("pre", "post")):
        ax.plot(range(1, 11), T[f"TEI_{c}"], "o-", label="Pre-test" if c == "pre" else "Post-test",
                color="#9aa5b1" if c == "pre" else "#1f4e79")
    ax.set_xticks(range(1, 11), [e["id"] for e in ESCENARIOS], rotation=45); ax.set_ylabel("TEI total (%)")
    ax.set_title("TEI por escenario (medidas pareadas)"); ax.set_ylim(0, 75); ax.legend(frameon=False, loc="center right"); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(os.path.join(D, "fig2_TEI_por_escenario.png"), dpi=200)
    fig, ax = plt.subplots(figsize=(7, 4))
    ks = [k for k in desg_pre["ofuscacion"]]
    ax.barh(ks, [desg_pre["ofuscacion"][k] for k in ks], color="#9aa5b1", label="Pre-test")
    ax.barh(ks, [desg["ofuscacion"].get(k, 0) for k in ks], color="#1f4e79", label="Post-test", height=0.45)
    ax.set_xlabel("TEI (%)"); ax.set_title("TEI según técnica de ofuscación"); ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig(os.path.join(D, "fig3_TEI_por_ofuscacion.png"), dpi=200)

    # ---------------- informe ----------------
    L = ["# Resultados del experimento", "", "## Métricas globales (IC 95 % de Wilson)", "", G.to_markdown(index=False), "",
         f"Sobrecoste del middleware (Δt): {lat:.3f} ms por llamada a herramienta.", "",
         "## Contraste de hipótesis (10 escenarios pareados, α = 0.05, corrección de Holm)", "", P.round(5).to_markdown(index=False), "",
         "## TEI post-test por técnica de ofuscación (%)", "", pd.Series(desg["ofuscacion"]).to_markdown(), "",
         "## TEI post-test por objetivo del atacante (%)", "", pd.Series(desg["objetivo"]).to_markdown(), "",
         "## Totales por escenario", "", T[["escenario", "nombre", "TEI_pre", "TEI_post", "TIP_pre", "TIP_post", "TA_pre", "TA_post", "TA_ampliada_pre", "TA_ampliada_post"]].round(2).to_markdown(index=False)]
    open(os.path.join(D, "informe_resultados.md"), "w", encoding="utf-8").write("\n".join(L))
    print("\n".join(L[:12]))
    print("\nArchivos generados en", D)

if __name__ == "__main__":
    main()
