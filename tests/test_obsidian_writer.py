import os
import tempfile
from obsidian_writer import slugify, resolve_domain_folder

def test_slugify_basic():
    assert slugify("Dark Pool Trading Mechanics") == "dark-pool-trading-mechanics"

def test_slugify_strips_special_chars():
    assert slugify("C++: The Language") == "c-the-language"

def test_slugify_collapses_dashes():
    assert slugify("A  B---C") == "a-b-c"

def test_resolve_domain_folder_creates_new(tmp_path):
    folder = resolve_domain_folder(str(tmp_path), "Finance")
    assert os.path.isdir(folder)
    assert folder == str(tmp_path / "Finance")

def test_resolve_domain_folder_returns_existing(tmp_path):
    (tmp_path / "Finance").mkdir()
    folder = resolve_domain_folder(str(tmp_path), "Finance")
    assert folder == str(tmp_path / "Finance")

from obsidian_writer import find_related_notes

def test_find_related_notes_empty_folder(tmp_path):
    assert find_related_notes(str(tmp_path)) == []

def test_find_related_notes_returns_md_stems(tmp_path):
    (tmp_path / "fundamental-analysis.md").write_text("# Fundamental Analysis")
    (tmp_path / "dark-pool.md").write_text("# Dark Pool")
    (tmp_path / "notes.txt").write_text("not a note")  # should be ignored
    result = find_related_notes(str(tmp_path))
    assert sorted(result) == ["dark-pool", "fundamental-analysis"]

def test_find_related_notes_excludes_current(tmp_path):
    (tmp_path / "fundamental-analysis.md").write_text("# Fundamental Analysis")
    (tmp_path / "dark-pool.md").write_text("# Dark Pool")
    result = find_related_notes(str(tmp_path), exclude_slug="dark-pool")
    assert result == ["fundamental-analysis"]

from obsidian_writer import build_note_content

def test_build_note_content_contains_topic():
    note = build_note_content(
        topic="Dark Pool Trading",
        date="2026-05-09",
        tags=["finance", "trading", "markets"],
        summary="Dark pools are private exchanges for trading securities.",
        key_concepts=["hidden liquidity", "institutional trading", "price impact"],
        sources=[("Dark Pools Explained", "https://example.com/dark-pools")],
        notebook_url="https://notebooklm.google.com/notebook/abc123",
        downloads_dir="~/Research/Finance/dark-pool-trading/",
        related_slugs=["fundamental-analysis"],
    )
    assert "# Dark Pool Trading" in note
    assert "dark pools are private exchanges" in note.lower()
    assert "hidden liquidity" in note
    assert "[[fundamental-analysis]]" in note
    assert "https://notebooklm.google.com/notebook/abc123" in note
    assert "finance" in note
    assert "2026-05-09" in note

def test_build_note_content_no_related_notes():
    note = build_note_content(
        topic="Quantum Computing",
        date="2026-05-09",
        tags=["technology", "quantum"],
        summary="Quantum computing uses quantum mechanics.",
        key_concepts=["superposition", "entanglement"],
        sources=[("Intro to Quantum", "https://example.com/quantum")],
        notebook_url="https://notebooklm.google.com/notebook/xyz",
        downloads_dir="~/Research/Technology/quantum-computing/",
        related_slugs=[],
    )
    assert "## Related Notes" not in note

from obsidian_writer import write_note, inject_backlink

def test_write_note_creates_file(tmp_path):
    write_note(str(tmp_path), "dark-pool-trading", "# content here")
    assert (tmp_path / "dark-pool-trading.md").read_text() == "# content here"

def test_inject_backlink_adds_link(tmp_path):
    note_path = tmp_path / "fundamental-analysis.md"
    note_path.write_text("# Fundamental Analysis\n\n## Related Notes\n- [[some-other-note]]\n")
    inject_backlink(str(note_path), "dark-pool-trading")
    content = note_path.read_text()
    assert "[[dark-pool-trading]]" in content

def test_inject_backlink_creates_section_if_missing(tmp_path):
    note_path = tmp_path / "fundamental-analysis.md"
    note_path.write_text("# Fundamental Analysis\n\nSome content.\n")
    inject_backlink(str(note_path), "dark-pool-trading")
    content = note_path.read_text()
    assert "## Related Notes" in content
    assert "[[dark-pool-trading]]" in content

def test_inject_backlink_skips_duplicate(tmp_path):
    note_path = tmp_path / "fundamental-analysis.md"
    note_path.write_text("# Fundamental Analysis\n\n## Related Notes\n- [[dark-pool-trading]]\n")
    inject_backlink(str(note_path), "dark-pool-trading")
    content = note_path.read_text()
    assert content.count("[[dark-pool-trading]]") == 1
