import json
import os
import re
import urllib.request
from datetime import datetime, timezone


def _gh_get(url: str) -> dict | list:
    headers = {
        "User-Agent": "NguyxnDwcTai-Profile-Bot",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _relative_time(iso_str: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        days = (datetime.now(timezone.utc) - dt).days
        if days <= 0:
            return "today"
        if days == 1:
            return "yesterday"
        if days < 7:
            return f"{days} days ago"
        if days < 30:
            return f"{days // 7}w ago"
        if days < 365:
            return f"{days // 30}mo ago"
        return str(dt.year)
    except Exception:
        return "recently"


def fetch_contributions(username: str) -> dict:
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html_text = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")

    total_m = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html_text)
    total_year = int(total_m.group(1).replace(",", "")) if total_m else 0

    day_matches = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d+)"', html_text)
    if not day_matches:
        day_matches = re.findall(r'data-level="(\d+)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html_text)
        day_matches = [(d, lvl) for lvl, d in day_matches]

    days = sorted((d, int(lvl)) for d, lvl in day_matches)

    longest_streak = 0
    run = 0
    for _, lvl in days:
        if lvl > 0:
            run += 1
            longest_streak = max(longest_streak, run)
        else:
            run = 0

    current_streak = 0
    if days:
        idx = len(days) - 1
        if days[idx][1] == 0 and idx > 0:
            idx -= 1
        while idx >= 0 and days[idx][1] > 0:
            current_streak += 1
            idx -= 1

    return {
        "total_year": total_year,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "days": days,
    }


def fetch_all_github_data(username: str) -> dict:
    user = _gh_get(f"https://api.github.com/users/{username}")
    repos = _gh_get(f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated")
    events = _gh_get(f"https://api.github.com/users/{username}/events/public?per_page=30")

    # 1. Git log from recent PushEvents / CreateEvents
    git_log = []
    for ev in events:
        if ev.get("type") == "PushEvent":
            repo_name = ev["repo"]["name"].split("/")[-1]
            commits = ev.get("payload", {}).get("commits", [])
            for c in reversed(commits):
                git_log.append({
                    "hash": c["sha"][:7],
                    "branch": "(HEAD -> main)" if not git_log else "",
                    "msg": f"{repo_name}: {c['message'].splitlines()[0]}"[:52],
                    "time": _relative_time(ev["created_at"]),
                })
                if len(git_log) >= 4:
                    break
        if len(git_log) >= 4:
            break

    if len(git_log) < 4:
        for r in repos[: 4 - len(git_log)]:
            git_log.append({
                "hash": str(r["id"])[:7],
                "branch": "(HEAD -> main)" if not git_log else "",
                "msg": f"repo: {r['name']}"[:52],
                "time": _relative_time(r["updated_at"]),
            })

    # 2. Stats
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    public_repos = user.get("public_repos", len(repos))
    try:
        prs = _gh_get(f"https://api.github.com/search/issues?q=author:{username}+type:pr").get("total_count", 0)
        issues = _gh_get(f"https://api.github.com/search/issues?q=author:{username}+type:issue").get("total_count", 0)
    except Exception:
        prs, issues = 0, 0

    contrib = fetch_contributions(username)

    # 3. Languages aggregation
    lang_bytes: dict[str, int] = {}
    for r in repos:
        if r.get("fork"):
            continue
        lang = r.get("language")
        if lang:
            lang_bytes[lang] = lang_bytes.get(lang, 0) + max(r.get("size", 1), 1)

    total_lang = max(sum(lang_bytes.values()), 1)
    sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)
    colors = ["#ef4444", "#dc2626", "#b91c1c", "#991b1b", "#7f1d1d", "#52525b"]
    languages = []
    other_pct = 0
    for i, (lname, lval) in enumerate(sorted_langs):
        pct = round((lval / total_lang) * 100)
        if i < 5 and pct > 0:
            languages.append({"name": lname[:14], "pct": pct, "color": colors[i]})
        else:
            other_pct += pct
    if other_pct > 0 or not languages:
        languages.append({"name": "Other", "pct": max(other_pct, 100 if not languages else 0), "color": "#52525b"})

    # 4. Projects (top 4 non-profile repos, or all if <=4)
    filtered_repos = [r for r in repos if r["name"].lower() != username.lower()]
    if not filtered_repos:
        filtered_repos = repos
    filtered_repos.sort(key=lambda r: (r.get("stargazers_count", 0), r.get("updated_at", "")), reverse=True)

    lang_color_map = {
        "C#": "#178600",
        "C++": "#f34b7d",
        "Python": "#3572A5",
        "JavaScript": "#f1e05a",
        "TypeScript": "#3178c6",
        "HTML": "#e34c26",
        "GDScript": "#355570",
    }
    projects = []
    for r in filtered_repos[:4]:
        lang = r.get("language") or "Code"
        projects.append({
            "name": r["name"][:36],
            "desc": (r.get("description") or "No description provided.")[:110],
            "tags": (r.get("topics") or [lang])[:3],
            "lang": lang,
            "lang_color": lang_color_map.get(lang, "#ef4444"),
        })

    return {
        "git_log": git_log,
        "stats": {
            "commits": contrib["total_year"],
            "prs": prs,
            "issues": issues,
            "stars": total_stars,
            "repos": public_repos,
        },
        "languages": languages,
        "heatmap": contrib,
        "projects": projects,
    }


if __name__ == "__main__":
    data = fetch_all_github_data("NguyxnDwcTai")
    print("Commits:", data["stats"], "Projects:", len(data["projects"]), "Langs:", data["languages"])
