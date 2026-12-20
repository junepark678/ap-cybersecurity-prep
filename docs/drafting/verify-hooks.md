# Verification hooks

Owned by milestone A0.5. This guide is for question drafters. It explains how to prove, by computation, that exactly one printed option of a computable question is correct and that it is the key.

While drafting, run `uv run apcy verify --partial exams/<exam>` on each exam directory with items. The verifier resolves shared stimuli from that directory and runs the same hooks as for a complete exam. A draft may have gaps in its numbering and may lack a manifest. A manifest that exists must be readable, and each question number must be in its range.

For whole exams, run `uv run apcy verify exams/<exam>` or pass a folder of exams. `make check` verifies the complete fixtures and runs `uv run apcy draft gate` on production drafts. The verifier lives in `tools/apcy/verify/` and runs only at build time.

## Shared event and route exhibits

Use the complete question wording shown in `tests/test_verify_set1.py` for these five recipes. Changing the requested decision requires a corresponding verifier change.

An assessment saying two attacks scored below a percentage uses that option's strict upper bound. Print a destination port in every TCP or UDP choice. The audit recipe distinguishes PNG, JPG, JPEG and GIF images from CSV data. Other file types require extending the recipe before use.

- `logs.reviewed-misses` compares the stated inclusive alert cutoff with every score and alert flag. Use unique ev-number identifiers, Yes/No flags and Malicious/Benign reviews. Both option percentages must be within 0–100%. The supported assessments discuss two correct alerts, a benign score, exactly one named miss or two named misses.
- `logs.image-move` requires one image filename and one account moving it. Print a single system log with batch updates and sshd file audit entries. Moves and copies name their destination, edits and restores include revision and role, and opens name just the file.
  For the original-folder question, precede the log with the distinction between staff action logging and digest alerts. Cross two recorded accounts with both monitoring methods in the four choices. The verifier requires the moving account and the file activity log together. The account-only question still accepts plain usernames.
- `firewall.outbound-request` checks each packet against the requested source IPv4 address and outbound direction as well as the rule table. Print destination ports and default deny.
- `firewall.unfiltered-route` requires a route table with Yes/No checkpoints at the entrance and catalog link. Each named route must appear once in the options. Either firewall limits floods.
- `firewall.service-addition` checks a new inbound image delivery against the services and main rules tables. Print destination ports, default deny and a single IPv4 source. The server protocol and port must uniquely identify the service and no existing rule may cover that flow.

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
| `firewall.packet-allowed` | a rule table; options are packets `Inbound TCP port 22 from 198.51.100.7 [to 192.0.2.10]` (protocol TCP, UDP or ICMP; port 0-65535) | the packet the table lets through |
| `firewall.packet-denied` | as above | the packet that is blocked (implicit final deny included) |
| `firewall.matching-rule` | one packet and a rule table. Use `Rule 4`, `4`, `Implicit deny` or `No rule: implicit deny`. An implicit allow is a readable distractor. | first matching rule, or implicit deny when no rule matches |
| `firewall.overlapping-rules` | a six-column network ACL with inclusive ranges and one TCP or UDP packet, as in [the example](../../tests/test_verify_set5.py). Use `Rule 2 decides. Rule 4 also matches.` | exactly two rules match the packet and the option names both with the deciding rule first. With the stem `Under first-match order, which rule cannot decide the outcome for any packet, and which earlier rule causes this?`, use `Rule 6, because rule 4 matches its traffic first.`: exactly one rule decides no packet, exactly one earlier rule covers it alone, and the option names both |
| `firewall.uncovered-service` | one terminal listing of listeners, inbound rules and the default | the externally bound service whose port no rule covers and whose traffic the default admits |
| `firewall.revoke-ftp` | three outbound Allow actions and the FTP and web ports | the edit that removes FTP to the web server and preserves every other connection |
| `firewall.local-acl` | a host inventory with paths, a local ACL and two clients with different requirements | the device and added rule that stop one client while preserving access for the other |
| `permissions.chmod-result` | one start mode and `chmod <mode> <file>`; options are a nine-letter string, a listing, or octal | the mode after the command |
| `permissions.group-access` | two regular files in one group and a member who owns neither file, using the [sample wording](../../tests/test_verify_group_access.py) | both files must be group-readable, and exactly the files named as editable must be group-writable |
| `permissions.owner-execute` | one script listed by `ls -l` and four single-clause symbolic commands, using the [sample wording](../../tests/test_verify_group_access.py) | the resulting mode grants execute to the owner alone and preserves every other bit |
| `permissions.remaining-change` | a terminal block with `ls -l` for one script, its listing and one symbolic `chmod` already run, and four follow-up entries, using the [sample wording](../../tests/test_verify_remaining_change.py) | the entry whose finding is true after the command and whose single fix leaves the owner able to run and change the script while the group and others can only read it |
| `permissions.group-transition` | a player listing and a numeric `chmod` command on that file | the group triplets before and after the change |
| `permissions.edit-path` | the current listing, authorized editor, file group members and signed-in accounts | the signed-in account with unauthorized write access and the class that grants it |
| `hashes.algorithm-of-digest` | one hex digest; options name algorithms | an algorithm whose digest has that many hex characters |
| `hashes.length-matches` | the stem names one algorithm; options are hex strings | the string of exactly that digest length |
| `hashes.real-digest` | the stem names one algorithm (prose, or an inline code run holding only its name) and gives the input as the one other inline code run | the option that is the real digest of that input (UTF-8) |
| `hashes.displayed-equal` / `hashes.displayed-differ` | rows `file - digest`; options name two files | the pair whose displayed digests are equal / differ |
| `hashes.changed-file` | approved and current digest starts for four files with matching remainders | the file whose two printed prefixes differ |
| `hashes.required-revision` | two approved digest starts per file, the required revision and the current value | the file whose current digest differs from the required revision |
| `hashes.simulation-table` | four simulated sign-ins, three distinct two-digit salt columns and two-digit results, as in [the synthetic example](../../tests/test_verify_simulation.py) | the sign-in whose displayed value under the saved salt equals the printed verifier |
| `addresses.in-network` / `addresses.outside-network` | the stem gives a prefix or range as its first inline code run; options hold one IPv4 address each | the address inside / outside |
| `logs.count-matching` | a log block; the stem gives the text to count as its one inline code run (`Failed password`, or `status=404`) and optionally `between HH:MM:SS and HH:MM:SS`; options are whole numbers | the option holding the count |
| `logs.count-status` | a web-log block (compact or combined); the stem gives one three-digit status as its inline code run and optionally a window | the option holding the number of rows with exactly that status |
| `logs.row-containing` | a log block; the stem gives the text as one inline code run or one double-quoted string; options are row numbers (`3` or `Row 3`) | the option naming the row whose text contains it |
| `logs.time-origin` | four accepted sign-ins, normal hours and two usual addresses | the event outside normal hours that also came from an unexpected address |
| `logs.bid-requests` | one approved project and four requests for bids or public summaries | the two unauthorized requests and how many returned a bid |
| `logs.alert-cutoff` | one replay log, the current cutoff, two inclusive limits and a recommendation for each cutoff | the only cutoff with enough true alerts and no more false alerts than allowed |
| `logs.url-limit` | one inclusive URL limit and four requests with URL and reply lengths | the request whose URL exceeds the limit |
| `logs.url-parts` | two byte counts per request ID and one inclusive URL limit | the ID whose combined URL length exceeds the limit |
| `logs.cookie-only` | four alerts and separate limits for the query, cookie and whole request | the alert whose cookie exceeds its limit while the query and total stay within theirs |
| `logs.unrecognized-device-pair` | four failed sign-ins, two recognized device names and four distinct pairs of dates and periods (format below) | the two attempts on unrecognized devices |
| `logs.alert-timing` | a transfer log with a start, a flag and staff alert, an analyst pause and a proposed response (format below) | the assessment that describes both when the transfer would pause and whether staff would still be alerted |
| `logs.decoy-alert` | file openings and alert receipts on the same clock, with a deadline in seconds | the two row numbers and filename for the opening whose alert arrived within the deadline |
| `logs.decoy-open` | two folders holding identically named files, a planted copy and application actions | an operation that opens the planted copy |
| `logs.copy-warnings` | a file audit log, the prior digest result and a monitored destination | the prediction matching both the repeat warning rule and the logged copy destination |
| `logs.top-source` / `logs.top-account` | a log block; optional inline code run (pattern) and window; options are one address / one account name each | the address / account with the most matching rows (a tie is reported as a defect) |
| `logs.door-duration` | normal opening times for each door and a badge scan log | the door and badge whose opening exceeds that door's maximum |
| `logs.camera-clip` | a direction, zone, motion alert time, window and camera log | the camera showing that movement in that zone within the inclusive window, or for a closed zone the clip whose recorded action confirms a breach, with what it shows |
| `logs.badge-travel` | two synchronized card scans and the travel time between sites | an attack that can account for both grants |
| `logs.visitor-escort` | a staff escort rule and a security log with camera observations | the claim supported by the visitor's action and the time staff left |
| `logs.notice-exposure` | a notice journal, account permissions and an affected revision | the distinct viewers or their relative exposure, and how many can change departures |
| `logs.notice-origin` | a publication time and a notice journal | the account, time and submission that supplied the exact published revision |
| `logs.visitor-route` | a named coat and a timeline of badge scans, camera sightings and interviews | the entry, two rooms in order and exit seen for that coat |
| `logs.radio-evidence` | two controller report times, zone counts and the status of a frequency scan | the zone with no connected devices at both times and the need for a scan |
| `logs.radio-test` | a test notice, two wireless transfers and a separate wired transfer | the two transfers using the affected frequencies |
| `keys.which-key` | the stem describes the flow (`Alice sends ... to Bob`, with or without a signature, or `symmetric`) and asks `Which key encrypts/decrypts/signs/verifies ...?`; options `Bob's private key` or `the shared secret key` | the key the flow calls for |
| `keys.keyspace-size` | the stem states one key length (`a 10-bit key`); options are counts (`1,024`) or powers (`2^10`) | 2 to the power of the length |
| `keys.midpoint-length` | a [classroom midpoint estimate](../../tests/test_verify_midpoint.py) gives half a binary keyspace as a positive power of two, with distinct lengths in bits as options | the bit length whose keyspace is twice the printed count |
| `policy.lockout-threshold` | a lockout profiles table, an account class and a duration | the failed sign-in count for that class and duration |
| `policy.password-configuration` | current settings and a change to the minimum and required character types | the exact new minimum and required types, with no extra requirements |
| `policy.minimum-length` | one length rejected as too short and two accepted lengths | the minimum established by the adjacent rejection and acceptance |
| `policy.length-compliance` | a required minimum and one acceptance per computer | whether each acceptance disproves compliance or leaves it unresolved |
| `policy.guard-coverage` | entrance and inspection requirements for two guards | the post and patrol that cover each location in person at the required times |
| `policy.wireless-profile` | replacement settings listing beacon broadcasts and protection by profile | the profile with broadcasts off and WPA3 protection |
| `policy.profile-comparison` | two candidate profiles from the wireless inventory | the less discoverable profile with an accurate comparison of frame protection |
| `policy.disclosed-code` | two services with separate sign-in codes, one shared | the pending sign-in for the service that sent the disclosed code |
| `policy.login-trial` | two earlier sessions, a new approval requirement, a code lifetime and subsequent activity | the outcome of a new login and whether the outsider's earlier session still works |
| `policy.reference-type` | an order policy with separate form and import checks | an accepted reference containing a letter where a whole number is required |
| `policy.network-lookalike` | the confirmed staff radio and name, plus a single survey of broadcasts | the radio advertising a near copy of that name under the restricted convention below |
| `outages.annual-loss` | one sorting outage estimates table and entries giving yearly frequency, dollar amount and cost type | the entry reporting the expected outage count and combined annual losses from wages and refunds |
| `risk.register-completion` | one risk register, an interruption threshold and an event frequency rule | the exact set of missing ratings supported by the findings |
| `risk.upload-avoidance` | a requirement to keep online reservations, next year's expected loss from optional photo uploads and two costs per plan | the plan that preserves online reservations and stops uploads for less than the expected loss |
| `capacity.licence-cost` | tablet and computer counts, an annual per-device rate and a pack quote | the least expensive purchase covering all devices |
| `capacity.integrity-cost` | critical file counts, partial plan coverage, a local rate and a monthly budget | both costs for complete coverage of the critical files |
| `capacity.detector-reserves` | free processor capacity and memory, audio reserves and two detectors' requirements | an accurate recommendation that preserves both reserves |
| `capacity.console-budget` | a computer count, an annual limit and four monitoring quotes | the affordable central offer leaving the most money and its correct balance |
| `capacity.console-coverage` | three group sizes, two annual rates per group, one required console group and a budget | the most computers reporting centrally while paying for local alerts elsewhere |
| `capacity.unsent-orders` | one possible intervention and four transfers of equally valuable, disjoint orders | the computer with the most orders still unsent |
| `capacity.backup-power` | an outage duration, device loads, interruption limits, quotes and budget | the affordable plan that powers both critical devices in time and for long enough |
| `capacity.transfer-coverage` | ownership of three files, a budget, a subscription price per owner and four plans | the affordable plan that monitors transfers of the most files |
| `scans.alert-deadline` | two scan trials under light and heavy loads, the requested method and load, and an alert deadline from scan start | the trial for that method and its exact margin after scan and delivery |
| `figures.camera-placement` | reach above the surface and four views describing doorway visibility, mounting height and the surface below | a location showing both doors with clearance strictly greater than reach |
| `figures.motion-change` | two detector fields, studio doorways and hourly traffic on two hall paths | the direction of the change in routine alerts and any doorway that loses coverage |
| `figures.vestibule-post` | a lane window and three windows along a shared route through two opaque doors | the window between the closed doors |
| `figures.strip-outage` | two panels, a disconnected outlet strip and the sole power source for each device | both services supplied by devices on the strip |
| `figures.live-replay` | yesterday's camera feeds, storage duration and four terminal areas | an area whose camera feeds both the live monitor and the recorder |
| `figures.egress-outage` | two origins with internal firewalls, solid internet routes and dashed backups | the origin and outage that bypass filtering, plus firewall placement for work orders |

