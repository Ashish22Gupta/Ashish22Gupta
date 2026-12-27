"""Builds the README graphics in assets/ (dark and light).  pip install fonttools brotli
Edit the text below, then run:  python tools/build_assets.py"""
import base64, io, random, re
from html import escape, unescape
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT, FONTS = ROOT / "assets", ROOT / "tools" / "fonts"
FACES = {"H": "space-grotesk-latin-700-normal", "M": "space-grotesk-latin-500-normal", "B": "inter-latin-400-normal"}
THEMES = {
    "dark": dict(bg="#0a0a0f", panel="#12121a", ink="#f1f5f9", mute="#94a3b8", line="#262633",
                 a="#818cf8", b="#22d3ee", c="#f59e0b"),
    "light": dict(bg="#ffffff", panel="#f1f5f9", ink="#0f172a", mute="#475569", line="#e2e8f0",
                  a="#4f46e5", b="#0e7490", c="#b45309"),
}

def text(x, y, s, font, size, fill, extra=""):
    return f'<text x="{x:g}" y="{y:g}" font-family="{font}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'

def width(s, font, size):
    f = TTFont(FONTS / f"{FACES[font]}.woff2")
    cmap, hm = f.getBestCmap(), f["hmtx"]
    return sum(hm[cmap[ord(c)]][0] for c in s) * size / f["head"].unitsPerEm

def face(font, chars):
    f = TTFont(FONTS / f"{FACES[font]}.woff2")
    s = subset.Subsetter()
    s.populate(text="".join(chars))
    s.subset(f)
    f.flavor = "woff2"
    buf = io.BytesIO()
    f.save(buf)
    return f"@font-face{{font-family:{font};src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()})}}"

def save(name, w, h, label, t, body, css=""):
    used = {}
    for font, s in re.findall(r'<text[^>]*font-family="(\w)"[^>]*>([^<]*)</text>', body):
        used.setdefault(font, set()).update(unescape(s))
    fonts = "".join(face(k, sorted(v)) for k, v in sorted(used.items()))
    grad = (f'<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{t["a"]}"/>'
            f'<stop offset=".6" stop-color="{t["b"]}"/><stop offset="1" stop-color="{t["c"]}"/></linearGradient>')
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">'
        f"<style>{fonts}{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        f"<defs>{grad}</defs>{body}</svg>", encoding="utf-8")

