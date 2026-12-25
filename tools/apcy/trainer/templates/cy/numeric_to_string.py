from apcy.trainer.template import Template
from apcy.trainer.templates.cy._port import make_draw, make_solve

SKILL = "cy-5-2"
TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        make_draw("files-numeric-to-string"),
        make_solve("files-numeric-to-string"),
    )
]