Some points of each convention catch drafters out, so the hooks refuse to guess:

- **Use complete options.** Print each packet without extra commentary. Use a numeric rule number, a whole number for a count and a complete address without leading zeros. The verifier flags unreadable options such as `Rule three`, `3 rows` or `203.0.113.032`.
- **Give one starting mode and one command.** For `permissions.chmod-result`, print a listing, put the octal value after `mode` or `permissions`, or put it alone on a code-block line. A size such as `1024` bytes cannot supply the mode. When the command omits the user class, print the octal umask if it differs from the default `022`. In `chmod -- -w f`, the `--` ends option processing.
- **Specify a time window precisely.** Count and frequency recipes accept one inclusive window, such as `between 18:46:00 and 18:48:00 UTC`. Use one calendar day in the selected zone. If rows have nonzero offsets, name the zone so the verifier can convert the times. If the rows omit offsets, omit the zone too. Relative phrases such as “in the first minute” are unsupported. `logs.row-containing` searches the whole log. Choose a string that occurs in exactly one row.
- **Count the field, not the digits.** `logs.count-matching` matches a substring of the whole row, so a pattern `404` also counts a row whose byte count is 404. Write `status=404` (or `bytes=404`, `source=203.0.113.9`, `account=root`, `verdict=BLOCK`, `port=22`: any parsed field) to match one field exactly, or use `logs.count-status` for HTTP statuses. A field no row carries is a finding.

A **question** the recipe cannot read (no rule table, no inline code run where one is required, a tie for most frequent source) is reported as `could not evaluate the item`, naming the item.

### Shared controller log

Use the [synthetic controller examples](../../tests/test_verify_radio.py) for the wording.
Name the controller in the introduction and map each zone identifier to a distinct name.
End one dated log with a test notice for a named zone. Keep the model review separate.

- For `logs.radio-evidence`, map three zones, give paired five-minute summaries for two
  of them and state that no frequency scan ran that day. Each device total
  must be positive and equal the connected and failed counts combined. Ask about two
  different report times. Repeating the observation cannot establish the cause.
- For `logs.radio-test`, name the notice row and site. Name distinct transfers in each
  direction on the wireless link and one over a cable. Each choice accounts for all three.

### Shared account bulletin and order policy

Use the [synthetic excerpts](../../tests/test_verify_set3.py) for the wording. Each recipe
reads one titled paragraph independently of the other excerpts.

- For `policy.disclosed-code`, identify two services by two-word names with different
  final words. Identify the shared sign-in code by that last word.
- For `policy.login-trial`, use one day and a two-minute code. At the time of submission,
  show one earlier session closing and an accepted edit from the other. Avoid testing the
  minute of expiry because the printed times omit seconds.
- For `policy.reference-type`, assign the full digit check to one path and the first
  and last digit checks to the other. Use letters and digits in the choices. A whole
  number beyond the page limit still has the required type.

### Network monitoring and segmentation

Use the [synthetic examples](../../tests/test_verify_network.py) for the wording,
captions and option formats. Print the stem and each option in one paragraph.
Each log uses one collector, one day, consecutive row numbers from 1 and
nondecreasing timestamps. Use whole numbers without leading zeros.

| Hook | Printed evidence | Decision |
|---|---|---|
| `logs.case-queue` | Two successive batches with record totals, normal and malicious pattern counts and case updates | Compare changes in malicious labels and new cases separately. Subtract updates from malicious labels within each batch before comparing cases. |
| `logs.switch-surge` | Frame totals and distinct sources on two ports a minute apart, followed by new and approved table counts per port | Match the increase in sources and the unapproved entries on the same port. Earlier devices can go quiet, so the increase can be smaller than the new entry count. |
| `logs.alert-response` | NIDS and NIPS alerts, a source block and the precise delay in seconds | For the paired alert-and-blocker prompt, find the unique alert from either sensor at that delay before the block of the same source. Name the alert and the NIPS as the blocker. For the “its own alert” prompt, require exactly one matching NIPS alert. A simultaneous NIDS alert is allowed. Use alert-only choices such as `The NIPS alert in row 3`. |
| `figures.screened-paths` | One diagram and four segment names. Give three Yes/No values per segment in the alternative text | Require access from the internet and the private network and deny connections initiated back into the private network. |
| `outages.subnet-services` | A stem giving the subnets of the servers used to create and reprint labels, plus an outage on the checkout subnet | Check each service separately. A permitted request still needs a reachable server. |

