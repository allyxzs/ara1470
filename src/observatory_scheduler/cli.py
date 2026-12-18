import argparse, json, sys
from .core import chart_svg, demo_requests, schedule
from .server import serve

TEXT = {
    "en": {"title": "ARA 1470 — Observatory Scheduler (demo, 2026-12-18)",
           "booked": "Booked", "rejected": "Rejected", "priority": "priority",
           "conflict": "conflicts with", "outside": "outside night window",
           "invalid": "invalid duration", "summary":
           "{acc} sessions · {hours} h · utilization {util}% · {rej} rejected"},
    "pt": {"title": "ARA 1470 — Agendador de Observatório (demo, 2026-12-18)",
           "booked": "Agendadas", "rejected": "Rejeitados", "priority": "prioridade",
           "conflict": "conflita com", "outside": "fora da janela noturna",
           "invalid": "duração inválida", "summary":
           "{acc} sessões · {hours} h · uso da janela {util}% · {rej} rejeitados"},
    "es": {"title": "ARA 1470 — Programador de Observatorio (demo, 2026-12-18)",
           "booked": "Reservadas", "rejected": "Rechazadas", "priority": "prioridad",
           "conflict": "entra en conflicto con", "outside": "fuera de la ventana nocturna",
           "invalid": "duración no válida", "summary":
           "{acc} sesiones · {hours} h · uso de la ventana {util}% · {rej} rechazadas"},
}


def show(plan, lang="en"):
    t = TEXT.get(lang, TEXT["en"])
    print(t["title"])
    print(t["booked"] + ":")
    for a in plan["accepted"]:
        print(f"- {a['start']}–{a['end']}  {a['target']:<20} {a['observer']:<14} "
              f"{a['telescope']:<16} {t['priority']} {a['priority']}")
    print(t["rejected"] + ":")
    for r in plan["rejected"]:
        if r["reason"] == "conflict":
            why = f"{t['conflict']} {r['conflicts_with']['observer']}"
        elif r["reason"] == "outside_night_window":
            why = t["outside"]
        else:
            why = t["invalid"]
        print(f"- {r['start']}–{r['end']}  {r['target']:<20} {r['observer']:<14} "
              f"{r['telescope']:<16} {why}")
    print(t["summary"].format(acc=plan["accepted_count"], hours=plan["total_hours"],
                              util=plan["utilization_pct"], rej=plan["rejected_count"]))


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("--version", "version"):
        print("ara1470 1.0.0"); return 0
    ap = argparse.ArgumentParser(prog="ara1470")
    ap.add_argument("cmd", nargs="?", default="demo",
                    choices=["demo", "schedule", "grafico", "serve"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--lang", default="en", choices=["en", "pt", "es"])
    a = ap.parse_args(argv)
    if a.cmd == "demo":
        show(schedule(demo_requests()), a.lang); return 0
    if a.cmd == "schedule":
        if not a.arg:
            print("usage: ara1470 schedule exemplo/pedidos.json", file=sys.stderr); return 2
        with open(a.arg, encoding="utf-8") as f:
            data = json.load(f)
        show(schedule(data["requests"]), a.lang); return 0
    if a.cmd == "grafico":
        out = a.arg or "assets/grafico.svg"
        with open(out, "w", encoding="utf-8") as f:
            f.write(chart_svg(demo_requests()))
        print("wrote", out); return 0
    if a.cmd == "serve":
        serve(); return 0
    return 2
