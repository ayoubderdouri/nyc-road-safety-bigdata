#!/usr/bin/env python3
import sys

current_key = None
total = 0

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue

    try:
        key, value = line.split("\t", 1)
        value = int(value)
    except ValueError:
        continue

    if key == current_key:
        total += value
    else:
        if current_key is not None:
            borough, metric = current_key.split("|", 1)
            print(f"{borough}\t{metric}\t{total}")

        current_key = key
        total = value

if current_key is not None:
    borough, metric = current_key.split("|", 1)
    print(f"{borough}\t{metric}\t{total}")
