#!/usr/bin/env python3
"""Generate profile README, SVGs, and live website data from GitHub's public API."""

from __future__ import annotations

import html
import json
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


USERNAME = "Omkar-Pawar-dev"
ROOT = Path(__file__).resolve().parents[1]
API_ROOT = "https://api.github.com"
COLORS = {
    "background": "#0c0f14",
    "panel": "#141922",
    "line": "#262e3d",
    "text": "#eef1f6",
    "muted": "#a6b1c4",
    "accent": "#7ce0b8",
    "blue": "#8cb4ff",
    "amber": "#f2b880",
}
LINKEDIN_URL = "https://www.linkedin.com/in/omkar-pawar-dev/"
EMAIL_ADDRESS = "omkarp2541@gmail.com"
ADDITIONAL_EMAIL_ADDRESS = "omkarpawar.rmdstic.it@gmail.com"

# Curated presentation metadata for repositories (keyed by lowercase repo name).
# Links (html_url, homepage), stars, language, and last-push date always come
# live from the GitHub API so editing a repo's Website URL on GitHub updates
# both README.md and index.html automatically on the next run.
PROJECT_META: dict[str, dict[str, object]] = {
    "quiz-platform": {
        "title": "Host-Authoritative WebRTC Multiplayer Quiz Platform",
        "summary": (
            "A low-latency multiplayer quiz platform inspired by Giga Quizzes, featuring "
            "per-question multipliers, Fastest Finger First scoring, and zero persistent "
            "user data storage."
        ),
        "category": "web",
        "badge": "Live multiplayer",
        "tags": ["WebRTC", "TypeScript", "Node.js", "TURN Relay"],
        "featured": True,
        "priority": 1,
    },
    "taskmaster-pro": {
        "title": "TaskMaster Pro",
        "summary": (
            "Role-based Flask task workspace with private groups, smart deadlines, "
            "completion history, role flares, Google sign-in, light/dark themes, "
            "self-service signup, and hardened account security."
        ),
        "category": "web",
        "badge": "Full-stack app",
        "tags": ["Python", "Flask", "SQLAlchemy", "Google OAuth"],
        "featured": False,
        "priority": 2,
    },
    "dbms-assignment-3-generator": {
        "title": "DBMS Lab Assignment Generator",
        "summary": (
            "A containerized FastAPI and MySQL pipeline that dynamically generates, "
            "executes, and exports randomized DBMS lab assignments as paginated PDFs "
            "and SVG ER diagrams."
        ),
        "category": "systems",
        "badge": "Automation",
        "tags": ["FastAPI", "Python", "MySQL", "Docker"],
        "featured": False,
        "priority": 3,
    },
    "digibazaar": {
        "title": "DIGIbazaar",
        "summary": (
            "Full-stack e-commerce web app with role-based access control, product "
            "search, shopping cart, order tracking, and PayPal Sandbox integration."
        ),
        "category": "web",
        "badge": "Full-stack",
        "tags": ["Node.js", "Express", "MySQL", "EJS"],
        "featured": False,
        "priority": 4,
    },
    "gramodyog-": {
        "title": "GRAMODYOG.AI",
        "summary": (
            "SIH 2026 & AVISHKAR 2026 project with Team ACRIOS: an NLP-powered "
            "multilingual business-advisory assistant and deterministic financial "
            "scheme router for rural micro-entrepreneurs."
        ),
        "category": "ai",
        "badge": "SIH · AVISHKAR",
        "tags": ["n8n", "Hugging Face", "NLP", "OpenStreetMap"],
        "featured": False,
        "priority": 5,
    },
    "iot-mini-project": {
        "title": "Smart Water Tank Monitor & Study Guide",
        "summary": (
            "IoT telemetry prototype on NodeMCU ESP8266 with ultrasonic level sensing "
            "and buzzer/LED alerts, later repurposed into a compact desktop study guide."
        ),
        "category": "systems",
        "badge": "Hardware · IoT",
        "tags": ["ESP8266", "C++", "HC-SR04", "Blynk IoT"],
        "featured": False,
        "priority": 6,
    },
}

