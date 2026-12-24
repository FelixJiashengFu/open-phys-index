#!/usr/bin/env python3
"""Add curated seeds that are missing from the published catalog, without a full re-crawl.

New entries in data/seeds.json normally reach the site on the next weekly sync, when
sync_refresh.py hydrates every seed through GraphQL. This script does the same for just the seeds
that the catalog lacks, so a seed added by hand shows up at once. It is optional: a new seed that carries
an "added" date passes verify_methodology.py check 20 and waits for the next sync (see seed_status.py).

For each missing seed it reads the repository from the GitHub REST search API, then scores,
classifies and ranks it exactly as sync_refresh.py does (signals "seed" + "topic", marked newly
discovered). The rows go into public/data/repos.json and every aggregate is recomputed with
catalog_edit.finalize_catalog. Seeds that are archived, forks, renamed away or not found are
reported and skipped.

Usage:
  python3 scripts/add_seed_rows.py [--dry-run] [--items FILE]

--items reads REST repository objects (a JSON list, or one object per line) instead of calling
`gh api`, for runs without the GitHub CLI.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
sys.path.insert(0, str(Path(__file__).resolve().parent))

import merge_all_platforms as map_mod  # noqa: E402
from catalog_edit import PUBLIC_DATA, STATE, finalize_catalog, load  # noqa: E402
from crawl_github_phys import normalize_rest_repo  # noqa: E402
from normalizers import normalize_homepage  # noqa: E402
from taxonomy import (  # noqa: E402
    DOMAIN_INDEX,
    PLATFORM_INDEX,
    SOURCE_BIT,
    SUBCATEGORY_INDEX,
    classify_repo,
    compute_quality_and_flags,
    days_since,
    score_physics_relevance,
)


def fetch_items(slugs: list[str]) -> dict[str, dict[str, Any]]:
    """Look each slug up with the search API (repo:owner/name), which needs no per-repo access."""
    found: dict[str, dict[str, Any]] = {}
    for i, slug in enumerate(slugs):
        if i:
            time.sleep(2.1)  # search API: 30 requests per minute
        proc = subprocess.run(
            ["gh", "api", "-X", "GET", "search/repositories", "-f", f"q=repo:{slug}", "--jq", ".items[]|tojson"],
            capture_output=True,
            text=True,
        )
        for line in proc.stdout.splitlines():
            if line.startswith("{"):
                item = json.loads(line)
                if item.get("full_name"):
                    found[item["full_name"].lower()] = item
    return found


def read_items(path: Path) -> dict[str, dict[str, Any]]:
    text = path.read_text(encoding="utf-8").strip()
    items = json.loads(text) if text.startswith("[") else [json.loads(l) for l in text.splitlines() if l.strip()]
    return {i["full_name"].lower(): i for i in items if isinstance(i, dict) and i.get("full_name")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="Show the rows that would be added and write nothing")
    ap.add_argument("--items", type=Path, help="REST repository objects to use instead of calling gh api")
    args = ap.parse_args()

    repos = load(PUBLIC_DATA / "repos.json")
    meta = load(PUBLIC_DATA / "meta.json")
    F = {name: i for i, name in enumerate(repos["fields"])}
    langs = [l["name"] for l in meta["languages"]]
    lics = ["" if i == 0 else l["name"] for i, l in enumerate(meta["licenses"])]
    # Score against the catalog's own clock, so pushedDays and the "new" window match the other rows
    now = datetime.fromisoformat(meta["generated_at"].replace("Z", "+00:00"))
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    present = {r[F["fullName"]].lower() for r in repos["rows"]}
    seeds = load(DATA / "seeds.json")
    seeds_map = {s["repo"].lower(): s for s in seeds if s.get("repo")}
    missing = [s["repo"] for s in seeds if s.get("repo") and s["repo"].lower() not in present]
    if not missing:
        print("[AddSeeds] Every seed is already in the catalog.")
        return 0
    print(f"[AddSeeds] {len(missing)} seed(s) missing from the catalog: {', '.join(missing)}")

    items = read_items(args.items) if args.items else fetch_items(missing)
    phys_orgs = {o.lower() for o in (load(DATA / "sources_config.json").get("phys_orgs") or [])}
    history = load(STATE / "repo_history.json")

    new_rows: list[list[Any]] = []
    history_updates: dict[str, dict[str, Any]] = {}
    skipped: list[tuple[str, str]] = []
    for slug in missing:
        key = slug.lower()
        repo = normalize_rest_repo(items.get(key) or {})
        if repo is None:
            skipped.append((slug, "not found on GitHub"))
            continue
        if repo["is_archived"] or repo["is_fork"]:
            skipped.append((slug, "archived" if repo["is_archived"] else "fork"))
            continue
        sigs = {"seed", "topic"}
        seed_entry = seeds_map[key]
        accepted, rel_score, reason = score_physics_relevance(repo, sigs, seed_entry=seed_entry, phys_orgs=phys_orgs)
        if not accepted:
            skipped.append((slug, f"rejected: {reason}"))
            continue
        primary_dom, doms, subs, is_awesome = classify_repo(repo, sigs, seed_entry=seed_entry)
        p_days = days_since(repo.get("pushed_at"), now)
        c_days = days_since(repo.get("created_at"), now)
        if key not in history:
            repo["newly_discovered"] = True
        quality, flags = compute_quality_and_flags(
            repo,
            relevance_score=rel_score,
            pushed_days_ago=p_days,
            created_days_ago=c_days,
            signals=sigs,
            is_awesome=is_awesome,
        )
        flags &= ~32  # GitHub
        dom_mask = 0
        for d_id in doms:
            if d_id in DOMAIN_INDEX:
                dom_mask |= 1 << DOMAIN_INDEX[d_id]
        if dom_mask == 0:
            dom_mask = 1 << DOMAIN_INDEX[primary_dom]
        src_mask = 0
        for s_name in sigs:
            src_mask |= SOURCE_BIT.get(s_name, 0)

        lang = map_mod.normalize_language(repo.get("language")) or "Other"
        lang = next((l for l in langs if l.lower() == lang.lower()), lang)
        if lang not in langs:
            langs.append(lang)
        lic = map_mod.normalize_license(repo.get("license")) or ""
        if lic not in lics:
            lics.append(lic)

        row: list[Any] = [None] * len(repos["fields"])
        row[F["fullName"]] = repo["full_name"]
        row[F["desc"]] = (repo.get("description") or "")[:240]
        row[F["stars"]] = int(repo["stars"])
        row[F["forks"]] = int(repo["forks"])
        row[F["langIdx"]] = langs.index(lang)
        row[F["licIdx"]] = lics.index(lic)
        row[F["pushedDays"]] = p_days
        row[F["createdDate"]] = (repo.get("created_at") or "")[:10]
        row[F["flags"]] = int(flags)
        row[F["primaryDomIdx"]] = DOMAIN_INDEX[primary_dom]
        row[F["domMask"]] = dom_mask
        row[F["subIdxs"]] = [SUBCATEGORY_INDEX[s] for s in subs if s in SUBCATEGORY_INDEX]
        row[F["srcMask"]] = src_mask
        row[F["topics"]] = list(repo.get("topics") or [])[:10]
        row[F["homepage"]] = normalize_homepage(repo.get("homepage") or "")
        row[F["releaseTag"]] = ""
        row[F["starsDelta"]] = 0
        row[F["quality"]] = round(float(quality), 1)
        row[F["platformIdx"]] = PLATFORM_INDEX["github"]
        row[F["url"]] = ""
        row[F["installCmd"]] = ""
        new_rows.append(row)
        history_updates[key] = {"s": int(repo["stars"]), "f": history.get(key, {}).get("f", today_str)}

    for slug, why in skipped:
        print(f"  skip  {slug}: {why}")
    for r in sorted(new_rows, key=lambda r: -r[F["quality"]]):
        print(f"  add   {r[F['fullName']]:<44} stars={r[F['stars']]:>5} quality={r[F['quality']]:>5} flags={r[F['flags']]}")
    if args.dry_run or not new_rows:
        return 0

    rows = repos["rows"] + new_rows
    rows.sort(key=lambda r: (-float(r[F["quality"]]), -int(r[F["stars"]]), r[F["fullName"]].lower()))
    gh_count, non_github = finalize_catalog(repos, meta, rows, langs, lics, history_updates=history_updates)
    print(f"[AddSeeds] Added {len(new_rows)} rows; catalog now has {len(rows)} ({gh_count} GitHub, {non_github} elsewhere).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
