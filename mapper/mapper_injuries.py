#!/usr/bin/env python3
import sys
import csv

reader = csv.reader(sys.stdin)

for row in reader:
    if len(row) <= 11:
        continue

    if row[0].lstrip("\ufeff").strip().lower() == "crash_date":
        continue

    borough = row[2].strip().upper()

    if not borough:
        continue

    try:
        injured = int(float(row[10] or 0))
        killed = int(float(row[11] or 0))
    except (ValueError, TypeError):
        continue

    print(f"{borough}|injured\t{injured}")
    print(f"{borough}|killed\t{killed}")