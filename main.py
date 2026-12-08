import argparse, csv
from datetime import datetime, timezone
from lead_sources import search_public_posts, search_job_api

def main():
    parser = argparse.ArgumentParser(description="Find public US Java C2C / Bench Sales leads.")
    parser.add_argument("--hours", type=int, default=24)
    parser.add_argument("--max-results", type=int, default=25)
    parser.add_argument("--include-job-api", action="store_true")
    parser.add_argument("--output", default="java_c2c_leads.csv")
    args = parser.parse_args()
    rows = search_public_posts(args.hours, args.max_results)
    if args.include_job_api:
        rows += search_job_api(args.hours, args.max_results)
    seen, unique = set(), []
    for row in rows:
        key = row.get("url") or row.get("title")
        if key and key not in seen:
            seen.add(key); unique.append(row)
    fields = sorted({k for r in unique for k in r})
    with open(args.output, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader(); writer.writerows(unique)
    print(f"Saved {len(unique)} leads to {args.output}")

if __name__ == "__main__":
    main()
