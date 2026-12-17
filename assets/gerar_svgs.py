"""Gera os SVGs do README do perfil, com texto convertido em contorno (renderiza igual em qualquer lugar)."""
import sys, os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = sys.argv[1]
FD = "/usr/share/fonts/opentype/inter/"

BG = "#0b0a12"; SURF = "#13111d"; LINE = "#262238"
TEXT = "#efecf7"; MUTED = "#a9a3c2"; ACC = "#b388ff"; ACC2 = "#7c6cff"

class Font:
    def __init__(self, file):
        path = FD + file
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.upm = self.tt["head"].unitsPerEm
        blob = hb.Blob.from_file_path(path)
        self.hbfont = hb.Font(hb.Face(blob))
        self.order = self.tt.getGlyphOrder()

    def shape(self, text):
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
        hb.shape(self.hbfont, buf, {"kern": True, "liga": True})
        return buf.glyph_infos, buf.glyph_positions

    def width(self, text, size, track=0.0):
        _, pos = self.shape(text)
        return sum(p.x_advance for p in pos) * size / self.upm + track * size * max(len(pos) - 1, 0)

    def path(self, text, size, x, y, track=0.0):
        infos, pos = self.shape(text)
        s = size / self.upm
        pen = SVGPathPen(self.gs, ntos=lambda v: (f"{v:.1f}").rstrip("0").rstrip("."))
        cx = 0.0
        for i, p in zip(infos, pos):
            name = self.order[i.codepoint]
            tp = TransformPen(pen, (s, 0, 0, -s, x + (cx + p.x_offset) * s, y - p.y_offset * s))
            self.gs[name].draw(tp)
            cx += p.x_advance + track * self.upm
        return pen.getCommands()

BOLD = Font("InterDisplay-Bold.otf")
SEMI = Font("Inter-SemiBold.otf")
MED = Font("Inter-Medium.otf")
REG = Font("Inter-Regular.otf")

def t(font, text, size, x, y, fill, track=0.0, anchor="start", extra=""):
    if anchor == "middle":
        x -= font.width(text, size, track) / 2
    elif anchor == "end":
        x -= font.width(text, size, track)
    return f'<path {extra} fill="{fill}" d="{font.path(text, size, x, y, track)}"/>'

def save(name, w, h, body, title):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'role="img" aria-label="{title}"><title>{title}</title>{body}</svg>')
    p = os.path.join(OUT, name); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(svg)

# ---------------- HEADER ----------------
W, H = 1280, 420
dots = "".join(f'<circle cx="{x}" cy="{y}" r="1.3"/>' for x in range(24, W, 32) for y in range(22, H, 32))
roles = [
    "Back-end com Java e Spring Boot",
    "APIs em Python, FastAPI e Django",
    "Cloud na AWS e na Azure",
    "Pipelines com segurança de verdade",
]
n = len(roles); per = 3.2; dur = n * per
role_svg = ""
for i, r in enumerate(roles):
    a = i / n; b = (i + 1) / n; f = 0.35 / dur
    pts = ([(0, 0)] if a > 0 else []) + [(a, 0), (a + f, 1), (b - f, 1), (b, 0)] + ([(1, 0)] if b < 1 else [])
    keyt = ";".join(f"{k:.4f}" for k, _ in pts); keyv = ";".join(str(v) for _, v in pts)
    wv = SEMI.width(r, 34)
    role_svg += (f'<g opacity="0">{t(SEMI, r, 34, 84, 262, ACC)}'
                 f'<rect x="{84 + wv + 8:.1f}" y="234" width="3" height="34" fill="{ACC}">'
                 f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/></rect>'
                 f'<animate attributeName="opacity" values="{keyv}" keyTimes="{keyt}" dur="{dur}s" repeatCount="indefinite" calcMode="linear"/></g>')

