# Verification hooks

Owned by milestone A0.5. This guide is for question drafters. It explains how to prove, by computation, that exactly one printed option of a computable question is correct and that it is the key.

Run it with `uv run apcy verify exams/<exam>` (or a folder of exams). It is also a gate in `make check`, over `exams/fixtures`. Nothing here is shipped in the app: the verifier is build-time tooling in `tools/apcy/verify/`.

## What a hook is

An item's `verification` block says how its key is checked (see `docs/contracts.md`):

```yaml
verification:
  kind: computed          # or: none
  hook: firewall.packet-allowed
```

- `kind: none, hook: none` marks a **conceptual** question. No script can decide it; reviewers judge it. `apcy verify` lists these items apart and never counts them as verified.
- `kind: computed` names a hook, `<helper>.<recipe>`. The hook is a Python function that receives the **printed** item and returns one yes/no per option, in printed order (A, B, C, D): does this option satisfy the question's predicate?

The runner then asserts three things: exactly one option satisfies the predicate, it is the one `key` names, and nothing else is needed. A hook never reads a separate answer array. It cannot: the object it receives (`ParsedItem`, `tools/apcy/verify/items.py`) holds the stem, the stimulus blocks and the four options as printed, and no key, explanation or option evidence.

Consequences for drafters:

- Reorder the options and move the key letter; the hook is untouched and still passes. If it fails, the hook (or the question) was reading position instead of content.
- Change the printed rule table, log or digest and the key is recomputed from the new text. A key can no longer drift away from its stimulus.
- A computed item whose hook is missing, or names an unknown helper or hook, fails.
- Two options satisfying the predicate fail as `not unique`. No option satisfying it fails with the key named. A key on the wrong letter fails with the letter the hook selects. Every message names the item id and the file.

## The recipes

A recipe is a hook with a fixed convention for what the question prints. Follow the convention and name the hook; no code is needed. Each row says what the question must print and which option is selected.

| Hook | The question prints | Satisfying option |
|---|---|---|
| `firewall.packet-allowed` | a rule table; options are packets `Inbound TCP port 22 from 198.51.100.7 [to 192.0.2.10]` | the packet the table lets through |
| `firewall.packet-denied` | as above | the packet that is blocked (implicit final deny included) |
| `firewall.matching-rule` | a rule table; the stem has one packet; options `Rule 4` or `No rule: implicit deny` | the option naming the first matching rule |
| `permissions.chmod-result` | a start mode (listing or octal) and `chmod <mode> <file>`; options are a nine-letter string, a listing, or octal | the mode after the command |
| `hashes.algorithm-of-digest` | one hex digest; options name algorithms | an algorithm whose digest has that many hex characters |
| `hashes.length-matches` | the stem names one algorithm; options are hex strings | the string of exactly that digest length |
| `hashes.real-digest` | the stem names one algorithm and gives the input as an inline code run | the option that is the real digest of that input (UTF-8) |
| `hashes.displayed-equal` / `hashes.displayed-differ` | rows `file - digest`; options name two files | the pair whose displayed digests are equal / differ |
| `addresses.in-network` / `addresses.outside-network` | the stem gives a prefix or range as its first inline code run; options hold one IPv4 address each | the address inside / outside |
| `logs.count-matching` | a log block; the stem gives the text to count as an inline code run and optionally `between HH:MM:SS and HH:MM:SS` | the option holding the count |
| `logs.top-source` / `logs.top-account` | a log block; optional inline code run (pattern) and window | the address / account with the most matching rows (a tie is reported as a defect) |
| `keys.which-key` | the stem describes the flow (`Alice sends ... to Bob`, with or without a signature, or `symmetric`) and asks `Which key encrypts/decrypts/signs/verifies ...?`; options `Bob's private key` or `the shared secret key` | the key the flow calls for |
| `keys.keyspace-size` | the stem states one key length (`a 10-bit key`); options are counts (`1,024`) or powers (`2^10`) | 2 to the power of the length |

Distractors that cannot be read (an option that is not an address, a packet the parser cannot parse) simply do not satisfy the predicate. A **question** the recipe cannot read (no rule table, no inline code run where one is required, a tie for most frequent source) is reported as `could not evaluate the item`, naming the item.

## The helpers

The recipes are thin. The computing lives in `tools/apcy/verify/helpers/`, each helper with its own unit tests (`tests/test_verify_helpers.py`). You use them directly when you write a custom hook. One worked example per helper follows; each block runs as part of the test suite, so it stays true.

