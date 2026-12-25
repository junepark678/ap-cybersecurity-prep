from apcy.trainer.template import Template
from apcy.trainer.templates.cy._port import make_draw, make_solve

SKILL = "cy-5-6"
TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        make_draw("records-request-class"),
        make_solve("records-request-class"),
    )
]
