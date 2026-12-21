"""Original Math reference facts shared by the print set and student solve packets."""

SECTIONS = (
    (
        "Plane figures",
        (
            ("Rectangle area", r"\(A = \ell w\)", r"\(\ell\) is length and \(w\) is width."),
            (
                "Triangle area",
                r"\(A = \frac{1}{2}bh\)",
                r"\(b\) is base and \(h\) is perpendicular height.",
            ),
            ("Circle area", r"\(A = \pi r^2\)", r"\(r\) is the radius."),
            ("Circle circumference", r"\(C = 2\pi r\)", r"\(r\) is the radius."),
        ),
    ),
    (
        "Right triangles",
        (
            (
                "Pythagorean theorem",
                r"\(a^2 + b^2 = c^2\)",
                r"\(a,b\) are legs and \(c\) is the hypotenuse.",
            ),
            (
                "30°, 60°, 90°",
                r"\(x, x\sqrt{3}, 2x\)",
                "The side lengths are opposite the angles in the order shown.",
            ),
            (
                "45°, 45°, 90°",
                r"\(s, s, s\sqrt{2}\)",
                r"Both legs have length \(s\). The hypotenuse is \(s\sqrt{2}\).",
            ),
        ),
    ),
    (
        "Volumes",
        (
            (
                "Rectangular prism",
                r"\(V = \ell wh\)",
                r"\(\ell,w,h\) are length, width and height.",
            ),
            ("Cylinder", r"\(V = \pi r^2h\)", r"\(r\) is the base radius and \(h\) is height."),
            ("Sphere", r"\(V = \frac{4}{3}\pi r^3\)", r"\(r\) is the radius."),
            (
                "Cone",
                r"\(V = \frac{1}{3}\pi r^2h\)",
                r"\(r\) is the base radius and \(h\) is height.",
            ),
            (
                "Rectangular pyramid",
                r"\(V = \frac{1}{3}\ell wh\)",
                r"The base measures \(\ell\) by \(w\). The height is \(h\).",
            ),
        ),
    ),
    (
        "Angles",
        (
            ("Full turn", r"360° or \(2\pi\) radians", "One revolution around a point."),
            ("Triangle", "180°", "Sum of the three interior angles."),
        ),
    ),
)


def markdown() -> str:
    lines = ["# Math reference sheet"]
    for heading, rows in SECTIONS:
        lines.extend(("", f"| {heading} | Formula or fact | Notation |", "|---|---|---|"))
        lines.extend(f"| {label} | {fact} | {note} |" for label, fact, note in rows)
    return "\n".join(lines) + "\n"
