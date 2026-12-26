import urllib.request
import re
from datetime import datetime, timedelta


def fetch_github_contributions(username: str) -> dict:
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html_text = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")

    # Tổng đóng góp năm qua
    total_match = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html_text)
    total_year = int(total_match.group(1).replace(",", "")) if total_match else 0

    # Parse từng ngày: data-date="YYYY-MM-DD" và data-level="0..4"
    day_matches = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d+)"', html_text)
    if not day_matches:
        day_matches = re.findall(r'data-level="(\d+)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html_text)
        day_matches = [(d, lvl) for lvl, d in day_matches]

    days = sorted((d, int(lvl) > 0) for d, lvl in day_matches)

    # Tính kỷ lục chuỗi dài nhất
    longest_streak = 0
    current_run = 0
    for _, active in days:
        if active:
            current_run += 1
            if current_run > longest_streak:
                longest_streak = current_run
        else:
            current_run = 0

    # Tính chuỗi hiện tại (tính từ hôm nay hoặc hôm qua lùi lại)
    current_streak = 0
    if days:
        idx = len(days) - 1
        # Nếu hôm nay chưa có đóng góp, kiểm tra từ hôm qua
        if not days[idx][1] and idx > 0:
            idx -= 1
        while idx >= 0 and days[idx][1]:
            current_streak += 1
            idx -= 1

    # Số ngày hoạt động trong 30 ngày gần nhất
    last_30 = days[-30:] if len(days) >= 30 else days
    active_30 = sum(1 for _, active in last_30 if active)

    return {
        "total_year": total_year,
        "longest_streak": longest_streak,
        "current_streak": current_streak,
        "active_30": active_30,
    }


if __name__ == "__main__":
    stats = fetch_github_contributions("NguyxnDwcTai")
    print(stats)
