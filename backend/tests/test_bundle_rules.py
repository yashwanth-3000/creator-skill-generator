"""Generated bundles must load in Claude Code, claude.ai and Codex."""

from __future__ import annotations

import zipfile
from pathlib import Path

import pytest
import yaml

from app.config import Settings
from app.quotes import unverified_quotes
from app.schemas import GeneratedFile, GenerateSkillRequest
from app.service import SkillGenerationService, _slugify


@pytest.fixture
def service(tmp_path: Path) -> SkillGenerationService:
    return SkillGenerationService(Settings(_env_file=None, skill_output_dir=tmp_path))


def frontmatter(content: str) -> dict:
    return yaml.safe_load(content.split("---\n")[1])


@pytest.mark.parametrize(
    ("written", "expected"),
    [
        ('description: "Say \\"hi\\": a test"', 'Say "hi": a test'),
        ("description: Write tweets: short ones", "Write tweets: short ones"),
        ("description: >\n  Write tweets.\n  Use when asked.", "Write tweets. Use when asked."),
        ('description: "Use <b>bold</b> text"', "Use bbold/b text"),
    ],
)
def test_description_survives_as_valid_yaml(service, written, expected):
    content = service._ensure_frontmatter(f"---\nname: other\n{written}\n---\n\nBody", "my-skill")
    assert frontmatter(content) == {"name": "my-skill", "description": expected}


def test_extra_frontmatter_fields_are_removed(service):
    content = service._ensure_frontmatter("---\nname: my-skill\ndescription: Fine\nargument-hint: x\n---\nBody", "my-skill")
    assert set(frontmatter(content)) == {"name", "description"}


def test_long_description_is_cut_to_the_limit(service):
    content = service._ensure_frontmatter("---\nname: a\ndescription: " + "word " * 400 + "\n---\nBody", "my-skill")
    assert len(frontmatter(content)["description"]) <= 1024


def test_slug_never_ends_with_a_hyphen():
    assert _slugify("a" * 63 + " b") == "a" * 63
    assert _slugify("!!!") == "generated-skill"


def test_zip_has_one_folder_named_after_the_skill(service):
    _, zip_path = service.storage.persist("my-skill", [GeneratedFile(relative_path="SKILL.md", content="x")])
    assert zipfile.ZipFile(zip_path).namelist() == ["my-skill/SKILL.md"]


def test_invented_quotes_are_reported(service, monkeypatch):
    source = "Ship it before you feel ready. Nobody remembers the version you were embarrassed by, only the one you never released."
    sources_md = '## Key Phrases\n- "Ship it before you feel ready"\n- "Move fast and break things"\n\n## Banned Phrases\n- "In today\'s fast-paced world"\n'
    assert unverified_quotes(sources_md, source) == ["Move fast and break things"]
    files = [GeneratedFile(relative_path="SKILL.md", content="---\nname: a\ndescription: b\n---\nBody"),
             GeneratedFile(relative_path="references/sources.md", content=sources_md)]
    monkeypatch.setattr(service.crew, "run", lambda request: ("Write Like Ana", files))
    result = service.generate(GenerateSkillRequest(creator_content=source, persist_to_disk=False))
    assert result.skill_name == "write-like-ana"
    assert any("Move fast and break things" in warning for warning in result.warnings)