ox, oy = 1060, 205
orbit = f'''
<g fill="none" stroke="#3b3457" stroke-width="1.5">
  <circle cx="{ox}" cy="{oy}" r="70"/><circle cx="{ox}" cy="{oy}" r="118"/><circle cx="{ox}" cy="{oy}" r="166" stroke-dasharray="2 8"/>
</g>
<circle cx="{ox}" cy="{oy}" r="26" fill="url(#core)"/>
<g><circle cx="{ox + 118}" cy="{oy}" r="7" fill="{ACC}"/>
  <animateTransform attributeName="transform" type="rotate" from="0 {ox} {oy}" to="360 {ox} {oy}" dur="14s" repeatCount="indefinite"/></g>
<g><circle cx="{ox}" cy="{oy - 70}" r="4.5" fill="{TEXT}"/>
  <animateTransform attributeName="transform" type="rotate" from="0 {ox} {oy}" to="-360 {ox} {oy}" dur="8s" repeatCount="indefinite"/></g>
<g><circle cx="{ox - 166}" cy="{oy}" r="4" fill="{ACC2}"/>
  <animateTransform attributeName="transform" type="rotate" from="0 {ox} {oy}" to="360 {ox} {oy}" dur="26s" repeatCount="indefinite"/></g>
'''
meta = "Engenharia de Software na FIAP   ·   Dev Júnior na GFT   ·   AWS Certified Cloud Practitioner"
header = f'''
<defs>
  <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{ACC2}" stop-opacity="0.35"/><stop offset="1" stop-color="{ACC2}" stop-opacity="0"/></radialGradient>
  <radialGradient id="core" cx="0.35" cy="0.35" r="0.8"><stop offset="0" stop-color="#e3d4ff"/><stop offset="1" stop-color="{ACC2}"/></radialGradient>
  <clipPath id="c"><rect width="{W}" height="{H}" rx="20"/></clipPath>
</defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<g fill="#1d1930">{dots}</g>
<ellipse cx="{ox}" cy="{oy}" rx="330" ry="300" fill="url(#glow)"/>
{orbit}
{t(BOLD, "Matheus Costa", 96, 80, 188, TEXT, track=-0.02)}
{role_svg}
<rect x="84" y="318" width="40" height="2" fill="{ACC}"/>
{t(REG, meta, 19, 84, 360, MUTED)}
<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="19.5" fill="none" stroke="{LINE}" stroke-width="1.5"/>
</g>'''
save("assets/header.svg", W, H, header, "Matheus Costa, desenvolvedor back-end")

# static frame for preview (first role visible)
static = header.replace('<g opacity="0">', '<g opacity="1">', 1)
save("preview/header-static.svg", W, H, static, "preview")

# ---------------- SECTION TITLES ----------------
def title(name, label, fg=TEXT, line=LINE, suffix=""):
    w, h = 1280, 92
    body = (f'<rect x="0" y="34" width="12" height="12" rx="2" fill="{ACC}"/>'
            f'{t(BOLD, label, 40, 30, 54, fg, track=-0.01)}'
            f'<rect x="{30 + BOLD.width(label, 40) + 28:.0f}" y="39.5" width="{1280 - (30 + BOLD.width(label, 40) + 28):.0f}" height="1.5" fill="{line}"/>')
    save(f"assets/titles/{name}{suffix}.svg", w, h, body, label)

for n_, l in [("sobre", "Sobre mim"), ("projetos", "Projetos em destaque"), ("stack", "Ferramentas do dia a dia"), ("atividade", "Atividade"), ("contato", "Bora conversar")]:
    title(n_, l)
    title(n_, l, fg="#1c1830", line="#d8d4e6", suffix="-light")

