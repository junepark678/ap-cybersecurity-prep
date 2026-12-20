"""Print projections of validated, canonical v2 packages."""

from __future__ import annotations

import re
import string
from itertools import batched

from apcy.mathtex import MathProblem, check_tex, explicit_prime_scripts, split_math
from apcy.pdf.blocks import Document, Record, text

_TEXT = re.compile(r"\\text\{([^}]*)\}")
_ESCAPE = str.maketrans({
    "#": r"\#", "&": r"\&", "_": r"\_", "%": r"\%",
    "^": r"\textasciicircum{}", "~": r"\textasciitilde{}",
})


def _literal_math_text(value: str) -> str:
    # Keep arbitrary authored Unicode legible even if the text face lacks a glyph.
    return "".join(
        char.translate(_ESCAPE) if ord(char) < 128 else
        rf"\iffontchar\font{ord(char)} {char}\else [U+{ord(char):04X}]\fi"
        for char in value
    )


_BREAKS = {
    "+", "-", "=", "<", ">", r"\lt", r"\gt", r"\le", r"\leq", r"\ge", r"\geq",
    r"\ne", r"\neq", r"\approx", r"\equiv", r"\sim", r"\simeq", r"\cong",
    r"\propto", r"\pm", r"\mp",
}
_MATH_TOKEN = re.compile(r"\\[A-Za-z]+|\\.|\S")


def _display_segments(tex: str) -> list[str]:
    """Split only at binary operators outside delimiters, arguments and environments."""
    depth = groups = fenced = environment = 0
    skip_delimiter = False
    cuts = [0]
    operand = False
    for match in _MATH_TOKEN.finditer(tex):
        token = match[0]
        if skip_delimiter:
            skip_delimiter = False
            continue
        if token in {r"\left", r"\right"}:
            fenced += 1 if token == r"\left" else -1
            skip_delimiter = True
        elif token in {r"\begin", r"\end"}:
            environment += 1 if token == r"\begin" else -1
        elif token in {"{", "}"}:
            groups += 1 if token == "{" else -1
        elif not (groups or fenced or environment):
            if token in {"(", "["}:
                depth += 1
            elif token in {")", "]"}:
                depth -= 1
            elif not depth and token in _BREAKS and operand:
                cuts.append(match.start())
        if token not in {"{", r"\left"}:
            operand = token not in _BREAKS and token not in {"(", "[", "_", "^", ",", "/", "*"}
    if len(cuts) == 1:
        return []
    return [tex[start:end] for start, end in zip(cuts, cuts[1:] + [len(tex)], strict=True)]


def _tex_math(tex: str) -> str:
    tex = explicit_prime_scripts(re.sub(r"[\t\r\n]+", " ", tex))
    # The subset allows these characters literally inside text. TeX does not.
    tex = _TEXT.sub(lambda match: r"\text{" + _literal_math_text(match[1]) + "}", tex)
    tex = re.sub(r"\\(lt|gt)(?![A-Za-z])", lambda m: {"lt": "<", "gt": ">"}[m[1]], tex)
    return re.sub(r"\\setminus(?![A-Za-z])", r"\\smallsetminus", tex)


def formula(tex: str, display: bool = False) -> list[Record]:
    if problem := check_tex(tex):
        raise ValueError(f"{problem.code} at {problem.at}: {problem.detail}")
    if display:
        atoms = []
        for index, segment in enumerate(_display_segments(tex)):
            normalized = _tex_math("{}" + segment if index else segment)
            atoms.append(r"\formulaatom{\(\displaystyle " + normalized + r"\)}")
        return [
            {"t": "RawInline", "c": ["latex", r"\printformula{"]},
            {"t": "Math", "c": [{"t": "InlineMath"}, r"\displaystyle " + _tex_math(tex)]},
            {"t": "RawInline", "c": ["latex", "}{" + "".join(atoms) + "}"]},
        ]
    return [{"t": "Math", "c": [{"t": "InlineMath"}, _tex_math(tex)]}]


def runs(value: str, *, in_cell: bool = False) -> list[Record]:
    parts = split_math(value)
    if isinstance(parts, MathProblem):
        raise ValueError(parts.detail)
    result = []
    start = 0
    for display, tex, at in parts:
        result.extend(text(value[start:at]))
        result.extend(formula(tex, display and not in_cell))
        start = at + len(tex) + 4
    result.extend(text(value[start:]))
    return result


