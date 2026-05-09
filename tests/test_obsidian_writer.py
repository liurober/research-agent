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
