"""Write deterministic Markdown and JSON reporting artifacts."""
import hashlib
import json
import re
from dataclasses import asdict
from pathlib import Path


def render_markdown(result, snapshot):
    lines = [f"# {result.project_name} — {result.report_date.isoformat()}",
             f"**Health: {result.status.value} | Composite: {result.composite_score:.1f}/100**",
             "", result.narrative, "",
             "| Pillar | Weight | Score | Evidence coverage | Evidence |",
             "| --- | ---: | ---: | ---: | --- |"]
    for p in result.pillars:
        lines.append(f"| {p.name} | {p.weight:.0%} | {p.score:.1f} | {p.confidence:.0%} | {p.evidence} |")
    if result.overrides:
        lines.extend(["", "**Red overrides:**"] + [f"- {reason}" for reason in result.overrides])
    lines.extend(["", f"Narrative: {result.generated_by}. Evidence coverage is not probability of correctness."])
    return "\n".join(lines) + "\n"


def write_report(result, snapshot, out_dir):
    directory = Path(out_dir)
    directory.mkdir(parents=True, exist_ok=True)
    safe_stem = re.sub(r"[^a-zA-Z0-9_-]", "_", result.project_name)[:80] or "project"
    digest = hashlib.sha256(result.project_name.encode()).hexdigest()[:8]
    base = directory / f"{safe_stem}-{digest}_{result.report_date.isoformat()}"
    md_path = base.with_suffix(".md")
    json_path = base.with_suffix(".json")
    md_path.write_text(render_markdown(result, snapshot), encoding="utf-8")
    payload = {**asdict(result), "snapshot": asdict(snapshot)}
    json_path.write_text(json.dumps(payload, indent=2, default=str, allow_nan=False) + "\n", encoding="utf-8")
    return md_path, json_path
