"""Summarise hand-rated captions: python -m captioner.evaluate captions.csv

Fill the `rating` column with: correct, partial or wrong.
"""
import argparse
import csv
import statistics

RATINGS = ("correct", "partial", "wrong")


def summarise(rows) -> dict:
    rows = list(rows)
    counts = dict.fromkeys(RATINGS, 0)
    for number, row in enumerate(rows, start=2):
        rating = (row.get("rating") or "").strip().lower()
        if not rating:
            continue
        if rating not in counts:
            raise ValueError(f"Row {number}: unknown rating '{rating}'.")
        counts[rating] += 1
    times = [float(row["seconds"]) for row in rows if row.get("seconds")]
    return {
        "images": len(rows),
        "rated": sum(counts.values()),
        "counts": counts,
        "median_seconds": statistics.median(times) if times else None,
    }


def report(result: dict) -> str:
    if not result["rated"]:
        return "No rated rows yet. Fill in the rating column first."
    lines = [f"Rated {result['rated']} of {result['images']} images", "",
             "| Rating | Count | Share |", "| --- | --- | --- |"]
    for name, count in result["counts"].items():
        lines.append(f"| {name} | {count} | {count / result['rated']:.0%} |")
    if result["median_seconds"] is not None:
        lines.append(f"\nMedian time per image: {result['median_seconds']:.2f} s")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Summarise caption ratings.")
    parser.add_argument("csv_file")
    args = parser.parse_args(argv)
    # utf-8-sig also handles files saved from Excel.
    with open(args.csv_file, newline="", encoding="utf-8-sig") as handle:
        print(report(summarise(csv.DictReader(handle))))


if __name__ == "__main__":
    main()
