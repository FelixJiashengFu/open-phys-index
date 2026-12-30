"""Shared helpers for editing the published catalog in place, without a re-crawl.

scripts/prune_off_topic.py (removes rows) and scripts/add_seed_rows.py (adds rows) both rewrite
public/data/{repos,meta,weekly_changelog,desc_zh}.json and data/state/{repo_history,quality_report}.json.
finalize_catalog() recomputes every aggregate exactly as merge_all_platforms.py builds it, so the
edited catalog passes verify_catalog.py and verify_methodology.py like a merged one.
generated_at, run_mode and next_scheduled_sync are kept, because no sync ran.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from http_utils import write_json_atomic
from merge_all_platforms import (
    build_top_rows_shard,
    compute_insights_analytics,
    decode_row_topics,
    encode_topics_for_repos_json,
)
from taxonomy import DOMAINS, PLATFORMS, SOURCES, SUBCATEGORY_INDEX

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DATA = ROOT / "public" / "data"
STATE = ROOT / "data" / "state"


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def finalize_catalog(
    repos: dict[str, Any],
    meta: dict[str, Any],
    kept: list[list[Any]],
    langs: list[str],
    lics: list[str],
    *,
    dropped: list[tuple[str, int, str]] | None = None,
    history_updates: dict[str, dict[str, Any]] | None = None,
    desc_zh_updates: dict[str, str] | None = None,
) -> tuple[int, int]:
    """Recompute aggregates for ``kept`` and write every catalog file.

    ``langs``/``lics`` map each row's current langIdx/licIdx to a name (lics[0] == "").
    ``dropped`` lists (full_name, stars, reason) for rows that were removed.
    Returns (github_count, non_github_count).
    """
    dropped = dropped or []
    F = {name: i for i, name in enumerate(repos["fields"])}
    gone = {name.lower() for name, _, _ in dropped}
    by_reason: dict[str, int] = {}
    for _, _, r in dropped:
        by_reason[r] = by_reason.get(r, 0) + 1

    lang_counts: dict[str, int] = {}
    lic_counts: dict[str, int] = {}
    dom_counts = [0] * len(DOMAINS)
    sub_counts = [0] * len(SUBCATEGORY_INDEX)
    plat_counts = [0] * len(PLATFORMS)
    channel_stats = {s: 0 for s in SOURCES}
    for row in kept:
        lang = langs[row[F["langIdx"]]]
        lang_counts[lang] = lang_counts.get(lang, 0) + 1
        lic = lics[row[F["licIdx"]]]
        lic_counts[lic] = lic_counts.get(lic, 0) + 1
        for di in range(len(DOMAINS)):
            if row[F["domMask"]] & (1 << di):
                dom_counts[di] += 1
        for si in row[F["subIdxs"]]:
            if 0 <= si < len(sub_counts):
                sub_counts[si] += 1
        plat_counts[row[F["platformIdx"]]] += 1
        for bit, s_name in enumerate(SOURCES):
            if row[F["srcMask"]] & (1 << bit):
                channel_stats[s_name] += 1

    lang_list = [k for k, _ in sorted(lang_counts.items(), key=lambda kv: (-kv[1], kv[0]))]
    lic_list = [""] + [k for k, _ in sorted(lic_counts.items(), key=lambda kv: (-kv[1], kv[0])) if k]
    lang_idx = {k: i for i, k in enumerate(lang_list)}
    lic_idx = {k: i for i, k in enumerate(lic_list)}
    for row in kept:
        row[F["langIdx"]] = lang_idx[langs[row[F["langIdx"]]]]
        row[F["licIdx"]] = lic_idx[lics[row[F["licIdx"]]]]
    langs, lics = lang_list, lic_list

    weekly_new = [r for r in kept if r[F["flags"]] & 2]
    niche = [r for r in kept if r[F["flags"]] & 4]
    non_github = sum(1 for r in kept if r[F["platformIdx"]] != 0)
    rising = [r for r in kept if r[F["starsDelta"]] > 0] or [r for r in kept if r[F["pushedDays"]] <= 14]

    for d_meta, count in zip(meta["domains"], dom_counts):
        d_meta["count"] = count
        for s in d_meta["subcategories"]:
            s["count"] = sub_counts[SUBCATEGORY_INDEX[s["id"]]]
    for p_meta, count in zip(meta["platforms"], plat_counts):
        p_meta["count"] = count
    insights_records = [
        {
            "stars": int(r[F["stars"]] or 0),
            "language": langs[int(r[F["langIdx"]])] if 0 <= int(r[F["langIdx"]] or 0) < len(langs) else "Other",
            "license": lics[int(r[F["licIdx"]])] if int(r[F["licIdx"]] or 0) > 0 and int(r[F["licIdx"]] or 0) < len(lics) else "",
            "pushed_days": int(r[F["pushedDays"]]) if r[F["pushedDays"]] is not None else 9999,
            "flags": int(r[F["flags"]] or 0),
            "src_mask": int(r[F["srcMask"]] or 0),
            "homepage": str(r[F["homepage"]] or ""),
            "quality": float(r[F["quality"]] or 0.0),
            "platform_idx": int(r[F["platformIdx"]] or 0) if "platformIdx" in F else 0,
        }
        for r in kept
    ]
    meta.update(
        {
            "total_repos": len(kept),
            "non_github_count": non_github,
            "filtered_out_count": meta["filtered_out_count"] + len(dropped),
            "weekly_new_count": len(weekly_new),
            "weekly_rising_count": len(rising),
            "niche_gems_count": len(niche),
            "languages": [{"name": l, "count": lang_counts[l]} for l in lang_list],
            "licenses": [{"name": l or "Unspecified", "count": lic_counts.get(l, 0)} for l in lic_list],
            "channel_stats": channel_stats,
            "insights": compute_insights_analytics(insights_records),
        }
    )

    # Weekly digest: refill the ranked lists from the rows, drop removed names elsewhere
    changelog = load(PUBLIC_DATA / "weekly_changelog.json")
    release_dates = {
        e["full_name"].lower(): e.get("release_date", "")
        for section in ("new_repos", "rising_repos", "recent_releases", "niche_highlights")
        for e in changelog.get(section, [])
    }

    def digest(r: list[Any]) -> dict[str, Any]:
        pidx = r[F["platformIdx"]]
        name = r[F["fullName"]]
        return {
            "full_name": name,
            "desc": r[F["desc"]],
            "stars": r[F["stars"]],
            "stars_delta": r[F["starsDelta"]],
            "language": langs[r[F["langIdx"]]],
            "domain": DOMAINS[r[F["primaryDomIdx"]]]["id"],
            "platform": PLATFORMS[pidx]["id"],
            "url": f"https://github.com/{name}" if pidx == 0 else r[F["url"]],
            "release_tag": r[F["releaseTag"]],
            "release_date": release_dates.get(name.lower(), ""),
            "pushed_days": r[F["pushedDays"]],
            "created_date": r[F["createdDate"]],
            "flags": r[F["flags"]],
        }

    changelog["new_repos"] = [
        digest(r) for r in sorted(weekly_new, key=lambda x: (-x[F["stars"]], x[F["pushedDays"]]))[:100]
    ]
    changelog["niche_highlights"] = [
        digest(r) for r in sorted(niche, key=lambda x: (x[F["pushedDays"]], -x[F["quality"]]))[:60]
    ]
    for section in ("rising_repos", "recent_releases"):
        changelog[section] = [e for e in changelog.get(section, []) if e["full_name"].lower() not in gone]
    summary_update = {
        "total_repos": len(kept),
        "non_github_count": non_github,
        "new_count": len(weekly_new),
        "rising_count": len(rising),
    }
    changelog["summary"].update(summary_update)
    for entry in changelog.get("sync_history", []):
        if entry.get("date") == changelog["summary"].get("date"):
            entry.update(summary_update)

    desc_zh_all = load(PUBLIC_DATA / "desc_zh.json")
    desc_zh = {k: v for k, v in desc_zh_all.items() if k not in gone}
    for k, v in (desc_zh_updates or {}).items():
        desc_zh[k.strip().lower()] = v
    desc_zh = {k: desc_zh[k] for k in sorted(desc_zh)}
    history = load(STATE / "repo_history.json")
    history = {k: v for k, v in history.items() if k not in gone}
    for k, v in (history_updates or {}).items():
        history.setdefault(k.lower(), v)

    existing_topics_vocab = repos.get("topicsVocab") if isinstance(repos.get("topicsVocab"), list) else None
    topics_col = F["topics"]
    raw_topic_rows: list[list[Any]] = []
    for row in kept:
        decoded_row = list(row)
        decoded_row[topics_col] = decode_row_topics(row[topics_col], existing_topics_vocab)
        raw_topic_rows.append(decoded_row)
    topics_vocab, indexed_rows = encode_topics_for_repos_json(raw_topic_rows, topics_col=topics_col)

    write_json_atomic(PUBLIC_DATA / "meta.json", meta, compact=True)
    write_json_atomic(
        PUBLIC_DATA / "repos.json",
        {**repos, "topicsVocab": topics_vocab, "rows": indexed_rows},
        compact=True,
    )
    write_json_atomic(
        PUBLIC_DATA / "repos_top.json",
        build_top_rows_shard(raw_topic_rows, repos["fields"], generated_at=meta.get("generated_at", ""), translations=desc_zh),
        compact=True,
    )
    write_json_atomic(PUBLIC_DATA / "weekly_changelog.json", changelog, indent=2)
    if desc_zh != desc_zh_all or list(desc_zh) != list(desc_zh_all):
        write_json_atomic(PUBLIC_DATA / "desc_zh.json", desc_zh, indent=2)
    write_json_atomic(STATE / "repo_history.json", history, compact=True)

    report_path = STATE / "quality_report.json"
    if report_path.exists():
        report = load(report_path)
        unspec = lic_counts.get("", 0)
        other = lang_counts.get("Other", 0)
        total = max(1, len(kept))
        reasons = dict(report.get("top_reject_reasons", {}))
        for r, n in by_reason.items():
            reasons[r] = reasons.get(r, 0) + n
        samples = [
            (s["stars"], s["full_name"], s["reason"]) for s in report.get("top_dropped_github_samples", [])
        ] + [(stars, name, reason) for name, stars, reason in dropped]
        samples.sort(key=lambda s: (-s[0], s[1].lower()))
        thinnest = sorted(
            ((sid, sub_counts[i]) for sid, i in SUBCATEGORY_INDEX.items()), key=lambda kv: (kv[1], kv[0])
        )
        report.update(
            {
                "total_repos": len(kept),
                "github_count": plat_counts[0],
                "non_github_count": non_github,
                "github_purged_count": report.get("github_purged_count", 0) + len(dropped),
                "filtered_out_count": meta["filtered_out_count"],
                "top_reject_reasons": dict(sorted(reasons.items(), key=lambda kv: (-kv[1], kv[0]))[:25]),
                "top_dropped_github_samples": [
                    {"full_name": fn, "stars": st, "reason": rs} for st, fn, rs in samples[:30]
                ],
                "platforms": {p["id"]: p["count"] for p in meta["platforms"]},
                "domains": {d["id"]: d["count"] for d in meta["domains"]},
                "thinnest_subcategories": [{"id": sid, "count": cnt} for sid, cnt in thinnest[:10]],
                "repos_json_bytes": (PUBLIC_DATA / "repos.json").stat().st_size,
            }
        )
        report["hygiene"].update(
            {
                "unspecified_license_count": unspec,
                "unspecified_license_pct": round(100.0 * unspec / total, 2),
                "other_language_count": other,
                "other_language_pct": round(100.0 * other / total, 2),
                "unique_full_names": len({r[F["fullName"]].lower() for r in kept}),
            }
        )
        write_json_atomic(report_path, report, indent=2)

    return plat_counts[0], non_github
