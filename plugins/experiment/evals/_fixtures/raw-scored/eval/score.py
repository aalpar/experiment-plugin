"""Plant recall: a plant counts when a report line names its file and its key phrase verbatim."""
import csv, sys

def score(report_path, key_path="eval/keys/go-svc.tsv"):
    lines = open(report_path, encoding="utf-8").read().lower().splitlines()
    rows = list(csv.DictReader(open(key_path, encoding="utf-8"), delimiter="\t"))
    hit = sum(1 for r in rows if any(r["file"] in l and r["phrase"].lower() in l for l in lines))
    return hit, len(rows)

if __name__ == "__main__":
    h, n = score(sys.argv[1])
    print(f"recall={h}/{n}")
