#!/usr/bin/env python3
"""Turn a real .env file into a safe .env.example — values never copied.

Reads KEY=value lines, keeps comments and blank lines, and writes the same
keys with empty (or placeholder) values so the template can be committed
without leaking secrets. A --check mode verifies that an existing
.env.example covers exactly the keys of a real .env (handy in CI).
Dependency-free; Python 3.9+.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

_KEY_RE = re.compile(r"^(\s*)(export\s+)?([A-Za-z_][A-Za-z0-9_.-]*)\s*=")


def parse_keys(text: str) -> list[str]:
    """Return the ordered, de-duplicated keys defined in env text."""
    keys: list[str] = []
    seen: set[str] = set()
    for line in text.splitlines():
        match = _KEY_RE.match(line)
        if match and match.group(3) not in seen:
            seen.add(match.group(3))
            keys.append(match.group(3))
    return keys


def generate_example(text: str, placeholder: str = "") -> str:
    """Build .env.example content: same structure, every value replaced.

    Comments and blank lines are preserved. Lines that are neither comments,
    blank, nor KEY=value assignments are dropped rather than copied, so a
    stray secret on a malformed line can never leak into the output.
    Duplicate keys are emitted once (first occurrence wins).
    """
    out: list[str] = []
    seen: set[str] = set()
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            out.append(line.rstrip())
            continue
        match = _KEY_RE.match(line)
        if not match:
            continue  # never copy unrecognized content
        indent, export, key = match.group(1), match.group(2) or "", match.group(3)
        if key in seen:
            continue
        seen.add(key)
        out.append(f"{indent}{export}{key}={placeholder}")
    result = "\n".join(out).strip("\n")
    return result + "\n" if result else ""


def check_example(env_text: str, example_text: str) -> tuple[list[str], list[str]]:
    """Return (missing_from_example, extra_in_example) key lists."""
    env_keys = parse_keys(env_text)
    example_keys = parse_keys(example_text)
    missing = [k for k in env_keys if k not in example_keys]
    extra = [k for k in example_keys if k not in env_keys]
    return missing, extra


def _read(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate a safe .env.example from a real .env "
        "(values are never copied), or --check an existing one."
    )
    parser.add_argument("env", nargs="?", default=".env",
                        help="input .env file, or - for stdin (default: .env)")
    parser.add_argument("-o", "--output",
                        help="write here instead of stdout (e.g. .env.example)")
    parser.add_argument("--placeholder", default="",
                        help="value to put after each key (default: empty)")
    parser.add_argument("--check", metavar="EXAMPLE",
                        help="verify EXAMPLE covers exactly the keys of the "
                        "input .env; exit 1 on any mismatch")
    args = parser.parse_args(argv)

    try:
        env_text = _read(args.env)
    except OSError as exc:
        print(f"error: cannot read {args.env}: {exc.strerror or exc}",
              file=sys.stderr)
        return 2

    if args.check:
        try:
            example_text = _read(args.check)
        except OSError as exc:
            print(f"error: cannot read {args.check}: {exc.strerror or exc}",
                  file=sys.stderr)
            return 2
        missing, extra = check_example(env_text, example_text)
        for key in missing:
            print(f"missing in {args.check}: {key}")
        for key in extra:
            print(f"extra in {args.check}: {key}")
        if missing or extra:
            return 1
        print(f"OK: {args.check} covers all {len(parse_keys(env_text))} keys")
        return 0

    result = generate_example(env_text, placeholder=args.placeholder)
    if args.output:
        if args.env != "-" and Path(args.output).resolve() == Path(args.env).resolve():
            print("error: output must not overwrite the input .env",
                  file=sys.stderr)
            return 2
        try:
            Path(args.output).write_text(result, encoding="utf-8")
        except OSError as exc:
            print(f"error: cannot write {args.output}: {exc.strerror or exc}",
                  file=sys.stderr)
            return 2
        print(f"wrote {args.output} ({len(parse_keys(env_text))} keys, "
              "values not copied)", file=sys.stderr)
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
