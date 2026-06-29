import subprocess
from pathlib import Path
from xml.etree import ElementTree


def test_cli_writes_svg_file(tmp_path):
    output = tmp_path / "poster.svg"

    result = subprocess.run(
        [
            "uv",
            "run",
            "cocktail-poster",
            "--recipe",
            "examples/margarita.json",
            "--style",
            "blueprint",
            "--out",
            str(output),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    svg = output.read_text(encoding="utf-8")
    root = ElementTree.fromstring(svg)
    assert root.tag.endswith("svg")
    assert "Margarita" in svg


def test_cli_cocktail_flag_overrides_display_name(tmp_path):
    output = tmp_path / "poster.svg"

    result = subprocess.run(
        [
            "uv",
            "run",
            "cocktail-poster",
            "--recipe",
            "examples/margarita.json",
            "--style",
            "minimal",
            "--cocktail",
            "Sunset Margarita",
            "--out",
            str(output),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    svg = output.read_text(encoding="utf-8")
    root = ElementTree.fromstring(svg)
    assert root.tag.endswith("svg")
    assert "Sunset Margarita" in svg
