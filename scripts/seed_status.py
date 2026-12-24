"""Where each curated GitHub seed stands: in the catalog, renamed upstream, waiting for a sync, or missing.

A seed reaches the catalog when a sync hydrates it from the GitHub API. Two ordinary events used to break the
"every seed is in the catalog" gate, and with it CI or the whole weekly sync:

  * a contributor adds a seed. It has no row until the next sync, so it carries an "added" date and counts as
    pending while the catalog is no newer than that date;
  * a project is renamed or moves to another owner. The crawler learns the new slug while hydrating, and
    record_seed_aliases() keeps it in data/state/seed_aliases.json so the seed's domains and Chinese summary
    follow the project.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable, NamedTuple

from http_utils import write_json_atomic

ROOT = Path(__file__).resolve().parent.parent
ALIASES_PATH = ROOT / "data" / "state" / "seed_aliases.json"
DESC_ZH_PATH = ROOT / "public" / "data" / "desc_zh.json"

# A deleted upstream repo must not block the weekly sync, a broken hydration pass must
MIN_SETTLED_RECALL = 0.98


class SeedRecall(NamedTuple):
    found: list[str]
    pending: list[str]
    missing: list[str]

    @property
    def ok(self) -> bool:
        settled = len(self.found) + len(self.missing)
        return settled == 0 or len(self.found) / settled >= MIN_SETTLED_RECALL


def load_seed_aliases(path: Path = ALIASES_PATH) -> dict[str, str]:
    """Lower-cased seed slug -> lower-cased current slug, for seeds whose project moved."""
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {str(k).lower(): str(v).lower() for k, v in data.items()} if isinstance(data, dict) else {}


def with_aliases(seeds_map: dict[str, dict[str, Any]], aliases: dict[str, str]) -> dict[str, dict[str, Any]]:
    """seeds_map plus an entry under each moved seed's current slug (a seed listed there itself wins)."""
    out = dict(seeds_map)
    for old, new in aliases.items():
        if old in seeds_map:
            out.setdefault(new, seeds_map[old])
    return out


def record_seed_aliases(
    seeds_map: dict[str, dict[str, Any]],
    crawl_aliases: dict[str, str],
    aliases_path: Path = ALIASES_PATH,
    desc_zh_path: Path = DESC_ZH_PATH,
) -> dict[str, str]:
    """Store the renames that concern seeds, and give the new slug the seed's Chinese summary."""
    aliases = {k: v for k, v in load_seed_aliases(aliases_path).items() if k in seeds_map}
    aliases.update({k.lower(): v.lower() for k, v in crawl_aliases.items() if k.lower() in seeds_map})
    aliases = dict(sorted(aliases.items()))
    if aliases != load_seed_aliases(aliases_path):
        write_json_atomic(aliases_path, aliases, indent=2)
    if aliases and desc_zh_path.exists():
        desc_zh = json.loads(desc_zh_path.read_text(encoding="utf-8"))
        moved = {new: desc_zh[old] for old, new in aliases.items() if old in desc_zh and new not in desc_zh}
        if moved:
            desc_zh.update(moved)
            write_json_atomic(desc_zh_path, {k: desc_zh[k] for k in sorted(desc_zh)}, indent=2)
    return aliases


def seed_recall(
    seeds: Iterable[dict[str, Any]], catalog_names: set[str], generated_at: str, aliases: dict[str, str] | None = None
) -> SeedRecall:
    """Split seeds by state. catalog_names holds lower-cased full names, generated_at is the catalog's sync time."""
    aliases = aliases or {}
    found: list[str] = []
    pending: list[str] = []
    missing: list[str] = []
    for seed in seeds:
        slug = str(seed["repo"])
        key = slug.lower()
        if key in catalog_names or aliases.get(key) in catalog_names:
            found.append(slug)
        elif str(seed.get("added") or "") >= generated_at[:10]:
            pending.append(slug)
        else:
            missing.append(slug)
    return SeedRecall(found, pending, missing)
