"""Read shared staff listings, physical access records and wireless inventories offline."""

import re
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime, timedelta
from itertools import pairwise

from apcy.verify.helpers import logs, permissions
from apcy.verify.items import Option, ParsedItem, inline_text
from apcy.verify.registry import hook

_ORG = r"[A-Z][A-Za-z]*(?: [A-Z][A-Za-z]*)*"
_ACCOUNT = r"[a-z][a-z0-9_-]*"
_FILE = r"[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*"
_NUMBER = r"[1-9][0-9]*"


def _read(pattern: str, text: str, expected: str) -> re.Match[str]:
    match = re.fullmatch(pattern, text)
    if not match:
        raise ValueError(f"expected {expected}, got {text!r}")
    return match


def _question(item: ParsedItem, pattern: str, *blocks: str) -> re.Match[str]:
    if len(item.stem) != 1 or item.stem[0]["type"] != "paragraph":
        raise ValueError("print the whole question in one paragraph")
    if tuple(b["type"] for b in item.stimulus) != blocks:
        raise ValueError(f"expected stimulus blocks {blocks}")
    return _read(pattern, item.stem_text, "the complete question and its conditions")


def _options(item: ParsedItem) -> Iterator[Option]:
    if len(item.options) != 4:
        raise ValueError("expected four choices")
    seen = set()
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph":
            raise ValueError(f"option {option.label}: expected one paragraph")
        if option.text in seen:
            raise ValueError(f"option {option.label}: duplicate choice")
        seen.add(option.text)
        yield option


def _choices(item: ParsedItem, pattern: str, expected: str) -> Iterator[re.Match[str]]:
    for option in _options(item):
        yield _read(pattern, option.text, f"option {option.label} to give {expected}")


def _pairings(item: ParsedItem, claims: dict[str, bool]) -> list[bool]:
    """Require all four combinations so neither fact alone selects the answer."""
    flags = []
    for option in _options(item):
        if option.text not in claims:
            raise ValueError(f"option {option.label}: unsupported pairing {option.text!r}")
        flags.append(claims[option.text])
    return flags


@dataclass(frozen=True)
class _Staff:
    owners: dict[str, str]
    player: str
    mode: permissions.Mode
    authorized: str
    members: set[str]
    signed_in: set[str]

    def access(self, account: str) -> tuple[str, permissions.Triplet]:
        if account == self.owners[self.player]:
            return "the owner", self.mode.owner
        if account in self.members:
            return "the file group", self.mode.group
        return "other users", self.mode.others


def _staff(item: ParsedItem, pattern: str) -> tuple[_Staff, re.Match[str]]:
    question = _question(item, pattern, "paragraph", "code", "paragraph")
    intro, terminal, policy = item.stimulus
    _read(
        rf"{_ORG} uses standard Linux file permissions\. The listing shows the owners of three "
        r"files and the current permissions of the compiled animation player\. "
        r"Its owner needs to run it\.",
        inline_text(intro["text"]),
        "a three-file inventory and an executable player",
    )
    lines = terminal["text"].splitlines()
    if (
        terminal.get("variant") != "terminal"
        or len(lines) != 6
        or lines[0].split() != ["Owner", "File"]
        or lines[4]
    ):
        raise ValueError("expected Owner/File, three rows, a blank line and one listing")
    owners = {}
    for line in lines[1:4]:
        owner, name = _read(rf"({_ACCOUNT}) +({_FILE})", line, "owner and file").groups()
        if name in owners:
            raise ValueError(f"duplicate file {name}")
        owners[name] = owner
    bits, owner, group, date, player = _read(
        rf"(-[rwx-]{{9}}) +{_NUMBER} +({_ACCOUNT}) +({_ACCOUNT}) +{_NUMBER} +"
        rf"([A-Z][a-z]{{2}} +[0-9]{{1,2}} [0-9]{{2}}:[0-9]{{2}}) +({_FILE})",
        lines[5],
        "a plain regular file listing with a date and time",
    ).groups()
    datetime.strptime("2000 " + date, "%Y %b %d %H:%M")
    mode = permissions.decode(bits).mode
    if owners.get(player) != owner or not mode.owner.execute:
        raise ValueError("the executable player and owner must agree with the inventory")
    authorized, team, member1, member2, user1, user2 = _read(
        rf"Studio policy allows only ({_ACCOUNT}) to edit the player\. "
        rf"The members of ({_ACCOUNT}) are ({_ACCOUNT}) and ({_ACCOUNT})\. "
        rf"Only ({_ACCOUNT}) and ({_ACCOUNT}) were signed in during the unauthorized edit\.",
        inline_text(policy["text"]),
        "one authorized editor, file group members and signed-in accounts",
    ).groups()
    members, signed_in = {member1, member2}, {user1, user2}
    if group != team or len(members) != 2 or len(signed_in) != 2:
        raise ValueError("expected the listed group and distinct ordinary accounts in each pair")
    if "root" in members | signed_in | {authorized, *owners.values()}:
        raise ValueError("use ordinary accounts for standard Linux permissions")
    return _Staff(owners, player, mode, authorized, members, signed_in), question


