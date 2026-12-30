"""Copy selected self-contained skills without overwriting installed files."""
import argparse
import sys
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]

def install(names, destination, *, root=ROOT, dry_run=False):
    base = root / "skills"
    destination = Path(destination).expanduser().resolve()
    if not names:
        raise ValueError("Select at least one skill by name")
    actions = []
    for name in names:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            raise ValueError("Invalid skill name: " + name)
        source = base / name
        if not (source / "SKILL.md").is_file():
            raise ValueError("Unknown skill: " + name)
        if source.is_symlink() or any(p.is_symlink() for p in source.rglob("*")):
            raise ValueError("Skill directory must not contain symlinks")
        target = destination / name
        if target.exists():
            raise FileExistsError("Refusing to overwrite installed skill: " + str(target))
        if target == source.resolve() or source.resolve() in target.parents:
            raise ValueError("Destination must be outside the source skill")
        actions.append((source, target))
    if len({t for _, t in actions}) != len(actions):
        raise ValueError("Duplicate skill selection")
    if not dry_run:
        destination.mkdir(parents=True, exist_ok=True)
        for source, target in actions:
            shutil.copytree(source, target)
    return [str(t) for _, t in actions]

def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skills", nargs="+")
    parser.add_argument("--destination", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        for target in install(args.skills, args.destination, dry_run=args.dry_run):
            print(target)
    except (ValueError, OSError) as exc:
        parser.exit(1, str(exc) + "\n")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
