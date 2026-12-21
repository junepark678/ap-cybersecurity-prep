"""Print projections of validated, canonical v2 packages."""

from __future__ import annotations

import re
import string
from itertools import batched

from apcy import bc_blueprint_constants as bc
from apcy import sat_blueprint_constants as sat
from apcy.mathprint import print_math
from apcy.mathtex import MathProblem, split_math
from apcy.pdf.blocks import Document, Record, text
from apcy.pdf.math import literal_math_text
from apcy.sat_reference import SECTIONS as SAT_REFERENCE


def formula(tex: str, display: bool = False, *, owner: str = "unlabelled formula") -> list[Record]:
    parsed = print_math(tex, lambda value: literal_math_text(value, owner))
    if display:
        atoms = []
        if parsed.breaks:
            starts = (0, *parsed.breaks)
            ends = (*parsed.breaks, len(parsed.tex))
            for start, end in zip(starts, ends, strict=True):
                fragment = ("{}" if start else "") + parsed.tex[start:end]
                atoms.append(r"\formulaatom{\(\displaystyle " + fragment + r"\)}")
        return [
            {"t": "RawInline", "c": ["latex", r"\printformula{"]},
            {"t": "Math", "c": [{"t": "InlineMath"}, r"\displaystyle " + parsed.tex]},
            {"t": "RawInline", "c": ["latex", "}{" + "".join(atoms) + "}"]},
        ]
    return [{"t": "Math", "c": [{"t": "InlineMath"}, parsed.tex]}]


def runs(value: str, *, in_cell: bool = False, owner: str = "unlabelled formula") -> list[Record]:
    parts = split_math(value)
    if isinstance(parts, MathProblem):
        raise ValueError(parts.detail)
    result = []
    start = 0
    for display, tex, at in parts:
        result.extend(text(value[start:at]))
        result.extend(formula(tex, display and not in_cell, owner=owner))
        start = at + len(tex) + 4
    result.extend(text(value[start:]))
    return result


# A part's own calculator rule on its response page (#360). The mode is the module's, as the
# sitting states it.
CALCULATOR_WORDS = {
    "scientific": "scientific", "graphing": "graphing", "switchable": "scientific or graphing",
}
# Keys, worked answers and rubric lines with less content than this are too generic to test: a
# short result such as \(\frac{1}{\sqrt{2}}\) may well recur in another prompt. Editorial review
# covers those. Content is counted without white space or TeX syntax (see _content).
WITHHELD_MINIMUM = 16


def calculator_rule(mode: str, scope: str = "part") -> str:
    if mode == "off":
        return f"No calculator is permitted for this {scope}."
    return f"A {CALCULATOR_WORDS[mode]} calculator is permitted for this {scope}."


def _flat(value: str) -> str:
    # Poppler may insert whitespace at line wraps or leave a continuation arrow.
    return "".join(value.replace("→", "").split())


# The math delimiters \( \) \[ \], which typesetting removes.
MATH_DELIMITERS = re.compile(r"\\[()\[\]]")


def _comparable(value: str) -> str:
    """Authored text as the leak checks compare it, the same way on both sides: without math
    delimiters or white space, so a rubric line matches the prompt or page that repeats it
    whether its formulas were written as math or as plain text."""
    return _flat(MATH_DELIMITERS.sub("", value))


# TeX syntax: control words and symbols (math delimiters included), braces and script marks.
TEX_SYNTAX = re.compile(r"\\(?:[A-Za-z]+|.)|[{}^_]")


def _content(value: str) -> str:
    r"""What a withheld line says, for its length: without white space or TeX syntax.
    \(\frac{1}{\sqrt{2}}\) says "12"."""
    return _flat(TEX_SYNTAX.sub("", value))


