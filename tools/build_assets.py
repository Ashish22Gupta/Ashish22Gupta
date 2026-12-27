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

HERO_LINES = ["Turning ideas into working web apps", "From database to browser", "Clean code, simple interfaces"]

CODE = [(0, [("const", "a"), ("ashish", "ink"), ("= {", "mute")]), (1, [("role:", "mute"), ('"Software Developer",', "b")]),
        (1, [("degree:", "mute"), ('"MCA",', "b")]), (1, [("loves:", "mute"), ('"solving problems",', "b")]),
        (1, [("openToWork:", "mute"), ("true", "c")]), (0, [("};", "mute")])]

ABOUT = ["I'm a software developer who turns ideas into web applications,",
        "working across the front end, back end and database.",
        "I care about clean code and interfaces that are easy to use."]

STATS = [("1 year", "Software Developer"), ("2", "Internships"), ("8.22", "MCA CGPA"), ("Open", "to opportunities")]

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
    pts = [(x, y) for x, y in ((rnd.randint(20, 1180), rnd.randint(20, 400)) for _ in range(70)) if x > 640 or y < 40 or y > 385]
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
    css += ("@keyframes say{0%{opacity:0;transform:translateY(10px)}5%,29%{opacity:1;transform:translateY(0)}33.3%,100%{opacity:0;transform:translateY(-10px)}}"
            ".say{opacity:0;animation:say 12s infinite both}@media (prefers-reduced-motion:reduce){.say0{opacity:1}}")
    for i, s in enumerate(HERO_LINES):
        body += f'<g class="say say{i}" style="animation-delay:{4*i}s">{text(64, 290, s, "H", 30, t["b"])}</g>'
    body += text(64, 352, "Software Developer  •  MCA  •  Full-stack web development", "B", 21, t["mute"])
    body += (f'<g class="bob"><rect x="720" y="76" width="420" height="270" rx="16" fill="{t["panel"]}" stroke="url(#g)" stroke-width="2"/>'
             + "".join(f'<circle cx="{746+k*20}" cy="102" r="6" fill="{col}"/>' for k, col in enumerate(("#ef4444", "#f59e0b", "#22c55e")))
             + f'<path d="M720 124H1140" stroke="{t["line"]}" stroke-width="2"/>')
    for r, (indent, parts) in enumerate(CODE):
        x = 748 + indent * 24
        for s, col in parts:
            body += text(round(x, 1), 162 + r * 32, s, "M", 21, t[col])
            x += width(s, "M", 21) + width(" ", "M", 21)
    body += "</g>"
    css += "@keyframes bob{to{transform:translateY(-10px)}}.bob{animation:bob 3.5s ease-in-out infinite alternate}"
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
    elif kind == "exam":
        o = win + text(108, 58, "Question 7 of 10", "M", 17, ink) + f'<rect x="300" y="46" width="212" height="10" rx="5" fill="{line}"/><rect x="300" y="46" width="148" height="10" rx="5" fill="url(#g)"/>'
        for k, ch in enumerate("ABC"):
            y = 72 + k * 30
            o += (f'<rect x="108" y="{y}" width="404" height="24" rx="7" fill="none" stroke="{line}" stroke-width="2"/>'
                  f'<rect class="pick" style="animation-delay:{k*2}s" x="108" y="{y}" width="404" height="24" rx="7" fill="{a}" opacity="0"/>'
                  + text(122, y + 18, ch, "M", 15, ink) + f'<rect x="148" y="{y+9}" width="{180 - k*34}" height="7" rx="3" fill="{ink}" opacity=".4"/>')
        css += "@keyframes pick{0%,32%{opacity:.35}34%,100%{opacity:0}}.pick{animation:pick 6s step-end infinite}"
    elif kind in ("site", "folio"):
        o = win + f'<path d="M80 52H540" stroke="{line}" stroke-width="2"/>' + "".join(f'<circle cx="{100+k*18}" cy="38" r="5" fill="{col}"/>' for k, col in enumerate((a, b, c)))
        if kind == "site":
            o += f'<rect x="100" y="64" width="420" height="50" rx="8" fill="url(#g)" opacity=".8"/>'
            o += "".join(f'<rect style="animation:rise 1.8s ease-in-out {-k*.5}s infinite alternate" x="{100+k*145}" y="128" width="130" height="34" rx="8" fill="{col}" opacity=".45"/>' for k, col in enumerate((a, b, c)))
        else:
            o += f'<circle cx="160" cy="110" r="38" fill="url(#g)"/>'
            o += "".join(f'<rect class="grow" style="animation-delay:{k*.3}s" x="226" y="{76+k*24}" width="{w}" height="10" rx="5" fill="{col}"/>' for k, (w, col) in enumerate(((270, ink), (210, a), (250, b), (150, c))))
            css += "@keyframes grow{0%{transform:scaleX(.1)}40%,100%{transform:scaleX(1)}}.grow{transform-box:fill-box;transform-origin:0 50%;animation:grow 4s ease-out infinite}"
    elif kind == "kit":
        o = win + (f'<rect x="108" y="48" width="130" height="40" rx="20" fill="url(#g)"/><rect x="270" y="52" width="70" height="32" rx="16" fill="{a}" opacity=".5"/>'
                   f'<circle class="knob" cx="286" cy="68" r="12" fill="{ink}"/><rect x="372" y="48" width="140" height="40" rx="8" fill="none" stroke="{line}" stroke-width="2"/>'
                   f'<rect x="386" y="64" width="80" height="8" rx="4" fill="{ink}" opacity=".35"/><rect x="108" y="128" width="230" height="8" rx="4" fill="{line}"/>'
                   f'<circle class="slide" cx="140" cy="132" r="12" fill="{b}"/><circle class="spin" cx="420" cy="132" r="22" fill="none" stroke="{c}" stroke-width="6" stroke-dasharray="90 50"/>')
        css += ("@keyframes knob{40%,90%{transform:translateX(38px)}}.knob{animation:knob 3s ease-in-out infinite}"
                "@keyframes slide{to{transform:translateX(160px)}}.slide{animation:slide 2.5s ease-in-out infinite alternate}"
                "@keyframes spin{to{transform:rotate(360deg)}}.spin{transform-origin:420px 132px;animation:spin 1.6s linear infinite}")
    else:  # dashboard
        o = win
        for i, h in enumerate((50, 82, 64, 108, 90, 126)):
            o += f'<rect class="bar" style="animation-delay:{-i*.4}s" x="{106+i*34}" y="{156-h}" width="22" height="{h}" rx="5" fill="{a}" opacity=".75"/>'
        css += "@keyframes bar{to{transform:scaleY(.65)}}.bar{transform-box:fill-box;transform-origin:50% 100%;animation:bar 2.4s ease-in-out infinite alternate}"
        o += f'<path class="ln" d="M330 140L364 112L398 124L432 80L466 94L512 50" fill="none" stroke="{b}" stroke-width="4" stroke-linejoin="round"/>'
        css += "@keyframes ln{from{stroke-dashoffset:300}40%,to{stroke-dashoffset:0}}.ln{stroke-dasharray:300;animation:ln 4s ease-out infinite}"
    return o, css