def frame(w, h, t, inner, r=20):
    return (f'<clipPath id="f"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}"/></clipPath>'
            f'<g clip-path="url(#f)"><rect width="{w}" height="{h}" fill="{t["bg"]}"/>{inner}</g>'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="none" stroke="{t["line"]}" stroke-width="2"/>')

def hero(mode, t):
    rnd = random.Random(8)
    pts = [(rnd.randint(20, 1180), rnd.randint(20, 400)) for _ in range(46)]
    net = "".join(f'<path d="M{x} {y}L{u} {v}" stroke="{t["a"]}" opacity=".18"/>'
                  for i, (x, y) in enumerate(pts) for u, v in pts[i+1:] if (x-u)**2 + (y-v)**2 < 130**2)
    net += "".join(f'<circle cx="{x}" cy="{y}" r="2.5" fill="{t["b"]}" opacity=".6"/>' for x, y in pts)
    css = "@keyframes drift{to{transform:translate(14px,-10px)}}.net{animation:drift 7s ease-in-out infinite alternate}"
    body = f'<g class="net">{net}</g>'
    badge = "Available for opportunities"
    bw = width(badge, "M", 18) + 56
    body += (f'<rect x="64" y="46" width="{bw:.0f}" height="38" rx="19" fill="{t["panel"]}" stroke="{t["line"]}"/>'
             f'<circle class="dot" cx="86" cy="65" r="6" fill="#22c55e"/>' + text(102, 71, badge, "M", 18, t["mute"]))
    css += "@keyframes pulse{50%{opacity:.3}}.dot{animation:pulse 1.6s infinite}"
    body += text(64, 142, "Hi, I'm", "M", 34, t["ink"]) + text(60, 228, "Ashish Gupta", "H", 86, "url(#g)")
    lines = ["React interfaces", "ASP.NET MVC applications", "Laravel and WordPress sites", "responsive, clean web UI"]
    body += text(64, 290, "I build", "M", 30, t["mute"])
    x, n = 64 + width("I build ", "M", 30), len(lines)
    for i, s in enumerate(lines):
        w = width(s, "H", 30) + 4
        css += (f"@keyframes s{i}{{0%,{100/n-.1:.2f}%{{opacity:1}}{100/n:.2f}%,100%{{opacity:0}}}}"
                f".s{i}{{opacity:{int(i == 0)};animation:s{i} {4*n}s step-end {4*i-4*n}s infinite}}"
                f"@keyframes w{i}{{0%{{transform:translateX(0)}}{45/n:.2f}%,100%{{transform:translateX({w:.0f}px)}}}}"
                f".w{i}{{transform:translateX({w:.0f}px);animation:w{i} {4*n}s steps({len(s)}) {4*i-4*n}s infinite}}")
        body += (f'<g class="s{i}">{text(x, 290, s, "H", 30, t["b"])}<g class="w{i}">'
                 f'<rect x="{x:.0f}" y="260" width="460" height="40" fill="{t["bg"]}"/>'
                 f'<rect x="{x+2:.0f}" y="264" width="3" height="32" fill="{t["a"]}"/></g></g>')
    body += text(64, 352, "Software Developer  •  MCA  •  Full-stack web development", "B", 21, t["mute"])
    body += (f'<circle cx="960" cy="210" r="112" fill="{t["panel"]}" stroke="url(#g)" stroke-width="4"/>'
             f'<circle class="ring" cx="960" cy="210" r="150" fill="none" stroke="{t["a"]}" stroke-width="2" stroke-dasharray="3 14" opacity=".7"/>'
             + text(960, 230, "</>", "H", 60, "url(#g)", 'text-anchor="middle"'))
    css += ("@keyframes spin{to{transform:rotate(360deg)}}.ring{transform-origin:960px 210px;animation:spin 60s linear infinite}"
            "@keyframes bob{to{transform:translateY(-12px)}}.bob{animation:bob 2.8s ease-in-out infinite alternate}")
    for i, (s, px, py) in enumerate([("React", 780, 92), (".NET", 1062, 140), ("Laravel", 850, 340)]):
        w = width(s, "M", 22) + 44
        body += (f'<g class="bob" style="animation-delay:{-i*1.1}s"><rect x="{px}" y="{py}" width="{w:.0f}" height="46" rx="23" fill="{t["panel"]}" stroke="{t["a"]}"/>'
                 + text(px + 22, py + 30, s, "M", 22, t["ink"]) + "</g>")
    save(f"hero-{mode}", 1200, 420, "Ashish Gupta, Software Developer", t, frame(1200, 420, t, body, 24), css)

def art(kind, t):
    a, b, c, bg, line, ink = (t[k] for k in ("a", "b", "c", "bg", "line", "ink"))
    css, o = "@keyframes blink{50%{opacity:.25}}@keyframes rise{to{transform:translateY(-10px)}}", ""
    win = f'<rect x="80" y="24" width="460" height="144" rx="12" fill="{bg}" stroke="{line}" stroke-width="2"/>'
    if kind == "cipher":
        for row, (word, col) in enumerate([("PLAINTEXT", ink), ("SODLQWHAW", b)]):
            for i, ch in enumerate(word):
                x = 94 + i * 48
                o += (f'<g style="animation:blink 2.4s {i*.2 + row*.6:.1f}s infinite"><rect x="{x}" y="{30+row*72}" width="42" height="50" rx="8" fill="{bg}" stroke="{a}"/>'
                      + text(x + 21, 64 + row * 72, ch, "H", 26, col, 'text-anchor="middle"') + "</g>")
    elif kind == "shop":
        for i, col in enumerate((a, b, c)):
            x = 96 + i * 150
            o += (f'<g style="animation:rise 2s ease-in-out {-i*.6}s infinite alternate"><rect x="{x}" y="30" width="128" height="134" rx="12" fill="{bg}" stroke="{line}"/>'
                  f'<rect x="{x+14}" y="44" width="100" height="64" rx="8" fill="{col}" opacity=".55"/><rect x="{x+14}" y="120" width="70" height="8" rx="4" fill="{ink}" opacity=".6"/>'
                  f'<rect x="{x+14}" y="138" width="44" height="12" rx="6" fill="{col}"/></g>')
    elif kind == "video":
        o = (f'<rect x="80" y="20" width="300" height="140" rx="12" fill="{bg}" stroke="{line}"/><circle cx="230" cy="80" r="28" fill="url(#g)"/>'
             f'<path d="M221 66l26 14-26 14Z" fill="#fff"/><rect x="96" y="138" width="268" height="6" rx="3" fill="{line}"/>'
             f'<rect class="play" x="96" y="138" width="268" height="6" rx="3" fill="{a}"/>')
        css += "@keyframes play{from{transform:scaleX(.04)}to{transform:scaleX(1)}}.play{transform-origin:96px 0;animation:play 8s linear infinite}"
        for i in range(3):
            y = 20 + i * 50
            o += (f'<rect x="398" y="{y}" width="62" height="40" rx="6" fill="{(a, b, c)[i]}" opacity=".5"/>'
                  f'<rect x="470" y="{y+8}" width="70" height="7" rx="3" fill="{ink}" opacity=".6"/><rect x="470" y="{y+24}" width="46" height="6" rx="3" fill="{ink}" opacity=".3"/>')
    elif kind == "attend":
        o = win
        for r in range(4):
            y = 38 + r * 32
            o += f'<circle cx="112" cy="{y+10}" r="10" fill="{a}" opacity=".6"/><rect x="134" y="{y+6}" width="90" height="8" rx="4" fill="{ink}" opacity=".5"/>'
            for k in range(6):
                o += (f'<g style="animation:blink 4s {r*.3+k*.25:.2f}s infinite"><rect x="{262+k*44}" y="{y}" width="24" height="22" rx="5" fill="{b}" opacity=".3"/>'
                      f'<path d="M{268+k*44} {y+11}l5 5 8-10" fill="none" stroke="{b}" stroke-width="3"/></g>')
    elif kind == "reward":
        o = win + f'<rect x="108" y="120" width="404" height="16" rx="8" fill="{line}"/><rect class="fill" x="108" y="120" width="404" height="16" rx="8" fill="url(#g)"/>'
        css += "@keyframes fill{from{transform:scaleX(.05)}to{transform:scaleX(1)}}.fill{transform-origin:108px 0;animation:fill 5s ease-in-out infinite alternate}"
        for i in range(5):
            x = 150 + i * 80
            o += (f'<g style="animation:rise 1.4s ease-in-out {-i*.3:.1f}s infinite alternate"><circle cx="{x}" cy="74" r="24" fill="{c}" opacity=".9"/>'
                  f'<circle cx="{x}" cy="74" r="16" fill="none" stroke="{bg}" stroke-width="3"/></g>')
    else:  # dashboard
        o = win
        for i, h in enumerate((50, 82, 64, 108, 90, 126)):
            o += f'<rect class="bar" style="animation-delay:{-i*.4}s" x="{106+i*34}" y="{156-h}" width="22" height="{h}" rx="5" fill="{a}" opacity=".75"/>'
        css += "@keyframes bar{to{transform:scaleY(.65)}}.bar{transform-box:fill-box;transform-origin:50% 100%;animation:bar 2.4s ease-in-out infinite alternate}"
        o += f'<path class="ln" d="M330 140L364 112L398 124L432 80L466 94L512 50" fill="none" stroke="{b}" stroke-width="4" stroke-linejoin="round"/>'
        css += "@keyframes ln{from{stroke-dashoffset:300}40%,to{stroke-dashoffset:0}}.ln{stroke-dasharray:300;animation:ln 4s ease-out infinite}"
    return o, css

PROJECTS = [  # file, art, title, two description lines, stack
    ("cipher-lexicon", "cipher", "Cipher-Lexicon", ["A visual guide to 60+ encryption algorithms,", "from Caesar to post-quantum."], "JavaScript • SCSS • Bootstrap 5"),
    ("shopora", "shop", "Shopora", ["E-commerce website with smooth animated", "product browsing."], "React • Tailwind CSS • GSAP"),
    ("youtube-clone", "video", "YouTube Clone", ["Video streaming UI with a player, sidebar", "and responsive layout."], "React • Tailwind CSS • API"),
    ("attendance", "attend", "Attendance Management", ["Attendance tracking for organizations with", "role-based access."], "JSP/Servlet • MySQL"),
    ("unirewards", "reward", "UniRewards", ["Rewards and loyalty platform with a", "user dashboard."], "JavaScript • SCSS • Bootstrap 5"),
    ("user-dashboard", "dash", "User Portfolio Design", ["User dashboard and portfolio design with", "a clean, responsive layout."], "React • Tailwind CSS • Chart.js"),
]

def cards(mode, t):
    for slug, kind, title, desc, stack in PROJECTS:
        o, css = art(kind, t)
        body = f'<rect width="620" height="184" fill="{t["panel"]}"/>{o}<rect y="182" width="620" height="3" fill="url(#g)"/>'
        body += text(30, 232, title, "H", 32, t["ink"])
        body += "".join(text(30, 268 + i * 28, s, "B", 20, t["mute"]) for i, s in enumerate(desc))
        body += text(30, 334, stack, "M", 17, t["a"])
        save(f"card-{slug}-{mode}", 620, 356, f"{title}. {' '.join(desc)}", t, frame(620, 356, t, body), css)

SKILLS = [("Languages", ["C#", "JavaScript", "C/C++", "Java", "PHP"]),
          ("Frontend", ["HTML5", "CSS3", "SCSS", "React", "Tailwind", "Bootstrap", "jQuery"]),
          ("Backend", ["ASP.NET MVC", "Laravel", "WordPress", "Node.js", "Express"]),
          ("Databases", ["MySQL", "MS SQL Server", "MongoDB", "PL/SQL"]),
          ("Tools", ["Git", "GitHub", "VS Code", "Visual Studio"])]

def skills(mode, t):
    body = ""
    for r, (group, items) in enumerate(SKILLS):
        y, x = 28 + r * 62, 230
        body += text(40, y + 29, group, "H", 24, "url(#g)")
        for s in items:
            w = width(s, "M", 19) + 36
            body += f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="44" rx="22" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1.5"/>'
            body += text(x + 18, y + 29, s, "M", 19, t["ink"])
            x += w + 12
    save(f"skills-{mode}", 1200, 350, "; ".join(f"{g}: {', '.join(i)}" for g, i in SKILLS), t, frame(1200, 350, t, body))

def buttons(mode, t):
    for slug, label in (("portfolio", "Portfolio"), ("linkedin", "LinkedIn"), ("email", "Email me")):
        body = f'<rect x="2" y="2" width="176" height="52" rx="26" fill="{t["bg"]}" stroke="url(#g)" stroke-width="3"/>'
        body += text(90, 35, label, "M", 21, t["ink"], 'text-anchor="middle"')
        save(f"btn-{slug}-{mode}", 180, 56, label, t, body)

OUT.mkdir(exist_ok=True)
for mode, theme in THEMES.items():
    for build in (hero, cards, skills, buttons):
        build(mode, theme)
