# Match a request to an attack class: set 05 answers

Kind `request-class`, seed 5. Back to the [worksheet](set-05.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | SQL injection |
| 2 | A | SQL injection |
| 3 | D | No attack indicator |
| 4 | A | Directory traversal |
| 5 | B | Cross-site scripting (XSS) |
| 6 | B | No attack indicator |
| 7 | C | Directory traversal |
| 8 | A | Cross-site scripting (XSS) |
| 9 | B | Buffer overflow attempt |
| 10 | A | Buffer overflow attempt |
| 11 | D | No attack indicator |
| 12 | D | Directory traversal |

## Working

1. **B.** The value holds sql delimiters and keywords or operators.
2. **A.** The value holds sql delimiters and keywords or operators.
3. **D.** The value holds ordinary words, the path has no parent step, the size is normal.
4. **A.** The get path climbs with parent-directory (`..`) steps.
5. **B.** The value holds a `<script>` tag.
6. **B.** The value holds ordinary words, the path has no parent step, the size is normal.
7. **C.** The get path climbs with parent-directory (`..`) steps.
8. **A.** The value holds a `<script>` tag.
9. **B.** The request is 19,539 bytes, far above the normal size.
10. **A.** The request is 11,301 bytes, far above the normal size.
11. **D.** The value holds ordinary words, the path has no parent step, the size is normal.
12. **D.** The get path climbs with parent-directory (`..`) steps.
