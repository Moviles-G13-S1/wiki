"""Validate original browser User Timing exports and derive a table and traces.

Run: python summarize.py (standard library); add --plot if matplotlib is installed.
No counts or timestamps are synthesized. Chrome trace events are converted
from the original PerformanceEntry objects, not exported CPU-sampling profiles.
"""
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
SCENARIOS = ["unrelated_age", "metadata", "connectivity", "name"]
results = {}
for variant in ("before", "after"):
    data = json.loads((ROOT / f"{variant}_user_timing.json").read_text(encoding="utf-8-sig"))
    assert data["variant"] == variant
    assert len(data["samples"]) == 8
    entries = data["userTimingEntries"]
    for sample in data["samples"]:
        assert sample["updates"] == 12
        phase = f'{sample["screen"]}/{sample["scenario"]}/'
        windows = [e for e in entries if e["entryType"] == "measure"
                   and e["name"] == f'WhyNot scenario: {phase[:-1]}']
        assert len(windows) == 1, (variant, phase, "Expected one phase window")
        window = windows[0]
        begin, end = window["startTime"], window["startTime"] + window["duration"]
        # Labels can survive briefly into the following screen transition.
        # Only marks inside the actual measured phase belong to its counter.
        marks = Counter(e["name"].removeprefix("WhyNot build: ") for e in entries
                        if e["entryType"] == "mark" and e["name"].startswith("WhyNot build: ")
                        and begin <= e["startTime"] <= end)
        recorded = {name: count for name, count in marks.items() if name.startswith(phase)}
        assert recorded == sample["builds"], (variant, phase, recorded, sample["builds"])
    trace = []
    for entry in entries:
        if entry["entryType"] == "mark" and entry["name"].startswith("WhyNot build: "):
            trace.append(dict(name=entry["name"], cat="blink.user_timing", ph="i", s="t",
                              ts=entry["startTime"] * 1000, pid=1, tid=1))
        elif entry["entryType"] == "measure":
            trace.append(dict(name=entry["name"], cat="blink.user_timing", ph="X",
                              ts=entry["startTime"] * 1000, dur=entry["duration"] * 1000, pid=1, tid=1))
    (ROOT / f"{variant}.trace.json").write_text(json.dumps({"traceEvents": trace}), encoding="utf-8")
    results[variant] = data

assert results["before"]["userAgent"] == results["after"]["userAgent"], "Different browsers"
assert results["before"]["viewport"] == results["after"]["viewport"], "Different viewports"
rows = []
for before, after in zip(results["before"]["samples"], results["after"]["samples"]):
    assert (before["screen"], before["scenario"]) == (after["screen"], after["scenario"])
    total_before = sum(before["builds"].values())
    total_after = sum(after["builds"].values())
    rows.append(dict(screen=before["screen"], scenario=before["scenario"],
                     before=total_before, after=total_after,
                     reductionPercent=(total_before - total_after) / total_before * 100 if total_before else None))
summary = {"rows": rows, "totalBefore": sum(r["before"] for r in rows),
           "totalAfter": sum(r["after"] for r in rows),
           "scope": "Selected instrumented build calls only, excluding warmup; not all app builds or frame times."}
(ROOT / "comparison.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
table = "| Screen / scenario | Before | After | Reduction |\n|---|---:|---:|---:|\n"
for row in rows:
    percent = "—" if row["reductionPercent"] is None else f'{row["reductionPercent"]:.1f}%'
    table += f'| {row["screen"]} / {row["scenario"]} | {row["before"]} | {row["after"]} | {percent} |\n'
(ROOT / "results-table.md").write_text(table, encoding="utf-8")
print(table)
print(json.dumps(summary, indent=2))

if "--plot" in sys.argv:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figure, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
    labels = ["Age", "Metadata", "Connectivity", "Name"]
    for ax, screen in zip(axes, ("Home", "Profile")):
        selected = [r for r in rows if r["screen"] == screen]
        positions = range(4)
        a = ax.bar([x - .18 for x in positions], [r["before"] for r in selected], .36, label="Before", color="#94765b")
        b = ax.bar([x + .18 for x in positions], [r["after"] for r in selected], .36, label="After", color="#263e35")
        ax.bar_label(a, padding=3)
        ax.bar_label(b, padding=3)
        ax.set_xticks(list(positions), labels)
        ax.set_title(screen)
        ax.set_ylim(0, max(r["before"] for r in rows) * 1.22)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False)
    axes[0].set_ylabel("Instrumented build calls · 12 updates per scenario")
    figure.suptitle("Home / Profile · selective rebuilds\nFlutter Web, profile mode · original User Timing logs", fontsize=14)
    figure.tight_layout()
    figure.savefig(ROOT / "before_after_builds.png", dpi=180)
