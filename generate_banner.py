import base64
import html
import json
from pathlib import Path

from fetch_stats import fetch_github_contributions


RANKS = [
    (200, "Cấp 3", "四級", "GRADE 4"),
    (500, "Cấp 2", "三級", "GRADE 3"),
    (1000, "Cấp 1", "二級", "GRADE 2"),
    (1500, "Đặc Cấp", "一級", "GRADE 1"),
    (float("inf"), "Đặc Cấp", "特級", "SPECIAL"),
]


def format_number(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def get_rank_info(contributions: int) -> tuple[int, str, str, str, float]:
    prev_threshold = 0
    for threshold, next_rank_name, kanji, grade_label in RANKS:
        if contributions < threshold:
            remaining = int(threshold - contributions)
            span = max(threshold - prev_threshold, 1)
            progress = min(max((contributions - prev_threshold) / span, 0.04), 1.0)
            return remaining, next_rank_name, kanji, grade_label, progress
        prev_threshold = threshold
    return 0, "Đặc Cấp", "特級", "SPECIAL", 1.0


def generate_svg(config: dict, stats: dict, bg_base64: str) -> str:
    name = html.escape(config.get("name", "NguyxnDwcTai"))
    handle = html.escape(config.get("handle", "@NguyxnDwcTai"))
    tags = " • ".join(html.escape(t) for t in config.get("tags", ["AI", "Python", "RAG"]))

    contributions = int(stats.get("total_year", 0))
    longest_streak = int(stats.get("longest_streak", 0))
    current_streak = int(stats.get("current_streak", 0))
    active_30 = int(stats.get("active_30", 0))

    remaining, next_rank, grade_kanji, grade_label, progress = get_rank_info(contributions)
    bar_total_w = 824
    bar_fill_w = int(round(bar_total_w * progress))

    remaining_text = (
        f'Còn <tspan font-weight="800">{format_number(remaining)}</tspan> để lên <tspan font-weight="800">{html.escape(next_rank)}</tspan>'
        if remaining > 0
        else '<tspan font-weight="800">Đã đạt Đặc Cấp</tspan>'
    )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 2000 1125" width="100%" height="100%">
  <defs>
    <linearGradient id="progressGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#2563EB"/>
      <stop offset="70%" stop-color="#38BDF8"/>
      <stop offset="100%" stop-color="#67E8F9"/>
    </linearGradient>
    <linearGradient id="midOverlay" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#EAECEF" stop-opacity="0.96"/>
      <stop offset="50%" stop-color="#D7E3F5" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#DCE6F5" stop-opacity="0.96"/>
    </linearGradient>
    <filter id="blueGlow" x="-20%" y="-40%" width="140%" height="180%">
      <feGaussianBlur stdDeviation="6" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <!-- Nền ảnh gốc 100% -->
  <image href="data:image/jpeg;base64,{bg_base64}" x="0" y="0" width="2000" height="1125"/>

  <!-- Che & thay thế Tên + @handle -->
  <rect x="575" y="392" width="760" height="82" rx="8" fill="url(#midOverlay)"/>
  <text x="590" y="456" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="60" font-weight="800" fill="#111827">
    {name} <tspan fill="#1E40AF" font-weight="700">/ {handle}</tspan>
  </text>

  <!-- Che & thay thế Tags (AI • Python • RAG) -->
  <rect x="575" y="492" width="680" height="72" rx="8" fill="url(#midOverlay)"/>
  <text x="590" y="546" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="44" font-weight="500" fill="#1F2937">{tags}</text>

  <!-- Che & thay thế Thanh tiến trình + Text đóng góp -->
  <rect x="575" y="582" width="855" height="105" rx="8" fill="url(#midOverlay)"/>
  <rect x="590" y="596" width="{bar_total_w}" height="24" rx="12" fill="#1E293B" opacity="0.9"/>
  <rect x="590" y="596" width="{bar_fill_w}" height="24" rx="12" fill="url(#progressGrad)" filter="url(#blueGlow)"/>

  <text x="590" y="665" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="31" fill="#111827">
    <tspan font-weight="800">{format_number(contributions)}</tspan> đóng góp
  </text>
  <text x="1414" y="665" text-anchor="end" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="31" fill="#111827">
    {remaining_text}
  </text>

  <!-- Che & thay thế 4 cột thống kê ở thanh Footer tối (#0F1624) -->
  <!-- Cột 1: Kỷ lục X ngày -->
  <rect x="275" y="1020" width="290" height="50" fill="#0F1624"/>
  <text x="285" y="1056" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="30" font-weight="400" fill="#CBD5E1">Kỷ lục {longest_streak} ngày</text>

  <!-- Cột 2: Chuỗi hiện tại -->
  <rect x="735" y="948" width="280" height="65" fill="#0F1624"/>
  <text x="742" y="1002" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="48" font-weight="700" fill="#F8FAFC">{current_streak} ngày</text>

  <!-- Cột 3: Ngày hoạt động -->
  <rect x="1150" y="948" width="280" height="65" fill="#0F1624"/>
  <text x="1158" y="1002" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="48" font-weight="700" fill="#F8FAFC">{active_30} / 30</text>

  <!-- Cột 4: Đóng góp năm qua -->
  <rect x="1590" y="948" width="280" height="65" fill="#0F1624"/>
  <text x="1598" y="1002" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="48" font-weight="700" fill="#F8FAFC">{format_number(contributions)}</text>
</svg>
'''
    return svg


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    config_path = base_dir / "banner_config.json"
    template_path = base_dir / "assets" / "banner_template.jpg"
    output_path = base_dir / "jujutsu_banner.svg"

    config = json.loads(config_path.read_text(encoding="utf-8"))
    username = config.get("github_username", "NguyxnDwcTai")

    try:
        stats = fetch_github_contributions(username)
    except Exception as exc:
        print(f"Warning: could not fetch live GitHub stats ({exc}), using fallback.")
        stats = {
            "total_year": config.get("contributions", 0),
            "longest_streak": 0,
            "current_streak": 0,
            "active_30": 0,
        }

    bg_base64 = base64.b64encode(template_path.read_bytes()).decode("ascii")
    svg_content = generate_svg(config, stats, bg_base64)
    output_path.write_text(svg_content, encoding="utf-8")
    print(f"Generated {output_path.name} with live stats: {stats}")


if __name__ == "__main__":
    main()
