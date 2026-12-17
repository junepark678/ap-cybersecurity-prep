# Match a request to an attack class: set 04 answers

Kind `request-class`, seed 4. Back to the [worksheet](set-04.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | Buffer overflow attempt |
| 2 | B | Buffer overflow attempt |
| 3 | A | Directory traversal |
| 4 | C | SQL injection |
| 5 | C | Buffer overflow attempt |
| 6 | C | No attack indicator |
| 7 | C | Directory traversal |
| 8 | B | Directory traversal |
| 9 | D | Directory traversal |
| 10 | A | Cross-site scripting (XSS) |
| 11 | B | No attack indicator |
| 12 | A | Cross-site scripting (XSS) |

## Working

1. **A.** The request is 8,458 bytes, far above the normal size.
2. **B.** The request is 12,634 bytes, far above the normal size.
3. **A.** The get path climbs with parent-directory (`..`) steps.
4. **C.** The value holds sql delimiters and keywords or operators.
5. **C.** The request is 19,617 bytes, far above the normal size.
6. **C.** The value holds ordinary words, the path has no parent step, the size is normal.
7. **C.** The get path climbs with parent-directory (`..`) steps.
8. **B.** The get path climbs with parent-directory (`..`) steps.
9. **D.** The get path climbs with parent-directory (`..`) steps.
10. **A.** The value holds a `<script>` tag.
11. **B.** The value holds ordinary words, the path has no parent step, the size is normal.
12. **A.** The value holds a `<script>` tag.
