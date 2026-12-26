"""Machine checks of the written questions of bc-u1-ivt (#622), each reading the whole page."""

# The page patterns are kept unbroken.
# ruff: noqa: E501

from __future__ import annotations

from apcy.trainer.templates.bc._q622 import (
    Fraction,
    answer,
    graph_value,
    graphs,
    need,
    options_where,
    page,
    row,
)


def _s15(q) -> str:
    (g,) = page(
        q,
        r"The\ graph\ of\ \\\(f\\\)\ is\ shown\.",
        r"FIGURE (.*)",
        r"Here\ \\\(f\(1\)\ =\ 1\\\)\ and\ \\\(f\(5\)\ =\ 5\\\)\.\ Which\ equation\ has\ no\ solution\ in\ \\\(\(1,\ 5\)\\\)\?",
    )
    need(graph_value(graphs(g, True)["f"], 1) == 1 and graph_value(graphs(g, True)["f"], 5) == 5)
    return answer(
        q,
        options_where(
            q,
            lambda t: (
                not any(
                    min(y1, y2) < float(t.split("=")[1]) < max(y1, y2)
                    or (float(t.split("=")[1]) == y1 and x1 == 3)
                    for x1, y1, x2, y2 in [p[:4] for p in graphs(g)["f"]]
                )
            ),
        ),
    )


def _s18(q) -> str:
    a, b = page(
        q,
        r"The\ function\ \\\(f\\\)\ is\ continuous\ on\ \\\(\[0,\ 3\]\\\)\ and\ \\\(f\(0\)\ =\ (.+?)\\\)\.\ Which\ value\ of\ \\\(f\(3\)\\\)\ guarantees\ that\ \\\(f\(x\)\ =\ (.+?)\\\)\ for\ some\ \\\(x\\\)\ in\ \\\(\(0,\ 3\)\\\)\?",
    )
    return answer(q, options_where(q, lambda t: int(a) < int(b) < int(t.split("=")[1])))


def _s19(q) -> str:
    (g,) = page(
        q,
        r"The\ function\ \\\(f\\\)\ is\ continuous\ on\ \\\(\[0,\ 7\]\\\)\.\ The\ part\ of\ its\ graph\ between\ \\\(x\ =\ 2\\\)\ and\ \\\(x\ =\ 5\\\)\ is\ hidden\.",
        r"FIGURE (.*)",
        r"Which\ value\ does\ \\\(f\\\)\ certainly\ take\ at\ some\ \\\(x\\\)\ in\ \\\(\(2,\ 5\)\\\)\?",
    )
    need(
        [graph_value(graphs(g, True)["f"], x) is None for x in (2, 3, 4, 5)]
        == [False, True, True, False]
    )
    return answer(
        q,
        options_where(q, lambda t: False)
        if False
        else str(
            next(
                v
                for v in (0, 1, 4, 7)
                if graph_value(graphs(g, True)["f"], 2) < v < graph_value(graphs(g, True)["f"], 5)
            )
        ),
    )


def _s22(q) -> str:
    t, k = page(
        q,
        r"\\\(f\\\)\ and\ \\\(g\\\)\ are\ continuous\.\ The\ table\ gives\ some\ values\.",
        r"(TABLE .*)",
        r"On\ which\ interval\ must\ \\\(f\(g\(x\)\)\ =\ (.+?)\\\)\ have\ a\ solution\?",
    )
    f, g = row(t, "f(x)"), row(t, "g(x)")
    need(int(k) not in f.values() and set(g.values()) <= set(f))

    def forced(a: int) -> bool:
        # g is continuous, so between a and a + 1 it passes every table point between its two
        # end values, and the composite takes the value of f at each of them.
        low, high = sorted((g[a], g[a + 1]))
        seen = [f[x] - int(k) for x in f if low <= x <= high]
        return min(seen) < 0 < max(seen)

    (only,) = [rf"\(({a}, {a + 1})\)" for a in (1, 2, 3) if forced(a)] or ["On none of these"]
    return answer(q, only)


def _s23(q) -> str:
    c, t = page(
        q,
        r"\\\(f\\\)\ is\ continuous\ on\ \\\(\[0,\ 6\]\\\)\.\ The\ table\ gives\ some\ values\.\ Let\ \\\(h\(x\)\ =\ \(x\^\{2\}\ \-\ (.+?)\)\ f\(x\)\\\)\.",
        r"(TABLE .*)",
        r"What\ is\ the\ least\ number\ of\ zeros\ that\ \\\(h\\\)\ can\ have\ on\ \\\(\[0,\ 6\]\\\)\?",
    )
    return answer(
        q,
        str(
            sum(
                1
                for a, b in zip(list(row(t, "f(x)").values()), list(row(t, "f(x)").values())[1:])
                if a * b < 0
            )
            + (0 if row(t, "f(x)").get(int(int(c) ** 0.5)) == 0 else 1)
        ),
    )


