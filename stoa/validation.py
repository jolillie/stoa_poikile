"""Repository and corpus integrity checks."""

from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
import tomllib

from .corpus import (
    CORPUS,
    PHILOSOPHERS,
    ROOT,
    load_passages,
    load_quotes,
    normalize_space,
)


EXPECTED_AGENTS = {
    "stoa_steward",
    "zeno",
    "chrysippus",
    "musonius_rufus",
    "seneca",
    "epictetus",
    "marcus_aurelius",
}
EXPECTED_SKILLS = {"morning-stoa", "evening-review", "consult-stoic", "convene-council"}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_repository() -> list[str]:
    errors: list[str] = []
    manifest_path = CORPUS / "sources.json"
    if not manifest_path.exists():
        return ["missing corpus/sources.json"]
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    sources = {source["id"]: source for source in manifest.get("sources", [])}
    if len(sources) != len(manifest.get("sources", [])):
        errors.append("source ids must be unique")
    for source in sources.values():
        for required in (
            "work",
            "language",
            "provider",
            "catalog_url",
            "rights",
            "artifacts",
        ):
            if not source.get(required):
                errors.append(f"source {source['id']} is missing {required}")
        if not source.get("rights", {}).get("license"):
            errors.append(f"source {source['id']} has no rights license")
        for artifact in source.get("artifacts", []):
            path = ROOT / artifact["path"]
            if not path.exists():
                errors.append(f"missing raw artifact {artifact['path']}")
            elif _sha256(path) != artifact.get("sha256"):
                errors.append(f"checksum mismatch for {artifact['path']}")

    passages = load_passages()
    passage_text = {}
    for passage in passages:
        passage_text.setdefault(passage["source_id"], []).append(
            normalize_space(passage["text"])
        )
        if passage["source_id"] not in sources:
            errors.append(
                f"passage {passage['id']} references unknown source {passage['source_id']}"
            )

    quotes = load_quotes()
    ids = Counter(quote.get("id") for quote in quotes)
    errors.extend(
        f"duplicate quote id {quote_id}" for quote_id, count in ids.items() if count > 1
    )
    counts = Counter(quote.get("philosopher") for quote in quotes)
    for philosopher in PHILOSOPHERS:
        if counts[philosopher] < 3:
            errors.append(f"{philosopher} has fewer than three curated quotes")
    for quote in quotes:
        quote_id = quote.get("id", "<unknown>")
        for required in (
            "philosopher",
            "philosopher_display",
            "source_id",
            "work",
            "locator",
            "canonical_quote",
            "language",
            "provenance",
            "themes",
            "source_url",
        ):
            if not quote.get(required):
                errors.append(f"quote {quote_id} is missing {required}")
        if quote.get("philosopher") not in PHILOSOPHERS:
            errors.append(f"quote {quote_id} has unknown philosopher")
        source_id = quote.get("source_id")
        if source_id not in sources:
            errors.append(f"quote {quote_id} references unknown source {source_id}")
        canonical = normalize_space(quote.get("canonical_quote", ""))
        if canonical and not any(
            canonical in text for text in passage_text.get(source_id, [])
        ):
            errors.append(
                f"quote {quote_id} is not an exact substring of its normalized source"
            )
        if quote.get("provenance") not in {"direct", "reported"}:
            errors.append(f"quote {quote_id} has invalid provenance")
        if quote.get("provenance") == "reported" and not quote.get("reported_by"):
            errors.append(f"reported quote {quote_id} lacks reported_by")
        if quote.get("language") != "English" and not quote.get("project_rendering"):
            errors.append(
                f"non-English quote {quote_id} lacks a labeled project rendering"
            )

    agent_dir = ROOT / ".codex" / "agents"
    found_agents = {path.stem for path in agent_dir.glob("*.toml")}
    for missing in EXPECTED_AGENTS - found_agents:
        errors.append(f"missing custom agent {missing}")
    for path in agent_dir.glob("*.toml"):
        try:
            agent = tomllib.loads(path.read_text(encoding="utf-8"))
        except (tomllib.TOMLDecodeError, OSError) as exc:
            errors.append(f"invalid custom agent {path.name}: {exc}")
            continue
        for required in ("name", "description", "developer_instructions"):
            if not agent.get(required):
                errors.append(f"custom agent {path.name} is missing {required}")
        if agent.get("name") != path.stem:
            errors.append(f"custom agent {path.name} name must match its filename")
        if agent.get("sandbox_mode") != "read-only":
            errors.append(f"custom agent {path.name} must be read-only")

    skill_dir = ROOT / ".agents" / "skills"
    found_skills = (
        {path.name for path in skill_dir.iterdir() if path.is_dir()}
        if skill_dir.exists()
        else set()
    )
    for missing in EXPECTED_SKILLS - found_skills:
        errors.append(f"missing skill {missing}")
    for name in EXPECTED_SKILLS & found_skills:
        skill_path = skill_dir / name / "SKILL.md"
        yaml_path = skill_dir / name / "agents" / "openai.yaml"
        if not skill_path.exists() or not yaml_path.exists():
            errors.append(f"skill {name} is missing SKILL.md or agents/openai.yaml")
            continue
        skill_text = skill_path.read_text(encoding="utf-8")
        if f"name: {name}" not in skill_text:
            errors.append(f"skill {name} frontmatter name is incorrect")
        if f"${name}" not in yaml_path.read_text(encoding="utf-8"):
            errors.append(f"skill {name} default prompt must mention ${name}")

    return errors