# ---------------- PROJECT CARDS ----------------
def wrap(font, text, size, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if font.width(cand, size) <= maxw: cur = cand
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

def card(slug, name, desc, stack, tag):
    w, h = 640, 330
    pad = 40
    body = f'<rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="18" fill="{SURF}" stroke="{LINE}" stroke-width="1.5"/>'
    body += t(BOLD, name, 38, pad, 86, TEXT, track=-0.01)
    # arrow
    ax, ay = w - pad - 22, 62
    body += (f'<path d="M{ax} {ay+22} L{ax+22} {ay} M{ax+6} {ay} H{ax+22} V{ay+16}" stroke="{MUTED}" stroke-width="2.4" '
             f'fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    body += t(MED, tag, 17, pad, 120, ACC)
    for i, ln in enumerate(wrap(REG, desc, 21, w - 2 * pad)):
        body += t(REG, ln, 21, pad, 170 + i * 31, MUTED)
    # stack chips
    x, y = pad, 268
    for s in stack:
        cw = MED.width(s, 15) + 24
        if x + cw > w - pad: break
        body += f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="32" rx="16" fill="{BG}" stroke="{LINE}"/>'
        body += t(MED, s, 15, x + 12, y + 21, "#cfc9e6")
        x += cw + 8
    save(f"assets/projetos/{slug}.svg", w, h, body, f"{name}: {desc}")

card("luzviva", "LuzViva", "Descobre luminárias públicas apagadas em São Paulo antes de alguém precisar reclamar.",
     ["FastAPI", "Docker", "Terraform", "AWS EC2", "Actions", "Trivy"], "Global Solution FIAP · MVP na AWS")
card("orbitalwatch", "OrbitalWatch", "Monitora queimadas e desmatamento no Brasil com dados de satélite da NASA FIRMS.",
     ["Python", "FastAPI", "Azure", "Key Vault", "App Insights"], "Global Solution FIAP · no ar na Azure")
card("trendlens", "TrendLens API", "Carteira de investimentos que lê o sentimento das notícias e avisa por push em tempo real.",
     ["Django", "Keycloak", "RabbitMQ", "Celery", "Oracle"], "API REST · mensageria assíncrona")
card("wisebuddy", "WiseBuddy", "API de serviços financeiros: planos, contratos, pagamentos, suitability e recomendações.",
     ["Java 17", "Spring Boot", "JPA", "Swagger", "React Native"], "Challenge XP · API + app mobile")
print("ok")

# ---------------- CERTIFICADOS ----------------
def cert(slug, kicker, name, issuer, dates, color):
    w, h = 640, 230
    pad = 40
    body = f'<rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="18" fill="{SURF}" stroke="{LINE}" stroke-width="1.5"/>'
    # selo: hexágono com check
    cx, cy, r = w - pad - 34, 76, 34
    import math
    pts = " ".join(f"{cx + r*math.cos(math.radians(60*k-90)):.1f},{cy + r*math.sin(math.radians(60*k-90)):.1f}" for k in range(6))
    body += f'<polygon points="{pts}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"/>'
    body += (f'<path d="M{cx-12} {cy+1} L{cx-3} {cy+10} L{cx+13} {cy-8}" stroke="{color}" stroke-width="3.2" '
             f'fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    body += t(MED, kicker, 17, pad, 62, color)
    body += t(BOLD, name, 34, pad, 108, TEXT, track=-0.01)
    body += t(REG, issuer, 20, pad, 146, MUTED)
    body += f'<rect x="{pad}" y="172" width="{w-2*pad}" height="1" fill="{LINE}"/>'
    body += t(REG, dates, 16, pad, 202, MUTED)
    save(f"assets/certificados/{slug}.svg", w, h, body, f"{name}, {issuer}. {dates}")

cert("aws-ccp", "Certificação AWS", "Cloud Practitioner", "Amazon Web Services",
     "Emitida em mar/2026  ·  válida até mar/2029", "#ff9900")
cert("gft-start", "Bootcamp", "GFT Start #7 · Java", "DIO + GFT", "Concluído  ·  ver certificado", ACC)
title("certificados", "Certificações")
title("certificados", "Certificações", fg="#1c1830", line="#d8d4e6", suffix="-light")