For the switch, both ports gain sources and learn approved addresses. Give
one port an unexplained burst. The hook checks the counts. A human checks
whether the scale and timing plausibly suggest flooding. For the figure,
compare the rendered paths with the alternative text in the order above.
The hook reads the alternative text and cannot detect an SVG mismatch.

### Shared file, camera and wireless exhibits

Use the [synthetic questions and exhibits](../../tests/test_verify_set3.py) as wording templates. Each recipe expects one paragraph per stem and per choice. The examples vary the names, prices, numbers, order and correct responses independently of the exam records.

**Staff files.** Print an `Owner  File` heading, three distinct filenames with their owners, a blank line and one regular file listing in a terminal block. The listed player must have the same owner in both places. Give the edit policy, two members of the file group and the two accounts signed in at the time.

- For `permissions.group-transition`, keep owner execute set. Options such as `rw- to r-x` report the middle triplet twice. The helper applies the three octal digits to the listed file without executing the command.
- For `permissions.edit-path`, use the original listing. Assign each signed-in account its first applicable class in owner, group, other order. Exactly one account outside the edit policy must have write permission, even if a second writer is absent from the choices.
- For `capacity.transfer-coverage`, quote positive whole dollar amounts. Charge for each subscription purchased, including redundant subscriptions in a per-file plan. Count each file covered by a subscribed owner once. Digest checks and decoys add their stated cost but cannot track copies of the unchanged originals. A tie for greatest affordable coverage fails.

**Camera records.** For `logs.visitor-route`, use one host and date with consecutively numbered rows in strictly increasing time order. Each of two distinct coats enters through a scanned door, appears in both rooms and leaves through a recorded door. The recipe reads the coat from the question and follows its camera events. The interviews identify badge holders by door. Judging their awareness and explaining a physical safeguard remain separate tasks.

**Wireless inventory.** Separate observed radios, proposed profiles and the scanner report into three tables. Use distinct positive numbers within each of the first two tables. Offer each relevant number once for single-profile selection and radio identification.

- For `policy.wireless-profile`, repeat each profile’s actual beacon setting in its option. Use `Yes` or `No` in the table and choose among `WPA3`, `WEP` and `Original WPA`. Exactly one profile must meet both goals.
- For `policy.profile-comparison`, name two profiles with different beacon settings. The one with broadcasts off uses WPA3. Each option names one candidate and claims equal or stronger protection compared with the other. Hold encryption constant to test what changing the beacon setting does.
- For `policy.network-lookalike`, use a capitalized word and two digits separated by a space. Confirm the genuine transmitter independently in the exhibit. This recipe supports a single adjacent swap in a second name. Distinct unrelated words must share no two-letter sequence with the staff word, ignoring case. Repeated names, multiple swaps on different radios and other potentially similar spellings require review. This narrow convention checks the spelling evidence. It cannot establish malicious intent.

### Host policies and sign-in history

Use the linked synthetic examples as wording templates. Keep the stem and each option to one paragraph. Use lowercase host names with optional digits and hyphens, IPv4 addresses and whole service ports from 1 through 65535. Each choice must be distinct. The hooks read only the supplied text. The terminal commands are fictional.

#### `firewall.uncovered-service`

Follow the [listener example](../../tests/fixtures/verify/uncovered-service.yaml). Print four distinct ports with their service names and scopes, then the inbound TCP rules and one default action. Give each service one option with its exact name and port. You can add the word “service” after the name.

Only `any network interface` permits access from elsewhere. Both Allow and Deny rules cover their printed ports, even with a restricted source. A range includes its endpoints and `ALL` covers every port. Uncovered listeners still need `Default inbound action: Allow`. With a Deny default, no option qualifies.

#### `firewall.revoke-ftp`

Follow the [outbound policy example](../../tests/fixtures/verify/revoke-ftp.yaml). State distinct TCP ports and deny unlisted traffic. Print one source with FTP to two destinations and web to exactly one of them. Each numbered row must allow one outbound connection. You can reorder rows and columns.

Use `Deny outbound TCP port 2121 to 192.0.2.20.` with your own values. You can replace `port 2121` with `on both ports` or the address with `both destinations`. The hook removes all matching connections and compares the remaining set with the required one. Denying both ports on the web server also removes web access.

#### `firewall.local-acl`

Follow the [local ACL example](../../tests/fixtures/verify/local-acl.yaml). Give one segment and show that each client's path to the file server stays on the switch and bypasses the boundary. Use the server name in the path heading, ACL caption and question. Name the organization in full or use its first word in the stem. State which client must lose access, which must retain it and the service port.

Give the server's default and numbered inbound rules. The recipe treats HTTPS, TELNET and SMB as TCP services on the printed ports. Both clients must have access initially. Start each option with `Boundary firewall: ` or `HOST local ACL: ` and supply one rule such as `Deny 192.0.2.8 192.0.2.60 Inbound 1445 SMB`. Use Allow or Deny, a listed source address, IPv4 network prefix or ANY, a listed destination, Inbound, a port and SMB or TCP. Each proposal must be disjoint from the printed rules. The hook checks both clients after each change. Only the receiving server handles these connections as inbound.

#### `logs.time-origin`

Follow the [sign-in example](../../tests/fixtures/verify/time-origin.yaml). Use the same account in the question, caption and four uniquely numbered accepted-password events. Keep the events on one host and one date. Give an increasing, inclusive normal window in `HH:MM` and two distinct expected addresses. For example, an end of `16:30` includes `16:30:00` and excludes `16:30:01`.

Give each event one option. “First” and “last” use the earliest and latest timestamps for the named address, regardless of row order. “Morning” means 06:00 to just before noon and “afternoon” means noon to just before 18:00. Each description must identify one event unambiguously. An unexpected address during normal hours and a usual address after hours each satisfy only half of the warning.

#### `logs.bid-requests`

Follow the [project requests](../../tests/fixtures/verify/bid-requests.yaml).
Print four numbered events in chronological order for one account on one host
and date. The account can read any summary and bids for one stated project.
Include two bid requests for distinct unapproved projects. Count both requests
even if denied, then count deliveries among just those two. Each choice names
two distinct rows and a count of zero, one or two deliveries.

### Alert cutoff replays

Use `verification: {kind: computed, hook: logs.alert-cutoff}`. Give the stem and each option one paragraph. Follow this wording, replacing the values with your own.

> The current cutoff is 72%. The team needs alerts for at least 22 attacks and can investigate at most seven false alarms. Which recommendation best meets both limits on the replay?

Caption one stimulus log `Clay Works · AI replay of 30 attacks and routine traffic, one score per event`, using your organization's title-cased name and the attack total. Print four uniquely numbered rows from one host on one date, each like `Apr 09 08:03:00 clay-1 model: cutoff 42% true alerts 22 false alerts 7`. Each cutoff must occur once. Include the current cutoff. True alerts cannot exceed the number of attacks. With one score per event, raising the cutoff cannot increase either count.

Recommend each printed cutoff once. Start with `Retain 72% to` for the current cutoff or `Move to 42% to` for another cutoff. Finish the sentence with one of these reasons, including the period. All reasons must agree with the replay, even on distractors.

| Reason | Required fact |
|---|---|
| `minimize unnecessary investigations.` | The row has the fewest false alerts. |
| `catch the largest number of attacks.` | The row has the most true alerts. |
| `keep five investigations in reserve.` | The false alarm limit minus the row's false alerts equals the stated reserve. |
| `use the full false alarm allowance.` | The row's false alerts equal the limit. |

Write whole percentages from 0% through 100% and nonnegative counts in digits without leading zeros. The stem's limits and the reserve may also use words from zero through twelve. Exactly one row must meet both limits, independently of its reason. In the example, 22 true alerts and seven false alerts meet both limits at equality.

### Shared switch, file and equipment exhibits

Use the paragraph, stem and option forms in the [synthetic records](../../tests/test_verify_set5.py).
Each recipe reads the complete shared exhibit and one question. Supply a single paragraph for
each option. Times use a 24-hour clock with leading zeros. Keep the names, numbers and units
consistent wherever they recur. Unsupported wording, extra blocks and duplicate choices fail.

| Hook | Decision from the printed evidence |
|---|---|
| `logs.isolation-peer` | Replay joins and departures. Take the other device on the target’s LAN immediately before isolation. Check the connection minute in each option. |
| `logs.baseline-sample` | Select the clean sample with one service and three counts each within the inclusive tolerance around the expected rate. |
| `hashes.change-window` | For the named file, use the last matching observation before the earliest mismatch and the time of that mismatch. |
| `hashes.review-deadline` | Find the earliest check after a persistent edit. Compare the report time and signed margin with the deadline. |
| `permissions.writer-class` | Determine which permission triplet applies to each applicant. Both the claimed class and its write bit must support the approval. When the stem asks which classes the bits after the file type authorize to write, each option names one class (`The owner class alone`) or two in owner, group, others order, and the claim must equal the classes whose triplet has write. |
| `firewall.restrict-service` | Apply each proposed edit and evaluate an inbound packet for each listed service. Exactly the requested service must remain accessible. |
| `firewall.restrict-sources` | Edit both numbered allowances. Evaluate every listed service separately for each source and compare the resulting access to both requirements. |
| `capacity.installation-shortfall` | Find the single device below either minimum. Match its number and the complete set of insufficient resources. |

**Switch log.** Use one dated, numbered log from one host with strictly increasing times.
Begin with four clean samples like `8 type=web,web,web count=6,7,8`. Follow with link
changes from an empty network, including one isolation. End with the AI label and switch
observation for the same event and connected device. The recipes check that link. A person
still has to judge what the observed activity suggests.

