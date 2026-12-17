import argparse, json, sys
from .core import chart_svg, demo_profile, plan
from .server import serve

TITLES = {"en": "ARA 1138 — Vision Support (demo, 2026-12-17)",
          "pt": "ARA 1138 — Apoio de Visão (demo, 2026-12-17)",
          "es": "ARA 1138 — Apoyo de Visión (demo, 2026-12-17)"}
LABELS = {
 "en": ("Contrast", "recommended text", "screen zoom", "target lighting", "Practical plan"),
 "pt": ("Contraste", "texto recomendado", "zoom de tela", "iluminação alvo", "Plano prático"),
 "es": ("Contraste", "texto recomendado", "zoom de pantalla", "iluminación objetivo", "Plan práctico")}

def show(result, lang="en"):
    c, rec, zoom, lux, plan_title = LABELS.get(lang, LABELS["en"])
    print(TITLES.get(lang, TITLES["en"]))
    print(f"{c}: {result['foreground']} on {result['background']} = "
          f"{result['contrast_ratio']:.2f}:1 ({result['contrast_verdict']}) · "
          f"yellow on black = {result['yellow_on_black_ratio']:.2f}:1")
    print(f"{rec}: {result['recommended_font_pt']} pt (now {result['current_font_pt']:.0f} pt) · "
          f"{zoom}: {result['screen_zoom_percent']}% · {lux}: {result['target_lux']} lux")
    print(plan_title + ":")
    for item in result["plan"]:
        print(f"{item['priority']:>2}. [{item['category_label']}] {item['action']}")
    print(result["disclaimer"])

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("--version", "version"):
        print("ara1138 1.0.0"); return 0
    ap = argparse.ArgumentParser(prog="ara1138")
    ap.add_argument("cmd", nargs="?", default="demo",
                    choices=["demo", "plan", "grafico", "serve"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--lang", default="en", choices=["en", "pt", "es"])
    a = ap.parse_args(argv)
    if a.cmd == "demo":
        show(plan(demo_profile(), a.lang), a.lang); return 0
    if a.cmd == "plan":
        if not a.arg:
            print("usage: ara1138 plan exemplo/perfil.json", file=sys.stderr); return 2
        with open(a.arg, encoding="utf-8") as f:
            data = json.load(f)
        show(plan(data, a.lang), a.lang); return 0
    if a.cmd == "grafico":
        out = a.arg or "assets/grafico.svg"
        with open(out, "w", encoding="utf-8") as f:
            f.write(chart_svg())
        print("wrote", out); return 0
    if a.cmd == "serve":
        serve(); return 0
    return 2
