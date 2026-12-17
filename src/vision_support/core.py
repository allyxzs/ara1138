"""ARA 1138 Vision Support — practical low-vision support planning (local, offline).

Core logic: WCAG 2.x relative-luminance contrast ratio, recommended text
size / screen zoom, target lighting level, and a prioritized practical plan
(lighting, magnification, contrast, screen settings, reading aids, home
safety, appointment preparation). Practical support only — it does not
replace an ophthalmologist or low-vision professional.
"""
import re

NEEDS = ("low_vision", "glare", "contrast", "reading", "night", "field_loss")
TASKS = ("reading", "medication", "cooking", "stairs", "screen", "shopping", "documents")
LIGHTING = ("dim", "good", "bright", "glare", "mixed")
CATEGORIES = ("lighting", "magnification", "contrast", "screen", "reading", "home_safety", "appointment")

# action code -> (category, {lang: text})
ACTIONS = {
    "task_lamp": ("lighting", {
        "en": "Add a shielded task lamp aimed at the page or work surface, not into the eyes; raise the reading area toward the target lux.",
        "pt": "Adicione uma luminária de tarefa com anteparo apontada para a página ou superfície de trabalho, não para os olhos; eleve a área de leitura até o lux alvo.",
        "es": "Añada una lámpara de tarea con pantalla dirigida a la página o superficie de trabajo, no a los ojos; eleve el área de lectura hasta el lux objetivo."}),
    "cut_glare": ("lighting", {
        "en": "Cut glare: matte surfaces, curtains or blinds on bright windows, and sit with windows to the side rather than in front.",
        "pt": "Reduza o ofuscamento: superfícies foscas, cortinas ou persianas nas janelas claras e sente-se com as janelas ao lado, não à frente.",
        "es": "Reduzca el deslumbramiento: superficies mates, cortinas o persianas en ventanas brillantes y siéntese con las ventanas al lado, no de frente."}),
    "even_light": ("lighting", {
        "en": "Even out the lighting between rooms so eyes do not have to readapt at every doorway; add night-lights on the path to the bathroom.",
        "pt": "Uniformize a iluminação entre cômodos para os olhos não readaptarem a cada porta; coloque luzes noturnas no caminho do banheiro.",
        "es": "Uniformice la iluminación entre habitaciones para que los ojos no se readapten en cada puerta; ponga luces nocturnas en el camino al baño."}),
    "bigger_text": ("magnification", {
        "en": "Use large print at or above the recommended size for labels, lists and letters; reprint key documents bigger instead of squinting.",
        "pt": "Use letra grande no tamanho recomendado ou maior para rótulos, listas e cartas; reimprima documentos importantes maiores em vez de forçar a vista.",
        "es": "Use letra grande en el tamaño recomendado o mayor para etiquetas, listas y cartas; reimprima documentos importantes más grandes en lugar de forzar la vista."}),
    "magnifier": ("magnification", {
        "en": "Keep a hand or stand magnifier (with light if glare allows) where small print appears: kitchen, medicine box and front door.",
        "pt": "Mantenha uma lupa de mão ou de mesa (com luz, se o ofuscamento permitir) onde há letra miúda: cozinha, caixa de remédios e porta de entrada.",
        "es": "Mantenga una lupa de mano o de mesa (con luz, si el deslumbramiento lo permite) donde haya letra pequeña: cocina, caja de medicamentos y puerta de entrada."}),
    "fix_contrast": ("contrast", {
        "en": "Fix the failing colour pair: darken the text or lighten the background (or use yellow on black) until it passes WCAG AA, ideally AAA.",
        "pt": "Corrija o par de cores reprovado: escureça o texto ou clareie o fundo (ou use amarelo sobre preto) até passar no WCAG AA, idealmente AAA.",
        "es": "Corrija el par de colores que no pasa: oscurezca el texto o aclare el fondo (o use amarillo sobre negro) hasta pasar WCAG AA, idealmente AAA."}),
    "contrast_marking": ("contrast", {
        "en": "Mark edges with high-contrast tape: stair nosings, step edges, light switches, door frames and the rim of the bathtub.",
        "pt": "Marque bordas com fita de alto contraste: beirais de degraus, interruptores, batentes de portas e a borda da banheira.",
        "es": "Marque bordes con cinta de alto contraste: bordes de escalones, interruptores, marcos de puertas y el borde de la bañera."}),
    "screen_zoom": ("screen", {
        "en": "Set the system text size and browser zoom to the recommended level, turn on bold text, and try dark mode with yellow/white text.",
        "pt": "Ajuste o tamanho de texto do sistema e o zoom do navegador ao nível recomendado, ative texto em negrito e teste o modo escuro com texto amarelo/branco.",
        "es": "Ajuste el tamaño de texto del sistema y el zoom del navegador al nivel recomendado, active texto en negrita y pruebe el modo oscuro con texto amarillo/blanco."}),
    "screen_reader": ("screen", {
        "en": "Turn on the built-in screen reader or text-to-speech for long documents and e-mail; practise with short texts first.",
        "pt": "Ative o leitor de tela ou a leitura em voz alta do sistema para documentos longos e e-mails; pratique primeiro com textos curtos.",
        "es": "Active el lector de pantalla o la lectura en voz alta del sistema para documentos largos y correos; practique primero con textos cortos."}),
    "reading_ruler": ("reading", {
        "en": "Use a reading ruler or a dark card with a window cut out to isolate one line at a time and keep your place.",
        "pt": "Use uma régua de leitura ou um cartão escuro com janela recortada para isolar uma linha por vez e não perder o lugar.",
        "es": "Use una regla de lectura o una tarjeta oscura con ventana recortada para aislar una línea por vez y no perder el lugar."}),
    "audio_books": ("reading", {
        "en": "Add audiobooks and radio/podcasts for long reading so eyes can rest; alternate 20 minutes of print with listening.",
        "pt": "Inclua audiolivros e rádio/podcasts para leituras longas e descanse os olhos; alterne 20 minutos de leitura com escuta.",
        "es": "Incluya audiolibros y radio/podcasts para lecturas largas y descanse los ojos; alterne 20 minutos de lectura con escucha."}),
    "medication_labels": ("home_safety", {
        "en": "Relabel medication in large print with tactile marks (raised dots/bands), keep one fixed place per medicine, and never rely on colour alone.",
        "pt": "Reetiquete remédios em letra grande com marcas táteis (pontos/faixas em relevo), um lugar fixo por remédio, e nunca confie só na cor.",
        "es": "Reetiquete medicamentos en letra grande con marcas táctiles (puntos/bandas en relieve), un lugar fijo por medicamento, y nunca confíe solo en el color."}),
    "kitchen_safety": ("home_safety", {
        "en": "Kitchen: tactile dots on oven/stove dials, high-contrast chopping board (dark board for pale food, pale for dark), and pour liquids over the sink.",
        "pt": "Cozinha: pontos táteis nos botões do fogão/forno, tábua de alto contraste (escura para alimentos claros, clara para escuros) e despeje líquidos sobre a pia.",
        "es": "Cocina: puntos táctiles en mandos de cocina/horno, tabla de alto contraste (oscura para alimentos claros, clara para oscuros) y vierta líquidos sobre el fregadero."}),
    "stairs_rails": ("home_safety", {
        "en": "Stairs and halls: continuous handrail, clear clutter, contrast strip on the first and last step, and light switches at both ends.",
        "pt": "Escadas e corredores: corrimão contínuo, caminho livre de objetos, faixa de contraste no primeiro e no último degrau e interruptores nas duas pontas.",
        "es": "Escaleras y pasillos: pasamanos continuo, camino libre de objetos, franja de contraste en el primer y último escalón e interruptores en ambos extremos."}),
    "shopping_aids": ("reading", {
        "en": "Shopping: large-print list, phone camera as a pocket magnifier for prices, and ask staff to read expiry dates rather than guessing.",
        "pt": "Compras: lista em letra grande, câmera do celular como lupa de bolso para preços e peça para lerem validades em vez de adivinhar.",
        "es": "Compras: lista en letra grande, cámara del móvil como lupa de bolsillo para precios y pida que lean caducidades en lugar de adivinar."}),
    "documents_station": ("reading", {
        "en": "Make one documents station: task lamp, magnifier, thick black pen, large-print calendar and a tray for bills sorted by due date.",
        "pt": "Monte uma estação de documentos: luminária de tarefa, lupa, caneta preta grossa, calendário em letra grande e bandeja de contas por vencimento.",
        "es": "Monte una estación de documentos: lámpara de tarea, lupa, bolígrafo negro grueso, calendario en letra grande y bandeja de facturas por vencimiento."}),
    "appointment_prep": ("appointment", {
        "en": "Prepare for the eye appointment: list symptoms with dates, bring current glasses and medication list, and write questions in large print.",
        "pt": "Prepare-se para a consulta: liste sintomas com datas, leve os óculos atuais e a lista de remédios e escreva perguntas em letra grande.",
        "es": "Prepárese para la consulta: enumere síntomas con fechas, lleve las gafas actuales y la lista de medicamentos y escriba preguntas en letra grande."}),
    "low_vision_rehab": ("appointment", {
        "en": "Ask about a low-vision assessment and rehabilitation: prescribed magnifiers, filters for glare and training often help more than stronger glasses alone.",
        "pt": "Pergunte sobre avaliação e reabilitação de baixa visão: lupas prescritas, filtros contra ofuscamento e treino costumam ajudar mais que só óculos mais fortes.",
        "es": "Pregunte por evaluación y rehabilitación de baja visión: lupas prescritas, filtros contra deslumbramiento y entrenamiento suelen ayudar más que solo gafas más fuertes."}),
}

