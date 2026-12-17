"""The seven print documents of one exam, built as pandoc ASTs from its exam package.

Student documents (the two section booklets and the answer sheet) read only the question part of
the package. Keys, explanations, alignment and scoring come from `answers` and appear only in the
four teacher documents.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from apcy.render import mono, score
from apcy.render import pandoc as pd
from apcy.render.layout import Layout

Node = pd.Node

DOCUMENTS = (
    "section-i",
    "section-ii",
    "answer-sheet",
    "answer-key",
    "explanations",
    "scoring-guidelines",
    "score-worksheet",
)
STUDENT_DOCUMENTS = ("section-i", "section-ii", "answer-sheet")
TITLES = {
    "section-i": "Section I: Multiple Choice",
    "section-ii": "Section II: Free Response",
    "answer-sheet": "Section I Answer Sheet",
    "answer-key": "Answer Key and Alignment",
    "explanations": "Section I Explanations",
    "scoring-guidelines": "Section II Scoring Guidelines",
    "score-worksheet": "Score Worksheet",
}
LETTERS = ("A", "B", "C", "D")
SHEET_ROWS_PER_COLUMN = 20
DOT = " · "
# Characters of 8.5 pt sans that fill a 140 mm column, counting cell padding.
TABLE_CAPACITY = 80


@dataclass
class Context:
    """Where each figure source was converted to, relative to the LaTeX working directory."""

    figures: dict[str, str] = field(default_factory=dict)


# ---------------------------------------------------------------------------- inline helpers


def plain_text(value: Any) -> str:
    """Inline text flattened to a string."""
    if isinstance(value, str):
        return value
    return "".join(
        run if isinstance(run, str) else run.get("em", run.get("code", "")) for run in value
    )


def _points(value: int) -> str:
    return f"{value} point" if value == 1 else f"{value} points"


def _range_label(first: int, last: int) -> str:
    return f"Question {first}" if first == last else f"Questions {first}\u2013{last}"


def part_label(part: dict[str, Any]) -> str:
    return f"Part {part['part']}" + (f"({part['sub']})" if part.get("sub") else "")


# ---------------------------------------------------------------------------- blocks


def convert(blocks: list[dict[str, Any]], ctx: Context) -> list[Node]:
    out: list[Node] = []
    for block in blocks:
        kind = block["type"]
        if kind == "paragraph":
            out.append(pd.para(pd.inline(block["text"])))
        elif kind == "list":
            items = [pd.inline(item) for item in block["items"]]
            out.append(
                pd.ordered_list(items) if block["style"] == "ordered" else pd.bullet_list(items)
            )
        elif kind == "code":
            out.append(_code(block))
        elif kind == "log":
            if "caption" in block:
                out.append(pd.plain(pd.macro("apcycaption", pd.inline(block["caption"]))))
            out.append(_log(block))
        elif kind == "table":
            if "caption" in block:
                out.append(pd.plain(pd.macro("apcycaption", pd.inline(block["caption"]))))
            first = block.get("first_row", 1) if block.get("row_numbers") else None
            out.append(table(block["columns"], block["rows"], first_row=first))
        elif kind == "figure":
            if "caption" in block:
                out.append(pd.plain(pd.macro("apcycaption", pd.inline(block["caption"]))))
            out.append(pd.raw("\\apcyfigure{" + ctx.figures[block["src"]] + "}"))
        elif kind == "message":
            out.append(pd.raw("\\begin{apcymessage}"))
            for header in block["headers"]:
                out.append(
                    pd.plain(
                        pd.macro("apcymsgheader", pd.text(header["name"]), pd.text(header["value"]))
                    )
                )
            out.append(pd.raw("\\apcymsgbody"))
            out.extend(convert(block["body"], ctx))
            out.append(pd.raw("\\end{apcymessage}"))
        elif kind == "excerpt":
            out.append(pd.plain(pd.macro("begin", "apcyexcerpt", pd.text(block["title"]))))
            out.extend(convert(block["body"], ctx))
            out.append(pd.raw("\\end{apcyexcerpt}"))
        else:  # the schemas reject any other type before rendering starts
            raise ValueError(f"unknown block type {kind!r}")
    return out


def _code(block: dict[str, Any]) -> Node:
    if block.get("variant") == "terminal":
        label = "Terminal"
    else:
        label = "Code" + (f" ({block['lang']})" if block.get("lang") else "")
    lines = block["text"].split("\n")
    while len(lines) > 1 and lines[-1] == "":
        lines.pop()
    tex = ["\\apcymonobegin{" + label + "}"]
    for line in lines:
        segments = mono.wrap(line, mono.CODE_COLUMNS)
        tex.append("\\apcycodeline{" + mono.escape(segments[0]) + "}")
        tex.extend("\\apcycodecont{" + mono.escape(segment) + "}" for segment in segments[1:])
    tex.append("\\apcymonoend")
    return pd.raw("\n".join(tex))


def _log(block: dict[str, Any]) -> Node:
    tex = ["\\apcymonobegin{" + ("" if "caption" in block else "Log") + "}"]
    for row in block["rows"]:
        segments = mono.wrap(row["text"], mono.LOG_COLUMNS)
        tex.append(f"\\apcylogrow{{{row['n']}}}{{{mono.escape(segments[0])}}}")
        tex.extend("\\apcylogcont{" + mono.escape(segment) + "}" for segment in segments[1:])
    tex.append("\\apcymonoend")
    return pd.raw("\n".join(tex))


def _column_spec(columns: list[Any], rows: list[list[Any]], share: float) -> list[str]:
    """p-columns sized from their content, together `share` of the line width."""
    weights = []
    for index in range(len(columns)):
        cells = [plain_text(columns[index])] + [plain_text(row[index]) for row in rows]
        longest_word = max((len(word) for cell in cells for word in cell.split()), default=1)
        natural = max(len(cell) for cell in cells)
        weights.append(max(longest_word, min(natural, 28)) + 2)
    total = sum(weights)
    # A table with little in it stays narrow instead of spreading over the line.
    share *= min(1.0, total / TABLE_CAPACITY)
    ragged = ">{\\raggedright\\arraybackslash}"
    return [
        f"{ragged}p{{\\dimexpr{share * weight / total:.4f}\\linewidth-8pt\\relax}}"
        for weight in weights
    ]


def table(
    columns: list[Any],
    rows: list[list[Any]],
    *,
    first_row: int | None = None,
    share: float = 1.0,
) -> Node:
    """A real table: header row, rules, and printed row numbers when the record has them."""
    numbered = first_row is not None
    spec = _column_spec(columns, rows, share * (0.93 if numbered else 1.0))
    if numbered:
        spec.insert(0, "r")
    nodes: list[Node] = [pd.raw_inline("\\apcytablebegin{" + "".join(spec) + "}\n")]
    cells: list[list[Node]] = [pd.macro("apcyth", pd.inline(column)) for column in columns]
    if numbered:
        cells.insert(0, [pd.raw_inline("\\apcyth{Row}")])
    nodes.extend(_row(cells))
    nodes.append(pd.raw_inline("\\midrule\n"))
    for offset, row in enumerate(rows):
        cells = [pd.inline(cell) for cell in row]
        if numbered:
            cells.insert(0, [pd.raw_inline(f"\\apcyrownum{{{first_row + offset}}}")])
        nodes.extend(_row(cells))
    nodes.append(pd.raw_inline("\\apcytableend"))
    return pd.plain(nodes)


def _row(cells: list[list[Node]]) -> list[Node]:
    nodes: list[Node] = []
    for index, cell in enumerate(cells):
        if index:
            nodes.append(pd.raw_inline(" & "))
        nodes.extend(cell)
    nodes.append(pd.raw_inline(" \\\\\n"))
    return nodes


def _label(value: str) -> Node:
    return pd.plain(pd.macro("apcylabel", pd.text(value)))


def _heading(value: str) -> Node:
    return pd.plain(pd.macro("apcyheading", pd.text(value)))


def _tags(value: str) -> Node:
    return pd.plain(pd.macro("apcytags", pd.text(value)))


def _cover(package: dict[str, Any], doc: str, facts: list[tuple[str, str]]) -> list[Node]:
    out = [
        pd.raw("\\begin{apcycover}"),
        pd.plain(pd.macro("apcycovertitle", pd.text(package["title"]))),
        pd.plain(pd.macro("apcycoverdoc", pd.text(TITLES[doc]))),
    ]
    out.extend(
        pd.plain(pd.macro("apcyfact", pd.text(name), pd.text(value))) for name, value in facts
    )
    return out


# ---------------------------------------------------------------------------- Section I


def _question(question: dict[str, Any], ctx: Context) -> list[Node]:
    out = [pd.raw(f"\\apcyquestion{{{question['number']}}}{{%")]
    slot = question.get("stimulus")
    if isinstance(slot, dict) and "blocks" in slot:
        out.extend(convert(slot["blocks"], ctx))
    out.extend(convert(question["stem"], ctx))
    out.append(pd.raw("\\begin{apcyoptions}"))
    for letter in LETTERS:
        out.append(pd.raw(f"\\apcyoption{{{letter}}}"))
        out.extend(convert(question["options"][letter], ctx))
    out.append(pd.raw("\\end{apcyoptions}"))
    out.append(pd.raw("}"))
    return out


def _set(
    group: list[dict[str, Any]], stimulus: dict[str, Any], ctx: Context, breaks: frozenset[int]
) -> list[Node]:
    label = _range_label(group[0]["number"], group[-1]["number"])
    out = [pd.raw("\\apcyset{" + label + "}{%")]
    out.append(pd.plain(pd.macro("apcysethead", label, pd.text(stimulus["title"]))))
    out.extend(convert(stimulus["blocks"], ctx))
    out.append(pd.raw("\\apcysetfoot"))
    out.append(pd.raw("}{%"))
    out.extend(_question(group[0], ctx))
    out.append(pd.raw("}{%"))
    for question in group[1:]:
        if question["number"] in breaks:
            out.append(pd.raw("\\apcybreak"))
        out.extend(_question(question, ctx))
    out.append(pd.raw("}"))
    return out


def section_i(package: dict[str, Any], ctx: Context, layout: Layout) -> list[Node]:
    part = package["section1"]
    questions = part["questions"]
    out = _cover(
        package,
        "section-i",
        [
            ("Questions", str(len(questions))),
            ("Time", f"{part['minutes']} minutes"),
            ("Answers", "Mark each answer on the answer sheet."),
        ],
    )
    out.append(_label("Directions"))
    out.extend(convert(part["directions"], ctx))
    out.append(pd.raw("\\end{apcycover}"))
    stimuli = {stimulus["id"]: stimulus for stimulus in part["stimuli"]}
    index = 0
    while index < len(questions):
        question = questions[index]
        slot = question.get("stimulus")
        if question["number"] in layout.section1_breaks and index:
            out.append(pd.raw("\\apcybreak"))
        if isinstance(slot, dict) and "ref" in slot:
            end = index + 1
            while end < len(questions) and questions[end].get("stimulus") == slot:
                end += 1
            out.extend(
                _set(questions[index:end], stimuli[slot["ref"]], ctx, layout.section1_breaks)
            )
            index = end
        else:
            out.extend(_question(question, ctx))
            index += 1
    out.append(pd.raw("\\apcyend{End of Section I}"))
    return out


# ---------------------------------------------------------------------------- Section II


def section_ii(package: dict[str, Any], ctx: Context, layout: Layout) -> list[Node]:
    part = package["section2"]
    parts = part["parts"]
    total = sum(item["points"] for item in parts)
    out = _cover(
        package,
        "section-ii",
        [
            ("Parts", ", ".join(part_label(item).removeprefix("Part ") for item in parts)),
            ("Points", str(total)),
            ("Time", f"{part['minutes']} minutes"),
            ("Sources", str(len(part["sources"]))),
        ],
    )
    out.append(_label("Directions"))
    out.extend(convert(part["directions"], ctx))
    out.append(pd.raw("\\end{apcycover}"))
    out.append(_heading("Sources"))
    for index, source in enumerate(part["sources"]):
        if source["id"] in layout.section2_breaks and index:
            out.append(pd.raw("\\apcybreak"))
        out.append(pd.raw("\\apcykeep{%"))
        out.append(
            pd.plain(
                pd.macro("apcysubheading", pd.text(f"Source {source['id']}: {source['title']}"))
            )
        )
        out.extend(convert(source["blocks"], ctx))
        out.append(pd.raw("}"))
    for index, item in enumerate(parts):
        label = part_label(item)
        out.append(pd.raw("\\clearpage"))
        out.append(
            pd.plain(
                pd.macro(
                    "apcyparthead",
                    pd.text(label),
                    pd.text(f"{item['verb']}{DOT}{_points(item['points'])}"),
                )
            )
        )
        out.extend(convert(item["prompt"], ctx))
        closing = "End of Section II" if index == len(parts) - 1 else ""
        out.append(pd.raw(f"\\apcyresponse{{{label}}}{{{closing}}}"))
    return out


# ---------------------------------------------------------------------------- answer sheet


def answer_sheet(package: dict[str, Any], ctx: Context, layout: Layout) -> list[Node]:
    count = len(package["section1"]["questions"])
    out = [
        _heading(TITLES["answer-sheet"]),
        pd.raw("\\apcyfield{Name}{70mm}\\hspace{8mm}\\apcyfield{Date}{30mm}"),
        pd.para(
            pd.text(
                f"Fill in one circle for each of the {count} questions. If you change an answer, "
                "erase the first mark completely. Section II responses go in the Section II "
                "booklet."
            )
        ),
    ]
    columns = []
    for start in range(1, count + 1, SHEET_ROWS_PER_COLUMN):
        numbers = range(start, min(start + SHEET_ROWS_PER_COLUMN, count + 1))
        rows = "\\\\[1.8mm]\n".join(f"\\apcysheetrow{{{number}}}" for number in numbers)
        columns.append("\\begin{tabular}[t]{@{}l@{}}\n" + rows + "\n\\end{tabular}")
    out.append(
        pd.raw("\\par\\vskip3mm\\noindent " + "\\hfill\n".join(columns) + "\\hfill\\null\\par")
    )
    return out


# ---------------------------------------------------------------------------- answer key


def answer_key(package: dict[str, Any], ctx: Context, layout: Layout) -> list[Node]:
    answers = package["answers"]
    alignment = {row["number"]: row for row in answers["alignment"]}
    out = [
        _heading(TITLES["answer-key"]),
        pd.para(
            pd.text(
                "The key for every Section I question, with the unit, topic, learning objective "
                "(LO), essential knowledge (EK) and skill it is aligned to. Section II scoring is "
                "in the scoring guidelines."
            )
        ),
    ]
    rows = []
    for entry in answers["keys"]:
        align = alignment[entry["number"]]
        cells = [
            str(entry["number"]),
            entry["key"],
            align["unit"],
            align["topic"],
            align["lo"],
            ", ".join(align["ek"]),
            align["skill"],
            align["difficulty"],
        ]
        cells = [mono.escape_plain(cell) for cell in cells]
        cells[1] = "\\textbf{" + cells[1] + "}"
        rows.append(" & ".join(cells))
    head = " & ".join(
        f"\\textbf{{{name}}}"
        for name in ("Question", "Key", "Unit", "Topic", "LO", "EK", "Skill", "Difficulty")
    )
    out.append(
        pd.raw(
            "\\begingroup\\sffamily\\small\\setlength\\tabcolsep{5pt}"
            "\\begin{longtable}{@{}rcccl>{\\raggedright\\arraybackslash}p{42mm}cl@{}}\n"
            "\\toprule\n" + head + " \\\\\n\\midrule\n\\endhead\n"
            "\\bottomrule\n\\endfoot\n" + " \\\\\n".join(rows) + " \\\\\n"
            "\\end{longtable}\\endgroup"
        )
    )
    return out


# ---------------------------------------------------------------------------- explanations


def explanations(package: dict[str, Any], ctx: Context, layout: Layout) -> list[Node]:
    answers = package["answers"]
    keys = {row["number"]: row["key"] for row in answers["keys"]}
    alignment = {row["number"]: row for row in answers["alignment"]}
    out = [_heading(TITLES["explanations"])]
    for entry in answers["explanations"]:
        number = entry["number"]
        key = keys[number]
        align = alignment[number]
        out.append(pd.raw("\\apcykeep{%"))
        out.append(pd.plain(pd.macro("apcysubheading", pd.text(f"Question {number}"))))
        out.append(
            _tags(
                DOT.join(
                    [
                        f"Key {key}",
                        f"Unit {align['unit']}",
                        f"Topic {align['topic']}",
                        f"LO {align['lo']}",
                        "EK " + ", ".join(align["ek"]),
                        f"Skill {align['skill']}",
                        align["difficulty"],
                    ]
                )
            )
        )
        out.extend(convert(entry["explanation"], ctx))
        out.append(_label("Evidence for each option"))
        items = []
        for letter in LETTERS:
            lead = f"{letter} (key):" if letter == key else f"{letter}:"
            items.append(
                [
                    pd.strong(pd.text(lead)),
                    {"t": "Space"},
                    *pd.text(entry["option_evidence"][letter]),
                ]
            )
        out.append(pd.bullet_list(items))
        out.append(pd.raw("}"))
    return out


# ---------------------------------------------------------------------------- scoring guidelines


def scoring_guidelines(package: dict[str, Any], ctx: Context, layout: Layout) -> list[Node]:
    scoring = package["answers"]["scoring"]
    prompts = {(part["part"], part["sub"]): part for part in package["section2"]["parts"]}
    total = sum(part["points"] for part in scoring["parts"])
    out = [_heading(TITLES["scoring-guidelines"])]
    summary_rows = []
    for part in scoring["parts"]:
        summary_rows.append(
            [
                part_label(part).removeprefix("Part "),
                str(part["points"]),
                part["skill"],
                ", ".join(part["lo"]),
                "; ".join(f"{row['source']} row {row['row']}" for row in part["evidence_rows"]),
            ]
        )
    summary_rows.append(["Total", str(total), "", "", ""])
    out.append(table(["Part", "Points", "Skill", "LO", "Evidence rows"], summary_rows))
    out.append(
        _tags(
            "Assessed LOs: "
            + ", ".join(scoring["assessed_lo"])
            + DOT
            + "Assessed skills: "
            + ", ".join(scoring["assessed_skills"])
        )
    )
    for part in scoring["parts"]:
        prompt = prompts[(part["part"], part["sub"])]
        out.append(pd.raw("\\apcyneed{.3\\textheight}"))
        out.append(
            pd.plain(
                pd.macro(
                    "apcysubheading",
                    pd.text(
                        f"{part_label(part)}{DOT}{prompt['verb']}{DOT}{_points(part['points'])}"
                    ),
                )
            )
        )
        out.append(
            _tags(
                DOT.join(
                    [
                        f"Skill {part['skill']}",
                        "LO " + ", ".join(part["lo"]),
                        "Evidence: "
                        + "; ".join(
                            f"{row['source']} row {row['row']}" for row in part["evidence_rows"]
                        ),
                    ]
                )
            )
        )
        out.append(_label("Prompt"))
        out.extend(convert(prompt["prompt"], ctx))
        out.append(_label("A point is earned for"))
        out.append(
            table(
                ["Rule", "Criterion", "Points"],
                [[rule["id"], rule["text"], str(rule["points"])] for rule in part["earn_rules"]],
            )
        )
        if part["no_earn_rules"]:
            out.append(_label("No point is earned for"))
            out.append(
                pd.bullet_list(
                    [
                        [
                            pd.strong(pd.text(rule["id"] + ":")),
                            {"t": "Space"},
                            *pd.inline(rule["text"]),
                        ]
                        for rule in part["no_earn_rules"]
                    ]
                )
            )
        if part["earn_examples"]:
            out.append(_label("Responses that earn"))
            out.append(pd.bullet_list([pd.inline(example) for example in part["earn_examples"]]))
        if part["no_earn_examples"]:
            out.append(_label("Responses that do not earn"))
            out.append(pd.bullet_list([pd.inline(example) for example in part["no_earn_examples"]]))
        out.append(_label("Model response"))
        out.extend(convert(part["model_response"], ctx))
        if part.get("notes"):
            out.append(_label("Scorer notes"))
            out.append(pd.para(pd.text(part["notes"])))
    return out


# ---------------------------------------------------------------------------- score worksheet


def score_worksheet(package: dict[str, Any], ctx: Context, layout: Layout) -> list[Node]:
    questions = len(package["section1"]["questions"])
    max_points = sum(part["points"] for part in package["section2"]["parts"])
    mc_factor = f"{score.MC_WEIGHT}/{questions}"
    fr_factor = f"{score.FR_WEIGHT}/{max_points}"
    blank = "\\rule[-1pt]{14mm}{.5pt}"
    out = [
        _heading(TITLES["score-worksheet"]),
        pd.para(
            pd.text(
                f"Section I is worth {score.MC_WEIGHT} percent of the composite and Section II "
                f"{score.FR_WEIGHT} percent. Score Section II with the scoring guidelines, then "
                "fill in the table."
            )
        ),
        pd.para([pd.strong(pd.text(score.formula_text(questions, max_points)))]),
        pd.raw(
            "\\apcytablebegin{>{\\raggedright\\arraybackslash}p{60mm}lll}\n"
            "\\apcyth{Section} & \\apcyth{Your result} & \\apcyth{Multiply by} & "
            "\\apcyth{Weighted} \\\\\n\\midrule\n"
            f"Section I: questions answered correctly & {blank} of {questions} & "
            f"× {mc_factor} & {blank} \\\\\n"
            f"Section II: points earned & {blank} of {max_points} & × {fr_factor} & {blank} \\\\\n"
            f"\\midrule\nComposite percentage & & & {blank} \\\\\n"
            "\\apcytableend"
        ),
        _label("Worked examples"),
    ]
    rows = [score.row_cells(row) for row in score.worked_rows(questions, max_points)]
    out.append(
        table(
            ["MC correct", f"MC × {mc_factor}", "FR points", f"FR × {fr_factor}", "Composite (%)"],
            rows,
        )
    )
    out.append(
        pd.para(
            pd.text(
                "Each weighted part and the composite are computed from exact fractions; only the "
                f"printed values are rounded, to {score.PLACES} decimal places with halves rounded "
                "up. Do not round the parts before adding them."
            )
        )
    )
    out.append(_label("No conversion to a 1–5 score"))
    out.append(
        pd.para(
            pd.text(
                "No official cut scores exist for this exam, so this worksheet does not turn the "
                "composite into a 1–5 score. Read the percentage as a measure of this practice "
                "exam only."
            )
        )
    )
    return out


BUILDERS = {
    "section-i": section_i,
    "section-ii": section_ii,
    "answer-sheet": answer_sheet,
    "answer-key": answer_key,
    "explanations": explanations,
    "scoring-guidelines": scoring_guidelines,
    "score-worksheet": score_worksheet,
}


def build(name: str, package: dict[str, Any], ctx: Context, layout: Layout) -> dict[str, Any]:
    """The pandoc document for one of the seven outputs."""
    return pd.document(
        {"examtitle": pd.text(package["title"]), "doctitle": pd.text(TITLES[name])},
        BUILDERS[name](package, ctx, layout),
    )


def figure_sources(value: Any) -> set[str]:
    found: set[str] = set()
    if isinstance(value, dict):
        if value.get("type") == "figure":
            found.add(value["src"])
        for child in value.values():
            found |= figure_sources(child)
    elif isinstance(value, list):
        for child in value:
            found |= figure_sources(child)
    return found
