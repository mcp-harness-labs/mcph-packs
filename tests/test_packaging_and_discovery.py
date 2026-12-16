import importlib.metadata
import importlib.resources
from pathlib import Path

import pytest
from mcph.extensions import load_manifest, load_pack, resolve_pack, verify_pack
from mcph.extensions.rubrics import load_rubrics

import mcph_packs
from mcph_packs import PACKS_DIR, PackPath, get_pack_path, list_packs


def test_list_packs():
    packs = list_packs()
    assert "core" in packs


def test_get_pack_path_for_core():
    core_path = get_pack_path("core")
    assert isinstance(core_path, Path)
    assert isinstance(core_path, PackPath)
    assert core_path.is_dir()
    assert (core_path / "mcph-pack.yaml").is_file()
    assert (core_path / "rules" / "oauth.py").is_file()
    assert (core_path / "rules" / "tool_name_snake_case.py").is_file()
    assert (core_path / "rubrics" / "mcp_session.yaml").is_file()


def test_get_pack_path_for_nonexistent_pack():
    with pytest.raises(FileNotFoundError, match="Pack 'nonexistent' not found"):
        get_pack_path("nonexistent")


def test_attribute_access_for_packs():
    core_path = mcph_packs.core
    assert isinstance(core_path, PackPath)
    assert core_path == get_pack_path("core")
    assert (core_path / "mcph-pack.yaml").is_file()

    with pytest.raises(AttributeError, match="has no attribute 'nonexistent'"):
        _ = mcph_packs.nonexistent


def test_dir_includes_packs():
    names = dir(mcph_packs)
    assert "core" in names
    assert "get_pack_path" in names
    assert "list_packs" in names
    assert "PACKS_DIR" in names


def test_pack_path_is_callable_and_path_like():
    core_path = get_pack_path("core")
    assert isinstance(core_path, Path)
    assert callable(core_path)
    # Calling it returns itself
    assert core_path() is core_path
    # Can join paths
    assert (core_path / "mcph-pack.yaml").exists()


def test_packs_dir():
    assert isinstance(PACKS_DIR, Path)
    assert PACKS_DIR.is_dir()
    assert (PACKS_DIR / "core" / "mcph-pack.yaml").is_file()


def test_importlib_resources_discovery():
    ref = importlib.resources.files("mcph_packs")
    # Verify the package resource anchor is resolvable
    assert ref is not None


def test_entry_points_discovery():
    eps = importlib.metadata.entry_points(group="mcph.packs")
    ep_names = {ep.name for ep in eps}
    assert "core" in ep_names

    core_ep = next(ep for ep in eps if ep.name == "core")
    loaded = core_ep.load()
    # Loaded object is callable and/or Path
    if callable(loaded) and not isinstance(loaded, Path):
        loaded_path = loaded()
    else:
        loaded_path = loaded

    assert isinstance(loaded_path, Path)
    assert (loaded_path / "mcph-pack.yaml").is_file()


def test_mcph_pack_manifest_loading_from_discovered_pack():
    core_dir = get_pack_path("core")
    manifest = load_manifest(core_dir)
    assert manifest.name == "core"
    assert manifest.version == "1.2.0"
    assert "rules/tool_name_snake_case.py" in manifest.rules
    assert "rules/tool_token_budget.yaml" in manifest.rules
    assert "rules/oauth.py" in manifest.rules
    assert "rubrics/mcp_session.yaml" in manifest.rubrics


def test_mcph_verify_pack_on_discovered_pack():
    core_dir = get_pack_path("core")
    report = verify_pack(core_dir)
    assert report.pack is not None
    assert report.problems == ()
    assert len(report.pack.rules) == 6
    assert len(report.rubrics) == 1


def test_mcph_resolve_and_load_pack_from_discovered_pack(tmp_path):
    core_dir = get_pack_path("core")
    resolved = resolve_pack(str(core_dir), tmp_path)
    loaded = load_pack(resolved)
    assert loaded.manifest.name == "core"
    assert len(loaded.rules) == 6


def test_mcph_load_rubrics_from_discovered_pack(tmp_path):
    core_dir = get_pack_path("core")
    index = load_rubrics([str(core_dir)], tmp_path)
    assert len(index.rubrics) == 1
    assert index.rubrics[0].id == "core.mcp_session"
