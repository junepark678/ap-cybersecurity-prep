# Authoring verification hooks

Run `uv run apcy verify <exam-dir>` against the canonical YAML records.
Passing a directory of exam records, such as `exams/fixtures`, checks each
exam below it. Verify runs at build time. Package validation and FRQ review
have their own checks.

## Registering a hook

1. In the item record, set `verification: {kind: computed, hook: name}`. For a
   conceptual item, use `verification: {kind: none, hook: none}`.
2. Add a function in [verify_hooks.py](../../tools/apcy/verify_hooks.py) and
   register it by name in `HOOKS`. A function accepts one `PrintedItem` with
   the parsed stem, inline or resolved shared stimulus blocks, and option
   blocks in A–D display order.
3. Extract the inputs from the blocks the student sees. Use the same field
   names, units, labels and formats the student sees. Raise `ValueError` if a
   required block or input cannot be parsed. Return one boolean per option.
   The runner has the key and compares it with the letter of the only true
   result. Its error identifies the item and matching letters when relevant.
4. After editing a computed item, run verify and validate. When you move the
   correct text to a different letter, update the key and letter-indexed
   evidence together. The hook can stay as written.

For example, this address hook parses the selector from the stem and checks
each displayed option independently. It uses the plain paragraph helpers in
the hook module.

```python
def address_member(item: PrintedItem) -> list[bool]:
    (selector,) = _stem(item, r"Which address belongs to (.+)\?")
    return [address_matches(_text(option), selector) for option in item.options]
```

Use plain paragraph blocks for these hooks' stems and options. Example
fixtures below include the exact printed wording their hooks parse.
Questions with different wording or block structure can register their own
parsers using the same computation helpers.

## Firewall · `firewall.packet`

The [fixture](../../exams/fixtures/fx-full/items/q01.yaml) asks what happens
to an inbound TCP packet on port 443 from 192.0.2.16 to 198.51.100.8. It shows
these ordered rule rows.

| Action | Direction | Protocol | Port | Source | Destination |
|---|---|---|---|---|---|
| Deny | Inbound | TCP | 440-443 | 192.0.2.0/24 | 198.51.100.8 |
| Allow | Inbound | TCP | 443 | ALL | ALL |

The hook parses the packet and the table, calls `firewall_decision`, and
compares the decision with each option. The first row includes port 443, so
the options Allow, Deny, Defer, Redirect yield false, true, false, false.
Ports and address ranges include both endpoints. An unmatched packet is denied.

## Permissions · `permissions.chmod`

The [fixture](../../exams/fixtures/fx-full/items/q02.yaml) prints a listing
beginning with `-rw-r-----` in a code block and asks for the mode after
`chmod g+w,o=r`. The hook passes the listing and extracted command to
`chmod`. Group gains write and others gain read. The options
`-rw-r-----`, `-rw-rw----`, `-rw-rw-r--`, `-rwxrw-r--` yield false,
false, true, false.

Use `decode_permissions` for the displayed owner, group and others triplets.
The exercise helper accepts three- or four-digit octal modes and explicit
symbolic targets `u`, `g`, `o`, and `a`. Clauses apply left to right. The
symbolic subset uses literal `rwx` permissions and assignment clears the
selected triplet before replacing it.

## Hashes · `hashes.digest`

The [fixture](../../exams/fixtures/fx-full/items/q03.yaml) asks for the
SHA-256 digest of the exact UTF-8 text in its code block, which contains
`abc` with no final newline. The hook extracts the algorithm, encodes the
code block text as UTF-8 and calls `digest_hex`. It uses `digests_equal` to
compare every displayed hexadecimal digest by bytes. Only A matches
`ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad`.
Use `digest_length` for questions asking about bit lengths.

## Addresses · `addresses.member`

The [fixture](../../exams/fixtures/fx-full/items/q04.yaml) asks which address
belongs to `198.51.100.32/28`. The hook calls `address_matches` once per option.
The printed choices end in `100.31`, `100.38`, `100.48` and `101.38` within
`198.51.0.0/16`. Only the second belongs to the given prefix. Membership
includes all addresses between the endpoints. Usable host address questions
need an extra predicate.

## Logs · `logs.web-count`

The [fixture](../../exams/fixtures/fx-full/items/q06.yaml) asks how many
HTTP 404 responses occurred from `2026-02-17T09:00:00` through
`2026-02-17T09:00:02` inclusive. Its compact web log shows statuses 404, 200,
404 and 404 at seconds 00, 01, 02 and 03 respectively. The hook parses the
logical rows with `parse_logs` and calls `count_matching` using a pattern for
the status field. Rows 1 and 3 qualify. The choices 2, 0, 1 and 3 yield true,
false, false, false.

Use the family and row format from the [calibration profile](../../specs/calibration.yaml).
Supply a year for system, authentication and firewall rows. If a timestamp
lacks a zone, use the zone stated in the question or compare naive timestamps
from the same clock. `group_logs` supports source addresses and accounts
where those fields are present. In free-text system and authentication
messages it reads explicit `src=` or `source=` and `user=` or `account=` tokens.

## Keys · `keys.message`

The [fixture](../../exams/fixtures/fx-full/items/q08.yaml) asks which keys
encrypt and decrypt a confidential asymmetric message to Riley. The hook
extracts the scheme and recipient, calls `encryption_keys`, and compares
the ordered pair with every option. The options give private/public,
shared/shared, public/private, and public/public. Only the third matches.
Symmetric flows use the shared key in both roles. Use `keyspace_size` for
questions about the number of possible fixed-length keys with all bit
patterns allowed.