@hook("permissions.group-transition")
def group_transition(item: ParsedItem) -> list[bool]:
    staff, command = _staff(
        item,
        rf"The administrator proposes chmod ([0-7]{{3}}) ({_FILE})\. Which entry correctly "
        r"records the file group’s permissions before and after this change\?",
    )
    result = permissions.chmod(staff.mode, command[1])
    if command[2] != staff.player or not result.owner.execute:
        raise ValueError("apply the command to the player and preserve owner execute")
    transition = (staff.mode.group.letters, result.group.letters)
    pattern = r"([r-][w-][x-]) to ([r-][w-][x-])"
    return [m.groups() == transition for m in _choices(item, pattern, "two permission triplets")]


@hook("permissions.edit-path")
def edit_path(item: ParsedItem) -> list[bool]:
    staff, _ = _staff(
        item,
        r"Under the permissions shown in the listing, which account and access class could "
        r"explain the unauthorized edit during the recorded sign-ins\?",
    )
    writers = {}
    for user in staff.signed_in - {staff.authorized}:
        access_class, rights = staff.access(user)
        if rights.write:
            writers[user] = access_class
    if len(writers) != 1:
        raise ValueError("expected exactly one unauthorized signed-in writer")
    known = set(staff.owners.values()) | staff.members | staff.signed_in | {staff.authorized}
    pattern = rf"({_ACCOUNT}) using the rights of (the file group|the owner|other users)"
    flags = []
    for claim in _choices(item, pattern, "an account and access class"):
        if claim[1] not in known:
            raise ValueError(f"unknown account in option {claim[0]!r}")
        flags.append(writers.get(claim[1]) == claim[2])
    return flags


@hook("capacity.transfer-coverage")
def transfer_coverage(item: ParsedItem) -> list[bool]:
    staff, limits = _staff(
        item,
        rf"The studio has \$({_NUMBER}) to detect transfers of the three listed files, "
        rf"even when the originals stay unchanged\. Each \$({_NUMBER}) data loss prevention "
        r"\(DLP\) subscription covers one owner’s files\. Which plan covers the most files "
        r"within budget\?",
    )
    budget, price = map(int, limits.groups())
    owners = set(staff.owners.values())
    pattern = (
        rf"Buy DLP for (?P<owner>{_ACCOUNT}) and spend \$(?P<extra>{_NUMBER}) on "
        rf"(?:digest checks|a decoy) for (?P<other>{_ACCOUNT})\."
        rf"|Buy separate DLP subscriptions for (?P<first>{_ACCOUNT}) and (?P<second>{_ACCOUNT})\."
        r"|Buy a separate DLP subscription for each listed file\."
    )
    coverage = []
    pairs = set()
    for plan in _choices(item, pattern, "a DLP plan"):
        first = plan["owner"] or plan["first"]
        second = plan["other"] or plan["second"]
        if first and (first == second or not {first, second} <= owners):
            raise ValueError(f"expected distinct file owners in option {plan[0]!r}")
        if plan["owner"]:
            # Neither a digest check nor a decoy detects copies of the unchanged originals.
            covered, cost = {first}, price + int(plan["extra"])
        elif plan["first"]:
            covered, cost = {first, second}, 2 * price
            pair = frozenset(covered)
            if pair in pairs:
                raise ValueError(f"duplicate owner pair in option {plan[0]!r}")
            pairs.add(pair)
        else:
            covered, cost = owners, len(staff.owners) * price
        count = sum(owner in covered for owner in staff.owners.values())
        coverage.append(count if cost <= budget else 0)
    best = max(coverage)
    if not best or coverage.count(best) != 1:
        raise ValueError("no unique affordable plan with the most files monitored")
    return [count == best for count in coverage]


