# Match a request to an attack class: set 07 answers

Kind `request-class`, seed 7. Back to the [worksheet](set-07.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | No attack indicator |
| 2 | A | Directory traversal |
| 3 | A | Directory traversal |
| 4 | A | Cross-site scripting (XSS) |
| 5 | C | Buffer overflow attempt |
| 6 | D | No attack indicator |
| 7 | B | SQL injection |
| 8 | A | No attack indicator |
| 9 | B | Directory traversal |
| 10 | A | Buffer overflow attempt |
| 11 | A | Cross-site scripting (XSS) |
| 12 | A | Cross-site scripting (XSS) |

## Working

1. **B.** The value holds ordinary words, the path has no parent step, the size is normal.
2. **A.** The get path climbs with parent-directory (`..`) steps.
3. **A.** The get path climbs with parent-directory (`..`) steps.
4. **A.** The value holds a `<script>` tag.
5. **C.** The request is 17,905 bytes, far above the normal size.
6. **D.** The value holds ordinary words, the path has no parent step, the size is normal.
7. **B.** The value holds sql delimiters and keywords or operators.
8. **A.** The value holds ordinary words, the path has no parent step, the size is normal.
9. **B.** The get path climbs with parent-directory (`..`) steps.
10. **A.** The request is 22,126 bytes, far above the normal size.
11. **A.** The value holds a `<script>` tag.
12. **A.** The value holds a `<script>` tag.