# Non-repository showcase entries preserved on the portfolio site.
EXTRA_SHOWCASE_PROJECTS: list[dict[str, object]] = [
    {
        "title": "Full-Stack Timetable Scheduler",
        "summary": (
            "A constraint satisfaction solver-based scheduling web app with "
            "separately deployed frontend and backend services."
        ),
        "category": "web",
        "badge": "Scheduling · Sep 2025",
        "tags": ["Flask", "React", "Render", "Vercel"],
        "stars": None,
        "language": "",
        "live_url": "",
        "repo_url": "",
        "featured": False,
    },
    {
        "title": "ClinicChatBot & Visual Search Engine",
        "summary": (
            "A rule-based clinic appointment and token-management chatbot "
            "alongside a PyTorch-based visual search engine project."
        ),
        "category": "ai",
        "badge": "AI · Jul 2025",
        "tags": ["Node.js", "PyTorch", "Render"],
        "stars": None,
        "language": "",
        "live_url": "",
        "repo_url": "",
        "featured": False,
    },
]

# README overrides so curated copy stays sharp while links stay 100% live.
README_DESCRIPTIONS: dict[str, str] = {
    "taskmaster-pro": (
        "Role-based Flask task workspace with private groups, smart deadlines, "
        "completion history, role flares, Google sign-in, light/dark themes, "
        "self-service signup, and hardened account security."
    ),
}


def github_get(path: str) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "profile-readme-updater",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"{API_ROOT}{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def normalize_url(value: object) -> str:
    raw = str(value or "").strip()
    if not raw:
        return ""
    if raw.startswith(("http://", "https://")):
        return raw
    return f"https://{raw}"


def markdown_text(value: str) -> str:
    value = " ".join(value.split())
    return re.sub(r"([\\`*_{}\[\]|<>])", r"\\\1", value)


def xml_text(value: str) -> str:
    return html.escape(value, quote=True)


def write_file(relative_path: str, content: str) -> None:
    path = ROOT / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def infer_category(repo: dict[str, object]) -> str:
    haystack = " ".join(
        [
            str(repo.get("name") or ""),
            str(repo.get("description") or ""),
            str(repo.get("language") or ""),
            " ".join(str(t) for t in (repo.get("topics") or [])),
        ]
    ).lower()
    if any(k in haystack for k in ("ai", "ml", "nlp", "llm", "pytorch", "bot", "rag")):
        return "ai"
    if any(k in haystack for k in ("iot", "esp", "arduino", "docker", "cli", "c++", "system", "dbms")):
        return "systems"
    return "web"


def replace_block(content: str, marker: str, replacement: str) -> str:
    start = f"<!-- {marker}:START -->"
    end = f"<!-- {marker}:END -->"
    pattern = re.compile(rf"({re.escape(start)})(.*?)({re.escape(end)})", re.DOTALL)
    if not pattern.search(content):
        return content
    return pattern.sub(lambda m: f"{m.group(1)}\n{replacement}\n{m.group(3)}", content, count=1)


def make_hero(name: str, bio: str, location: str) -> str:
    subtitle = bio or "Building practical web experiences, AI workflows, and useful tools."
    if len(subtitle) > 92:
        subtitle = subtitle[:89].rsplit(" ", 1)[0] + "..."
    location_text = f"LOCATION · {location}" if location else "FULL-STACK · AI WORKFLOWS · SYSTEMS"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="280" viewBox="0 0 1200 280" role="img" aria-labelledby="title desc">
<title id="title">{xml_text(name)} — GitHub profile</title>
<desc id="desc">A custom profile banner generated from GitHub profile data.</desc>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{COLORS['background']}"/><stop offset="1" stop-color="#14202b"/></linearGradient>
  <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0"><stop stop-color="{COLORS['accent']}"/><stop offset="1" stop-color="{COLORS['amber']}"/></linearGradient>
  <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#a6b1c4" stroke-opacity=".07"/></pattern>
