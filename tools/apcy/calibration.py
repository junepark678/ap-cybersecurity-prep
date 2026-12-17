"""Normalized concepts and synonyms shared by blueprint and topic drill checks."""

import re


def normalize(value: str) -> str:
    return re.sub("[^a-z0-9]+", "-", value.lower()).strip("-")


AVOID_ALIASES: dict[str, list[str]] = {
    "Q01": ["exposure"],
    "Q02": ["file-mode", "octal", "symbolic", "chmod"],
    "Q03": ["rule-based"],
    "Q04": [
        "acl-precedence",
        "precedence",
        "rule-order",
        "first-match",
        "acl-priority",
        "firewall-priority",
        "host-priority",
        "rule-priority",
    ],
    "Q05": ["collision"],
    "Q06": ["biometric"],
    "Q08": ["urgency", "urgent", "deadline-pressure"],
    "Q09": ["consensus"],
    "Q10": ["impersonation", "impersonating", "impersonate"],
    "Q11": ["traversal", "dot-dot", "path-escape"],
    "Q12": ["login-record"],
    "Q13": ["signature"],
    "Q14": ["arp"],
    "Q16": ["risk-tier", "physical-risk"],
    "Q17": ["low-skill", "unskilled", "script-kiddie"],
    "Q18": ["sql-injection", "sqli"],
    "Q19": ["input-validation"],
    "Q20": ["sql-injection", "sqli"],
    "Q21": ["location"],
    "Q22": ["nids"],
}


def concept_matches(avoided: dict, concept: str) -> bool:
    """Match whole phrases even when a different LO or a qualifier hides a repeat."""
    words = f"-{normalize(concept)}-"
    names = [normalize(avoided["concept"]), *AVOID_ALIASES.get(avoided["id"], [])]
    return any(f"-{name}-" in words for name in names)
