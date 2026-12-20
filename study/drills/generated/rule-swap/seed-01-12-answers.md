# When does rule order matter? — answers

Seed 1 · 12 problems · [Worksheet](seed-01-12.md)

1. **`before: rule 30 — Allow / after: rule 60 — Deny`** · Rule 60 is now the earliest row that matches. The action changes.

2. **`before: rule 4 — Allow / after: rule 5 — Deny`** · Rule 5 is now the earliest row that matches. The action changes.

3. **`before: rule 30 — Allow / after: rule 50 — Allow`** · Rule 50 is now the earliest row that matches. The action stays the same.

4. **`before: rule 2 — Deny / after: rule 3 — Deny`** · Rule 3 is now the earliest row that matches. The action stays the same.

5. **`before: rule 30 — Deny / after: rule 40 — Allow`** · Rule 40 is now the earliest row that matches. The action changes.

6. **`before: rule 2 — Allow / after: rule 4 — Deny`** · Rule 4 is now the earliest row that matches. The action changes.

7. **`before: rule 2 — Allow / after: rule 3 — Deny`** · Rule 3 is now the earliest row that matches. The action changes.

8. **`before: rule 20 — Deny / after: rule 40 — Deny`** · Rule 40 is now the earliest row that matches. The action stays the same.

9. **`before: rule 2 — Allow / after: rule 3 — Allow`** · Rule 3 is now the earliest row that matches. The action stays the same.

10. **`before: rule 3 — Allow / after: rule 4 — Deny`** · Rule 4 is now the earliest row that matches. The action changes.

11. **`before: rule 20 — Allow / after: rule 50 — Deny`** · Rule 50 is now the earliest row that matches. The action changes.

12. **`before: rule 20 — Deny / after: rule 30 — Allow`** · Rule 30 is now the earliest row that matches. The action changes.
