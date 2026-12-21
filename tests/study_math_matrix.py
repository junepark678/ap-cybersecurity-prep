"""Study Markdown contexts with a neutral CommonMark control."""

import itertools

import pytest


def contexts(span):
    heading = "## Review"
    return {
        "quote": "\n".join("> " + line for line in span.split("\n")),
        "unordered": "- " + span.replace("\n", "\n  "),
        "heading": heading + "\n\n### See " + span,
        "table": "| Formula |\n| --- |\n| " + span + " |",
        "emphasis": "**See** " + span,
        "link": "[See " + span + "](#review)\n\n" + heading,
    }


def matrix():
    prefix = "# Study\n\n"
    for display, lines in itertools.product([False, True], ["single", "multi", "blank"]):
        tex = {"single": "a =x", "multi": "a\n=x", "blank": "a\n\n=x"}[lines]
        opening, closing = (r"\[", r"\]") if display else (r"\(", r"\)")
        span = f"{opening}{tex}{closing}"
        actual = contexts(span)
        neutral = contexts("FORMULA")
        for name, body in actual.items():
            yield name, prefix + body, prefix + neutral[name], span, display, lines


def cases():
    return [
        pytest.param(name, body, control, span, display, id=f"{name}-{display}-{lines}")
        for name, body, control, span, display, lines in matrix()
    ]
