#!/usr/bin/env python3
"""Remove off-topic records from the published catalog in place, without a re-crawl.

merge_all_platforms.py now drops commercial-software lures, smart-contract repos, editor themes and
organization upkeep repos on every run (see taxonomy.off_topic_reason and housekeeping_reason). This script applies the same rule to the catalog that is
already published, so a fix to the guard reaches the site without waiting for the next sync and
without a merge run whose crawl caches are not present.

It rewrites public/data/{repos,meta,weekly_changelog,desc_zh}.json and
data/state/{repo_history,quality_report}.json, recomputing every aggregate exactly as the merge does.
generated_at, run_mode and next_scheduled_sync are kept, because no sync ran.

Usage: python3 scripts/prune_off_topic.py [--dry-run]
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DATA = ROOT / "public" / "data"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from catalog_edit import finalize_catalog, load  # noqa: E402
from merge_all_platforms import decode_row_topics  # noqa: E402
from taxonomy import housekeeping_reason, off_topic_reason  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="List what would be removed and write nothing")
    args = ap.parse_args()

    repos = load(PUBLIC_DATA / "repos.json")
    meta = load(PUBLIC_DATA / "meta.json")
    F = {name: i for i, name in enumerate(repos["fields"])}
    langs = [l["name"] for l in meta["languages"]]
    lics = ["" if i == 0 else l["name"] for i, l in enumerate(meta["licenses"])]
    now = datetime.fromisoformat(meta["generated_at"].replace("Z", "+00:00"))
    seeds = {str(s.get("repo") or "").lower() for s in load(ROOT / "data" / "seeds.json")}

    phys_orgs = {str(o).lower() for o in load(ROOT / "data" / "sources_config.json").get("phys_orgs") or []}

    topics_vocab = repos.get("topicsVocab") if isinstance(repos.get("topicsVocab"), list) else None
    kept: list[list[Any]] = []
    dropped: list[tuple[str, int, str]] = []
    for row in repos["rows"]:
        name = row[F["fullName"]]
        reason = None
        if row[F["platformIdx"]] == 0 and name.lower() not in seeds:
            repo = {
                "full_name": name,
                "description": row[F["desc"]],
                "topics": decode_row_topics(row[F["topics"]], topics_vocab),
                "language": langs[row[F["langIdx"]]],
                "stars": row[F["stars"]],
                "forks": row[F["forks"]],
                "created_at": row[F["createdDate"]],
            }
            reason = off_topic_reason(repo, now)
            if not reason and (upkeep := housekeeping_reason(repo, phys_orgs)):
                reason = f"housekeeping:{upkeep}"
        if reason:
            dropped.append((name, int(row[F["stars"]]), reason))
        else:
            kept.append(row)

    by_reason: dict[str, int] = {}
    for _, _, r in dropped:
        by_reason[r] = by_reason.get(r, 0) + 1
    print(f"[Prune] {len(dropped)} of {len(repos['rows'])} records are off-topic: {dict(sorted(by_reason.items()))}")
    for name, stars, reason in sorted(dropped, key=lambda d: (d[2], -d[1], d[0].lower())):
        print(f"  {reason:<22} {stars:>6}  {name}")
    if args.dry_run or not dropped:
        return

    gh_count, non_github = finalize_catalog(repos, meta, kept, langs, lics, dropped=dropped)
    print(f"[Prune] Catalog now has {len(kept)} records ({gh_count} GitHub, {non_github} elsewhere).")


if __name__ == "__main__":
    main()
