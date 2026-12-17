# Match a request to an attack class: set 01 answers

Kind `request-class`, seed 1. Back to the [worksheet](set-01.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | SQL injection |
| 2 | B | SQL injection |
| 3 | A | Directory traversal |
| 4 | C | No attack indicator |
| 5 | A | Directory traversal |
| 6 | A | SQL injection |
| 7 | B | SQL injection |
| 8 | B | Buffer overflow attempt |
| 9 | A | SQL injection |
| 10 | B | Directory traversal |
| 11 | C | SQL injection |
| 12 | C | Cross-site scripting (XSS) |

## Working

1. **B.** The value holds sql delimiters and keywords or operators.
2. **B.** The value holds sql delimiters and keywords or operators.
3. **A.** The get path climbs with parent-directory (`..`) steps.
4. **C.** The value holds ordinary words, the path has no parent step, the size is normal.
5. **A.** The get path climbs with parent-directory (`..`) steps.
6. **A.** The value holds sql delimiters and keywords or operators.
7. **B.** The value holds sql delimiters and keywords or operators.
8. **B.** The request is 20,066 bytes, far above the normal size.
9. **A.** The value holds sql delimiters and keywords or operators.
10. **B.** The get path climbs with parent-directory (`..`) steps.
11. **C.** The value holds sql delimiters and keywords or operators.
12. **C.** The value holds a `<script>` tag.