### firewall

First match wins, in table order; direction, protocol, port or port range, source and destination (address, range, prefix or `ALL`) are all checked; with no match the implicit final decision applies (deny unless you say otherwise). A rule that is fully covered by an earlier one is shadowed.

```python
from apcy.verify.helpers import firewall as fw

rules = fw.parse_rule_table(
    ["Rule", "Action", "Direction", "Protocol", "Port", "Source"],
    [
        ["1", "Allow", "Inbound", "TCP", "22", "198.51.100.0/24"],
        ["2", "Deny", "Inbound", "TCP", "ALL", "ALL"],
        ["3", "Allow", "Inbound", "TCP", "443", "ALL"],
        ["4", "Allow", "Inbound", "UDP", "1000-1100", "203.0.113.0 - 203.0.113.63"],
    ],
)
ssh = fw.evaluate(rules, fw.parse_packet("Inbound TCP port 22 from 198.51.100.9"))
assert ssh.allowed and ssh.rule.number == 1
https = fw.evaluate(rules, fw.parse_packet("Inbound TCP port 443 from 192.0.2.1"))
assert not https.allowed and https.rule.number == 2        # rule 3 is shadowed by rule 2
assert fw.shadowed_rules(rules) == {3: 2}
edge = fw.evaluate(rules, fw.parse_packet("Inbound UDP port 1100 from 203.0.113.64"))
assert edge.implicit and not edge.allowed                  # one past the range: implicit deny
```

### permissions

`decode` turns a listing string into owner, group and others (and the special bits); `chmod` applies a numeric or symbolic mode the way GNU `chmod` does. When no `who` letter is given, bits in the umask (default 022) are left alone.

```python
from apcy.verify.helpers import permissions as perm

listing = perm.decode("-rw-r-----")
assert listing.owner.letters == "rw-" and listing.group.letters == "r--"
assert listing.others.letters == "---" and listing.mode.octal == "640"

after = perm.chmod(listing.mode, "u+x,g+w,o=r")
assert after.symbolic() == "-rwxrw-r--" and after.octal == "764"
assert perm.chmod(perm.Mode(0o444), "+w").octal == "644"          # umask 022 protects g and o
assert perm.chmod(perm.Mode(0o444), "a+w").octal == "666"
assert perm.chmod(perm.Mode(0o640), "a+X", is_dir=True).octal == "751"
```

### hashes

Digest sizes for MD5, NTHash, SHA-1, SHA-224, SHA-256, SHA-384 and SHA-512 (the table is `DIGEST_BITS`; the framework index names MD5, SHA-1, SHA-256, SHA-512 and NTHash; add a row when it names another function), real digests of stated inputs, and equality of displayed digests (case ignored, length must agree).

```python
from apcy.verify.helpers import hashes as hs

assert [hs.hex_length(name) for name in ("MD5", "SHA-1", "SHA-256")] == [32, 40, 64]
assert hs.algorithms_for_hex_length(64) == ["sha256"]
assert hs.digest("SHA-1", "abc") == "a9993e364706816aba3e25717850c26c9cd0d89d"
assert hs.digests_equal(hs.digest("md5", "one"), hs.digest("md5", "one").upper())
assert not hs.digests_equal(hs.digest("md5", "one"), hs.digest("sha1", "one"))
```

### addresses

Prefix and range membership, ends included, plus `ALL` and IPv6.

```python
from apcy.verify.helpers import addresses as addr

assert addr.in_prefix("198.51.100.127", "198.51.100.64/26")
assert not addr.in_prefix("198.51.100.128", "198.51.100.64/26")
assert addr.in_range("203.0.113.31", "203.0.113.16", "203.0.113.31")
assert addr.AddressSpec.parse("198.51.100.0 - 63").contains("198.51.100.63")
```

### logs

The families of the calibration profile (`arp_log`, `web_log_compact`, `web_log_combined`, `system_log`, `auth_log`, `firewall_log`) parse into rows; `count_matching` takes a pattern and an inclusive time window; `group_by` counts rows per source address or account. A block's own row number `n` is kept; a printed `7 - ` prefix is accepted too.

