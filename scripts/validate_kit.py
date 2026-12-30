"""Check the distributable kit; optionally check every catalog URL over public HTTP."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.request
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]

def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key: " + key)
        result[key] = value
    return result

def strict_json(path):
    def invalid(value):
        raise ValueError("Invalid JSON constant: " + value)
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object, parse_constant=invalid)

def public_files(root):
    ignored = {".git", ".local", ".venv", "venv", ".cache", "build", "dist", "__pycache__"}
    for directory, folders, names in os.walk(root):
        folders[:] = [name for name in folders if name not in ignored and not name.endswith(".egg-info")]
        for name in names:
            yield Path(directory) / name

def relative_link_errors(root):
    errors = []
    for path in public_files(root):
        if path.suffix != ".md":
            continue
        if any(part.startswith(".") or part == "__pycache__" for part in path.relative_to(root).parts):
            continue
        for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if target.startswith("#") or urlsplit(target).scheme:
                continue
            local = unquote(target.split("#")[0]).strip("<>")
            if local and not (path.parent / local).exists():
                errors.append({"file": str(path.relative_to(root)), "target": target})
    return errors

def check_url(url):
    request = urllib.request.Request(url, headers={"User-Agent": "EMSolution-public-link-check/0.1"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            content = response.read()
            return {"url": url, "status": response.status, "sha256": hashlib.sha256(content).hexdigest(),
                    "bytes": len(content), "ok": response.status == 200}
    except Exception as exc:
        return {"url": url, "ok": False, "error": str(exc)}

def validate(root=ROOT, *, live=False):
    errors = relative_link_errors(root)
    json_count = 0
    for path in public_files(root):
        if path.suffix != ".json":
            continue
        if ".git" in path.parts or ".local" in path.parts:
            continue
        strict_json(path)
        json_count += 1
    catalog = strict_json(root / "docs/catalog.json")
    ids = [entry["id"] for entry in catalog["entries"]]
    if len(ids) != len(set(ids)):
        errors.append({"error": "Duplicate catalog IDs"})
    for entry in catalog["entries"]:
        if not entry["public_url"].startswith("https://emsolution-ssil.github.io/EMSolutionDocs/"):
            errors.append({"error": "Unexpected catalog origin", "id": entry["id"]})
        if entry["docs_version"] not in {"2026.09", "next"}:
            errors.append({"error": "Review new Docs version before distribution", "id": entry["id"]})
    skills = sorted(p.name for p in (root / "skills").iterdir() if p.is_dir())
    for name in skills:
        directory = root / "skills" / name
        for required in ["SKILL.md", "agents/openai.yaml", "references/docs-links.md", "references/licensing/LICENSE.md"]:
            if not (directory / required).is_file():
                errors.append({"skill": name, "missing": required})
    urls = sorted({entry["public_url"] for entry in catalog["entries"]}) if live else []
    with ThreadPoolExecutor(max_workers=8) as executor:
        checked = list(executor.map(check_url, urls))
    failed = [entry for entry in checked if not entry["ok"]]
    return {"checked_at": datetime.now(timezone.utc).isoformat(), "json_files": json_count,
            "skills": skills, "catalog_entries": len(ids), "relative_or_structure_errors": errors,
            "live_urls_checked": len(checked), "live_failures": failed,
            "live_results": checked, "solver_executed": False,
            "ok": not errors and not failed}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-live", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    try:
        report = validate(live=args.check_live)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, str(exc) + "\n")
    if args.report:
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = {key: value for key, value in report.items() if key != "live_results"}
    print(json.dumps(summary, ensure_ascii=True, indent=2))
    return 0 if report["ok"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
