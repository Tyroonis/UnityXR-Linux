#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Tyroonis
# frame-stats.py - Summarises frames-<time>.csv files written by LinuxXR when Play stops.
#   ./scripts/frame-stats.py ~/.cache/linuxxr/frames-*.csv
import csv
import statistics as st
import sys


def pct(n, d):
    return f"{100.0 * n / d:5.1f} %" if d else "  -  "


def summarise(path):
    rows = [r for r in csv.DictReader(open(path)) if r["rendered"] == "1"]
    if not rows:
        print(f"{path}: no rendered frames")
        return
    f = lambda k: [float(r[k]) for r in rows]
    n = len(rows)
    deltas = [d for d in f("predicted_delta_ms") if d > 0]
    period = float(rows[-1]["period_ns"]) / 1e6
    skipped = sum(int(r["skipped"]) for r in rows)
    margin = f("margin_ms")
    print(f"{path}")
    print(f"  frames rendered {n}, copied {sum(r['copied'] == '1' for r in rows)}, "
          f"accepted (xrEndFrame ok) {sum(r['ended'] == '1' for r in rows)}")
    print(f"  layer pose = rendered pose   {pct(sum(r['pose_matched'] == '1' for r in rows), n)}")
    print(f"  skipped display slots        {pct(skipped, n + skipped)}  (runtime timeline, period {period:.2f} ms)")
    print(f"  predicted display step       mean {st.mean(deltas):.2f} ms, stdev {st.pstdev(deltas):.2f} ms, "
          f"max {max(deltas):.2f} ms")
    print(f"  xrWaitFrame                  mean {st.mean(f('wait_ms')):.2f} ms, max {max(f('wait_ms')):.2f} ms")
    print(f"  xrEndFrame return after wait mean {st.mean(f('end_ms')):.2f} ms, max {max(f('end_ms')):.2f} ms")
    print(f"  copy fence wait              max {max(f('fence_wait_ms')):.2f} ms")
    print(f"  margin to display time       mean {st.mean(margin):.2f} ms, min {min(margin):.2f} ms, "
          f"late {pct(sum(m < 0 for m in margin), n)}")
    bad = sorted({r["vk_result"] for r in rows} - {"0"})
    if bad:
        print(f"  non-zero VkResult values: {', '.join(bad)}")


for p in sys.argv[1:] or sys.exit(__doc__ or "usage: frame-stats.py frames-*.csv"):
    summarise(p)
