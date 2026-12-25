"""Checks for the hand-written questions of topic 3.2.

Each reads the rule and the facts asked about from the page and returns the answer: an option's id,
or the value of a number question.
"""

from __future__ import annotations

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
    """Ports with nothing plugged in that are still up and not booked for today."""
    text = _text(printed)
    today = re.search(r"Today is (\w+)", text).group(1)
    booked = {
        port
        for port, day in re.findall(r"[Pp]ort (\d+) (?:is booked )?for (\w+)", text)
        if day in ("today", today)
    }
    return str(
        sum(
            plugged == "nothing" and state == "up" and port not in booked
            for port, plugged, state in _rows(printed)
        )
    )


def _left_open(printed):
    """The session still open after more idle minutes than the rule allows."""
    limit = int(re.search(r"idle for (\d+) minutes", _text(printed)).group(1))
    fits = []
    for number, line in enumerate(_log(printed), 1):
        used, ended = re.fullmatch(r"last use (\d\d:\d\d), [a-z ]+ (\d\d:\d\d)", line).groups()
        minutes = [int(at[:2]) * 60 + int(at[3:]) for at in (used, ended)]
        if (minutes[1] - minutes[0]) % (24 * 60) > limit:
            fits.append(number)
    (found,) = fits
    return _option(printed, f"Session {found}")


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
    """The device that has no WPA3, by the option that names it."""
    supports = dict(item.split(": ", 1) for item in _list(printed))
    (found,) = [device for device, has in supports.items() if "WPA3" not in has.split(", ")]
    (option,) = [
        key
        for key, content in printed.options.items()
        if content[0]["text"].startswith(f"The {found},")
    ]
    return option


def _lost_place(printed):
    lost = [
        place for place, before, after in _rows(printed) if before != "none" and after == "none"
    ]
    (indoor,) = [place for place in lost if place != "sidewalk"]
    return _option(printed, f"The {indoor} lost its signal")


def _power(printed):
    """The lowest setting that serves each work place and leaves the sidewalk nothing."""
    places = re.search(r"only if the (.+?) and the (.+?) each", _text(printed)).groups()
    passing = []
    for line in _list(printed):
        power, readings = line.split(": ", 1)
        heard = dict(reading.split() for reading in readings.split(", "))
        if heard["sidewalk"] == "none" and all(
            heard[place.split()[-1]] != "none" for place in places
        ):
            passing.append(power)
    return _option(printed, min(passing, key=lambda power: int(power.rstrip("%"))))


def _weak(printed):
    """Networks on the air with old encryption or with WPS on."""
    off = re.search(r"access point for the (\w+) network has been unplugged", _text(printed))
    return str(
        sum(
            (kind in ("WEP", "WPA") or wps == "on") and name != off.group(1)
            for name, kind, wps in _rows(printed)
        )
    )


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
    power = int(re.search(r"at most (\d+)%", text).group(1))
    fits = []
    for point, offered, level in _rows(printed):
        kind, size = re.fullmatch(r"(\w+), (\d+)-bit", offered).groups()
        if kind == protocol and int(size) >= bits and int(level.rstrip("%")) <= power:
            fits.append(point)
    (found,) = fits
    return _option(printed, f"Access point {found}")


CHECKS = {
    "s14": _open_ports,
    "s15": _left_open,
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
