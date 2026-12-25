#!/usr/bin/env python3
"""Generate this profile README and its visuals from GitHub's public API."""

from __future__ import annotations

import html
import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path


USERNAME = "Omkar-Pawar-dev"
ROOT = Path(__file__).resolve().parents[1]
API_ROOT = "https://api.github.com"
COLORS = {
    "background": "#0b1020",
    "panel": "#121a2d",
    "line": "#263653",
    "text": "#e6edf7",
    "muted": "#91a4c2",
    "cyan": "#52e0d0",
    "blue": "#6ea8fe",
    "purple": "#b79aff",
}
LINKEDIN_URL = "https://www.linkedin.com/in/omkar-pawar-dev/"
EMAIL_ADDRESS = "omkarp2541@gmail.com"
ADDITIONAL_EMAIL_ADDRESS = "omkarpawar.rmdstic.it@gmail.com"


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


def markdown_text(value: str) -> str:
    value = " ".join(value.split())
    return re.sub(r"([\\`*_{}\[\]|<>])", r"\\\1", value)


def xml_text(value: str) -> str:
    return html.escape(value, quote=True)


def write_file(relative_path: str, content: str) -> None:
    path = ROOT / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def make_hero(name: str, bio: str, location: str) -> str:
    subtitle = bio or "Building practical web experiences, AI workflows, and useful tools."
    if len(subtitle) > 92:
        subtitle = subtitle[:89].rsplit(" ", 1)[0] + "..."
    location_text = f"LOCATION · {location}" if location else "FRONTEND · FULL-STACK · OPEN SOURCE"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="280" viewBox="0 0 1200 280" role="img" aria-labelledby="title desc">
<title id="title">{xml_text(name)} — GitHub profile</title>
<desc id="desc">A custom neon profile banner generated from GitHub profile data.</desc>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{COLORS['background']}"/><stop offset="1" stop-color="#14213c"/></linearGradient>
  <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0"><stop stop-color="{COLORS['cyan']}"/><stop offset="1" stop-color="{COLORS['purple']}"/></linearGradient>
  <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#a9c2ef" stroke-opacity=".07"/></pattern>
</defs>
<rect width="1200" height="280" rx="24" fill="url(#bg)"/><rect width="1200" height="280" rx="24" fill="url(#grid)"/>
<circle cx="1050" cy="85" r="145" fill="{COLORS['blue']}" opacity=".08"/><circle cx="1080" cy="80" r="92" fill="none" stroke="{COLORS['cyan']}" stroke-opacity=".35"/>
<path d="M0 238C260 202 420 283 704 230s350-45 496-9" fill="none" stroke="url(#accent)" stroke-width="2" opacity=".7"/>
<text x="72" y="70" fill="{COLORS['cyan']}" font-family="monospace" font-size="15" letter-spacing="4">GITHUB PROFILE</text>
<text x="72" y="145" fill="{COLORS['text']}" font-family="system-ui,sans-serif" font-size="52" font-weight="700">{xml_text(name)}</text>
<text x="74" y="184" fill="{COLORS['muted']}" font-family="system-ui,sans-serif" font-size="20">{xml_text(subtitle)}</text>
<text x="74" y="232" fill="{COLORS['cyan']}" font-family="monospace" font-size="14">{xml_text(location_text.upper())}</text>
</svg>"""


def make_stats(repository_count: int, stars: int, forks: int, followers: int) -> str:
    metrics = [
        ("PUBLIC REPOSITORIES", repository_count, COLORS["cyan"]),
        ("STARS", stars, COLORS["blue"]),
        ("FORKS", forks, COLORS["purple"]),
        ("FOLLOWERS", followers, COLORS["cyan"]),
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
        hue = [COLORS["cyan"], COLORS["blue"], COLORS["purple"]][index % 3]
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

    write_file("assets/profile-hero.svg", make_hero(name, bio, location))
    write_file(
        "assets/profile-stats.svg",
        make_stats(len(public_repositories), stars, forks, followers),
    )
    write_file("assets/profile-activity.svg", make_activity(recent))

    project_lines = []
    for repo in projects[:6]:
        repo_name = markdown_text(str(repo["name"]))
        description = markdown_text(str(repo.get("description") or "No description provided."))
        language = markdown_text(str(repo.get("language") or ""))
        metadata = [f"★ {int(repo.get('stargazers_count', 0))}"]
        if language:
            metadata.append(language)
        project_lines.append(
            f"- [{repo_name}]({repo['html_url']}) — {description} · " + " · ".join(metadata)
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
            f'<a href="{html.escape(str(profile["blog"]), quote=True)}">Website</a>'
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

<p align="center"><sub>Profile data and repository details refresh automatically from GitHub every hour. You can also run the updater manually from the Actions tab.</sub></p>
"""
    write_file("README.md", readme)
    print(
        f"Updated README for {profile['login']}: "
        f"{len(public_repositories)} public repositories, {len(projects[:6])} projects, "
        f"{stars} stars, {followers} followers."
    )


if __name__ == "__main__":
    main()
