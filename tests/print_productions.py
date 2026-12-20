"""Print cases generated from each command and token class of the accepted grammar."""

from apcy import mathtex as grammar


def productions():
    entries = {}
    for name in sorted(
        grammar.GREEK | grammar.ORDINARY | grammar.OPERATORS | grammar.LARGE | grammar.FUNCTIONS
    ):
        entries[f"symbol {name!r}"] = rf"a\{name} b"
        entries[f"bare symbol {name!r}"] = rf"x^\{name}"
    for name in sorted(grammar.SPACES):
        entries[f"space {name!r}"] = rf"a\{name} b"
    for name in sorted(grammar.ACCENTS):
        entries[f"accent {name}"] = rf"\{name} x"
    for name in ("frac", "dfrac", "tfrac", "binom"):
        entries[f"bare {name}"] = rf"\{name}12+x"
    for env in sorted(grammar.ENVIRONMENTS):
        entries[f"environment {env}"] = rf"\begin{{{env}}}a&b\\[1,2]&c\end{{{env}}}"
    for delimiter in sorted(grammar.DELIMITERS):
        entries[f"delimiter {delimiter}"] = rf"\left{delimiter} x\right{delimiter}"
    for char in sorted(grammar.ASCII_OPERATORS):
        entries[f"ASCII {char}"] = f"a{char}b"
    entries.update({
        "letters integers decimals and whitespace": "a 12 0.5 \n\n + x",
        "empty and nested groups": "{{}}^{14}C",
        "bare root": r"\sqrt2+x",
        "indexed root": r"\sqrt[3]x",
        "root index with nested root": r"\sqrt[\sqrt[3]{2}]{x}",
        "root index with square fences": r"\sqrt[\left[2\right]]{x}",
        "root index with bracketed matrix row": r"\sqrt[\begin{matrix}1\\[2]\end{matrix}]{x}",
        "display closer after matrix row separator": r"\begin{matrix}]0,1[\\]1,2[\end{matrix}",
        "inline closer after matrix row separator": r"\begin{matrix})0,1(\\)1,2(\end{matrix}",
        "upright": r"\mathrm {dy}",
        "blackboard": r"\mathbb {R}",
        "text specials": r"""\text {50% #1 & _ ^ ~ < > | " ' * + = / , : ; ! ?}""",
        "space before literal brace": r"\text {50% off}",
        "temperature": r"\text{20°C}",
        "units": r"\text{μm}",
        "blackboard text": r"\text{ℝ}",
        "prime sub prime": "y'_1'",
        "prime sub sup": "y'_1^2",
        "sub prime sup": "y_1'^2",
        "bare function script": r"x^\sin",
        "bare binary fraction argument": r"\frac\pm2+x",
        "row begins with bracket": r"\begin{pmatrix}1\\[1,2]\end{pmatrix}",
        "trailing row separator": r"\begin{matrix}1\\\end{matrix}",
    })
    return entries


def unbreakable():
    chain = "+".join(["x"] * 120)
    fences = [("(", ")"), ("[", "]"), (r"\{", r"\}"), ("|", "|"),
              (r"\lVert", r"\rVert"), (r"\lfloor", r"\rfloor"),
              (r"\left(", r"\right)"), ("{", "}")]
    return {left: f"{left} {chain} {right}" for left, right in fences}
