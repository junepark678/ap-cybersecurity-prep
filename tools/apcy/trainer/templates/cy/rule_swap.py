from apcy.trainer.template import Template
from apcy.trainer.templates.cy._port import make_draw, make_solve

SKILL = "cy-3-4"
TEMPLATES = [
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        make_draw("network-rule-swap"),
        make_solve("network-rule-swap"),
    )
]
