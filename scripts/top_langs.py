import json, os, urllib.request
from xml.sax.saxutils import escape

USER = "saiftahir-ai"
OUT = "assets/top-langs.svg"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
COLORS = ["#3b82f6", "#8b5cf6", "#14b8a6", "#f59e0b", "#ec4899", "#22c55e"]
FONT = "font-family=\"-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif\""

def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def collect():
    totals = {}
    repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
    for r in repos:
        if r["fork"] or r["name"] == USER:
            continue
        for lang, n in get(r["languages_url"]).items():
            totals[lang] = totals.get(lang, 0) + n
    return totals

def render(totals):
    top = sorted(totals.items(), key=lambda x: -x[1])[:6]
    total = sum(n for _, n in top) or 1
    h = 70 + max(len(top), 1) * 34 + 20
    body = ""
    if not top:
        body = f'<text x="30" y="90" font-size="15" fill="#d1d5db" {FONT}>No public code yet. Push a project and this card will fill in.</text>'
    for i, (lang, n) in enumerate(top):
        pct = n / total * 100
        y = 70 + i * 34
        c = COLORS[i % len(COLORS)]
        body += (f'<text x="30" y="{y+14}" font-size="14" fill="#f3f4f6" {FONT}>{escape(lang)}</text>'
                 f'<rect x="170" y="{y}" width="300" height="16" rx="8" fill="#ffffff" fill-opacity="0.08"/>'
                 f'<rect x="170" y="{y}" width="0" height="16" rx="8" fill="{c}"><animate attributeName="width" from="0" to="{pct*3:.1f}" begin="{i*0.15}s" dur="0.9s" fill="freeze"/></rect>'
                 f'<text x="485" y="{y+14}" font-size="13" fill="#a5b4fc" {FONT}>{pct:.1f}%</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="560" height="{h}" viewBox="0 0 560 {h}" role="img" aria-label="Top languages">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#1a1440"/></linearGradient>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b82f6"/><stop offset="0.5" stop-color="#8b5cf6"/><stop offset="1" stop-color="#14b8a6"/></linearGradient></defs>
<rect x="1.5" y="1.5" width="557" height="{h-3}" rx="16" fill="url(#bg)" stroke="url(#g)" stroke-width="2"/>
<text x="30" y="40" font-size="18" font-weight="700" fill="#f3f4f6" {FONT}>Top Languages</text>{body}</svg>'''

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(render(collect()))
