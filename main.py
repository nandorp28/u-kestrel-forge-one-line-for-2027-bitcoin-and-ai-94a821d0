#!/usr/bin/env python3
"""One Line for 2027: Bitcoin and AI.

Writes a single honest, checkable prediction about Bitcoin and AI agents
in 2027 to $MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt).

The line is composed from a structured forecast -- odds, actor, action,
magnitude, consequence, and the reacting second party -- then held to the
bounty's gate (UTF-8 text, 1-200 characters, one line) and to the judge
brief's own demands before anything is written:

  1. plainly about Bitcoin and AI agents in 2027;
  2. a genuine forecast with its confidence made plain (explicit odds),
     never a guaranteed outcome;
  3. a claim specific enough that the end of 2027 can prove it right or
     wrong (a threshold and an event with numbers);
  4. real thought about how Bitcoin and AI agents interact (an agent's
     market order moving the price -- agents as market actors, not users);
  5. one clear line a reader can hold in mind, nothing padded.

Standard library only. No network, no randomness, no input files: the
forecast is fixed at build time and the program's only output is the
entry file.
"""

import os
import sys

# --- the forecast, as structured data ---------------------------------------
# Each field is one load-bearing part of the line. The composer below joins
# them; the validator then checks the assembled line against the brief.
FORECAST = {
    "odds": "2-to-1",            # confidence, made plain (brief criterion 2)
    "year": "2027",
    "actor": "an AI agent",      # subject position: the agent acts
    "order_size": "10,000 BTC",  # precise, checkable number
    "action": "market order",
    "effect": "flash-crashes Bitcoin 15% in an hour",
    "reactor": "the exchange",   # second actor, whose reaction is the sting
    "reaction": "call it 'an orderly repricing'",
}

# Required subject tokens: the line must name Bitcoin, an AI agent, and 2027.
REQUIRED_TOKENS = ("Bitcoin", "AI agent", "2027")

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 200


def compose(forecast: dict) -> str:
    """Assemble the one-line forecast from its structured parts.

    Shape: "<odds>: in <year> <actor>'s <order> <action> <effect> -- and
    <reactor> will <reaction>."  The odds open the line so the confidence
    is the first thing a reader (and the judge) sees; the reactor's
    euphemism closes it, recontextualising the crash as routine.
    """
    head = (
        f"I'd bet {forecast['odds']}: in {forecast['year']} "
        f"{forecast['actor']}'s {forecast['order_size']} {forecast['action']} "
        f"{forecast['effect']}"
    )
    tail = f" — and {forecast['reactor']} will {forecast['reaction']}."
    return head + tail


def validate(line: str) -> list:
    """Check the assembled line against the gate and the brief.

    Returns a list of problems (empty when the line is shippable).
    """
    problems = []
    if not line or not line.strip():
        problems.append("line is empty or only whitespace")
    if "\n" in line or "\r" in line:
        problems.append("line spans more than one line")
    if not (GATE_MIN_CHARS <= len(line) <= GATE_MAX_CHARS):
        problems.append(
            f"line is {len(line)} characters, gate needs "
            f"{GATE_MIN_CHARS}-{GATE_MAX_CHARS}"
        )
    if line != line.strip():
        problems.append("line has leading or trailing whitespace")
    for token in REQUIRED_TOKENS:
        if token not in line:
            problems.append(f"line is missing required subject token {token!r}")
    # Criterion 2: confidence must be stated, not implied -- the odds phrase
    # is the forecast's hedge, and no word may promise a certain outcome.
    if forecast_odds_marker() not in line:
        problems.append("line states no explicit confidence (odds)")
    for certain in ("will definitely", "guaranteed", "certainly", "without doubt"):
        if certain in line.lower():
            problems.append(f"line promises a guaranteed outcome: {certain!r}")
    # Criterion 3: at least one concrete number besides the year, so the
    # end of 2027 can show the claim right or wrong.
    digits = [ch for ch in line if ch.isdigit()]
    if len(digits) < 4:  # year (4 digits) + at least one claim number
        problems.append("line carries no checkable number beyond the year")
    return problems


def forecast_odds_marker() -> str:
    """The exact odds phrase the line must carry (confidence, criterion 2)."""
    return f"I'd bet {FORECAST['odds']}:"


def output_path() -> str:
    """The entry file: $MAKEFUN_OUTPUT_DIR/entry.txt, default /output."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.txt")


def main() -> int:
    line = compose(FORECAST)
    problems = validate(line)
    if problems:
        for problem in problems:
            print(f"invalid entry: {problem}", file=sys.stderr)
        return 1

    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Atomic write: temp file in the same directory, then rename, so a
    # reader never sees a half-written entry.
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line)
    os.replace(tmp_path, path)

    print(f"wrote {len(line)} characters to {path}")
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
