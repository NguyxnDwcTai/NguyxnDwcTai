import json
import html
from pathlib import Path


def format_number(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def generate_svg(config: dict) -> str:
    title = html.escape(config.get("title", "JUJUTSU FILE"))
    name = html.escape(config.get("name", "NguyxnDwcTai"))
    handle = html.escape(config.get("handle", "@NguyxnDwcTai"))
    tags = " • ".join(html.escape(t) for t in config.get("tags", ["AI", "Python", "RAG"]))

    contributions = int(config.get("contributions", 1296))
    remaining = int(config.get("next_rank_remaining", 204))
    next_rank = html.escape(config.get("next_rank_name", "Đặc Cấp"))
    total = max(contributions + remaining, 1)
    progress_width = int(round((contributions / total) * 420))

    grade_kanji = html.escape(config.get("grade_kanji", "一級"))
    grade_label = html.escape(config.get("grade_label", "GRADE 1"))

    stats = config.get("stats", [])
    while len(stats) < 4:
        stats.append({"value": "-", "label": "-", "has_icon": False})

    stat_x_positions = [165, 420, 665, 915]
    stats_svg = []
    for i, stat in enumerate(stats[:4]):
        x = stat_x_positions[i]
        val = html.escape(str(stat.get("value", "")))
        lbl = html.escape(str(stat.get("label", "")))
        stats_svg.append(
            f'<text x="{x}" y="535" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" '
            f'font-size="26" font-weight="700" fill="#F8FAFC">{val}</text>'
            f'<text x="{x}" y="563" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" '
            f'font-size="16" font-weight="400" fill="#CBD5E1">{lbl}</text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 600" width="100%" height="100%">
  <defs>
    <!-- Nền giấy Washi -->
    <linearGradient id="paperBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F7F5EE"/>
      <stop offset="50%" stop-color="#F2EFE6"/>
      <stop offset="100%" stop-color="#E8E3D5"/>
    </linearGradient>

    <!-- Vòng tròn năng lượng xanh -->
    <radialGradient id="cursedAura" cx="50%" cy="50%" r="50%">
      <stop offset="45%" stop-color="#60A5FA" stop-opacity="0.15"/>
      <stop offset="72%" stop-color="#2563EB" stop-opacity="0.55"/>
      <stop offset="86%" stop-color="#1D4ED8" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="#1E3A8A" stop-opacity="0"/>
    </radialGradient>

    <!-- Thanh tiến trình -->
    <linearGradient id="progressGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#2563EB"/>
      <stop offset="75%" stop-color="#38BDF8"/>
      <stop offset="100%" stop-color="#67E8F9"/>
    </linearGradient>

    <!-- Glow filter -->
    <filter id="blueGlow" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="8" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>

    <filter id="softShadow" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0F172A" flood-opacity="0.18"/>
    </filter>

    <clipPath id="avatarClip">
      <rect x="78" y="138" width="204" height="204" rx="10"/>
    </clipPath>
  </defs>

  <!-- Nền chính -->
  <rect width="1200" height="495" fill="url(#paperBg)"/>

  <!-- Họa tiết mây góc trên phải -->
  <g opacity="0.22" stroke="#1E293B" stroke-width="2" fill="none">
    <path d="M920,25 Q960,5 1010,25 T1100,20 T1195,35"/>
    <path d="M960,55 Q1005,35 1055,55 T1150,50 T1205,65"/>
    <path d="M1030,85 Q1070,68 1120,85 T1195,80"/>
  </g>

  <!-- Họa tiết sóng biển góc dưới trái -->
  <g opacity="0.24" stroke="#1E293B" stroke-width="2.2" fill="none">
    <path d="M-10,470 Q55,390 125,435 T265,445 T400,485"/>
    <path d="M-10,490 Q70,425 145,460 T290,470"/>
    <path d="M25,430 Q65,375 110,400"/>
    <circle cx="88" cy="392" r="3" fill="#1E293B"/>
    <circle cx="102" cy="384" r="2.2" fill="#1E293B"/>
    <circle cx="118" cy="394" r="2.5" fill="#1E293B"/>
  </g>

  <!-- Chùa mờ góc dưới phải -->
  <g opacity="0.16" fill="#334155" transform="translate(950, 365)">
    <path d="M35,120 L165,120 L155,95 L45,95 Z"/>
    <path d="M20,95 Q100,65 180,95 L165,82 Q100,55 35,82 Z"/>
    <path d="M45,70 Q100,45 155,70 L142,58 Q100,38 58,58 Z"/>
    <rect x="96" y="28" width="8" height="20"/>
  </g>

  <!-- Chim bay -->
  <g fill="#1E293B" opacity="0.75">
    <path d="M310,70 Q320,62 328,70 Q336,62 346,70 Q336,67 328,74 Q320,67 310,70 Z"/>
    <path d="M355,95 Q363,89 370,95 Q377,89 385,95 Q377,93 370,98 Q363,93 355,95 Z"/>
    <path d="M870,92 Q880,84 888,92 Q896,84 906,92 Q896,89 888,96 Q880,89 870,92 Z"/>
    <path d="M855,375 Q867,366 876,375 Q885,366 897,375 Q885,372 876,380 Q867,372 855,375 Z"/>
  </g>

  <!-- Vòng tròn năng lượng xanh ở giữa -->
  <g transform="translate(600, 245)">
    <circle cx="0" cy="0" r="220" fill="url(#cursedAura)"/>
    <circle cx="0" cy="0" r="185" fill="none" stroke="#3B82F6" stroke-width="4" opacity="0.65" filter="url(#blueGlow)"/>
    <circle cx="0" cy="0" r="165" fill="none" stroke="#93C5FD" stroke-width="1.5" stroke-dasharray="18 10" opacity="0.6"/>
  </g>

  <!-- Khung Avatar bên trái -->
  <g filter="url(#softShadow)">
    <rect x="70" y="130" width="220" height="220" rx="14" fill="#0F172A" stroke="#1E3A8A" stroke-width="3"/>
    <rect x="78" y="138" width="204" height="204" rx="10" fill="#1E293B"/>
    <!-- Avatar tối giản phong cách Gojo / Mèo -->
    <g clip-path="url(#avatarClip)">
      <rect x="78" y="138" width="204" height="204" fill="#1E293B"/>
      <circle cx="180" cy="230" r="62" fill="#E2E8F0"/>
      <!-- Tóc trắng -->
      <path d="M115,215 L105,170 L138,185 L155,150 L180,175 L205,150 L222,185 L255,170 L245,215 Z" fill="#F8FAFC"/>
      <!-- Bịt mắt đen -->
      <rect x="122" y="205" width="116" height="30" rx="8" fill="#0F172A"/>
      <!-- Miệng mèo -->
      <path d="M168,255 Q174,262 180,255 Q186,262 192,255" stroke="#334155" stroke-width="3" fill="none" stroke-linecap="round"/>
      <!-- Cổ áo -->
      <path d="M110,342 L135,280 L180,295 L225,280 L250,342 Z" fill="#312E81"/>
    </g>
  </g>

  <!-- Nội dung chính ở giữa -->
  <g>
    <text x="345" y="168" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="58" font-weight="900" font-style="italic" fill="#0F172A" letter-spacing="1.5">{title}</text>
    <text x="345" y="220" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="34" font-weight="800" fill="#0F172A">
      {name} <tspan fill="#1E40AF" font-weight="700">/ {handle}</tspan>
    </text>
    <text x="345" y="264" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="25" font-weight="500" fill="#1E293B">{tags}</text>

    <!-- Thanh tiến trình -->
    <rect x="345" y="295" width="420" height="14" rx="7" fill="#1E293B" opacity="0.85"/>
    <rect x="345" y="295" width="{progress_width}" height="14" rx="7" fill="url(#progressGrad)" filter="url(#blueGlow)"/>

    <!-- Thông số đóng góp -->
    <text x="345" y="338" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="18" fill="#0F172A">
      <tspan font-weight="800">{format_number(contributions)}</tspan> đóng góp
    </text>
    <text x="765" y="338" text-anchor="end" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="18" fill="#0F172A">
      Còn <tspan font-weight="800">{format_number(remaining)}</tspan> để lên <tspan font-weight="800">{next_rank}</tspan>
    </text>
  </g>

  <!-- Con dấu đỏ bên phải -->
  <g transform="translate(1015, 245) rotate(-12)" opacity="0.88">
    <circle cx="0" cy="0" r="88" fill="none" stroke="#B91C1C" stroke-width="5"/>
    <circle cx="0" cy="0" r="78" fill="none" stroke="#B91C1C" stroke-width="2"/>
    <text x="0" y="10" text-anchor="middle" font-family="SimSun, Noto Serif JP, serif" font-size="60" font-weight="900" fill="#B91C1C">{grade_kanji}</text>
    <text x="0" y="48" text-anchor="middle" font-family="Segoe UI, Roboto, Arial, sans-serif" font-size="22" font-weight="800" fill="#B91C1C" letter-spacing="1.5">{grade_label}</text>
  </g>

  <!-- Thanh Footer tối bên dưới -->
  <rect x="0" y="495" width="1200" height="105" fill="#0F172A"/>
  <line x1="0" y1="495" x2="1200" y2="495" stroke="#1E3A8A" stroke-width="2"/>

  <!-- Icon Vô Hạn -->
  <g transform="translate(102, 547)" filter="url(#blueGlow)">
    <circle cx="0" cy="0" r="26" fill="#0284C7" fill-opacity="0.2" stroke="#38BDF8" stroke-width="2.5"/>
    <path d="M-12,0 C-12,-8 -3,-8 0,0 C3,8 12,8 12,0 C12,-8 3,-8 0,0 C-3,8 -12,8 -12,0 Z" fill="none" stroke="#7DD3FC" stroke-width="3"/>
  </g>

  <!-- Đường ngăn cách 4 cột -->
  <line x1="365" y1="518" x2="365" y2="576" stroke="#334155" stroke-width="1.5"/>
  <line x1="615" y1="518" x2="615" y2="576" stroke="#334155" stroke-width="1.5"/>
  <line x1="865" y1="518" x2="865" y2="576" stroke="#334155" stroke-width="1.5"/>

  <!-- 4 cột thống kê -->
  {''.join(stats_svg)}
</svg>
'''
    return svg


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    config_path = base_dir / "banner_config.json"
    output_path = base_dir / "jujutsu_banner.svg"

    config = json.loads(config_path.read_text(encoding="utf-8"))
    svg_content = generate_svg(config)
    output_path.write_text(svg_content, encoding="utf-8")
    print(f"Generated {output_path.name} successfully.")


if __name__ == "__main__":
    main()
