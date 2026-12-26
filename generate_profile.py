import html
import json
from pathlib import Path

from fetch_github_data import fetch_all_github_data


CARD_BG = "#120e12"
CARD_BORDER = "#2d1a1e"
RED_BRIGHT = "#ef4444"
RED_MID = "#b91c1c"
RED_DIM = "#451217"
TEXT_MAIN = "#e5e7eb"
TEXT_MUTED = "#9ca3af"
FONT_MONO = "'JetBrains Mono', 'Fira Code', 'Consolas', monospace"


def render_git_log(logs: list[dict]) -> str:
    rows = []
    for i, item in enumerate(logs[:4]):
        y = 75 + i * 36
        h = html.escape(item["hash"])
        br = html.escape(item["branch"])
        msg = html.escape(item["msg"])
        tm = html.escape(item["time"])
        line = f'<line x1="34" y1="{y}" x2="34" y2="{y+36}" stroke="{RED_MID}" stroke-width="2"/>' if i < len(logs) - 1 else ""
        br_svg = f'<tspan fill="{RED_BRIGHT}"> {br}</tspan>' if br else ""
        rows.append(
            f'{line}'
            f'<rect x="29" y="{y-5}" width="10" height="10" rx="2" fill="{RED_BRIGHT}"/>'
            f'<text x="56" y="{y+4}" font-family="{FONT_MONO}" font-size="13">'
            f'<tspan fill="{RED_BRIGHT}">{h}</tspan>{br_svg}'
            f'<tspan fill="{TEXT_MAIN}"> {msg}</tspan></text>'
            f'<text x="860" y="{y+4}" text-anchor="end" font-family="{FONT_MONO}" font-size="12" fill="{TEXT_MUTED}">{tm}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 890 215" width="100%">
  <rect width="890" height="215" rx="10" fill="{CARD_BG}" stroke="{CARD_BORDER}" stroke-width="1.5"/>
  <text x="24" y="36" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="{TEXT_MAIN}">$ git log --graph</text>
  {''.join(rows)}
</svg>'''


def render_stack(stack: list[str]) -> str:
    items = []
    for idx, name in enumerate(stack[:16]):
        col = idx % 8
        row = idx // 8
        x = 24 + col * 106
        y = 56 + row * 74
        abbr = html.escape(name[:2].upper())
        label = html.escape(name)
        items.append(
            f'<rect x="{x}" y="{y}" width="96" height="64" rx="8" fill="#181216" stroke="{CARD_BORDER}" stroke-width="1"/>'
            f'<rect x="{x+32}" y="{y+10}" width="32" height="26" rx="5" fill="#27171b" stroke="{RED_MID}" stroke-width="1"/>'
            f'<text x="{x+48}" y="{y+28}" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{RED_BRIGHT}">{abbr}</text>'
            f'<text x="{x+48}" y="{y+53}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="{TEXT_MAIN}">{label}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 890 215" width="100%">
  <rect width="890" height="215" rx="10" fill="{CARD_BG}" stroke="{CARD_BORDER}" stroke-width="1.5"/>
  <text x="24" y="36" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="{TEXT_MAIN}">$ ls stack/</text>
  {''.join(items)}
</svg>'''


def render_stats_langs(st: dict, langs: list[dict]) -> str:
    max_val = max(st["commits"], st["stars"], st["repos"], st["prs"], st["issues"], 1)
    bars = [
        ("commits", st["commits"]),
        ("PRs", st["prs"]),
        ("issues", st["issues"]),
        ("stars", st["stars"]),
        ("repos", st["repos"]),
    ]
    bar_svg = []
    for i, (lbl, val) in enumerate(bars):
        bx = 44 + i * 76
        blocks = round((val / max_val) * 8) if val > 0 else 0
        if val > 0 and blocks == 0:
            blocks = 1
        for b in range(blocks):
            by = 195 - b * 14
            bar_svg.append(f'<rect x="{bx}" y="{by}" width="34" height="10" rx="2" fill="{RED_BRIGHT}"/>')
        top_y = 195 - blocks * 14 + 4 if blocks > 0 else 198
        bar_svg.append(f'<text x="{bx+17}" y="{top_y}" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{TEXT_MAIN}">{val}</text>')
        bar_svg.append(f'<text x="{bx+17}" y="226" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="{TEXT_MUTED}">{lbl}</text>')

    # 10x10 language grid proportional to real percentages
    grid_colors = []
    for l in langs:
        grid_colors.extend([l["color"]] * max(l["pct"], 0))
    while len(grid_colors) < 100:
        grid_colors.append("#52525b")

    cells = []
    for idx in range(100):
        r = idx // 10
        c = idx % 10
        cells.append(f'<rect x="{474 + c*17}" y="{58 + r*17}" width="13" height="13" rx="2" fill="{grid_colors[idx]}"/>')

    legend = []
    for i, l in enumerate(langs[:6]):
        ly = 70 + i * 27
        legend.append(
            f'<rect x="662" y="{ly-10}" width="10" height="10" rx="2" fill="{l["color"]}"/>'
            f'<text x="680" y="{ly}" font-family="{FONT_MONO}" font-size="12" fill="{TEXT_MAIN}">{html.escape(l["name"])}</text>'
            f'<text x="866" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" font-size="12" fill="{TEXT_MUTED}">{l["pct"]}%</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 890 250" width="100%">
  <rect x="0" y="0" width="435" height="250" rx="10" fill="{CARD_BG}" stroke="{CARD_BORDER}" stroke-width="1.5"/>
  <text x="24" y="36" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="{TEXT_MAIN}">$ git stats</text>
  {''.join(bar_svg)}

  <rect x="455" y="0" width="435" height="250" rx="10" fill="{CARD_BG}" stroke="{CARD_BORDER}" stroke-width="1.5"/>
  <text x="475" y="36" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="{TEXT_MAIN}">$ cloc --languages</text>
  {''.join(cells)}
  {''.join(legend)}
</svg>'''


def render_heatmap(hm: dict) -> str:
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    m_svg = [f'<text x="{30 + i*50}" y="66" font-family="{FONT_MONO}" font-size="11" fill="{TEXT_MUTED}">{m}</text>' for i, m in enumerate(months)]

    palette = ["#1d1418", "#451217", "#7f1d1d", "#b91c1c", "#ef4444"]
    days = hm.get("days", [])
    # Lấy 48 tuần gần nhất (336 ngày)
    recent_days = days[-336:] if len(days) >= 336 else days
    dots = []
    for idx, (_, lvl) in enumerate(recent_days):
        c = idx // 7
        r = idx % 7
        color = palette[min(max(lvl, 0), 4)]
        dots.append(f'<rect x="{26 + c*13}" y="{76 + r*13}" width="10" height="10" rx="2" fill="{color}"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 890 215" width="100%">
  <rect width="890" height="215" rx="10" fill="{CARD_BG}" stroke="{CARD_BORDER}" stroke-width="1.5"/>
  <text x="24" y="36" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="{TEXT_MAIN}">$ git log --since="1 year ago"</text>
  {''.join(m_svg)}
  {''.join(dots)}
  <text x="26" y="192" font-family="{FONT_MONO}" font-size="11" fill="{TEXT_MUTED}">live GitHub contribution graph</text>

  <text x="680" y="68" font-family="{FONT_MONO}" font-size="11" fill="{TEXT_MUTED}">total contributions</text>
  <text x="680" y="90" font-family="{FONT_MONO}" font-size="20" font-weight="700" fill="{RED_BRIGHT}">{hm["total_year"]:,}</text>

  <text x="680" y="126" font-family="{FONT_MONO}" font-size="11" fill="{TEXT_MUTED}">current streak</text>
  <text x="680" y="146" font-family="{FONT_MONO}" font-size="18" font-weight="700" fill="{RED_BRIGHT}">{hm["current_streak"]} days</text>

  <text x="680" y="180" font-family="{FONT_MONO}" font-size="11" fill="{TEXT_MUTED}">longest streak</text>
  <text x="680" y="198" font-family="{FONT_MONO}" font-size="18" font-weight="700" fill="{RED_BRIGHT}">{hm["longest_streak"]} days</text>
</svg>'''


def render_projects(projects: list[dict]) -> str:
    header_dots = [f'<rect x="{640 + i*12}" y="22" width="8" height="8" rx="2" fill="{RED_BRIGHT if i > 8 else RED_DIM}"/>' for i in range(18)]
    cards = []
    for idx, p in enumerate(projects[:4]):
        col = idx % 2
        row = idx // 2
        x = col * 455
        y = 66 + row * 155
        tags_svg = []
        tx = x + 20
        for t in p["tags"][:3]:
            tw = len(t) * 7 + 16
            tags_svg.append(
                f'<rect x="{tx}" y="{y+86}" width="{tw}" height="22" rx="4" fill="#23191d" stroke="{CARD_BORDER}" stroke-width="1"/>'
                f'<text x="{tx + tw/2}" y="{y+101}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="{TEXT_MAIN}">{html.escape(t)}</text>'
            )
            tx += tw + 8

        desc = html.escape(p["desc"])
        line1 = desc[:56]
        line2 = desc[56:112]
        cards.append(
            f'<rect x="{x}" y="{y}" width="435" height="140" rx="10" fill="{CARD_BG}" stroke="{CARD_BORDER}" stroke-width="1.5"/>'
            f'<rect x="{x+20}" y="{y+22}" width="10" height="10" rx="2" fill="{RED_BRIGHT}"/>'
            f'<text x="{x+38}" y="{y+32}" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="{TEXT_MAIN}">{html.escape(p["name"])}</text>'
            f'<text x="{x+20}" y="{y+56}" font-family="{FONT_MONO}" font-size="11.5" fill="{TEXT_MUTED}">{line1}</text>'
            f'<text x="{x+20}" y="{y+73}" font-family="{FONT_MONO}" font-size="11.5" fill="{TEXT_MUTED}">{line2}</text>'
            f'{"".join(tags_svg)}'
            f'<circle cx="{x+24}" cy="{y+123}" r="4" fill="{p["lang_color"]}"/>'
            f'<text x="{x+34}" y="{y+127}" font-family="{FONT_MONO}" font-size="11" fill="{TEXT_MUTED}">{html.escape(p["lang"])}</text>'
        )

    height = 66 + ((len(projects[:4]) + 1) // 2) * 155
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 890 {height}" width="100%">
  <rect x="0" y="0" width="890" height="50" rx="10" fill="{CARD_BG}" stroke="{CARD_BORDER}" stroke-width="1.5"/>
  <text x="24" y="31" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="{TEXT_MAIN}">$ ls projects/</text>
  {''.join(header_dots)}
  {''.join(cards)}
</svg>'''


def render_footer(socials: list[dict]) -> str:
    btns = []
    for i, s in enumerate(socials[:4]):
        bx = i * 227
        btns.append(
            f'<rect x="{bx}" y="0" width="209" height="44" rx="8" fill="{CARD_BG}" stroke="{CARD_BORDER}" stroke-width="1.5"/>'
            f'<text x="{bx+104}" y="27" text-anchor="middle" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{TEXT_MAIN}">{html.escape(s["label"])}</text>'
        )
    prog_dots = [f'<rect x="{24 + i*14}" y="94" width="10" height="14" rx="2" fill="{RED_BRIGHT if i > 38 else RED_MID}"/>' for i in range(60)]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 890 148" width="100%">
  {''.join(btns)}
  <rect x="0" y="58" width="890" height="88" rx="10" fill="{CARD_BG}" stroke="{CARD_BORDER}" stroke-width="1.5"/>
  <text x="24" y="84" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{TEXT_MAIN}">$ git push origin main</text>
  {''.join(prog_dots)}
  <text x="24" y="132" font-family="{FONT_MONO}" font-size="12" fill="{TEXT_MUTED}">Everything up-to-date</text>
</svg>'''


def main() -> None:
    base = Path(__file__).resolve().parent
    assets = base / "assets"
    assets.mkdir(exist_ok=True)
    cfg = json.loads((base / "profile_config.json").read_text(encoding="utf-8"))
    username = cfg.get("username", "NguyxnDwcTai")

    gh_data = fetch_all_github_data(username)

    (assets / "git_log.svg").write_text(render_git_log(gh_data["git_log"]), encoding="utf-8")
    (assets / "tech_stack.svg").write_text(render_stack(cfg["stack"]), encoding="utf-8")
    (assets / "git_stats_langs.svg").write_text(render_stats_langs(gh_data["stats"], gh_data["languages"]), encoding="utf-8")
    (assets / "git_heatmap.svg").write_text(render_heatmap(gh_data["heatmap"]), encoding="utf-8")
    (assets / "projects.svg").write_text(render_projects(gh_data["projects"]), encoding="utf-8")
    (assets / "social_footer.svg").write_text(render_footer(cfg["socials"]), encoding="utf-8")
    print("Generated all 6 profile SVG sections with live GitHub data.")


if __name__ == "__main__":
    main()