PROJECTS = [  # file, art, title, two description lines, stack
    ("shopora", "shop", "Shopora", ["E-commerce website with smooth animated", "product browsing."], "React • Tailwind CSS • GSAP"),
    ("exam-system", "exam", "Exam Management System", ["Students register, take exams and see", "answers. They can resume if they leave."], "ASP.NET Core MVC • C# • Sessions"),
    ("mars", "site", "Mars Enterprises", ["Responsive corporate website built from", "scratch with a mobile-first approach."], "HTML5 • CSS3 • JavaScript"),
    ("react-portfolio", "folio", "React Portfolio", ["My personal portfolio showcasing", "projects and skills."], "React • Tailwind CSS"),
    ("attendance", "attend", "Attendance Management", ["Attendance tracking for organizations with", "role-based access."], "JSP/Servlet • MySQL"),
    ("vanilla-ui", "kit", "Vanilla UI Components", ["A collection of standalone UI components", "you can reuse in any project."], "HTML • CSS • JavaScript"),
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
          ("Backend", ["ASP.NET MVC", "ASP.NET Core", "Laravel", "WordPress", "Node.js", "Express"]),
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

def about(mode, t):
    body = ""
    body += '<rect x="44" y="44" width="6" height="112" rx="3" fill="url(#g)"/>'
    body += "".join(text(74, 70 + i * 40, s, "B", 25, t["ink"]) for i, s in enumerate(ABOUT))
    css = "@keyframes glow{50%{stroke-opacity:.35}}.tile{animation:glow 4s ease-in-out infinite}"
    for i, (big, small) in enumerate(STATS):
        x = 44 + i * 282
        body += (f'<rect class="tile" style="animation-delay:{i}s" x="{x}" y="190" width="266" height="116" rx="16" fill="{t["panel"]}" stroke="url(#g)" stroke-width="2"/>'
                 + text(x + 133, 245, big, "H", 42, "url(#g)", 'text-anchor="middle"')
                 + text(x + 133, 282, small, "B", 20, t["mute"], 'text-anchor="middle"'))
    save(f"about-{mode}", 1200, 350, " ".join(ABOUT), t, frame(1200, 350, t, body), css)

JOBS = [  # role, company, dates, two lines, tags
    ("Software Developer", "Crayon Infotech Pvt. Ltd.", "Nov 2025 – Nov 2026",
     ["Developed and maintained web application features.", "Built and maintained WordPress sites with PHP and Laravel."],
     ["React", "Laravel", "PHP", "WordPress"]),
    ("Web Development Intern", "I-Digitech Skills and Solutions Pvt. Ltd.", "Feb 2025 – Aug 2025",
     ["Led a 3-person team on an Attendance Management System,", "working on both the front end and the back end."],
     ["JavaScript", "Java Servlets", "MySQL"]),
    ("Web Development Intern", "Mars Enterprises Pvt. Ltd.", "Aug 2024 – Feb 2025",
     ["Built a responsive 9-page website from scratch", "with a mobile-first design."],
     ["Node.js", "Express", "MongoDB"]),
]

def experience(mode, t):
    H = len(JOBS) * 220 + 20
    body = f'<rect x="58" y="50" width="4" height="{H-220}" rx="2" fill="{t["line"]}"/>'
    body += f'<circle class="run" cx="60" cy="52" r="5" fill="{t["b"]}"/>'
    css = (f"@keyframes run{{0%{{transform:translateY(0);opacity:1}}90%{{opacity:1}}100%{{transform:translateY({H-224}px);opacity:0}}}}.run{{animation:run 5s linear infinite}}"
           "@keyframes ping{0%{r:12px;opacity:.8}100%{r:26px;opacity:0}}.ping{animation:ping 2.5s ease-out infinite}")
    for i, (role, company, dates, HERO_LINES, tags) in enumerate(JOBS):
        y = 20 + i * 220
        body += (f'<circle class="ping" style="animation-delay:{i*.8}s" cx="60" cy="{y+36}" r="12" fill="none" stroke="{t["a"]}" stroke-width="2"/>'
                 f'<circle cx="60" cy="{y+36}" r="12" fill="{t["bg"]}" stroke="url(#g)" stroke-width="5"/>'
                 f'<rect x="104" y="{y}" width="1060" height="200" rx="16" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1.5"/>')
        body += text(132, y + 44, role, "H", 29, t["ink"]) + text(132, y + 78, company, "M", 21, t["b"])
        w = width(dates, "M", 19) + 36
        body += (f'<rect x="{1138-w:.0f}" y="{y+20}" width="{w:.0f}" height="38" rx="19" fill="{t["bg"]}" stroke="{t["a"]}"/>'
                 + text(round(1138 - w + 18), y + 45, dates, "M", 19, t["ink"]))
        body += "".join(text(132, y + 112 + k * 28, s, "B", 20, t["mute"]) for k, s in enumerate(HERO_LINES))
        x = 132
        for tag in tags:
            w = width(tag, "M", 17) + 28
            body += f'<rect x="{x:.0f}" y="{y+158}" width="{w:.0f}" height="30" rx="15" fill="{t["bg"]}" stroke="{t["line"]}"/>' + text(round(x + 14), y + 179, tag, "M", 17, t["a"])
            x += w + 10
    label = "; ".join(f"{r} at {c}, {d}" for r, c, d, _, _ in JOBS)
    save(f"experience-{mode}", 1200, H, label, t, frame(1200, H, t, body), css)

def wrap(s, font, size, maxw):
    out = [""]
    for word in s.split():
        trial = (out[-1] + " " + word).strip()
        if out[-1] and width(trial, font, size) > maxw:
            out.append(word)
        else:
            out[-1] = trial
    return out

def chips(items, x0, y, maxx, size, t, color):
    body, x = "", x0
    for s in items:
        w = width(s, "M", size) + 32
        if x + w > maxx:
            x, y = x0, y + size + 30
        body += (f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{size+22}" rx="{(size+22)/2}" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1.5"/>'
                 + text(round(x + 16), y + size + 8, s, "M", size, color))
        x += w + 12
    return body, y + size + 22

def hero_mobile(mode, t):
    mid = 'text-anchor="middle"'
    badge = "Available for opportunities"
    bw = width(badge, "M", 24) + 70
    bx = (600 - bw) / 2
    body = (f'<rect x="{bx:.0f}" y="30" width="{bw:.0f}" height="50" rx="25" fill="{t["panel"]}" stroke="{t["line"]}"/>'
            f'<circle class="dot" cx="{bx+27:.0f}" cy="55" r="8" fill="#22c55e"/>' + text(round(bx + 46), 63, badge, "M", 24, t["mute"]))
    body += text(300, 140, "Hi, I'm", "M", 36, t["ink"], mid) + text(300, 222, "Ashish Gupta", "H", 76, "url(#g)", mid)
    css = ("@keyframes pulse{50%{opacity:.3}}.dot{animation:pulse 1.6s infinite}"
           "@keyframes say{0%{opacity:0}5%,29%{opacity:1}33.3%,100%{opacity:0}}.say{opacity:0;animation:say 12s infinite both}"
           "@media (prefers-reduced-motion:reduce){.say0{opacity:1}}")
    for i, s in enumerate(HERO_LINES):
        body += f'<g class="say say{i}" style="animation-delay:{4*i}s">{text(300, 280, s, "H", 29, t["b"], mid)}</g>'
    body += text(300, 326, "Full-stack web development", "B", 26, t["mute"], mid)
    body += (f'<rect x="40" y="362" width="520" height="326" rx="20" fill="{t["panel"]}" stroke="url(#g)" stroke-width="2.5"/>'
             + "".join(f'<circle cx="{72+k*26}" cy="394" r="8" fill="{col}"/>' for k, col in enumerate(("#ef4444", "#f59e0b", "#22c55e")))
             + f'<path d="M40 420H560" stroke="{t["line"]}" stroke-width="2"/>')
    for r, (indent, parts) in enumerate(CODE):
        x = 70 + indent * 28
        for s, col in parts:
            body += text(round(x, 1), 466 + r * 40, s, "M", 26, t[col])
            x += width(s, "M", 26) + width(" ", "M", 26)
    save(f"hero-mobile-{mode}", 600, 720, "Ashish Gupta, Software Developer", t, frame(600, 720, t, body, 24), css)

def about_mobile(mode, t):
    body, y = "", 62
    for s in wrap(" ".join(ABOUT), "B", 29, 500):
        body += text(62, y, s, "B", 29, t["ink"])
        y += 44
    body += f'<rect x="32" y="36" width="6" height="{y-60}" rx="3" fill="url(#g)"/>'
    for i, (big, small) in enumerate(STATS):
        x, yy = 32 + (i % 2) * 274, y + (i // 2) * 146
        body += (f'<rect x="{x}" y="{yy}" width="262" height="132" rx="18" fill="{t["panel"]}" stroke="url(#g)" stroke-width="2"/>'
                 + text(x + 131, yy + 66, big, "H", 48, "url(#g)", 'text-anchor="middle"')
                 + text(x + 131, yy + 106, small, "B", 24, t["mute"], 'text-anchor="middle"'))
    H = y + 292 + 24
    save(f"about-mobile-{mode}", 600, H, " ".join(ABOUT), t, frame(600, H, t, body))

def experience_mobile(mode, t):
    body, top = "", 24
    for role, company, dates, lines, tags in JOBS:
        inner, y = text(52, top + 50, role, "H", 33, t["ink"]), top + 90
        for s in wrap(company, "M", 26, 500):
            inner += text(52, y, s, "M", 26, t["b"])
            y += 34
        inner += text(52, y + 4, dates, "M", 24, t["a"])
        y += 46
        for s in wrap(" ".join(lines), "B", 26, 500):
            inner += text(52, y, s, "B", 26, t["mute"])
            y += 37
        row, bottom = chips(tags, 52, y - 12, 556, 22, t, t["a"])
        h = bottom + 24 - top
        body += (f'<rect x="24" y="{top}" width="552" height="{h}" rx="18" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1.5"/>'
                 f'<rect x="24" y="{top+22}" width="7" height="{h-44}" rx="3" fill="url(#g)"/>' + inner + row)
        top += h + 18
    H = top + 6
    label = "; ".join(f"{r} at {c}, {d}" for r, c, d, _, _ in JOBS)
    save(f"experience-mobile-{mode}", 600, H, label, t, frame(600, H, t, body))

def skills_mobile(mode, t):
    body, y = "", 56
    for group, items in SKILLS:
        body += text(32, y, group, "H", 32, "url(#g)")
        row, bottom = chips(items, 32, y + 18, 570, 26, t, t["ink"])
        body += row
        y = bottom + 58
    H = y - 24
    save(f"skills-mobile-{mode}", 600, H, "; ".join(f"{g}: {', '.join(i)}" for g, i in SKILLS), t, frame(600, H, t, body))

def buttons(mode, t):
    for slug, label in (("portfolio", "Portfolio"), ("linkedin", "LinkedIn"), ("email", "Email me")):
        body = f'<rect x="2" y="2" width="146" height="52" rx="26" fill="{t["bg"]}" stroke="url(#g)" stroke-width="3"/>'
        body += text(75, 36, label, "M", 24, t["ink"], 'text-anchor="middle"')
        save(f"btn-{slug}-{mode}", 150, 56, label, t, body)

OUT.mkdir(exist_ok=True)
for mode, theme in THEMES.items():
    for build in (hero, about, experience, cards, skills, buttons, hero_mobile, about_mobile, experience_mobile, skills_mobile):
        build(mode, theme)
