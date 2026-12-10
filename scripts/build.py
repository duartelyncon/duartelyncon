"""Gera os cartões SVG do perfil. Sem GITHUB_TOKEN, cria a versão "aguardando sincronização"."""
import base64, io, json, os, random, sys, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USER = "duartelyncon"
OUT = Path(__file__).resolve().parent.parent / "assets"
ART = OUT / "gato.png"
F={'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",'C':"01111 10000 10000 10000 10000 10000 01111",'D':"11110 10001 10001 10001 10001 10001 11110",'E':"11111 10000 10000 11110 10000 10000 11111",'G':"01111 10000 10000 10111 10001 10001 01111",'I':"11111 00100 00100 00100 00100 00100 11111",'J':"00111 00010 00010 00010 00010 10010 01100",'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",'N':"10001 11001 11001 10101 10011 10011 10001",'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",'Y':"10001 10001 01010 00100 00100 00100 00100",'>':"10000 01000 00100 00010 00100 01000 10000",'+':"00000 00100 00100 11111 00100 00100 00000",' ':"00000 "*7}

BG, CARD, LINE, WINE, RED, TXT, MUTED = "#0f1013", "#16171b", "#2e3036", "#8e1b34", "#e5596b", "#f2f2f4", "#a9abb3"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
W = 900

