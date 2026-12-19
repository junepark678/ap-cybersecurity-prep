"""Recipe hooks. Importing this package registers every hook; see docs/drafting/verify-hooks.md.

To add a hook: write a function `def name(item: ParsedItem) -> list[bool]` in the module of the
helper it uses (or a new module imported below), decorate it with `@hook("<helper>.<recipe>")`,
and give it a unit test.
"""

from apcy.verify.hooks import (  # noqa: F401
    access,
    addresses,
    alerts,
    capacity,
    figures,
    files,
    firewall,
    hashes,
    host_policy,
    keys,
    logs,
    network,
    outages,
    permissions,
    policy,
    radio,
    risk,
    scans,
    set1,
    set2,
    set3,
    set4,
    set5,
    sizes,
)
