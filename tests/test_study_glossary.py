import re
import shutil
from pathlib import Path

import pytest
import yaml
from apcy.study import _link_errors, parse_guide
from apcy.study_glossary import (
    collect,
    framework_terms,
    guide_occurrences,
    normalize,
    render_glossary,
    sort_key,
    split_sentences,
    unwrap,
)

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY = ROOT / "study/glossary.md"
ENTRY = re.compile(r"^- (\*\*.+?\*\*|`.+?`): ")
LINK = re.compile(r"\]\((guides/unit-\d+\.md)#([^)\s]+)\)")


def make_repo(tmp_path: Path, guides: dict[int, str], terms: dict[int, list[str]]) -> Path:
    for unit, unit_terms in terms.items():
        framework = tmp_path / "specs/framework"
        framework.mkdir(parents=True, exist_ok=True)
        data = {
            "unit": {"id": str(unit)},
            "topics": [
                {
                    "id": f"{unit}.1",
                    "learning_objectives": [
                        {
                            "id": f"{unit}.1.A",
                            "essential_knowledge": [{"id": f"{unit}.1.A.1", "terms": unit_terms}],
                        }
                    ],
                }
            ],
        }
        (framework / f"unit-{unit}.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
    for unit, body in guides.items():
        path = tmp_path / f"study/guides/unit-{unit}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    return tmp_path


def test_framework_terms_constructor_failure_has_exact_line(tmp_path: Path) -> None:
    from apcy.yamlio import LoadError

    framework = tmp_path / "specs/framework"
    framework.mkdir(parents=True)
    path = framework / "unit-1.yaml"
    path.write_text('unit: 1\ntopics: []\nterms: [!!float ""]\n', encoding="utf-8")
    with pytest.raises(LoadError, match=rf"{path}:3: YAML error:"):
        framework_terms(tmp_path)


def guide(unit: int, key_terms: str, heading: str = "Where it starts") -> str:
    return (
        f"---\nunit: {unit}\ntitle: T\ntopics: []\n---\n\n"
        f"# Unit {unit} · Sample [coverage: LO-{unit}.1.A]\n\n"
        f"## {unit}.1 First topic [coverage: LO-{unit}.1.A]\n\n"
        f"### {heading} [coverage: LO-{unit}.1.A]\n\n"
        "Some teaching text.\n\n"
        "**Key terms**\n\n"
        f"{key_terms}\n"
    )


def entries(output: str) -> dict[str, str]:
    found = {}
    for line in output.splitlines():
        match = ENTRY.match(line)
        if match:
            found[match.group(1)] = line
    return found


# --- the committed glossary ------------------------------------------------------------


def test_committed_glossary_is_current() -> None:
    assert GLOSSARY.read_text(encoding="utf-8") == render_glossary(ROOT)


def test_repository_has_no_conflicts_and_full_coverage() -> None:
    found, units = collect(ROOT)  # raises on any conflict or uncovered framework term
    assert sorted(units, key=int) == ["1", "2", "3", "4", "5"]
    for unit in units:
        assert (ROOT / f"study/guides/unit-{unit}.md").is_file()
    assert len(found) > 700


def test_every_framework_term_is_listed_in_the_glossary() -> None:
    names = {normalize(unwrap(name)) for name in entries(GLOSSARY.read_text("utf-8"))}
    missing = [
        term
        for terms in framework_terms(ROOT).values()
        for term in terms
        if normalize(term) not in names
    ]
    assert missing == []


def test_glossary_entries_are_alphabetical_and_unique() -> None:
    text = GLOSSARY.read_text(encoding="utf-8")
    names = list(entries(text))
    assert len(names) == len(re.findall(r"^- ", text, re.M))
    assert len({normalize(unwrap(name)) for name in names}) == len(names)
    assert names == sorted(names, key=sort_key)
    groups = re.findall(r"^## (.+)$", text, re.M)
    assert groups[0] == "Symbols and numbers"
    assert groups[1:] == sorted(groups[1:])
    for heading, block in zip(groups, re.split(r"^## .+$", text, flags=re.M)[1:]):
        for name in entries(block):
            first = unwrap(name)[0]
            expected = first.upper() if first.isascii() and first.isalpha() else None
            assert heading == (expected or "Symbols and numbers")


def test_glossary_links_resolve_with_the_repo_link_checker() -> None:
    parsed = parse_guide(GLOSSARY)
    assert parsed.errors == []
    assert _link_errors(parsed) == []
    slugs = {}
    for line in GLOSSARY.read_text(encoding="utf-8").splitlines():
        if not line.startswith("- "):
            continue
        links = LINK.findall(line)
        assert links, line
        for target, slug in links:
            if target not in slugs:
                slugs[target] = parse_guide(GLOSSARY.parent / target).slugs
            assert slug in slugs[target], (target, slug)


def test_every_key_terms_section_is_linked() -> None:
    text = GLOSSARY.read_text(encoding="utf-8")
    linked = set(LINK.findall(text))
    for unit in range(1, 6):
        path = ROOT / f"study/guides/unit-{unit}.md"
        for occurrence in guide_occurrences(path, str(unit)):
            assert (occurrence.location.guide, occurrence.location.slug) in linked


@pytest.mark.parametrize(
    ("abbreviation", "meanings"),
    [
        ("MAC", ["**Mandatory access control (MAC)**", "**media access control (MAC) address**"]),
        ("IP", ["**intellectual property (IP)**", "**Internet Protocol (IP) address**"]),
    ],
)
def test_shared_abbreviations_link_directly_to_every_meaning(
    abbreviation: str, meanings: list[str]
) -> None:
    found = entries(GLOSSARY.read_text(encoding="utf-8"))
    row = found[f"**{abbreviation}**"]
    assert row.startswith(f"- **{abbreviation}**: stands for more than one term. See ")
    for meaning in meanings:
        full = found[meaning]
        links = "; ".join(
            f"[{label}]({target})" for label, target in re.findall(r"\[([^]]+)\]\(([^)]+)\)", full)
        )
        assert links
        assert f"{meaning} ({links})" in row
        others = [other for other in meanings if other != meaning]
        assert f"**{abbreviation}** can also mean {', '.join(others)}." in full


# Words that make a definition lean on the sentence before it in the guide.
DANGLING = re.compile(r"^(?:It|Its|They|Their|This|These|That|Those|Such|Here|Then)\b")


def test_every_definition_opens_without_leaning_on_the_previous_sentence() -> None:
    leaning = sorted(
        {
            occurrence.definition
            for unit in range(1, 6)
            for occurrence in guide_occurrences(
                ROOT / f"study/guides/unit-{unit}.md", str(unit)
            )
            if DANGLING.match(occurrence.definition)
        }
    )
    assert leaning == []


@pytest.mark.parametrize(
    ("term", "context"),
    [
        ("**escalate privileges**", "lateral movement"),
        ("**taking action**", "stealing records"),
        ("**WPA3**", "WEP or the original WPA"),
        (
            "**Health Insurance Portability and Accountability Act of 1996**",
            "protected health information",
        ),
        ("`../../../../opt/loans/loans.csv`", "`/srv/catalog/static/covers/`"),
    ],
)
def test_glossary_explains_examples_without_the_guide(term: str, context: str) -> None:
    row = entries(GLOSSARY.read_text(encoding="utf-8"))[term]
    assert context in row.split(" ([Unit", 1)[0]


def test_seeded_conflict_in_a_copy_of_the_repository_fails(tmp_path: Path) -> None:
    shutil.copytree(ROOT / "study/guides", tmp_path / "study/guides")
    shutil.copytree(ROOT / "specs/framework", tmp_path / "specs/framework")
    assert render_glossary(tmp_path) == GLOSSARY.read_text(encoding="utf-8")
    path = tmp_path / "study/guides/unit-3.md"
    text = path.read_text(encoding="utf-8")
    seeded = text.replace(
        "A **firewall** filters traffic. **Malicious traffic**",
        "A **firewall** blocks every packet. **Malicious traffic**",
        1,
    )
    assert seeded != text
    path.write_text(seeded, encoding="utf-8")
    with pytest.raises(ValueError, match="conflicting definitions for 'firewall'") as error:
        render_glossary(tmp_path)
    assert "A **firewall** blocks every packet." in str(error.value)
    assert "A **firewall** filters traffic." in str(error.value)


# --- extraction rules ----------------------------------------------------------------


def test_multiple_terms_per_bullet_each_get_their_sentence(tmp_path: Path) -> None:
    body = guide(
        1,
        "- A **lock** secures a door. A **fence** marks a boundary.\n"
        "  It can be climbed. **Ingress** means entry and **egress** means exit.\n",
    )
    root = make_repo(tmp_path, {1: body}, {1: ["lock", "fence", "ingress", "egress"]})
    found = entries(render_glossary(root))
    assert found["**lock**"].startswith("- **lock**: A **lock** secures a door. (")
    assert found["**fence**"].startswith("- **fence**: A **fence** marks a boundary. (")
    both = "**Ingress** means entry and **egress** means exit."
    assert both in found["**ingress**"] and both in found["**egress**"]
    assert "It can be climbed." not in render_glossary(root)


def test_alias_terms_and_parenthesized_abbreviations(tmp_path: Path) -> None:
    body = guide(
        1,
        "- **Defense in depth**, also called **layered defense**, mixes controls.\n"
        "- A **one-time password (OTP)** is a secret valid for one use.\n"
        "- An **electromagnetic (EM) signal** carries energy.\n",
    )
    terms = ["defense in depth", "layered defense", "OTP", "one-time password", "EM signal"]
    root = make_repo(tmp_path, {1: body}, {1: terms})
    output = render_glossary(root)
    found = entries(output)
    sentence = "**Defense in depth**, also called **layered defense**, mixes controls."
    assert sentence in found["**defense in depth**"]
    assert sentence in found["**layered defense**"]
    for alias, full in [
        ("OTP", "one-time password (OTP)"),
        ("one-time password", "one-time password (OTP)"),
        ("EM signal", "electromagnetic (EM) signal"),
        ("electromagnetic signal", "electromagnetic (EM) signal"),
    ]:
        row = found[f"**{alias}**"]
        assert row.startswith(f"- **{alias}**: see **{full}**. (")
        assert LINK.findall(row) == LINK.findall(found[f"**{full}**"]) != []


def test_conflicting_abbreviation_cannot_hide_behind_an_alias(tmp_path: Path) -> None:
    body = guide(
        1,
        "- A **wireless access point (WAP)** links wireless devices to a network.\n"
        "- A **WAP** cannot connect wireless devices.\n",
    )
    root = make_repo(tmp_path, {1: body}, {1: ["WAP", "wireless access point (WAP)"]})
    with pytest.raises(ValueError, match="conflicting definitions for 'wap'"):
        render_glossary(root)


TWO_MACS = (
    "- **Mandatory access control (MAC)** enforces assigned security levels.\n"
    "- A **media access control (MAC) address** identifies an interface on a local link.\n"
)


def test_an_abbreviation_with_two_spelled_out_meanings_lists_both(tmp_path: Path) -> None:
    root = make_repo(tmp_path, {1: guide(1, TWO_MACS)}, {1: ["MAC", "MAC address"]})
    found = entries(render_glossary(root))
    mandatory = "**Mandatory access control (MAC)**"
    media = "**media access control (MAC) address**"
    link = LINK.findall(found[mandatory])
    assert link == LINK.findall(found[media]) != []
    target = f"[Unit 1, 1.1 · Where it starts](guides/unit-1.md#{link[0][1]})"
    assert found["**MAC**"] == (
        f"- **MAC**: stands for more than one term. See {mandatory} ({target}); {media} ({target})."
    )
    assert found[mandatory].endswith(f"**MAC** can also mean {media}.")
    assert found[media].endswith(f"**MAC** can also mean {mandatory}.")
    assert found["**MAC address**"].startswith(f"- **MAC address**: see {media}. (")


def test_a_shared_abbreviation_defined_on_its_own_still_conflicts(tmp_path: Path) -> None:
    body = guide(1, TWO_MACS + "- A **MAC** is a message authentication code.\n")
    root = make_repo(tmp_path, {1: body}, {1: ["MAC"]})
    with pytest.raises(ValueError, match="conflicting definitions for 'mac'") as error:
        render_glossary(root)
    for sentence in ["enforces assigned", "identifies an interface", "message authentication"]:
        assert sentence in str(error.value)


def test_a_shared_spelled_out_name_still_conflicts(tmp_path: Path) -> None:
    body = guide(
        1,
        "- A **one-time password (OTP)** is a secret valid for one use.\n"
        "- A **one-time password (OTPW)** is a list of numbered secrets.\n",
    )
    root = make_repo(tmp_path, {1: body}, {1: ["OTP"]})
    with pytest.raises(ValueError, match="conflicting definitions for 'one-time password'"):
        render_glossary(root)


def test_one_expansion_shared_by_several_terms_is_a_plain_cross_reference(
    tmp_path: Path,
) -> None:
    body = guide(
        1,
        "- An **electromagnetic (EM) signal** carries energy.\n"
        "- **Electromagnetic (EM) noise** obscures a signal.\n",
    )
    root = make_repo(tmp_path, {1: body}, {1: ["EM signal", "EM noise"]})
    found = entries(render_glossary(root))
    assert found["**EM**"].startswith(
        "- **EM**: see **Electromagnetic (EM) noise**, **electromagnetic (EM) signal**. ("
    )
    assert "can also mean" not in found["**electromagnetic (EM) signal**"]


def test_tables_row_labels_and_run_in_labels(tmp_path: Path) -> None:
    body = guide(
        2,
        "| Key term | Feeling |\n"
        "| --- | --- |\n"
        "| **Scarcity** emphasizes **limited availability**, a shortage. | I might miss out. |\n"
        "\n"
        "| Decision | What changes? |\n"
        "| --- | --- |\n"
        "| **Avoid** | **Risk avoidance** ends the activity. The **mission** limits it. |\n"
        "| Rating | **Likely.** A motivated group can use the form. |\n",
    )
    terms = ["scarcity", "limited availability", "avoid", "risk avoidance", "mission"]
    root = make_repo(tmp_path, {2: body}, {2: terms})
    found = entries(render_glossary(root))
    assert "**Scarcity** emphasizes **limited availability**, a shortage." in found["**scarcity**"]
    assert found["**avoid**"].startswith("- **avoid**: **Risk avoidance** ends the activity. (")
    assert found["**mission**"].startswith("- **mission**: The **mission** limits it. (")
    assert not any("likely" in name.lower() for name in found)
    assert not any("key term" in name.lower() for name in found)


def test_list_extent_stops_at_bold_labels_and_skips_prose(tmp_path: Path) -> None:
    body = guide(
        1,
        "- A **segment** is one part.\n\n"
        "**Course rule.** Use the **statement grouping** the question names.\n\n"
        "- The **human layer** concerns people.\n\n"
        "**Worked example · Count them**\n\n"
        "- A **router** forwards packets.\n\n"
        "### Later [coverage: LO-1.1.A]\n\n"
        "- A **switch** connects devices.\n",
    )
    root = make_repo(tmp_path, {1: body}, {1: ["segment", "human layer"]})
    found = entries(render_glossary(root))
    assert set(found) == {"**segment**", "**human layer**"}


def test_code_span_terms_and_sentence_splitting() -> None:
    text = "**HTTP GET** requests a resource. `../` indicates a parent. `a. B` is one code span."
    assert split_sentences(text) == [
        "**HTTP GET** requests a resource.",
        "`../` indicates a parent.",
        "`a. B` is one code span.",
    ]


def test_code_spans_are_terms(tmp_path: Path) -> None:
    body = guide(5, "- **HTTP GET** requests a resource. `../` indicates a parent directory.\n")
    root = make_repo(tmp_path, {5: body}, {5: ["HTTP GET", "../"]})
    found = entries(render_glossary(root))
    assert found["`../`"].startswith("- `../`: `../` indicates a parent directory. (")


def test_identical_definitions_merge_links_and_bold_does_not_count(tmp_path: Path) -> None:
    one = guide(1, "- A **firewall** filters traffic.\n", heading="Alpha")
    three = guide(3, "- A **firewall** filters **traffic**.\n", heading="Beta")
    root = make_repo(tmp_path, {1: one, 3: three}, {1: ["firewall"], 3: ["firewall", "traffic"]})
    line = entries(render_glossary(root))["**firewall**"]
    assert "(guides/unit-1.md#alpha-coverage-lo-11a)" in line
    assert "(guides/unit-3.md#beta-coverage-lo-31a)" in line
    assert "[Unit 1, 1.1 · Alpha]" in line and "[Unit 3, 3.1 · Beta]" in line


def test_conflicting_definitions_fail_and_name_every_location(tmp_path: Path) -> None:
    one = guide(1, "- A **firewall** filters traffic.\n")
    three = guide(3, "- A **Firewall** blocks traffic.\n- A **firewall** filters traffic.\n")
    root = make_repo(tmp_path, {1: one, 3: three}, {1: ["firewall"], 3: ["firewall"]})
    with pytest.raises(ValueError) as error:
        render_glossary(root)
    message = str(error.value)
    assert "conflicting definitions for 'firewall'" in message
    assert "unit-1.md" in message and "unit-3.md" in message
    assert "A **Firewall** blocks traffic." in message
    assert "A **firewall** filters traffic." in message


def test_conflict_inside_one_guide_fails(tmp_path: Path) -> None:
    body = guide(1, "- A **lock** secures a door.\n- A **lock** restricts passage.\n")
    root = make_repo(tmp_path, {1: body}, {1: ["lock"]})
    with pytest.raises(ValueError, match="conflicting definitions for 'lock'"):
        render_glossary(root)


def test_missing_framework_term_fails(tmp_path: Path) -> None:
    body = guide(1, "- A **lock** secures a door.\n")
    root = make_repo(tmp_path, {1: body}, {1: ["lock", "bollard"]})
    with pytest.raises(ValueError, match="framework terms missing .*: bollard"):
        render_glossary(root)


def test_term_in_another_units_guide_does_not_count(tmp_path: Path) -> None:
    one = guide(1, "- A **lock** secures a door.\n")
    two = guide(2, "- A **fence** marks a boundary.\n")
    root = make_repo(tmp_path, {1: one, 2: two}, {1: ["lock"], 2: ["fence", "lock"]})
    with pytest.raises(ValueError, match="unit-2.md: framework terms missing .*: lock"):
        render_glossary(root)


def test_missing_guide_fails(tmp_path: Path) -> None:
    root = make_repo(tmp_path, {1: guide(1, "- A **lock** secures a door.\n")}, {1: [], 2: []})
    with pytest.raises(ValueError, match="missing study guide for unit 2"):
        render_glossary(root)


def test_empty_key_terms_list_fails(tmp_path: Path) -> None:
    root = make_repo(tmp_path, {1: guide(1, "- Nothing bold here.\n")}, {1: []})
    with pytest.raises(ValueError, match="key-terms list has no terms"):
        render_glossary(root)


def test_links_inside_key_terms_fail(tmp_path: Path) -> None:
    body = guide(1, "- A **lock** secures a [door](other.md).\n")
    root = make_repo(tmp_path, {1: body}, {1: ["lock"]})
    with pytest.raises(ValueError, match="may not contain links"):
        render_glossary(root)


def test_output_is_alphabetical_with_symbol_group_first(tmp_path: Path) -> None:
    body = guide(
        1,
        "- **Zero day** names a new flaw. An **alert** is a warning. **/24** covers 256 values.\n"
        "- **beacon** announces a network. `--` marks a comment.\n",
    )
    root = make_repo(tmp_path, {1: body}, {1: []})
    output = render_glossary(root)
    assert list(entries(output)) == ["`--`", "**/24**", "**alert**", "**beacon**", "**Zero day**"]
    assert re.findall(r"^## (.+)$", output, re.M) == ["Symbols and numbers", "A", "B", "Z"]