</defs>
<rect width="1200" height="280" rx="24" fill="url(#bg)"/><rect width="1200" height="280" rx="24" fill="url(#grid)"/>
<circle cx="1050" cy="85" r="145" fill="{COLORS['accent']}" opacity=".07"/><circle cx="1080" cy="80" r="92" fill="none" stroke="{COLORS['accent']}" stroke-opacity=".35"/>
<path d="M0 238C260 202 420 283 704 230s350-45 496-9" fill="none" stroke="url(#accent)" stroke-width="2" opacity=".75"/>
<text x="72" y="70" fill="{COLORS['accent']}" font-family="monospace" font-size="15" letter-spacing="4">GITHUB PROFILE</text>
<text x="72" y="145" fill="{COLORS['text']}" font-family="system-ui,sans-serif" font-size="52" font-weight="700">{xml_text(name)}</text>
<text x="74" y="184" fill="{COLORS['muted']}" font-family="system-ui,sans-serif" font-size="20">{xml_text(subtitle)}</text>
<text x="74" y="232" fill="{COLORS['accent']}" font-family="monospace" font-size="14">{xml_text(location_text.upper())}</text>
</svg>"""


def make_stats(repository_count: int, stars: int, forks: int, followers: int) -> str:
    metrics = [
        ("PUBLIC REPOSITORIES", repository_count, COLORS["accent"]),
        ("STARS", stars, COLORS["amber"]),
        ("FORKS", forks, COLORS["blue"]),
        ("FOLLOWERS", followers, COLORS["accent"]),
    ]
    cards = []
    for index, (label, value, color) in enumerate(metrics):
        x = 12 + index * 297
        cards.append(
            f'<g transform="translate({x} 12)"><rect width="282" height="112" rx="16" fill="{COLORS["panel"]}" stroke="{COLORS["line"]}"/>'
            f'<text x="20" y="40" fill="{COLORS["muted"]}" font-family="monospace" font-size="12" letter-spacing="1">{label}</text>'
            f'<text x="20" y="86" fill="{color}" font-family="system-ui,sans-serif" font-size="36" font-weight="700">{value}</text></g>'
        )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="136" viewBox="0 0 1200 136" role="img" aria-labelledby="title">'
        '<title id="title">GitHub profile statistics</title>'
        + "".join(cards)
        + "</svg>"
    )


def make_activity(repositories: list[dict[str, object]]) -> str:
    rows = []
    for index, repo in enumerate(repositories[:5]):
        y = 45 + index * 48
        name = xml_text(str(repo["name"]))
        pushed_at = str(repo.get("pushed_at") or "")
        date = pushed_at[:10] if pushed_at else "No pushes yet"
        hue = [COLORS["accent"], COLORS["amber"], COLORS["blue"]][index % 3]
        rows.append(
            f'<circle cx="36" cy="{y - 5}" r="5" fill="{hue}"/>'
            f'<text x="58" y="{y}" fill="{COLORS["text"]}" font-family="system-ui,sans-serif" font-size="16">{name}</text>'
            f'<text x="1150" y="{y}" fill="{COLORS["muted"]}" font-family="monospace" font-size="13" text-anchor="end">{date}</text>'
            f'<path d="M58 {y + 13}H1150" stroke="{COLORS["line"]}"/>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="286" viewBox="0 0 1200 286" role="img" aria-labelledby="title">'
        '<title id="title">Recently updated public repositories</title>'
        f'<rect x="1" y="1" width="1198" height="284" rx="18" fill="{COLORS["panel"]}" stroke="{COLORS["line"]}"/>'
        f'<text x="28" y="27" fill="{COLORS["muted"]}" font-family="monospace" font-size="11" letter-spacing="1">REPOSITORY</text>'
        f'<text x="1150" y="27" fill="{COLORS["muted"]}" font-family="monospace" font-size="11" text-anchor="end" letter-spacing="1">LAST PUSH</text>'
        + "".join(rows)
        + "</svg>"
    )


def build_website_cards(projects: list[dict[str, object]]) -> str:
    entries: list[tuple[int, dict[str, object]]] = []
    for repo in projects:
        repo_name = str(repo["name"])
        key = repo_name.casefold()
        meta = PROJECT_META.get(key)
        live_url = normalize_url(repo.get("homepage"))
        repo_url = normalize_url(repo.get("html_url"))
        stars = int(repo.get("stargazers_count", 0))
        language = str(repo.get("language") or "")

        if meta:
            priority = int(meta.get("priority", 50))
            entry: dict[str, object] = {
                "title": str(meta["title"]),
                "summary": str(meta["summary"]),
                "category": str(meta["category"]),
                "badge": str(meta["badge"]),
                "tags": list(meta["tags"]),
                "stars": stars,
                "language": language,
                "live_url": live_url,
                "repo_url": repo_url,
                "featured": bool(meta.get("featured", False)),
            }
        else:
            priority = 100
            topics = [str(t) for t in (repo.get("topics") or [])][:4]
            tags = topics or ([language] if language else ["GitHub"])
            entry = {
                "title": repo_name.replace("-", " ").replace("_", " ").strip(),
                "summary": str(repo.get("description") or "Public repository on GitHub."),
                "category": infer_category(repo),
                "badge": language or "Open source",
                "tags": tags,
                "stars": stars,
                "language": language,
                "live_url": live_url,
                "repo_url": repo_url,
                "featured": False,
            }
        entries.append((priority, entry))

    entries.sort(key=lambda item: (item[0], -(item[1]["stars"] or 0)))
    all_items = [item for _, item in entries] + EXTRA_SHOWCASE_PROJECTS

    cards_html: list[str] = []
    for idx, item in enumerate(all_items, start=1):
        featured = bool(item.get("featured"))
        classes = "project-card featured reveal" if featured else "project-card reveal"
        index_label = f"{idx:02d}"
        badge = html.escape(str(item["badge"]))
        title = html.escape(str(item["title"]))
        summary = html.escape(str(item["summary"]))
        category = html.escape(str(item["category"]))
        live_url = str(item.get("live_url") or "")
        repo_url = str(item.get("repo_url") or "")
        stars = item.get("stars")
        language = str(item.get("language") or "")

        meta_bits: list[str] = []
        if live_url:
            meta_bits.append('<span class="live-pill"><i aria-hidden="true"></i>Live</span>')
        meta_bits.append(f'<span class="project-type">{badge}</span>')

        stats_bits: list[str] = []
        if stars is not None:
            stats_bits.append(f'<span class="repo-stat" aria-label="{stars} GitHub stars">★ {stars}</span>')
        if language:
            stats_bits.append(f'<span class="repo-stat">{html.escape(language)}</span>')
        stats_html = f'<div class="project-meta-row">{"".join(stats_bits)}</div>' if stats_bits else ""

        tags_html = "".join(f'<span class="tag">{html.escape(str(tag))}</span>' for tag in item["tags"])

        actions: list[str] = []
        if live_url:
            actions.append(
                f'<a class="project-action primary" href="{html.escape(live_url, quote=True)}" '
                f'target="_blank" rel="noreferrer">Live app <span aria-hidden="true">↗</span></a>'
            )
        if repo_url:
            actions.append(
                f'<a class="project-action" href="{html.escape(repo_url, quote=True)}" '
                f'target="_blank" rel="noreferrer">Source <span aria-hidden="true">↗</span></a>'
            )
        actions_html = f'<div class="project-actions">{"".join(actions)}</div>' if actions else ""

        cards_html.append(
            f'            <article class="{classes}" data-category="{category}">\n'
            f'              <div class="project-top">\n'
            f'                <span class="project-index">{index_label}{" · FEATURED" if featured else ""}</span>\n'
            f'                <div class="project-badges">{"".join(meta_bits)}</div>\n'
            f'              </div>\n'
            f'              <div class="project-body">\n'
            f'                <h3>{title}</h3>\n'
            f'                <p>{summary}</p>\n'
            f'                {stats_html}\n'
            f'              </div>\n'
            f'              <div class="project-footer">\n'
            f'                <div class="tags">{tags_html}</div>\n'
            f'                {actions_html}\n'
            f'              </div>\n'
            f'            </article>'
        )

    return "\n".join(cards_html)


def update_website(
    projects: list[dict[str, object]],
    repo_count: int,
    stars: int,
    followers: int,
    synced_label: str,
) -> bool:
    index_path = ROOT / "index.html"
    if not index_path.exists():
        return False
    original = index_path.read_text(encoding="utf-8")
    updated = original

    stats_html = (
        f'              <div class="stat-tile"><strong>{repo_count}</strong><span>Public repos</span></div>\n'
        f'              <div class="stat-tile"><strong>{stars}</strong><span>GitHub stars</span></div>\n'
        f'              <div class="stat-tile"><strong>{followers}</strong><span>Followers</span></div>'
    )
    updated = replace_block(updated, "STATS", stats_html)
    updated = replace_block(updated, "PROJECTS", build_website_cards(projects))
    updated = replace_block(updated, "UPDATED", f"Auto-synced from GitHub · {synced_label}")

    if updated != original:
        index_path.write_text(updated, encoding="utf-8")
        return True
    return False


def main() -> None:
    profile = github_get(f"/users/{urllib.parse.quote(USERNAME)}")
    repositories = github_get(
        f"/users/{urllib.parse.quote(USERNAME)}/repos?sort=updated&per_page=100&type=owner"
    )
    if not isinstance(profile, dict) or not isinstance(repositories, list):
        raise ValueError("GitHub API returned an unexpected profile or repositories response")

    public_repositories = [repo for repo in repositories if not repo.get("private")]
    profile_repo = str(profile.get("login", USERNAME)).casefold()
    projects = [repo for repo in public_repositories if str(repo["name"]).casefold() != profile_repo]
    projects.sort(
        key=lambda repo: (
            int(repo.get("stargazers_count", 0)),
            int(repo.get("forks_count", 0)),
            str(repo.get("pushed_at") or ""),
        ),
        reverse=True,
    )
    recent = sorted(public_repositories, key=lambda repo: str(repo.get("pushed_at") or ""), reverse=True)
    languages = sorted(
        {str(repo["language"]) for repo in projects if repo.get("language")},
        key=str.casefold,
    )

    name = str(profile.get("name") or profile["login"])
    bio = str(profile.get("bio") or "")
    location = str(profile.get("location") or "")
    followers = int(profile.get("followers", 0))
    stars = sum(int(repo.get("stargazers_count", 0)) for repo in public_repositories)
    forks = sum(int(repo.get("forks_count", 0)) for repo in public_repositories)
    synced_label = datetime.now(timezone.utc).strftime("%b %d, %Y")

    write_file("assets/profile-hero.svg", make_hero(name, bio, location))
    write_file(
        "assets/profile-stats.svg",
        make_stats(len(public_repositories), stars, forks, followers),
    )
    write_file("assets/profile-activity.svg", make_activity(recent))

    project_lines = []
    for repo in projects[:6]:
        repo_key = str(repo["name"]).casefold()
        repo_name = markdown_text(str(repo["name"]))
        raw_desc = README_DESCRIPTIONS.get(repo_key) or str(repo.get("description") or "No description provided.")
        description = markdown_text(raw_desc)
        language = markdown_text(str(repo.get("language") or ""))
        metadata = [f"★ {int(repo.get('stargazers_count', 0))}"]
        if language:
            metadata.append(language)
        live_url = normalize_url(repo.get("homepage"))
        live_part = f" [Live app]({live_url})" if live_url else ""
        project_lines.append(
            f"- [{repo_name}]({repo['html_url']}) — {description}{live_part} · " + " · ".join(metadata)
        )
    if not project_lines:
        project_lines.append("_No public projects to display yet._")
    stack = " · ".join(f"`{markdown_text(language)}`" for language in languages)
    if not stack:
        stack = "_Languages will appear here when public repositories report them._"
    subtitle = bio or "Building practical web experiences, AI workflows, and useful tools."
    location_line = f" · {markdown_text(location)}" if location else ""
    avatar = html.escape(str(profile.get("avatar_url") or ""), quote=True)
    html_url = html.escape(str(profile["html_url"]), quote=True)
    user_name = markdown_text(name)
    contact_links = [
        f'<a href="{html_url}">GitHub</a>',
        f'<a href="{LINKEDIN_URL}">LinkedIn</a>',
        f'<a href="mailto:{EMAIL_ADDRESS}">Email</a>',
        f'<a href="mailto:{ADDITIONAL_EMAIL_ADDRESS}">Additional email</a>',
    ]
    if profile.get("blog"):
        contact_links.append(
            f'<a href="{html.escape(normalize_url(profile["blog"]), quote=True)}">Website</a>'
        )

    readme = f"""<!-- This file is generated by scripts/update_profile_readme.py. Edit the generator, not this file. -->