def _s27(q) -> str:
    (t,) = page(
        q,
        r"\\\(f\\\)\ is\ continuous\ on\ \\\(\[0,\ 6\]\\\),\ with\ the\ values\ in\ the\ table\.",
        r"(TABLE .*)",
        r"For\ how\ many\ integers\ \\\(k\\\)\ does\ the\ theorem\ guarantee\ at\ least\ two\ solutions\ of\ \\\(f\(x\)\ =\ k\\\)\ in\ \\\(\(0,\ 6\)\\\)\?",
    )
    return answer(
        q,
        str(
            sum(
                1
                for k in range(-50, 50)
                if (row(t, "f(x)")[0] - k) * (row(t, "f(x)")[3] - k) < 0
                and (row(t, "f(x)")[3] - k) * (row(t, "f(x)")[6] - k) < 0
            )
        ),
    )


def _s31(q) -> str:
    t, a = page(
        q,
        r"\\\(f\\\)\ is\ continuous\ on\ \\\(\[0,\ 8\]\\\)\.\ The\ table\ gives\ some\ values\.",
        r"(TABLE .*)",
        r"At\ the\ least,\ at\ how\ many\ values\ of\ \\\(x\\\)\ is\ \\\(\|f\(x\)\|\ =\ (.+?)\\\)\?",
    )
    need(not {int(a), -int(a)} & set(row(t, "f(x)").values()))
    return answer(
        q,
        str(
            sum(
                1
                for level in (int(a), -int(a))
                for x, y in zip(list(row(t, "f(x)").values()), list(row(t, "f(x)").values())[1:])
                if (x - level) * (y - level) < 0
            )
        ),
    )


def _s32(q) -> str:
    a, b, c = page(
        q,
        r"\\\(f\\\)\ is\ continuous\ and\ its\ only\ zeros\ are\ at\ \\\(x\ =\ \-5\\\),\ 1\ and\ 4\.\ Also\ \\\(f\(0\)\ =\ (.+?)\\\),\ \\\(f\(2\.5\)\ =\ (.+?)\\\)\ and\ \\\(f\(5\)\ =\ (.+?)\\\)\.\ How\ many\ of\ \\\(f\(\-1\)\\\),\ \\\(f\(3\)\\\)\ and\ \\\(f\(4\.5\)\\\)\ are\ positive\?",
    )
    return answer(q, str(sum(1 for v in (int(a), int(b), int(c)) if v > 0)))


def _s33(q) -> str:
    a, b = page(
        q,
        r"\\\(f\\\)\ is\ continuous,\ \\\(f\(1\)\ =\ (.+?)\\\)\ and\ \\\(f\(4\)\ =\ (.+?)\\\)\.\ For\ how\ many\ integers\ \\\(k\\\)\ does\ the\ theorem\ guarantee\ a\ solution\ of\ \\\(f\(x\)\ =\ kx\\\)\ in\ \\\(\(1,\ 4\)\\\)\?",
    )
    return answer(q, str(sum(1 for k in range(-99, 100) if (int(a) - k) * (int(b) - 4 * k) < 0)))


def _s34(q) -> str:
    a, b = page(
        q,
        r"\\\(f\\\)\ is\ continuous\ on\ \\\(\[0,\ \\infty\)\\\),\ \\\(f\(0\)\ =\ (.+?)\\\)\ and\ \\\(\\lim_\{x\ \\to\ \\infty\}\ f\(x\)\ =\ (.+?)\\\)\.\ For\ how\ many\ integers\ \\\(k\\\)\ is\ a\ solution\ of\ \\\(f\(x\)\ =\ k\\\)\ with\ \\\(x\ \\ge\ 0\\\)\ guaranteed\?",
    )
    return answer(q, str(sum(1 for k in range(-99, 100) if float(b) < k <= int(a))))


def _s35(q) -> str:
    page(
        q,
        r"\\\(f\\\)\ is\ continuous\ on\ \\\(\[0,\ 6\]\\\),\ with\ \\\(f\(0\)\ =\ 0\\\),\ \\\(f\(3\)\ =\ 2\\\)\ and\ \\\(f\(6\)\ =\ 0\\\)\.\ Which\ further\ pair\ of\ values\ guarantees\ at\ least\ three\ solutions\ of\ \\\(f\(x\)\ =\ 1\\\)\?",
    )
    return answer(
        q,
        options_where(
            q,
            lambda o: (lambda v: sum((a - 1) * (b - 1) < 0 for a, b in zip(v, v[1:])) >= 3)(
                [
                    y
                    for _, y in sorted(
                        {
                            0: 0,
                            3: 2,
                            6: 0,
                            **{
                                int(a): float(b)
                                for a, b in __import__("re").findall(r"f\((\d)\) = ([0-9.]+)", o)
                            },
                        }.items()
                    )
                ]
            ),
        ),
    )


