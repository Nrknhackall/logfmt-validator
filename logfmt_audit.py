"""Validate logfmt key=value records without storing their values."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_.-]*$")


def audit_line(line: str, line_no: int) -> list[str]:
    findings: list[str] = []
    seen: set[str] = set()
    i = 0
    size = len(line)
    while i < size:
        while i < size and line[i].isspace():
            i += 1
        if i >= size:
            break
        start = i
        while i < size and line[i] not in "= \t\r\n":
            i += 1
        key = line[start:i]
        if i >= size or line[i] != "=":
            findings.append(f"line {line_no}: expected key=value near column {start + 1}")
            while i < size and not line[i].isspace():
                i += 1
            continue
        i += 1
        if not KEY.fullmatch(key):
            findings.append(f"line {line_no}: invalid key '{key}'")
        elif key in seen:
            findings.append(f"line {line_no}: duplicate key '{key}'")
        seen.add(key)
        if i < size and line[i] == '"':
            i += 1
            escaped = False
            closed = False
            while i < size:
                char = line[i]
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    closed = True
                    i += 1
                    break
                i += 1
            if not closed:
                findings.append(f"line {line_no}: unterminated quoted value for '{key}'")
            elif i < size and not line[i].isspace():
                findings.append(f"line {line_no}: quoted value for '{key}' must be followed by whitespace")
                while i < size and not line[i].isspace():
                    i += 1
        else:
            while i < size and not line[i].isspace():
                if line[i] == '"':
                    findings.append(f"line {line_no}: quote must begin a value for '{key}'")
                    break
                i += 1
            while i < size and not line[i].isspace():
                i += 1
    return findings


def audit(text: str) -> list[str]:
    findings: list[str] = []
    # Log records are line-oriented on LF. str.splitlines() also splits on
    # Unicode separators such as U+2028, which may legitimately occur inside
    # a quoted field and must not create a new record.
    for line_no, line in enumerate(text.split("\n"), start=1):
        findings.extend(audit_line(line, line_no))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check logfmt key=value records locally; values are not printed.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        text = args.file.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"ERROR: cannot read logfmt file: {exc}", file=sys.stderr)
        return 2
    findings = audit(text)
    if args.json:
        print(json.dumps({"file": str(args.file), "findings": findings, "valid": not findings}, ensure_ascii=False, indent=2))
    elif findings:
        for finding in findings:
            print(f"ERROR: {finding}")
    else:
        print("OK: logfmt records are syntactically valid")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
