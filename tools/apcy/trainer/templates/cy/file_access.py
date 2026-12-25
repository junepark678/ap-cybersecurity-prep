from apcy.trainer.template import Template
from apcy.trainer.templates.cy._port import make_draw, make_solve

SKILL = "cy-5-2"
TEMPLATES = [
    Template(
        "t4",
        1,
        ("easy", "medium", "hard"),
        make_draw("files-file-access"),
        make_solve("files-file-access"),
    )
]
