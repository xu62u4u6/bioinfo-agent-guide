import argparse
import csv
from collections import defaultdict


def merge_variants(
    input_path: str, output_path: str,
    min_dp: int = 20, min_ad: int = 5, min_af: float = 0.01, min_callers: int = 2,
) -> None:
    grouped: dict[tuple[str, ...], list[dict[str, str]]] = defaultdict(list)
    with open(input_path, newline="", encoding="utf-8") as infile:
        for row in csv.DictReader(infile, delimiter="\t"):
            dp = int(row["dp"])
            af = float(row["af"])
            if dp >= min_dp and dp >= min_ad and af >= min_af:
                key = (row["chrom"], row["pos"], row["ref"], row["alt"])
                grouped[key].append(row)

    fields = [
        "sample_id", "chrom", "pos", "ref", "alt",
        "n_callers", "callers", "max_dp", "max_ad", "max_af",
    ]
    with open(output_path, "w", newline="", encoding="utf-8") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for key in sorted(grouped):
            rows = grouped[key]
            callers = sorted({r["caller"] for r in rows})
            if len(callers) < min_callers:
                continue
            writer.writerow({
                "sample_id": rows[0]["sample_id"], "chrom": rows[0]["chrom"],
                "pos": rows[0]["pos"], "ref": rows[0]["ref"], "alt": rows[0]["alt"],
                "n_callers": len(callers), "callers": ",".join(callers),
                "max_dp": max(int(r["dp"]) for r in rows),
                "max_ad": max(int(r["ad"]) for r in rows),
                "max_af": f"{max(float(r['af']) for r in rows):.2f}",
            })


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge consensus variant calls.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--min-dp", type=int, default=20)
    parser.add_argument("--min-ad", type=int, default=5)
    parser.add_argument("--min-af", type=float, default=0.01)
    parser.add_argument("--min-callers", type=int, default=2)
    args = parser.parse_args()
    merge_variants(
        args.input, args.output, args.min_dp, args.min_ad, args.min_af, args.min_callers
    )


if __name__ == "__main__":
    main()
