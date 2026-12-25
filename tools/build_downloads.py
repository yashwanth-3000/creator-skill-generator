#!/usr/bin/env python3
"""Rebuild the files the website serves for people and agents. Run after changing the skill.

  python3 tools/build_downloads.py          write the files
  python3 tools/build_downloads.py --check  exit 1 if they are out of date (used in CI)

Output in website/public/:
  downloads/creator-skill-generator.zip     for uploading to claude.ai (one top folder)
  .well-known/agent-skills/index.json       lets agents and `npx skills` find the skill
  .well-known/agent-skills/*.zip            the same skill, files at the archive root
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "creator-skill-generator"
SKILL = ROOT / "skills" / NAME
PUBLIC = ROOT / "website" / "public"
sys.path.insert(0, str(SKILL / "scripts"))
from validate import bundle_files, parse_frontmatter, validate  # noqa: E402


def archive(prefix: str) -> bytes:
    """Uncompressed and undated, so the same files always give the same bytes."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as output:
        for path in bundle_files(SKILL):
            if path.relative_to(SKILL).parts[0] == "evals":
                continue
            info = zipfile.ZipInfo(prefix + path.relative_to(SKILL).as_posix(), (2020, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (0o755 if path.suffix == ".py" else 0o644) << 16
            output.writestr(info, path.read_bytes())
    return buffer.getvalue()


def outputs() -> dict[Path, bytes]:
    frontmatter, _, _ = parse_frontmatter((SKILL / "SKILL.md").read_text(encoding="utf-8"))
    package = archive("")
    index = {
        "$schema": "https://schemas.agentskills.io/discovery/0.2.0/schema.json",
        "skills": [{
            "name": NAME,
            "type": "archive",
            "description": frontmatter["description"],
            "url": f"/.well-known/agent-skills/{NAME}.zip",
            "digest": f"sha256:{hashlib.sha256(package).hexdigest()}",
        }],
    }
    return {
        PUBLIC / "downloads" / f"{NAME}.zip": archive(f"{NAME}/"),
        PUBLIC / ".well-known" / "agent-skills" / f"{NAME}.zip": package,
        PUBLIC / ".well-known" / "agent-skills" / "index.json": (json.dumps(index, indent=2) + "\n").encode(),
    }


def main() -> int:
    report = validate(SKILL)
    if report.errors:
        print("\n".join(report.errors), file=sys.stderr)
        return 1
    stale = [path for path, data in outputs().items() if not path.exists() or path.read_bytes() != data]
    if "--check" in sys.argv:
        for path in stale:
            print(f"out of date: {path.relative_to(ROOT)}. Run python3 tools/build_downloads.py", file=sys.stderr)
        return 1 if stale else 0
    for path, data in outputs().items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        print(path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
