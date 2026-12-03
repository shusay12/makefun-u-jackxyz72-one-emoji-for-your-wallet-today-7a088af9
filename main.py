#!/usr/bin/env python3
"""One Emoji for Your Wallet Today - make.fun entry (program/v1).

Writes exactly one emoji to /output/entry.txt: the single emoji that best
shows what the entrant's wallet looks like today.

Candidate shortlist (drafted against the judge brief in RULES.txt - the
funniest, most painfully accurate wallet mood every trader instantly
understands, exactly one emoji and nothing else):

  1. U+1F4B8 MONEY WITH WINGS       - money flying away; the canonical
     "my money is gone". Strongest instant recognition, but also the most
     obvious pick: byte-identical entries share one rate and the earlier
     receipt places above its copies, and this session started ~40 minutes
     after the competition opened, so a late copy has poor expected value.
  2. U+1FAA6 HEADSTONE             - "RIP wallet": the wallet is dead.
     Dark, funny, instantly understood in trader slang ("RIP portfolio"),
     and distinctive - if it wins the heat we are almost certainly its
     only / earliest holder. CHOSEN.
  3. U+1FA78 DROP OF BLOOD         - wallet bleeding (the brief names
     "bleeding" as a wallet mood), but reads as injury as much as wallet.
  4. U+1F480 SKULL                 - dead wallet; generic, heavily duplicated.
  5. U+1F62D LOUDLY CRYING FACE    - pain; generic, heavily duplicated.

Revision 1: considered appending a newline or a variation selector for
presentation - rejected. The brief demands exactly one emoji and nothing
else, and the ranking tie-break goes to the smaller text (fewer bytes),
so the file holds the bare 4 bytes of U+1FAA6 with no trailing newline.

Revision 2: re-weighed U+1F4B8 against U+1FAA6 once more. Money-with-wings
wins on instant recognition alone, but headstone wins on funniest /
most painfully accurate (a dead wallet is the darkest trader joke) and
on distinctiveness, which decides the expected value once duplicates
share a rate. Confirmed: U+1FAA6.

Deterministic, Python 3 stdlib only. No network, no input files.
"""

import os
import sys
import unicodedata

# The entry: exactly one emoji, U+1FAA6 HEADSTONE. 1 char, 4 bytes UTF-8.
ENTRY = "\U0001FAA6"

# The gate (RULES.txt): /output/entry.txt is UTF-8 text of 1 to 280
# characters, not only white space. The brief adds: exactly one single
# emoji and nothing else - no words, letters, numbers, punctuation, or
# second emoji.
MIN_CHARS = 1
MAX_CHARS = 280


def validate(text):
    """Enforce the kit's gate plus the brief's single-emoji rule."""
    if not isinstance(text, str):
        raise ValueError("entry is not text")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            "entry is %d characters, gate requires %d-%d"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if not text.strip():
        raise ValueError("entry is only white space")
    # Invisible extras: a variation selector, zero-width joiner, or
    # combining mark attached to the emoji would break the brief's
    # "exactly one emoji code point and nothing else" rule even though
    # such characters are invisible. Reject them explicitly (with a
    # specific reason) rather than relying on the length check alone.
    for ch in text:
        if ch in ("\uFE0E", "\uFE0F"):
            raise ValueError("entry contains a variation selector %r" % ch)
        if ch == "\u200D":
            raise ValueError("entry contains a zero-width joiner")
        if unicodedata.category(ch) in ("Mn", "Me", "Mc"):
            raise ValueError("entry contains a combining mark %r" % ch)
    if len(text) != 1:
        raise ValueError("entry must be exactly one emoji, got %d characters" % len(text))
    ch = text[0]
    # A single emoji code point: Symbol, other (So) in the emoji ranges.
    if unicodedata.category(ch) != "So":
        raise ValueError("entry %r is not an emoji (category %s)" % (ch, unicodedata.category(ch)))
    if not (0x1F000 <= ord(ch) <= 0x1FAFF or 0x2600 <= ord(ch) <= 0x27BF):
        raise ValueError("entry %r is outside the emoji code point ranges" % ch)
    return True


def output_path():
    """Where the entry goes: $MAKEFUN_OUTPUT, else /output/entry.txt."""
    return os.environ.get("MAKEFUN_OUTPUT", "/output/entry.txt")


def main():
    validate(ENTRY)
    path = output_path()
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(ENTRY)
    except OSError:
        # Local runs without a writable /output: fall back to ./output/.
        path = os.path.join("output", "entry.txt")
        os.makedirs("output", exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(ENTRY)
    # Re-read and re-validate what was actually written.
    with open(path, "rb") as f:
        raw = f.read()
    text = raw.decode("utf-8")
    validate(text)
    if text != ENTRY:
        raise ValueError("written entry does not match ENTRY")
    print("wrote %s (%d chars, %d bytes)" % (path, len(text), len(raw)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
