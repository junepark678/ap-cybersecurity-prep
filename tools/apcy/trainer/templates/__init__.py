"""Question templates. A stub until the template engine (TE0.4, #525) replaces this file.

The contract the other Trainer tools rely on:

`variants(skill)` returns every variant of every template of one skill, in id order, each a mapping
in the item shape of `schemas/trainer-item.schema.json` (without the top-level `skill`): `id` is
`<skill>-t<k><e|m|h>-<001..064>` and `rev` is the template's `VERSION`. The same template version
gives the same mappings on every run. A skill without templates gives an empty list.
"""

from __future__ import annotations

from typing import Any


def variants(skill: str) -> list[dict[str, Any]]:
    return []
