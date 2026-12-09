"""Generate the profile's SVG graphics in light and dark versions.

Run:  python3 scripts/build_assets.py
Writes assets/<name>-light.svg and assets/<name>-dark.svg.
One accent colour (deep teal) is used everywhere; edit THEMES to restyle.
"""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

THEMES = {
    "light": dict(
        bg="#FFFFFF", bg2="#F0FDFA", border="#D0D7DE", text="#1F2328",
        muted="#59636E", accent="#0F766E", accent_soft="#CCFBF1", line="#0F766E",
    ),
    "dark": dict(
        bg="#0D1117", bg2="#0B2523", border="#30363D", text="#E6EDF3",
        muted="#9198A1", accent="#2DD4BF", accent_soft="#134E4A", line="#2DD4BF",
    ),
}
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"


def e(s: str) -> str:
    return escape(s, {'"': "&quot;"})


def svg(w, h, title, desc, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-labelledby="t d" font-family="{FONT}">\n'
        f'<title id="t">{e(title)}</title><desc id="d">{e(desc)}</desc>\n{body}\n</svg>\n'
    )


# ---------------------------------------------------------------- hero
def neural_net(t, x0, y0, w, h):
    layers = [3, 5, 5, 4, 2]
    pts = []
    for i, n in enumerate(layers):
        x = x0 + i * w / (len(layers) - 1)
        col = [(x, y0 + h / 2 + (j - (n - 1) / 2) * (h / 5.2)) for j in range(n)]
        pts.append(col)
    out = []
    for a, b in zip(pts, pts[1:]):
        for (x1, y1) in a:
            for (x2, y2) in b:
                out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                           f'stroke="{t["line"]}" stroke-opacity="0.16" stroke-width="1"/>')
    # one highlighted path through the network
    path = [pts[0][1], pts[1][2], pts[2][1], pts[3][2], pts[4][0]]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in path)
    out.append(f'<path d="{d}" fill="none" stroke="{t["accent"]}" stroke-width="2" stroke-opacity="0.85"/>')
    hi = set(path)
    for col in pts:
        for p in col:
            fill = t["accent"] if p in hi else t["bg"]
            out.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="7" fill="{fill}" '
                       f'stroke="{t["accent"]}" stroke-width="1.6"/>')
    return "\n".join(out)


def hero(t):
    w, h = 1200, 300
    body = f"""
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{t['bg']}"/><stop offset="1" stop-color="{t['bg2']}"/></linearGradient></defs>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#g)" stroke="{t['border']}"/>
<rect x="64" y="78" width="40" height="4" rx="2" fill="{t['accent']}"/>
<text x="64" y="146" font-size="56" font-weight="700" fill="{t['text']}">Asad Ali Kanth</text>
<text x="64" y="192" font-size="24" fill="{t['accent']}" font-weight="600">AI/ML Engineer in training · LLM systems &amp; evaluation</text>
<text x="64" y="232" font-size="18" fill="{t['muted']}">BSc Computer Science (AI) · Taylor's University × UWE Bristol · Kuala Lumpur</text>
{neural_net(t, 830, 50, 300, 200)}
"""
    return svg(w, h, "Asad Ali Kanth: AI/ML Engineer in training, LLM systems and evaluation",
               "Banner with name, tagline and a simple neural-network line drawing.", body)


# ---------------------------------------------------------------- cards
CARDS = {
    "cargomind": dict(
        kicker="LLM · DOCUMENT AI", name="CargoMind", pitch="LLM shipment-document checker",
        metric="0.867 F1", lines=["on 30 synthetic held-out shipments",
                                  "86 planted discrepancies · 90.5% field accuracy",
                                  "Rule checks beat LLM-as-checker: 0.867 vs 0.439 F1"],
        chips=["Python", "FastAPI", "Gemini API", "React"]),
    "sentinelops": dict(
        kicker="LLM AGENTS · EVALUATION", name="SentinelOps", pitch="Tool-calling LLM agent + evaluation harness",
        metric="44/60 vs 33/60", lines=["A single LLM call beat the agent (p = 0.027)",
                                        "60 pre-registered synthetic scenarios",
                                        "Diagnosed cause: the agent skipped change records"],
        chips=["Python", "Tool calling", "Evaluation", "Streamlit"]),
    "sb-car-rental": dict(
        kicker="FREELANCE · FULL-STACK", name="SB Car Rental", pitch="Paid client platform for a car-rental business",
        metric="209", lines=["pgTAP database tests",
                             "Customer website + staff app",
                             "Public with the client's permission"],
        chips=["Next.js", "TypeScript", "Supabase", "PostgreSQL"]),
    "resnet-cifar10": dict(
        kicker="DEEP LEARNING · VISION", name="ResNet on CIFAR-10", pitch="Custom ResNet image classifier",
        metric="93.77%", lines=["accuracy · 0.937 macro F1 on a held-out split",
                                "Grad-CAM heatmaps explain predictions",
                                "Deep Learning group assignment (Group 11)"],
        chips=["Python", "TensorFlow", "Keras", "Grad-CAM"]),
}