_ROOM = r"[a-z]+(?: [a-z]+)?"
_CAMERA = rf"([a-z]+) coat (?:entered from ([a-z]+)|seen in ({_ROOM})|left through ([a-z]+) exit)"
_INTERVIEW = (
    r"([a-z]+) badge holder (?:believed a false delivery claim and held door for visitor"
    r"|was unaware of second entrant)"
)


def _routes(
    item: ParsedItem, coats: set[str]
) -> tuple[dict[str, list[str]], dict[tuple[str, str], str]]:
    (block,) = item.logs()
    if block.caption or [n for n, _ in block.rows] != list(range(1, len(block.rows) + 1)):
        raise ValueError("expected consecutively numbered door, camera and interview rows")
    rows = logs.parse_rows(block.rows, family="system_log")
    if len({(row.fields["host"], row.time.date()) for row in rows}) != 1 or any(
        a.time >= b.time for a, b in pairwise(rows)
    ):
        raise ValueError("expected one host and date with strictly increasing timestamps")

    doors, entries, interviews = set(), set(), set()
    paths = {coat: [] for coat in coats}
    sightings = {}
    for row in rows:
        process, message = row.fields["process"], row.fields["message"]
        _read(r"[a-z][a-z0-9-]*", row.fields["host"], "a simple host name")
        if row.text[0].isdigit() or row.fields["pid"] or "\n" in row.text:
            raise ValueError(f"row {row.number}: expected one event without prefix or process ID")
        if process == "door":
            door = _read(r"([a-z]+), one badge scan, two people", message, "a door count")[1]
            if door in doors:
                raise ValueError(f"duplicate scan for {door}")
            doors.add(door)
        elif process == "camera":
            coat, entry, room, exit_door = _read(_CAMERA, message, "a coat sighting").groups()
            if coat not in paths:
                raise ValueError(f"unidentified coat {coat}")
            path = paths[coat]
            if entry and not path and entry in doors - entries:
                entries.add(entry)
                path.append(entry)
            elif room and len(path) in (1, 2) and room not in path:
                path.append(room)
                sightings[room, row.clock.isoformat()] = coat
            elif exit_door and len(path) == 3 and exit_door in doors:
                path.append(exit_door)
            else:
                raise ValueError(f"row {row.number}: inconsistent camera sequence for {coat}")
        elif process == "interview":
            door = _read(_INTERVIEW, message, "a badge holder interview")[1]
            if door not in entries - interviews:
                raise ValueError(f"unmatched or repeated interview for {door}")
            interviews.add(door)
        else:
            raise ValueError(f"unexpected process {process}")
    if doors != interviews or any(len(path) != 4 for path in paths.values()):
        raise ValueError("expected an entry, two room sightings and an exit for both visitors")
    return paths, sightings


@hook("logs.visitor-route")
def visitor_route(item: ParsedItem) -> list[bool]:
    clock = r"[0-9]{2}:[0-9]{2}:[0-9]{2}"
    question = _question(
        item,
        r"Which route follows the visitor in the (?P<coat>[a-z]+) coat from entry to exit\?"
        rf"|At (?P<search>{clock}) the (?P<room>{_ROOM}) camera shows a visitor searching "
        rf"the trash for customer records\. At (?P<watch>{clock}) it shows a visitor watching "
        r"a clerk type a password\. Which attack and route match the visitor in the "
        r"(?P<target>[a-z]+) coat\?",
        "paragraph",
        "log",
    )
    target = question["coat"] or question["target"]
    descriptions = _read(
        rf"{_ORG} matched its door records with camera footage\. Two visitors entered without "
        r"permission\. One wore a ([a-z]+) coat and the other a ([a-z]+) coat\. Neither changed "
        r"coats\. Company policy allows one person through the door per badge scan\.",
        inline_text(item.stimulus[0]["text"]),
        "two distinct visitors with stable coat descriptions",
    )
    coats = set(descriptions.groups())
    if len(coats) != 2 or target not in coats:
        raise ValueError("name one of two distinguishable coats")
    paths, sightings = _routes(item, coats)
    doors = {path[0] for path in paths.values()}
    rooms = {room for path in paths.values() for room in path[1:3]}
    if len(rooms) != 2:
        raise ValueError("the cameras must cover the same two rooms")
    if question["room"]:
        attacks = {
            "Dumpster diving": sightings.get((question["room"], question["search"])),
            "Shoulder surfing": sightings.get((question["room"], question["watch"])),
        }
        if set(attacks.values()) != coats:
            raise ValueError("match each observation to a different visitor in the named room")
        claims = {}
        for coat, (entry, first, second, end) in paths.items():
            route = f"{entry} door, {first}, {second}, {end} exit"
            for attack, observed in attacks.items():
                claims[f"{attack} ({route})"] = observed == target == coat
        return _pairings(item, claims)

    pattern = rf"([A-Z][a-z]+) door, ({_ROOM}), ({_ROOM}), ([a-z]+) exit"
    flags = []
    for route in _choices(item, pattern, "entry door, two rooms and exit"):
        start, first, second, end = route.groups()
        if start.lower() not in doors or end not in doors or {first, second} != rooms:
            raise ValueError(f"unknown door or invalid rooms in option {route[0]!r}")
        flags.append([start.lower(), first, second, end] == paths[target])
    return flags


