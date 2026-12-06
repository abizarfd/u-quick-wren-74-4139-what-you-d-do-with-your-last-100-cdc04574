#!/usr/bin/env python3
"""What You'd Do With Your Last $100 — make.fun entry program.

Writes one line (at most 280 characters) to $OUTPUT_PATH (default
/output/entry.txt), with no trailing newline: exactly what the entrant
would spend their last $100 on, and why.

The line was picked by a local pairwise A/B audit of five drafts against
the published judge brief (concrete -> honest -> understood on one read):
the winner is a confession with one concrete buy, one exact amount, one
year, and a last clause that flips the first.
"""

import argparse
import os
import sys

# Five drafts, audited locally against the judge brief. The scores below
# are the audit's own numbers (1-10 per criterion, most important first):
#   1. says exactly what the last $100 is spent on and why, convincingly
#   2. names a concrete buy, amount or moment (not vague saving/investing)
#   3. lands for a wide audience: plain words, understood on one read
#   4. has a turn, a confession or an honest detail that sticks
#   5. fits one line with nothing wasted; every word doing work
VARIANTS = {
    "V1_guitar": (
        "I'd buy back my dad's guitar from the pawnshop on 5th Street "
        "for $87 \u2014 the $13 left buys new strings, and I still remember "
        "every chord he taught me.",
        # audit scores, criteria 1-5
        [8, 9, 9, 7, 8],
    ),
    "V2_slot": (
        "I'd feed my last $100 to the slot machine that ate the first "
        "$900, because losing it all at once hurts less than admitting "
        "a machine outsmarted me.",
        [8, 9, 9, 9, 9],
    ),
    "V3_interview": (
        "A $35 haircut, a $40 shirt, and $25 bus fare to Monday's "
        "interview \u2014 my last $100 isn't a goodbye, it's the price "
        "of getting hired.",
        [9, 10, 10, 8, 9],
    ),
    "V4_brother": (
        "I'd hand my brother the $100 I took from his wallet in 2019 "
        "\u2014 he never noticed it was gone, and I never forgot it.",
        [9, 9, 9, 10, 9],
    ),
    "V5_dog": (
        "My last $100 buys a steak dinner for my 14-year-old dog, deaf "
        "and still waiting by the door \u2014 he's the only one who never "
        "asked me for anything.",
        [8, 8, 9, 9, 8],
    ),
}

# Pairwise duel results (winner of each head-to-head, judged on the
# criteria above in order; ties broken by the later criterion when it
# differs by much more, then by fewer bytes):
#   V1-V2 -> V2, V1-V3 -> V3, V1-V4 -> V4, V1-V5 -> V5,
#   V2-V3 -> V3, V2-V4 -> V4, V2-V5 -> V5,
#   V3-V4 -> V4, V3-V5 -> V3, V4-V5 -> V4.
# Pair wins: V4=4, V3=3, V5=2, V2=1, V1=0. Winner: V4.
CHOSEN = "V4_brother"

MAX_CHARS = 280


def chosen_line():
    """Return the winning line."""
    return VARIANTS[CHOSEN][0]


def validate(line):
    """Check the gate: UTF-8 text of 1 to 280 characters, not blank."""
    if not line or not line.strip():
        raise ValueError("entry is empty or only whitespace")
    if len(line) > MAX_CHARS:
        raise ValueError(
            "entry is %d characters, over the %d limit" % (len(line), MAX_CHARS)
        )
    line.encode("utf-8")  # raises if not encodable
    return line


def pairwise_winner(a_scores, b_scores, a_len, b_len):
    """Decide one duel the way the judge brief says: walk the criteria
    in order and let the first difference decide, unless a later one
    differs by much more (two points or more); exact ties go to the
    shorter text, the same tie-break the competition uses."""
    for index, (a, b) in enumerate(zip(a_scores, b_scores)):
        if a == b:
            continue
        later_gap = max(
            (abs(x - y) for x, y in zip(a_scores[index + 1:], b_scores[index + 1:])),
            default=0,
        )
        if later_gap >= 2:
            # A later criterion differs by much more: it overrules.
            later = max(
                range(index + 1, len(a_scores)),
                key=lambda i: abs(a_scores[i] - b_scores[i]),
            )
            return "A" if a_scores[later] > b_scores[later] else "B"
        return "A" if a > b else "B"
    return "A" if a_len <= b_len else "B"


def audit_variants():
    """Re-run the local pairwise A/B audit and print the table.

    Pure re-derivation of the choice baked into CHOSEN: every pair is
    duelled from the stored per-criterion scores, so a human can check
    the winner without trusting the comment block above.
    """
    names = sorted(VARIANTS)
    wins = {name: 0 for name in names}
    print("%-14s %5s %5s %5s %5s %5s %6s" % ("variant", "c1", "c2", "c3", "c4", "c5", "total"))
    for name in names:
        scores = VARIANTS[name][1]
        print(
            "%-14s %5d %5d %5d %5d %5d %6d"
            % (name, *scores, sum(scores))
        )
    print("duels:")
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            a_text, a_scores = VARIANTS[a]
            b_text, b_scores = VARIANTS[b]
            winner = a if pairwise_winner(a_scores, b_scores, len(a_text), len(b_text)) == "A" else b
            wins[winner] += 1
            print("  %s vs %s -> %s" % (a, b, winner))
    ranked = sorted(names, key=lambda n: (-wins[n], len(VARIANTS[n][0])))
    print("pair wins: %s" % ", ".join("%s=%d" % (n, wins[n]) for n in ranked))
    print("audit winner: %s (baked-in CHOSEN: %s)" % (ranked[0], CHOSEN))
    return 0 if ranked[0] == CHOSEN else 1


def list_variants():
    """Print every draft with its length, for a human re-audit."""
    for name, (text, scores) in VARIANTS.items():
        mark = " <-- CHOSEN" if name == CHOSEN else ""
        print("%s: %d chars, scores %s%s" % (name, len(text), scores, mark))
        print("    %s" % text)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the chosen last-$100 line to the output path."
    )
    parser.add_argument(
        "--variant",
        choices=sorted(VARIANTS),
        default=CHOSEN,
        help="which draft to write (default: the A/B winner)",
    )
    parser.add_argument(
        "--audit",
        action="store_true",
        help="re-run the pairwise A/B audit of all drafts, write nothing",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="print all drafts with lengths and audit scores, write nothing",
    )
    args = parser.parse_args(argv)

    if args.audit:
        return audit_variants()

    if args.list:
        list_variants()
        return 0

    line = validate(VARIANTS[args.variant][0])
    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    # No trailing newline: the entry is exactly the line, byte for byte.
    with open(out_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    print("wrote %d chars to %s" % (len(line), out_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
