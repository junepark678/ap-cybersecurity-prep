from apcy.trainer.template import Template
from apcy.trainer.templates.cy._port import make_draw, make_solve

SKILL = "cy-5-2"
TEMPLATES = [
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        make_draw("files-string-to-numeric"),
        make_solve("files-string-to-numeric"),
    )
]
