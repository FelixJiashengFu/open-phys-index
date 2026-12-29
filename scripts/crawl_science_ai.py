"""
OpenPhysIndex — Physics Directories, Archives, AI Hub & Journals Crawler.

Writes normalized records to `.cache/ext_science_ai.json` (Python 3.12 stdlib only).

Sources (10):
  1. ASCL — Astrophysics Source Code Library (full JSON dump)   platform=ascl         source=ascl
  2. HepForge — HEP project hosting index                       platform=hepforge     source=hepforge
  3. Scikit-HEP / HSF package directory                         platform=physics-dir  source=hsf
  4. Astropy affiliated packages registry                       platform=physics-dir  source=astropy
  5. Qiskit ecosystem members (TOML registry)                   platform=physics-dir  source=qiskit
  6. Research Software Directory + Helmholtz RSD                platform=physics-dir  source=rsd
  7. swMATH / zbMATH Open, physics MSC classes 70–86            platform=swmath       source=swmath
  8. Zenodo software records (physics queries)                  platform=zenodo       source=zenodo
  9. Hugging Face Hub (physics models & datasets)               platform=huggingface  source=huggingface
 10. OpenAlex — physics software journals (CPC, SciPost Codebases, A&C)  platform=journals source=openalex
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tomllib
import urllib.parse
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ext_common import (  # noqa: E402
    CACHE_DIR,
    GENERIC_TRAP_RE,
    clean_html,
    extract_github_url,
    http_get_json,
    http_get_text,
    make_record,
    run_connectors,
)
from http_utils import validate_url  # noqa: E402

DEFAULT_OUT = CACHE_DIR / "ext_science_ai.json"

PHYS_TERMS_RE = re.compile(
    r"\b(?:physic\w*|astro\w*|cosmolog\w*|quantum|particle|hadron\w*|collider|neutrino\w*|nuclear|"
    r"plasma|tokamak|fusion|gravitational|relativit\w*|black hole|optic\w*|photon\w*|laser\w*|"
    r"electromagnet\w*|maxwell|fluid|turbulen\w*|navier|cfd|magnetohydro\w*|mhd|solid mechanics|"
    r"continuum|acoustic\w*|seismo\w*|geophys\w*|heliophys\w*|solar|magnetospher\w*|ionospher\w*|"
    r"spectroscop\w*|scattering|neutron|synchrotron|beamline|accelerator|condensed matter|"
    r"superconduct\w*|spin|lattice|monte carlo|statistical mechanics|thermodynamic\w*|"
    r"galax\w*|stellar|telescope|exoplanet\w*|pulsar|supernova|dark matter|qcd|feynman|"
    r"detector|calorimet\w*|cosmic ray\w*|qubit\w*|wave ?function|schr[oö]dinger|hamiltonian|"
    r"pde|finite element|molecular dynamics|density functional|dft|tight[- ]binding|"
    r"phonon\w*|magnon\w*|micromagnet\w*|nonlinear dynamics|chaos|soliton\w*|"
    r"weather|climate|ocean\w*|atmospher\w*|earth system)\b",
    re.I,
)


def is_physicsy(*texts: Any) -> bool:
    blob = " ".join(str(t or "") for t in texts)
    return bool(PHYS_TERMS_RE.search(blob)) and not GENERIC_TRAP_RE.search(blob)


def _ascl_date(ascl_id: str) -> str:
    """ASCL ids are YYMM.NNN (e.g. 9903.001 → 1999-03, 2312.004 → 2023-12)."""
    if len(ascl_id) < 4 or not ascl_id[:4].isdigit():
        return ""
    yy, mm = int(ascl_id[:2]), ascl_id[2:4]
    return f"{(1900 if yy >= 90 else 2000) + yy}-{mm}-01"


# ---------------------------------------------------------------------------
# 1. ASCL
# ---------------------------------------------------------------------------

def crawl_ascl(mode: str) -> list[dict[str, Any]]:
    data = http_get_json("https://ascl.net/code/json", timeout=120)
    items = list(data.values()) if isinstance(data, dict) else list(data or [])
    out = []
    for it in items:
        ascl_id = str(it.get("ascl_id") or "").strip()
        title = clean_html(it.get("title"), 160)
        if not ascl_id or not title:
            continue
        name = title.split(":", 1)[0].strip()
        sites = [s for s in (it.get("site_list") or []) if isinstance(s, str)]
        gh = extract_github_url(sites)
        homepage = next((s for s in sites if "github.com" not in s.lower()), "")
        desc = title.split(":", 1)[1].strip() if ":" in title else ""
        abstract = clean_html(it.get("abstract"), 380)
        out.append(make_record(
            rec_id=f"ascl:{ascl_id}",
            full_name=f"ascl:{name}",
            platform="ascl",
            source="ascl",
            url=f"https://ascl.net/{ascl_id}",
            github_url=gh,
            description=(f"{desc}. {abstract}" if desc else abstract),
            topics=["astrophysics", "astronomy"] + [k for k in (it.get("keywords") or []) if isinstance(k, str)][:6],
            homepage=homepage,
            created_at=_ascl_date(ascl_id),
            is_peer_reviewed=bool(it.get("described_in")),
        ))
    return out


# ---------------------------------------------------------------------------
# 2. HepForge
# ---------------------------------------------------------------------------

_HEPFORGE_RE = re.compile(
    r"<dt><a href='https?://([a-z0-9-]+)\.hepforge\.org/?'><strong>([^<]+)</strong></a></dt>\s*<dd>(.*?)(?=<dt>|</dl>)",
    re.S | re.I,
)


def crawl_hepforge(mode: str) -> list[dict[str, Any]]:
    page = http_get_text("https://www.hepforge.org/projects", accept="text/html")
    out = []
    for slug, name, desc_html in _HEPFORGE_RE.findall(page):
        desc = clean_html(desc_html, 380)
        if desc.lower().startswith("no description"):
            desc = ""
        out.append(make_record(
            rec_id=f"hepforge:{slug.lower()}",
            full_name=f"hepforge:{name.strip()}",
            platform="hepforge",
            source="hepforge",
            url=f"https://{slug}.hepforge.org/",
            description=desc or f"{name.strip()}: high-energy physics project hosted on HepForge.",
            topics=["high-energy-physics", "particle-physics"],
            homepage=f"https://{slug}.hepforge.org/",
        ))
    return out


# ---------------------------------------------------------------------------
# 3. Scikit-HEP / HSF
# ---------------------------------------------------------------------------

_SKHEP_ROW_RE = re.compile(r'href="https://github\.com/(scikit-hep/[\w.-]+)/?"[^>]*>(.*?)</a>', re.S)


def crawl_hsf(mode: str) -> list[dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    page = http_get_text("https://scikit-hep.org/packages", accept="text/html")
    for slug, label in _SKHEP_ROW_RE.findall(page):
        name = slug.split("/", 1)[1]
        if slug.lower() in out or name.lower() in {"scikit-hep.github.io", ".github"}:
            continue
        out[slug.lower()] = make_record(
            rec_id=f"hsf:{slug.lower()}",
            full_name=slug,
            platform="physics-dir",
            source="hsf",
            url=f"https://github.com/{slug}",
            github_url=f"https://github.com/{slug}",
            description=f"Scikit-HEP package {clean_html(label, 80) or name} for particle physics data analysis in Python.",
            topics=["scikit-hep", "particle-physics", "hep"],
            homepage="https://scikit-hep.org/packages",
            install_cmd=f"pip install {name}",
        )
    return list(out.values())


# ---------------------------------------------------------------------------
# 4. Astropy affiliated
# ---------------------------------------------------------------------------

def crawl_astropy(mode: str) -> list[dict[str, Any]]:
    reg = http_get_json("https://www.astropy.org/affiliated/registry.json")
    out = []
    for p in reg.get("packages") or []:
        name = str(p.get("name") or "").strip()
        if not name:
            continue
        repo = str(p.get("repo_url") or "")
        out.append(make_record(
            rec_id=f"astropy:{name.lower()}",
            full_name=f"astropy:{name}",
            platform="physics-dir",
            source="astropy",
            url=repo or str(p.get("home_url") or ""),
            github_url=extract_github_url(repo),
            description=p.get("description") or "",
            language="Python",
            topics=["astropy", "astronomy", "astrophysics"],
            homepage=p.get("home_url") or "",
            pushed_at=((p.get("review") or {}).get("last-updated") or ""),
            install_cmd=f"pip install {p['pypi_name']}" if p.get("pypi_name") else "",
            is_peer_reviewed=True,  # affiliated packages pass Astropy's review
        ))
    return out


# ---------------------------------------------------------------------------
# 5. Qiskit ecosystem
# ---------------------------------------------------------------------------

def crawl_qiskit(mode: str) -> list[dict[str, Any]]:
    listing = http_get_json("https://api.github.com/repos/Qiskit/ecosystem/contents/resources/members")
    out = []
    for f in listing or []:
        if not str(f.get("name", "")).endswith(".toml"):
            continue
        try:
            download_url = str(f.get("download_url") or "")
            validate_url(download_url, allow_http=False, allowed_hosts={"raw.githubusercontent.com"})
            d = tomllib.loads(
                http_get_text(
                    download_url,
                    accept="text/plain",
                    min_interval=0.05,
                    allowed_hosts={"raw.githubusercontent.com"},
                )
            )
        except Exception:
            continue
        gh = d.get("github") or {}
        url = str(d.get("url") or gh.get("url") or "")
        name = str(d.get("name") or "").strip()
        if not name or not url:
            continue
        pypi = (d.get("pypi") or [{}])[0] if isinstance(d.get("pypi"), list) else {}
        out.append(make_record(
            rec_id=f"qiskit:{str(d.get('uuid') or name).lower()}",
            full_name=f"qiskit:{name}",
            platform="physics-dir",
            source="qiskit",
            url=url,
            github_url=extract_github_url(url, gh.get("url") or ""),
            description=d.get("description") or gh.get("description") or "",
            stars=int(gh.get("stars") or 0),
            downloads=int(pypi.get("last_180_days_downloads") or 0),
            language="Python",
            license_str=d.get("license") or gh.get("license") or "",
            topics=["qiskit", "quantum-computing"] + list(gh.get("topics") or [])[:6] + [str(d.get("category") or "")],
            homepage=d.get("documentation") or gh.get("homepage") or "",
            release_tag=str(pypi.get("version") or ""),
            created_at=str(gh.get("created_at") or d.get("created_at") or ""),
            pushed_at=str(gh.get("last_commit") or ""),
            install_cmd=f"pip install {pypi['package_name']}" if pypi.get("package_name") else "",
        ))
    return out


# ---------------------------------------------------------------------------
# 6. Research Software Directory (NL eScience) + Helmholtz RSD
# ---------------------------------------------------------------------------

def _crawl_one_rsd(base: str, label: str) -> list[dict[str, Any]]:
    sw = http_get_json(f"{base}/api/v1/software?select=id,slug,brand_name,short_statement,get_started_url&is_published=eq.true&limit=5000")
    try:
        repos = http_get_json(f"{base}/api/v1/repository_url?select=software,url&limit=10000")
    except Exception:
        repos = []
    try:
        kws = http_get_json(f"{base}/api/v1/keyword_for_software?select=software,keyword(value)&limit=50000")
    except Exception:
        kws = []
    repo_by_sw = {r.get("software"): r.get("url") for r in repos or []}
    kw_by_sw: dict[str, list[str]] = {}
    for k in kws or []:
        val = ((k.get("keyword") or {}).get("value") or "").strip()
        if val:
            kw_by_sw.setdefault(k.get("software"), []).append(val)
    out = []
    for s in sw or []:
        name = str(s.get("brand_name") or "").strip()
        desc = s.get("short_statement") or ""
        topics = kw_by_sw.get(s.get("id"), [])
        if not name or not is_physicsy(name, desc, " ".join(topics)):
            continue
        repo = str(repo_by_sw.get(s.get("id")) or "")
        out.append(make_record(
            rec_id=f"{label}:{s.get('slug')}",
            full_name=f"{label}:{name}",
            platform="physics-dir",
            source="rsd",
            url=f"{base}/software/{s.get('slug')}",
            github_url=extract_github_url(repo, s.get("get_started_url") or ""),
            description=desc,
            topics=topics[:10],
            homepage=s.get("get_started_url") or "",
        ))
    return out


def crawl_rsd(mode: str) -> list[dict[str, Any]]:
    out = []
    for base, label in (("https://research-software-directory.org", "rsd"), ("https://helmholtz.software", "helmholtz")):
        try:
            out.extend(_crawl_one_rsd(base, label))
        except Exception as e:
            print(f"  [rsd] {base} failed: {e}", flush=True)
    return out


# ---------------------------------------------------------------------------
# 7. swMATH / zbMATH Open
# ---------------------------------------------------------------------------

MSC_PHYSICS = {
    "70": "classical-mechanics", "74": "solid-mechanics", "76": "fluid-dynamics", "78": "electromagnetism",
    "80": "thermodynamics", "81": "quantum-mechanics", "82": "statistical-mechanics",
    "83": "general-relativity", "85": "astrophysics", "86": "geophysics",
}


def crawl_swmath(mode: str) -> list[dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    max_pages = 6 if mode == "weekly" else 60
    for cls in MSC_PHYSICS:
        for page in range(max_pages):
            url = (
                "https://api.zbmath.org/v1/software/_search?search_string="
                + urllib.parse.quote(f"cc:{cls}") + f"&results_per_page=100&page={page}"
            )
            try:
                d = http_get_json(url, min_interval=0.4)
            except Exception:
                break
            res = d.get("result") or []
            if not res:
                break
            for r in res:
                classes = [str(c) for c in (r.get("classification") or [])]
                phys = [c for c in classes if c in MSC_PHYSICS]
                # Physics must be a substantial share of the classification, not one of 20 incidental codes
                if not phys or len(classes) > 10 or len(phys) / max(1, len(classes)) < 0.34:
                    continue
                sid = str(r.get("id"))
                name = str(r.get("name") or "").strip()
                if not name or sid in out:
                    continue
                desc = str(r.get("description") or "")
                if "contents unavailable" in desc.lower():
                    desc = ""
                src_code = str(r.get("source_code") or "")
                homepage = str(r.get("homepage") or "")
                if not desc:
                    desc = f"{name}: software classified in zbMATH Open under " + ", ".join(
                        f"MSC {c} ({MSC_PHYSICS[c].replace('-', ' ')})" for c in sorted(set(phys))
                    ) + f"; cited by {int(r.get('articles_count') or 0)} articles."
                langs = r.get("programming_languages") or []
                out[sid] = make_record(
                    rec_id=f"swmath:{sid}",
                    full_name=f"swmath:{name}",
                    platform="swmath",
                    source="swmath",
                    url=str(r.get("zbmath_url") or f"https://zbmath.org/software/{sid}"),
                    github_url=extract_github_url(src_code, homepage),
                    description=desc,
                    downloads=int(r.get("articles_count") or 0),
                    language=(langs[0] if isinstance(langs, list) and langs else str(r.get("dependencies") or "")),
                    license_str=str(r.get("license_terms") or ""),
                    topics=[MSC_PHYSICS[c] for c in sorted(set(phys))] + [k for k in (r.get("keywords") or []) if isinstance(k, str)][:5],
                    homepage=homepage if "arxiv.org" not in homepage else "",
                    is_peer_reviewed=int(r.get("articles_count") or 0) >= 3,
                )
            if len(res) < 100:
                break
    return list(out.values())


# ---------------------------------------------------------------------------
# 8. Zenodo
# ---------------------------------------------------------------------------

ZENODO_QUERIES = [
    "particle physics", "high energy physics", "astrophysics", "cosmology", "gravitational waves",
    "quantum computing", "quantum optics", "condensed matter", "plasma physics", "nuclear physics",
    "computational fluid dynamics", "lattice QCD", "accelerator physics", "beam dynamics",
    "photonics", "magnetohydrodynamics", "general relativity", "heliophysics", "seismology",
    "physics-informed neural network", "tensor network", "quantum many-body", "micromagnetics",
    "radiative transfer", "N-body simulation", "particle-in-cell", "Monte Carlo radiation transport",
    "neutrino", "dark matter", "spectroscopy physics",
]


def crawl_zenodo(mode: str) -> list[dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    # Anonymous Zenodo requests are capped at 25 records/page (100 with ZENODO_TOKEN)
    token = os.environ.get("ZENODO_TOKEN", "").strip()
    size = 100 if token else 25
    pages = 1 if mode == "weekly" else (4 if token else 12)
    auth = {"Authorization": f"Bearer {token}"} if token else None
    for q in ZENODO_QUERIES:
        for page in range(1, pages + 1):
            url = (
                "https://zenodo.org/api/records?q=" + urllib.parse.quote(q)
                + f"&type=software&size={size}&page={page}&sort=mostviewed"
            )
            try:
                d = http_get_json(url, min_interval=1.1, headers=auth)
            except Exception:
                break
            hits = (d.get("hits") or {}).get("hits") or []
            for h in hits:
                md = h.get("metadata") or {}
                concept = str(h.get("conceptrecid") or h.get("id"))
                if concept in out:
                    continue
                title = clean_html(md.get("title"), 120)
                desc = clean_html(md.get("description"), 420)
                if not title or not is_physicsy(title, desc, " ".join(md.get("keywords") or [])):
                    continue
                related = [ri.get("identifier") for ri in (md.get("related_identifiers") or []) if isinstance(ri, dict)]
                gh = extract_github_url(related, md.get("description") or "")
                stats = h.get("stats") or {}
                lic = md.get("license")
                concept_doi = h.get("conceptdoi") or ""
                out[concept] = make_record(
                    rec_id=f"zenodo:{concept}",
                    full_name=f"zenodo:{title}",
                    platform="zenodo",
                    source="zenodo",
                    url=f"https://doi.org/{concept_doi}" if concept_doi else str((h.get("links") or {}).get("self_html") or ""),
                    github_url=gh,
                    description=desc,
                    downloads=int(stats.get("unique_downloads") or stats.get("downloads") or 0),
                    license_str=(lic.get("id") if isinstance(lic, dict) else str(lic or "")),
                    topics=list(md.get("keywords") or [])[:10],
                    release_tag=str(md.get("version") or ""),
                    created_at=str(md.get("publication_date") or h.get("created") or ""),
                    pushed_at=str(h.get("modified") or ""),
                )
            if len(hits) < size:
                break
    return list(out.values())


# ---------------------------------------------------------------------------
# 9. Hugging Face Hub
# ---------------------------------------------------------------------------

HF_QUERIES = [
    "physics", "astrophysics", "astronomy", "particle physics", "jet tagging", "quantum", "cosmology",
    "gravitational", "plasma", "fluid", "turbulence", "pde", "neural operator", "pinn", "weather",
    "climate", "galaxy", "solar", "lattice", "hep", "lhc", "seismic",
]
HF_TAG_HINTS = re.compile(
    r"physics|astro|cosmo|particle|\bhep\b|\blhc\b|jet[-_ ]tag|quantum|plasma|fluid|turbulen|\bpde|neural[-_ ]operator|pinn|"
    r"weather|climate|galax|solar|lattice|seism|gravit|fusion|optic|photon|magnet|spectra",
    re.I,
)


HF_NOISE_RE = re.compile(
    r"(?:^|/)(?:mradermacher|bartowski|thebloke|quantfactory|lmstudio-community|unsloth|"
    r"open-llm-leaderboard|tensorblock|featherless-ai-quants|rich-?ai)/|-gguf\b|-awq\b|-gptq\b|-exl2\b",
    re.I,
)


def crawl_huggingface(mode: str) -> list[dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for kind, base in (("model", "https://huggingface.co/api/models"), ("dataset", "https://huggingface.co/api/datasets")):
        for q in HF_QUERIES:
            url = f"{base}?search={urllib.parse.quote(q)}&limit=100&sort=downloads&direction=-1&full=true"
            try:
                items = http_get_json(url, min_interval=0.5)
            except Exception:
                continue
            for it in items or []:
                rid = str(it.get("id") or it.get("modelId") or "")
                key = f"hf:{kind}:{rid.lower()}"
                if not rid or key in out:
                    continue
                downloads = int(it.get("downloads") or 0)
                likes = int(it.get("likes") or 0)
                if downloads < 50 and likes < 3:
                    continue  # drop personal scratch uploads
                tags = [t for t in (it.get("tags") or []) if isinstance(t, str) and ":" not in t]
                card = it.get("cardData") or {}
                if not (HF_TAG_HINTS.search(rid) or HF_TAG_HINTS.search(" ".join(tags))):
                    continue
                if GENERIC_TRAP_RE.search(rid + " " + " ".join(tags)):
                    continue
                # Quantized re-uploads and leaderboard eval dumps of general chat LLMs are not physics tools
                if HF_NOISE_RE.search(rid) or {"gguf", "conversational", "text-generation-inference"} & set(tags):
                    continue
                pipeline = it.get("pipeline_tag") or ""
                desc = str(card.get("pretty_name") or "")
                desc = (desc + " — " if desc else "") + f"Hugging Face {kind}" + (f" for {pipeline}" if pipeline else "") + (
                    " (tags: " + ", ".join(tags[:6]) + ")" if tags else ""
                )
                out[key] = make_record(
                    rec_id=key,
                    full_name=f"hf:{rid}",
                    platform="huggingface",
                    source="huggingface",
                    url=f"https://huggingface.co/{'datasets/' if kind == 'dataset' else ''}{rid}",
                    description=desc,
                    stars=likes,
                    downloads=downloads,
                    language="Python",
                    license_str=str(card.get("license") or "") if not isinstance(card.get("license"), list) else str(card["license"][0]),
                    topics=tags[:10],
                    created_at=str(it.get("createdAt") or ""),
                    pushed_at=str(it.get("lastModified") or ""),
                    install_cmd=f"hf download {rid}" + (" --repo-type dataset" if kind == "dataset" else ""),
                )
    return list(out.values())


# ---------------------------------------------------------------------------
# 10. OpenAlex — physics software journals
# ---------------------------------------------------------------------------

OPENALEX_SOURCES = [
    "Computer Physics Communications",
    "SciPost Physics Codebases",
    "Astronomy and Computing",
]


def _reconstruct_abstract(inv: dict[str, list[int]] | None) -> str:
    if not inv:
        return ""
    pos: dict[int, str] = {}
    for word, idxs in inv.items():
        for i in idxs:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def crawl_openalex(mode: str) -> list[dict[str, Any]]:
    # OpenAlex now requires a (free) API key for filtered /works queries. Without OPENALEX_API_KEY the
    # connector is skipped and the merge keeps the previous snapshot of journal records.
    key = os.environ.get("OPENALEX_API_KEY", "").strip()
    if not key:
        raise RuntimeError("OPENALEX_API_KEY not set; skipping OpenAlex journals connector")
    auth = {"Authorization": f"Bearer {key}"}
    out: dict[str, dict[str, Any]] = {}
    per_source_pages = 1 if mode == "weekly" else 4
    for sname in OPENALEX_SOURCES:
        srcs = http_get_json(
            "https://api.openalex.org/sources?search=" + urllib.parse.quote(sname) + "&select=id,display_name,works_count",
            headers=auth,
            min_interval=1.0,
        )
        cands = [s for s in (srcs.get("results") or []) if str(s.get("display_name", "")).lower() == sname.lower()]
        if not cands:
            continue
        sid = cands[0]["id"].rsplit("/", 1)[-1]
        cursor = "*"
        for _ in range(per_source_pages):
            url = (
                f"https://api.openalex.org/works?filter=primary_location.source.id:{sid},type:article"
                "&sort=cited_by_count:desc&per_page=200&cursor=" + urllib.parse.quote(cursor)
                + "&select=id,doi,title,publication_date,cited_by_count,abstract_inverted_index"
            )
            d = http_get_json(url, headers=auth, min_interval=1.0)
            for w in d.get("results") or []:
                title = clean_html(w.get("title"), 160)
                if not title:
                    continue
                abstract = _reconstruct_abstract(w.get("abstract_inverted_index"))
                gh = extract_github_url(abstract)
                # Program papers: keep those that name software (CPC "program", "code", "package", ...)
                if not gh and not re.search(
                    r"\b(code|program|package|library|software|toolkit|solver|framework|generator|simulat\w*)\b",
                    title + " " + abstract[:600], re.I,
                ):
                    continue
                doi = str(w.get("doi") or "")
                key = doi or str(w.get("id"))
                out[key] = make_record(
                    rec_id=f"openalex:{str(w.get('id')).rsplit('/', 1)[-1]}",
                    full_name=f"journal:{title}",
                    platform="journals",
                    source="openalex",
                    url=doi or str(w.get("id")),
                    github_url=gh,
                    description=(f"{sname}: {abstract}" if abstract else f"Software article in {sname}."),
                    downloads=int(w.get("cited_by_count") or 0),
                    topics=["computational-physics", "physics"],
                    created_at=str(w.get("publication_date") or ""),
                    is_peer_reviewed=True,
                )
            cursor = (d.get("meta") or {}).get("next_cursor")
            if not cursor:
                break
    return list(out.values())


CONNECTORS = [
    ("ascl", crawl_ascl),
    ("hepforge", crawl_hepforge),
    ("hsf", crawl_hsf),
    ("astropy", crawl_astropy),
    ("qiskit", crawl_qiskit),
    ("rsd", crawl_rsd),
    ("swmath", crawl_swmath),
    ("zenodo", crawl_zenodo),
    ("huggingface", crawl_huggingface),
    ("openalex", crawl_openalex),
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Crawl physics directories, archives, AI hubs and journals for OpenPhysIndex.")
    parser.add_argument("--mode", choices=["full", "weekly"], default="full")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--sources", type=str, default="", help="Optional comma-separated subset of sources.")
    args = parser.parse_args()
    selected = {s.strip().lower() for s in args.sources.split(",") if s.strip()} or None
    return run_connectors("crawl_science_ai.py", CONNECTORS, args.mode, args.out, selected)


if __name__ == "__main__":
    sys.exit(main())