CATEGORY_LABELS = {
    "lighting": {"en": "Lighting", "pt": "Iluminação", "es": "Iluminación"},
    "magnification": {"en": "Magnification", "pt": "Ampliação", "es": "Ampliación"},
    "contrast": {"en": "Contrast", "pt": "Contraste", "es": "Contraste"},
    "screen": {"en": "Screen settings", "pt": "Ajustes de tela", "es": "Ajustes de pantalla"},
    "reading": {"en": "Reading aids", "pt": "Ajudas de leitura", "es": "Ayudas de lectura"},
    "home_safety": {"en": "Home safety", "pt": "Segurança em casa", "es": "Seguridad en casa"},
    "appointment": {"en": "Appointment preparation", "pt": "Preparo para consulta", "es": "Preparación para la consulta"},
}

_HEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def parse_hex(color):
    """'#RGB' or '#RRGGBB' -> (r, g, b) ints 0..255."""
    if not isinstance(color, str) or not _HEX.match(color.strip()):
        raise ValueError(f"invalid hex colour: {color!r} (expected #RGB or #RRGGBB)")
    h = color.strip()[1:]
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def relative_luminance(color):
    """WCAG 2.x relative luminance of a hex colour (0..1)."""
    def channel(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = parse_hex(color)
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(foreground, background):
    """WCAG contrast ratio, 1.0 (same colour) .. 21.0 (black/white)."""
    l1, l2 = relative_luminance(foreground), relative_luminance(background)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def contrast_verdict(ratio):
    if ratio >= 7.0:
        return "AAA"
    if ratio >= 4.5:
        return "AA"
    if ratio >= 3.0:
        return "AA-large-only"
    return "fail"


def recommended_font_pt(needs, tasks, lighting, current_pt):
    """Deterministic large-print recommendation in points (16..32)."""
    pt = 16
    if "low_vision" in needs:
        pt += 4
    if "reading" in needs or "reading" in tasks:
        pt += 2
    if "medication" in tasks or "documents" in tasks:
        pt += 2
    if lighting in ("dim", "glare"):
        pt += 2
    if "contrast" in needs:
        pt += 2
    pt = max(16, min(32, pt))
    # never recommend shrinking below what already works for the person
    return max(pt, min(int(round(current_pt)), 32)) if current_pt else pt


def target_lux(tasks, lighting):
    lux = 300
    if tasks:
        lux = 500
    if "reading" in tasks or "documents" in tasks or "medication" in tasks:
        lux = 750
    if lighting == "dim":
        lux = max(lux, 500)
    return lux


def demo_profile():
    return {
        "needs": ["low_vision", "glare", "contrast"],
        "tasks": ["reading", "medication", "cooking", "stairs"],
        "lighting": "dim",
        "currentFontPt": 12,
        "foreground": "#777777",
        "background": "#FFFFFF",
    }


def _validate(profile):
    if not isinstance(profile, dict):
        raise ValueError("profile must be a JSON object")
    needs = list(profile.get("needs") or [])
    tasks = list(profile.get("tasks") or [])
    for n in needs:
        if n not in NEEDS:
            raise ValueError(f"unknown need: {n!r} (allowed: {', '.join(NEEDS)})")
    for t in tasks:
        if t not in TASKS:
            raise ValueError(f"unknown task: {t!r} (allowed: {', '.join(TASKS)})")
    lighting = profile.get("lighting", "mixed")
    if lighting not in LIGHTING:
        raise ValueError(f"unknown lighting: {lighting!r} (allowed: {', '.join(LIGHTING)})")
    current = profile.get("currentFontPt", 12)
    try:
        current = float(current)
    except (TypeError, ValueError):
        raise ValueError("currentFontPt must be a number")
    if not (6 <= current <= 72):
        raise ValueError("currentFontPt must be between 6 and 72")
    fg = profile.get("foreground", "#FFFF00")
    bg = profile.get("background", "#000000")
    parse_hex(fg); parse_hex(bg)  # raises ValueError with a clear message
    return needs, tasks, lighting, current, fg, bg


def plan(profile, lang="en"):
    if lang not in ("en", "pt", "es"):
        raise ValueError("lang must be en, pt or es")
    needs, tasks, lighting, current, fg, bg = _validate(profile)
    ratio = contrast_ratio(fg, bg)
    verdict = contrast_verdict(ratio)
    rec_pt = recommended_font_pt(needs, tasks, lighting, current)
    zoom = int(round(rec_pt / current * 100)) if current else 100
    lux = target_lux(tasks, lighting)

    scored = []  # (score, code)
    def add(code, score):
        scored.append((score, code))

    if ratio < 4.5:
        add("fix_contrast", 100)
    elif ratio < 7.0:
        add("fix_contrast", 55)
    if current < rec_pt:
        add("bigger_text", 90)
        add("magnifier", 70)
    if lighting in ("dim", "mixed"):
        add("task_lamp", 85)
    if "glare" in needs or lighting in ("glare", "bright"):
        add("cut_glare", 80)
    if "night" in needs or "stairs" in tasks:
        add("even_light", 65)
    if "contrast" in needs or "stairs" in tasks or "field_loss" in needs:
        add("contrast_marking", 75)
    if "screen" in tasks or current < rec_pt:
        add("screen_zoom", 72)
    if "reading" in tasks or "documents" in tasks:
        add("screen_reader", 45)
        add("reading_ruler", 60)
        add("audio_books", 40)
    if "medication" in tasks:
        add("medication_labels", 95)
    if "cooking" in tasks:
        add("kitchen_safety", 68)
    if "stairs" in tasks:
        add("stairs_rails", 88)
    if "shopping" in tasks:
        add("shopping_aids", 50)
    if "documents" in tasks:
        add("documents_station", 58)
    add("appointment_prep", 35)
    if "low_vision" in needs:
        add("low_vision_rehab", 62)

    # de-duplicate keeping the highest score, sort by score then category order
    best = {}
    for score, code in scored:
        best[code] = max(score, best.get(code, 0))
    ordered = sorted(best.items(),
                       key=lambda kv: (-kv[1], CATEGORIES.index(ACTIONS[kv[0]][0]), kv[0]))
    items = []
    for i, (code, score) in enumerate(ordered, 1):
        cat, texts = ACTIONS[code]
        items.append({"priority": i, "score": score, "code": code, "category": cat,
                      "category_label": CATEGORY_LABELS[cat][lang], "action": texts[lang]})
    return {
        "needs": needs, "tasks": tasks, "lighting": lighting,
        "current_font_pt": current, "recommended_font_pt": rec_pt,
        "screen_zoom_percent": zoom, "target_lux": lux,
        "foreground": fg, "background": bg,
        "contrast_ratio": ratio, "contrast_verdict": verdict,
        "passes_aa": ratio >= 4.5, "passes_aaa": ratio >= 7.0,
        "yellow_on_black_ratio": contrast_ratio("#FFFF00", "#000000"),
        "plan": items,
        "disclaimer": {
            "en": "Practical support only — it does not replace an ophthalmologist or low-vision professional. Sudden vision loss is an emergency: seek urgent care.",
            "pt": "Suporte prático apenas — não substitui oftalmologista nem profissional de baixa visão. Perda súbita de visão é urgência: procure atendimento imediato.",
            "es": "Apoyo práctico solamente — no sustituye a un oftalmólogo ni a un profesional de baja visión. La pérdida súbita de visión es una urgencia: busque atención inmediata.",
        }[lang],
    }


CHART_PAIRS = [("Black on white", "#000000", "#FFFFFF"),
               ("Yellow on black", "#FFFF00", "#000000"),
               ("White on black", "#FFFFFF", "#000000"),
               ("Yellow on navy", "#FFFF00", "#001F3F"),
               ("Grey #777 on white", "#777777", "#FFFFFF"),
               ("Blue on white", "#0000FF", "#FFFFFF")]


def chart_svg():
    """Deterministic SVG: WCAG contrast ratio of common colour pairs."""
    rows = [(name, fg, bg, contrast_ratio(fg, bg)) for name, fg, bg in CHART_PAIRS]
    w, row_h, top = 920, 64, 110
    h = top + row_h * len(rows) + 70
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           f'<rect width="{w}" height="{h}" fill="#000000"/>',
           '<text x="40" y="52" font-family="sans-serif" font-size="30" font-weight="bold" fill="#FFFF00">ARA 1138 · Vision Support</text>',
           '<text x="40" y="86" font-family="sans-serif" font-size="19" fill="#FFFFFF">WCAG contrast ratio by colour pair (AA ≥ 4.5 · AAA ≥ 7)</text>']
    for i, (name, fg, bg, ratio) in enumerate(rows):
        y = top + i * row_h
        bar = int((w - 430) * ratio / 21.0)
        out.append(f'<rect x="40" y="{y}" width="150" height="44" rx="8" fill="{bg}" stroke="#FFFF00" stroke-width="2"/>')
        out.append(f'<text x="58" y="{y + 30}" font-family="sans-serif" font-size="20" font-weight="bold" fill="{fg}">Aa text</text>')
        out.append(f'<text x="206" y="{y + 30}" font-family="sans-serif" font-size="19" fill="#FFFFFF">{name}</text>')
        out.append(f'<rect x="430" y="{y + 6}" width="{bar}" height="32" rx="8" fill="#FFFF00"/>')
        out.append(f'<text x="{442 + bar}" y="{y + 30}" font-family="sans-serif" font-size="20" font-weight="bold" fill="#FFFF00">{ratio:.2f}:1 {contrast_verdict(ratio)}</text>')
    out.append(f'<text x="40" y="{h - 24}" font-family="sans-serif" font-size="16" fill="#FFFFFF">Generated by ara1138 itself · deterministic · demo 2026-12-17</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"
