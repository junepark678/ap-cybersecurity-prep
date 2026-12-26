"""Machine checks of the written questions of bc-u4-related-rates (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    Fraction,
    answer,
    d,
    frac,
    graph_value,
    graphs,
    mpmath,
    page,
    row,
    slope_at,
)


def _s06(q) -> str:
    p, n, s = page(
        q,
        r"A\ shop's\ weekly\ revenue\ is\ \\\(R\ =\ p\ q\\\),\ where\ \\\(p\\\)\ is\ the\ price\ in\ dollars\ and\ \\\(q\\\)\ the\ number\ sold\ each\ week\.\ Now\ \\\(p\ =\ (.+?)\\\)\ and\ \\\(q\ =\ (.+?)\\\),\ the\ price\ rises\ by\ \\\(\\frac\{1\}\{2\}\\\)\ dollar\ per\ week\ and\ sales\ fall\ by\ (.+?)\ per\ week\ each\ week\.\ Which\ describes\ \\\(R\\\)\ now\?",
    )
    return answer(
        q,
        (
            lambda v: (
                f"It is {'rising' if v > 0 else 'falling'} by {abs(v)} dollars per week each week."
            )
        )(Fraction(int(n), 2) - int(p) * int(s)),
    )


def _s07(q) -> str:
    a, b, t = page(
        q,
        r"Water\ runs\ into\ a\ basin\ at\ \\\((.+?)\\\)\ cubic\ meters\ per\ minute\ and\ leaks\ out\ at\ \\\((.+?)\\\)\ cubic\ meter\ per\ minute\.\ The\ table\ gives\ the\ area\ \\\(A\(h\)\\\)\ of\ the\ water\ surface,\ in\ square\ meters,\ at\ depth\ \\\(h\\\)\ meters\.",
        r"(TABLE .*)",
        r"How\ fast,\ in\ meters\ per\ minute,\ is\ the\ depth\ rising\ when\ \\\(h\ =\ 2\\\)\?",
    )
    return answer(q, frac(Fraction(int(a) - int(b), int(row(t, "A(h)")[2]))))


def _s08(q) -> str:
    m, v, x = page(
        q,
        r"A\ ladder\ (.+?)\ feet\ long\ slides\ down\ a\ wall\.\ Its\ foot\ moves\ out\ at\ (.+?)\ feet\ per\ second\.\ How\ fast,\ in\ square\ feet\ per\ second,\ is\ the\ area\ of\ the\ triangle\ under\ the\ ladder\ changing\ when\ the\ foot\ is\ (.+?)\ feet\ out\?",
    )
    return answer(
        q,
        frac(
            d(
                lambda t: (
                    (int(x) + int(v) * t)
                    * mpmath.sqrt(int(m) ** 2 - (int(x) + int(v) * t) ** 2)
                    / 2
                ),
                0,
            )
        ),
    )


def _s09(q) -> str:
    a, b, g = page(
        q,
        r"A\ searchlight\ at\ \\\(L\\\)\ is\ \\\((.+?)\\\)\ km\ from\ the\ point\ \\\(N\\\)\ of\ a\ straight\ shore\ nearest\ to\ it,\ and\ it\ turns\ at\ \\\((.+?)\\\)\ radians\ per\ minute\.",
        r"FIGURE (.*)",
        r"How\ fast,\ in\ km\ per\ minute,\ does\ the\ lit\ spot\ \\\(S\\\)\ move\ along\ the\ shore\ when\ \\\(\\theta\ =\ \\frac\{\\pi\}\{4\}\\\)\?",
    )
    return answer(q, frac(d(lambda t: int(a) * mpmath.tan(mpmath.pi / 4 + int(b) * t), 0)))


def _s11(q) -> str:
    g, a = page(
        q,
        r"The\ graph\ shows\ the\ radius\ \\\(r\\\),\ in\ centimeters,\ of\ a\ circle\ over\ time\ \\\(t\\\),\ in\ seconds\.",
        r"FIGURE (.*)",
        r"At\ \\\(t\ =\ (.+?)\\\)\ the\ area\ grows\ at\ \\\(k\ \\pi\\\)\ square\ centimeters\ per\ second\.\ What\ is\ \\\(k\\\)\?",
    )
    return answer(
        q, frac(2 * graph_value(graphs(g)["r"], int(a)) * slope_at(graphs(g)["r"], int(a)))
    )


def _s12(q) -> str:
    h, r, j, y, v = page(
        q,
        r"A\ cone\-shaped\ funnel,\ point\ down,\ is\ (.+?)\ cm\ high\ with\ a\ top\ radius\ of\ (.+?)\ cm\.\ It\ drains\ into\ a\ cylindrical\ jar\ of\ radius\ (.+?)\ cm\.\ When\ the\ water\ in\ the\ funnel\ is\ (.+?)\ cm\ deep,\ its\ depth\ falls\ at\ (.+?)\ cm\ per\ second\.\ How\ fast,\ in\ cm\ per\ second,\ does\ the\ level\ in\ the\ jar\ rise\?",
    )
    return answer(q, frac(Fraction(int(r) * int(y), int(h)) ** 2 * int(v) / int(j) ** 2))


def _s13(q) -> str:
    h, m, s, g = page(
        q,
        r"A\ ball\ drops\ from\ \\\((.+?)\\\)\ feet,\ with\ height\ \\\(64\ \-\ 16t\^\{2\}\\\)\.\ A\ lamp\ \\\((.+?)\\\)\ feet\ high\ stands\ \\\((.+?)\\\)\ feet\ from\ the\ path\ of\ the\ ball,\ level\ with\ its\ start\.",
        r"FIGURE (.*)",
        r"At\ what\ speed,\ in\ feet\ per\ second,\ does\ the\ ball's\ shadow\ move\ on\ the\ ground\ at\ \\\(t\ =\ 1\\\)\?",
    )
    return answer(q, frac(abs(d(lambda t: int(s) * int(m) / (16 * t**2), 1))) if h == m else "no")


def _s14(q) -> str:
    page(
        q,
        r"A\ cylinder\ has\ radius\ \\\(r\\\)\ and\ height\ \\\(h\\\),\ with\ \\\(r\\\)\ growing\ and\ \\\(h\\\)\ shrinking\ so\ that\ \\\(\\frac\{dh\}\{dt\}\ =\ \-\\frac\{dr\}\{dt\}\\\)\.\ At\ what\ value\ of\ \\\(\\frac\{r\}\{h\}\\\)\ is\ its\ volume\ not\ changing\?",
    )
    return answer(q, frac(next(Fraction(k, 2) for k in range(1, 9) if 2 * 1 - Fraction(k, 2) == 0)))


def _s15(q) -> str:
    w, v, g, h = page(
        q,
        r"The\ graph\ shows\ the\ floor\ of\ a\ pool\ from\ the\ side,\ with\ \\\(x\\\)\ and\ the\ height\ \\\(h\\\)\ in\ meters\.\ The\ pool\ is\ (.+?)\ meters\ wide,\ measured\ at\ right\ angles\ to\ this\ view,\ and\ water\ is\ pumped\ in\ at\ (.+?)\ cubic\ meters\ per\ minute\.",
        r"FIGURE (.*)",
        r"The\ bottom\ at\ \\\(x\ =\ 0\\\)\ is\ the\ lowest\ point,\ and\ the\ floor\ rises\ to\ the\ flat\ shelf\ at\ height\ 3\ for\ \\\(x\ \\ge\ 6\\\)\.\ How\ fast,\ in\ meters\ per\ minute,\ does\ the\ depth\ above\ the\ lowest\ point\ rise\ when\ it\ is\ (.+?)\ meters\?",
    )
    return answer(
        q,
        frac(
            Fraction(int(v))
            / (
                int(w)
                * (
                    next(
                        (x2 - x1) * int(h) / (y2 - y1)
                        for x1, y1, x2, y2, *_ in graphs(g)["h"]
                        if y2 != y1
                    )
                )
            )
        ),
    )


CHECKS = {
    "s06": _s06,
    "s07": _s07,
    "s08": _s08,
    "s09": _s09,
    "s11": _s11,
    "s12": _s12,
    "s13": _s13,
    "s14": _s14,
    "s15": _s15,
}
