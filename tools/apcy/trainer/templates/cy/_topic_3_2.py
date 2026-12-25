"""Checks for the hand-written questions of topic 3.2.

Each reads the rule and the facts asked about from the page and returns the answer: an option's id,
or the value of a number question.
"""

from __future__ import annotations

import ipaddress
import re


def _text(printed, place="passage"):
    return " ".join(b["text"] for b in getattr(printed, place) if b["type"] == "paragraph")


def _rows(printed, at=0):
    return [b for b in printed.passage if b["type"] == "table"][at]["rows"]


def _log(printed):
    (record,) = [b for b in printed.passage if b["type"] == "log"]
    return [row["text"] for row in record["rows"]]


def _option(printed, words):
    (found,) = [key for key, content in printed.options.items() if content[0]["text"] == words]
    return found


def _open_ports(printed):
    """Ports with nothing plugged in that are still up."""
    return str(sum(plugged == "nothing" and state == "up" for _, plugged, state in _rows(printed)))


def _outside_change(printed):
    """The change from outside the management network, or not sent to the central log."""
    text = _text(printed)
    network = ipaddress.ip_network(re.search(r"network, ([\d./]+),", text).group(1))
    server = re.search(r"records each on (\S+?)\.", text).group(1)
    fits = []
    for number, line in enumerate(_log(printed), 1):
        source, sent = re.fullmatch(r"from ([\d.]+), sent to (\S+)", line).groups()
        if ipaddress.ip_address(source) not in network or sent != server:
            fits.append(number)
    (found,) = fits
    return _option(printed, f"Change {found}")


def _stale_laptop(printed):
    limit = int(re.search(r"within the last (\d+) days", _text(printed)).group(1))
    (found,) = [laptop for laptop, days in _rows(printed) if int(days) > limit]
    return _option(printed, f"Laptop {found}")


def _join_refused(printed):
    """The first step of the join that fails."""
    facts = dict(line.split(": ", 1) for line in _log(printed))
    listed = [address for _, address in _rows(printed)]
    if facts["passphrase"] != "accepted":
        words = "Its passphrase does not match the network’s"
    elif facts["new laptop"] not in listed:
        words = "Its address is not on the approved list"
    else:
        raise ValueError("nothing on the page refuses the laptop")
    return _option(printed, words)


def _left_behind(printed):
    """The device that has no WPA3."""
    (found,) = [device for device, has in _rows(printed) if "WPA3" not in has.split(", ")]
    words = {
        "card reader": "The card reader, which uses WPA as well",
        "label printer": "The label printer, which has no WPA3",
        "stock tablet": "The stock tablet, which is not wired in",
        "till": "The till, which would need a new address",
    }
    return _option(printed, words[found])


def _lost_place(printed):
    lost = [
        place for place, before, after in _rows(printed) if before != "none" and after == "none"
    ]
    (indoor,) = [place for place in lost if place != "sidewalk"]
    return _option(printed, f"The {indoor} lost its signal")


def _power(printed):
    passing = [power for power, room, walk in _rows(printed) if room != "none" and walk == "none"]
    return _option(printed, min(passing, key=lambda power: int(power.rstrip("%"))))


def _weak(printed):
    return str(sum(kind in ("WEP", "WPA") or wps == "on" for _, kind, wps in _rows(printed)))


def _misplaced(printed):
    (found,) = [
        port
        for port, device, segment in _rows(printed)
        if segment != ("guest" if "visitor" in device else "staff")
    ]
    return _option(printed, f"Port {found}")


def _vpn_line(printed):
    """The first line of the list that fits the sign-in."""
    days = int(re.search(r"over (\d+) days", " ".join(_list(printed))).group(1))
    text = _text(printed)
    open_ = "account is open" in text
    old = int(re.search(r"updated (\d+) days ago", text).group(1)) > days
    both = "a key pair and a second factor" in text
    if not open_:
        return _option(printed, "Line 1, which refuses it")
    if old:
        return _option(printed, "Line 2, which refuses it")
    return _option(printed, "Line 3, which admits it" if both else "Line 4, which refuses it")


def _list(printed):
    (block,) = [b for b in printed.passage if b["type"] == "list"]
    return block["items"]


def _meets(printed):
    text = _text(printed)
    protocol = re.search(r"asks for (\w+),", text).group(1)
    bits = int(re.search(r"at least (\d+) bits", text).group(1))
    fits = []
    for point, offered, wps in _rows(printed):
        kind, size = re.fullmatch(r"(\w+), (\d+)-bit", offered).groups()
        if kind == protocol and int(size) >= bits and wps == "off":
            fits.append(point)
    (found,) = fits
    return _option(printed, f"Access point {found}")


CHECKS = {
    "s14": _open_ports,
    "s15": _outside_change,
    "s16": _stale_laptop,
    "s22": _join_refused,
    "s23": _left_behind,
    "s26": _lost_place,
    "s27": _power,
    "s29": _weak,
    "s33": _misplaced,
    "s34": _vpn_line,
    "s38": _meets,
}
