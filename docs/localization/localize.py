#!/usr/bin/env python3
"""Inventory, render, and verify English player-facing Endless Sky data."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
import re
import subprocess
from pathlib import Path

TOKEN = re.compile(r'"([^"]*)"|`([^`]*)`|([^\s"`]+)')
PLACEHOLDER = re.compile(r"<[^<>\r\n]+>|\$\{[^{}\r\n]+\}|&\[[^\]\r\n]+\]")
CONVERSATION_CONTROL = {
    "accept", "decline", "defer", "depart", "launch", "flee", "die", "explode", "apply",
    "label", "goto", "choice", "branch", "action", "scene", "to", "name",
}
DISPLAY_MODELS = {"ship", "outfit", "government", "planet", "system", "wormhole"}
# These fields store prose only in their listed engine contexts.
PLAIN_TEXT = {"description", "dialog", "text", "spaceport", "blocked", "clearance", "about"}
KINDS = {"ship", "outfit", "government", "planet", "system", "wormhole", "mission", "start",
         "person", "fleet", "phrase", "news", "substitutions", "event"}
MEMORY_COLUMNS = ("English", "Spanish", "status")
INVENTORY_COLUMNS = ("path", "line", "context", "field", "status", "source", "target")


@dataclass(frozen=True)
class Slot:
    offset: int
    end: int
    line: int
    context: str
    field: str
    source: str
    alias: bool = False
    indent: str = "\t"


def token_value(match):
    return next(part for part in match.groups() if part is not None)


def tokenize(line):
    result = []
    for match in TOKEN.finditer(line):
        if match.group(3) is not None and match.group(3).startswith("#"):
            break
        result.append(match)
    return result


def key_at(tokens):
    if len(tokens) > 1 and tokens[0] == "add":
        return tokens[1]
    return tokens[0]


def string_fields(tokens, parents):
    key = key_at(tokens)
    properties = [key_at(entry[1]) for entry in parents]
    if not parents:
        return []
    root = properties[0]
    parent = properties[-1]
    if tokens[0] == "add" and key in PLAIN_TEXT:
        return [2] if len(tokens) > 2 else []
    if key in PLAIN_TEXT and len(tokens) > 1 and tokens[1] not in {"scene", "auto"}:
        return [1]
    if key in {"display name", "plural", "noun"} and len(tokens) > 1:
        return [1]
    if key == "name" and len(tokens) > 1 and parent in (KINDS - {"phrase", "substitutions"}) | {"port", "npc"}:
        return [1]
    if key == "word" and len(tokens) > 1 and (root in {"phrase", "news"} or "phrase" in properties):
        return list(range(1, len(tokens)))
    if parent == "word" and (root in {"phrase", "news"} or "phrase" in properties):
        return [0]
    if key == "log" and len(tokens) > 1 and tokens[1] != "scene":
        # A special entry's heading and body are visible. Keep categories stable.
        return [1] if len(tokens) == 2 else [2] + ([3] if len(tokens) > 3 and tokens[3] != "scene" else [])
    if key == "remove" and len(tokens) > 3 and tokens[1] == "log":
        return [3]
    if parent == "log" and len(tokens) == 1:
        return [0]
    if key == "cargo" and parent == "mission" and len(tokens) > 1:
        # Commodity names and engine selectors are filtered in slots().
        return [1]
    if key.startswith("<") and root == "substitutions" and len(tokens) >= 2:
        return [1]
    if key == "ship" and parent == "npc" and len(tokens) == 3:
        return [2]
    if parent in {"conversation", "choice"} and len(tokens) == 1 and key not in CONVERSATION_CONTROL:
        return [0]
    if parent in {"description", "dialog", "message", "spaceport", "blocked"} and len(tokens) == 1:
        if key not in CONVERSATION_CONTROL | {"word", "phrase", "text"}:
            return [0]
    return []


def slots(data, path, aliases, commodities):
    parsed = []
    stack = []
    offset = 0
    for number, line in enumerate(data.splitlines(keepends=True), 1):
        matches = tokenize(line)
        if matches:
            indent = line[:len(line) - len(line.lstrip())]
            depth = len(indent.expandtabs(8))
            while stack and stack[-1][0] >= depth:
                stack.pop()
            tokens = tuple(map(token_value, matches))
            node = (depth, tokens, number, offset, indent, line)
            root = stack[0][1] if stack else tokens
            label = " ".join(root[:2]) if stack else tokens[0]
            keys = string_fields(tokens, stack)
            if path == "plugin.txt" and not stack and tokens[0] in {"name", "about"}:
                keys = [1]
            if keys and tokens[0] == "cargo" and tokens[keys[0]] in commodities | {"random", ""}:
                keys = []
            for index in keys:
                token = matches[index]
                parsed.append(Slot(offset + token.start(), offset + token.end(), number, label,
                                   ("text" if index == 0 else key_at(tokens)), tokens[index]))
            stack.append(node)
        offset += len(line)

    # Native display overrides are distinct from internal lookup names.
    if aliases and path != "plugin.txt":
        lines = list(enumerate(data.splitlines(keepends=True), 1))
        offset = 0
        for num, line in lines:
            if not line[:1].isspace():
                tokens = tuple(map(token_value, tokenize(line)))
                source = (tokens[0], tokens[-1]) if len(tokens) >= 2 else None
                if source in aliases:
                    children = []
                    for _, child in lines[num:]:
                        if child.strip() and not child[:1].isspace() and not child.lstrip().startswith("#"):
                            break
                        if child.strip() and child[:1].isspace():
                            children.append(child)
                    if children:
                        indent = children[0][:len(children[0]) - len(children[0].lstrip())]
                        if not any(c.startswith(indent) and not c[len(indent)].isspace()
                                   and tuple(map(token_value, tokenize(c)))[:1] == ("display name",)
                                   for c in children if len(c) > len(indent)):
                            end = offset + len(line)
                            parsed.append(Slot(end, end, num, " ".join(source), "display alias",
                                               aliases[source], True, indent))
            offset += len(line)
    return sorted(parsed, key=lambda slot: (slot.offset, slot.end))


def quote(value, original):
    opening = original[:1]
    if opening in {'"', '`'} and opening not in value:
        return f"{opening}{value}{opening}"
    if '"' not in value:
        return f'"{value}"'
    if "`" not in value:
        return f'`{value}`'
    raise ValueError("Translation contains both token delimiters")


def changes(source, path, text_slots, translations):
    edits = []
    for slot in text_slots:
        if slot.alias:
            eol = "\r\n" if source[:slot.offset].endswith("\r\n") else "\n"
            rendered = f'{slot.indent}"display name" {quote(slot.source, "")}{eol}'
            edits.append((slot.offset, slot.end, rendered))
            continue
        target, state = translations.get(slot.source, (slot.source, "pending"))
        if target == slot.source:
            continue
        if sorted(PLACEHOLDER.findall(target)) != sorted(PLACEHOLDER.findall(slot.source)):
            raise ValueError(f"{path}:{slot.line}: changed substitution markers")
        if "\r" in target or "\n" in target:
            raise ValueError(f"{path}:{slot.line}: multiline translation")
        edits.append((slot.offset, slot.end, quote(target, source[slot.offset:slot.end])))
    for start, end, replacement in reversed(edits):
        source = source[:start] + replacement + source[end:]
    return source


def csv_read(path, fields):
    with path.open(encoding="utf-8", newline="") as stream:
        return [tuple(row[name] for name in fields) for row in csv.DictReader(stream)]


def csv_write(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def verify_log_headings(source, path, memory, known_headings):
    for line_number, line in enumerate(source.splitlines(), 1):
        tokens = tuple(map(token_value, tokenize(line)))
        if len(tokens) < 3 or tokens[0] != "log" or tokens[1] == "scene":
            continue
        category, heading = tokens[1:3]
        translation = memory.get(heading, (heading, "retained"))[0]
        key = (category, translation)
        previous = known_headings.setdefault(key, heading)
        if previous != heading:
            raise ValueError(f"{path}:{line_number}: competing logbook headings for {key}")


def verify_assets(repo, base, expected):
    changes = git(repo, "diff", "--name-status", "-z", "--no-renames", base, "--").decode().split("\0")
    for state, path in zip(changes[::2], changes[1::2]):
        if path in expected or path == "README.md" or path.startswith("docs/localization/"):
            continue
        raise ValueError(f"Unexpected change outside approved localization paths: {state} {path}")


def run(repo, source, docs, mode, base=None):
    files = sorted(source.glob("data/**/*.txt")) + [source / "plugin.txt"]
    aliases = {(kind, identity): english for kind, identity, english in csv_read(
        docs / "DISPLAY_ALIASES.csv", ("kind", "identifier", "English")
    )} if (docs / "DISPLAY_ALIASES.csv").exists() else {}
    commodities = set()
    for datadir in (source / "data",):
        for path in datadir.glob("**/*commodit*.txt"):
            for line in path.read_text().splitlines():
                tokens = tuple(map(token_value, tokenize(line)))
                if len(tokens) > 1 and tokens[0] in {"commodity", "trade"}:
                    commodities.add(tokens[1])
    # Base game's native named commodities can also be used as mission selectors.
    commodities.update({"Food", "Clothing", "Metal", "Plastic", "Equipment", "Medical",
                        "Industrial", "Electronics", "Heavy Metals", "Luxury Goods", "Tylium"})
    memory = {sp: (en, state) for en, sp, state in csv_read(docs / "TRANSLATION_MEMORY.csv", MEMORY_COLUMNS)} \
        if (docs / "TRANSLATION_MEMORY.csv").exists() else {}
    rows = []
    expected = set()
    counts = Counter()
    known_headings = {}
    for file in files:
        path = file.relative_to(source).as_posix()
        original = file.read_bytes().decode("utf-8")
        text_slots = slots(original, path, aliases, commodities)
        for slot in text_slots:
            target, state = (slot.source, "native display alias") if slot.alias else memory.get(
                slot.source, (slot.source, "pending" if slot.source.strip() else "empty"))
            counts[state] += 1
            rows.append((path, slot.line, slot.context, slot.field, state, slot.source, target))
        if mode == "inventory":
            continue
        verify_log_headings(original, path, memory, known_headings)
        wanted = changes(original, path, text_slots, memory)
        expected.add(path)
        if mode == "apply":
            (repo / path).write_bytes(wanted.encode("utf-8"))
        elif wanted.encode("utf-8") != (repo / path).read_bytes():
            raise ValueError(f"{path}: differs from the approved text-only projection")
    if mode == "verify":
        if base:
            verify_assets(repo, base, expected)
        with (docs / "TRANSLATION_INVENTORY.csv").open(encoding="utf-8", newline="") as stream:
            if list(csv.reader(stream)) != [list(INVENTORY_COLUMNS), *[[str(value) for value in row] for row in rows]]:
                raise ValueError("Inventory does not match the pinned source and translation memory")
    else:
        csv_write(docs / "TRANSLATION_INVENTORY.csv", INVENTORY_COLUMNS, rows)
    print(dict(counts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("inventory", "apply", "verify"))
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--docs", type=Path)
    parser.add_argument("--base")
    args = parser.parse_args()
    run(args.repo, args.source, args.docs or args.repo / "docs/localization", args.mode, args.base)


if __name__ == "__main__":
    main()
