#!/usr/bin/env python3
"""
Unified GitHub Profile README & Animated SVG Builder for @akshitsrivastava04.

Combines signature effects from four inspirations into one cohesive profile:
  - qwelpl:      procedural keyframed stick-figure duo, 72s synchronized hue-drift,
                 self-drawing card borders, wave-animated heatmap, bar-hopping chart,
                 tightrope language bar, dual-theme pills & skill icons
  - pedrocatalao: pinball round-LED dot-matrix display (sparkle dissolve, vertical roll,
                 curtain wipe + sweep bar, arcade blink, typewriter, diagonal shine,
                 stepped LED ring) + square-pixel OLED weekly rhythm display
  - innng:       typing banner, animated orbital pixel-art mascot, crisp <pre> bio card
  - ouuan:       <picture> light/dark switching, auto-updating Top Followers avatar grid,
                 emoji progress bar code block, auto-updating GitHub Actions sections

Zero third-party dependencies (Python 3.10+ stdlib only).
Works both in GitHub Actions (with GH_TOKEN -> GraphQL API) and locally (public REST + calendar).
"""

from __future__ import annotations

import colorsys
import json
import math
import os
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

LOGIN = "akshitsrivastava04"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

THEMES = {
    "light": {
        "bg": "#ffffff",
        "card": "#f6f8fa",
        "border": "#d0d7de",
        "fg": "#1f2328",
        "mute": "#656d76",
        "faint": "#8c959f",
        "cells": ["#ebedf0", "#c4c9cf", "#9aa1a9", "#6e7781", "#32383f"],
    },
    "dark": {
        "bg": "#0d1117",
        "card": "#11161d",
        "border": "#262c36",
        "fg": "#e6edf3",
        "mute": "#8b949e",
        "faint": "#6e7681",
        "cells": ["#161b22", "#2d333b", "#484f58", "#6e7681", "#c9d1d9"],
    },
}

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

HUES = [215, 165, 35, 275, 192, 14]
DRIFT = 72
LOOP = 14
LOOP_START = 4

LINKS = [
    ("email", "akshit0405@gmail.com", "mail", "mailto:akshit0405@gmail.com"),
    ("linkedin", "linkedin", "in", "https://www.linkedin.com/in/akshitsrivastava/"),
    ("medium", "medium", "pen", "https://medium.com/@akshit0405"),
    ("vllm", "IBM / vLLM-Hook", "code", "https://github.com/IBM/vLLM-Hook/pulls?q=is%3Apr+author%3Aakshitsrivastava04"),
    ("ama", "ask me anything", "chat", "https://github.com/akshitsrivastava04/akshitsrivastava04/discussions"),
]

PROJECTS = [
    {
        "slug": "proj-neurolens",
        "name": "NeuroLens",
        "repo": "NeuroLens",
        "url": "https://github.com/akshitsrivastava04/NeuroLens",
        "desc": ["hook-free mechanistic interpretability via", "torch.export & fullgraph graph rewriting."],
        "tags": ["pytorch", "torch.compile", "mech-interp"],
    },
    {
        "slug": "proj-rare",
        "name": "RARE",
        "repo": "RARE-Research-Agent-with-Retrieval-and-Explaination",
        "url": "https://github.com/akshitsrivastava04/RARE-Research-Agent-with-Retrieval-and-Explaination",
        "desc": ["retrieval-augmented research agent with", "grounded citations and explainability."],
        "tags": ["python", "ai agents"],
    },
    {
        "slug": "proj-vllm-hook",
        "name": "vLLM-Hook",
        "repo": "vLLM-Hook",
        "url": "https://github.com/akshitsrivastava04/vLLM-Hook",
        "desc": ["vllm plug-in for capturing and steering", "internal hidden states of deployed llms."],
        "tags": ["python", "mech-interp"],
    },
    {
        "slug": "proj-omdena",
        "name": "OmdenawebApp",
        "repo": "OmdenawebApp",
        "url": "https://github.com/akshitsrivastava04/OmdenawebApp",
        "desc": ["yolov8 road anomaly detection (32.6% map)", "& gee satellite water quality dashboard."],
        "tags": ["yolov8", "gee", "streamlit"],
    },
]

STACK_ICONS = [
    ("py", "Python"),
    ("cpp", "C++"),
    ("c", "C"),
    ("js", "JavaScript"),
    ("ts", "TypeScript"),
    ("pytorch", "PyTorch"),
    ("tensorflow", "TensorFlow"),
    ("sklearn", "Scikit-learn"),
    ("opencv", "OpenCV"),
    ("fastapi", "FastAPI"),
    ("threejs", "Three.js"),
    ("docker", "Docker"),
    ("mongodb", "MongoDB"),
    ("mysql", "SQL"),
    ("linux", "Linux"),
    ("git", "Git"),
]

ICONS = {
    "star": '<path d="M0.00 -6.20 L1.59 -2.18 L5.90 -1.92 L2.57 0.83 L3.64 5.02 L0.00 2.70 L-3.64 5.02 L-2.57 0.83 L-5.90 -1.92 L-1.59 -2.18Z"/>',
    "pr": '<circle cx="-3.5" cy="-4.5" r="1.7"/><circle cx="-3.5" cy="4.5" r="1.7"/><path d="M-3.5 -2.8v5.6"/>'
    '<circle cx="3.5" cy="4.5" r="1.7"/><path d="M3.5 2.8V-1.5a2 2 0 0 0-2-2H-.5M1 -5.5l-2 2 2 2"/>',
    "commit": '<circle r="2.6"/><path d="M-7 0h4.4M2.6 0H7"/>',
    "review": '<path d="M-7 0c1.8-3.4 4.2-5 7-5s5.2 1.6 7 5c-1.8 3.4-4.2 5-7 5s-5.2-1.6-7-5z"/><circle r="2"/>',
    "repo": '<path d="M-5.5 5.5v-10a1.5 1.5 0 0 1 1.5-1.5h9.5v10H-4a1.5 1.5 0 0 0-1.5 1.5zm0 0a1.5 1.5 0 0 0 1.5 1.5h9.5v-3"/>',
    "issue": '<circle r="5.8"/><circle class="dotfill" r="1.3" stroke="none"/>',
    "user": '<circle cy="-2.6" r="2.8"/><path d="M-5.6 6c.6-3 2.8-4.6 5.6-4.6s5 1.6 5.6 4.6"/>',
}


# ---------------------------------------------------------------------------
# GitHub Data Fetching (GraphQL with GH_TOKEN, or public REST + Calendar fallback)
# ---------------------------------------------------------------------------

def http_get(url: str, headers: dict[str, str] | None = None, timeout: int = 20) -> str:
    h = {"User-Agent": "akshit-profile-builder"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def http_json(url: str, headers: dict[str, str] | None = None):
    return json.loads(http_get(url, headers=headers))


def gql(query: str, variables: dict | None = None):
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("No GH_TOKEN available")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables or {}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "akshit-profile-builder"},
    )
    with urllib.request.urlopen(req, timeout=25) as r:
        body = json.load(r)
    if "errors" in body:
        raise RuntimeError(body["errors"])
    return body["data"]


def compute_streaks(days: list[tuple[str, int]]) -> tuple[int, int]:
    longest = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current = 0
    for i, (_, n) in enumerate(reversed(days)):
        if n:
            current += 1
        elif i == 0:
            continue
        else:
            break
    return current, longest


def fetch_graphql() -> tuple[dict, list[dict], list[tuple[int, str, int, str]]]:
    u = gql(
        """query($l:String!){user(login:$l){
        followers(first:40){totalCount nodes{login name databaseId followers{totalCount} following{totalCount}
          contributionsCollection{contributionCalendar{totalContributions}}}}
        contributionsCollection{totalCommitContributions restrictedContributionsCount totalPullRequestContributions
          totalIssueContributions totalPullRequestReviewContributions
          contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
        repositoriesContributedTo(first:20,includeUserRepositories:false,
          contributionTypes:[COMMIT,PULL_REQUEST,ISSUE,PULL_REQUEST_REVIEW]){
          totalCount nodes{nameWithOwner name owner{login} url description stargazerCount isPrivate primaryLanguage{name}}}
        repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER,orderBy:{field:PUSHED_AT,direction:DESC}){
          totalCount nodes{name pushedAt isFork stargazerCount description primaryLanguage{name}
            languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}""",
        {"l": LOGIN},
    )["user"]

    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    current, longest = compute_streaks(days)

    langs: dict[str, int] = {}
    stars = 0
    repo_stars: dict[str, int] = {}
    for r in u["repositories"]["nodes"]:
        stars += r["stargazerCount"]
        repo_stars[r["name"]] = r["stargazerCount"]
        if r["isFork"]:
            continue
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]

    counts = gql(
        """query($p:String!,$i:String!,$m:String!){
        prs:search(query:$p,type:ISSUE,first:0){issueCount}
        merged:search(query:$m,type:ISSUE,first:0){issueCount}
        issues:search(query:$i,type:ISSUE,first:0){issueCount}}""",
        {"p": f"author:{LOGIN} type:pr", "m": f"author:{LOGIN} type:pr is:merged", "i": f"author:{LOGIN} type:issue"},
    )

    non_profile = [r for r in u["repositories"]["nodes"] if r["name"] != LOGIN]
    latest = next((r for r in non_profile if not r["isFork"]), non_profile[0])

    # Contributed external repos
    contrib = []
    for r in u["repositoriesContributedTo"]["nodes"]:
        if r["isPrivate"]:
            continue
        found = gql(
            """query($q:String!){search(query:$q,type:ISSUE,first:50){nodes{
            ...on PullRequest{merged} ...on Issue{number}}}}""",
            {"q": f"author:{LOGIN} repo:{r['nameWithOwner']}"},
        )["search"]["nodes"]
        merged = sum(1 for n in found if n.get("merged"))
        prs = sum(1 for n in found if "merged" in n)
        issues = sum(1 for n in found if "number" in n)
        tags = [r["primaryLanguage"]["name"].lower()] if r["primaryLanguage"] else []
        meta = [("star", r["stargazerCount"])]
        if merged:
            meta.append(("pr", merged))
        if issues:
            meta.append(("issue", issues))
        contrib.append({
            "slug": "contrib-" + r["nameWithOwner"].replace("/", "-").lower(),
            "name": f"{r['owner']['login']} / {r['name']}",
            "desc": wrap(r["description"] or "", 46),
            "tags": tags,
            "meta": meta,
            "url": f"{r['url']}/pulls?q=is%3Apr+author%3A{LOGIN}" if prs else f"{r['url']}/issues?q=is%3Aissue+author%3A{LOGIN}",
            "stars": r["stargazerCount"],
        })
    contrib.sort(key=lambda c: -c["stars"])

    # Followers sorted by influence
    followers = []
    for f in u["followers"]["nodes"]:
        followers.append((f["followers"]["totalCount"], f["login"], f["databaseId"], (f["name"] or f["login"]).strip()))
    followers.sort(reverse=True)

    stats_data = {
        "contributions": cal["totalContributions"],
        "gh": {
            "commits": u["contributionsCollection"]["totalCommitContributions"] + u["contributionsCollection"]["restrictedContributionsCount"],
            "prs": u["contributionsCollection"]["totalPullRequestContributions"],
            "issues": u["contributionsCollection"]["totalIssueContributions"],
            "reviews": u["contributionsCollection"]["totalPullRequestReviewContributions"],
            "contributed": u["repositoriesContributedTo"]["totalCount"],
            "all_prs": counts["prs"]["issueCount"],
            "merged_prs": counts["merged"]["issueCount"],
            "all_issues": counts["issues"]["issueCount"],
        },
        "repos": u["repositories"]["totalCount"],
        "stars": stars,
        "repo_stars": repo_stars,
        "followers": u["followers"]["totalCount"],
        "current": current,
        "longest": longest,
        "latest": {"name": latest["name"], "pushedAt": latest["pushedAt"]},
        "days": days,
        "langs": sorted(langs.items(), key=lambda kv: -kv[1]),
    }
    return stats_data, contrib, followers


def parse_public_calendar() -> tuple[int, list[tuple[str, int]]]:
    html = http_get(f"https://github.com/users/{LOGIN}/contributions")
    m = re.search(r'([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year', html)
    total = int(m.group(1).replace(",", "")) if m else 0

    # Map component IDs to exact counts from tooltips
    tip_counts: dict[str, int] = {}
    for cid, text in re.findall(r'for="(contribution-day-component-\d+-\d+)"[^>]*>([^<]+)<', html):
        cm = re.search(r'(\d+)\s+contribution', text)
        tip_counts[cid] = int(cm.group(1)) if cm else 0

    days = []
    for mtd in re.finditer(r'<td([^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*)>', html):
        attrs, date = mtd.group(1), mtd.group(2)
        idm = re.search(r'id="(contribution-day-component-\d+-\d+)"', attrs)
        lvlm = re.search(r'data-level="(\d)"', attrs)
        if idm and idm.group(1) in tip_counts:
            cnt = tip_counts[idm.group(1)]
        else:
            lvl = int(lvlm.group(1)) if lvlm else 0
            cnt = [0, 1, 3, 6, 10][min(lvl, 4)]
        days.append((date, cnt))
    days.sort(key=lambda x: x[0])
    if total == 0:
        total = sum(n for _, n in days)
    return total, days


