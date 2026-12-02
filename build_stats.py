"""Draws the profile's stats, languages and activity cards from your own GitHub data.

Runs inside the daily GitHub Action (no outside stats service needed).
Usage: GITHUB_TOKEN=... python scripts/build_stats.py <username> <output_dir>
Uses only the Python standard library.
"""
import json
import os
import sys
import urllib.request
from datetime import date

BOARD, EDGE, CHIP, CHIP_EDGE = "#0c2b21", "#1d4a3a", "#17191d", "#2c3036"
GOLD, GOLD_T, SILK, DIM, LED = "#d4af37", "#c9a227", "#e8efe9", "#7f9a8e", "#5cff9d"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "Segoe UI,Helvetica,Arial,sans-serif"
RM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

QUERY = """
query($login:String!){
  user(login:$login){
    followers{totalCount}
    contributionsCollection{
      totalCommitContributions totalPullRequestContributions totalIssueContributions
      contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } }
    }
    repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
      totalCount
      nodes{ stargazerCount languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } }
    }
  }
}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-cards"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if "errors" in out:
        raise SystemExit(f"GitHub API error: {out['errors']}")
    return out["data"]["user"]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def board(w, h, inner, label):
    dots = "".join(
        f'<circle cx="{x}" cy="{y}" r="0.9" fill="#1f5442"/>'
        for x in range(24, w, 24) for y in range(24, h, 24)
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">'
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{BOARD}" stroke="{EDGE}" stroke-width="2"/>{dots}{inner}</svg>'
    )


def stats_card(u):
    c = u["contributionsCollection"]
    stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
    rows = [
        ("contributions, last year", c["contributionCalendar"]["totalContributions"]),
        ("commits", c["totalCommitContributions"]),
        ("pull requests", c["totalPullRequestContributions"]),
        ("issues", c["totalIssueContributions"]),
        ("public repos", u["repositories"]["totalCount"]),
        ("stars earned", stars),
    ]
    w, h = 440, 220
    css = f"""<style>