**File checks.** Separate the three sections of a single terminal block with blank lines.
Use `HH:MM  trusted copies` and increasing `HH:MM  check` headings. Print one or more
`filename - digest` lines per heading with 64 lowercase hexadecimal digits per SHA-256 digest.
A later return to the starting digest leaves the earliest mismatch unchanged. For a separate
file, list ordered report times bracketing the edit and an explicit deadline. Use `on time`
for zero margin, otherwise whole minutes early or late. Finish with a regular file listing
and its group's complete roster. Owner permissions take precedence over membership.
For four applicants, give one claim per account. For the two-member form, include the
owner in the roster, state how ownership affects the check and give each member one
claim under owner permissions and one under group permissions.

**Equipment tables.** Give four devices. Keep the three captions and column orders shown in the examples.
Every endpoint in the introduction must have a distinct inventory address. Use whole MB
and percentages from 0 to 100. Equality meets a minimum. Each service needs a distinct name
and a unique TCP or UDP destination port and protocol combination. Print a broad inbound
allow for each source followed by a numbered denial covering the host.

In the one-source form, options change one or both of the port and protocol fields.
In the two-source form, give the packing station one service and the service desk two
different services. Begin the question with “This host denies inbound traffic unless
an Allow rule matches.” This states the local policy without teaching rule order in
the shared introduction. Each option supplies a
protocol and destination port for each Allow rule in either order. Match by rule
number and source address. Use `both protocols` or `any port` to retain that wildcard.
Check for extra grants as well as lost services.

### Request sizes

Follow the [synthetic examples](../../tests/test_verify_sizes.py). Use one paragraph for the stem and one per option. Print one log with uniquely numbered rows from one host on one date. Start each request ID with an uppercase letter and use uppercase letters and digits throughout. Give each of four IDs one option, in any order. Give each ID one row except in `logs.url-parts`. Write whole byte counts without leading zeros. The stem and options can use thousands separators. Omit them in log rows.

#### `logs.url-limit`

Use a capitalized organization name and a caption like `Exhibit service lengths in bytes`, replacing “Exhibit” with one capitalized word.

> Maple Gallery accepts URLs up to and including 1,200 bytes. The log gives the URL length and the size of the reply. Which request should an analyst flag as a possible buffer overflow attempt based on the length of the incoming data?

Pair `May 10 08:31:02 gallery web: id=Z2 url=1199 reply=1201` with `The request labeled Z2`. Only the incoming URL length matters. A URL of 1,200 bytes is allowed and one of 1,201 bytes qualifies for investigation, regardless of the reply size.

#### `logs.url-parts`

Caption the log like `Exhibit service URL parts in bytes`. State the inclusive limit
and explain that both parts share a request ID. Give each ID exactly one row like
`May 10 08:31:02 gallery web: id=Z2 part=1 bytes=900` and one with `part=2`.
The hook adds the two sizes by ID even when other requests intervene. Use
`The request labeled Z2` as in `logs.url-limit`.

#### `logs.cookie-only`

Caption the log `Large request alerts with sizes in bytes`. State all three conditions explicitly.

> An analyst flags a possible buffer overflow attempt because the cookie exceeded its limit while the query and total stayed within theirs. The service allows up to 600 bytes for the query, 1,500 for the cookie and 3,000 for the whole request. Which alert supports the analyst’s specific claim?

Pair `May 10 08:31:00 gallery web: id=N6 query=600 cookie=1501 total=3000` with `N6 with a 1,501-byte cookie and a 3,000-byte total`. The total must cover at least the query plus the cookie. Every option must quote both sizes from its own row, including distractors. Here the query and total meet their limits exactly and the cookie exceeds its limit by one byte. A cookie of exactly 1,500 bytes would fail the test.

### File monitoring alerts

Follow the [synthetic monitoring examples](../../tests/test_verify_monitoring.py)
for the complete wording. Use one paragraph per stem and option.

- For `logs.decoy-open`, give the project and sample folders the same two distinct
  filenames. Specify which folder and which file role hold the decoy. Editing or
  previewing opens the file. Listing its name leaves it closed. Give four distinct
  actions using the printed names and folders.
- For `logs.copy-warnings`, print the original-file digest rule followed by one
  system log. The date and minute in the stem must identify one image copy in an
  `sshd` audit entry. State that the original `already fails` or `passes` its check
  before the copy and that copying leaves it unchanged. The repeated digest warning
  depends on the earlier result. The transfer alert depends on the copy destination
  in the log. Offer each combination of outcomes once.

### Physical access logs

For `logs.door-duration` and `logs.camera-clip`, use one stimulus log with four uniquely numbered syslog rows. Write the stem and each option as a single paragraph. Every event needs exactly one option, including the distractors. Use one name per door, camera or zone, starting with a letter and continuing with letters, digits or hyphenated segments. Names are case-insensitive. Write badge numbers and durations as whole numbers without leading zeros.

For `logs.door-duration`, repeat the first sentence once per door, then ask the question shown here. You can omit the location or write `of the` followed by a place name of one to three words.

> The rear door of the music room normally stays open for 3 to 8 seconds. The front door normally stays open for 8 to 12 seconds. Which finding warrants investigation for a possible second person entering on one scan?

Pair `Mar 28 07:12:08 reader door: rear badge=9 open=9s` with `The rear door event for badge 9`. A badge may occur at different doors. Each door and badge pair must occur only once. Here 9 seconds exceeds the rear door’s 8-second maximum. Openings at the maximum or below the minimum do not qualify. The optional caption has the form `Clay Works records one opening per badge scan. Times in seconds show how long the door stayed open.`

For `logs.camera-clip`, state the same movement twice. The location phrase is optional here too.

> Security confirmed an unauthorized entry into the north zone of the music room. To document the motion alert at 11:12:01, staff need footage of that entry within three seconds before or after the alert. Which camera clip meets the rule?

Pair `Mar 28 11:11:58 hub camera: ramp, north zone, person enters` with `The clip from the ramp camera`. Each camera must occur only once. An `entry into` requires `person enters`. For `exit from`, ask for `that exit` and look for `person leaves`. Write a positive number of seconds in digits or spell out one through ten. Both 11:11:58 and 11:12:04 qualify in this example. Keep all clips and the entire window on one day. The optional caption has the form `Clay Works camera log. Times are synchronized with the motion detectors.`

To confirm an alert in a zone that nobody may enter, write the stem as below and print one row per camera in the form `shed, yard zone, person switches off panel breakers`. The recorded action is `animal crosses` or one of these person actions, each with what it shows: `person searches discarded papers` (dumpster diving), `person watches a door code being entered` (shoulder surfing), `person switches off panel breakers` (power being cut) or `person smashes a ticket machine` (equipment being destroyed). The framework names the first two attacks. The other two are described, because the framework gives them no attack names. Only a person's action in the alerted zone and window confirms a breach. Each option reads `The shed clip confirms a breach and shows power being cut.` with any of the four findings, and the options together name every printed camera.

> A motion detector in the yard zone of the color sample library alerted at 19:07:10. The zone is closed to everyone at that hour. Staff check the clips within six seconds of the alert. Which clip confirms a genuine breach, and what does it show?

Use the caption wording shown, replacing the organization with your own title-cased name. Additional rules and conflicting evidence are findings. For items already in these formats, change only the verification block to `{kind: computed, hook: logs.door-duration}` or `{kind: computed, hook: logs.camera-clip}`.

### Badge travel and visitor escorts

These two recipes use one captioned stimulus log with uniquely numbered syslog rows on one day. Row order does not matter. Use the wording below with your own title-cased organization, names, times and numbers. Write the stem and each option as one paragraph.

#### `logs.badge-travel`

Use the caption `Clay Works badge log. The readers share a clock and require a physical card.` Name the same issuer in the stem.

> Travel between the sites takes 20 minutes. Clay Works issued one card with this number. Which attack would explain both successful scans?

Give the travel time in positive whole seconds, minutes or hours using digits. Print exactly two grants for the same badge number at different sites. Use the naming and number conventions for doors above.

```text
Mar 28 08:24:10 hall reader: site=kiln-2 badge=418 granted
Mar 28 08:24:13 mill reader: site=loft badge=418 granted
```

| Example option | When it explains both scans |
|---|---|
| Someone used a duplicate card at the kiln-2 site. | Either logged site could have the copy. |
| Someone stole the card and carried it between sites. | The elapsed time reaches or exceeds the stated travel time. |
| A stranger followed a worker through the kiln-2 door. | Following someone produces no additional scan. |
| A visitor persuaded a worker to hold the loft door open. | Holding a door open produces no additional scan. |

With a second scan at 08:44:10 or later, both carrying the card and using a copy would fit this example. The verifier reports both choices.

#### `logs.visitor-escort`

Use the caption `Fern Hill security log with camera observations` and name the room in one to three words.

> A visitor may enter the tree nursery only with a staff escort. The camera covers the entire room and its one doorway. What does the footage establish about the activity around the alert?

Print one event of each kind below on one host. Use the full room name for the badge and alert. Camera observations and options can use the full name or its last word.

```text
Mar 28 09:59:57 hub entry: tree nursery staff badge accepted
Mar 28 09:59:59 hub camera: staff member leaves nursery
Mar 28 10:00:01 hub sensor: tree nursery motion alert
Mar 28 10:00:03 hub camera: visitor enters empty nursery alone
```