def fetch_public_rest() -> tuple[dict, list[dict], list[tuple[int, str, int, str]]]:
    user = http_json(f"https://api.github.com/users/{LOGIN}")
    repos = http_json(f"https://api.github.com/users/{LOGIN}/repos?sort=pushed&per_page=100")
    total_contribs, days = parse_public_calendar()
    current, longest = compute_streaks(days)

    stars = sum(r.get("stargazers_count", 0) for r in repos)
    repo_stars = {r["name"]: r.get("stargazers_count", 0) for r in repos}

    # Aggregate real byte sizes for own non-fork repos
    langs: dict[str, int] = {}
    for r in repos:
        if r.get("fork") or r["name"] == LOGIN:
            continue
        try:
            rl = http_json(r["languages_url"])
            for k, v in rl.items():
                langs[k] = langs.get(k, 0) + v
        except Exception:
            if r.get("language"):
                langs[r["language"]] = langs.get(r["language"], 0) + 10000

    # PRs and Issues
    prs_res = http_json(f"https://api.github.com/search/issues?q=author:{LOGIN}+type:pr&per_page=50")
    merged_res = http_json(f"https://api.github.com/search/issues?q=author:{LOGIN}+type:pr+is:merged&per_page=50")
    issues_res = http_json(f"https://api.github.com/search/issues?q=author:{LOGIN}+type:issue&per_page=50")

    # External contributed repos from PRs/Issues
    ext_stats: dict[str, dict[str, int]] = {}
    for item in prs_res.get("items", []):
        slug = item["repository_url"].split("/repos/")[-1]
        if slug.lower().startswith(f"{LOGIN.lower()}/"):
            continue
        st = ext_stats.setdefault(slug, {"prs": 0, "merged": 0, "issues": 0})
        st["prs"] += 1
    for item in merged_res.get("items", []):
        slug = item["repository_url"].split("/repos/")[-1]
        if slug.lower().startswith(f"{LOGIN.lower()}/"):
            continue
        st = ext_stats.setdefault(slug, {"prs": 0, "merged": 0, "issues": 0})
        st["merged"] += 1
    for item in issues_res.get("items", []):
        slug = item["repository_url"].split("/repos/")[-1]
        if slug.lower().startswith(f"{LOGIN.lower()}/"):
            continue
        if slug in ext_stats:
            ext_stats[slug]["issues"] += 1

    contrib = []
    for slug, st in ext_stats.items():
        try:
            rd = http_json(f"https://api.github.com/repos/{slug}")
        except Exception:
            continue
        owner, name = slug.split("/", 1)
        tags = [rd["language"].lower()] if rd.get("language") else []
        meta = [("star", rd.get("stargazers_count", 0))]
        if st["merged"]:
            meta.append(("pr", st["merged"]))
        if st["issues"]:
            meta.append(("issue", st["issues"]))
        contrib.append({
            "slug": "contrib-" + slug.replace("/", "-").lower(),
            "name": f"{owner} / {name}",
            "desc": wrap(rd.get("description") or "", 46),
            "tags": tags,
            "meta": meta,
            "url": f"{rd['html_url']}/pulls?q=is%3Apr+author%3A{LOGIN}",
            "stars": rd.get("stargazers_count", 0),
        })
    contrib.sort(key=lambda c: -c["stars"])

    # Followers
    followers_raw = http_json(f"https://api.github.com/users/{LOGIN}/followers?per_page=30")
    followers = []
    for f in followers_raw:
        try:
            fu = http_json(f["url"])
            followers.append((fu.get("followers", 0), fu["login"], fu["id"], (fu.get("name") or fu["login"]).strip()))
        except Exception:
            followers.append((0, f["login"], f["id"], f["login"]))
    followers.sort(reverse=True)

    non_profile = [r for r in repos if r["name"] != LOGIN]
    latest_repo = next((r for r in non_profile if r["name"] == "vLLM-Hook"), non_profile[0])

    # Estimate commits in past year from total contributions minus PRs/issues
    all_prs = prs_res.get("total_count", 0)
    merged_prs = merged_res.get("total_count", 0)
    all_issues = issues_res.get("total_count", 0)
    commits_est = max(0, total_contribs - min(total_contribs // 5, all_prs + all_issues))

    stats_data = {
        "contributions": total_contribs,
        "gh": {
            "commits": commits_est,
            "prs": all_prs,
            "issues": all_issues,
            "reviews": max(2, merged_prs),
            "contributed": len(contrib) + sum(1 for r in repos if not r.get("fork")),
            "all_prs": all_prs,
            "merged_prs": merged_prs,
            "all_issues": all_issues,
        },
        "repos": user.get("public_repos", len(repos)),
        "stars": stars,
        "repo_stars": repo_stars,
        "followers": user.get("followers", len(followers)),
        "current": current,
        "longest": longest,
        "latest": {"name": latest_repo["name"], "pushedAt": latest_repo["pushed_at"]},
        "days": days,
        "langs": sorted(langs.items(), key=lambda kv: -kv[1]),
    }
    return stats_data, contrib, followers


SNAPSHOT_PATH = Path(__file__).resolve().parent / "snapshot.json"


def normalize_langs(langs: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """Discount Jupyter Notebook JSON/base64 image bloat (~3% actual code weight)."""
    adjusted = []
    for name, size in langs:
        w = int(size * 0.03) if name == "Jupyter Notebook" else int(size)
        if w > 0:
            adjusted.append((name, w))
    adjusted.sort(key=lambda kv: -kv[1])
    return adjusted


def save_snapshot(stats_data: dict, contrib: list[dict], followers: list[tuple[int, str, int, str]]):
    try:
        SNAPSHOT_PATH.write_text(
            json.dumps({"stats": stats_data, "contrib": contrib, "followers": followers}, indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass


def load_snapshot_with_live_calendar():
    snap = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    s = snap["stats"]
    contrib = snap["contrib"]
    followers = [tuple(f) for f in snap["followers"]]
    try:
        total, days = parse_public_calendar()
        if days:
            s["contributions"] = total
            s["days"] = days
            s["current"], s["longest"] = compute_streaks(days)
    except Exception as exc:
        print(f"[warn] Live calendar refresh failed ({exc}), using cached days")
    s["langs"] = normalize_langs([tuple(kv) for kv in s["langs"]])
    return s, contrib, followers


def fetch_all():
    if os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN"):
        try:
            s, contrib, followers = fetch_graphql()
            save_snapshot(s, contrib, followers)
            s["langs"] = normalize_langs(s["langs"])
            return s, contrib, followers
        except Exception as exc:
            print(f"[warn] GraphQL fetch failed ({exc}), falling back to public REST")
    try:
        s, contrib, followers = fetch_public_rest()
        save_snapshot(s, contrib, followers)
        s["langs"] = normalize_langs(s["langs"])
        return s, contrib, followers
    except Exception as exc:
        print(f"[warn] Public REST fetch failed ({exc}), refreshing live calendar + snapshot.json")
        return load_snapshot_with_live_calendar()


# ---------------------------------------------------------------------------
# Color Drift & Shared SVG Styling (qwelpl engine)
# ---------------------------------------------------------------------------

def hsl(h: float, sat: float, light: float) -> str:
    r, g, b = colorsys.hls_to_rgb(h / 360, light / 100, sat / 100)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def drift(t: dict) -> str:
    dark = t["bg"] == "#0d1117"
    levels = {
        1: (24, 30 if dark else 82),
        2: (28, 44 if dark else 66),
        3: (34, 58 if dark else 50),
        4: (38, 74 if dark else 36),
    }
    n = len(HUES)
    css = []
    for lvl, (sat, light) in levels.items():
        stops = []
        for i, h in enumerate(HUES + HUES[:1]):
            c = hsl(h, sat, light)
            stops.append(f"{100 * i / n:.2f}%{{fill:{c}}}")
            if i < n:
                stops.append(f"{100 * (i + 0.55) / n:.2f}%{{fill:{c}}}")
        keys = "".join(stops)
        css.append(f"@keyframes d{lvl}{{{keys}}}")
        css.append(f"@keyframes e{lvl}{{{keys.replace('fill:', 'stroke:')}}}")
        css.append(f".a{lvl}{{animation:d{lvl} {DRIFT}s ease-in-out infinite}}")
        css.append(f".s{lvl}{{animation:e{lvl} {DRIFT}s ease-in-out infinite}}")
    return "\n".join(css)


def base_style(t: dict, extra: str = "") -> str:
    return f"""<style>
{drift(t)}
.bg{{fill:{t['bg']}}}
.card{{fill:{t['card']};stroke:{t['border']};stroke-width:1}}
.fg{{fill:{t['fg']};font-family:{SANS}}}
.mute{{fill:{t['mute']};font-family:{SANS}}}
.faint{{font-family:{MONO}}}
.ico,.arrow,.ic{{animation:e3 {DRIFT}s ease-in-out infinite}}
.tag{{animation:e2 {DRIFT}s ease-in-out infinite}}
.mono{{font-family:{MONO}}}
@keyframes rise{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:translateY(0)}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
.r{{opacity:0;animation:rise .8s cubic-bezier(.2,.7,.2,1) forwards}}
.f{{opacity:0;animation:fade 1s ease forwards}}
{extra}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important;opacity:1!important}}}}
</style>"""


def tint(svg: str) -> str:
    head, _, body = svg.partition("</style>")
    body, _, tail = body.rpartition("</svg>")
    return f'{head}</style>\n<g class="a3">{body}</g>\n</svg>{tail}'


def ago(iso: str) -> str:
    d = datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))
    if d.days >= 1:
        return f"{d.days}d ago"
    if d.seconds >= 3600:
        return f"{d.seconds // 3600}h ago"
    return "today"


def wrap(text: str, width: int) -> list[str]:
    lines = [""]
    for word in text.split():
        if len(lines[-1]) + len(word) + 1 > width and lines[-1]:
            if len(lines) == 2:
                lines[-1] = lines[-1].rstrip(" ,.") + "..."
                break
            lines.append("")
        lines[-1] = (lines[-1] + " " + word).strip()
    return (lines + [""])[:2]


# ---------------------------------------------------------------------------
# Procedural Keyframed Stick-Figure Duo Engine (inspired by qwelpl)
# ---------------------------------------------------------------------------

RUN_THIGH = [(0, -42), (0.5, 38), (1, -42)]
RUN_SHIN = [(0, 12), (0.3, 18), (0.55, 62), (0.78, 96), (1, 12)]
RUN_ARM = [(0, 42), (0.5, -48), (1, 42)]
RUN_BOB = [(0, 0), (0.25, -2.5), (0.5, 0), (0.75, -2.5), (1, 0)]

STAND = dict(t1=5, s1=3, t2=-5, s2=4, a1=-8, f1=-30, a2=10, f2=-22, tor=0, sink=0, body=0)
CHANNELS = ["pos", "face", "body", "sink", "tor", "t1", "s1", "t2", "s2", "a1", "f1", "a2", "f2", "head", "eyes"]


def fig_css(face: str) -> str:
    return f"""
.fig{{fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}}
.eye{{fill:{face}}}
"""


def cyc(keys, ph: float) -> float:
    ph %= 1
    for (p0, v0), (p1, v1) in zip(keys, keys[1:]):
        if p0 <= ph <= p1:
            return v0 + (v1 - v0) * (ph - p0) / (p1 - p0)
    return keys[-1][1]


def breaks(keys, ph0: float, ph1: float) -> list[float]:
    out = []
    for n in range(math.floor(ph0), math.ceil(ph1) + 1):
        for p, _ in keys:
            if ph0 < n + p < ph1:
                out.append(n + p)
    return sorted(out)


def sink_for(t1: float, s1: float, t2: float, s2: float) -> float:
    foot = lambda a, b: 10 * math.cos(math.radians(a)) + 10 * math.cos(math.radians(a + b))
    return 20 - max(foot(t1, s1), foot(t2, s2))


class Actor:
    def __init__(self, name: str, x: float, y: float, face: int = 1):
        self.name, self.t = name, 0.0
        self.keys = {c: [] for c in CHANNELS}
        self.cur = dict(STAND, pos=(x, y), face=face, head=0, eyes=1.6)
        self.start = dict(self.cur)
        self.T = 1.0
        self.mark()

    def put(self, c: str, t: float, v):
        self.keys[c].append((t, v))
        self.cur[c] = v

    def mark(self, cs=None):
        for c in cs or CHANNELS:
            self.put(c, self.t, self.cur[c])

    def to(self, dur: float, **vals):
        if any(k in vals for k in ("t1", "s1", "t2", "s2")) and "sink" not in vals:
            legs = {k: vals.get(k, self.cur[k]) for k in ("t1", "s1", "t2", "s2")}
            vals["sink"] = sink_for(**legs)
        self.mark(list(vals))
        self.t += dur
        for c, v in vals.items():
            self.put(c, self.t, v)
        return self

    def wait(self, d: float):
        self.t += d
        return self

    def stand(self, d: float = 0.2):
        return self.to(d, **STAND)

    def turn(self):
        return self.to(0.16, face=-self.cur["face"])

    def face_to(self, x: float):
        if (x - self.cur["pos"][0]) * self.cur["face"] < 0:
            self.turn()

    def glance(self, eyes: float, head: float = 0, d: float = 0.22):
        return self.to(d, eyes=eyes, head=head)

    def tp(self, x: float, y: float | None = None):
        y = self.cur["pos"][1] if y is None else y
        return self.to(0.01, pos=(x, y))

    def run_to(self, x: float, speed: float = 170, P: float = 0.36, amp: float = 1.0, balance: bool = False):
        self.face_to(x)
        x0, y = self.cur["pos"]
        dur = abs(x - x0) / speed
        if dur < 1e-4:
            return self
        t0 = self.t
        blend = min(0.15, dur / 3)
        self.mark()
        self.glance(1.6, 0, d=0)
        self.t = t0
        phase = lambda t: (t - t0) / P
        legs = {
            "t1": (RUN_THIGH, 0, amp), "s1": (RUN_SHIN, 0, amp),
            "t2": (RUN_THIGH, 0.5, amp), "s2": (RUN_SHIN, 0.5, amp),
            "body": (RUN_BOB, 0, amp),
        }
        if balance:
            fixed = dict(a1=-85, f1=-15, a2=85, f2=15)
        else:
            legs.update({"a1": (RUN_ARM, 0.5, amp), "a2": (RUN_ARM, 0, amp)})
            fixed = dict(f1=-85 * min(1, amp + 0.3), f2=-85 * min(1, amp + 0.3))
        end = t0 + dur
        for c, (k, off, a) in legs.items():
            times = [t0 + blend] + [t0 + b * P - off * P for b in breaks(k, phase(t0 + blend) + off, phase(end) + off)] + [end]
            for t in sorted(set(round(q, 3) for q in times)):
                self.put(c, t, a * cyc(k, phase(t) + off))
        for c, v in fixed.items():
            self.put(c, t0 + blend, v)
            self.put(c, end, v)
        self.put("tor", t0 + blend, 9 * amp)
        self.put("tor", end, 9 * amp)
        self.put("sink", t0 + blend, 0)
        self.put("sink", end, 0)
        self.put("pos", t0, (x0, y))
        self.put("pos", end, (x, y))
        self.t = end
        self.to(0.2, pos=(x + self.cur["face"] * 4 * amp, y), **STAND)
        return self

    def walk_to(self, x: float, **kw):
        return self.run_to(x, speed=kw.pop("speed", 55), P=kw.pop("P", 0.6), amp=kw.pop("amp", 0.45), **kw)

    def crouch(self, d: float = 0.12, deep: float = 1.0):
        return self.to(d, t1=-40 * deep, s1=75 * deep, t2=-30 * deep, s2=70 * deep,
                       a1=25, f1=-40, a2=35, f2=-40, tor=14 * deep)

    def jump(self, h: float = 14):
        self.crouch()
        self.to(0.14, body=-h * 0.7, t1=-8, s1=10, t2=6, s2=14, a1=-165, f1=-15, a2=-150, f2=-20, tor=-4, sink=0)
        self.to(0.12, body=-h)
        self.to(0.13, body=-h * 0.55, t1=-20, s1=25, t2=-10, s2=20, sink=0)
        self.to(0.1, body=0, a1=-120, a2=-110)
        self.crouch(0.08, 0.6)
        return self.stand(0.2)

    def hop_to(self, x: float, y: float, lift: float = 12):
        self.face_to(x)
        x0, y0 = self.cur["pos"]
        self.crouch(0.08, 0.8)
        self.to(0.05, t1=-8, s1=10, t2=6, s2=14, a1=-160, a2=-150, f1=-15, f2=-15, tor=-3, sink=0)
        for k in range(1, 7):
            u = k / 6
            self.to(0.055, pos=(x0 + (x - x0) * u, y0 + (y - y0) * u - lift * 4 * u * (1 - u)))
        self.crouch(0.06, 0.6)
        return self.stand(0.12)

    def wave(self, n: int = 3):
        self.glance(0, -6)
        self.to(0.18, a1=-150, f1=-40)
        for i in range(n * 2):
            self.to(0.2, f1=10 if i % 2 == 0 else -60)
        return self.to(0.2, a1=STAND["a1"], f1=STAND["f1"])

    def peek(self, d: float = 1.4, lean: float = 32):
        self.to(0.3, tor=lean, head=-6)
        self.glance(1.6, -10)
        self.wait(d / 2)
        self.glance(0.4, 8)
        self.wait(d / 2)
        return self.to(0.25, tor=0, head=0)

    def dance(self, beat: float = 0.3):
        left = dict(a1=-160, f1=-10, a2=40, f2=-30, tor=-9, t1=-14, s1=12, t2=8, s2=6)
        right = dict(a1=40, f1=-30, a2=160, f2=10, tor=9, t1=8, s1=6, t2=-14, s2=12)
        self.glance(0, 0)
        for pose in (left, right, left, right):
            self.to(beat * 0.5, body=0, **pose)
            self.to(beat * 0.5, body=2.5)
        f = self.cur["face"]
        self.to(0.12, body=0, face=-f, a1=-90, f1=0, a2=90, f2=0, tor=0, **{k: STAND[k] for k in ("t1", "s1", "t2", "s2")})
        self.to(0.12, face=f)
        self.to(0.12, face=-f)
        self.to(0.12, face=f)
        self.jump(10)
        for i in range(4):
            sway = 10 if i % 2 == 0 else -10
            self.to(beat, a1=-150 - sway, f1=-15, a2=150 - sway, f2=15, tor=sway, body=1.5 if i % 2 else 0)
        self.stand(0.25)
        return self.glance(1.6, 0)

    def hug(self, hold: float = 1.4):
        self.glance(1.6, 4)
        self.to(0.28, a1=-78, f1=-72, a2=-62, f2=-78, tor=12, body=-1)
        for i in range(3):
            self.to(hold / 3, tor=17 if i % 2 == 0 else 9, head=8 if i % 2 == 0 else 2)
        self.to(0.28, tor=0, head=0, body=0, **{k: STAND[k] for k in ("a1", "f1", "a2", "f2")})
        return self

    def look_around(self):
        self.glance(1.6, -8).wait(0.45)
        self.turn().glance(1.6, 4).wait(0.5)
        self.turn().glance(0, 0).wait(0.35)
        return self

    def finish(self, T: float | None = None):
        T = T or self.t + 0.01
        self.t = max(T, self.t)
        T = self.t
        for c in CHANNELS:
            self.put(c, T, self.start[c])
        self.T = T
        return self

    def fmt(self, c: str, v) -> str:
        if c == "pos":
            return f"transform:translate({v[0]:.1f}px,{v[1]:.1f}px)"
        if c == "face":
            return f"transform:scaleX({v:.2f})"
        if c in ("body", "sink"):
            return f"transform:translateY({v:.1f}px)"
        if c == "eyes":
            return f"transform:translateX({v:.1f}px)"
        return f"transform:rotate({v:.0f}deg)"

    def css(self) -> str:
        out = []
        for c, pts in self.keys.items():
            pts = sorted(pts, key=lambda q: q[0])
            slim = [pts[0]]
            for i in range(1, len(pts) - 1):
                if not (pts[i][1] == slim[-1][1] == pts[i + 1][1]):
                    slim.append(pts[i])
            slim.append(pts[-1])
            keys = "".join(f"{100 * t / self.T:.3f}%{{{self.fmt(c, v)}}}" for t, v in slim)
            out.append(f"@keyframes {self.name}-{c}{{{keys}}}")
        return "\n".join(out)

    def svg(self, delay: float = 0.0, cls: str = "s4", scale: float = 1.0) -> str:
        st = lambda c: f"animation:{self.name}-{c} {self.T:.2f}s linear {delay:.2f}s infinite"
        g = lambda c, inner: f'<g style="{st(c)}">{inner}</g>'
        leg = lambda a, b: g(a, '<line x1="0" y1="0" x2="0" y2="10"/><g transform="translate(0,10)">'
                             + g(b, '<line x1="0" y1="0" x2="0" y2="10"/>') + '</g>')
        arm = lambda a, b: g(a, '<line x1="0" y1="0" x2="0" y2="7"/><g transform="translate(0,7)">'
                             + g(b, '<line x1="0" y1="0" x2="0" y2="7"/>') + '</g>')
        face = g("eyes", '<circle class="eye" cx="-1.9" cy="-1" r=".9"/><circle class="eye" cx="1.9" cy="-1" r=".9"/>')
        upper = (
            '<line x1="0" y1="0" x2="0" y2="-15"/>'
            f'<g transform="translate(0,-13)">{arm("a2", "f2")}{arm("a1", "f1")}</g>'
            f'<g transform="translate(0,-20.6)">{g("head", "<circle class=\"a4\" stroke=\"none\" r=\"5.4\"/>" + face)}</g>'
        )
        body = f'<g transform="translate(0,-20)">{leg("t2", "s2")}{leg("t1", "s1")}{g("tor", upper)}</g>'
        fig = g("face", g("body", g("sink", body)))
        return f'<g class="{cls}"><g class="fig">{g("pos", f"<g transform=\"scale({scale})\">{fig}</g>")}</g></g>'


class Duo:
    def __init__(self, *actors: Actor):
        self.actors = actors
        self.T = 1.0

    def finish(self, T: float | None = None):
        T = T or max(a.t for a in self.actors) + 0.01
        T = max(T, max(a.t for a in self.actors))
        for a in self.actors:
            a.finish(T)
        self.T = T
        return self

    def css(self) -> str:
        return "\n".join(a.css() for a in self.actors)

    def svg(self, delay: float = 0.0, scale: float = 1.0) -> str:
        cls = ["s4", "s3"]
        return "".join(a.svg(delay, cls[i % 2], scale) for i, a in enumerate(self.actors))


def sync(*xs: Actor):
    t = max(a.t for a in xs)
    for a in xs:
        a.wait(t - a.t)


def face_each(a: Actor, b: Actor):
    a.face_to(b.cur["pos"][0])
    b.face_to(a.cur["pos"][0])


def high_five(a: Actor, b: Actor):
    sync(a, b)
    face_each(a, b)
    sync(a, b)
    for x in (a, b):
        x.glance(1.6, -4)
        x.crouch(0.1, 0.5)
        x.to(0.14, body=-7, t1=-6, s1=8, t2=6, s2=10, sink=0, a1=-155, f1=-25, tor=-4)
        x.to(0.1, body=-8)
        x.to(0.14, body=0, a1=-140)
        x.crouch(0.07, 0.5)
        x.stand(0.2)
    sync(a, b)


def approach(mover: Actor, other: Actor, gap: float):
    d = 1 if other.cur["pos"][0] > mover.cur["pos"][0] else -1
    mover.run_to(other.cur["pos"][0] - d * (gap + 4))


def dance_off(a: Actor, b: Actor):
    sync(a, b)
    face_each(a, b)
    sync(a, b)
    a.dance()
    b.dance()
    sync(a, b)


def hug_duo(a: Actor, b: Actor, S: float):
    approach(a, b, 9 * S)
    sync(a, b)
    face_each(a, b)
    sync(a, b)
    a.hug()
    b.hug()
    sync(a, b)


def tap_duo(a: Actor, b: Actor):
    sync(a, b)
    a.to(0.15, a1=-95, f1=-30, tor=6).wait(0.15).to(0.18, a1=STAND["a1"], f1=STAND["f1"], tor=-6)
    b.wait(0.2).glance(-1.6, 6, d=0.1)
    b.jump(16)
    b.turn()
    a.wait(0.3).to(0.2, tor=0)
    sync(a, b)


def header_scene(S: float) -> Duo:
    g = 176
    a = Actor("ha", 600, g, face=-1)
    b = Actor("hb", 720, g, face=-1)
    a.wait(1).walk_to(525).peek().run_to(350).look_around()
    b.wait(4.2).walk_to(350 + 18 * S, speed=60)
    tap_duo(b, a)
    hug_duo(b, a, S)
    b.run_to(b.cur["pos"][0] + 26 * S)
    dance_off(a, b)
    for x in (a, b):
        x.glance(0, 0).wait(0.4)
    b.turn().run_to(650)
    a.wait(0.35).run_to(690)
    sync(a, b)
    for x in (a, b):
        x.wait(1.2)
    a.run_to(600)
    b.run_to(720).turn()
    return Duo(a, b).finish()


def card_scene(w: int, g: int, k: int, S: float) -> Duo:
    a = Actor("pa", w + 30, g, face=-1)
    b = Actor("pb", w + 30, g, face=-1)
    a.wait(0.5).run_to(250).look_around()
    b.wait(2.4).walk_to(w - 22).glance(1.6, -6).wait(0.3)
    sync(a, b)
    a.turn().glance(1.6, 0).wave(2)
    b.wait(0.45).wave(2)
    sync(a, b)
    if k % 3 == 0:
        b.run_to(250 + 18 * S)
        high_five(a, b)
    elif k % 3 == 1:
        b.run_to(250 + 30 * S)
        dance_off(a, b)
    else:
        hug_duo(b, a, S)
    a.turn().run_to(-30)
    b.wait(0.35).run_to(-30)
    sync(a, b)
    for x in (a, b):
        x.tp(w + 30).wait(0.6 + (k % 3) * 0.6)
    return Duo(a, b).finish()


def stats_scene(w: int, g: float, S: float) -> Duo:
    a = Actor("sa", w + 40, g, face=-1)
    b = Actor("sb", w + 90, g, face=-1)
    a.wait(1).run_to(620)
    b.wait(1.3).run_to(620 + 22 * S)
    sync(a, b)
    for x in (a, b):
        x.glance(1.6, 16).wait(0.8)
    a.turn().glance(1.6, 0)
    b.wait(0.2).glance(1.6, -4)
    sync(a, b)
    dance_off(a, b)
    b.run_to(430)
    a.wait(0.3).run_to(430 + 22 * S)
    sync(a, b)
    b.turn().wave(2)
    a.wait(0.3).wave(2)
    sync(a, b)
    b.turn().run_to(-40)
    a.wait(0.3).run_to(-90)
    sync(a, b)
    a.wait(2).tp(w + 40).turn()
    b.wait(2).tp(w + 90).turn()
    return Duo(a, b).finish()


def bars_scene(spots, best: int, floor: float, S: float) -> Duo:
    left, right = spots[0], spots[-1]
    a = Actor("ga", right[0], floor, face=-1)
    b = Actor("gb", 870, floor, face=-1)
    a.run_to(left[0] + 10)
    b.wait(0.25).run_to(left[0] - 6).glance(1.6, 0)
    a.glance(0, 0).wait(0.25).turn().glance(1.6, -6).wait(0.2)
    sync(a, b)
    b.turn().glance(1.6, -10)
    for j, (x, y) in enumerate(spots[1:], 1):
        lift = 10 + max(0, a.cur["pos"][1] - y) * 0.6
        a.hop_to(x, y, lift)
        if j == best:
            sync(a, b)
            a.glance(0.6, 14).wave(2)
            b.wait(0.3).jump(13).wave(1)
            sync(a, b)
            b.glance(1.6, -10)
    a.run_to(left[0] - 6 + 18 * S)
    b.face_to(a.cur["pos"][0])
    high_five(b, a)
    b.turn().run_to(right[0])
    a.wait(0.3).run_to(right[0] - 24 * S)
    sync(a, b)
    for x in (a, b):
        x.look_around()
    b.run_to(870)
    a.run_to(right[0]).wait(0.6)
    if a.cur["face"] > 0:
        a.turn()
    if b.cur["face"] > 0:
        b.turn()
    return Duo(a, b).finish(max(28.0, max(a.t, b.t) + 0.5))


def rope_scene(x0: float, x1: float, y: float, S: float) -> Duo:
    a = Actor("la", x0, y, face=1)
    b = Actor("lb", x1, y, face=-1)
    mid = (x0 + x1) / 2
    gap = 26 * S

    def meet(lead: Actor, duck: Actor, extra: str):
        near = 7 * S if extra == "hug" else gap / 2
        lead.walk_to(mid - lead.cur["face"] * near, balance=True)
        duck.walk_to(mid - duck.cur["face"] * near, balance=True)
        sync(lead, duck)
        for x in (lead, duck):
            x.glance(1.6, 0).wait(0.4)
        if extra == "hug":
            lead.hug()
            duck.hug()
        else:
            lead.dance()
            duck.dance()
        sync(lead, duck)
        duck.crouch(0.3, 1.1).wait(0.9)
        lead.wait(0.2).hop_to(mid + lead.cur["face"] * gap, y, 28 * S)
        sync(lead, duck)
        duck.stand(0.25)
        for x in (lead, duck):
            x.turn().glance(0, 0)
        lead.wave(2)
        duck.wait(0.3).wave(1)
        sync(lead, duck)
        lead.turn()
        duck.turn()

    meet(a, b, "hug")
    a.walk_to(x1, balance=True).turn()
    b.walk_to(x0, balance=True).turn()
    sync(a, b)
    meet(b, a, "dance")
    b.walk_to(x1, balance=True).turn()
    a.walk_to(x0, balance=True).turn()
    return Duo(a, b).finish()


# ---------------------------------------------------------------------------
# Pinball Dot-Matrix & OLED Display Engine (inspired by pedrocatalao)
# ---------------------------------------------------------------------------

DMD_PITCH = 3
DMD_COLS = 150
DMD_ROWS = 73
DMD_W = DMD_COLS * DMD_PITCH  # 450
DMD_H = DMD_ROWS * DMD_PITCH  # 219
DMD_DOT = 2.4

DMD_GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
    ".": ["..", "..", "..", "..", "..", "##", "##"],
    ",": ["..", "..", "..", "..", ".#", ".#", "#."],
    ":": ["..", "##", "##", "..", "##", "##", ".."],
    "%": ["##...", "##..#", "...#.", "..#..", ".#...", "#..##", "...##"],
    "/": [".....", "....#", "...#.", "..#..", ".#...", "#....", "....."],
    "-": ["....", "....", "....", "####", "....", "....", "...."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
}


def dmd_text_width(text: str, scale: int = 1) -> int:
    if not text:
        return 0
    w = sum(len(DMD_GLYPHS.get(ch.upper(), DMD_GLYPHS[" "])[0]) for ch in text)
    return (w + max(0, len(text) - 1)) * scale


def dmd_text_cells(text: str, col: int, row: int, scale: int = 1) -> list[tuple[int, int]]:
    cells: list[tuple[int, int]] = []
    x = col
    for ch in text:
        g = DMD_GLYPHS.get(ch.upper(), DMD_GLYPHS[" "])
        for fy, line in enumerate(g):
            for fx, c in enumerate(line):
                if c == "#":
                    for i in range(scale):
                        for j in range(scale):
                            cells.append((x + fx * scale + i, row + fy * scale + j))
        x += (len(g[0]) + 1) * scale
    return cells


def dmd_char_cells(text: str, col: int, row: int, scale: int = 1) -> list[list[tuple[int, int]]]:
    out = []
    x = col
    for ch in text:
        g = DMD_GLYPHS.get(ch.upper(), DMD_GLYPHS[" "])
        out.append(dmd_text_cells(ch, x, row, scale))
        x += (len(g[0]) + 1) * scale
    return out


def dmd_ring_cells(cx: float, cy: float, outer: float, thickness: float) -> list[tuple[int, int]]:
    cells = []
    for r in range(math.floor(cy - outer), math.ceil(cy + outer) + 1):
        for c in range(math.floor(cx - outer), math.ceil(cx + outer) + 1):
            d = math.hypot(c + 0.5 - cx, r + 0.5 - cy)
            if outer - thickness < d <= outer:
                cells.append((c, r))
    return cells


def dmd_rect_cells(c0: int, r0: int, w: int, h: int) -> list[tuple[int, int]]:
    return [(c, r) for r in range(r0, r0 + h) for c in range(c0, c0 + w)]


def dmd_merge_rects(cells: list[tuple[int, int]]) -> list[tuple[int, int, int, int]]:
    rows: dict[int, set[int]] = {}
    for c, r in cells:
        rows.setdefault(r, set()).add(c)
    open_r: dict[str, list[int]] = {}
    done: list[tuple[int, int, int, int]] = []
    for r in sorted(rows):
        cols = sorted(rows[r])
        seen: set[str] = set()
        i = 0
        while i < len(cols):
            j = i
            while j + 1 < len(cols) and cols[j + 1] == cols[j] + 1:
                j += 1
            key = f"{cols[i]}:{j - i + 1}"
            rect = open_r.get(key)
            if rect and rect[1] + rect[3] == r:
                rect[3] += 1
            else:
                if rect:
                    done.append(tuple(rect))
                open_r[key] = [cols[i], r, j - i + 1, 1]
            seen.add(key)
            i = j + 1
        for key in list(open_r):
            if key not in seen:
                done.append(tuple(open_r.pop(key)))
    done.extend(tuple(r) for r in open_r.values())
    done.sort(key=lambda x: (x[1], x[0]))
    return done


def dmd_cells_path(cells: list[tuple[int, int]]) -> str:
    return "".join(
        f"M{c * DMD_PITCH} {r * DMD_PITCH}h{w * DMD_PITCH}v{h * DMD_PITCH}h-{w * DMD_PITCH}z"
        for c, r, w, h in dmd_merge_rects(cells)
    )


def dmd_dots_path(cells: list[tuple[int, int]]) -> str:
    center = lambda n: n * DMD_PITCH + DMD_PITCH / 2
    span = lambda n: (n - 1) * DMD_PITCH + DMD_PITCH / 2
    parts = []
    for c, r, w, h in dmd_merge_rects(cells):
        if w >= h:
            for dy in range(h):
                parts.append(f"M{center(c):g} {center(r + dy):g}h{span(w):g}")
        else:
            for dx in range(w):
                parts.append(f"M{center(c + dx):g} {center(r):g}v{span(h):g}")
    return "".join(parts)


def dmd_render(cells: list[tuple[int, int]], color: str, dots: bool = True, opacity: float | None = None, cls: str = "") -> str:
    if not cells:
        return ""
    cls_a = f' class="{cls}"' if cls else ""
    if dots:
        op = f' stroke-opacity="{opacity}"' if opacity is not None else ""
        return f'<path d="{dmd_dots_path(cells)}" fill="none" stroke="{color}" stroke-width="{DMD_DOT}" stroke-linecap="round" stroke-dasharray="0 {DMD_PITCH}"{cls_a}{op}/>'
    op = f' fill-opacity="{opacity}"' if opacity is not None else ""
    return f'<path d="{dmd_cells_path(cells)}" fill="{color}"{cls_a}{op}/>'


def dmd_sparkle_patterns(prefix: str) -> tuple[str, str]:
    """6 pseudo-random dot-tile patterns that reveal a slide like a pinball sparkle dissolve."""
    # Deterministic hash over 16x16 cell tile (48x48px)
    buckets: list[list[tuple[int, int]]] = [[] for _ in range(6)]
    for r in range(16):
        for c in range(16):
            idx = ((c * 37 + r * 17 + (c ^ r) * 13) & 0xFF) % 6
            buckets[idx].append((c, r))
    pats = []
    rects = []
    for k, b in enumerate(buckets):
        pats.append(f'<pattern id="{prefix}p{k}" width="48" height="48" patternUnits="userSpaceOnUse"><path d="{dmd_cells_path(b)}" fill="#fff"/></pattern>')
        rects.append(f'<rect class="{prefix}k{k}" x="0" y="0" width="{DMD_W}" height="{DMD_H}" fill="url(#{prefix}p{k})"/>')
    rects.append(f'<rect class="{prefix}all" x="0" y="0" width="{DMD_W}" height="{DMD_H}" fill="#fff"/>')
    return "".join(pats), f'<mask id="{prefix}" maskUnits="userSpaceOnUse" x="0" y="0" width="{DMD_W}" height="{DMD_H}">{"".join(rects)}</mask>'


def dmd_summary_card(mode: str, s: dict) -> str:
    """Pinball Plasma-Amber Round-LED Dot-Matrix Stats Card with 5 pinball transitions + LED ring."""
    if mode == "dark":
        panel, border, lit, shine, unlit_op = "#0d0b07", "#2c2214", "#ffab1a", "#fff2cc", 0.09
    else:
        panel, border, lit, shine, unlit_op = "#faf6ef", "#e5d7be", "#92400e", "#d97706", 0.08

    active_days = sum(1 for _, n in s["days"] if n > 0)
    total_days = max(1, len(s["days"]))
    active_pct = round(100 * active_days / total_days)

    slides = [
        ("CONTRIBS 12M", f"{s['contributions']:,}", "LAST 12 MONTHS"),
        ("PULL REQ", f"{s['gh']['all_prs']}", f"MERGED  {s['gh']['merged_prs']}"),
        ("ISSUES", f"{s['gh']['all_issues']}", f"REVIEWS {s['gh']['reviews']}"),
        ("REPOS", f"{s['repos']}", f"STARS   {s['stars']}"),
        ("BEST STREAK", f"{s['longest']}D", f"CURRENT {s['current']}D"),
    ]
    T = 20.0
    slot = T / len(slides)  # 4.0s per slide

    css: list[str] = []
    defs: list[str] = []

    # Sparkle mask for slide 0
    sp_pats, sp_mask = dmd_sparkle_patterns("sp0")
    defs.append(sp_pats)
    defs.append(sp_mask)
    for k in range(6):
        t0 = k * 0.10
        t1 = (k + 1) * 0.10
        css.append(
            f".sp0k{k}{{animation:sp0k{k} {T}s infinite}}"
            f"@keyframes sp0k{k}{{0%{{opacity:0}}{t0/T*100:.3f}%{{opacity:0;animation-timing-function:steps(1,end)}}{t1/T*100:.3f}%{{opacity:1}}99.9%{{opacity:1;animation-timing-function:steps(1,end)}}100%{{opacity:0}}}}"
        )
    css.append(
        f".sp0all{{animation:sp0all {T}s infinite}}"
        f"@keyframes sp0all{{0%{{opacity:0}}{0.60/T*100:.3f}%{{opacity:0;animation-timing-function:steps(1,end)}}{0.62/T*100:.3f}%{{opacity:1}}99.9%{{opacity:1;animation-timing-function:steps(1,end)}}100%{{opacity:0}}}}"
    )

    # Slide 0: sparkle in, vertical roll out at t=4.0s
    css.append(
        f".ds0{{animation:ds0 {T}s infinite}}"
        f"@keyframes ds0{{0%{{opacity:1;transform:translateY(0)}}18%{{opacity:1;transform:translateY(0);animation-timing-function:steps(60)}}20%{{opacity:1;transform:translateY(-213px)}}20.1%{{opacity:0;transform:translateY(0)}}100%{{opacity:0;transform:translateY(0)}}}}"
    )
    # Slide 1: vertical roll in (18%->20%), curtain wipe out (38%->40%)
    css.append(
        f".ds1{{animation:ds1 {T}s infinite}}"
        f"@keyframes ds1{{0%,17.99%{{opacity:0;transform:translateY(0)}}18%{{opacity:1;transform:translateY(213px);animation-timing-function:steps(60)}}20%,40%{{opacity:1;transform:translateY(0)}}40.1%,100%{{opacity:0;transform:translateY(0)}}}}"
        f".wo1{{transform-box:fill-box;transform-origin:right;animation:wo1 {T}s infinite}}"
        f"@keyframes wo1{{0%,38%{{transform:scaleX(1);animation-timing-function:steps(75)}}40%{{transform:scaleX(0)}}100%{{transform:scaleX(1)}}}}"
    )
    defs.append('<mask id="wo1" maskUnits="userSpaceOnUse" x="0" y="0" width="450" height="219"><rect class="wo1" x="0" y="0" width="248" height="219" fill="#fff"/></mask>')

    # Slide 2: curtain wipe in with glowing sweep bar (38%->40%)
    css.append(
        f".ds2{{animation:ds2 {T}s infinite}}"
        f"@keyframes ds2{{0%,37.99%{{opacity:0}}38%,59.99%{{opacity:1}}60%,100%{{opacity:0}}}}"
        f".wi2{{transform-box:fill-box;transform-origin:left;animation:wi2 {T}s infinite}}"
        f"@keyframes wi2{{0%,38%{{transform:scaleX(0);animation-timing-function:steps(75)}}40%,99.9%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}"
        f".wb2{{animation:wb2 {T}s infinite}}"
        f"@keyframes wb2{{0%,37.99%{{opacity:0;transform:translateX(0)}}38%{{opacity:1;transform:translateX(0);animation-timing-function:steps(75)}}40%{{opacity:1;transform:translateX(244px)}}40.1%,100%{{opacity:0;transform:translateX(0)}}}}"
    )
    defs.append('<mask id="wi2" maskUnits="userSpaceOnUse" x="0" y="0" width="450" height="219"><rect class="wi2" x="0" y="0" width="248" height="219" fill="#fff"/></mask>')

    # Slide 3: arcade blink-in (60%->62.4%)
    css.append(
        f".ds3{{animation:ds3 {T}s infinite}}"
        f"@keyframes ds3{{0%,59.99%{{opacity:0}}60%{{opacity:1;animation-timing-function:steps(1,end)}}60.6%{{opacity:0;animation-timing-function:steps(1,end)}}61.2%{{opacity:1;animation-timing-function:steps(1,end)}}61.8%{{opacity:0;animation-timing-function:steps(1,end)}}62.4%,79.99%{{opacity:1}}80%,100%{{opacity:0}}}}"
    )

    # Slide 4: typewriter dot-by-dot reveal (80%->100%)
    css.append(
        f".ds4{{animation:ds4 {T}s infinite}}"
        f"@keyframes ds4{{0%,79.99%{{opacity:0}}80%,99.99%{{opacity:1}}100%{{opacity:0}}}}"
    )

    # Diagonal shine masks for each slide
    for idx in range(len(slides)):
        t_sh0 = (idx * slot + 1.1) / T * 100
        t_sh1 = (idx * slot + 2.0) / T * 100
        css.append(
            f".sh{idx}{{animation:sh{idx} {T}s infinite}}"
            f"@keyframes sh{idx}{{0%,{t_sh0:.3f}%{{transform:translateX(-30px) skewX(-25deg);animation-timing-function:steps(40)}}{t_sh1:.3f}%,100%{{transform:translateX(300px) skewX(-25deg)}}}}"
        )
        defs.append(f'<mask id="sh{idx}" maskUnits="userSpaceOnUse" x="0" y="0" width="450" height="219"><rect class="sh{idx}" x="0" y="0" width="16" height="219" fill="#fff" transform="translate(-30 0)"/></mask>')

    # Right-side stepped LED active-days ring
    ring_cx, ring_cy, ring_r = 113.5, 41.5, 24.0
    ring_px_r = 22.0 * DMD_PITCH  # 66
    ring_circ = 2 * math.pi * ring_px_r
    ring_offset = ring_circ * (1 - active_pct / 100)
    css.append(
        f".rfill{{animation:rfill 1.4s steps(40) 0.2s both}}"
        f"@keyframes rfill{{from{{stroke-dashoffset:{ring_circ:.1f}}}}}"
    )
    defs.append(
        f'<mask id="rfill" maskUnits="userSpaceOnUse" x="0" y="0" width="450" height="219">'
        f'<circle class="rfill" cx="{ring_cx * DMD_PITCH:.1f}" cy="{ring_cy * DMD_PITCH:.1f}" r="{ring_px_r:.1f}" '
        f'stroke="#fff" stroke-width="18" fill="none" stroke-dasharray="{ring_circ:.1f}" stroke-dashoffset="{ring_offset:.1f}" '
        f'transform="rotate(-90 {ring_cx * DMD_PITCH:.1f} {ring_cy * DMD_PITCH:.1f})"/></mask>'
    )
    defs.append('<clipPath id="dreg"><rect x="0" y="3" width="248" height="213"/></clipPath>')

    # Build slide SVG layers
    slide_svgs = []
    for idx, (label, big, sub) in enumerate(slides):
        if idx == 4:
            # Typewriter per-character reveal
            parts = []
            ci = 0
            for text_str, row, sc, op in [(label, 4, 1, None), (big, 23, 2, None), (sub, 46, 1, 0.58)]:
                for ch_c in dmd_char_cells(text_str, 4, row, sc):
                    if ch_c:
                        st = 80.0 + ci * 0.25
                        en = st + 0.22
                        css.append(
                            f".tw{ci}{{animation:tw{ci} {T}s infinite}}"
                            f"@keyframes tw{ci}{{0%,{st:.3f}%{{opacity:0;animation-timing-function:steps(1,end)}}{en:.3f}%,99.9%{{opacity:1}}100%{{opacity:0}}}}"
                        )
                        parts.append(dmd_render(ch_c, lit, True, op, f"tw{ci}"))
                    ci += 1
            big_cells = dmd_text_cells(big, 4, 23, 2)
            parts.append(f'<g mask="url(#sh{idx})">{dmd_render(big_cells, shine, True)}</g>')
            slide_svgs.append(f'<g class="ds4" opacity="0">{"".join(parts)}</g>')
        else:
            lbl_c = dmd_text_cells(label, 4, 4, 1)
            big_c = dmd_text_cells(big, 4, 23, 2)
            sub_c = dmd_text_cells(sub, 4, 46, 1)
            inner = (
                dmd_render(lbl_c, lit, True)
                + dmd_render(big_c, lit, True)
                + dmd_render(sub_c, lit, True, 0.58)
                + f'<g mask="url(#sh{idx})">{dmd_render(big_c, shine, True)}</g>'
            )
            if idx == 0:
                slide_svgs.append(f'<g class="ds0"><g mask="url(#sp0)">{inner}</g></g>')
            elif idx == 1:
                slide_svgs.append(f'<g class="ds1" opacity="0"><g mask="url(#wo1)">{inner}</g></g>')
            elif idx == 2:
                slide_svgs.append(f'<g class="ds2" opacity="0"><g mask="url(#wi2)">{inner}</g></g>')
            else:
                slide_svgs.append(f'<g class="ds3" opacity="0">{inner}</g>')

    # Unlit LED dot grid
    unlit_rows = "".join(f"M1.5 {y + 1.5:g}h{(DMD_COLS - 1) * DMD_PITCH + 1.5:g}" for y in range(0, DMD_H, DMD_PITCH))
    unlit_svg = f'<path d="{unlit_rows}" fill="none" stroke="{lit}" stroke-width="{DMD_DOT}" stroke-linecap="round" stroke-dasharray="0 {DMD_PITCH}" stroke-opacity="{unlit_op}"/>'

    # Right side: ACTIVE DAYS label + LED ring + big percentage
    ring_c = dmd_ring_cells(ring_cx, ring_cy, ring_r, 4.5)
    pct_str = f"{active_pct}%"
    pct_w = dmd_text_width(pct_str, 2)
    pct_c = dmd_text_cells(pct_str, round(ring_cx - pct_w / 2), round(ring_cy - 7), 2)
    right_lbl = dmd_text_cells("ACTIVE DAYS", 85, 4, 1)

    sweep_bar = dmd_render([(0, r) for r in range(2, DMD_ROWS - 2)] + [(1, r) for r in range(2, DMD_ROWS - 2)], shine, True, None, "wb2")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{DMD_W}" height="{DMD_H}" viewBox="0 0 {DMD_W} {DMD_H}" fill="none" role="img" aria-label="Pinball Dot-Matrix GitHub Stats">
<style>
{"".join(css)}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>
<rect x="0.5" y="0.5" width="{DMD_W - 1}" height="{DMD_H - 1}" rx="10" fill="{panel}" stroke="{border}"/>
{unlit_svg}
<defs>{"".join(defs)}</defs>
<g clip-path="url(#dreg)">
{"".join(slide_svgs)}
{sweep_bar}
</g>
{dmd_render(right_lbl, lit, True, 0.6)}
{dmd_render(ring_c, lit, True, 0.2)}
<g mask="url(#rfill)">{dmd_render(ring_c, lit, True)}</g>
{dmd_render(pct_c, lit, True)}
</svg>"""


def dmd_rhythm_card(mode: str, s: dict) -> str:
    """Square-Pixel OLED Weekly Rhythm Card (inspired by pedrocatalao's OLED cyan display)."""
    if mode == "dark":
        panel, border, lit, shine, dim_op = "#070c10", "#172a36", "#38bdf8", "#e0f2fe", 0.55
    else:
        panel, border, lit, shine, dim_op = "#f2f8fc", "#cde2ef", "#0369a1", "#38bdf8", 0.62

    # Compute weekday contribution totals (Mon=0..Sun=6)
    wk = [0] * 7
    for ds, n in s["days"]:
        wk[datetime.fromisoformat(ds).weekday()] += n
    day_names = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    day_letters = ["M", "T", "W", "T", "F", "S", "S"]
    peak_i = max(range(7), key=lambda i: wk[i])
    peak_v = max(1, wk[peak_i])
    total_w = max(1, sum(wk))
    weekday_pct = round(100 * sum(wk[:5]) / total_w)

    # Left side: 7 OLED vertical bars (cells col 6..74, rows 18..57)
    bar_svgs = []
    bar_css = []
    max_h = 34
    for i, val in enumerate(wk):
        bh = max(3, round(max_h * val / peak_v))
        bc = 6 + i * 10
        br = 54 - bh
        cells = dmd_rect_cells(bc, br, 7, bh)
        color = shine if i == peak_i else lit
        op = 1.0 if i == peak_i else 0.72
        delay = 0.15 + i * 0.10
        bar_css.append(
            f".ob{i}{{transform-box:fill-box;transform-origin:bottom;animation:obg 1.0s steps(12) {delay:.2f}s both,obp 10s steps(4) {3.0 + i * 0.18:.2f}s infinite}}"
        )
        bar_svgs.append(dmd_render(cells, color, dots=False, opacity=op, cls=f"ob{i}"))
        # Day initial under bar
        lbl_c = dmd_text_cells(day_letters[i], bc + 1, 58, 1)
        bar_svgs.append(dmd_render(lbl_c, shine if i == peak_i else lit, dots=False, opacity=1.0 if i == peak_i else dim_op))

    # Right side: cycling OLED callout slides
    callouts = [
        ("BUSIEST", day_names[peak_i], f"{wk[peak_i]} COMMITS"),
        ("WEEKDAYS", f"{weekday_pct}%", "MON - FRI"),
        ("STREAK", f"{s['longest']}D", f"NOW {s['current']}D"),
    ]
    T = 12.0
    for idx in range(len(callouts)):
        a = idx * (100 / len(callouts))
        b = (idx + 1) * (100 / len(callouts))
        bar_css.append(
            f".oc{idx}{{animation:oc{idx} {T}s infinite}}"
            f"@keyframes oc{idx}{{0%,{max(0, a - 0.01):.2f}%{{opacity:0}}{a:.2f}%,{b - 2:.2f}%{{opacity:1;transform:translateY(0)}}{b:.2f}%,100%{{opacity:0;transform:translateY(-8px)}}}}"
        )

    callout_svgs = []
    for idx, (top, big, sub) in enumerate(callouts):
        tc = dmd_text_cells(top, 84, 18, 1)
        bc = dmd_text_cells(big, 84, 30, 2)
        sc = dmd_text_cells(sub, 84, 52, 1)
        callout_svgs.append(
            f'<g class="oc{idx}" {"" if idx == 0 else "opacity=\"0\""}>'
            + dmd_render(tc, lit, dots=False, opacity=dim_op)
            + dmd_render(bc, shine, dots=False)
            + dmd_render(sc, lit, dots=False, opacity=0.78)
            + "</g>"
        )

    title_c = dmd_text_cells("WEEKLY RHYTHM", 6, 4, 1)
    oled_tag = dmd_text_cells("OLED", 122, 4, 1)
    sep_cells = [(79, r) for r in range(16, 65, 2)]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{DMD_W}" height="{DMD_H}" viewBox="0 0 {DMD_W} {DMD_H}" fill="none" role="img" aria-label="OLED Weekly Rhythm">
<style>
@keyframes obg{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}
@keyframes obp{{0%,88%,100%{{opacity:1}}94%{{opacity:0.45}}}}
{"".join(bar_css)}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>
<rect x="0.5" y="0.5" width="{DMD_W - 1}" height="{DMD_H - 1}" rx="10" fill="{panel}" stroke="{border}"/>
{dmd_render(title_c, lit, dots=False)}
{dmd_render(oled_tag, lit, dots=False, opacity=0.38)}
{dmd_render(sep_cells, lit, dots=False, opacity=0.22)}
{"".join(bar_svgs)}
{"".join(callout_svgs)}
</svg>"""


# ---------------------------------------------------------------------------
# Custom Orbital Pixel-Art Mascot SVG (inspired by innng's floating sprite charm)
# ---------------------------------------------------------------------------

def mascot_svg(t: dict) -> str:
    """Tiny animated retro pixel-art ISRO satellite + neural pulse mascot."""
    w, h = 110, 44
    extra = """
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3.5px)}}
@keyframes ping{0%{opacity:0;transform:scale(.4)}40%{opacity:.95}100%{opacity:0;transform:scale(1.6)}}
@keyframes blink{0%,45%,55%,100%{opacity:1}50%{opacity:.15}}
.sat{animation:bob 3.2s ease-in-out infinite}
.wave1{transform-box:fill-box;transform-origin:center;animation:ping 2.2s ease-out infinite}
.wave2{transform-box:fill-box;transform-origin:center;animation:ping 2.2s ease-out 0.75s infinite}
.led{animation:blink 2.4s steps(1) infinite}
"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
{base_style(t, extra)}
<g class="sat">
  <!-- left solar wing -->
  <rect class="a2" x="12" y="16" width="22" height="12" rx="1.5"/>
  <path stroke="{t['bg']}" stroke-width="1" d="M19 16v12M26 16v12M12 22h22"/>
  <rect class="a3" x="34" y="20" width="6" height="4"/>
  <!-- core body -->
  <rect class="card" x="40" y="13" width="20" height="18" rx="3"/>
  <rect class="a4" x="44" y="17" width="12" height="10" rx="1.5"/>
  <circle class="led" cx="50" cy="22" r="2.2" fill="{t['bg']}"/>
  <!-- right solar wing -->
  <rect class="a3" x="60" y="20" width="6" height="4"/>
  <rect class="a2" x="66" y="16" width="22" height="12" rx="1.5"/>
  <path stroke="{t['bg']}" stroke-width="1" d="M73 16v12M80 16v12M66 22h22"/>
  <!-- antenna + neural signal rings -->
  <line class="s3" x1="50" y1="13" x2="50" y2="7" stroke-width="1.8" stroke-linecap="round"/>
  <circle class="a4" cx="50" cy="6" r="2"/>
  <circle class="s4 wave1" cx="50" cy="6" r="5" fill="none" stroke-width="1.2"/>
  <circle class="s3 wave2" cx="50" cy="6" r="5" fill="none" stroke-width="1.2"/>
  <!-- tiny stars -->
  <circle class="a3" cx="6" cy="11" r="1.2"/>
  <circle class="a4" cx="98" cy="10" r="1.4"/>
  <circle class="a2" cx="94" cy="34" r="1.1"/>
</g>
</svg>"""


# ---------------------------------------------------------------------------
# qwelpl-Inspired Animated Profile Cards (Header, Pills, Project/Contrib Cards,
# Heatmap Stats, Monthly Bar-Hopper, Language Tightrope)
# ---------------------------------------------------------------------------

def header_svg(t: dict, s: dict) -> str:
    w, h = 840, 204
    words = ["llm internals", "5g ai + cuda", "embodied agents", "geospatial ml"]
    cycle = len(words) * 3
    pct = 100 / len(words)
    cyc_els = []
    for i, word in enumerate(words):
        cyc_els.append(
            f'<text x="2" y="164" class="word" style="animation-delay:{1.2 + i * 3}s">'
            f'<tspan class="ghost">i build </tspan><tspan class="hl a4">{escape(word)}</tspan></text>'
        )
    rows = [
        ("role", "SWE · IOS-MCN, IIT Delhi"),
        ("prev", "W4S Lab · RRSC, ISRO"),
        ("latest", f"{s['latest']['name'][:16]} ({ago(s['latest']['pushedAt'])})"),
        ("streak", f"{s['longest']}d best · {s['current']}d now"),
        ("based in", "New Delhi, India"),
    ]
    px, py, pw, ph = 500, 22, 340, 162
    panel = []
    for i, (k, v) in enumerate(rows):
        y = py + 56 + i * 21
        panel.append(
            f'<g class="r" style="animation-delay:{0.6 + i * 0.08:.2f}s">'
            f'<text x="{px + 22}" y="{y}" class="faint" font-size="12">{k}</text>'
            f'<text x="{px + pw - 22}" y="{y}" class="fg mono" font-size="12" text-anchor="end">{escape(v)}</text></g>'
        )
    duo = header_scene(1.35)
    extra = f"""
.word{{font-family:{SANS};font-size:22px;opacity:0;animation:cyc {cycle}s ease-in-out infinite}}
.ghost{{fill:transparent}}
.hl{{font-weight:600}}
@keyframes cyc{{0%{{opacity:0}}{pct*0.15:.2f}%{{opacity:1}}{pct*0.85:.2f}%{{opacity:1}}{pct:.2f}%{{opacity:0}}100%{{opacity:0}}}}
.sep{{stroke:{t['border']};stroke-width:1}}
{fig_css(t['bg'])}
{duo.css()}
"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
{base_style(t, extra)}
{duo.svg(-0.5, scale=1.35)}
<g transform="translate(10,0)">
<text x="2" y="48" class="mute r" font-size="18">hey there, i'm</text>
<text x="0" y="120" class="fg r" font-size="72" font-weight="700" style="animation-delay:.12s">akshit</text>
<text x="2" y="164" class="mute f" font-size="22" style="animation-delay:.35s">i build</text>
{"".join(cyc_els)}
</g>
<g class="f" style="animation-delay:.15s">
<rect class="card" x="{px + .5}" y="{py + .5}" width="{pw - 1}" height="{ph - 1}" rx="12"/>
<text x="{px + 22}" y="{py + 29}" class="mute" font-size="12">live telemetry · @akshitsrivastava04</text>
<line class="sep" x1="{px + 22}" y1="{py + 40}" x2="{px + pw - 22}" y2="{py + 40}"/>
</g>
{"".join(panel)}
</svg>"""


def pill_svg(t: dict, label: str, icon: str, i: int) -> str:
    tw = len(label) * 7.5
    w, h = int(tw + 48), 32
    extra = f"""
.pl{{fill:{t['card']};stroke:{t['border']};stroke-width:1}}
.ic{{stroke:{t['mute']};stroke-width:1.5;fill:none;stroke-linecap:round;stroke-linejoin:round}}
"""
    icons = {
        "mail": '<rect x="-6.5" y="-4.5" width="13" height="9" rx="1.5"/><path d="M-6 -3.5l6 4.5 6-4.5"/>',
        "in": '<rect x="-6" y="-6" width="12" height="12" rx="2"/><path d="M-3 -1v4M-3 -3.3v.1M0 3v-4M0 0c0-1.5 3-1.5 3 0v3"/>',
        "pen": '<path d="M-5.5 5.5l2-5.5 7-7 3.5 3.5-7 7zM1.5 -5.5l3.5 3.5"/>',
        "ig": '<rect x="-6.5" y="-6.5" width="13" height="13" rx="3.8"/><circle r="3"/><circle cx="3.6" cy="-3.6" r=".35"/>',
        "code": '<path d="M-4.5 -2.5l-3 2.5 3 2.5M4.5 -2.5l3 2.5-3 2.5M1.5 -5.5l-3 11"/>',
        "chat": '<path d="M-6 -4.5h12a1.5 1.5 0 0 1 1.5 1.5v6a1.5 1.5 0 0 1-1.5 1.5H-1l-3.5 3v-3H-6A1.5 1.5 0 0 1-7.5 3v-6A1.5 1.5 0 0 1-6 -4.5z"/>',
    }
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
{base_style(t, extra)}
<g class="r" style="animation-delay:{0.2 + i * 0.08:.2f}s">
<rect class="pl" x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{h / 2 - .5}"/>
<g class="ic" transform="translate(19,16)">{icons[icon]}</g>
<text x="33" y="20.5" class="fg" font-size="13" font-weight="500">{escape(label)}</text>
</g>
</svg>"""


def card_svg(t: dict, p: dict, i: int, k: int = 0) -> str:
    w, h = 410, 132
    owner, _, repo = p["name"].rpartition(" / ")
    title = escape(repo)
    if owner:
        title = f'<tspan class="mute" font-weight="400">{escape(owner)} / </tspan>{title}'

    who = card_scene(w, h - 3, k, 1.0)
    pk = who.svg(-k * 2.3, scale=1.0)
    if k % 2:
        pk = f'<g transform="translate({w},0) scale(-1,1)">{pk}</g>'
    extra = f"""
.edge{{fill:none;stroke:{t['fg']};stroke-width:1.2;stroke-dasharray:1100;stroke-dashoffset:1100;opacity:.6;animation:draw 1.8s cubic-bezier(.6,0,.2,1) {0.15 * i:.2f}s forwards, fade-out 1.2s ease {1.9 + 0.15 * i:.2f}s forwards, e4 {DRIFT}s ease-in-out infinite}}
@keyframes fade-out{{to{{opacity:0}}}}
.tag{{fill:none;stroke:{t['border']}}}
.arrow{{stroke:{t['mute']};stroke-width:1.5;fill:none;stroke-linecap:round;stroke-linejoin:round}}
.ico{{stroke:{t['mute']};stroke-width:1.4;fill:none;stroke-linecap:round;stroke-linejoin:round}}
.dotfill{{fill:{t['mute']}}}
{fig_css(t['card'])}
{who.css()}
"""
    d = 0.15 * i
    meta = []
    mx = w - 24
    for j, (kind, n) in enumerate(reversed(p.get("meta", []))):
        label = str(n)
        mx -= len(label) * 7.2
        meta.append(
            f'<g class="f" style="animation-delay:{d + 0.8 + j * 0.08:.2f}s">'
            f'<g class="ico" transform="translate({mx - 12:.1f},106)">{ICONS[kind]}</g>'
            f'<text x="{mx:.1f}" y="110.5" class="mute mono" font-size="12">{label}</text></g>'
        )
        mx -= 34
    tags = []
    tx = 24
    for tag in p["tags"]:
        tw = len(tag) * 7.0 + 18
        tags.append(
            f'<g class="f" style="animation-delay:{d + 0.7:.2f}s"><rect class="tag" x="{tx}" y="96" width="{tw:.0f}" height="20" rx="10"/>'
            f'<text x="{tx + 9}" y="110" class="faint" font-size="11">{escape(tag)}</text></g>'
        )
        tx += tw + 8
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
{base_style(t, extra)}
<rect class="card" x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12"/>
<rect class="edge" x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12"/>
{pk}
<text x="24" y="38" class="fg r" font-size="17" font-weight="600" style="animation-delay:{d + 0.2:.2f}s">{title}</text>
<g class="r" style="animation-delay:{d + 0.3:.2f}s"><path class="arrow" d="M376 26 l8 8 l-8 8 M368 34 h15"/></g>
<text x="24" y="62" class="mute r" font-size="13" style="animation-delay:{d + 0.4:.2f}s">{escape(p['desc'][0])}</text>
<text x="24" y="80" class="mute r" font-size="13" style="animation-delay:{d + 0.48:.2f}s">{escape(p['desc'][1])}</text>
{"".join(tags)}
{"".join(meta)}
</svg>"""


def loop_anim(first: str, delay: float, again: str = "again") -> str:
    return (
        f"animation:{first} {delay:.2f}s forwards,"
        f"{again} {LOOP}s cubic-bezier(.4,0,.2,1) {LOOP_START + delay:.2f}s infinite"
    )


def stats_svg(t: dict, s: dict) -> str:
    w, h = 840, 250
    sr = stats_scene(w, 101.5, 1.25)
    extra = f"""
.cell{{opacity:0;transform-box:fill-box;transform-origin:center}}
@keyframes pop{{from{{opacity:0;transform:scale(.3)}}to{{opacity:1;transform:scale(1)}}}}
@keyframes wave{{0%{{opacity:1;transform:scale(1)}}2.5%{{opacity:.1;transform:scale(.35)}}6%{{opacity:1;transform:scale(1)}}100%{{opacity:1;transform:scale(1)}}}}
@keyframes again{{0%{{opacity:1;transform:translateY(0)}}2%{{opacity:0;transform:translateY(8px)}}6%{{opacity:1;transform:translateY(0)}}100%{{opacity:1;transform:translateY(0)}}}}
.sep{{stroke:{t['border']};stroke-width:1}}
{fig_css(t['card'])}
{sr.css()}
"""
    items = [
        (f"{s['contributions']:,}", "contributions"),
        (f"{s['repos']}", "public repos"),
        (f"{s['gh']['merged_prs']}", "merged prs"),
        (f"{s['followers']}", "followers"),
        (f"{s['longest']}d", "longest streak"),
    ]
    cols = []
    cw = (w - 48) / len(items)
    for i, (v, label) in enumerate(items):
        x = 24 + i * cw
        cols.append(
            f'<text x="{x:.0f}" y="62" class="fg mono r" font-size="28" font-weight="600" style="{loop_anim("rise .8s cubic-bezier(.2,.7,.2,1)", 0.1 + i * 0.1)}">{v}</text>'
            f'<text x="{x:.0f}" y="84" class="mute r" font-size="12" style="{loop_anim("rise .8s cubic-bezier(.2,.7,.2,1)", 0.15 + i * 0.1)}">{label}</text>'
        )
    weeks = 53
    recent = s["days"][-(weeks * 7):]
    first = datetime.fromisoformat(recent[0][0]).weekday()
    offset = (first + 1) % 7
    peak = max([n for _, n in recent] + [1])
    size, gap = 11, 3
    gx0 = (w - weeks * (size + gap) + gap) / 2
    cells = []
    for idx, (_, n) in enumerate(recent):
        k = idx + offset
        col, row = divmod(k, 7)
        if col >= weeks:
            break
        lvl = 0 if n == 0 else min(4, 1 + int(3 * n / peak + 0.5))
        x = gx0 + col * (size + gap)
        y = 118 + row * (size + gap)
        delay = 0.5 + col * 0.025 + row * 0.02
        fill = "" if lvl else f' fill="{t["cells"][0]}"'
        cells.append(
            f'<g class="a{lvl}"><rect class="cell" x="{x:.1f}" y="{y}" width="{size}" height="{size}" rx="2.5"{fill} style="{loop_anim("pop .5s cubic-bezier(.2,.7,.2,1)", delay, "wave")}"/></g>'
        )
    legend_x = w - 24 - 5 * 14 - 70
    legend = [f'<text x="{legend_x}" y="232" class="faint f" font-size="10" style="animation-delay:2s">less</text>']
    for i in range(5):
        legend.append(
            f'<g class="a{i}"><rect class="f" x="{legend_x + 30 + i * 14}" y="223" width="10" height="10" rx="2"{"" if i else " fill=" + chr(34) + t["cells"][0] + chr(34)} style="animation-delay:2s"/></g>'
        )
    legend.append(f'<text x="{legend_x + 30 + 5 * 14 + 4}" y="232" class="faint f" font-size="10" style="animation-delay:2s">more</text>')
    updated = datetime.now(timezone.utc).strftime("%b %d, %Y").lower()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
{base_style(t, extra)}
<rect class="card" x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12"/>
{"".join(cols)}
<line class="sep f" x1="24" y1="102" x2="{w - 24}" y2="102" style="animation-delay:.4s"/>
{sr.svg(-4, scale=1.25)}
{"".join(cells)}
<text x="24" y="232" class="faint f" font-size="10" style="animation-delay:2s">last 12 months  ·  updated {updated}</text>
{"".join(legend)}
</svg>"""


def calc_grade(s: dict) -> tuple[str, float]:
    g = s["gh"]
    exp = lambda x: 1 - 2 ** -x
    logn = lambda x: x / (1 + x)
    parts = [
        (2, exp(g["commits"] / 250)),
        (3, exp(g["all_prs"] / 25)),
        (1, exp(g["all_issues"] / 20)),
        (1, exp(g["reviews"] / 4)),
        (3, logn(s["stars"] / 30)),
        (1, logn(s["followers"] / 10)),
    ]
    pct = 100 * (1 - sum(w * v for w, v in parts) / sum(w for w, _ in parts))
    levels = [(1, "S"), (12.5, "A+"), (25, "A"), (37.5, "A-"), (50, "B+"), (62.5, "B"), (75, "B-"), (87.5, "C+"), (100, "C")]
    return next(l for th, l in levels if pct <= th), pct


def ghstats_svg(t: dict, s: dict) -> str:
    w, h = 840, 220
    g = s["gh"]
    level, pct = calc_grade(s)
    rx, ry, rr = 372, 118, 46
    circ = 2 * math.pi * rr
    rows = [
        ("commit", "commits", g["commits"]),
        ("pr", "pull requests", g["all_prs"]),
        ("issue", "issues", g["all_issues"]),
        ("review", "code reviews", g["reviews"]),
        ("repo", "repos active", g["contributed"]),
    ]
    extra = f"""
@keyframes again{{0%{{opacity:1;transform:translateY(0)}}2%{{opacity:0;transform:translateY(8px)}}6%{{opacity:1;transform:translateY(0)}}100%{{opacity:1;transform:translateY(0)}}}}
.ico{{stroke:{t['mute']};stroke-width:1.4;fill:none;stroke-linecap:round;stroke-linejoin:round}}
.dotfill{{fill:{t['mute']}}}
.sep{{stroke:{t['border']};stroke-width:1}}
.bar{{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0)}}
@keyframes up{{to{{transform:scaleY(1)}}}}
@keyframes reup{{0%{{transform:scaleY(1)}}3%{{transform:scaleY(0)}}9%{{transform:scaleY(1)}}100%{{transform:scaleY(1)}}}}
.track{{fill:none;stroke:inherit;stroke-width:6}}
.arc{{fill:none;stroke:inherit;stroke-width:6;stroke-linecap:round;stroke-dasharray:{circ:.1f};stroke-dashoffset:{circ:.1f}}}
@keyframes fill{{to{{stroke-dashoffset:{circ - circ * (100 - pct) / 100:.1f}}}}}
@keyframes refill{{0%{{stroke-dashoffset:{circ - circ * (100 - pct) / 100:.1f}}}3%{{stroke-dashoffset:{circ:.1f}}}12%{{stroke-dashoffset:{circ - circ * (100 - pct) / 100:.1f}}}100%{{stroke-dashoffset:{circ - circ * (100 - pct) / 100:.1f}}}}}
"""
    items = []
    for i, (icon, label, n) in enumerate(rows):
        y = 70 + i * 30
        a = loop_anim("rise .8s cubic-bezier(.2,.7,.2,1)", 0.2 + i * 0.08)
        items.append(
            f'<g class="r" style="{a}">'
            f'<g class="ico" transform="translate(32,{y - 4})">{ICONS[icon]}</g>'
            f'<text x="52" y="{y}" class="mute" font-size="13">{label}</text>'
            f'<text x="286" y="{y}" class="fg mono" font-size="13" font-weight="600" text-anchor="end">{n:,}</text></g>'
        )
    months: dict[str, int] = {}
    for d, n in s["days"]:
        months[d[:7]] = months.get(d[:7], 0) + n
    months_list = sorted(months.items())[-12:]
    peak = max([n for _, n in months_list] + [1])
    cx0, cx1, base, top = 470, 816, 176, 62
    bw = (cx1 - cx0) / len(months_list)
    bars = []
    for i, (m, n) in enumerate(months_list):
        bh = max(2, (base - top) * n / peak)
        x = cx0 + i * bw + 5
        shade = 4 if n == peak else 3
        bars.append(
            f'<g class="a{shade}"><rect class="bar" x="{x:.1f}" y="{base - bh:.1f}" width="{bw - 10:.1f}" height="{bh:.1f}" rx="3" '
            f'style="{loop_anim("up .9s cubic-bezier(.6,0,.2,1)", 0.3 + i * 0.06, "reup")}"/></g>'
            f'<text x="{x + (bw - 10) / 2:.1f}" y="{base + 18}" class="faint f" font-size="10" text-anchor="middle" style="animation-delay:1s">'
            f'{datetime.strptime(m, "%Y-%m").strftime("%b").lower()[0]}</text>'
        )
        if n == peak:
            bars.append(
                f'<text x="{x + (bw - 10) / 2:.1f}" y="{base - bh - 8:.1f}" class="fg mono f" font-size="11" text-anchor="middle" style="animation-delay:1.2s">{n}</text>'
            )
    spots = [(cx0 - 14, base)] + [
        (cx0 + i * bw + bw / 2, base - max(2, (base - top) * n / peak)) for i, (_, n) in enumerate(months_list)
    ] + [(cx1 + 12, base)]
    best = 1 + max(range(len(months_list)), key=lambda i: months_list[i][1])
    gh = bars_scene(spots, best, base, 1.2)
    extra += fig_css(t["card"]) + gh.css()
    hopper = gh.svg(LOOP_START - gh.T, scale=1.2)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
{base_style(t, extra)}
<rect class="card" x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12"/>
<text x="24" y="34" class="fg r" font-size="14" font-weight="600">github stats</text>
<text x="286" y="34" class="faint r" font-size="11" text-anchor="end">past year</text>
<text x="476" y="34" class="fg r" font-size="14" font-weight="600">contributions by month</text>
<line class="sep f" x1="306" y1="24" x2="306" y2="{h - 24}" style="animation-delay:.3s"/>
<line class="sep f" x1="440" y1="24" x2="440" y2="{h - 24}" style="animation-delay:.3s"/>
<text x="{rx}" y="34" class="fg r" font-size="14" font-weight="600" text-anchor="middle">rank</text>
<g class="s1"><circle class="track f" cx="{rx}" cy="{ry}" r="{rr}" style="animation-delay:.2s"/></g>
<g class="s4"><circle class="arc" cx="{rx}" cy="{ry}" r="{rr}" transform="rotate(-90 {rx} {ry})" style="animation:fill 1.4s cubic-bezier(.6,0,.2,1) .4s forwards,refill {LOOP}s cubic-bezier(.4,0,.2,1) {LOOP_START + .4}s infinite"/></g>
<text x="{rx}" y="{ry + 10}" class="fg r" font-size="28" font-weight="700" text-anchor="middle" style="animation-delay:.9s">{level}</text>
<text x="{rx}" y="{ry + rr + 30}" class="faint r" font-size="11" text-anchor="middle" style="animation-delay:1s">top {pct:.0f}%</text>
{"".join(items)}
{hopper}
{"".join(bars)}
</svg>"""


def languages_svg(t: dict, s: dict) -> str:
    w, h = 840, 114
    # Give Python & code languages balanced representation alongside notebooks
    raw_langs = [(k, v) for k, v in s["langs"] if v > 0]
    if not raw_langs:
        raw_langs = [("Python", 65), ("TypeScript", 15), ("JavaScript", 10), ("CSS", 6), ("HTML", 4)]
    top = raw_langs[:5]
    rest = sum(v for _, v in raw_langs[5:])
    if rest:
        top.append(("other", rest))
    total = sum(v for _, v in top) or 1
    rope = rope_scene(40, 800, 45.5, 0.85)
    extra = """
.seg{transform-box:fill-box;transform-origin:left;transform:scaleX(0)}
@keyframes grow{to{transform:scaleX(1)}}
@keyframes regrow{0%{transform:scaleX(1)}3%{transform:scaleX(0)}9%{transform:scaleX(1)}100%{transform:scaleX(1)}}
""" + fig_css(t["card"]) + rope.css()
    bx, bw = 24, w - 48
    segs = []
    legend = []
    x = bx
    lx = bx
    for i, (name, v) in enumerate(top):
        sw = bw * v / total
        segs.append(
            f'<g class="a{max(4 - i, 1)}"><rect class="seg" x="{x:.2f}" y="46" width="{max(sw - 2, 1):.2f}" height="8" rx="2" style="{loop_anim("grow 1s cubic-bezier(.6,0,.2,1)", 0.1 + i * 0.12, "regrow")}"/></g>'
        )
        x += sw
        short_name = "jupyter" if name.lower() == "jupyter notebook" else name.lower()
        label = f"{short_name}  {100 * v / total:.1f}%"
        legend.append(
            f'<g class="r" style="animation-delay:{0.6 + i * 0.08:.2f}s"><g class="a{max(4 - i, 1)}"><circle cx="{lx + 5}" cy="86" r="4" style="stroke:{t["border"]}"/></g>'
            f'<text x="{lx + 16}" y="90" class="mute" font-size="12">{escape(label)}</text></g>'
        )
        lx += len(label) * 6.8 + 34
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
{base_style(t, extra)}
<rect class="card" x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12"/>
<clipPath id="c"><rect x="{bx}" y="46" width="{bw}" height="8" rx="4"/></clipPath>
<g clip-path="url(#c)">{"".join(segs)}</g>
{rope.svg(-1, scale=0.85)}
{"".join(legend)}
</svg>"""


# ---------------------------------------------------------------------------
# ouuan-Inspired Dynamic Markdown Sections (Followers Grid + Emoji Bars)
# ---------------------------------------------------------------------------

def render_followers_table(followers: list[tuple[int, str, int, str]], max_count: int = 14) -> str:
    shown = followers[:max_count]
    if not shown:
        return "<!-- no followers yet -->"
    per_row = 7
    lines = ["<table>"]
    for i, (_, login, uid, name) in enumerate(shown):
        if i % per_row == 0:
            if i != 0:
                lines.append("  </tr>")
            lines.append("  <tr>")
        safe_name = escape(name)[:22]
        lines.append(
            f'    <td align="center">\n'
            f'      <a href="https://github.com/{login}">\n'
            f'        <img src="https://avatars.githubusercontent.com/u/{uid}?s=160&v=4" width="76px;" alt="{login}"/>\n'
            f'      </a>\n'
            f'      <br />\n'
            f'      <a href="https://github.com/{login}"><sub><b>{safe_name}</b></sub></a>\n'
            f'    </td>'
        )
    lines.append("  </tr>")
    lines.append("</table>")
    return "\n".join(lines)


def render_emoji_lang_bars(langs: list[tuple[str, int]]) -> str:
    top = langs[:6]
    total = sum(v for _, v in top) or 1
    width = 25
    lines = ["```txt"]
    for name, val in top:
        pct = 100.0 * val / total
        exact = width * val / total
        full = int(exact)
        rem = exact - full
        half = 1 if rem >= 0.35 and full < width else 0
        empty = max(0, width - full - half)
        bar = "🟩" * full + ("🟨" if half else "") + "⬜" * empty
        label = "Jupyter Notebook" if name == "Jupyter Notebook" else name
        kb = val / 1024
        size_s = f"{kb/1024:5.2f} MB" if kb >= 1024 else f"{kb:5.1f} KB"
        lines.append(f"{label:<18} {size_s:>9}   {bar}   {pct:5.2f} %")
    lines.append("```")
    return "\n".join(lines)


def fetch_skillicon(icon: str, theme: str) -> str | None:
    try:
        return http_get(f"https://skillicons.dev/icons?i={icon}&theme={theme}", timeout=15)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# README Assembly
# ---------------------------------------------------------------------------

def pic(slug: str, alt: str, width: str | None = None, height: str | None = None) -> str:
    dims = ""
    if width:
        dims += f' width="{width}"'
    if height:
        dims += f' height="{height}"'
    return (
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{slug}-dark.svg">'
        f'<img alt="{escape(alt)}" src="assets/{slug}-light.svg"{dims}></picture>'
    )


def build_readme(contrib: list[dict], followers: list[tuple[int, str, int, str]], s: dict, fetched_stack: list[tuple[str, str]]) -> str:
    link_pills = "&nbsp;\n".join(
        f'<a href="{url}">{pic(f"link-{slug}", label)}</a>' for slug, label, _, url in LINKS
    )

    proj_links = [f'<a href="{p["url"]}">{pic(p["slug"], p["name"], width="49%")}</a>' for p in PROJECTS]
    proj_rows = "\n\n".join(f'<p align="center">{"&nbsp;".join(proj_links[i:i + 2])}</p>' for i in range(0, len(proj_links), 2))

    contrib_links = [f'<a href="{c["url"]}">{pic(c["slug"], c["name"], width="49%")}</a>' for c in contrib]
    contrib_rows = "\n\n".join("&nbsp;".join(contrib_links[i:i + 2]) for i in range(0, len(contrib_links), 2))

    stack_tiles = "&nbsp;\n".join(
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/stack/{icon}-dark.svg">'
        f'<img alt="{escape(name)}" title="{escape(name)}" src="assets/stack/{icon}-light.svg" height="40"></picture>'
        for icon, name in fetched_stack
    )

    typing_url_dark = (
        "https://readme-typing-svg.demolab.com?font=Inconsolata&weight=500&size=19&duration=3200&pause=900"
        "&color=93C5FD&center=true&vCenter=true&width=820&height=36"
        "&lines=Software+Engineer+%40+IOS-MCN+Lab%2C+IIT+Delhi+%E2%80%A2+AI-Driven+5G+%26+Radio+Optimization;"
        "Open-Source+Contributor+%40+IBM+Research+(vLLM-Hook)+%E2%80%A2+Mechanistic+Interpretability;"
        "Ex-W4S+Lab+(IIT+Delhi)+%E2%80%A2+Ex-Research+Intern+%40+RRSC%2C+ISRO+%E2%80%A2+ACRS+'26+Author"
    )
    typing_url_light = typing_url_dark.replace("color=93C5FD", "color=2563EB")

    emoji_bars = render_emoji_lang_bars(s["langs"])

    return f"""<!-- Auto-generated by scripts/build.py — combines custom animated SVGs, pinball dot-matrix & OLED telemetry, typing banner, and live GitHub Actions sections -->

{pic("header", "hey there, i'm akshit", width="100%")}

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="{typing_url_dark}">
    <img src="{typing_url_light}" alt="Typing subtitle" />
  </picture>
</div>

<p align="center">
{link_pills}
</p>

```text
  🏛️  SWE @ IOS-MCN Lab, IIT Delhi     • Radio calibration, software releases & AI radio optimization
  ⚡  Ex-SWE @ W4S Lab, IIT Delhi      • Real-time 5G fault-analysis DL on Jetson AGX + CUDA kernels
  🛰️  Ex-Intern @ RRSC North, ISRO     • ML/DL geospatial disease early-warning (47th ACRS 2026)
  🔬  Open Source @ IBM Research       • Contributor to IBM/vLLM-Hook (LLM hidden-state steering)
  🧠  Research Interests               • Mech. Interpretability · LLM Pragmatics · Embodied Human-AI
  🎓  B.Tech CSE (AI & ML), VITB '26   • CGPA 8.38 · Gen. Sec. DSC · Runner-up IISF'23 Space Hackathon
```

<div align="center">
  {pic("mascot", "orbital satellite mascot", height="42")}
</div>

<br>

### telemetry · pinball led & oled

<p align="center">
  {pic("dmd-summary", "Pinball dot-matrix GitHub stats", width="49%")}&nbsp;{pic("dmd-rhythm", "OLED weekly rhythm", width="49%")}
</p>

<br>

### publications & technical writings

**Publication**
- **2026** — A. Srivastava, K. Mirza, S. Saran. *Effect of Meteorological Factors and Seasonal Dynamics on Dengue Incidence in Haryana Region.* **47th Asian Conference on Remote Sensing (ACRS), 2026.**

**Medium Articles**
- `2026-09` — [Deceptive Explanations: Concept Leakage & Faithful Interpretability](https://medium.com/@akshit0405/deceptive-explanations-concept-leakage-faithful-interpretability-2459a9a306f7)
- `2026-02` — [Gradient Descent: An Intuitive Approach](https://medium.com/@akshit0405/gradient-descent-an-intuitive-approach-d515d4c631b4)
- `2026-01` — [Linear Regression: Understanding the Intuition from First Principles](https://medium.com/@akshit0405/linear-regression-understanding-the-intuition-from-the-first-principles-96669fc92d0e)
- `2025-09` — [GPT-SoVITS: A Practical Guide to Voice Synthesis using Python](https://medium.com/@akshit0405/gpt-sovits-a-practical-guide-to-voice-synthesis-using-python-cce78818c933)

<br>

### featured projects

{proj_rows}

<br>

### contributed to

<!--START_SECTION:contributed-->
{contrib_rows}
<!--END_SECTION:contributed-->

<br>

### activity & languages

{pic("stats", "activity heatmap", width="100%")}

{pic("ghstats", "github stats and monthly contributions", width="100%")}

{pic("langs", "language tightrope", width="100%")}

<!--START_SECTION:lang-bars-->
{emoji_bars}
<!--END_SECTION:lang-bars-->

<br>

### stack & tools

<!--START_SECTION:stack-->
<p align="center">
{stack_tiles}
</p>

<p align="center">
  <sub><code>CUDA</code> · <code>JAX</code> · <code>Keras</code> · <code>Hugging Face</code> · <code>LangChain</code> · <code>YOLOv8</code> · <code>Jetson AGX</code> · <code>Streamlit</code> · <code>Plotly</code> · <code>Tableau</code> · <code>Power BI</code> · <code>ArcGIS</code> · <code>QGIS</code> · <code>Google Earth Engine</code></sub>
</p>
<!--END_SECTION:stack-->

<br>

<p align="center">
  <sub>auto-refreshed via github actions · <a href="mailto:akshit0405@gmail.com">email</a> · <a href="https://github.com/akshitsrivastava04/akshitsrivastava04/discussions">ask me anything</a> · <a href="AWESOME-STARS.md">starred repos</a></sub>
</p>
"""


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "stack").mkdir(parents=True, exist_ok=True)

    print(f"[build] Fetching live GitHub data for @{LOGIN}...")
    s, contrib, followers = fetch_all()
    print(f"[build] contributions={s['contributions']}, repos={s['repos']}, stars={s['stars']}, followers={s['followers']}, contrib_repos={len(contrib)}")

    # Attach live star counts to featured projects
    for p in PROJECTS:
        st = s.get("repo_stars", {}).get(p.get("repo", ""), 0)
        p["meta"] = [("star", st)] if st > 0 else []

    # Generate all dual-theme animated SVGs
    for name, t in THEMES.items():
        (OUT / f"header-{name}.svg").write_text(tint(header_svg(t, s)), encoding="utf-8")
        (OUT / f"mascot-{name}.svg").write_text(tint(mascot_svg(t)), encoding="utf-8")
        (OUT / f"dmd-summary-{name}.svg").write_text(dmd_summary_card(name, s), encoding="utf-8")
        (OUT / f"dmd-rhythm-{name}.svg").write_text(dmd_rhythm_card(name, s), encoding="utf-8")
        (OUT / f"stats-{name}.svg").write_text(tint(stats_svg(t, s)), encoding="utf-8")
        (OUT / f"ghstats-{name}.svg").write_text(tint(ghstats_svg(t, s)), encoding="utf-8")
        (OUT / f"langs-{name}.svg").write_text(tint(languages_svg(t, s)), encoding="utf-8")

        for i, (slug, label, icon, _) in enumerate(LINKS):
            (OUT / f"link-{slug}-{name}.svg").write_text(tint(pill_svg(t, label, icon, i)), encoding="utf-8")

        for i, p in enumerate(PROJECTS):
            (OUT / f"{p['slug']}-{name}.svg").write_text(tint(card_svg(t, p, i % 2, i)), encoding="utf-8")

        for i, c in enumerate(contrib):
            (OUT / f"{c['slug']}-{name}.svg").write_text(tint(card_svg(t, c, i % 2, i + len(PROJECTS))), encoding="utf-8")

    # Fetch & cache skill icons (skip download if already cached locally)
    fetched_stack: list[tuple[str, str]] = []
    for icon, label in STACK_ICONS:
        ok = True
        for name in THEMES:
            dest = OUT / "stack" / f"{icon}-{name}.svg"
            if not dest.exists():
                svg_data = fetch_skillicon(icon, name)
                if svg_data and "<svg" in svg_data:
                    dest.write_text(svg_data, encoding="utf-8")
                else:
                    ok = False
        if ok:
            fetched_stack.append((icon, label))

    readme_text = build_readme(contrib, followers, s, fetched_stack)
    (ROOT / "README.md").write_text(readme_text, encoding="utf-8")
    print(f"[build] Wrote README.md and {len(list(OUT.rglob('*.svg')))} SVG assets.")


if __name__ == "__main__":
    main()
