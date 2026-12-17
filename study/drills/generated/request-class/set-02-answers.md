# Match a request to an attack class: set 02 answers

Kind `request-class`, seed 2. Back to the [worksheet](set-02.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | SQL injection |
| 2 | D | Buffer overflow attempt |
| 3 | B | Buffer overflow attempt |
| 4 | C | Directory traversal |
| 5 | C | Buffer overflow attempt |
| 6 | C | Buffer overflow attempt |
| 7 | C | No attack indicator |
| 8 | B | Buffer overflow attempt |
| 9 | C | Buffer overflow attempt |
| 10 | B | Cross-site scripting (XSS) |
| 11 | D | Cross-site scripting (XSS) |
| 12 | B | Buffer overflow attempt |

## Working

1. **D.** The value holds sql delimiters and keywords or operators.
2. **D.** The request is 20,431 bytes, far above the normal size.
3. **B.** The request is 8,010 bytes, far above the normal size.
4. **C.** The get path climbs with parent-directory (`..`) steps.
5. **C.** The request is 20,436 bytes, far above the normal size.
6. **C.** The request is 21,300 bytes, far above the normal size.
7. **C.** The value holds ordinary words, the path has no parent step, the size is normal.
8. **B.** The request is 13,853 bytes, far above the normal size.
9. **C.** The request is 8,760 bytes, far above the normal size.
10. **B.** The value holds a `<script>` tag.
11. **D.** The value holds a `<script>` tag.
12. **B.** The request is 23,114 bytes, far above the normal size.
