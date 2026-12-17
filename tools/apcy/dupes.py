"""Detect near-duplicates and likely answer leaks in canonical bank records."""

import argparse
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from difflib import unified_diff
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter
from zlib import crc32

from apcy.dupe_text import Normalizer, block_text
from apcy.package import resolve_stimulus
from apcy.schemas import schema_errors
from apcy.validate import part_label
from apcy.yamlio import LoadError, load_yaml

REPORT_AT = 0.5
FAIL_AT = 0.7
FINGERPRINT_FIELDS = ("task_shape", "concept", "evidence_kind", "direction")
PHRASE_LENGTH = 6
TokenSequence = tuple[str, ...]
Pair = tuple[int, int]


def windows(words, size):
    return zip(*(words[offset:] for offset in range(size)), strict=False)


@dataclass(frozen=True)
class Question:
    id: str
    exam: str
    bank: str
    los: tuple[str, ...]
    fingerprint: tuple[str, ...]
    visible: tuple[tuple[str, TokenSequence], ...]
    options: frozenset[TokenSequence] = frozenset()
    key: TokenSequence = ()
    explanation: TokenSequence = ()

    @property
    def text(self):
        # Canonical option ordering is established before building the visible fields.
        return tuple(word for _, words in self.visible for word in words)


def _fingerprint(record):
    return tuple(record["fingerprint"][field] for field in FINGERPRINT_FIELDS)


def _item(record, stimuli, normalize):
    stimulus = resolve_stimulus(record, stimuli) or {}
    options = {
        letter: normalize(block_text(blocks)) for letter, blocks in record["options"].items()
    }
    visible = [
        ("stem", normalize(block_text(record["stem"]))),
        (
            "stimulus",
            normalize(stimulus.get("title", "") + "\n" + block_text(stimulus.get("blocks", []))),
        ),
        *(
            (f"option {letter}", words)
            for letter, words in sorted(options.items(), key=lambda option: option[1])
        ),
    ]
    return Question(
        record["id"],
        record["exam"],
        record["bank"],
        (record["lo"],),
        _fingerprint(record),
        tuple(visible),
        frozenset(options.values()),
        options[record["key"]],
        normalize(block_text(record["explanation"])),
    )


def _frq(record, normalize):
    sources = tuple(
        (f"source {source['id']}", normalize(source["title"] + "\n" + block_text(source["blocks"])))
        for source in record["sources"]
    )
    for part in record["parts"]:
        label = part_label(part)
        yield Question(
            f"{record['exam']}-frq-{label}",
            record["exam"],
            "exam",
            tuple(part["lo"]),
            _fingerprint(part),
            (("prompt", normalize(block_text(part["prompt"]))), *sources),
        )


def _read_record(path, schema):
    record = load_yaml(path)
    errors = schema_errors(schema, record)
    if errors:
        raise ValueError("\n".join(f"{path}: {field}: {message}" for field, message in errors))
    return record


def load_bank(roots, normalize, *, default_scope=False):
    questions = {}
    files = set()
    for root in roots:
        if not root.is_dir():
            raise ValueError(f"{root}: expected a bank directory")
        for path in root.rglob("*.yaml"):
            relative = path.relative_to(root)
            if default_scope and relative.parts[0] == "fixtures":
                continue
            is_drill_root = root.name == "drills" and path.parent.name != "stimuli"
            if path.name == "frq.yaml" or path.parent.name == "items" or is_drill_root:
                files.add(path.resolve())
    stimulus_cache = {}
    for path in sorted(files):
        if path.name == "frq.yaml":
            records = _frq(_read_record(path, "frq"), normalize)
        else:
            record = _read_record(path, "item")
            stimuli = {}
            if record["stimulus"] and "ref" in record["stimulus"]:
                ref = record["stimulus"]["ref"]
                directory = path.parent.parent if path.parent.name == "items" else path.parent
                target = directory / "stimuli" / f"{ref}.yaml"
                if target not in stimulus_cache:
                    stimulus_cache[target] = _read_record(target, "stimulus")
                stimuli[ref] = stimulus_cache[target]
                if (stimuli[ref]["id"], stimuli[ref]["exam"]) != (ref, record["exam"]):
                    raise ValueError(f"{target}: stimulus id or exam disagrees with {path}")
            records = (_item(record, stimuli, normalize),)
        for question in records:
            if question.id in questions:
                raise ValueError(f"{path}: duplicate bank id {question.id}")
            questions[question.id] = question
    return [questions[id_] for id_ in sorted(questions)]