def _excerpt(item: ParsedItem, title: str, pattern: str) -> re.Match[str]:
    matches = [block for block in item.stimulus if block.get("title") == title]
    if len(matches) != 1:
        raise ValueError(f"expected one {title} excerpt")
    body = matches[0]["body"]
    if len(body) != 1 or body[0]["type"] != "paragraph":
        raise ValueError(f"expected one paragraph in {title}")
    return _read(pattern, inline_text(body[0]["text"]), title)


@hook("policy.disclosed-code")
def disclosed_code(item: ParsedItem) -> list[bool]:
    question = _question(
        item,
        r"In the rehearsal account incident, (?:what did sharing the code enable the outsider "
        r"to do\?|each service requires the password and its own code\. The (?P<public>[a-z]+) "
        r"lists public concert dates and the (?P<private>[a-z]+) lists students’ private phone "
        r"numbers\. After the disclosure, which service faces a higher chance of unauthorized "
        r"sign-in, and where would reading these records cause greater harm to privacy\?)",
        "excerpt",
        "excerpt",
        "excerpt",
    )
    first, second, shared = _excerpt(
        item,
        "Rehearsal account",
        r"An outsider knew a teacher's password and tried to sign in as the teacher to "
        r"the ([a-z]+ [a-z]+) and the ([a-z]+ [a-z]+)\. Each service sent a separate "
        r"sign-in code\. The teacher shared the current ([a-z]+) code with the outsider\.",
    ).groups()
    services = {name.split()[-1]: name for name in (first, second)}
    if len(services) != 2 or shared not in services:
        raise ValueError("the shared code must identify one service")
    if question["private"]:
        if {question["public"], question["private"]} != services.keys():
            raise ValueError("assign the public and private records to the two named services")
        claims = {
            f"{likely.capitalize()} for likelihood, {impact} for impact": (
                likely == shared and impact == question["private"]
            )
            for likely in services
            for impact in services
        }
        return _pairings(item, claims)

    pattern = (
        r"Complete the sign-in to the ([a-z]+ [a-z]+) as the teacher"
        r"|Reset the teacher's password for the ([a-z]+ [a-z]+)"
        r"|Complete both sign-ins as the teacher with the shared code"
        r"|Complete sign-ins to the ([a-z]+ [a-z]+) and the ([a-z]+ [a-z]+) as the teacher"
    )
    answers = []
    for claim in _choices(item, pattern, "a sign-in or password reset"):
        if claim[3] and {claim[3], claim[4]} != set(services.values()):
            raise ValueError("the combined claim must name both services")
        service = claim[1] or claim[2]
        if service and service not in services.values():
            raise ValueError(f"unknown service in {claim[0]!r}")
        answers.append(claim[1] == services[shared])
    return answers


_CLOCK = r"([0-2][0-9]:[0-5][0-9])"