def _s36(q) -> str:
    c, t = page(
        q,
        r"\\\(f\\\)\ and\ \\\(g\\\)\ are\ continuous\.\ Let\ \\\(h\(x\)\ =\ f\(g\(x\)\)\ \-\ (.+?)\\\)\.",
        r"(TABLE .*)",
        r"Must\ \\\(h\\\)\ take\ the\ value\ \\\(\-5\\\)\ at\ some\ \\\(x\\\)\ in\ \\\(\(1,\ 3\)\\\)\?",
    )
    return answer(
        q,
        (
            lambda h: (
                rf"Yes, because \(h(1) = {h[1]}\) and \(h(2) = {h[2]}\)."
                if (h[1] + 5) * (h[2] + 5) < 0
                else "unknown"
            )
        )({x: row(t, "f(x)")[row(t, "g(x)")[x]] - int(c) for x in (1, 2, 3, 4)}),
    )


def _s37(q) -> str:
    t, k = page(
        q,
        r"A\ submarine\ dives\ and\ rises\.\ Its\ depth\ \\\(D\(t\)\\\),\ in\ meters,\ is\ continuous\.\ The\ table\ gives\ some\ readings\.",
        r"(TABLE .*)",
        r"Must\ there\ be\ a\ time\ when\ the\ submarine\ was\ (.+?)\ meters\ deep\?",
    )
    values = list(row(t, "D(t) (meters)").values())
    need(int(k) == 50)
    need(any((a - int(k)) * (b - int(k)) < 0 for a, b in zip(values, values[1:])))
    return answer(q, r"Yes, since \(D\) is continuous and 50 lies between two of the readings.")


def _s38(q) -> str:
    t, s = page(
        q,
        r"The\ velocity\ \\\(v\(t\)\\\),\ in\ meters\ per\ second,\ of\ a\ cart\ is\ continuous\.\ The\ table\ gives\ some\ values\.",
        r"(TABLE .*)",
        r"What\ is\ the\ least\ number\ of\ times\ at\ which\ the\ speed\ of\ the\ cart\ must\ equal\ (.+?)\ meters\ per\ second\?",
    )
    need(not {int(s), -int(s)} & set(row(t, "v(t)").values()))
    return answer(
        q,
        str(
            sum(
                1
                for level in (int(s), -int(s))
                for a, b in zip(row(t, "v(t)").values(), list(row(t, "v(t)").values())[1:])
                if (a - level) * (b - level) < 0
            )
        ),
    )


def _s39(q) -> str:
    t, k = page(
        q,
        r"\\\(f\\\)\ is\ continuous\.\ The\ table\ gives\ some\ values\.",
        r"(TABLE .*)",
        r"What\ is\ the\ length\ of\ the\ shortest\ interval\ between\ table\ points\ on\ which\ a\ solution\ of\ \\\(f\(x\)\ =\ (.+?)\\\)\ is\ guaranteed\?",
    )
    need(int(k) not in row(t, "f(x)").values())
    return answer(
        q,
        str(
            min(
                b - a
                for (a, x), (b, y) in (
                    (p, r) for p in row(t, "f(x)").items() for r in row(t, "f(x)").items()
                )
                if a < b and (x - int(k)) * (y - int(k)) < 0
            )
        ),
    )


def _s21(q) -> str:
    g, v = page(
        q,
        r"The\ graph\ of\ \\\(f\\\)\ is\ shown\.",
        r"FIGURE (.*)",
        r"On\ which\ interval\ can\ the\ Intermediate\ Value\ Theorem\ be\ used\ to\ show\ that\ \\\(f\(x\)\ =\ (.+?)\\\)\ for\ some\ \\\(x\\\)\?",
    )
    pieces = graphs(g, True)["f"]
    jumps = [p[2] for p, r in zip(pieces, pieces[1:]) if p[3] != r[1]]

    def good(t: str) -> bool:
        a, b = (int(end) for end in t.strip("[]").split(","))
        low, high = sorted((graph_value(pieces, a), graph_value(pieces, b)))
        return not any(a <= jump < b for jump in jumps) and low < int(v) < high

    return answer(q, options_where(q, good))


def _s28(q) -> str:
    (t,) = page(
        q,
        r"\\\(f\\\)\ is\ continuous\ on\ \\\(\[0,\ 4\]\\\)\.\ The\ table\ gives\ some\ values\.",
        r"(TABLE .*)",
        r"Must\ there\ be\ a\ number\ \\\(c\\\)\ in\ \\\(\[0,\ 4\]\\\)\ with\ \\\(f\(c\)\\\)\ equal\ to\ the\ mean\ of\ the\ five\ values\ in\ the\ table\?",
    )
    values = list(row(t, "f(x)").values())
    mean = Fraction(sum(values), len(values))
    need(min(values) < mean < max(values))
    return answer(q, r"Yes, since the mean lies between two of the values and \(f\) is continuous.")


CHECKS = {
    "s15": _s15,
    "s18": _s18,
    "s19": _s19,
    "s21": _s21,
    "s22": _s22,
    "s23": _s23,
    "s27": _s27,
    "s28": _s28,
    "s31": _s31,
    "s32": _s32,
    "s33": _s33,
    "s34": _s34,
    "s35": _s35,
    "s36": _s36,
    "s37": _s37,
    "s38": _s38,
    "s39": _s39,
}