```python
from datetime import time

from apcy.verify.helpers import logs as lg

rows = lg.parse_rows(
    [
        (1, "Feb 17 18:47:00 gallery sshd[1]: Failed password for root from 203.0.113.9 port 1"),
        (2, "Feb 17 18:47:10 gallery sshd[1]: Failed password for admin from 203.0.113.9 port 2"),
        (3, "Feb 17 18:47:30 gallery sshd[1]: Accepted password for kiosk from 198.51.100.7 port 3"),
        (4, "Feb 17 18:47:31 gallery sshd[1]: Failed password for root from 203.0.113.9 port 4"),
    ]
)
assert lg.count_matching(rows, "Failed password") == 3
assert lg.count_matching(rows, "Failed password", (time(18, 47, 10), time(18, 47, 30))) == 1
failed = lg.select(rows, "Failed password")
assert lg.top(lg.group_by(failed, "source")) == ["203.0.113.9"]
assert lg.top(lg.group_by(failed, "account")) == ["root"]
```

### keys

Which key encrypts and which decrypts in a symmetric or an asymmetric flow (confidentiality, or a signature), and the size of an n-bit keyspace.

```python
from apcy.verify.helpers import keys as ky

assert ky.asymmetric_key("confidentiality", "encrypt", "Alice", "Bob") == ky.KeyRef("public", "Bob")
assert ky.asymmetric_key("confidentiality", "decrypt", "Alice", "Bob") == ky.KeyRef("private", "Bob")
assert ky.asymmetric_key("signature", "sign", "Alice", "Bob") == ky.KeyRef("private", "Alice")
assert ky.symmetric_key("decrypt") == ky.KeyRef("shared")
assert ky.keyspace(10) == 1024
```

## Writing a hook of your own

When no recipe fits, add one. A hook is a function of the printed item; register it under `<helper>.<recipe>` in the module of the helper it uses (`tools/apcy/verify/hooks/<helper>.py`; a new module must also be imported in `hooks/__init__.py`), and unit-test it.

```python
from apcy.verify.helpers import firewall as fw
from apcy.verify.hooks.firewall import rules_of
from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook


@hook("firewall.first-allowing-rule")
def first_allowing_rule(item: ParsedItem) -> list[bool]:
    """Options are rule numbers; the satisfying one is the first rule in the table that allows
    port 22 (the stem prints no packet)."""
    rules = rules_of(item)
    first = next(r.number for r in rules if r.action == "allow" and r.port.contains(22))
    flags = []
    for option in item.options:
        digits = [t for t in option.text.replace(".", " ").split() if t.isdigit()]
        flags.append(len(digits) == 1 and int(digits[0]) == first)
    return flags
```

Rules for a hook:

1. **Read only the printed item.** `item.stem`, `item.stimulus`, `item.options` (printed order), and the conveniences `stem_text`, `printed_text`, `tables()`, `logs()`, `code_blocks()`, `stem_code_runs()`. Do not look up the key or hard-code the answer.
2. **Judge each option on its content, never on its letter.** The test suite rotates and reverses every fixture item's options and re-verifies.
3. **Return four real bools** (a list in A to D order, or a mapping from label). Anything else is reported as a broken hook.
4. **An option you cannot parse is not the answer**: return `False` for it, do not raise. **A question you cannot read is a defect**: raise, with a message that says what the question should print. The runner reports the exception with the item id.
5. **Make ties loud.** If the question has no unique computed answer (two sources tied for most frequent), raise instead of choosing.

## Reading the output

```
apcy verify: ok (16 script-verified, 70 conceptual)
  exams/fixtures/fx-verify: 16 script-verified, 2 conceptual
conceptual in fx-verify (not script-verified): q17, q18
```

A failure prints `<file>: verification: <item id>: <message>` and exits 1. Messages:

| Message | Meaning |
|---|---|
| `key is C but the predicate of hook H selects A (wrong key letter)` | the hook is sound; the key letter is wrong |
| `not unique: options B, D all satisfy the predicate` | the question has two correct answers (or a distractor is correct) |
| `no option satisfies the predicate ... (key is C)` | the computed answer is not printed as an option |
| `unknown helper 'x'` / `unknown hook 'h.y'` | the hook name is not registered |
| `marked computed but no hook is named` | `kind: computed` needs a real hook |
| `could not evaluate the item: ...` | the question does not print what the hook needs |

## Scope

FRQ consistency (earn rules, evidence rows) is not checked here (A0.10). Conceptual correctness belongs to reviewers. The computed items are the ones where a script can say more than a reviewer's eye.
