"""Generate the light/dark banner for each featured repository, in the profile's style.

Run:  python3 scripts/build_banners.py <repo-key> <out-dir>
Writes <out-dir>/banner-light.svg and <out-dir>/banner-dark.svg.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_assets import THEMES, e, svg  # noqa: E402

BANNERS = {
    "cargomind": dict(
        kicker="LLM · DOCUMENT AI", title="CargoMind",
        sub="Checks shipment documents against each other, with evidence for every finding",
        metric="0.867 F1", label="on 30 synthetic held-out shipments"),
    "sentinelops": dict(
        kicker="LLM AGENTS · EVALUATION", title="SentinelOps",
        sub="A tool-calling incident agent, and the pre-registered harness that tested it",
        metric="44/60 vs 33/60", label="single LLM call vs agent · p = 0.027"),
    "sb-car-rental": dict(
        kicker="FREELANCE · FULL-STACK", title="SB Car Rental",
        sub="Booking website and English/Arabic staff app for a car-rental business",
        metric="209", label="pgTAP database tests"),
    "resnet-cifar10": dict(
        kicker="DEEP LEARNING · VISION", title="ResNet on CIFAR-10",
        sub="A compact residual network built from scratch in TensorFlow/Keras",
        metric="93.77%", label="accuracy on a held-out split"),
}


def lattice(t, x0, y0, w, h):
    """Faint node grid behind the metric: the same line language as the profile hero."""
    out = []
    cols, rows = 7, 4
    pts = [(x0 + i * w / (cols - 1), y0 + j * h / (rows - 1)) for i in range(cols) for j in range(rows)]
    for (x, y) in pts:
        for (x2, y2) in pts:
            if 0 < x2 - x <= w / (cols - 1) + 1 and abs(y2 - y) <= h / (rows - 1) + 1:
                out.append(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" '
                           f'stroke="{t["line"]}" stroke-opacity="0.10"/>')
    for (x, y) in pts:
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="3.5" fill="{t["bg"]}" stroke="{t["accent"]}" stroke-opacity="0.35"/>')
    return "\n".join(out)


def banner(t, b):
    w, h = 1200, 260
    body = f"""
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{t['bg']}"/><stop offset="1" stop-color="{t['bg2']}"/></linearGradient></defs>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#g)" stroke="{t['border']}"/>
{lattice(t, 760, 40, 400, 180)}
<text x="56" y="70" font-size="15" font-weight="600" letter-spacing="1.8" fill="{t['accent']}">{e(b['kicker'])}</text>
<text x="56" y="130" font-size="54" font-weight="700" fill="{t['text']}">{e(b['title'])}</text>
<text x="56" y="172" font-size="20" fill="{t['muted']}">{e(b['sub'])}</text>
<rect x="56" y="200" width="40" height="4" rx="2" fill="{t['accent']}"/>
<rect x="830" y="78" width="320" height="108" rx="12" fill="{t['bg']}" fill-opacity="0.88" stroke="{t['border']}"/>
<text x="990" y="136" font-size="44" font-weight="700" text-anchor="middle" fill="{t['accent']}">{e(b['metric'])}</text>
<text x="990" y="164" font-size="15" text-anchor="middle" fill="{t['muted']}">{e(b['label'])}</text>
"""
    return svg(w, h, f"{b['title']}: {b['sub']}", f"{b['metric']} {b['label']}.", body)


def main():
    key, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for mode, t in THEMES.items():
        (out / f"banner-{mode}.svg").write_text(banner(t, BANNERS[key]))


if __name__ == "__main__":
    main()