class PlanDocument(Document):
    def __init__(self, title: str, section: str, heading: str):
        super().__init__(title, section, heading)
        self.references: list[str] = []
        self.owner = section
        # Key and rubric text a student document must not print.
        self.withheld: list[str] = []
        # The authored text the document prints, as written, for the check before typesetting.
        self.sources: list[str] = []
        # ADR 0008: each figure's drawing size in SVG user units, by `src`, and the figures printed.
        self.figure_sizes: dict[str, tuple[float, float]] = {}
        self.figures: set[str] = set()

    def check_references(self, content: str) -> None:
        remaining = _flat(content)
        for item_id in self.references:
            _, found, remaining = remaining.partition(item_id)
            if not found:
                raise ValueError(f"printed item ID missing or out of sequence: {item_id}")

    def check_withheld(self, content: str) -> None:
        """The text extracted from the typeset PDF."""
        self._refuse_withheld(_flat(content))

    def check_withheld_source(self) -> None:
        """The authored text before typesetting, with its math still in TeX."""
        self._refuse_withheld("\0".join(_comparable(value) for value in self.sources))

    def _refuse_withheld(self, printed: str) -> None:
        for value in self.withheld:
            if _comparable(value) in printed:
                raise ValueError(f"student document prints key or rubric text: {value[:40]}")

    def pandoc(self, version: list[int]) -> Record:
        result = super().pandoc(version)
        result["meta"]["planmath"] = {"t": "MetaBool", "c": True}
        return result

    def paragraph(self, value: str) -> None:
        self.sources.append(value)
        self.line(runs(value, owner=self.owner), r"\par")

    def plan_blocks(self, blocks: list[Record]) -> None:
        for block in blocks:
            kind = block["type"]
            if kind == "paragraph":
                self.paragraph(block["text"])
            elif kind.startswith("math-"):
                self.sources.append(block["tex"])
                self.line(formula(block["tex"], kind == "math-display", owner=self.owner))
            elif kind == "table":
                self.sources.extend([block.get("alt", ""), *block["columns"]])
                self.sources.extend(cell for row in block["rows"] for cell in row)
                if "alt" in block:
                    self.line(r"\capline{TABLE}{", text(block["alt"]), "}")
                self.grid_rows(
                    [1] * len(block["columns"]),
                    ([runs(cell, in_cell=True, owner=self.owner) for cell in row]
                     for row in [block["columns"], *block["rows"]]),
                )
            elif kind == "diagram":
                self.line(r"\capline{FLOW DIAGRAM}{", text(block["alt"]), "}")
                nodes = block["data"]["nodes"]
                self.sources.extend([block["alt"], *(node["label"] for node in nodes)])
                numbers = {node["id"]: i for i, node in enumerate(nodes, 1)}
                edges = block["data"]["edges"]
                for node in nodes:
                    number = numbers[node["id"]]
                    targets = [str(numbers[e["to"]]) for e in edges if e["from"] == node["id"]]
                    next_steps = "Leads to " + ", ".join(targets) if targets else "End of diagram"
                    self.line(
                        r"\begin{unit}\hairline\labeltext{Step ", text(str(number)),
                        r"}\par{}", runs(node["label"], owner=self.owner), r"\par{}",
                        text(next_steps), r"\par\end{unit}",
                    )
            elif kind == "figure":
                self.figure(block)
            else:
                raise ValueError(f"unsupported v2 print block {kind!r}")

    def figure(self, block: Record) -> None:
        """ADR 0008 section 5: the checked SVG, converted, at 0.75 pt per user unit, no wider than
        .94 of the line and no taller than 135 mm, its aspect kept, with its caption kept under it.
        Its alt text and long description are for the screen and are not printed."""
        src = block["src"]
        if src not in self.figure_sizes:
            raise ValueError(f"figure {src} has no checked drawing size")
        width, height = (f"{side * 0.75:.3f}" for side in self.figure_sizes[src])
        self.figures.add(src)
        caption: list = []
        if "caption" in block:
            self.sources.append(block["caption"])
            caption = [r"\planfigurecaption{", text(block["caption"]), "}"]
        self.line(rf"\planfigure{{{src}.pdf}}{{{width}}}{{{height}}}{{", *caption, "}")


def _label(doc: PlanDocument, item: Record) -> None:
    doc.references.append(item["id"])
    doc.owner = item["id"]
    doc.line(r"\def\formulaowner{" + item["id"] + "}")
    doc.line(r"\question{" + str(item["number"]) + "}", text(item["id"]), r"\par")


