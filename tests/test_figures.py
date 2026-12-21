"""The v2 figure block (#448, ADR 0008).

Covers the SVG check, compile, the package inventory and the hashes.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from pathlib import Path

import pytest
from apcy import svg_safe
from apcy.versioned import compile_plan, package_with_figures, validate_plan

ROOT = Path(__file__).resolve().parents[1]
FIGURE = ROOT / "exams/fixtures/fx-figure"
BRANCH = ROOT / "exams/fixtures/fx-branch"
BC_FIGURES = ROOT / "items/calculus-bc/bc-1/figures"
SUFFIX = ");})(self.APCY_DATA=self.APCY_DATA||{});\n"
SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100" viewBox="0 0 200 100" '
    'role="img" font-family="sans-serif" font-size="12">'
    '<defs><clipPath id="plot"><rect x="0" y="0" width="200" height="100"/></clipPath>'
    '<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse">'
    '<line x1="0" y1="0" x2="0" y2="6" stroke="#555"/></pattern></defs>'
    '<g clip-path="url(#plot)"><rect x="10" y="10" width="40" height="40" fill="url(#hatch)"/>'
    '<polyline points="0,90 50,10 100,60" fill="none" stroke="#111111" stroke-width="2"/>'
    "%s</g><text x=\"60\" y=\"90\" fill=\"#111111\">y = f(x)</text></svg>"
)
# The seven v2 fixtures that predate figures, compiled on main before #448: their plan and
# manifest hashes and a digest of every compiled file, by relative path.
PINNED = {
    "fx-bc-frq": ("33207095ebebcfa67aa9c97d08bd86164af52b4c442555a39e70bce6d01117d9",
                  "8cc22c01755ff7ab1712d76831a2b7f860376052d985564f7d80984ef0847dc5",
                  "20d1f28b89a838521a929a18de62ebac1efd7475d365fde179337bab4e564e1e"),
    "fx-bc-score": ("574e92be47125dd65c9a861bc12c92db56948486e69721650a263dd1b8f4e89d",
                    "80af1ceaec1383f084b003bff88548abddf770cfb678bf4652f726835d030e38",
                    "b9604ebfad76b505cf3b8e8e8bf3654f6e3d28c4d842f4b653ccb9ed7f78d451"),
    "fx-bc-timed": ("3007b1339c878f841c60783d9ad7baacc3e30e1eafc44a0c6c1f55cc71c1098e",
                    "95013c50fca8ee6bad09342584d34cd86a286f9f01349af19b5a41d4fa191742",
                    "c6a9e16eb37c2fb5ca2a96750a111da53357fbf1570f7756dd051418ec440e71"),
    "fx-branch": ("7b622df12d950e07d1ce0fbe721a8634bdd622b78b3fc6596232703da73fd798",
                  "b3966a69e2d4b2c031f5d449b3f7818982d98e9be26b55c66f9265d1d3b2fec8",
                  "0a35cd536dcd00ef7da085470b5992b903180df231e2eb3a6068650ff168bfd8"),
    "fx-math": ("0765d380e3087d2fefde19858297e097856fa53f3d6ea2743ab5e1b53fb7d111",
                "a0c7559fc76320427cde90abcd813fca474f96f4abb9fee5dd61ffbf8afef4fc",
                "d6f7dc5017be871213e8cef73a9def682d5317b15d3cf6ba16ed08767421cfc1"),
    "fx-paper4": ("1ef42a3d12560960fbec2047d3668499ef6f70300a53f45ac0d3e856df8e574b",
                  "968ee1a9898e4a0ed255de54cf9dac285849c9319ff41e41afdb8f58c6e264ce",
                  "b9b850fd008f1ec4d73dcd46060caab4ea0b13f2044959e2a688f6aa095df1b7"),
    # Re-pinned by #368/#369: the sat/1 profile's calculator policy gained `switchable`, and the
    # profile is part of the plan hash. Re-pinned by #377: the Math modules now carry the
    # blueprint's tool rule (`switchable`, `onEnter: clear`); the fixture still carries no figure.
    "fx-sat-routing": ("45cf8553436f9823debc93584cf4f863b21f71462ee1c63e6794f72bf6bda35c",
                       "3a8287cbc23191ba1b53ad88d549c7a3e12f7e1d577e67143430fb8feccb55b1",
                       "1ed9485694f18147a9729fdeeb4a39ea2b1831bf4f5ab1cb2103a9e2f3503f80"),
}


def read_script(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8").split("]=JSON.parse(", 1)[1].removesuffix(SUFFIX)
    return json.loads(json.loads(raw))


def tree_digest(path: Path) -> str:
    digest = hashlib.sha256()
    for entry in sorted(p for p in path.rglob("*") if p.is_file()):
        digest.update(str(entry.relative_to(path)).encode() + b"\0" + entry.read_bytes() + b"\0")
    return digest.hexdigest()


def refusal(extra: str = "", *, document: str | None = None) -> svg_safe.FigureProblem:
    with pytest.raises(svg_safe.FigureProblem) as problem:
        svg_safe.check_svg((document if document is not None else SVG % extra).encode())
    return problem.value


def root(attributes: str, body: str = "") -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" {attributes}>{body}</svg>'


# -- the SVG check ---------------------------------------------------------------------------


def test_the_base_drawing_passes() -> None:
    assert svg_safe.check_svg((SVG % "").encode()) == svg_safe.Drawing(200, 100)


@pytest.mark.parametrize("path", sorted(BC_FIGURES.glob("*.svg")), ids=lambda p: p.name)
def test_every_bc_pilot_drawing_passes_unchanged(path: Path) -> None:
    data = svg_safe.read_figure(BC_FIGURES.parent, f"figures/{path.name}")
    assert data == path.read_bytes()
    drawing = svg_safe.check_svg(data, path.name)
    assert drawing.width > 0 and drawing.height > 0


@pytest.mark.parametrize("path", sorted((FIGURE / "figures").glob("*.svg")), ids=lambda p: p.name)
def test_every_fixture_drawing_passes(path: Path) -> None:
    svg_safe.check_svg(svg_safe.read_figure(FIGURE, f"figures/{path.name}"), path.name)


@pytest.mark.parametrize(
    "extra",
    [
        '<path d=""/>',
        '<path d="M0,0L10,10z"/>',
        '<path d="m1 2 3 4 5 6"/>',
        '<path d="M 1 2 A 5 5 0 1 0 9 9 Z m 1 1 l 2 2"/>',
        '<path d="M1 2a5 5 0 10 9 9"/>',
        '<path d="M1.5.5h2v-3c1 2 3 4 5 6s1 2 3 4q1 2 3 4t5 6"/>',
        '<circle cx="-5" cy="5" r="0"/>',
        '<rect width="1" height="1" transform="rotate(45) translate(1,2) scale(2)"/>',
        '<rect width="1" height="1" transform="rotate(30 5 5),skewX(10)"/>',
        '<rect width="1" height="1" transform="matrix(1 0 0 1 0 0)"/>',
    ],
)
def test_well_formed_geometry_passes(extra: str) -> None:
    svg_safe.check_svg((SVG % extra).encode())


# Each case and the reason it is refused, so a case cannot pass for some earlier reason.
@pytest.mark.parametrize(
    "extra, reason",
    [
        ("<script>alert(1)</script>", "<script> is not an allowed element"),
        ('<rect width="1" height="1" onload="alert(1)"/>', "the attribute 'onload'"),
        ('<rect width="1" height="1" onclick="x()"/>', "the attribute 'onclick'"),
        ('<a href="https://example.invalid/"><rect width="1" height="1"/></a>',
         "<a> is not an allowed element"),
        ('<rect width="1" height="1" href="https://example.invalid/x.svg"/>',
         "<rect> has the attribute 'href', which is not allowed"),
        ('<image href="pic.png" width="10" height="10"/>', "<image> is not an allowed element"),
        ('<use href="#plot"/>', "<use> is not an allowed element"),
        ('<foreignObject width="10" height="10"/>', "<foreignObject> is not an allowed element"),
        ('<animate attributeName="x" to="5"/>', "<animate> is not an allowed element"),
        ('<set attributeName="x" to="5"/>', "<set> is not an allowed element"),
        ("<style>rect { fill: red }</style>", "<style> is not an allowed element"),
        ('<rect width="1" height="1" style="fill:red"/>', "the attribute 'style'"),
        ("<font><glyph/></font>", "<font> is not an allowed element"),
        ('<rect width="1" height="1" fill="#ff0000"/>', "<rect fill>='#ff0000': paint is"),
        ('<rect width="1" height="1" fill="#123456"/>', "<rect fill>='#123456': paint is"),
        ('<rect width="1" height="1" fill="red"/>', "<rect fill>='red': paint is"),
        ('<rect width="1" height="1" fill="currentColor"/>',
         "<rect fill>='currentColor': paint is"),
        ('<rect width="1" height="1" stroke="#808081"/>', "<rect stroke>='#808081': paint is"),
        ('<rect width="1" height="1" fill="url(https://example.invalid/p.svg#a)"/>',
         "<rect fill>='url(https://example.invalid/p.svg#a)': paint is"),
        ('<rect width="1" height="1" fill="url(other.svg#hatch)"/>',
         "<rect fill>='url(other.svg#hatch)': paint is"),
        ('<rect width="1" height="1" fill="url(#missing)"/>',
         "url(#missing) does not name a <pattern>"),
        ('<rect width="1" height="1" fill="url(#plot)"/>', "url(#plot) does not name a <pattern>"),
        ('<g clip-path="url(#hatch)"/>', "url(#hatch) does not name a <clipPath>"),
        ('<g mask="url(#plot)"/>', "<g> has the attribute 'mask'"),
        ('<g filter="url(#plot)"/>', "<g> has the attribute 'filter'"),
        ('<text font-family="Comic Sans">x</text>',
         "<text font-family>='Comic Sans' is not one of"),
        ('<text x="1" y="1" font-family="url(x)">x</text>',
         "<text font-family>='url(x)' is not one"),
        ('<rect width="1" height="1" data-x="url(evil)"/>',
         "<rect data-x>='url(evil)' is not a token"),
        ('<rect width="1" height="1" data-x="a b"/>', "<rect data-x>='a b' is not a token"),
        ('<rect width="1" height="1" data-x="javascript:x"/>',
         "<rect data-x>='javascript:x' is not a token"),
        ('<rect width="calc(1px)" height="1"/>', "<rect width>='calc(1px)' is not a plain number"),
        ('<rect width="1" height="1" transform="url(#plot)"/>',
         "<rect transform>='url(#plot)' is not a list of transform functions"),
        ('<path d="M0 0 L 1 1 url(#x)"/>', "<path d> gives L an incomplete or malformed set"),
        ('<rect width="1" height="1">text</rect>', "<rect> holds text"),
        ('<svg width="1" height="1" viewBox="0 0 1 1"/>', "a nested <svg> is not allowed"),
        ('<rect id="plot" width="1" height="1"/>', "the id 'plot' is used twice"),
        ('<rect width="1" height="1" opacity="2"/>', "<rect opacity>='2' is not between 0 and 1"),
        ('<rect width="1" height="1" role="button"/>', "<rect> has the attribute 'role'"),
        # Malformed geometry (ADR 0008 section 2): path grammar, transform arity, sizes.
        ('<path d="M 10"/>', "<path d> gives M an incomplete or malformed set of 2 numbers"),
        ('<path d="M 1 2 3"/>', "<path d> gives M an incomplete or malformed set of 2 numbers"),
        ('<path d="M 1 2 C 1 2 3 4 5"/>', "<path d> gives C an incomplete or malformed set of 6"),
        ('<path d="M 1 2 L"/>', "<path d> gives L no numbers"),
        ('<path d="L 1 2"/>', "<path d> does not start with a moveto"),
        ('<path d="M 1 2 X 3 4"/>', "<path d> gives M an incomplete or malformed set"),
        ('<path d="M 1 2, L 3 4"/>', "<path d> has a comma after M's last numbers"),
        ('<path d="M 1 2 A -5 5 0 1 0 9 9"/>', "<path d> gives A a negative radius"),
        ('<path d="M 1 2 A 5 5 0 2 0 9 9"/>', "<path d> gives A an arc flag that is not 0 or 1"),
        ('<rect width="1" height="1" transform="rotate(1 2)"/>',
         "gives rotate 2 arguments, not 1 or 3"),
        ('<rect width="1" height="1" transform="matrix(1 0 0 1 0)"/>',
         "gives matrix 5 arguments, not 6"),
        ('<rect width="1" height="1" transform="translate(1 2 3)"/>',
         "gives translate 3 arguments, not 1 or 2"),
        ('<rect width="1" height="1" transform="skewX()"/>',
         "is not a list of transform functions"),
        ('<rect width="1" height="1" transform="scale(2),"/>',
         "is not a list of transform functions"),
        ('<circle cx="5" cy="5" r="-1"/>', "<circle r>='-1' is negative"),
        ('<ellipse cx="5" cy="5" rx="-2" ry="1"/>', "<ellipse rx>='-2' is negative"),
        ('<rect width="-1" height="1"/>', "<rect width>='-1' is negative"),
        ('<rect width="1" height="-1"/>', "<rect height>='-1' is negative"),
        ('<rect width="1" height="1" rx="-1"/>', "<rect rx>='-1' is negative"),
        ('<polyline points="0,0 1"/>', "<polyline points> has an odd count of numbers"),
        # Numbers that are not finite.
        ('<rect width="1e999" height="1"/>', "<rect width>='1e999' is not finite"),
        ('<line x1="0" y1="0" x2="1e400" y2="1"/>', "<line x2>='1e400' is not finite"),
        ('<path d="M 1e999 0"/>', "<path d> gives M a number that is not finite"),
        ('<rect width="1" height="1" transform="translate(1e999)"/>',
         "gives translate a number that is not finite"),
    ],
)
def test_unsafe_content_is_refused(extra: str, reason: str) -> None:
    problem = refusal(extra)
    assert problem.code == "figure.unsafe"
    assert reason in problem.detail


PLAIN = 'width="1" height="1" viewBox="0 0 1 1"'
DECLARED = "figure holds a DOCTYPE, entity, comment, CDATA section or processing instruction"


@pytest.mark.parametrize(
    "document, reason",
    [
        ("<!DOCTYPE svg>" + root(PLAIN), DECLARED),
        ('<!DOCTYPE svg [<!ENTITY a "b">]>' + root(PLAIN, "<text>&a;</text>"), DECLARED),
        # An external entity is refused before the parser could resolve it.
        ('<!DOCTYPE svg [<!ENTITY x SYSTEM "file:///etc/hostname">]>'
         + root(PLAIN, "<text>&x;</text>"), DECLARED),
        ('<!DOCTYPE svg SYSTEM "https://example.invalid/svg.dtd">' + root(PLAIN), DECLARED),
        (root(PLAIN, "<text>&a;</text>"), "figure is not well-formed XML: undefined entity"),
        ('<?xml version="1.0"?>' + root(PLAIN), DECLARED),
        (root(PLAIN, '<?xml-stylesheet href="x.css"?>'), DECLARED),
        (root(PLAIN, "<!-- a note -->"), DECLARED),
        (root(PLAIN, "<text><![CDATA[x]]></text>"), DECLARED),
        # The ruling allows no namespace but SVG's, so a declared XLink namespace is refused at
        # its declaration, before any xlink:href; an undeclared prefix is not well-formed.
        (root('xmlns:xlink="http://www.w3.org/1999/xlink" ' + PLAIN, '<use xlink:href="#a"/>'),
         "figure declares the foreign namespace 'http://www.w3.org/1999/xlink'"),
        (root('xmlns:xlink="http://www.w3.org/1999/xlink" ' + PLAIN,
              '<rect width="1" height="1" xlink:href="https://example.invalid/"/>'),
         "figure declares the foreign namespace 'http://www.w3.org/1999/xlink'"),
        (root(PLAIN, '<use xlink:href="#a"/>'), "figure is not well-formed XML: unbound prefix"),
        # A namespaced attribute needs no declaration in the xml: namespace, and is refused.
        (root(PLAIN + ' xml:base="https://example.invalid/"'),
         "<svg> has the namespaced attribute 'base'"),
        (root('xmlns:x="urn:x" ' + PLAIN, "<x:thing/>"),
         "figure declares the foreign namespace 'urn:x'"),
        ('<svg width="1" height="1" viewBox="0 0 1 1"/>', "<svg> is not in the SVG namespace"),
        ('<html xmlns="http://www.w3.org/2000/svg"/>', "<html> is not an allowed element"),
        ('<rect xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>',
         "the root is <rect>, not <svg>"),
        # One root only.
        (root(PLAIN) + root(PLAIN), "figure is not well-formed XML: junk after document element"),
        (root('width="1px" height="1" viewBox="0 0 1 1"'),
         "the root width='1px' is not a unitless positive number"),
        (root('width="1e999" height="1" viewBox="0 0 1e999 1"'),
         "the root width='1e999' is not a unitless positive number"),
        (root('width="Infinity" height="1" viewBox="0 0 1 1"'),
         "the root width='Infinity' is not a unitless positive number"),
        (root('width="1" height="NaN" viewBox="0 0 1 1"'),
         "the root height='NaN' is not a unitless positive number"),
        (root('width="10" height="10" viewBox="0 0 20 20"'),
         "the root viewBox='0 0 20 20' is not 0 0 width height"),
        (root('width="10" height="10" viewBox="0 0 10 1e999"'), "viewBox='1e999' is not finite"),
        (root('width="10" height="10"'), "the root has no viewBox"),
        (root('height="10" viewBox="0 0 10 10"'), "the root has no width"),
        ('<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10" viewBox="0 0 10 10">',
         "figure is not well-formed XML: no element found"),
    ],
)
def test_markup_beyond_plain_svg_is_refused(document: str, reason: str) -> None:
    problem = refusal(document=document)
    assert problem.code == "figure.unsafe"
    assert reason in problem.detail


@pytest.mark.parametrize("side", ["0", "4097", "100000", "9" * 400])
def test_root_size_out_of_bounds_is_a_size_problem(side: str) -> None:
    problem = refusal(document=root(f'width="{side}" height="10" viewBox="0 0 {side} 10"'))
    assert problem.code == "figure.size"
    assert f"the root width {side} is not in (0, 4096]" in problem.detail


def test_bytes_that_are_not_utf8_are_refused() -> None:
    data = (SVG % "<text>é</text>").encode("latin-1")
    with pytest.raises(svg_safe.FigureProblem, match="not UTF-8"):
        svg_safe.check_svg(data)


# -- the file --------------------------------------------------------------------------------


def make_plan_dir(tmp_path: Path) -> Path:
    source = tmp_path / "fx-figure"
    shutil.copytree(FIGURE, source)
    return source


def write_figure(source: Path, name: str, data: bytes) -> None:
    """Replace a figure's bytes and point every block that names it at the new digest."""
    (source / "figures" / name).write_bytes(data)
    plan = json.loads((source / "plan.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256(data).hexdigest()
    for module in plan["modules"]:
        for item in module["items"]:
            stems = [
                item["stem"],
                item.get("passage", []),
                *(part["stem"] for part in item.get("parts", [])),
            ]
            for stem in stems:
                for block in stem:
                    if block.get("src") == f"figures/{name}":
                        block["sha256"] = digest
    (source / "plan.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")


def compile_error(source: Path, tmp_path: Path) -> list[str]:
    output = tmp_path / "out"
    with pytest.raises(ValueError) as error:
        compile_plan(source, output)
    assert not output.exists()
    return str(error.value).splitlines()


def test_a_missing_file_is_named_with_its_item_and_block(tmp_path: Path) -> None:
    source = make_plan_dir(tmp_path)
    (source / "figures/graph-single.svg").unlink()
    (line,) = compile_error(source, tmp_path)
    assert line.startswith("figure.missing $/modules/0/items/0/stem/1/src: item fx-figure-m1-q01:")


def test_a_digest_mismatch_fails_loudly(tmp_path: Path) -> None:
    source = make_plan_dir(tmp_path)
    path = source / "figures/graph-single.svg"
    path.write_bytes(path.read_bytes().replace(b"y = f(x)", b"y = g(x)"))
    (line,) = compile_error(source, tmp_path)
    assert line.startswith(
        "figure.digest $/modules/0/items/0/stem/1/sha256: item fx-figure-m1-q01:"
    )


def test_the_digest_is_verified_before_the_content(tmp_path: Path) -> None:
    """ADR 0008 section 2: read once, verify the digest, then validate. Bytes that are not the
    named file are reported as such and never judged as a drawing."""
    source = make_plan_dir(tmp_path)
    (source / "figures/graph-single.svg").write_bytes((SVG % "<script>x()</script>").encode())
    (line,) = compile_error(source, tmp_path)
    assert line.startswith("figure.digest $/modules/0/items/0/stem/1/sha256")


def test_a_file_named_twice_is_read_and_validated_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = make_plan_dir(tmp_path)
    plan = json.loads((source / "plan.json").read_text(encoding="utf-8"))
    plan["modules"][0]["items"][1]["stem"].append(first_figure(plan))
    (source / "plan.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
    calls: list[tuple[str, str]] = []
    read, check = svg_safe.read_figure, svg_safe.check_svg

    def counted_read(root: Path, src: str) -> bytes:
        calls.append(("read", src))
        return read(root, src)

    def counted_check(data: bytes, src: str = "figure") -> svg_safe.Drawing:
        calls.append(("check", src))
        return check(data, src)

    monkeypatch.setattr(svg_safe, "read_figure", counted_read)
    monkeypatch.setattr(svg_safe, "check_svg", counted_check)
    _, _, figures = package_with_figures(source)
    single = "figures/graph-single.svg"
    assert calls.count(("read", single)) == 1 and calls.count(("check", single)) == 1
    assert calls.index(("read", single)) < calls.index(("check", single))
    assert figures[single] == (source / single).read_bytes()


def test_an_oversize_file_is_refused(tmp_path: Path) -> None:
    source = make_plan_dir(tmp_path)
    padding = "<desc>" + "x" * svg_safe.MAX_BYTES + "</desc>"
    write_figure(source, "graph-single.svg", (SVG % padding).encode())
    (line,) = compile_error(source, tmp_path)
    assert line.startswith("figure.size $/modules/0/items/0/stem/1/src")


def test_a_file_at_the_cap_is_accepted(tmp_path: Path) -> None:
    source = make_plan_dir(tmp_path)
    base = (SVG % "<desc></desc>").encode()
    data = base.replace(b"<desc>", b"<desc>" + b"x" * (svg_safe.MAX_BYTES - len(base)))
    assert len(data) == svg_safe.MAX_BYTES
    write_figure(source, "graph-single.svg", data)
    compile_plan(source, tmp_path / "out")


def test_a_symlinked_file_is_refused(tmp_path: Path) -> None:
    source = make_plan_dir(tmp_path)
    target = tmp_path / "elsewhere.svg"
    shutil.move(source / "figures/graph-single.svg", target)
    os.symlink(target, source / "figures/graph-single.svg")
    (line,) = compile_error(source, tmp_path)
    assert line.startswith("figure.unsafe $/modules/0/items/0/stem/1/src")
    assert "symbolic link" in line


def test_a_symlinked_figures_directory_is_refused(tmp_path: Path) -> None:
    source = make_plan_dir(tmp_path)
    shutil.move(source / "figures", tmp_path / "real-figures")
    os.symlink(tmp_path / "real-figures", source / "figures")
    lines = compile_error(source, tmp_path)
    assert lines and all(line.startswith("figure.unsafe") for line in lines)


def test_a_directory_in_place_of_the_file_is_refused(tmp_path: Path) -> None:
    source = make_plan_dir(tmp_path)
    (source / "figures/graph-single.svg").unlink()
    (source / "figures/graph-single.svg").mkdir()
    (line,) = compile_error(source, tmp_path)
    assert line.startswith("figure.unsafe $/modules/0/items/0/stem/1/src")


@pytest.mark.parametrize(
    "extra", ["<script>x()</script>", '<rect width="1" height="1" fill="#f00"/>']
)
def test_unsafe_bytes_with_a_matching_digest_are_refused(tmp_path: Path, extra: str) -> None:
    source = make_plan_dir(tmp_path)
    write_figure(source, "graph-panels.svg", (SVG % extra).encode())
    (line,) = compile_error(source, tmp_path)
    assert line.startswith("figure.unsafe $/modules/0/items/1/stem/0/src: item fx-figure-m1-q02:")


def test_a_figure_in_a_written_part_is_checked(tmp_path: Path) -> None:
    source = make_plan_dir(tmp_path)
    (source / "figures/part-velocity.svg").unlink()
    (line,) = compile_error(source, tmp_path)
    assert line.startswith("figure.missing $/modules/1/items/0/parts/0/stem/1/src")


def test_a_figure_in_a_passage_is_checked_and_packaged(tmp_path: Path) -> None:
    """#373's passage holds blocks like a stem, so a figure there is checked and listed too."""
    source = make_plan_dir(tmp_path)
    plan = json.loads((source / "plan.json").read_text(encoding="utf-8"))
    item = plan["modules"][0]["items"][0]
    item["passage"] = [item["stem"].pop(1)]
    (source / "plan.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
    output = tmp_path / "out"
    compile_plan(source, output)
    manifest = read_script(output / "plan.js")["payload"]
    assert "figures/graph-single.svg" in manifest["figures"]
    questions = read_script(output / "questions/m1.js")["payload"]
    assert questions["items"][0]["passage"] == item["passage"]
    (source / "figures/graph-single.svg").unlink()
    (line,) = compile_error(source, tmp_path / "again")
    assert line.startswith("figure.missing $/modules/0/items/0/passage/0/src")


# -- the block in the plan -------------------------------------------------------------------


def figure_plan() -> dict:
    return json.loads((FIGURE / "plan.json").read_text(encoding="utf-8"))


def first_figure(plan: dict) -> dict:
    return plan["modules"][0]["items"][0]["stem"][1]


@pytest.mark.parametrize(
    "field, value",
    [
        ("alt", " "),
        ("alt", "Two\nlines"),
        ("alt", "A point at \\(0, 1\\)"),
        ("long_description", "   "),
        ("long_description", "One.\n\nTwo."),
        ("long_description", "One.\n"),
        ("long_description", "The value \\[f(4)\\] is shown."),
        ("long_description", "Tab\tinside"),
        ("caption", " \t"),
        ("caption", "Figure \\(1\\)"),
    ],
)
def test_figure_text_must_be_plain_and_not_blank(field: str, value: str) -> None:
    plan = figure_plan()
    first_figure(plan)[field] = value
    assert [code for code, path, _ in validate_plan(plan)] == ["figure.text"]
    (_, path, message) = validate_plan(plan)[0]
    assert path == f"$/modules/0/items/0/stem/1/{field}"
    assert message.startswith(f"item fx-figure-m1-q01: {field} ")


@pytest.mark.parametrize("field", ["alt", "long_description", "src", "sha256", "type"])
def test_a_figure_without_a_required_field_is_refused(field: str) -> None:
    plan = figure_plan()
    del first_figure(plan)[field]
    assert "schema.invalid" in {code for code, _, _ in validate_plan(plan)}


@pytest.mark.parametrize(
    "field, value",
    [
        ("alt", ""),
        ("alt", "a" * 301),
        ("long_description", "a" * 4001),
        ("caption", ""),
        ("caption", "a" * 201),
        ("src", "figures/../plan.json"),
        ("src", "figures/Graph.svg"),
        ("src", "figures/graph.png"),
        ("src", "graph.svg"),
        ("src", "figures/graph.svg\n"),
        ("src", "https://example.invalid/figures/a.svg"),
        ("src", "data:image/svg+xml,<svg/>"),
        ("sha256", "A" * 64),
        ("sha256", "a" * 63),
        ("sha256", "a" * 64 + "\n"),
        ("width", 300),
        ("panels", []),
        ("inline", "<svg/>"),
    ],
)
def test_a_figure_block_is_closed(field: str, value: object) -> None:
    plan = figure_plan()
    first_figure(plan)[field] = value
    assert "schema.invalid" in {code for code, _, _ in validate_plan(plan)}


def test_figure_text_lengths_at_their_limits_are_accepted() -> None:
    plan = figure_plan()
    block = first_figure(plan)
    block.update(alt="a" * 300, long_description="b" * 4000, caption="c" * 200)
    assert validate_plan(plan) == []


@pytest.mark.parametrize(
    "where",
    [
        ("modules", 0, "items", 0, "options", 0),
        ("modules", 0, "directions", 0),
    ],
)
def test_a_figure_outside_a_stem_is_refused(where: tuple) -> None:
    """An option or a direction is a string: a figure block there is refused at its place."""
    plan = figure_plan()
    container = plan
    for key in where[:-1]:
        container = container[key]
    container[where[-1]] = first_figure(figure_plan())
    path = "$/" + "/".join(map(str, where))
    assert ("schema.invalid", path) in {(code, at) for code, at, _ in validate_plan(plan)}


@pytest.mark.parametrize(
    "src",
    [
        "data:image/svg+xml,%3Csvg%2F%3E",
        "blob:https://example.invalid/0f1e2d3c",
        "https://example.invalid/graph.svg",
        "figures/../plan.svg",
        "figures/Graph.svg",
        "graph.svg",
    ],
)
def test_a_src_that_is_not_a_figures_file_is_refused(src: str, tmp_path: Path) -> None:
    """ADR 0008 section 1: never a data:, blob: or other URL; only figures/<name>.svg."""
    plan = figure_plan()
    first_figure(plan)["src"] = src
    assert ("schema.invalid", "$/modules/0/items/0/stem/1/src") in {
        (code, at) for code, at, _ in validate_plan(plan)
    }
    with pytest.raises(svg_safe.FigureProblem, match="is not figures/<name>.svg"):
        svg_safe.read_figure(FIGURE, src)


@pytest.mark.parametrize("field", ["rationale", "criterion"])
def test_a_figure_in_a_worked_answer_or_criterion_is_refused(tmp_path: Path, field: str) -> None:
    """The worked answer (`rationale`) and a rubric criterion are plain strings."""
    source = make_plan_dir(tmp_path)
    keys = json.loads((source / "keys/m2.json").read_text(encoding="utf-8"))
    answer = keys["fx-figure-m2-q01"]
    if field == "rationale":
        answer["rationale"] = first_figure(figure_plan())
        prefix = "schema.invalid keys.m2/fx-figure-m2-q01/rationale"
    else:
        answer["scoring"]["criteria"][0]["text"] = first_figure(figure_plan())
        prefix = "schema.invalid keys.m2/fx-figure-m2-q01/scoring/criteria/0/text"
    (source / "keys/m2.json").write_text(json.dumps(keys), encoding="utf-8")
    lines = compile_error(source, tmp_path)
    assert any(line.startswith(prefix) for line in lines), lines


# -- compile, the inventory and the hashes ---------------------------------------------------


def test_the_fixture_compiles_with_its_inventory_and_exact_bytes(tmp_path: Path) -> None:
    output = tmp_path / "out"
    plan_hash = compile_plan(FIGURE, output)
    manifest = read_script(output / "plan.js")["payload"]
    names = sorted(p.name for p in (FIGURE / "figures").glob("*.svg"))
    assert list(manifest["figures"]) == [f"figures/{name}" for name in names]
    for src, digest in manifest["figures"].items():
        data = (FIGURE / src).read_bytes()
        assert (output / src).read_bytes() == data
        assert hashlib.sha256(data).hexdigest() == digest
    # The blocks reach the question asset as authored.
    plan = figure_plan()
    questions = read_script(output / "questions/m1.js")["payload"]
    assert questions["items"] == plan["modules"][0]["items"]
    assert manifest["plan_hash"] == plan_hash
    # Recompiling over a prior package with figures replaces it.
    assert compile_plan(FIGURE, output) == plan_hash


def test_the_inventory_is_covered_by_the_manifest_hash(tmp_path: Path) -> None:
    manifest, _, figures = package_with_figures(FIGURE)
    body = {key: value for key, value in manifest.items() if key != "manifest_hash"}
    from apcy.package import sha256_hex

    assert sha256_hex(body) == manifest["manifest_hash"]
    assert set(figures) == set(manifest["figures"])


def test_changed_figure_bytes_change_the_plan_hash(tmp_path: Path) -> None:
    source = make_plan_dir(tmp_path)
    before = compile_plan(source, tmp_path / "before")
    path = source / "figures/part-velocity.svg"
    write_figure(source, "part-velocity.svg", path.read_bytes().replace(b"#111111", b"#222222"))
    after = compile_plan(source, tmp_path / "after")
    assert before != after


@pytest.mark.parametrize("field", ["alt", "long_description", "caption"])
def test_changed_figure_text_changes_the_plan_hash(tmp_path: Path, field: str) -> None:
    source = make_plan_dir(tmp_path)
    before = compile_plan(source, tmp_path / "before")
    plan = json.loads((source / "plan.json").read_text(encoding="utf-8"))
    first_figure(plan)[field] += " Edited."
    (source / "plan.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
    assert compile_plan(source, tmp_path / "after") != before


def test_a_figure_on_a_hidden_branch_is_checked_and_hashed(tmp_path: Path) -> None:
    """A route alternative a student may never see is still checked, packaged and hashed."""
    source = tmp_path / "fx-branch"
    shutil.copytree(BRANCH, source)
    (source / "figures").mkdir()
    data = (FIGURE / "figures/graph-single.svg").read_bytes()
    (source / "figures/graph-single.svg").write_bytes(data)
    plan = json.loads((source / "plan.json").read_text(encoding="utf-8"))
    upper = next(module for module in plan["modules"] if module["id"] == "r2-upper")
    block = {**first_figure(figure_plan())}
    upper["items"][0]["stem"].append(block)
    (source / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    first = compile_plan(source, tmp_path / "first")
    manifest = read_script(tmp_path / "first/plan.js")["payload"]
    assert manifest["figures"] == {"figures/graph-single.svg": hashlib.sha256(data).hexdigest()}
    assert first != PINNED["fx-branch"][0]
    (source / "figures/graph-single.svg").write_bytes(data + b"\n")
    with pytest.raises(ValueError, match="figure.digest"):
        compile_plan(source, tmp_path / "second")


def test_an_extra_file_beside_the_inventory_is_not_overwritten(tmp_path: Path) -> None:
    output = tmp_path / "out"
    compile_plan(FIGURE, output)
    (output / "figures/stray.svg").write_text("<svg/>")
    with pytest.raises(ValueError, match="outside a prior compiled package"):
        compile_plan(FIGURE, output)


@pytest.mark.parametrize("form", sorted(PINNED))
def test_existing_fixtures_compile_byte_identical_and_without_figures(
    tmp_path: Path, form: str
) -> None:
    output = tmp_path / form
    source = ROOT / "exams/fixtures" / form
    if form == "fx-bc-frq":
        # #495 added optional scoring examples to one answer. Compare today's complete
        # package with the browser fixture, then reproduce the original no-feedback pin.
        compile_plan(source, output)
        assert tree_digest(output) == tree_digest(ROOT / "app/e2e/fixtures/plans" / form)
        source = shutil.copytree(source, tmp_path / "legacy")
        key = source / "keys/frq-a.json"
        answers = json.loads(key.read_text(encoding="utf-8"))
        feedback = answers["fx-bc-frq-frq-a-q01"]["scoring"].pop("feedback")
        assert feedback["version"] == 1
        key.write_text(json.dumps(answers), encoding="utf-8")
        output = tmp_path / "original"
    plan_hash = compile_plan(source, output)
    manifest = read_script(output / "plan.js")["payload"]
    assert (plan_hash, manifest["manifest_hash"], tree_digest(output)) == PINNED[form]
    assert "figures" not in manifest and not (output / "figures").exists()
