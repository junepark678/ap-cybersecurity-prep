from apcy.trainer.template import Template
from apcy.trainer.templates.cy._port import make_draw, make_solve

SKILL = "cy-5-2"
TEMPLATES = [
    Template(
        "t3", 1, ("easy", "medium", "hard"), make_draw("files-chmod"), make_solve("files-chmod")
    )
]