def _prompt(doc: PlanDocument, item: Record) -> None:
    _label(doc, item)
    if "passage" in item:
        # The passage the app draws beside the question (#373) prints above it, with a caption.
        doc.line(r"\capline{PASSAGE}{}")
        doc.plan_blocks(item["passage"])
        doc.line(r"\capline{QUESTION}{}")
    doc.plan_blocks(item["stem"])
    for letter, option in zip(string.ascii_uppercase, item.get("options", [])):
        doc.sources.append(option)
        doc.line(rf"\choice{{{letter}}}", runs(option, owner=doc.owner), r"\par")
    for part in item.get("parts", []):
        doc.line(r"\planpart{", text(f"Part ({part['part']})"), "}")
        doc.plan_blocks(part["stem"])


def _part_headings(item: Record) -> list[str]:
    return [f"Question {item['number']} ({part['part']})" for part in item.get("parts", [])]


def _booklet(doc: PlanDocument, module: Record, questions: dict, items: list[Record]) -> None:
    calc = module["tools"]["calculator"]["mode"]
    doc.paragraph(f"{module['minutes']} minutes · Calculator: {CALCULATOR_WORDS.get(calc, calc)}")
    for direction in module["directions"]:
        doc.paragraph(direction)
    for item in items:
        paper = item["kind"] in {"paper", "typed"}
        doc.line(r"\newpage" if paper else r"\begin{unit}")
        _prompt(doc, item)
        if headings := _part_headings(item):
            # A question in written parts is answered in the module's response booklet (#360).
            doc.line(
                r"\planelsewhere{",
                text(f"Write each part by hand in the response booklet, on its own page: "
                     f"{headings[0]} to {headings[-1]}."),
                "}",
            )
        elif paper:
            doc.line(r"\planresponse")
        else:
            doc.line(r"\par\end{unit}")
    for mid in module["includes"]:
        doc.line(r"\newpage\subhead{Earlier prompts}{Read only}")
        for item in questions[mid]["items"]:
            _prompt(doc, item)


def _sheet(doc: PlanDocument, items: list[Record]) -> None:
    for index, group in enumerate(batched(items, 12)):
        if index:
            doc.line(r"\newpage")
        for item in group:
            doc.line(r"\begin{unit}")
            _label(doc, item)
            options = item.get("options")
            if options:
                letters = string.ascii_uppercase[: len(options)]
                bubbles = [rf"\bubble{{{letter}}}" for letter in letters]
                doc.line(r"\quad", r"\quad".join(bubbles), r"\par")
            elif headings := _part_headings(item):
                doc.paragraph(f"Written in the response booklet: {headings[0]} to {headings[-1]}")
            else:
                doc.line(r"\vskip4pt\rule{.55\linewidth}{.4pt}\par")
            doc.line(r"\end{unit}")


def _responses(doc: PlanDocument, module: Record, items: list[Record]) -> None:
    """A blank, framed page for each written part (#360). The page carries the part's heading,
    item ID and calculator rule and nothing of the prompt, key or rubric. The cover lists the
    pages in order with their page numbers."""
    mode = module["tools"]["calculator"]["mode"]
    rule = calculator_rule(mode)
    pages = [(item, heading) for item in items for heading in _part_headings(item)]
    doc.paragraph(
        "Write each answer by hand on the page headed with its question and part. The question "
        "booklet and the screen show each part under the same heading. Write only that part on "
        "its page."
    )
    doc.paragraph(f"{module['minutes']} minutes · {calculator_rule(mode, 'section')}")
    doc.grid_rows(
        [1, 3, 6],
        [[text("Page"), text("Heading"), text("Calculator")],
         *([text(str(page)), text(heading), text(rule)]
           for page, (_, heading) in enumerate(pages, 2))],
    )
    for page, (item, heading) in enumerate(pages, 2):
        doc.references.append(item["id"])
        doc.line(
            r"\responsepage{", text(heading), "}{", text(item["id"]), "}{", text(rule),
            "}{" + str(page) + "}",
        )


def _withheld(answers: dict[str, Record]) -> list[str]:
    values = []
    for answer in answers.values():
        key = answer.get("key", [])
        values.extend(key if isinstance(key, list) else [key])
        values.append(answer.get("rationale", ""))
        scoring = answer.get("scoring", {})
        values.extend(criterion["text"] for criterion in scoring.get("criteria", []))
        for part in scoring.get("feedback", {}).get("parts", []):
            for criterion in part["criteria"]:
                for example in criterion["examples"].values():
                    values.extend((example["response"], example["verdict"]))
    return sorted({value for value in values if len(_content(value)) >= WITHHELD_MINIMUM})