def _minhash_pairs(sets):
    """Band deterministic MinHash signatures to find likely matches."""
    prime = 4_294_967_311
    random = Random(8)
    permutations = [(random.randrange(1, prime), random.randrange(prime)) for _ in range(24)]
    hashes = {gram: crc32(" ".join(gram).encode()) for grams in sets for gram in grams}
    buckets = defaultdict(list)
    for index, grams in enumerate(sets):
        if not grams:
            continue
        values = [hashes[gram] for gram in grams]
        signature = tuple(min((a * value + b) % prime for value in values) for a, b in permutations)
        for start in range(0, len(signature), 3):
            buckets[start, signature[start : start + 3]].append(index)
    return {pair for indices in buckets.values() for pair in combinations(indices, 2)}


def _prefix_pairs(sets):
    """Guarantee recall at 0.5 by indexing prefixes in a common rare-first ordering."""
    frequency = Counter(gram for grams in sets for gram in grams)
    postings = defaultdict(list)
    for index, grams in enumerate(sets):
        # At least ceil(len(grams) / 2) grams must be shared. If the first common
        # gram were outside either prefix, that set could not share enough grams.
        prefix = sorted(grams, key=lambda gram: (frequency[gram], gram))[: len(grams) // 2 + 1]
        for gram in prefix:
            for previous in postings[gram]:
                yield previous, index
            postings[gram].append(index)


@dataclass
class Match:
    score: float
    reasons: list[str]

    @property
    def fails(self):
        return self.score >= FAIL_AT or bool(self.reasons)


def find_duplicates(questions, *, cross_bank=False):
    sets = [set(windows(question.text, 5)) for question in questions]
    option_groups = defaultdict(list)
    fingerprint_groups = defaultdict(list)
    for index, question in enumerate(questions):
        if question.options:
            option_groups[question.options].append(index)
        for lo in question.los:
            for fields in combinations(range(4), 3):
                values = tuple(question.fingerprint[field] for field in fields)
                fingerprint_groups[lo, fields, values].append(index)

    candidates = _minhash_pairs(sets)
    candidates.update(_prefix_pairs(sets))
    reasons = defaultdict(list)
    for indices in option_groups.values():
        for pair in combinations(indices, 2):
            reasons[pair].append("same normalized option set")
    for (lo, fields, _), indices in fingerprint_groups.items():
        for pair in combinations(indices, 2):
            names = ", ".join(FINGERPRINT_FIELDS[field] for field in fields)
            reasons[pair].append(f"fingerprint collision for {lo} ({names})")

    results = {}
    for left, right in sorted(candidates | reasons.keys()):
        if cross_bank and questions[left].bank == questions[right].bank:
            continue
        first, second = sets[left], sets[right]
        shared = len(first & second)
        total = len(first) + len(second) - shared
        score = shared / total if total else 0.0
        checks = reasons.get((left, right), [])
        if score >= REPORT_AT or checks:
            results[left, right] = Match(score, checks)
    return results


def find_leaks(questions):
    exams = defaultdict(list)
    for question in questions:
        if question.bank == "exam":
            exams[question.exam].append(question)
    for group in exams.values():
        phrases = defaultdict(list)
        for source in group:
            if source.key:
                phrases[source.key].append((source.id, "key"))
            for phrase in sorted(set(windows(source.explanation, PHRASE_LENGTH))):
                if len({word for word in phrase if word.isalpha() and len(word) >= 4}) >= 4:
                    phrases[phrase].append((source.id, "explanation"))
        eligible = {}
        for phrase, origins in phrases.items():
            owners = {id_ for id_, kind in origins if kind == "explanation"}
            eligible[phrase] = [
                (id_, kind) for id_, kind in origins if kind == "key" or len(owners) == 1
            ]
        lengths = sorted({len(phrase) for phrase, origins in eligible.items() if origins})
        for target in group:
            for location, words in target.visible:
                for length in lengths:
                    for phrase in sorted(set(windows(words, length))):
                        for source, kind in eligible.get(phrase, []):
                            if source != target.id:
                                yield source, target.id, location, kind, phrase


def _registry(path, field):
    if not path.exists():
        return []
    data = load_yaml(path)
    if not isinstance(data, dict) or not isinstance(data.get(field), list):
        raise ValueError(f"{path}: expected a {field} list")
    return data[field]


def load_waivers(path):
    waivers = {}
    for entry in _registry(path, "waivers"):
        if not isinstance(entry, dict) or entry.keys() != {"pair", "reason"}:
            raise ValueError(f"{path}: each waiver must have pair and reason")
        pair, reason = entry["pair"], entry["reason"]
        if (
            not isinstance(pair, list)
            or len(pair) != 2
            or any(not isinstance(id_, str) or not id_.strip() for id_ in pair)
            or pair[0] == pair[1]
        ):
            raise ValueError(f"{path}: waiver pair must contain two distinct ids")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"{path}: waiver reason must be non-empty")
        key = tuple(sorted(pair))
        if key in waivers:
            raise ValueError(f"{path}: duplicated waiver for {' and '.join(key)}")
        waivers[key] = reason.strip()
    return waivers