# {user_name}

<p align="center">
  <img src="assets/profile-hero.svg" alt="{html.escape(name, quote=True)} profile banner" width="100%" />
</p>

<p align="center">
  <img src="{avatar}" alt="{html.escape(name, quote=True)}'s GitHub avatar" width="120" />
</p>

<p align="center">
  <b>{markdown_text(subtitle)}</b>{location_line}<br/>
  <a href="{html_url}">Building in public on GitHub</a>
</p>

## 📌 Top projects

{chr(10).join(project_lines)}

## 🧰 Stack

{stack}

## 📊 By the numbers

<p align="center">
  <img src="assets/profile-stats.svg" alt="GitHub profile statistics" width="100%" />
</p>

## 🟩 Recent activity

<p align="center">
  <img src="assets/profile-activity.svg" alt="Recently updated public repositories" width="100%" />
</p>

## 👋 Say hello

<p align="center">
  {" · ".join(contact_links)}
</p>

<p align="center"><sub>Profile data, live project links, and repository details refresh automatically from GitHub every hour. You can also run the updater manually from the Actions tab.</sub></p>
"""
    write_file("README.md", readme)
    website_updated = update_website(projects, len(public_repositories), stars, followers, synced_label)
    print(
        f"Updated README ({len(projects[:6])} top projects) and website "
        f"({'changed' if website_updated else 'unchanged'}) for {profile['login']}: "
        f"{len(public_repositories)} public repositories, {stars} stars, {followers} followers."
    )


if __name__ == "__main__":
    main()