| Example option | Evidence needed |
|---|---|
| The visitor entered without permission after the staff member left. | The camera shows the visitor entering alone after staff left. Use “before” for the reverse order. |
| The staff member left and the visitor remained outside the nursery. | After the departure the camera reports `visitor remains outside the nursery`. |
| The visitor came in with an escort who then left the room. | The camera reports `visitor enters nursery with the staff member as escort` before the departure. |
| The visitor had permission because a staff badge was accepted. | Badge acceptance alone cannot establish the required escort. |

Give the two camera observations distinct times. An alert alone cannot establish who entered or whether the visitor had an escort.

### Shared sign-in history and rollout inventory

Use the [synthetic examples](../../tests/test_verify_set2.py) for the exact prose, field names and option formats. Each question uses one shared exhibit, a one-paragraph stem and four distinct one-paragraph choices. The recipes in [set2.py](../../tools/apcy/verify/hooks/set2.py) read the exhibit afresh for each question. Changing a stem's conditions or adding a qualifier to a distractor requires a corresponding change in the recipe and tests.

#### Sign-in records

Give the inclusive normal hours, usual devices and addresses, interval length in seconds and usual upper bound on failures per account. Use `HH:MM:SS` throughout. Follow this paragraph with a single uncaptioned system log on one host and date. Number the rows from 1 in increasing time order. Print both policy lines, the failed-attempt summaries, the successful sign-ins and the access records. Each session number belongs to one success. Each administrator request precedes one recorded operation in that session. A restricted operation requires a grant.

| Hook | Decision from the records |
|---|---|
| `logs.guessing-burst` | Compare four consecutive equal intervals for different accounts. Include the lower start time and exclude the upper one. Exactly one failure count must exceed the usual limit. Match the account and start time, such as `lee at 08:11:00`. For the paired variant, cross two recorded intervals with both explanations. Failed password checks support trying passwords. Using an existing session skips that check. |
| `policy.password-history` | The rejected count includes the current password. Permit older choices, so the number of prior hashes must be exactly one less. Use whole numbers in ascending order. |
| `logs.unusual-sign-in` | Match the account and time of the sole success outside the normal window. A late failure does not open a session. Keep hours in the exhibit so the student must recognize the warning sign. |
| `logs.elevated-session` | Join the sign-in, grant and subsequent operation by session number. Match the owner and operation that required the grant. Even a granted session can perform a public operation without using elevated rights. |

#### Software inventory

Print the first fixed OS and App versions, then the table captioned `Installed software and use`, then the consequences of losing the alarm. Give each station a distinct name, positive whole versions, its network service scope and its job. The columns and rows may be reordered. The sole alarm must belong to the station named in the closing paragraph.

| Hook | Decision from the inventory |
|---|---|
| `risk.crash-route` | Name two stations whose staff will open a damaged report. Give each station one option for a remote request and one for the report. A request requires public access and an affected OS. Opening the report requires an affected viewer for that route to work. |
| `risk.reactivation` | Name a station with service off. Give one update per product in each plan. Each version must advance the installed one. Apply only updates scheduled before reactivation, retaining the installed version of a deferred component. Both versions must reach their respective fixes at startup. |

The inventory can also support a qualitative risk assessment. A reviewer weighs how strongly hostile traffic and the consequences of losing an essential service support the proposed rating. Neither version check supplies that judgment.

### Notice journals and overnight operations

Use the wording in the [synthetic examples](../../tests/test_verify_set4.py).
Give the context in one paragraph followed by one exhibit. Use one paragraph
for the question and one for each choice. These recipes read the complete
question and all four distinct choices. Extra conditions require a new check.

#### Notice journals

Print one numbered system log on one host and day, in strictly increasing
time order. Give each saved notice and revision pair a unique submission
number. Use positive integers, lowercase account names and 24-hour times
with seconds. Publish and view events must follow the save they reference.
A preview can appear before publication. Give each viewer a consistent
role. A submission alert records neither a display nor a save.

For `logs.notice-exposure`, identify the affected notice and revision in the
stem. Count each account that displayed that pair once, even if the author
viewed it or someone viewed it twice. The role rule in the introduction
determines the second count.

The relative exposure variant requires exactly two distinct viewers. Count every
display of the affected revision for each viewer. With an independent one-in-four
chance per display, the viewer with more displays has a higher chance of at
least one success. Equal counts give equal chances. Count each viewer with
permission to change departures only once, regardless of repeat displays.

For `logs.notice-origin`, supply the exact
publication time. Each choice must describe a recorded save. Match both
revision fields before checking the account, time and submission together.

#### Overnight operations

Caption the numbered table `Overnight review` and use `Item` and
`Overnight detail` as the columns. Give each heading once. Cite the
applicable row number in the question and update it if the rows move.

For `capacity.backup-power`, give the computer, motor and heater loads in
positive kW with up to three decimal places. Use whole dollars, whole hours
for the outage and generator runtime, minutes for UPS runtime and seconds
for startup and device limits. The outage must extend beyond startup and
both limits. A UPS powers its assigned device immediately. Compare any
remaining gap with the computer's tolerance. The motor needs continuous
power from its deadline onward. Add both critical loads for the dome
generator and include the heaters for the site generator. Sum the price
of the generator and each UPS. Capacity, time and budget limits include
equality. Two adequate plans within budget make the question ambiguous.

For `policy.guard-coverage`, name the entrance and the areas to inspect.
Use the lobby or gate for the entrance and one or two of the fence, parking
lot and courtyard for the patrol. Choose a fixed post or a walk between
the gate and lobby. For the second guard, specify a patrol or camera
check, the areas covered, whether the schedule is private or posted, and
whether times repeat or change at random. Check both assignments together.
A public schedule reveals even randomly chosen times.

## The helpers

The recipes are thin. The computing lives in `tools/apcy/verify/helpers/`, each helper with its own unit tests (`tests/test_verify_helpers.py`). You use them directly when you write a custom hook. One worked example per helper follows; each block runs as part of the test suite, so it stays true.

### firewall

First match wins, in table order; direction, protocol, port or port range, source and destination (address, range, prefix or `ALL`) are all checked; with no match the implicit final decision applies (deny unless you say otherwise). A rule that is fully covered by an earlier one is shadowed. `ALL`, `ANY` and `*` all mean every protocol, port or address; a rule's protocol is TCP, UDP, ICMP or ALL and a packet's is TCP, UDP or ICMP; anything else, and a packet port outside 0-65535, raises `FirewallError`, as does a table row shorter than its header.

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
assert not https.allowed and https.rule.number == 2  # rule 3 is shadowed by rule 2
assert fw.shadowed_rules(rules) == {3: 2}
edge = fw.evaluate(rules, fw.parse_packet("Inbound UDP port 1100 from 203.0.113.64"))
assert edge.implicit and not edge.allowed  # one past the range: implicit deny
```

### permissions

`decode` turns a listing string into owner, group and others (and the special bits). `chmod` applies a numeric or symbolic mode with the same arithmetic as GNU coreutils `chmod`, and the test suite checks it against the system `chmod` (umask 022, files and directories, setuid, setgid and sticky bits) on thousands of random modes. It is not a model of every `chmod` (BSD and macOS differ), and other umasks follow the same rule but are not compared with a real `chmod`. Points that surprise people: with no `who` letter, bits in the umask (default 022) are left alone and `=` clears everything else (`=rw` on 666 gives 644, and `-w` on 666 removes only the owner's write bit); `o=` and `a=` clear the sticky bit (`o=r` on 1777 gives 0774); on a directory a numeric mode of fewer than five digits keeps setuid and setgid.

```python
from apcy.verify.helpers import permissions as perm

listing = perm.decode("-rw-r-----")
assert listing.owner.letters == "rw-" and listing.group.letters == "r--"
assert listing.others.letters == "---" and listing.mode.octal == "640"

