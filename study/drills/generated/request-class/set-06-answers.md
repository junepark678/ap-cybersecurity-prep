# Match a request to an attack class: set 06 answers

Kind `request-class`, seed 6. Back to the [worksheet](set-06.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | No attack indicator |
| 2 | D | Buffer overflow attempt |
| 3 | D | Directory traversal |
| 4 | A | Buffer overflow attempt |
| 5 | D | No attack indicator |
| 6 | D | Directory traversal |
| 7 | B | Cross-site scripting (XSS) |
| 8 | B | Directory traversal |
| 9 | B | Directory traversal |
| 10 | B | No attack indicator |
| 11 | C | SQL injection |
| 12 | A | Buffer overflow attempt |

## Working

1. **A.** The value holds ordinary words, the path has no parent step, the size is normal.
2. **D.** The request is 11,519 bytes, far above the normal size.
3. **D.** The get path climbs with parent-directory (`..`) steps.
4. **A.** The request is 23,648 bytes, far above the normal size.
5. **D.** The value holds ordinary words, the path has no parent step, the size is normal.
6. **D.** The get path climbs with parent-directory (`..`) steps.
7. **B.** The value holds a `<script>` tag.
8. **B.** The get path climbs with parent-directory (`..`) steps.
9. **B.** The get path climbs with parent-directory (`..`) steps.
10. **B.** The value holds ordinary words, the path has no parent step, the size is normal.
11. **C.** The value holds sql delimiters and keywords or operators.
12. **A.** The request is 12,558 bytes, far above the normal size.
