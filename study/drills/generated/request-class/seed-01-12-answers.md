# Read a redacted request — answers

Seed 1 · 12 problems · [Worksheet](seed-01-12.md)

1. **`7,794 bytes — below the cutoff`** · Compare request_bytes (206) with 8,000. The first line gives response bytes. Ordinary words, a plain path and a normal request size.

2. **`7,754 bytes — below the cutoff`** · Compare request_bytes (246) with 8,000. The first line gives response bytes. Ordinary words, a plain path and a normal request size.

3. **`label value — script tag`** · The value contains a script tag.

4. **`term value — script tag`** · The value contains a script tag.

5. **`code value — quote and database keyword`** · A quote accompanies a database keyword.

6. **`request path — parent step in a GET request`** · The GET path steps up a directory.

7. **`7,440 bytes — below the cutoff`** · Compare request_bytes (560) with 8,000. The first line gives response bytes. Ordinary words, a plain path and a normal request size.

8. **`code value — script tag`** · The value contains a script tag.

9. **`6,347 bytes — above the cutoff`** · Compare request_bytes (14,347) with 8,000. The first line gives response bytes. Check whether the program writes past a buffer when handling that input.

10. **`7,278 bytes — above the cutoff`** · Compare request_bytes (15,278) with 8,000. The first line gives response bytes. Check whether the program writes past a buffer when handling that input.

11. **`6,033 bytes — below the cutoff`** · Compare request_bytes (1,967) with 8,000. The first line gives response bytes. Ordinary words, a plain path and a normal request size.

12. **`request path — parent step in a GET request`** · The GET path steps up a directory.
