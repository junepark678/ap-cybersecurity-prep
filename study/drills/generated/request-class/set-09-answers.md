# Match a request to an attack class: set 09 answers

Kind `request-class`, seed 9. Back to the [worksheet](set-09.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | Cross-site scripting (XSS) |
| 2 | B | Cross-site scripting (XSS) |
| 3 | B | Cross-site scripting (XSS) |
| 4 | D | Directory traversal |
| 5 | B | Directory traversal |
| 6 | D | Buffer overflow attempt |
| 7 | A | Cross-site scripting (XSS) |
| 8 | C | No attack indicator |
| 9 | A | SQL injection |
| 10 | D | No attack indicator |
| 11 | D | SQL injection |
| 12 | B | Buffer overflow attempt |

## Working

1. **C.** The value holds a `<script>` tag.
2. **B.** The value holds a `<script>` tag.
3. **B.** The value holds a `<script>` tag.
4. **D.** The get path climbs with parent-directory (`..`) steps.
5. **B.** The get path climbs with parent-directory (`..`) steps.
6. **D.** The request is 18,216 bytes, far above the normal size.
7. **A.** The value holds a `<script>` tag.
8. **C.** The value holds ordinary words, the path has no parent step, the size is normal.
9. **A.** The value holds sql delimiters and keywords or operators.
10. **D.** The value holds ordinary words, the path has no parent step, the size is normal.
11. **D.** The value holds sql delimiters and keywords or operators.
12. **B.** The request is 15,130 bytes, far above the normal size.
