#!/usr/bin/env python3
"""Check data/guides.json and render it as docs/GUIDES.md and docs/GUIDES.zh-CN.md.

The web atlas shows the same routes in its Guides tab (src/components/GuidesView.tsx). Every tool must be a
catalog entry or a curated seed, so a typo or a renamed project fails here instead of showing a dead link.

Usage: python3 scripts/render_guides.py [--check]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from seed_status import load_seed_aliases  # noqa: E402
from taxonomy import DOMAINS  # noqa: E402

GUIDES_PATH = ROOT / "data" / "guides.json"
SITE = "https://felixjiashengfu.github.io/open-phys-index/"
TEXT_FIELDS = ("title_en", "title_zh", "goal_en", "goal_zh")
MIN_STEPS, MAX_STEPS = 4, 8

DOCS = {
    "en": {
        "path": ROOT / "docs" / "GUIDES.md",
        "title": "Task routes",
        "other": "[简体中文](GUIDES.zh-CN.md)",
        "intro": "{n} routes through the catalog, grouped by field. Each lists a few tools in the order you use them. "
        "The [web atlas]({site}?tab=guides) shows the same routes with stars, licences and install commands.",
        "note": "Generated from [`data/guides.json`](../data/guides.json) by `scripts/render_guides.py`. Edit the JSON, not this file.",
        "cols": "| Step | What you do | Tool |",
    },
    "zh": {
        "path": ROOT / "docs" / "GUIDES.zh-CN.md",
        "title": "任务路线",
        "other": "[English](GUIDES.md)",
        "intro": "{n} 条路线，按学科分组。每条按使用顺序列出几个工具。"
        "[网页版]({site}?tab=guides)中的同一批路线还附有星标、许可证与安装命令。",
        "note": "本页由 `scripts/render_guides.py` 根据 [`data/guides.json`](../data/guides.json) 生成，请修改 JSON 而不是本文件。",
        "cols": "| 步骤 | 做什么 | 工具 |",
    },
}


def tool_urls() -> dict[str, tuple[str, str]]:
    """Lower-cased tool name -> (display name, link) for catalog entries and curated seeds."""
    raw = json.loads((ROOT / "public" / "data" / "repos.json").read_text(encoding="utf-8"))
    f = {name: i for i, name in enumerate(raw["fields"])}
    urls = {
        r[f["fullName"]].lower(): (r[f["fullName"]], r[f["url"]] or f"https://github.com/{r[f['fullName']]}")
        for r in raw["rows"]
    }
    for seed in json.loads((ROOT / "data" / "seeds.json").read_text(encoding="utf-8")):
        urls.setdefault(seed["repo"].lower(), (seed["repo"], f"https://github.com/{seed['repo']}"))
    for old, new in load_seed_aliases().items():
        if new in urls:
            urls.setdefault(old, urls[new])
    return urls


def problems(guides: list[dict[str, Any]], known: dict[str, tuple[str, str]]) -> list[str]:
    """Everything wrong with the guides, one line each."""
    out: list[str] = []
    domain_ids = {d["id"] for d in DOMAINS}
    seen: set[str] = set()
    for g in guides:
        gid = str(g.get("id") or "?")
        if gid in seen:
            out.append(f"{gid}: duplicate id")
        seen.add(gid)
        if g.get("domain") not in domain_ids:
            out.append(f"{gid}: unknown domain {g.get('domain')!r}")
        out += [f"{gid}: empty {k}" for k in TEXT_FIELDS if not str(g.get(k) or "").strip()]
        steps = g.get("steps") or []
        if not MIN_STEPS <= len(steps) <= MAX_STEPS:
            out.append(f"{gid}: {len(steps)} steps, expected {MIN_STEPS} to {MAX_STEPS}")
        tools = [str(s.get("tool") or "") for s in steps]
        if len({t.lower() for t in tools}) != len(tools):
            out.append(f"{gid}: a tool appears twice")
        for s, tool in zip(steps, tools):
            entry = known.get(tool.lower())
            if entry is None:
                out.append(f"{gid}: {tool!r} is neither in the catalog nor a seed")
            elif entry[0].lower() == tool.lower() and entry[0] != tool:
                out.append(f"{gid}: write {tool!r} as {entry[0]!r}")
            out += [f"{gid}: {tool} has an empty {k}" for k in ("use_en", "use_zh") if not str(s.get(k) or "").strip()]
    missing = domain_ids - {g.get("domain") for g in guides}
    out += [f"no guide covers {d}" for d in sorted(missing)]
    return out


def render(guides: list[dict[str, Any]], known: dict[str, tuple[str, str]], lang: str) -> str:
    doc = DOCS[lang]
    lines = [f"# {doc['title']}", "", doc["other"], "", doc["intro"].format(n=len(guides), site=SITE), "", doc["note"], ""]
    for d in DOMAINS:
        group = [g for g in guides if g["domain"] == d["id"]]
        if not group:
            continue
        lines += [f"## {d['name_' + lang]}", ""]
        for g in group:
            lines += [
                f"### [{g['title_' + lang]}]({SITE}?tab=guides&guide={g['id']})",
                "",
                g["goal_" + lang],
                "",
                doc["cols"],
                "|---:|---|---|",
            ]
            for i, s in enumerate(g["steps"], 1):
                name, url = known[s["tool"].lower()]
                lines.append(f"| {i} | {s['use_' + lang]} | [{name}]({url}) |")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="Fail when a page is stale instead of writing it")
    args = ap.parse_args()

    guides = json.loads(GUIDES_PATH.read_text(encoding="utf-8"))
    known = tool_urls()
    bad = problems(guides, known)
    if bad:
        print("render_guides: data/guides.json has problems:\n  " + "\n  ".join(bad))
        return 1
    stale = []
    for lang, doc in DOCS.items():
        text = render(guides, known, lang)
        path: Path = doc["path"]
        if path.exists() and path.read_text(encoding="utf-8") == text:
            continue
        stale.append(str(path.relative_to(ROOT)))
        if not args.check:
            path.write_text(text, encoding="utf-8")
    if args.check and stale:
        print(f"render_guides: stale pages: {', '.join(stale)}. Run `python scripts/render_guides.py`.")
        return 1
    steps = sum(len(g["steps"]) for g in guides)
    print(f"render_guides: {len(guides)} guides, {steps} steps, {'all pages current' if args.check or not stale else 'wrote ' + ', '.join(stale)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