def _normalized_diff(left, right):
    def lines(question):
        # Omit option letters from the diff so permutations stay visually identical.
        return [" ".join(words) for _, words in question.visible if words]

    return list(unified_diff(lines(left), lines(right), left.id, right.id, lineterm=""))


def write_reports(output, questions, matches, waivers):
    output.mkdir(parents=True, exist_ok=True)
    dupes = ["# Near-duplicate report", "", f"Checked {len(questions)} records.", ""]
    failures = 0
    for (i, j), match in matches.items():
        left, right = questions[i], questions[j]
        waiver = waivers.get((left.id, right.id))
        status = "reported"
        if match.fails:
            status = "waived" if waiver else "FAIL"
            failures += not waiver
        dupes.extend(
            [
                f"## {left.id} / {right.id}",
                "",
                f"Jaccard {match.score:.4f} · {status}",
                "",
            ]
        )
        dupes.extend(f"- {reason}" for reason in match.reasons)
        if waiver and match.fails:
            dupes.append(f"- Waiver reason: {' '.join(waiver.split())}")
        diff = _normalized_diff(left, right)
        dupes.extend(
            ["", *(f"    {line}" for line in diff), ""]
            if diff
            else ["", "Normalized text is identical.", ""]
        )
    if not matches:
        dupes.extend(["No duplicate candidates.", ""])
    (output / "dupes.md").write_text("\n".join(dupes), encoding="utf-8")

    leaks = ["# Answer leak candidates", "", "These candidates are advisory.", ""]
    for source, target, location, kind, phrase in find_leaks(questions):
        leaks.append(f"- {source} → {target} ({location}, {kind}): `{' '.join(phrase)}`")
    if len(leaks) == 4:
        leaks.append("No leak candidates.")
    (output / "leaks.md").write_text("\n".join(leaks) + "\n", encoding="utf-8")
    return failures


def configure(parser):
    parser.add_argument("roots", nargs="*", type=Path, help="bank directories")
    parser.add_argument("--cross-bank", action="store_true", help="compare drill vs exam only")
    parser.add_argument("--output", type=Path, default=Path("build"), help="report directory")
    parser.add_argument("--waivers", type=Path, default=Path("registry/dupe-waivers.yaml"))
    parser.add_argument("--scenarios", type=Path, default=Path("registry/scenario-names.yaml"))


def main(args: argparse.Namespace):
    start = perf_counter()
    try:
        waivers = load_waivers(args.waivers)
        names = _registry(args.scenarios, "names")
        if any(not isinstance(name, str) or not name.strip() for name in names):
            raise ValueError(f"{args.scenarios}: names must be non-empty strings")
        roots = args.roots or [Path("exams"), Path("study/drills")]
        questions = load_bank(roots, Normalizer(names), default_scope=not args.roots)
        matches = find_duplicates(questions, cross_bank=args.cross_bank)
        failures = write_reports(args.output, questions, matches, waivers)
    except (LoadError, OSError, ValueError) as error:
        print(f"apcy dupes: {error}", file=sys.stderr)
        return 2
    print(
        f"apcy dupes: {len(questions)} records, {len(matches)} candidates, "
        f"{failures} failing pair(s) in {perf_counter() - start:.3f}s"
    )
    print(f"  {args.output / 'dupes.md'}\n  {args.output / 'leaks.md'}")
    return int(bool(failures))
