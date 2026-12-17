# Generated hands-on drills

Unlimited practice for the skills that are pure procedure: reading permissions, applying `chmod`,
tracing packets through rule tables, counting sign-in failures, matching requests to attack
classes, picking keys and comparing keyspaces. Every problem has four options, and the repository's
checking helpers (`tools/apcy/verify/helpers/`) compute which one is right from the printed
problem. Nobody writes an answer key by hand.

## Generate a fresh set

```sh
uv run apcy drills kinds
uv run apcy drills generate --kind chmod-apply --seed 314 --count 12
```

`generate` writes two files to `build/drills/` (change it with `--out DIR`):
`chmod-apply-seed-314.md`, the worksheet, and `chmod-apply-seed-314-answers.md`, the separate
answer page with the option letter, the value and a line of working for each problem. Any whole
number works as a seed. The same kind, seed and count always give the same problems, on any
machine and in any run. Pick a new seed for new problems.

Before anything is written, the output passes the same namespace and safety checks as the
committed sets (see [Safety and namespace](#safety-and-namespace)). The command prints how many
draws it rejected as degenerate or repeated.

## Kinds

| Kind | What the student does | Answer computed with |
| --- | --- | --- |
| `perm-string-to-octal` | Turn a long-listing permission string into its three digits. | `permissions.decode`, `parse_mode_text` |
| `perm-octal-to-string` | Turn three digits into the permission string `ls -l` prints. | `permissions.Mode`, `decode` |
| `chmod-apply` | Apply a symbolic `chmod` (one or two clauses) to a listed file. | `permissions.chmod` |
| `file-access` | Say what one account may do to a file, or which accounts may read, change or run it. | `permissions.decode` (owner, then group, then others) |
| `firewall-trace` | Find the first matching rule for a packet and its verdict. | `firewall.parse_rule_table`, `parse_packet`, `evaluate` |
| `rule-swap` | Find the one swap of two rules that flips a packet's verdict. | `firewall.evaluate` on each swapped table |
| `failed-logins` | Count failed sign-ins per source inside a time window, find the busiest source and name its pattern. | `logs.parse_rows`, `select`, `group_by`, `top` |
| `request-class` | Match one reviewed web request to SQL injection, XSS, directory traversal, a buffer overflow attempt or no indicator. | `drills.requests.indicators` (see below) |
| `key-step` | Name the key one step of a confidential message exchange uses. | `keys.asymmetric_key`, `symmetric_key`, `parse_key_ref` |
| `keyspace` | Compare keyspaces in one algorithm: ratios, average guesses, bits to add, key counts. | `keys.keyspace` |

Each worksheet names the framework objectives and statements its kind practises.

## How an answer is proved

A kind draws raw parameters, poses them as a printed problem, then a separate judge reads only
the printed stem, stimulus and options. It parses the listing, rule table, log rows or key names
with the helpers and asks which options are correct. The generator keeps the problem only when
exactly one option is correct and it is the intended one. Any other result stops generation with
an error and is never redrawn, because it would mean a broken kind. Distractors that are also
correct, or that say the same thing as another option (`2` and `2^1`), are dropped before the
options are shuffled.

The A0.5 helpers have no request classifier. `request-class` therefore uses
`tools/apcy/drills/requests.py`, which applies one rule per framework statement (EK 5.6.E.1 to
5.6.E.4) to the printed line. `failed-logins` names the pattern from the counted rows with the
indicators in EK 4.4.D.1, 4.4.D.3 and 4.4.D.4:

- repeated failures for one card are online guessing against one account;
- failures for at least four different cards within 30 seconds are password spraying;
- a burst the service flags `(preset PIN)` is credential stuffing (the course counts preset and
  default credentials as stuffing).

## Degenerate problems are redrawn

A draw that would make a weak or ambiguous problem raises `Degenerate`, and the generator draws
again from the same seeded stream (up to 400 times per problem). Each kind refuses:

| Kind | Refused draws |
| --- | --- |
| `perm-string-to-octal`, `perm-octal-to-string` | All three classes share one digit, so reading them in the wrong order still works; special bits. |
| `chmod-apply` | A clause that changes nothing, or a command whose clauses cancel out. |
| `file-access` | Every class holds the same rights, or every class (or none) may do the asked action. |
| `firewall-trace` | Every rule gives the same verdict, no rule matches, or no later matching rule disagrees with the first, so order would not matter. |
| `rule-swap` | Every rule gives the same verdict, no rule matches, no swap flips the verdict, or fewer than three swaps leave it unchanged. |
| `failed-logins` | A tie for busiest source, a busiest source that fits no pattern or more than one, ignoring the window would give the same answer, shared timestamps. |
| `request-class` | Indicators of two classes on one line; a size between normal (under 2,000 bytes) and oversized (8,000 or more). |
| `key-step` | Two parties with one name; an asymmetric exchange whose messages all flow one way. |
| `keyspace` | Equal key lengths; a multiplier of 1; keys under two bits. |

A worksheet also never repeats a problem. `tests/test_drills.py` mutates sound draws into each of
these shapes from fixed seeds and checks that every one is refused. It also feeds the generator
25 degenerate draws first and checks that none reaches a worksheet.

## Safety and namespace

Drills use only the scenario reserved for `study` in `registry/scenarios.yaml`: account `mvale`,
Mira Vale, Pinecross Library, host `desk-01` and addresses in `10.42.0.0/16`. Patrons sign in with
five-digit library card numbers, so sign-in logs need no other account names. Groups, file names
and search words are plain library vocabulary that no namespace owns. A test holds the default
pool to the registry.

`apcy registry check`, `apcy lint safety` and `apcy lint style` read every Markdown file under
`study/drills/` (README files excepted), as they do the guides. `apcy drills generate` and
`apcy drills build` run the same checks in memory before writing. They also check that attack
indicators stay inert. A value is printed only as the tokens a reviewer recognizes (a bare
`<script>` tag, SQL delimiters and keywords as separate tokens), and a path stops after its
parent steps with `[omitted]`. No working input, target file or attack step is printed.

## Committed sets and reproducibility

`study/drills/generated/<kind>/set-NN.md` and `set-NN-answers.md` hold ten worksheets of twelve
problems per kind. Set `NN` uses seed `NN`. [`study/drills/generated/README.md`](../../study/drills/generated/README.md)
links them all.

```sh
uv run apcy drills build          # rewrite the committed sets (and remove stale files)
uv run apcy drills build --check  # write nothing; fail on any difference
```

`make check` runs `--check` through `tests/test_drills.py`. It regenerates every set in memory. It
fails when a file differs, is missing, is not produced by the generator, or lacks its pair. It
also fails when the output breaks the namespace, safety or inertness checks. After changing a
kind, the pool or the registry's reservations, run `apcy drills build` and commit the result.

## Adding a kind or a drill family

A kind is a class with `name`, `title`, `coverage`, `intro` and the methods `draw`, `check`,
`pose` and `judge` (`tools/apcy/drills/core.py`). Add it to `KIND_CLASSES` in
`tools/apcy/drills/__init__.py`, add a mutation to `MUTATIONS` in `tests/test_drills.py`, and
rebuild. Other drill families add their own entry to `SUBCOMMANDS` in the same file, so
`apcy drills <family>` grows without changing the existing commands.
