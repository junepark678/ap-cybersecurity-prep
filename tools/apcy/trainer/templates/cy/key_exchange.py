from apcy.trainer.template import Template
from apcy.trainer.templates.cy._port import make_draw, make_solve

SKILL = "cy-5-3"
TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        make_draw("crypto-key-exchange"),
        make_solve("crypto-key-exchange"),
    )
]