CSS = (
    "text{font-family:" + MONO + "}"
    ".in{animation:in .5s ease both}@keyframes in{from{opacity:0;transform:translateX(-10px)}}"
    ".blink{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
    ".pulse{animation:pu 1.8s ease-in-out infinite}@keyframes pu{50%{opacity:.25}}"
    ".glow{animation:gl 7s ease-in-out infinite alternate}@keyframes gl{to{transform:translate(260px,30px)}}"
    ".run{stroke-dasharray:140 1000;animation:rn 6s linear infinite}@keyframes rn{from{stroke-dashoffset:1140}to{stroke-dashoffset:0}}"
    ".grow{transform-box:fill-box;transform-origin:left;animation:gr 1.4s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleX(0)}}"
    ".cell{animation:ce .5s ease both}@keyframes ce{from{opacity:0}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)

def t(x, y, s, size=13, fill=TXT, cls="", delay=None, anchor="start", weight=400, extra=""):
    st = f' style="animation-delay:{delay:.2f}s"' if delay is not None else ""
    k = f' class="{cls}"' if cls else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{k}{st}{extra}>{escape(str(s))}</text>'

def box(x, y, w, h, rx=12, fill=CARD, stroke=LINE, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" {extra}/>'

def card(name, h, inner, label, w=W):
    defs = (f'<defs><radialGradient id="g"><stop offset="0" stop-color="{WINE}" stop-opacity=".22"/>'
            f'<stop offset="1" stop-color="{WINE}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs>')
    bg = (f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{BG}"/>'
          f'<ellipse class="glow" cx="{w*.2}" cy="0" rx="{w*.35}" ry="150" fill="url(#g)"/>'
          f'<ellipse class="glow" cx="{w*.55}" cy="{h}" rx="{w*.3}" ry="120" fill="url(#g)" style="animation-delay:-3s"/></g>')
    edge = (box(1, 1, w-2, h-2, 17, "none") +
            f'<rect class="run" x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="none" stroke="{WINE}" stroke-width="1.5" pathLength="1000"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">'
           f'<style>{CSS}</style>{defs}{bg}{edge}{inner}</svg>')
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")

def pixel(s, x, y, p, fill):
    out = []
    for i, ch in enumerate(s):
        for gy, row in enumerate(F[ch].split()):
            for gx, b in enumerate(row):
                if b == "1":
                    out.append(f'<rect x="{x+(i*6+gx)*p}" y="{y+gy*p}" width="{p}" height="{p}" fill="{fill}"/>')
    return "".join(out)

def fetch():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    q = """query($u:String!){user(login:$u){avatarUrl(size:200) followers{totalCount}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{name stargazerCount
        languages(first:10){edges{size node{name}}}}}
      contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {token}"})
    res = json.load(urllib.request.urlopen(req, timeout=30))
    if res.get("errors"):
        sys.exit(f"Erro da API do GitHub: {res['errors']}")
    data = res["data"]["user"]
    with urllib.request.urlopen(data["avatarUrl"], timeout=30) as r:
        data["avatar"] = r.read()
    return data

def header(d):
    s = box(24, 24, 852, 192, 16, "#0f101399")
    av = d.get("avatar") if d else None
    s += f'<circle cx="104" cy="96" r="52" fill="{CARD}" stroke="{RED}" stroke-width="2"/>'
    if av:
        mime = "image/png" if av[:4] == b"\x89PNG" else "image/jpeg"
        s += (f'<clipPath id="a"><circle cx="104" cy="96" r="49"/></clipPath><image x="55" y="47" width="98" height="98" clip-path="url(#a)" '
              f'href="data:{mime};base64,{base64.b64encode(av).decode()}"/>')
    else:
        s += t(104, 106, ">_", 30, RED, "pulse", anchor="middle", weight=700)
    s += t(184, 62, "@" + USER, 14, RED, weight=700)
    s += pixel("LYNCON DUARTE", 187, 77, 5, WINE) + pixel("LYNCON DUARTE", 184, 74, 5, TXT)
    s += t(184, 138, "Every click leaves a trace. I read them.", 15, MUTED, "in", .3)
    x = 48
    for i, tag in enumerate(["Python", "JavaScript", "HTML", "CSS", "PHP", "SQL"]):
        w = len(tag)*8 + 34
        s += f'<g class="in" style="animation-delay:{.5+i*.15:.2f}s">' + box(x, 168, w, 28, 14) + t(x+w/2, 187, tag, 13, TXT, anchor="middle") + "</g>"
        x += w + 12
    s += f'<circle class="pulse" cx="848" cy="50" r="5" fill="{RED}"/>'
    n = d["repositories"]["totalCount"] if d else "--"
    s += t(848, 183, n, 28, RED, anchor="end", weight=700) + t(848, 202, "REPOS PÚBLICOS", 11, MUTED, anchor="end")
    card("header", 240, s, "Lyncon Duarte: Python, JavaScript, HTML, CSS, PHP e SQL")

def terminal(d):
    s = f'<path d="M1 44H899" stroke="{LINE}"/>'
    for i, c in enumerate([RED, "#c2384a", WINE]):
        s += f'<circle cx="{26+i*18}" cy="23" r="5" fill="{c}"/>'
    s += t(450, 27, "lyncon@github ~ $ ./profile-scan --live", 12, MUTED, anchor="middle")
    s += f'<circle class="pulse" cx="838" cy="23" r="4" fill="{RED}"/>' + t(850, 27, "LIVE", 11, RED, weight=700)
    s += box(18, 60, 352, 342) + box(386, 60, 496, 342)
    s += t(30, 78, "VISUAL.MAP", 11, RED, weight=700) + t(398, 78, "SYSTEM.INFO", 11, RED, weight=700)
    # gatinho + chuva
    cat = base64.b64encode(ART.read_bytes()).decode()
    s += '<clipPath id="v"><rect x="24" y="86" width="340" height="310" rx="8"/></clipPath><g clip-path="url(#v)">'
    s += '<rect x="24" y="86" width="340" height="310" fill="#000"/>'
    s += f'<image x="58" y="88" width="198" height="308" href="data:image/png;base64,{cat}"/>'
    random.seed(11)
    for _ in range(75):
        x, y, n = random.randint(200, 420), random.randint(60, 390), random.randint(10, 34)
        s += (f'<path d="M{x} {y}l{-n} {n*.35:.0f}" stroke="#e0121f" stroke-width="1.3" stroke-dasharray="3 2" opacity="{random.uniform(.4,.9):.2f}">'
              f'<animateTransform attributeName="transform" type="translate" values="50 -18;-70 25" dur="{random.uniform(.8,1.8):.2f}s" begin="-{random.uniform(0,2):.2f}s" repeatCount="indefinite"/></path>')
    s += "</g>"
    s += f'<rect x="24" y="90" width="340" height="2" fill="{TXT}" opacity=".18"><animate attributeName="y" values="90;392;90" dur="5s" repeatCount="indefinite"/></rect>'
    info = [("Subject", "Lyncon Duarte"), ("Role", "Especialista de SEO"), ("Company", "GOAT Digital"),
            ("Status", "Building | Learning | Shipping"), ("Focus", "SEO técnico, GEO, Web Analytics"),
            ("Code", "Python, JS, HTML, CSS, PHP, SQL"), ("Platforms", "Shopify, VTEX, Nuvemshop, Tray, WP"),
            ("Education", "Sistemas de Informação (UNINOVE)"),
            ("Repositories", d["repositories"]["totalCount"] if d else "sincronizando..."),
            ("Contact", "github.com/" + USER)]
    for i, (k, v) in enumerate(info):
        y = 106 + i*30
        s += (f'<g class="in" style="animation-delay:{.4+i*.25:.2f}s">' + t(400, y, k, 13, RED, weight=700)
              + f'<path d="M500 {y-4}H570" stroke="{LINE}" stroke-dasharray="2 4"/>' + t(580, y, v, 12.5, TXT) + "</g>")
    card("terminal", 420, s, "Especialista de SEO na GOAT Digital, formado em Sistemas de Informação")

def project(name, title, lines, tags, status):
    s = f'<path d="M1 38H437" stroke="{LINE}"/>' + t(20, 24, "• " + name, 11, MUTED)
    s += f'<circle class="pulse" cx="414" cy="20" r="5" fill="{RED}"/>'
    s += t(20, 72, title, 18, RED, weight=700) + f'<rect class="blink" x="{26+len(title)*11}" y="71" width="11" height="3" fill="{RED}"/>'
    for i, line in enumerate(lines):
        s += t(20, 98+i*18, line, 13, TXT, "in", .3+i*.2)
    x = 20
    for tag in tags:
        w = len(tag)*7 + 22
        s += box(x, 142, w, 22, 11) + t(x+w/2, 157, tag, 11, TXT, anchor="middle")
        x += w + 8
    s += t(20, 188, status, 12, MUTED)
    card(name, 206, s, f"Projeto {title}", w=438)

def languages(d):
    s = t(34, 46, "Language Stack", 24, TXT, weight=700) + t(34, 68, "Bytes de código nos repositórios públicos", 13, MUTED)
    s += t(866, 46, "> stack.scan", 13, RED, anchor="end", weight=700) + '<rect class="blink" x="870" y="46" width="9" height="3" fill="#e5596b"/>'
    totals = {}
    for repo in (d["repositories"]["nodes"] if d else []):
        if repo["name"].lower() == USER:
            continue
        for e in repo["languages"]["edges"]:
            totals[e["node"]["name"]] = totals.get(e["node"]["name"], 0) + e["size"]
    top = sorted(totals.items(), key=lambda kv: -kv[1])[:5]
    if not top:
        s += t(450, 150, "aguardando a primeira sincronização...", 14, MUTED, "pulse", anchor="middle")
    total = sum(totals.values())
    for i, (lang, size) in enumerate(top):
        y, pct, c = 102+i*28, size*100/total, ["#e5596b", "#c24357", "#9c3247", "#ee8a97", "#f5b8c0"][i]
        s += f'<circle cx="40" cy="{y-4}" r="5" fill="{c}"/>' + t(56, y, lang, 13, TXT, weight=700)
        s += t(250, y, f"{pct:.0f}%", 13, TXT, anchor="end", weight=700) + f'<rect x="274" y="{y-9}" width="592" height="8" rx="4" fill="{LINE}" opacity=".5"/>'
        s += f'<rect class="grow" style="animation-delay:{i*.2:.1f}s" x="274" y="{y-9}" width="{max(8, 592*pct/100):.0f}" height="8" rx="4" fill="{c}"/>'
    card("languages", 240, s, "Linguagens mais usadas nos repositórios públicos")

def contributions(d):
    cal = d["contributionsCollection"]["contributionCalendar"] if d else None
    s = t(34, 46, "Contribution Activity", 24, TXT, weight=700)
    s += t(34, 68, f'{cal["totalContributions"]} contribuições no último ano' if cal else "aguardando a primeira sincronização...", 12, MUTED)
    shades = ["#23252b", "#542230", "#86303f", "#bb4255", "#ee6a7c"]
    s += t(716, 46, "Less", 11, MUTED) + "".join(f'<rect x="{750+i*16}" y="36" width="11" height="11" rx="2" fill="{c}"/>' for i, c in enumerate(shades)) + t(834, 46, "More", 11, MUTED)
    weeks = [[x["contributionCount"] for x in w["contributionDays"]] for w in cal["weeks"]] if cal else [[0]*7 for _ in range(53)]
    peak = max((n for w in weeks for n in w), default=0) or 1
    for i, week in enumerate(weeks[-53:]):
        for j, n in enumerate(week):
            lvl = 0 if n == 0 else min(4, 1 + int(n*3.999/peak))
            s += f'<rect class="cell" style="animation-delay:{(i+j)*.03:.2f}s" x="{36+i*15.7:.1f}" y="{90+j*15}" width="12" height="12" rx="2.5" fill="{shades[lvl]}"/>'
    card("contributions", 214, s, "Mapa de contribuições do último ano")

def build(d):
    OUT.mkdir(exist_ok=True)
    header(d); terminal(d); languages(d); contributions(d)
    project("rastro", "rastro", ["Auditor de dataLayer: simula a compra até", "o PIX e captura GA4, Meta, Ads e TikTok."], ["python", "playwright", "gtm"], "★ público no GitHub")
    project("data-pulse", "data-pulse", ["Painel multi-cliente com GA4 e Search", "Console, rotina diária e alertas."], ["fastapi", "ga4", "gsc"], "★ público no GitHub")

if __name__ == "__main__":
    build(fetch())