def _rubric(item: Record, answer: Record) -> Record | None:
    """Mirror isWritten and usableRubric in app/src/engine/rubric.ts."""
    if item["kind"] not in {"typed", "paper"} or item.get("pretest") is True:
        return None
    scoring = answer.get("scoring")
    if not scoring or not (criteria := scoring.get("criteria")):
        return None
    names = [criterion["id"] for criterion in criteria]
    if len(set(names)) != len(names) or any(
        not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) for name in names
    ):
        return None
    points = [criterion["points"] for criterion in criteria]
    safe = 2**53 - 1
    if any(type(point) is not int or not 0 <= point <= safe for point in points):
        return None
    total = sum(points)
    return scoring if total <= safe and total == scoring["points"] else None


def _points(item: Record, answer: Record) -> int:
    if item.get("pretest") is True:
        return 0
    if item["kind"] in {"choice", "numeric"}:
        return int("key" in answer)
    scoring = _rubric(item, answer)
    return scoring["points"] if scoring else 0


def _key(doc: PlanDocument, items: list[Record], answers: Record, *, worked: bool) -> None:
    for item in items:
        doc.line(r"\begin{unit}")
        _label(doc, item)
        answer = answers.get(item["id"], {})
        key = answer.get("key")
        if item.get("pretest"):
            doc.paragraph("Unscored practice item")
        if key is not None:
            value = " / ".join(key) if isinstance(key, list) else key
            doc.line(text("Answer: " + value), r"\par")
        scoring = _rubric(item, answer) if worked else None
        rationale = answer.get("rationale", "") if worked else ""
        if scoring:
            paragraphs = [part for part in rationale.split("\n\n") if part]
            if paragraphs:
                doc.paragraph(paragraphs[0])
            doc.paragraph(f"Points available: {scoring['points']}")
            doc.line(r"\end{unit}")
            criteria = [
                f"{criterion['id']} ({criterion['points']}): {criterion['text']}"
                for criterion in scoring["criteria"]
            ]
            # The template stacks unit boxes without interline glue. Leave a
            # discardable gap so tall formulas and descenders never touch.
            for paragraph in paragraphs[1:] + criteria:
                doc.line(r"\smallskip\begin{unit}")
                doc.paragraph(paragraph)
                doc.line(r"\end{unit}")
        else:
            if rationale:
                doc.paragraph(rationale)
            doc.line(r"\end{unit}")


def _worksheet(
    doc: PlanDocument, slots: list[Record], denominators: dict,
    *, keyed_total: int | None = None, rubric_total: int | None = None,
) -> None:
    composite = keyed_total is not None and rubric_total is not None
    if composite:
        doc.paragraph(
            "Record the points earned in each module. Add the two choice modules together "
            "and the two written modules separately."
        )
    else:
        doc.paragraph("Record earned points for each module taken. Add only those modules’ points.")
    for slot in slots:
        match slot["type"]:
            case "module":
                mid = slot["module"]
                doc.paragraph(f"{mid}: ______ / {denominators[mid]}")
            case "route":
                doc.paragraph(
                    f"After {slot['source']}, mark the module taken and record one tally:"
                )
                for mid in (slot["lower"], slot["upper"]):
                    doc.paragraph(f"[ ] {mid}: ______ / {denominators[mid]}")
            case "break":
                doc.paragraph(f"Optional break: {slot['minutes']} minutes")
    if composite:
        doc.paragraph(f"Choice modules together: ______ / {keyed_total}")
        doc.paragraph(f"Written modules together: ______ / {rubric_total}")
        doc.paragraph(
            "After judging every written criterion, give each section half the weight. "
            f"Calculate 50 × (choice points / {keyed_total}) "
            f"+ 50 × (written points / {rubric_total}). "
            "Round only the final result to the nearest tenth, with ties rounded up."
        )
        doc.paragraph("Local practice estimate: ______%")
    else:
        doc.paragraph("Local practice tally: ______ earned / ______ available on this path")


