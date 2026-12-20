# Read a redacted request — answers

Seed 5 · 12 problems · [Worksheet](seed-05-12.md)

1. **`7,424 bytes — below the cutoff`** · Compare request_bytes (576) with 8,000. The first line gives response bytes. Ordinary words, a plain path and a normal request size.

2. **`6,301 bytes — below the cutoff`** · Compare request_bytes (1,699) with 8,000. The first line gives response bytes. Ordinary words, a plain path and a normal request size.

3. **`label value — script tag`** · The value contains a script tag.

4. **`code value — quote and database keyword`** · A quote accompanies a database keyword.

5. **`request path — parent step in a GET request`** · The GET path steps up a directory.

6. **`13,492 bytes — above the cutoff`** · Compare request_bytes (21,492) with 8,000. The first line gives response bytes. Check whether the program writes past a buffer when handling that input.

7. **`section value — script tag`** · The value contains a script tag.

8. **`code value — script tag`** · The value contains a script tag.

9. **`term value — quote and database keyword`** · A quote accompanies a database keyword.

10. **`7,753 bytes — above the cutoff`** · Compare request_bytes (15,753) with 8,000. The first line gives response bytes. Check whether the program writes past a buffer when handling that input.

11. **`7,490 bytes — below the cutoff`** · Compare request_bytes (510) with 8,000. The first line gives response bytes. Ordinary words, a plain path and a normal request size.

12. **`7,447 bytes — below the cutoff`** · Compare request_bytes (553) with 8,000. The first line gives response bytes. Ordinary words, a plain path and a normal request size.
