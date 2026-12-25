from apcy.trainer.template import Template
from apcy.trainer.templates.cy._port import make_draw, make_solve

SKILL = "cy-5-4"
TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        make_draw("crypto-keyspace"),
        make_solve("crypto-keyspace"),
    )
]
