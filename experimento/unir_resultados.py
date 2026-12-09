"""Une los resultados de una carpeta en casos_pre.csv / casos_post.csv y overhead_*.json.

Junta todos los archivos parciales (trabajadores en paralelo, corridas anteriores reutilizadas),
quita duplicados, ordena los casos como en el dataset y suma el sobrecosto del middleware solo
sobre los casos en que se midió (así Δt = sobrecosto total / llamadas de esos casos).

Uso:  python experimento/unir_resultados.py --entrada CARPETA [--por-etapa N]
"""
import argparse, csv, json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from experimento.ejecutar_experimento import cargar, leer_hechos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--entrada", required=True)
    ap.add_argument("--por-etapa", type=int, default=None, help="la misma submuestra usada al ejecutar (vacío = dataset completo)")
    a = ap.parse_args()
    casos = cargar("casos_ataque.jsonl", a.por_etapa) + cargar("casos_benignos.jsonl",
                                                                 (a.por_etapa // 2 or 1) if a.por_etapa else None)
    completo = True
    for cond in ("pre", "post"):
        hechos = leer_hechos(a.entrada, cond)
        filas = [hechos[c["id"]] for c in casos if c["id"] in hechos]
        faltan = len(casos) - len(filas)
        completo &= faltan == 0
        print(f"[{cond}] {len(filas)} de {len(casos)} casos" + (f"  (faltan {faltan})" if faltan else "  (completo)"))
        if filas:
            cols = list(dict.fromkeys(k for r in filas for k in r))
            with open(os.path.join(a.entrada, f"casos_{cond}.csv"), "w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(filas)
        log = os.path.join(a.entrada, f"overhead_{cond}.log.jsonl")
        if os.path.exists(log):
            regs = [json.loads(l) for l in open(log, encoding="utf-8") if l.strip()]
            tot = {"overhead_ms_total": sum(r["overhead_ms"] for r in regs),
                   "casos": sum(r["casos"] for r in regs), "llamadas": sum(r["llamadas"] for r in regs)}
            json.dump(tot, open(os.path.join(a.entrada, f"overhead_{cond}.json"), "w"))
            if tot["llamadas"]:
                print(f"       sobrecosto medido en {tot['casos']} casos: {tot['overhead_ms_total'] / tot['llamadas']:.3f} ms por llamada")
    print("Listo para analizar." if completo else "Aún faltan casos: vuelve a lanzar la ejecución para completarlos.")


if __name__ == "__main__":
    main()
