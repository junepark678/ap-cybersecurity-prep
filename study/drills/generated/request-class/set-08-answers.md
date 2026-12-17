# Match a request to an attack class: set 08 answers

Kind `request-class`, seed 8. Back to the [worksheet](set-08.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | Buffer overflow attempt |
| 2 | D | Cross-site scripting (XSS) |
| 3 | C | No attack indicator |
| 4 | C | Cross-site scripting (XSS) |
| 5 | A | Cross-site scripting (XSS) |
| 6 | A | Cross-site scripting (XSS) |
| 7 | D | Directory traversal |
| 8 | D | Buffer overflow attempt |
| 9 | B | Buffer overflow attempt |
| 10 | B | Directory traversal |
| 11 | C | Buffer overflow attempt |
| 12 | C | Buffer overflow attempt |

## Working

1. **D.** The request is 12,126 bytes, far above the normal size.
2. **D.** The value holds a `<script>` tag.
3. **C.** The value holds ordinary words, the path has no parent step, the size is normal.
4. **C.** The value holds a `<script>` tag.
5. **A.** The value holds a `<script>` tag.
6. **A.** The value holds a `<script>` tag.
7. **D.** The get path climbs with parent-directory (`..`) steps.
8. **D.** The request is 18,404 bytes, far above the normal size.
9. **B.** The request is 8,886 bytes, far above the normal size.
10. **B.** The get path climbs with parent-directory (`..`) steps.
11. **C.** The request is 12,162 bytes, far above the normal size.
12. **C.** The request is 9,348 bytes, far above the normal size.