after = perm.chmod(listing.mode, "u+x,g+w,o=r")
assert after.symbolic() == "-rwxrw-r--" and after.octal == "764"
assert perm.chmod(perm.Mode(0o444), "+w").octal == "644"  # umask 022 protects g and o
assert perm.chmod(perm.Mode(0o444), "a+w").octal == "666"
assert perm.chmod(perm.Mode(0o640), "a+X", is_dir=True).octal == "751"
assert perm.chmod(perm.Mode(0o666), "=rw").octal == "644"  # no who: umask bits only
assert perm.chmod(perm.Mode(0o1777), "o=r").octal == "774"  # o= clears the sticky bit
```

### hashes

For `hashes.algorithm-of-digest`, give one supported algorithm per option. A length identifies a candidate only within the printed choices. SHA-256 and SHA3-256 both produce 64 hexadecimal characters. The verifier flags the unsupported SHA3-256 choice so that it cannot silently make SHA-256 the unique answer.

For `hashes.real-digest`, name the algorithm in prose and put the exact input in one inline code span. In a question asking for the SHA-256 digest of `md5-sum`, the entire seven-character string is the input. Avoid inputs that are themselves algorithm names, since the verifier reserves those spans for the algorithm.

For [`hashes.changed-file`](../../tests/fixtures/verify/changed-file.yaml), use the example's caption and question. State that the remaining characters match for each file. Give four distinct filenames, each with one option. Use the columns `File`, `Approved digest start` and `Current digest start` in any order. Print exactly eight hexadecimal characters per prefix, quoting them to preserve leading zeros. The hook compares the two prefixes in each row, ignoring hex letter case. Different files may share a prefix.

For [`hashes.required-revision`](../../tests/fixtures/verify/required-revision.yaml),
use the same prefix and filename conventions. Print `File`, `Required revision`,
`Approved R1`, `Approved R2` and `Current` in any order. State that staff confirmed
apparent matches with full digests. Each row names its own required revision,
`R1` or `R2`. A match with the other revision cannot satisfy that requirement.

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

For [`logs.decoy-alert`](../../tests/fixtures/verify/decoy-alert.yaml), follow the example's caption and stem, substituting a capitalized organization name and a positive whole number of seconds. Use digits or spell out one through twelve. Print six uniquely numbered rows from one host on one date. Each file needs one `watch: open file=issue.txt` and one `inbox: alert file=issue.txt`, substituting its exact filename. The receipt time must be at or after the opening. Exactly one file must meet the deadline, including equality.

Give four distinct options like `Rows 11 and 15 for issue.txt`. Cite two printed row numbers in either order and one printed filename. Rows for different files make a valid distractor. Both file recipes use case-sensitive names with an extension, such as `issue-1.txt`. Use one paragraph per stem and option.

For `logs.unrecognized-device-pair`, caption one log `Failed sign-ins for Sam Chen` and use this stem format, substituting the person's name and device IDs. “She recognizes” and “He recognizes” also work.

> The times and number of failures are typical for Sam Chen. They recognize desk and lab-2 but no other devices. Which two attempts warrant investigation for possible password guessing?

Print four uniquely numbered rows like `Mar 01 09:15:00 south login: Failed password for sam device=desk` for one host and account. Use lowercase IDs and show each recognized device once. The two remaining attempts must fall on different dates and can use the same unfamiliar ID or two different ones. Print one morning (06:00–11:59) and one afternoon (12:00–17:59) on each of two dates. Give each combination once, for example `The afternoon of February 29 and the morning of March 1`. Use full or three-letter month names. The order of the dates, rows and options does not matter. Extra conditions are unsupported.

For `logs.alert-timing`, ask for the effects of a proposal in one paragraph. Use this wording. You can replace “The team” with “An analyst” and “while keeping” with “without losing”.

> The team wants faster intervention while keeping staff notifications. If the monitor flags the transfer at the same time, which assessment best describes the effect of the AI proposal?

Print one log with four uniquely numbered rows for one host on one day. Omit the caption or use `Export monitor in alert mode` or `Transfer monitor in alert mode`. The timestamps must put the following events in strict order, even if the rows appear in a different order.

```text
Mar 12 14:03:00 south export: Transfer started
Mar 12 14:03:45 south monitor: AI flagged transfer and alerted staff
Mar 12 14:05:30 south export: Analyst paused transfer
Mar 12 14:06:00 south monitor: AI proposes automatic pause at detection, retain the alert
```

After `AI proposes`, give one action from the table, a comma and either `retain the alert` or `no alert`. The proposal time only records when the suggestion was made. In this example, pausing at detection removes 105 seconds of waiting and leaves the first 45 seconds of the transfer unchanged.

| Proposed action | Timing described in the option |
|---|---|
| `automatic pause at transfer start` | `The transfer stops at its start` |
| `automatic pause at detection` | `The wait after detection ends` |
| `manual pause by staff` | `The wait for staff action remains` |

Complete each timing statement with `and staff keep the alert` or `and staff lose the alert`. Give four distinct combinations in any order. The proposal determines whether the staff notification requirement is met. Changing only `retain the alert` to `no alert` changes the correct ending while the timing stays the same.

The families of the calibration profile (`arp_log`, `web_log_compact`, `web_log_combined`, `system_log`, `auth_log`, `firewall_log`) parse into rows; `count_matching` takes a pattern and an inclusive time window; `group_by` counts rows per source address or account. A block's own row number `n` is kept; a printed `7 - ` prefix is accepted too. Web timestamps keep their `+hhmm` offset (a time-of-day window compares the printed clock; a datetime window must carry an offset too), a combined row's quoted request may be anything quoted including `"-"`, addresses are normalised (a malformed one or one with leading zeros is an error) and a firewall port above 65535 is an error. Syslog rows print no year: parse them with `year=2026` before using a datetime window, or the comparison is refused. An account is read from an auth row in a known message shape (`Failed password for [invalid user] x`, `Invalid user x`, `session opened for user x`, `user=x`, sudo's `x : ... COMMAND=`), never from just any word after `for`.

A pattern string is a substring of the whole row, so it can match the wrong field: `404` also counts a row whose byte count is 404. Use `parse_pattern("status=404")` (or `FieldEquals`) to match one parsed field, or `count_status`, which anchors the status after the request.

```python
from datetime import time

from apcy.verify.helpers import logs as lg

rows = lg.parse_rows(
    [
        (1, "Feb 17 18:47:00 gallery sshd[1]: Failed password for root from 203.0.113.9 port 1"),
        (2, "Feb 17 18:47:10 gallery sshd[1]: Failed password for admin from 203.0.113.9 port 2"),
        (
            3,
            "Feb 17 18:47:30 gallery sshd[1]: Accepted password for kiosk from 198.51.100.7 port 3",
        ),
        (4, "Feb 17 18:47:31 gallery sshd[1]: Failed password for root from 203.0.113.9 port 4"),
    ]
)
assert lg.count_matching(rows, "Failed password") == 3
assert lg.count_matching(rows, "Failed password", (time(18, 47, 10), time(18, 47, 30))) == 1
failed = lg.select(rows, "Failed password")
assert lg.top(lg.group_by(failed, "source")) == ["203.0.113.9"]
assert lg.top(lg.group_by(failed, "account")) == ["root"]

web = lg.parse_rows(
    [
        '[17/Feb/2026:18:47:06] "GET /a HTTP/1.1" 404 120',
        '[17/Feb/2026:18:47:07] "GET /b HTTP/1.1" 200 404',
    ]
)
assert lg.count_matching(web, "404") == 2  # the trap: the byte count matches too
assert lg.count_matching(web, lg.parse_pattern("status=404")) == 1
assert lg.count_status(web, 404) == 1
```

### keys

For `keys.which-key`, describe one sender and one receiver, then ask one affirmative question. For example, “Alice sends an encrypted message to Bob. Which key decrypts the message?” Use one key per option for a single operation, such as `Bob's private key`. Changing capitalization or the apostrophe does not create a different choice.

The confidential lab note variant asks for the encryption key and a reason. Introduce both people by full name, state that their pairs are separate and each private key stays secret, then identify the sender and recipient by first name. Use the form `Bob's public key, because Bob's private key can decrypt the note.` The verifier checks both roles against the direction of the message. See the exact stem and option forms in `tests/test_verify_crypto_options.py`.

Ask about one operation when a key pair is involved. The sender signs with their private key and the recipient verifies with the sender's public key. For confidentiality, the sender encrypts with the recipient's public key and the recipient decrypts with their private key. A symmetric question can ask about both encryption and decryption with the shared key. Hybrid scenarios fall outside this recipe.

```python
from apcy.verify.helpers import keys as ky

assert ky.asymmetric_key("confidentiality", "encrypt", "Alice", "Bob") == ky.KeyRef("public", "Bob")
assert ky.asymmetric_key("confidentiality", "decrypt", "Alice", "Bob") == ky.KeyRef(
    "private", "Bob"
)
assert ky.asymmetric_key("signature", "sign", "Alice", "Bob") == ky.KeyRef("private", "Alice")
assert ky.symmetric_key("decrypt") == ky.KeyRef("shared")
assert ky.keyspace(10) == 1024
```

### policy

These recipes read printed settings and observations only. Use one paragraph for the stem and one per option. Write positive integers in digits without leading zeros. Use singular units for 1. Tables can use any row and column order. Omit the caption or use the wording in the linked examples with your own title-cased organization name.

#### Lockout threshold

For `policy.lockout-threshold`, print one [lockout profiles table](../../tests/fixtures/verify/policy-lockout.yaml). Use one word or a hyphenated name for each account class. Each class and duration pair must occur only once. Print a single number for each option.

> A technician is configuring a kiosk in the main hall. Its clerk accounts require a 15-minute lockout. What value should the technician enter for the account lockout threshold in the change record?

Use a one-word device and a location of one to three words, or omit the location. You can also start directly with “The clerk accounts require…” and omit “in the change record”.

```python
from apcy.verify.helpers import policy

assert policy.lockout_threshold(
    "The clerk accounts require a 15-minute lockout. "
    "What value should the technician enter for the account lockout threshold?",
    ["Account class", "Lockout duration", "Failed sign-ins"],
    [
        ["Clerk", "5 minutes", "9"],
        ["Guide", "15 minutes", "5"],
        ["Clerk", "15 minutes", "7"],
    ],
) == 7
```

#### Password configuration

For `policy.password-configuration`, follow the [configuration example](../../tests/fixtures/verify/policy-configuration.yaml). Use one table with `Setting` and `Current value` columns. Give `Minimum length` in characters. The current `Required character types` are `Uppercase and lowercase letters` and the `Optional character types` are `Digits and symbols`. Either order works within each pair. Follow the table with one paragraph.

> The new policy raises the minimum by three characters and requires at least one character from each letter case and at least one symbol. Staff may still omit digits.

Give the increase in digits or spell out one through twelve. Use “Staff” or a one-word plural ending in “s” for the group. You can require a digit and leave symbols optional instead. Ask “Which configuration best implements the new policy without rejecting passwords it permits?”