@hook("policy.login-trial")
def login_trial(item: ParsedItem) -> list[bool]:
    submitted = _question(
        item,
        rf"At {_CLOCK} the outsider submitted the password and shared code on the tablet\. "
        r"Which assessment of the outsider's access best fits the policy trial\?",
        "excerpt",
        "excerpt",
        "excerpt",
    )[1]
    opened, teacher, outsider, start, issued, observed, closed, edited = _excerpt(
        item,
        "Policy trial",
        rf"In a separate test at {_CLOCK}, a teacher opened session ({_NUMBER}) and an outsider "
        rf"with the password opened session ({_NUMBER})\. At {_CLOCK} the service added phone "
        rf"approval to the password requirement for new logins\. At {_CLOCK} it issued a "
        rf"two-minute code for the outsider's tablet login\. The teacher shared it\. At {_CLOCK} "
        rf"the service closed session ({_NUMBER}) and accepted an edit from session ({_NUMBER})\.",
    ).groups()
    if teacher == outsider or {teacher, outsider} != {closed, edited} or submitted != observed:
        raise ValueError("expected separate session outcomes at the time of the login attempt")
    times = [datetime.strptime(t, "%H:%M") for t in (opened, start, issued, submitted)]
    if any(a >= b for a, b in pairwise(times)):
        raise ValueError("expected sessions, policy change, code issue and attempt in that order")
    elapsed = times[-1] - times[-2]
    if elapsed == timedelta(minutes=2):
        raise ValueError("avoid the ambiguous minute of expiry")
    outcome = (elapsed < timedelta(minutes=2), edited == outsider)
    pattern = (
        r"The tablet login (failed|succeeded) and the outsider's earlier session "
        r"(was closed|remained usable)\."
    )
    return [
        (m[1] == "succeeded", m[2] == "remained usable") == outcome
        for m in _choices(item, pattern, "the login and earlier session outcomes")
    ]


@hook("policy.reference-type")
def reference_type(item: ParsedItem) -> list[bool]:
    _question(
        item,
        r"Under the order policy, which submission lets an attacker pass the check and send "
        r"a value of the wrong type to the index\?",
        "excerpt",
        "excerpt",
        "excerpt",
        "excerpt",
    )
    limit, strict, partial = _excerpt(
        item,
        "Order policy",
        rf"Page references must be whole numbers from 1 through ({_NUMBER})\. "
        r"The (form|importer) requires one to three digits with no other characters\. "
        r"The (form|importer) accepts three characters if the first and last are digits\. "
        r"Both paths send accepted references unchanged to the index\.",
    ).groups()
    if strict == partial or int(limit) > 999:
        raise ValueError("expected two different checks and a page limit of at most three digits")
    pattern = r"Submit ([A-Za-z0-9]+) through the (form|importer)\."
    answers = []
    for value, path in (m.groups() for m in _choices(item, pattern, "a reference and path")):
        digits = value.isdecimal()
        if path == strict:
            accepted = len(value) <= 3 and digits
        else:
            accepted = len(value) == 3 and value[0].isdecimal() and value[-1].isdecimal()
        # A number outside the page range still has the required type.
        answers.append(accepted and not digits)
    return answers


_NETWORK = r"[A-Z][a-z]+ [0-9]{2}"


def _wireless(item: ParsedItem) -> tuple[str, str, dict[str, str], dict[str, tuple[bool, str]]]:
    name, genuine = _read(
        rf"{_ORG} uses the network name “({_NETWORK})” for staff\. Technicians confirmed "
        rf"that radio ({_NUMBER}) in the survey is the staff access point\. The proposed "
        r"replacement profiles have not been put into service\.",
        inline_text(item.stimulus[0]["text"]),
        "the staff name and a confirmed radio, separate from the proposed profiles",
    ).groups()
    survey, settings, report = item.tables()
    _read(r"Broadcasts observed at (?:[01][0-9]|2[0-3]):[0-5][0-9]", survey.caption, "survey time")
    if (
        survey.columns != ("Radio", "Network name")
        or settings.caption != "Replacement profiles"
        or settings.columns != ("Profile", "Broadcast beacons", "Protection")
        or report.caption != "Network scanner report"
        or report.columns != ("Finding", "Scanner severity", "Exposure test", "Recommended action")
    ):
        raise ValueError("expected broadcast, replacement profile and scanner tables")
    for table in (survey, settings, report):
        if not table.rows or any(
            len(row) != len(table.columns) or not all(c.strip() for c in row) for row in table.rows
        ):
            raise ValueError(f"incomplete table {table.caption!r}")
    radios = {}
    for radio, network in survey.rows:
        _read(_NUMBER, radio, "a positive radio number")
        _read(_NETWORK, network, "one network name with two digits")
        if radio in radios or network in radios.values():
            raise ValueError("ambiguous radio or repeated network name")
        radios[radio] = network
    if radios.get(genuine) != name:
        raise ValueError("the confirmed radio must advertise the staff name")
    profiles = {}
    for profile, beacons, protection in settings.rows:
        _read(_NUMBER, profile, "a positive profile number")
        _read(r"Yes|No", beacons, "a Yes or No beacon setting")
        _read(r"WPA3|WEP|Original WPA", protection, "a listed protection protocol")
        if profile in profiles:
            raise ValueError(f"repeated profile {profile}")
        profiles[profile] = (beacons == "Yes", protection)
    return name, genuine, radios, profiles


