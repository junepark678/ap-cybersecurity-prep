# Match a request to an attack class: set 10 answers

Kind `request-class`, seed 10. Back to the [worksheet](set-10.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | No attack indicator |
| 2 | C | Buffer overflow attempt |
| 3 | A | SQL injection |
| 4 | D | SQL injection |
| 5 | A | Cross-site scripting (XSS) |
| 6 | A | Directory traversal |
| 7 | D | SQL injection |
| 8 | C | Cross-site scripting (XSS) |
| 9 | B | Directory traversal |
| 10 | C | Cross-site scripting (XSS) |
| 11 | A | SQL injection |
| 12 | C | Cross-site scripting (XSS) |

## Working

1. **C.** The value holds ordinary words, the path has no parent step, the size is normal.
2. **C.** The request is 23,137 bytes, far above the normal size.
3. **A.** The value holds sql delimiters and keywords or operators.
4. **D.** The value holds sql delimiters and keywords or operators.
5. **A.** The value holds a `<script>` tag.
6. **A.** The get path climbs with parent-directory (`..`) steps.
7. **D.** The value holds sql delimiters and keywords or operators.
8. **C.** The value holds a `<script>` tag.
9. **B.** The get path climbs with parent-directory (`..`) steps.
10. **C.** The value holds a `<script>` tag.
11. **A.** The value holds sql delimiters and keywords or operators.
12. **C.** The value holds a `<script>` tag.