class PlanDocument(Document):
    def __init__(self, title: str, section: str, heading: str):
        super().__init__(title, section, heading)
        self.references: list[str] = []

    def check_references(self, content: str) -> None:
        # Poppler may insert whitespace at line wraps or leave a continuation arrow.
        remaining = "".join(content.replace("→", "").split())
        for item_id in self.references:
            _, found, remaining = remaining.partition(item_id)
            if not found:
                raise ValueError(f"printed item ID missing or out of sequence: {item_id}")

    def pandoc(self, version: list[int]) -> Record:
        result = super().pandoc(version)
        result["meta"]["planmath"] = {"t": "MetaBool", "c": True}
        return result

    def paragraph(self, value: str) -> None:
        self.line(runs(value), r"\par")

    def plan_blocks(self, blocks: list[Record]) -> None:
        for block in blocks:
            kind = block["type"]
            if kind == "paragraph":
                self.paragraph(block["text"])
            elif kind.startswith("math-"):
                self.line(formula(block["tex"], kind == "math-display"))
            elif kind == "table":
                if "alt" in block:
                    self.line(r"\capline{TABLE}{", text(block["alt"]), "}")
                self.grid_rows(
                    [1] * len(block["columns"]),
                    ([runs(cell, in_cell=True) for cell in row]
                     for row in [block["columns"], *block["rows"]]),
                )
            elif kind == "diagram":
                self.line(r"\capline{FLOW DIAGRAM}{", text(block["alt"]), "}")
                nodes = block["data"]["nodes"]
                numbers = {node["id"]: i for i, node in enumerate(nodes, 1)}
                edges = block["data"]["edges"]
                for node in nodes:
                    number = numbers[node["id"]]
                    targets = [str(numbers[e["to"]]) for e in edges if e["from"] == node["id"]]
                    next_steps = "Leads to " + ", ".join(targets) if targets else "End of diagram"
                    self.line(
                        r"\begin{unit}\hairline\labeltext{Step ", text(str(number)),
                        r"}\par{}", runs(node["label"]), r"\par{}",
                        text(next_steps), r"\par\end{unit}",
                    )
            else:
                raise ValueError(f"unsupported v2 print block {kind!r}")


def _label(doc: PlanDocument, item: Record) -> None:
    doc.references.append(item["id"])
    doc.line(r"\def\formulaowner{" + item["id"] + "}")
    doc.line(r"\question{" + str(item["number"]) + "}", text(item["id"]), r"\par")


def _prompt(doc: PlanDocument, item: Record) -> None:
    _label(doc, item)
    doc.plan_blocks(item["stem"])
    for letter, option in zip(string.ascii_uppercase, item.get("options", [])):
        doc.line(rf"\choice{{{letter}}}", runs(option), r"\par")


def _booklet(doc: PlanDocument, module: Record, questions: dict, items: list[Record]) -> None:
    calc = module["tools"]["calculator"]["mode"]
    doc.paragraph(f"{module['minutes']} minutes · Calculator: {calc}")
    for direction in module["directions"]:
        doc.paragraph(direction)
    for item in items:
        paper = item["kind"] in {"paper", "typed"}
        doc.line(r"\newpage" if paper else r"\begin{unit}")
        _prompt(doc, item)
        if paper:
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
            else:
                doc.line(r"\vskip4pt\rule{.55\linewidth}{.4pt}\par")
            doc.line(r"\end{unit}")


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
        if worked and "rationale" in answer:
            doc.paragraph(answer["rationale"])
        if worked and (scoring := _rubric(item, answer)):
            doc.paragraph(f"Points available: {scoring['points']}")
            for criterion in scoring.get("criteria", []):
                doc.paragraph(f"{criterion['id']} ({criterion['points']}): {criterion['text']}")
        doc.line(r"\end{unit}")


def _worksheet(doc: PlanDocument, slots: list[Record], denominators: dict) -> None:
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
    doc.paragraph("Local practice tally: ______ earned / ______ available on this path")


def documents(manifest: Record, assets: Record) -> dict[str, PlanDocument]:
    plan = manifest["plan"]
    questions = assets["questions"]
    output = {}
    denominators = {}
    for module in plan["modules"]:
        mid = module["id"]
        items = questions[mid]["items"]
        answers = assets["answers"][mid]["items"]
        section = f"{plan['form']} / {mid}"
        booklet = PlanDocument(plan["title"], section, "Question booklet")
        output[f"booklet-{mid}"] = booklet
        _booklet(booklet, module, questions, items)
        sheet = output[f"sheet-{mid}"] = PlanDocument(plan["title"], section, "Answer sheet")
        _sheet(sheet, items)
        key = output[f"review-{mid}"] = PlanDocument(plan["title"], section, "Answers and scoring")
        _key(key, items, answers, worked=True)
        denominators[mid] = sum(_points(item, answers.get(item["id"], {})) for item in items)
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
    _worksheet(sheet, plan["slots"], denominators)
    return output
