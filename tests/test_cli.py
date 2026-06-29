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


def test_cli_use_llm_flag_accepted(tmp_path):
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
            "--use-llm",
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


def test_cli_emphasis_and_layout_flags(tmp_path):
    output = tmp_path / "poster.svg"

    result = subprocess.run(
        [
            "uv",
            "run",
            "cocktail-poster",
            "--recipe",
            "examples/margarita.json",
            "--style",
            "bauhaus",
            "--emphasis",
            "title-heavy",
            "--layout",
            "stacked",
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
    # title-heavy should give 110px title
    SVG_NS = "http://www.w3.org/2000/svg"
    title = root.find(f".//{{{SVG_NS}}}text")
    assert title.get("font-size") == "110", f"Expected 110px title, got {title.get('font-size')}"
    # Stacked: method y > ingredients y
    all_text = root.findall(f".//{{{SVG_NS}}}text")
    y_with_text = {}
    for t in all_text:
        txt = ""
        if t.text:
            txt = t.text
        elif t.find(f"{{{SVG_NS}}}tspan") is not None:
            txt = t.find(f"{{{SVG_NS}}}tspan").text or ""
        if txt:
            y_with_text[int(t.get("y", "0"))] = txt
    ing_ys = [y for y, txt in y_with_text.items() if "INGREDIENTS" in txt]
    meth_ys = [y for y, txt in y_with_text.items() if "METHOD" in txt]
    assert ing_ys and meth_ys
    assert meth_ys[0] > ing_ys[0], "Stacked: method should be below ingredients"
