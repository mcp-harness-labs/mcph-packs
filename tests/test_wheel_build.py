import subprocess
import zipfile

from mcph.extensions import load_manifest, verify_pack


def test_wheel_contains_all_pack_assets(tmp_path):
    # Run uv build into tmp_path
    dist_dir = tmp_path / "dist"
    subprocess.run(
        ["uv", "build", "--out-dir", str(dist_dir)],
        check=True,
        capture_output=True,
        text=True,
    )

    wheels = list(dist_dir.glob("*.whl"))
    assert len(wheels) == 1
    wheel_path = wheels[0]

    with zipfile.ZipFile(wheel_path) as zf:
        namelist = zf.namelist()

        # Check entry points
        assert any(
            name.endswith(".dist-info/entry_points.txt") for name in namelist
        )

        # Check pack manifest, rules, and rubrics are present in the wheel
        assert "mcph_packs/packs/core/mcph-pack.yaml" in namelist
        assert "mcph_packs/packs/core/rules/oauth.py" in namelist
        assert "mcph_packs/packs/core/rules/tool_name_snake_case.py" in namelist
        assert "mcph_packs/packs/core/rules/tool_token_budget.yaml" in namelist
        assert "mcph_packs/packs/core/rubrics/mcp_session.yaml" in namelist

        # Extract to a test location and verify pack loading from wheel
        extract_dir = tmp_path / "extracted"
        zf.extractall(extract_dir)

        core_dir = extract_dir / "mcph_packs" / "packs" / "core"
        manifest = load_manifest(core_dir)
        assert manifest.name == "core"

        report = verify_pack(core_dir)
        assert report.pack is not None
        assert report.problems == ()
        assert len(report.pack.rules) == 6
        assert len(report.rubrics) == 1