def documents(
    manifest: Record, assets: Record, figure_sizes: dict[str, tuple[float, float]] | None = None
) -> dict[str, PlanDocument]:
    """The print documents of a compiled plan. `figure_sizes` gives each figure's checked
    drawing size by `src` (ADR 0008); figures print in the question booklets only."""
    plan = manifest["plan"]
    questions = assets["questions"]
    output = {}
    denominators = {}
    module_counts = {}
    withheld = _withheld({
        iid: answer
        for asset in assets["answers"].values()
        for iid, answer in asset["items"].items()
    })
    if (
        plan.get("program") == sat.PROGRAM
        and re.fullmatch(sat.FORM_ID_PATTERN, plan["form"])
        and manifest.get("profile", {}).get("id") == "sat/1"
        and any(
            sat.MODULE_SECTION.get(module["id"]) == "math" and module["tools"]["reference"]
            for module in plan["modules"]
        )
    ):
        reference = PlanDocument(plan["title"], f"{plan['form']} / Math", "Math reference sheet")
        reference.withheld = withheld
        reference.paragraph("Use this sheet during either Math module.")
        reference.line(r"\renewcommand{\gridfont}{\normalsize\renewcommand{\arraystretch}{1.65}}")
        for heading, rows in SAT_REFERENCE:
            table = ((heading, "Formula or fact", "Notation"), *rows)
            reference.sources.extend(cell for row in table for cell in row)
            reference.line(r"\medskip")
            reference.grid_rows(
                [3, 3, 5],
                ([runs(cell, in_cell=True) for cell in row] for row in table),
            )
        output["math-reference"] = reference
    for module in plan["modules"]:
        mid = module["id"]
        items = questions[mid]["items"]
        answers = assets["answers"][mid]["items"]
        section = f"{plan['form']} / {mid}"
        booklet = PlanDocument(plan["title"], section, "Question booklet")
        booklet.figure_sizes = dict(figure_sizes or {})
        output[f"booklet-{mid}"] = booklet
        _booklet(booklet, module, questions, items)
        sheet = output[f"sheet-{mid}"] = PlanDocument(plan["title"], section, "Answer sheet")
        _sheet(sheet, items)
        if any("parts" in item for item in items):
            responses = PlanDocument(plan["title"], section, "Response booklet")
            output[f"responses-{mid}"] = responses
            _responses(responses, module, items)
        for name in (f"booklet-{mid}", f"sheet-{mid}", f"responses-{mid}"):
            if name in output:
                output[name].withheld = withheld
        key = output[f"review-{mid}"] = PlanDocument(plan["title"], section, "Answers and scoring")
        _key(key, items, answers, worked=True)
        denominators[mid] = sum(_points(item, answers.get(item["id"], {})) for item in items)
        module_counts[mid] = len(items)
    for slot in plan["slots"]:
        if slot["type"] != "route":
            continue
        mid = slot["source"]
        section = f"{plan['form']} / {mid}"
        doc = output[f"routing-{mid}"] = PlanDocument(plan["title"], section, "Routing page")
        route = assets["route-keys"][mid]
        keys = {iid: {"key": answer} for iid, answer in route["keys"].items()}
        _key(doc, questions[mid]["items"], keys, worked=False)
        threshold = route["rule"]["threshold"]
        doc.paragraph("Count correct answers. Skip unscored items and count blanks as incorrect.")
        doc.paragraph(
            f"Open booklet {slot['upper']} with {threshold} or more correct answers. "
            f"Otherwise open booklet {slot['lower']}."
        )
    sheet = PlanDocument(plan["title"], plan["form"], "Local practice tally")
    output["local-tally"] = sheet
    complete_calculus = (
        plan.get("profile") in {"calculus-bc/1", "calculus-ab/1"}
        and module_counts == {mid: spec["count"] for mid, spec in bc.MODULES.items()}
    )
    if complete_calculus:
        _worksheet(
            sheet, plan["slots"], denominators,
            keyed_total=sum(denominators[mid] for mid in bc.MCQ_MODULES) or None,
            rubric_total=sum(denominators[mid] for mid in bc.FRQ_MODULES) or None,
        )
    else:
        _worksheet(sheet, plan["slots"], denominators)
    return output
