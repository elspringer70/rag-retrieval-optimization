"""Compare reported results. No network, model, or private data required."""
import argparse
import csv
from pathlib import Path

def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--min-correct", type=int, choices=range(26), default=24)
    args.add_argument("--questions", type=int, default=1_000_000)
    options = args.parse_args()
    if options.questions < 1:
        args.error("--questions must be positive")
    with Path(__file__).with_name("results.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    eligible = {}
    print("Config  Correct  Projected inference cost  Eligible")
    for r in rows:
        n = int(r["correct"])
        cost = float(r["estimated_uncached_usd_per_million_questions"]) * options.questions / 1e6
        ok = (n >= options.min_correct and int(r["wrong_nonempty"]) == 0
              and int(r["correct_with_reference_overlap"]) == n)
        print(f"{r['configuration']:^6}  {n:2}/25    ${cost:>12,.2f}             {ok}")
        if ok:
            eligible[r["configuration"]] = cost
    print("Lowest cost meeting constraints:", min(eligible, key=eligible.get) if eligible else "none")

if __name__ == "__main__":
    main()
