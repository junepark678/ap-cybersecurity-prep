"""Checks for the hand-written questions of topic 3.1.

Each reads the facts and the thing asked about from the page and returns the answer: an option's id,
or the value of a number question.
"""

from __future__ import annotations

import re


def _text(printed, kind, place="passage"):
    return " ".join(b["text"] for b in getattr(printed, place) if b["type"] == kind)


def _lines(printed):
    """The lines of each code block in the passage, one list a block."""
    return [b["text"].splitlines() for b in printed.passage if b["type"] == "code"]


def _items(printed):
    (block,) = [b for b in printed.passage if b["type"] == "list"]
    return block["items"]


def _option(printed, words):
    (found,) = [key for key, content in printed.options.items() if content[0]["text"] == words]
    return found


def _replies(printed):
    """Each request to the broadcast address is answered by every device."""
    text = _text(printed, "paragraph")
    sent = int(re.search(r"sends (\d+) echo requests a second", text).group(1))
    answering = int(re.search(r"(\d+) devices answer each one", text).group(1))
    return str(sent * answering)


def _receiver(printed):
    """Whose card the gateway pairs with the address of the device asked about."""
    listed, table = _lines(printed)
    device = {}
    for line in listed[1:]:
        name, address, card = re.fullmatch(r"(.+?)\s{2,}(\.\d+)\s+(\.\.\.\w+)", line).groups()
        device[name] = (address, card)
    paired = dict(line.split() for line in table[1:])
    asked = re.search(r"meant for the (.+?) now", _text(printed, "paragraph", "stem")).group(1)
    card = paired[device[asked][0]]
    (owner,) = [name for name, (_, held) in device.items() if held == card]
    return _option(printed, f"The {owner}")


def _order(printed):
    """The servers in the order of their sign-ins, each reached from one reached before."""
    (record,) = [b for b in printed.passage if b["type"] == "log"]
    lines = sorted(
        re.fullmatch(r"(\d\d:\d\d) (\w+): sign-in from (\S+)", row["text"]).groups()
        for row in record["rows"]
    )
    reached = []
    for _, server, source in lines:
        outside = re.fullmatch(r"[\d.]+", source)
        if not (source in reached or (outside and not reached)):
            raise ValueError(f"{server} was reached from a machine not yet held: {source}")
        reached.append(server)
    return _option(printed, ", ".join(reached).capitalize())


def _open_jack(printed):
    """The open jack in the room where the person asked about is."""
    (listed,) = _lines(printed)
    room = re.search(r"patient in the (.+?) onto", _text(printed, "paragraph", "stem")).group(1)
    jacks = [re.fullmatch(r"(J\d)\s+(.+?)\s{2,}(.+)", line).groups() for line in listed[1:]]
    (found,) = [jack for jack, at, setting in jacks if at == room and setting == "open"]
    return _option(printed, found)


def _reachable_network(printed):
    """The network heard outside, joined without a sign-in and holding the registers."""
    fits = []
    for line in _items(printed):
        name, facts = line.split(": ", 1)
        if facts.split("; ") == ["no sign-in", "registers on it", "heard in street"]:
            fits.append(name)
    (found,) = fits
    return _option(printed, found)


def _outside_signal(printed):
    """The access point heard somewhere outside the secured space."""
    listed = re.search(r"secured space is its (.+?)\.", _text(printed, "paragraph")).group(1)
    secured = {place.removeprefix("locked ") for place in re.split(r", | and ", listed)}
    fits = []
    for line in _items(printed):
        name, places = line.split(" is heard in: ")
        if set(places.split(", ")) - secured:
            fits.append(name)
    (found,) = fits
    return _option(printed, found)


def _first_fix(printed):
    """Highest severity among the devices a guest can reach."""
    one, other = re.search(
        r"Guests can reach the (.+?) and the (.+?), and nothing else", _text(printed, "paragraph")
    ).groups()
    (listed,) = _lines(printed)
    severity = dict(re.fullmatch(r"(.+?)\s+(\w+)", line).groups() for line in listed[1:])
    ranks = ("Low", "Medium", "High", "Critical")
    first = max((one, other), key=lambda device: ranks.index(severity[device]))
    return _option(printed, f"The {first}’s")


CHECKS = {
    "s12": _replies,
    "s14": _receiver,
    "s22": _order,
    "s25": _open_jack,
    "s26": _reachable_network,
    "s29": _outside_signal,
    "s39": _first_fix,
}