def chip_w(s):
    return int(len(s) * 8 + 28)


def card(t, c):
    w, h = 480, 320
    chips, x = [], 24
    for s in c["chips"]:
        cw = chip_w(s)
        chips.append(f'<rect x="{x}" y="270" width="{cw}" height="28" rx="14" fill="{t["accent_soft"]}"/>'
                     f'<text x="{x + cw/2}" y="289" font-size="14" text-anchor="middle" fill="{t["text"]}">{e(s)}</text>')
        x += cw + 8
    l1, l2, l3 = c["lines"]
    body = f"""
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="{t['bg']}" stroke="{t['border']}"/>
<rect x="1" y="1" width="6" height="{h-2}" rx="3" fill="{t['accent']}"/>
<text x="24" y="40" font-size="13" font-weight="600" letter-spacing="1.4" fill="{t['accent']}">{e(c['kicker'])}</text>
<text x="456" y="40" font-size="14" text-anchor="end" fill="{t['muted']}">View repo ↗</text>
<text x="24" y="78" font-size="28" font-weight="700" fill="{t['text']}">{e(c['name'])}</text>
<text x="24" y="106" font-size="16" fill="{t['muted']}">{e(c['pitch'])}</text>
<text x="24" y="170" font-size="50" font-weight="700" fill="{t['accent']}">{e(c['metric'])}</text>
<text x="24" y="200" font-size="16" font-weight="600" fill="{t['text']}">{e(l1)}</text>
<text x="24" y="225" font-size="15" fill="{t['muted']}">{e(l2)}</text>
<text x="24" y="248" font-size="15" fill="{t['muted']}">{e(l3)}</text>
{''.join(chips)}
"""
    desc = f"{c['name']}: {c['pitch']}. {c['metric']} {l1}. {l2}. {l3}. Built with {', '.join(c['chips'])}."
    return svg(w, h, f"{c['name']} project card", desc, body)


# ---------------------------------------------------------------- timeline
TIMELINE = [
    ("Aug – Oct 2026", "BioStat Prime", "AI/ML Intern", "RAG assistant: +40 pp accuracy", False),
    ("Oct – Nov 2026", "SentinelOps", "LLM agent evaluation", "Baseline beat agent, p = 0.027", False),
    ("Nov 2026 – now", "CargoMind", "LLM document checking", "0.867 F1 on held-out set", True),
    ("Nov 2026 – now", "SB Car Rental", "Freelance full-stack", "209 pgTAP tests", True),
]


def timeline(t):
    w, h, y = 960, 210, 70
    xs = [120, 360, 600, 840]
    parts = [
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}"/>',
        f'<line x1="40" y1="{y}" x2="{xs[-1]}" y2="{y}" stroke="{t["accent"]}" stroke-width="2" stroke-opacity="0.5"/>',
        f'<line x1="{xs[-1]}" y1="{y}" x2="920" y2="{y}" stroke="{t["accent"]}" stroke-width="2" '
        f'stroke-opacity="0.5" stroke-dasharray="4 6"/>',
    ]
    for x, (when, name, role, note, now) in zip(xs, TIMELINE):
        parts.append(f'<text x="{x}" y="{y-24}" font-size="15" text-anchor="middle" fill="{t["muted"]}">{e(when)}</text>')
        if now:
            parts.append(f'<circle cx="{x}" cy="{y}" r="13" fill="none" stroke="{t["accent"]}" stroke-opacity="0.35" stroke-width="2"/>')
        parts.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{t["accent"]}"/>')
        parts.append(f'<text x="{x}" y="{y+42}" font-size="20" font-weight="700" text-anchor="middle" fill="{t["text"]}">{e(name)}</text>')
        parts.append(f'<text x="{x}" y="{y+66}" font-size="16" font-weight="600" text-anchor="middle" fill="{t["accent"]}">{e(role)}</text>')
        parts.append(f'<text x="{x}" y="{y+92}" font-size="15" text-anchor="middle" fill="{t["muted"]}">{e(note)}</text>')
    desc = "Timeline: " + "; ".join(f"{n}, {r}, {wh}: {no}" for wh, n, r, no, _ in TIMELINE) + "."
    return svg(w, h, "Experience timeline", desc, "\n".join(parts))


def main():
    for mode, t in THEMES.items():
        (OUT / f"hero-{mode}.svg").write_text(hero(t))
        (OUT / f"timeline-{mode}.svg").write_text(timeline(t))
        for key, c in CARDS.items():
            (OUT / f"card-{key}-{mode}.svg").write_text(card(t, c))
    print(sorted(p.name for p in OUT.glob("*.svg")))


if __name__ == "__main__":
    main()
