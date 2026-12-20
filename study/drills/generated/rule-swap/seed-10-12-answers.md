# When does rule order matter? — answers

Seed 10 · 12 problems · [Worksheet](seed-10-12.md)

1. **`before: rule 2 — Allow / after: rule 3 — Deny`** · Rule 3 is now the earliest row that matches. The action changes.

2. **`before: rule 30 — Deny / after: rule 40 — Allow`** · Rule 40 is now the earliest row that matches. The action changes.

3. **`before: rule 20 — Allow / after: rule 40 — Allow`** · Rule 40 is now the earliest row that matches. The action stays the same.

4. **`before: rule 30 — Allow / after: rule 60 — Deny`** · Rule 60 is now the earliest row that matches. The action changes.

5. **`before: rule 20 — Allow / after: rule 40 — Allow`** · Rule 40 is now the earliest row that matches. The action stays the same.

6. **`before: rule 30 — Deny / after: rule 40 — Deny`** · Rule 40 is now the earliest row that matches. The action stays the same.

7. **`before: rule 30 — Deny / after: rule 50 — Allow`** · Rule 50 is now the earliest row that matches. The action changes.

8. **`before: rule 2 — Deny / after: rule 3 — Allow`** · Rule 3 is now the earliest row that matches. The action changes.

9. **`before: rule 20 — Deny / after: rule 40 — Deny`** · Rule 40 is now the earliest row that matches. The action stays the same.

10. **`before: rule 20 — Allow / after: rule 50 — Deny`** · Rule 50 is now the earliest row that matches. The action changes.

11. **`before: rule 30 — Allow / after: rule 60 — Allow`** · Rule 60 is now the earliest row that matches. The action stays the same.

12. **`before: rule 30 — Allow / after: rule 40 — Deny`** · Rule 40 is now the earliest row that matches. The action changes.
