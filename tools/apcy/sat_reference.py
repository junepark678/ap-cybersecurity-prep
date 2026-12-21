"""Student-facing SAT Math reference rows, reusable by the separate solve packet."""

# ruff: noqa: E501 -- the generated Markdown table keeps each fact on one row.

ROWS = (
    ("Rectangle area", r"\(A = \ell w\); \(\ell\) is length and \(w\) is width."),
    ("Triangle area", r"\(A = \frac{1}{2}bh\); \(b\) is base and \(h\) is perpendicular height."),
    ("Circle area", r"\(A = \pi r^2\); \(r\) is radius."),
    ("Circle circumference", r"\(C = 2\pi r\); \(r\) is radius."),
    ("Right triangle", r"\(a^2 + b^2 = c^2\); \(a,b\) are legs and \(c\) is the hypotenuse."),
    ("30°, 60°, 90° triangle", r"Opposite 30°, 60°, 90°: \(x, x\sqrt{3}, 2x\)."),
    ("45°, 45°, 90° triangle", r"Legs opposite 45°: \(s,s\); hypotenuse: \(s\sqrt{2}\)."),
    ("Rectangular prism volume", r"\(V = \ell wh\); \(\ell,w,h\) are length, width and height."),
    ("Cylinder volume", r"\(V = \pi r^2h\); \(r\) is base radius and \(h\) is height."),
    ("Sphere volume", r"\(V = \frac{4}{3}\pi r^3\); \(r\) is radius."),
    ("Cone volume", r"\(V = \frac{1}{3}\pi r^2h\); \(r\) is base radius and \(h\) is height."),
    (
        "Rectangular pyramid volume",
        r"\(V = \frac{1}{3}\ell wh\); \(\ell,w\) are base dimensions and \(h\) is height.",
    ),
    ("Full turn", r"360° or \(2\pi\) radians."),
    ("Interior angles of a triangle", "The three interior angles sum to 180°."),
)

REFERENCE = "\n".join((
    "# Math reference sheet",
    "",
    "| Quantity | Formula or fact |",
    "|---|---|",
    *(f"| {title} | {fact} |" for title, fact in ROWS),
    "",
))