.k{{font:12.5px {MONO};fill:{SILK}}} .v{{font:700 15px {SANS};fill:#f2f2ee}}
.t{{font:700 16px {SANS};fill:{GOLD}}}
.led{{animation:b 2.4s ease-in-out infinite}} @keyframes b{{50%{{opacity:.25}}}}
.row{{animation:in .5s ease-out backwards}} @keyframes in{{from{{opacity:0}}}}
{RM}</style>"""
    s = [css, f'<text class="t" x="28" y="40">GitHub stats</text>',
         f'<circle class="led" cx="{w-32}" cy="35" r="5" fill="{LED}"/>']
    for i, (k, v) in enumerate(rows):
        y = 74 + i * 24
        s.append(
            f'<g class="row" style="animation-delay:{0.1+i*0.08:.2f}s">'
            f'<rect x="28" y="{y-9}" width="8" height="8" rx="1.5" fill="{GOLD}"/>'
            f'<text class="k" x="46" y="{y}">{k}</text>'
            f'<line x1="{46+len(k)*7.6+8}" y1="{y-4}" x2="{w-90}" y2="{y-4}" stroke="{GOLD_T}" stroke-opacity=".35" stroke-dasharray="2 4"/>'
            f'<text class="v" x="{w-28}" y="{y+1}" text-anchor="end">{v:,}</text></g>'
        )
    label = "GitHub stats: " + ", ".join(f"{k} {v}" for k, v in rows)
    return board(w, h, "".join(s), label)


def langs_card(u):
    totals = {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            t = totals.setdefault(n, [0, e["node"]["color"] or DIM])
            t[0] += e["size"]
    top = sorted(totals.items(), key=lambda kv: -kv[1][0])[:6]
    total = sum(v[0] for _, v in top) or 1
    w, h = 440, 220
    css = f"""<style>
.k{{font:12.5px {MONO};fill:{SILK}}} .p{{font:12px {MONO};fill:{DIM}}}
.t{{font:700 16px {SANS};fill:{GOLD}}}
.seg{{transform-box:fill-box;transform-origin:left;animation:grow .8s cubic-bezier(.2,.7,.2,1) backwards}}
@keyframes grow{{from{{transform:scaleX(0)}}}}
{RM}</style>"""
    s = [css, f'<text class="t" x="28" y="40">Most used languages</text>']
    x, bw = 28.0, w - 56
    s.append(f'<rect x="28" y="58" width="{bw}" height="10" rx="5" fill="{CHIP}"/>')
    for i, (n, (sz, col)) in enumerate(top):
        seg = bw * sz / total
        s.append(f'<rect class="seg" style="animation-delay:{i*0.12:.2f}s" x="{x:.1f}" y="58" width="{max(seg-1.5,1):.1f}" height="10" fill="{col}"/>')
        x += seg
    for i, (n, (sz, col)) in enumerate(top):
        cx = 28 + (i % 2) * 200
        y = 104 + (i // 2) * 30
        s.append(f'<circle cx="{cx+5}" cy="{y-4}" r="5" fill="{col}"/>'
                 f'<text class="k" x="{cx+18}" y="{y}">{esc(n)}</text>'
                 f'<text class="p" x="{cx+180}" y="{y}" text-anchor="end">{100*sz/total:.1f}%</text>')
    if not top:
        s.append(f'<text class="k" x="28" y="110">No public code yet</text>')
    label = "Most used languages: " + ", ".join(f"{n} {100*v[0]/total:.1f}%" for n, v in top)
    return board(w, h, "".join(s), label)


def activity_card(u, days_shown=60):
    days = [d for wk in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in wk["contributionDays"]]
    days = days[-days_shown:]
    w, h = 900, 240
    l, r, t, b = 56, 28, 58, 40
    pw, ph = w - l - r, h - t - b
    top = max([d["contributionCount"] for d in days] + [4])
    step = pw / max(len(days) - 1, 1)
    pts = [(l + i * step, t + ph - ph * d["contributionCount"] / top) for i, d in enumerate(days)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"M{l},{t+ph} L" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f" L{l+pw},{t+ph} Z"
    total = sum(d["contributionCount"] for d in days)
    css = f"""<style>
.t{{font:700 16px {SANS};fill:{GOLD}}} .ax{{font:11px {MONO};fill:{DIM}}}
.trace{{fill:none;stroke:{GOLD};stroke-width:2.2;stroke-linejoin:round;stroke-dasharray:3000;animation:draw 2.4s ease-out backwards}}
@keyframes draw{{from{{stroke-dashoffset:3000}}}}
.scan{{animation:scan 5s linear infinite}} @keyframes scan{{from{{transform:translateX(0)}}to{{transform:translateX({pw}px)}}}}
{RM}</style>"""
    s = [css, f'<text class="t" x="{l-28}" y="36">Contributions, last {days_shown} days</text>',
         f'<text class="ax" x="{w-r}" y="36" text-anchor="end">{total} total</text>',
         f'<rect x="{l}" y="{t}" width="{pw}" height="{ph}" rx="6" fill="{CHIP}" stroke="{CHIP_EDGE}"/>']
    for g in range(1, 4):  # scope grid
        gy = t + ph * g / 4
        s.append(f'<line x1="{l}" y1="{gy:.1f}" x2="{l+pw}" y2="{gy:.1f}" stroke="#2a3a33" stroke-dasharray="3 5"/>')
    s.append(f'<text class="ax" x="{l-10}" y="{t+8}" text-anchor="end">{top}</text>'
             f'<text class="ax" x="{l-10}" y="{t+ph}" text-anchor="end">0</text>')
    s.append(f'<path d="{area}" fill="{GOLD}" fill-opacity=".12"/>')
    s.append(f'<polyline class="trace" points="{line}"/>')
    s.append(f'<rect class="scan" x="{l}" y="{t}" width="2" height="{ph}" fill="{LED}" opacity=".45"/>')
    if days:
        fmt = lambda d: date.fromisoformat(d).strftime("%b %d")
        s.append(f'<text class="ax" x="{l}" y="{h-16}">{fmt(days[0]["date"])}</text>'
                 f'<text class="ax" x="{l+pw}" y="{h-16}" text-anchor="end">{fmt(days[-1]["date"])}</text>')
        lx, ly = pts[-1]
        s.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="4" fill="{LED}"/>')
    label = f"Line chart of daily contributions over the last {days_shown} days, {total} in total, peak {top} in a day"
    return board(w, h, "".join(s), label)


def main():
    login, out = sys.argv[1], sys.argv[2]
    u = fetch(login, os.environ["GITHUB_TOKEN"]) if login != "--sample" else json.load(open(out + "/sample.json"))
    os.makedirs(out, exist_ok=True)
    for name, fn in [("stats.svg", stats_card), ("langs.svg", langs_card), ("activity.svg", activity_card)]:
        with open(os.path.join(out, name), "w") as f:
            f.write(fn(u))
    print("wrote stats.svg, langs.svg, activity.svg to", out)


if __name__ == "__main__":
    main()
