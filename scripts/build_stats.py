"""Render a small GitHub activity card (light + dark SVG) from PUBLIC data only.

Run by .github/workflows/profile-graphics.yml:  python3 scripts/build_stats.py <out_dir>
Needs GITHUB_TOKEN. Private repositories are filtered out explicitly, so the card
shows the same numbers whichever token runs it.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_assets import FONT, THEMES, e, svg  # noqa: E402

USER = os.environ.get("PROFILE_USER", "asad-104")
QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER) {
      totalCount
      nodes { languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
    }
    contributionsCollection {
      commitContributionsByRepository(maxRepositories: 100) {
        repository { isPrivate } contributions { totalCount }
      }
    }
  }
}"""
# Notebook bytes are mostly stored cell output, so they would swamp the language bar.
SKIP_LANGS = {"Jupyter Notebook"}


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def public_total(items):
    return sum(i["contributions"]["totalCount"] for i in items if not i["repository"]["isPrivate"])


def card(t, stats, langs):
    w, h = 520, 200
    ramp = [t["accent"], t["accent"] + "B3", t["accent"] + "73", t["accent"] + "40"]
    cols = []
    for i, (label, value) in enumerate(stats):
        x = 28 + i * 200
        cols.append(f'<text x="{x}" y="88" font-size="30" font-weight="700" fill="{t["text"]}">{value}</text>'
                    f'<text x="{x}" y="110" font-size="13" fill="{t["muted"]}">{e(label)}</text>')
    total = sum(s for _, s in langs) or 1
    bar, legend, x, lx = [], [], 28.0, 28
    for i, (name, size) in enumerate(langs):
        bw = (w - 56) * size / total
        bar.append(f'<rect x="{x:.1f}" y="136" width="{bw:.1f}" height="10" fill="{ramp[i]}"/>')
        x += bw
        label = f"{name} {100 * size / total:.0f}%"
        legend.append(f'<circle cx="{lx + 5}" cy="171" r="5" fill="{ramp[i]}"/>'
                      f'<text x="{lx + 15}" y="176" font-size="13" fill="{t["muted"]}">{e(label)}</text>')
        lx += int(len(label) * 7.4 + 36)
    body = f"""
<defs><clipPath id="c"><rect x="28" y="136" width="{w-56}" height="10" rx="5"/></clipPath></defs>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="{t['bg']}" stroke="{t['border']}"/>
<text x="28" y="40" font-size="12" font-weight="600" letter-spacing="1.4" fill="{t['accent']}">GITHUB ACTIVITY · PUBLIC REPOS</text>
{''.join(cols)}
<g clip-path="url(#c)">{''.join(bar)}</g>
{''.join(legend)}
"""
    desc = "; ".join(f"{label}: {v}" for label, v in stats) + ". Languages: " + \
        ", ".join(f"{n} {100 * s / total:.0f}%" for n, s in langs) + "."
    return svg(w, h, "GitHub activity in public repositories", desc, body)


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    out.mkdir(parents=True, exist_ok=True)
    u = fetch()
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            if name not in SKIP_LANGS:
                langs[name] = langs.get(name, 0) + edge["size"]
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:4]
    total = sum(v for _, v in top) or 1
    top = [(n, v) for n, v in top if v / total >= 0.01]
    cc = u["contributionsCollection"]
    stats = [
        ("Commits · past year", public_total(cc["commitContributionsByRepository"])),
        ("Public repos", u["repositories"]["totalCount"]),
    ]
    for mode, t in THEMES.items():
        (out / f"stats-{mode}.svg").write_text(card(t, stats, top))
    print(stats, top)


if __name__ == "__main__":
    main()