Start each option with `Set a minimum of 14 with`, substituting your number. List distinct requirements in any order using `both letter cases`, `an uppercase letter`, `a lowercase letter`, `a digit` or `a symbol`. Join the final two entries with “and” and use commas between earlier entries. In this example the old minimum of 11 rises to 14. An option requiring both cases, a digit and a symbol would reject passwords that the policy allows.

#### Minimum length

For `policy.minimum-length`, put the [length observations](../../tests/fixtures/verify/policy-length.yaml) in the stem alone. The opening sentence with the organization name is optional.

> Spring Arts tests a new local password policy. The length check rejects 7 characters as too short and accepts 10 and 8. Which change record describes the setting?

Give two distinct passing lengths in either order. Both must exceed the rejected length, and the shorter must be exactly one character above it. Print each option as `The minimum password length is 8 characters.` or use `maximum` for a distractor. Acceptance of 10 alone provides no upper bound. A gap between the rejection and the first acceptance leaves the minimum unresolved.

#### Minimum length compliance

Follow the [two-computer example](../../tests/fixtures/verify/policy-compliance.yaml)
for `policy.length-compliance`. Give a minimum of at least two characters and
one accepted length per computer. An acceptance below the minimum disproves
compliance. An acceptance at or above the minimum leaves enforcement unknown.
State both results in each option, front computer first.

### outages

For `outages.annual-loss`, use one stimulus table with the columns and four measures shown below, in any row order. Print a positive integer for the yearly count and whole dollar amounts with a dollar sign and optional thousands separators. The sorter replacement value describes the asset. Only extra wages and late delivery refunds recur with each outage.

Ask “Which entry records both the expected frequency and the total annual cost of sorting delays to Alder Freight?” Substitute the company name using capitalized words. If you include a caption, use “Alder Freight estimates for attacks that halt sorting” with the same name. You may omit “to Alder Freight” and use “Estimates for attacks that halt sorting” for an unnamed company.

Print one complete entry per option as in the examples. Use digits or the words one through twelve for the count, with “one outage” in the singular. An equipment replacement entry fails the annual loss test even when its amount matches the annual total.

```python
from apcy.verify.helpers import outages

expected = outages.annual_loss(
    ["Measure", "Estimate"],
    [
        ["Expected outages per year", "4"],
        ["Extra wages per outage", "$275"],
        ["Late delivery refunds per outage", "$125"],
        ["Sorter replacement value", "$1,600"],
    ],
)
assert expected == (4, 1600)
assert outages.annual_entry("Four outages a year with $1,600 in combined annual losses") == expected
assert outages.annual_entry("Four outages a year with $1,600 in equipment replacement costs") is None
```

### risk

For `risk.register-completion`, use one stimulus table with Field and Entry columns in either order. Give each of the five fields below once, in any order. The caption is optional. Use “Risk register” or a capitalized organization name followed by “risk register”. Asset, Threat and Weakness supply context. Overall risk is already recorded. If you also supply a Likelihood or Severity row, its rating must agree with the rules and only the other rating is missing.

Follow the stem and Findings patterns below. Use a single word for the group that rates events, the event and the interrupted service. Form the plural event by adding “s”. Either rule can come first. Choose rare, uncommon, occasional, common or frequent for the event frequency and low, moderate or high for each rating. Both rules must apply to the findings. Give a positive duration in hours, days, weeks or months using digits, one through twelve, or “a” or “an”. The interruption must strictly exceed the threshold. A month could be 28 to 31 days, so a month exceeds a week but may equal four weeks.

Print each option as one rating or two distinct field ratings joined by “and”, in either order. Including an already recorded field makes the addition incorrect even when its value agrees.

```python
from apcy.verify.helpers import risk

missing = risk.missing_ratings(
    "The market rates rare events as low likelihood and interruptions longer than "
    "a week as high severity. Which addition completes the risk register?",
    ["Field", "Entry"],
    [
        ["Asset", "Order system"],
        ["Threat", "Equipment failure"],
        ["Weakness", "No spare equipment"],
        ["Findings", "Faults are rare. A single fault could halt orders for a month."],
        ["Overall risk", "Moderate"],
    ],
)
assert risk.addition("High severity and low likelihood") == missing
assert risk.addition("Moderate overall risk and high severity") != missing
```

For `risk.upload-avoidance`, put the entire scenario and question in stem paragraphs as shown below. Use a capitalized organization name and either “optional photo uploads” or “optional guest photo uploads”. Write whole dollars with a dollar sign and optional thousands separators. Quote both implementation and upkeep for next year, even when one is zero.

Start each plan with one of these actions. “Remove the upload feature” and “Disable the upload feature” stop uploads. “Keep the upload feature” and “Screen incoming photos” allow uploads. “Replace the site with one lacking uploads” keeps online reservations, as does a replacement “without uploads” or “with uploads”. “Replace the site with phone reservations” ends online reservations. Every qualifying plan counts, so two affordable plans that meet both requirements make the question ambiguous.

```python
from apcy.verify.helpers import risk

loss = risk.expected_loss(
    "Seabird Rentals must keep online reservations. It expects to lose $5,800 next year "
    "from attacks through its site's optional photo uploads. The quoted costs cover next year. "
    "Which plan best meets the requirement and provides cost-effective risk avoidance?"
)
assert risk.plan("Remove the upload feature for $2,400 plus $1,850 in upkeep.").qualifies(loss)
assert not risk.plan("Disable the upload feature for $800 plus $5,000 in upkeep.").qualifies(loss)
assert not risk.plan("Screen incoming photos for $150 plus $450 in upkeep.").qualifies(loss)
```

### capacity

Follow the wording in the linked examples. Use one paragraph for the stem and one for each option. Only the console recipe takes a stimulus. Substitute a capitalized organization name and use whole numbers without leading zeros. Write prices with a dollar sign and optional thousands separators.

#### Device licences

For [`capacity.licence-cost`](../../tests/fixtures/verify/licence-cost.yaml), give positive counts of guides, shared tablets and desk computers. Quote a price per device and a price for one pack of a stated size. Print purchases for each guide, each tablet, the device total and a single pack. Repeat the pack size in its option.

Add the tablet and computer counts to find the number of licences needed. A single pack qualifies only if it covers all devices. A tie between that pack and individual licences produces two answers. Counting guides can also duplicate a correct purchase if there are exactly as many guides as devices. At a zero per-device rate, even buying extra licences costs the same.

```python
from apcy.verify.helpers import capacity

quote = capacity.licence_quote(
    "Clear Lake Trips has 14 guides, 6 shared tablets and 3 desk computers. "
    "The same detector costs $8 per device annually or $69 for a 10-device pack. "
    "Which purchase best covers the tablets and computers for a year at the lowest cost?"
)
assert quote.cheapest("Buy a single pack for up to 10 devices")
assert not quote.cheapest("Buy licences for the 9 devices")  # 9 × $8 = $72
```

#### Detector resources

For [`capacity.integrity-cost`](../../tests/test_verify_monitoring.py), spell out
two to five recipe files and one oven settings file. The plan covers the oven
settings and menus. Count a separate local check for each uncovered recipe.
Quote whole dollars and give four distinct pairs of monthly totals, local checks
alone first. Local checks alone must fit the budget and cost less than the plan
with the required additions.

For compact costs, give the order in the question as `(without the plan, then with it)`.
Write all four choices as pairs such as `($16, $28)`, with one space after the
comma and no final period. The hook checks the labels and computes the totals.
The [numeric order check](../contracts.md) checks the sequence of pairs.

For [`capacity.detector-reserves`](../../tests/fixtures/verify/detector-reserves.yaml), express processor use as a percentage of total capacity from 0% to 100% and memory in MB. Give free resources, audio reserves, peak signature detector use and anomaly detector use in that order. The reserves must fit before either detector runs.

Start an individual recommendation with `Use signature matching` or `Use anomaly analysis`. Continue with `because it leaves 13% and 320 MB` or `because it leaves 250 MB for audio`, substituting the amounts left after subtracting detector use from free capacity. Both remaining amounts must meet or exceed their reserves even if the option only cites memory. Every stated amount must be correct for the option to qualify.

The “either” recommendation requires both methods to fit after reserving resources. If individual recommendations also qualify, the runner reports multiple answers. For “neither”, each detector must consume more memory than the stated threshold, and that threshold must be at least the free memory minus the reserve.

#### Annual monitoring quotes

For [`capacity.console-budget`](../../tests/fixtures/verify/console-budget.yaml), caption one table `Annual endpoint monitoring quotes`. Give four distinct single-letter offers in uppercase. Use the columns `Offer`, `Per device`, `Fixed fee` and `Alert location` in any order. Each row must specify `Individual devices` or `Central console`. Give each offer one option like `Offer P, leaving $40 unspent`.

Multiply the per-device rate by the computer count and add the fixed fee once. Only central offers at or below the annual limit qualify. The verifier ranks these offers before checking the claimed balances. A wrong balance on a distractor is allowed. A wrong balance on the best offer leaves no answer, and a tie for best fails even if only one balance is correct.

#### Console coverage by group

Follow the [console coverage example](../../tests/fixtures/verify/console-coverage.yaml).
Give three groups distinct one- or two-word names, positive computer counts
and annual prices in whole dollars per computer for each plan. Keep the caption
and column names as shown. Rows and columns can appear in any order. Name the
group that requires console alerts in the stem. Each option names one group
alone or a pair in either order. All remaining groups use local alerts.

