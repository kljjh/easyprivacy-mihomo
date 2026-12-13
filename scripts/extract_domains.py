#!/usr/bin/env python3
"""Extract EasyPrivacy filters that Mihomo can represent as domain suffixes."""

import argparse
from pathlib import Path
import re


LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
DOMAIN = rf"(?:{LABEL}\.)+{LABEL}"
BLOCK = re.compile(rf"\|\|({DOMAIN})\^", re.ASCII | re.IGNORECASE)
ALLOW = re.compile(rf"@@\|\|({DOMAIN})(?=[^a-z0-9.\-]|$)", re.ASCII | re.IGNORECASE)


def read_domains(source: Path) -> list[str]:
    lines = source.read_text(encoding="utf-8-sig").splitlines()
    if not any(line.casefold() == "! title: easyprivacy" for line in lines[:30]):
        raise ValueError("The input does not identify itself as EasyPrivacy")

    blocked = set()
    exceptions = set()
    conditional_level = 0

    for line in lines:
        line = line.strip()
        if line.startswith("!#if "):
            conditional_level += 1
        elif line == "!#endif":
            conditional_level -= 1
            if conditional_level < 0:
                raise ValueError("Unexpected EasyPrivacy !#endif")
        elif match := ALLOW.match(line):
            exceptions.add(match[1].lower())
        elif conditional_level == 0 and (match := BLOCK.fullmatch(line)):
            blocked.add(match[1].lower())

    if conditional_level:
        raise ValueError("Unclosed EasyPrivacy !#if block")

    # A suffix block would also block any exceptions underneath it.
    for domain in exceptions:
        labels = domain.split(".")
        for start in range(len(labels) - 1):
            blocked.discard(".".join(labels[start:]))

    if not blocked:
        raise ValueError("No domain filters were extracted from EasyPrivacy")
    return sorted(blocked)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    domains = read_domains(args.input)
    args.output.write_text(
        "# Source: The EasyList authors (https://easylist.to/)\n"
        "# Derived from https://easylist.to/easylist/easyprivacy.txt\n"
        "# License: CC BY-SA 3.0 (https://creativecommons.org/licenses/by-sa/3.0/)\n"
        + "".join(f"+.{domain}\n" for domain in domains),
        encoding="utf-8",
        newline="\n",
    )
    print(f"Extracted {len(domains):,} domain suffixes")


if __name__ == "__main__":
    main()
