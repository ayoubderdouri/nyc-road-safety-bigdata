#!/usr/bin/env python3
import sys
import csv

reader = csv.reader(sys.stdin)

for row in reader:
    if len(row) <= 2:
        continue

    # Skip CSV header
    if row[0].lstrip("\ufeff").strip().lower() == "crash_date":
        continue

    borough = row[2].strip().upper()

    if not borough:
        continue

    print(f"{borough}|collisions\t1")