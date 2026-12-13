#!/usr/bin/env python3
"""Verify the recorded editorial changes against clean English and Spanish snapshots."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from io import StringIO
from pathlib import Path
import sys

import localize

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "campaign_evolution"))
from auditar import parse


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def editorial_tokens(source, before, after, inventory, corrections):
    # The inventory reports Spanish line numbers. Native aliases insert an extra
    # English line immediately after the Spanish definition they override.
    inserted = sorted(int(row["line"]) for row in inventory if row["field"] == "display alias")
    source_lines = source.splitlines(keepends=True)
    before_lines = before.splitlines(keepends=True)
    after_lines = after.splitlines(keepends=True)
    assert len(before_lines) == len(after_lines) == len(source_lines) + len(inserted)

    allowed = {}
    for correction in corrections:
        line = int(correction["linea_original"])
        english_line = line + bisect_left(inserted, line)
        source_tokens = localize.tokenize(source_lines[line - 1])
        previous = localize.tokenize(before_lines[english_line - 1])
        current = localize.tokenize(after_lines[english_line - 1])
        assert len(source_tokens) == len(previous) == len(current), correction
        candidates = [
            index for index, token in enumerate(source_tokens)
            if localize.token_value(token) == correction["espanol"]
            and localize.token_value(previous[index]) == correction["ingles_anterior"]
            and localize.token_value(current[index]) == correction["ingles_nuevo"]
        ]
        assert len(candidates) == 1, correction
        index, = candidates
        old_token, new_token = previous[index], current[index]
        assert (previous[0].group() == current[0].group()) or index == 0, correction
        if correction["campo"] == "log":
            assert index == 1 and len(previous) == 2 and previous[0].group(1) == "log", correction
        assert old_token.group()[0] == new_token.group()[0], correction
        assert old_token.group()[-1] == new_token.group()[-1], correction
        assert before_lines[english_line - 1][:old_token.start()] == after_lines[english_line - 1][:new_token.start()], correction
        assert before_lines[english_line - 1][old_token.end():] == after_lines[english_line - 1][new_token.end():], correction
        markers = [localize.PLACEHOLDER.findall(correction[key]) for key in ("espanol", "ingles_anterior", "ingles_nuevo")]
        assert markers[0] == markers[1] == markers[2], correction
        if correction["archivo"] == "data/cyrannus_dispatch.txt":
            assert correction["espanol"].count(" | ") == correction["ingles_nuevo"].count(" | "), correction
        assert english_line not in allowed, correction
        allowed[english_line] = index

    assert {line for line, (a, b) in enumerate(zip(before_lines, after_lines), 1) if a != b} == allowed.keys()
    return allowed


def structure(root, allowed):
    def node_signature(node, owners):
        tokens = list(node.tokens)
        if node.line in owners:
            tokens[owners.pop(node.line)] = None
        return tuple(tokens), tuple(node_signature(child, owners) for child in node.children)

    remaining = {path: by_line.copy() for path, by_line in allowed.items()}
    roots = list(parse(root, []))
    result = [(node.path, node_signature(node, remaining.get(node.path, {}))) for node in roots]
    assert not any(remaining.values()), remaining
    return result


def coverage_csv(old, current, corrections):
    stream = StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    states = sorted({row["status"] for row in old + current})
    writer.writerow([
        "file", "entries", "distinct_sources", "contexts", "fields",
        "P0_corrections", "P1_corrections", "P2_corrections",
        *(f"{state}_{phase}" for state in states for phase in ("before", "after")),
    ])
    groups = []
    for inventory in (old, current):
        files = defaultdict(list)
        for row in inventory:
            files[row["path"]].append(row)
        groups.append(files)
    priorities = Counter((row["archivo"], row["prioridad"]) for row in corrections)
    for path, previous in sorted(groups[0].items()):
        after = groups[1][path]
        states_before = Counter(row["status"] for row in previous)
        states_after = Counter(row["status"] for row in after)
        writer.writerow([
            path, len(previous), len({row["source"] for row in previous}),
            len({row["context"] for row in previous}), len({row["field"] for row in previous}),
            *(priorities[path, priority] for priority in ("P0", "P1", "P2")),
            *(count for state in states for count in (states_before[state], states_after[state])),
        ])
    return stream.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--write-coverage", action="store_true")
    args = parser.parse_args()
    docs = args.repo / "docs/localization"
    old = read_csv(args.before / "docs/localization/TRANSLATION_INVENTORY.csv")
    new = read_csv(docs / "TRANSLATION_INVENTORY.csv")
    corrections = read_csv(docs / "CORRECCIONES_2026-12-13.csv")
    expected = Counter(
        (row["archivo"], row["linea_original"], row["contexto"], row["campo"],
         row["espanol"], row["ingles_anterior"], row["ingles_nuevo"])
        for row in corrections
    )
    seen = Counter()
    by_file = defaultdict(list)
    for previous, current in zip(old, new, strict=True):
        identity = ("path", "line", "context", "field", "source")
        assert all(previous[field] == current[field] for field in identity)
        by_file[previous["path"]].append(previous)
        if previous == current:
            continue
        assert previous["target"] != current["target"] and current["status"] == "reviewed"
        seen[(*(previous[key] for key in identity), previous["target"], current["target"])] += 1
    assert seen == expected, (seen - expected, expected - seen)

    corrected = defaultdict(list)
    for row in corrections:
        corrected[row["archivo"]].append(row)
    permitted = {}
    for path, inventory in by_file.items():
        source, before, after = [
            (root / path).read_bytes().decode("utf-8") for root in (args.source, args.before, args.repo)
        ]
        if corrected[path]:
            permitted[path] = editorial_tokens(source, before, after, inventory, corrected[path])
        else:
            assert before == after, path
    assert structure(args.before, permitted) == structure(args.repo, permitted)
    coverage = docs / "AUDIT_COVERAGE_2026-12-13.csv"
    rendered = coverage_csv(old, new, corrections)
    if args.write_coverage:
        coverage.write_bytes(rendered)
    else:
        assert coverage.read_bytes() == rendered, coverage
    print(f"{len(corrections)} corrections in {len(permitted)} files; all other parsed tokens and raw bytes match.")


if __name__ == "__main__":
    main()