def _inventory_question(item: ParsedItem, pattern: str) -> re.Match[str]:
    return _question(item, pattern, "paragraph", "table", "table", "table")


@hook("policy.wireless-profile")
def wireless_profile(item: ParsedItem) -> list[bool]:
    _inventory_question(
        item,
        r"Which replacement profile best meets both goals of making the network harder to "
        r"discover and giving intercepted traffic the strongest protection listed\?",
    )
    _, _, _, profiles = _wireless(item)
    pattern = rf"Profile ({_NUMBER}) with beacons (enabled|disabled)"
    flags = []
    for claim in _choices(item, pattern, "a profile and its beacon setting"):
        if claim[1] not in profiles or profiles[claim[1]][0] != (claim[2] == "enabled"):
            raise ValueError(f"option {claim[0]!r} conflicts with the profile table")
        broadcast, protection = profiles[claim[1]]
        flags.append(not broadcast and protection == "WPA3")
    if len(flags) != len(profiles) or sum(flags) != 1:
        raise ValueError("offer each profile once and meet both goals in exactly one profile")
    return flags


@hook("policy.profile-comparison")
def profile_comparison(item: ParsedItem) -> list[bool]:
    pair = _inventory_question(
        item,
        rf"A technician must choose between profiles ({_NUMBER}) and ({_NUMBER})\. "
        r"The goal is to make the network harder to discover\. Which entry best records "
        r"the choice and compares how the profiles protect intercepted frames\?",
    ).groups()
    _, _, _, profiles = _wireless(item)
    if not set(pair) <= profiles.keys() or len({profiles[p][0] for p in pair}) != 2:
        raise ValueError("expected two known profiles with different beacon settings")
    hidden, visible = sorted(pair, key=lambda p: profiles[p][0])
    if profiles[hidden][1] != "WPA3":
        raise ValueError("the less visible profile must use WPA3 to compare equal or stronger")
    equal = profiles[hidden][1] == profiles[visible][1]
    pattern = (
        rf"Install profile ({_NUMBER})\. (It gives intercepted frames stronger protection"
        r"|Both profiles give intercepted frames equal protection)\."
    )
    answers = []
    for claim in _choices(item, pattern, "a profile and a protection comparison"):
        if claim[1] not in pair:
            raise ValueError(f"profile outside the comparison in {claim[0]!r}")
        answers.append(claim[1] == hidden and claim[2].startswith("Both") == equal)
    return answers


@hook("policy.network-lookalike")
def network_lookalike(item: ParsedItem) -> list[bool]:
    """Support a single adjacent swap, with clearly unrelated names on the other radios."""
    _inventory_question(
        item,
        r"Which broadcast in the survey warrants investigation as a possible evil twin of "
        r"the staff network\?",
    )
    name, genuine, radios, _ = _wireless(item)
    swaps = {name[:i] + b + a + name[i + 2 :] for i, (a, b) in enumerate(pairwise(name)) if a != b}
    staff_pairs = set(pairwise(name.split()[0].lower()))
    matches = set()
    for radio, observed in radios.items():
        if radio == genuine:
            continue
        if observed in swaps:
            matches.add(radio)
        elif not staff_pairs.isdisjoint(pairwise(observed.split()[0].lower())):
            # The supported unrelated words share no two-letter sequence with the staff word.
            # Leave other spellings for review instead of ranking them by an unstated score.
            raise ValueError("cannot rule out a competing lookalike")
    if len(matches) != 1:
        raise ValueError("expected a single lookalike of the confirmed network")
    pattern = rf"The broadcast from radio ({_NUMBER})"
    offered = [m[1] for m in _choices(item, pattern, "a radio in the survey")]
    if set(offered) != radios.keys():
        raise ValueError("offer each surveyed radio once")
    return [radio in matches for radio in offered]
