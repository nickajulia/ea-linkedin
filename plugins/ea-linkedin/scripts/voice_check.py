#!/usr/bin/env python3
"""
Deterministic voice-enforcement gates for EA LinkedIn posts.

The ea-linkedin-posting and ea-membership-post skills require these checks to be
real code, not instructions the drafting model self-grades. Run this on a draft
BEFORE writing to Notion. Exit code 0 = pass, 1 = one or more gate failures.

Usage:
    python voice_check.py --file draft.txt
    echo "draft text" | python voice_check.py
    python voice_check.py --file draft.txt --membership   # also checks membership opener

Output is JSON: {"passed": bool, "violations": [{"gate","detail"}...]}
"""

import argparse
import json
import re
import sys

DASH_RE = re.compile(r"[—–]|--")            # em, en, double hyphen
BANNED_OPENERS_RE = re.compile(
    r"\b(I'm excited|Excited to|Thrilled|Happy to (announce|share)|Pumped|Big day)\b",
    re.IGNORECASE,
)
EA_TAIL_BANNED = [
    "we're building", "we believe", "our platform", "our mission",
    "we connect", "we map",
]
MAX_LONG_LINES = 2
LONG_LINE_WORDS = 25


def split_sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def _normalize_quotes(text):
    """Fold curly quotes to straight so phrase matches like "we're building" and
    "I'm excited" fire even when LinkedIn's editor has smart-quoted the draft."""
    return (text.replace("’", "'").replace("‘", "'")
                .replace("“", '"').replace("”", '"'))


def check(text, membership=False):
    violations = []
    text = _normalize_quotes(text)

    # Gate: no dashes of any kind
    for m in DASH_RE.finditer(text):
        ctx = text[max(0, m.start() - 25): m.end() + 25].replace("\n", " ")
        violations.append({"gate": "dash", "detail": f"found dash near: ...{ctx}..."})
        break

    # Gate: fragment-line discipline (few long lines)
    long_lines = [ln for ln in text.splitlines() if len(ln.split()) > LONG_LINE_WORDS]
    if len(long_lines) > MAX_LONG_LINES:
        violations.append({
            "gate": "fragment_line",
            "detail": f"{len(long_lines)} lines exceed {LONG_LINE_WORDS} words (max {MAX_LONG_LINES}).",
        })

    # Gate: EA-mention tail must not sell EA. Check EVERY EA mention, not just the
    # first: a draft can open with a clean mention and still sell EA at a later
    # one. Stop at the first mention that actually sells (one violation is enough).
    sentences = split_sentences(text)
    for i, s in enumerate(sentences):
        if "electrification academy" in s.lower():
            window = (s + " " + (sentences[i + 1] if i + 1 < len(sentences) else "")).lower()
            hits = [p for p in EA_TAIL_BANNED if p in window]
            if hits:
                violations.append({
                    "gate": "ea_tail",
                    "detail": f"EA mention followed by pitch phrase(s): {hits}",
                })
                break

    # Gate (membership only): banned excited-opener on line 1
    if membership:
        first_line = next((ln for ln in text.splitlines() if ln.strip()), "")
        if BANNED_OPENERS_RE.search(first_line):
            violations.append({
                "gate": "banned_opener",
                "detail": "line 1 uses a banned excited-opener; use an allowed warm opener.",
            })

    return violations


def main():
    ap = argparse.ArgumentParser(description="EA voice enforcement gates")
    ap.add_argument("--file", help="Draft text file (defaults to stdin)")
    ap.add_argument("--membership", action="store_true", help="Also run membership opener gate")
    args = ap.parse_args()

    text = open(args.file, encoding="utf-8").read() if args.file else sys.stdin.read()
    violations = check(text, membership=args.membership)
    result = {"passed": not violations, "violations": violations}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