The verifier prices every assignment, including those absent from the options.
It counts computers reporting to the console among assignments that cover the
required group and fit the budget. Equal maximum counts fail even if the costs
differ. If the best assignment is absent, no option qualifies.

#### Unsent orders

For [`capacity.unsent-orders`](../../tests/fixtures/verify/unsent-orders.yaml), state that staff can stop one of four transfers and that orders have equal value and do not overlap. Give a distinct computer name in each option, starting with a lowercase letter and using lowercase letters, digits and hyphenated segments. The total must be positive and the sent count must be between zero and the total. In `Stop store-2 with 30 of 110 orders sent.` the intervention protects 80 orders. A tie for the greatest number protected fails verification.

### scans

For `scans.alert-deadline`, use one stimulus table as in the [scan timing example](../../tests/fixtures/verify/scan-timing.yaml). Omit the caption or use `Two scan methods on the same ticket terminal`. Print the four columns below in any order. Give each of two trials one row per load in any order. Use a single uppercase letter per trial and nonnegative whole seconds like `4 s`, without leading zeros.

Follow this wording in one stem paragraph. Choose `light` or `heavy` load and `a signature` or `an anomaly` alert. Give the deadline in positive whole seconds.

> A terminal with limited processing power uses signature matching and anomaly analysis. The trials follow their usual speed ranking. Under heavy load, a signature alert is due within 15 seconds of scan start. Delivery begins when scanning ends. Which result should the operator record?

Compare scan times alone at each load. Signature matching must scan faster at both loads and anomaly analysis slower at both. A tie or a change in ranking leaves the methods unresolved. For the requested trial and load, add scan and delivery times, then subtract the deadline. Here R scans faster even though M finishes delivery first. R takes 16 seconds under heavy load and misses the deadline by one second.

Give each option one paragraph naming a trial in the table. Use `1 second` or a plural duration like `2 seconds` with `early` or `late`. At equality use `Trial R would be exactly on time.` A correct calculation for the other trial fails the method check.

```python
from apcy.verify.helpers import scans

trials = scans.read_trials(
    ["Trial", "Processor load", "Scan time", "Delivery time"],
    [
        ["M", "Light", "6 s", "1 s"],
        ["R", "Light", "4 s", "6 s"],
        ["R", "Heavy", "9 s", "7 s"],
        ["M", "Heavy", "12 s", "2 s"],
    ],
)
stem = (
    "A terminal with limited processing power uses signature matching and anomaly analysis. "
    "The trials follow their usual speed ranking. Under heavy load, a signature alert is due "
    "within 15 seconds of scan start. Delivery begins when scanning ends. Which result should "
    "the operator record?"
)
expected = scans.alert_result(stem, trials)
assert expected == scans.claim("Trial R would be 1 second late.", trials)
assert expected != scans.claim("Trial M would be 1 second early.", trials)
assert expected != scans.claim("Trial R would be 6 seconds early.", trials)
```

### figures

Use one figure as the entire stimulus. Its caption sets the scope and its `alt` supplies the facts. Write the stem in paragraphs and each option in one paragraph. The linked synthetic records show the wording each recipe accepts. Keep the questions and captions in those forms, substituting capitalized names. Extra conditions, unknown options, duplicate choices and incomplete diagrams are findings.

The hooks read text only. **Compare the rendered SVG with the description by hand** whenever either changes. Check every label, dot, shaded boundary, height, connecting line and storage period. A passing hook cannot detect a line that moved in the drawing alone.

#### Outbound routes during an outage

Follow the [two-link example](../../tests/fixtures/verify/egress-outage.yaml). Describe
each two-word origin and its junction, the solid route to its normal link through a
numbered firewall, and the dashed route to the other link. Say whether that route
joins before or after the other link’s firewall. For route-only questions, give one choice for each origin
and failed link. The junction switches routes only when its own link fails. Draw
connections and crossings distinctly and check the direction of each arrow.

For work orders the stem selects one format for all four choices. The same origin
and outage can appear twice if the placements differ. Use the full form
`Parts counter during a cable outage. Install on the fiber route just after the merge`
or the compact form `Parts counter (cable outage), just after the fiber merge`.
A correct order identifies a backup route that bypasses both firewalls and
places the new firewall on the receiving solid route after the backup joins it.

#### Camera placement

Follow the [camera placement example](../../tests/fixtures/verify/camera-placement.yaml). Ask for both lab doors and give the reach above the surface directly beneath the camera. After `Four views show two doorway dots each.`, describe each location in any order. Name each wall or beam with one word and give it one option such as `On the north wall`.

> At the north wall, both dots are inside the shaded view, the mount is 3.6 m high and a 1.5 m platform is beneath it.

You can shorten the coverage to `both are inside`, or describe both outside or the left or right dot outside. Give positive heights in metres. A clear floor adds zero. Here the clearance is 2.1 m. A reach of 2.1 m makes the camera reachable. At 2.0 m both this wall and the clear-floor front beam in the example qualify, so verification fails.

#### Motion detector coverage

Follow the [motion example](../../tests/fixtures/verify/motion-change.yaml).
In the description give hourly pass counts for two named paths and one
sentence per field. Use distinct positive counts and a different path in each
field. The current field covers both doors. The proposed field covers both,
the east door or the west door. Each pass creates one routine alert. Each
choice states whether alerts increase or decrease and identifies the lost
door or says both doors still trigger alerts. Check the dots and path arrows
against the shading in both panels.

#### Guard at an access control vestibule

Follow the [guard post example](../../tests/fixtures/verify/vestibule-post.yaml).
Describe the window on the separate approach and the junction. List the three
remaining windows and both doors in the order a person encounters them. Use
one word to name each window, with one option per window. A post can see the
occupied vestibule with the doors shut if its window comes after the outer
door and before the inner door. Confirm that the rendered route, doors and
windows follow that order.

#### Outlet strip

Follow the [strip outage example](../../tests/fixtures/verify/strip-outage.yaml). State that the strip is disconnected from its panel and every device has a sole power source. Each panel feeds two loads, including the strip on one panel. The strip in turn supplies two devices. Describe each source once, in any order. Each of the five devices must have exactly one supply. Give two distinct services per option in either order.

```python
from apcy.verify.helpers import figures

lost = figures.strip_devices(
    "The south panel feeds the clock and the route display. "
    "The north panel feeds a shared outlet strip and the lamp. "
    "The strip supplies both the ticket terminal and the radio."
)
assert lost == figures.service_pair("Sending radio calls and issuing tickets")
assert lost != figures.service_pair("Showing the time and displaying routes")
assert lost != figures.service_pair("Lighting the office and sending radio calls")
```

#### Live viewing and replay

Follow the [terminal video example](../../tests/fixtures/verify/live-replay.yaml). The caption specifies yesterday's feeds and one area per camera. State that the supervisor watched throughout yesterday's shift and ask for an incident available for replay that they could also have seen live. Give each area one sentence like `The pier camera feeds a recorder and a live monitor.` Either destination may appear alone or first. Only the intersection qualifies.

Use the printed options for the boarding ramp, waiting area, ticket counter and end of the pier. The description can shorten `boarding ramp` to `ramp` and calls the last area `pier`. Give one retention statement like `The recorder keeps video for three days.` Use whole days in digits or spell out two through twelve. The recipe requires at least two days to cover all of yesterday without assuming a shift or replay time.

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
4. **An option you can read but that is wrong is `False`. An option you cannot read at all is a finding**: raise, naming the option and what it should look like (the firewall, address and log recipes do). A silent `False` would let a typo, or the true answer written in a form the parser skips, pass as a wrong distractor. **A question you cannot read is a defect**: raise, with a message that says what the question should print. The runner reports the exception with the item id.
5. **Make ties loud.** If the question has no unique computed answer (two sources tied for most frequent), raise instead of choosing.

## Reading the output

```
apcy verify: ok (18 script-verified, 68 conceptual)
  exams/fixtures/fx-verify: 16 script-verified, 2 conceptual
conceptual in fx-verify (not script-verified): q17, q18
```

A failure prints `<file>: verification: <item id>: <message>` and exits 1. The conceptual lines are printed then too. Both modes reject empty item banks and missing shared stimuli. The default mode requires a manifest and exactly the questions numbered 1 through `question_count`.

| Message | Meaning |
|---|---|
| `key is C but the predicate of hook H selects A (wrong key letter)` | the hook is sound; the key letter is wrong |
| `not unique: options B, D all satisfy the predicate` | the question has two correct answers (or a distractor is correct) |
| `no option satisfies the predicate ... (key is C)` | the computed answer is not printed as an option |
| `unknown helper 'x'` / `unknown hook 'h.y'` | the hook name is not registered |
| `marked computed but no hook is named` | `kind: computed` needs a real hook |
| `could not evaluate the item: ...` | the question does not print what the hook needs, or is ambiguous |
| `missing stimulus 'x'` | the item's `stimulus.ref` names no record in `stimuli/` |
| `manifest says N question(s) but M item record(s) were read` | the exam is incomplete or has stray records |

## Scope

`apcy verify` never runs an FRQ part. FRQ consistency (earn rules, evidence rows, the two FRQ hooks `frq.firewall-verdict` and `frq.chmod-result`) is checked by `apcy frq check` (A0.10); an item hook name in an FRQ part's `verification` fails there. Conceptual correctness belongs to reviewers. The computed items are the ones where a script can say more than a reviewer's eye.
