"""Regenerate 1,240 cells of S1 Raw data of PMC10871501 from np.random.seed(0).

Paper: "Balancing act: Unraveling the link between muscle strength, proprioception, and stability
in unilateral hip osteoarthritis", PLOS ONE 2024; 19(2): e0298625.
https://doi.org/10.1371/journal.pone.0298625

The supplementary workbook (pone.0298625.s001.xlsx, sheet "Sheet1", transcribed in
s001_raw_data.csv) has 62 "Unilateral Hip OA" rows followed by 62 "Asymptomatic" rows.
Twenty blocks of 62 values are consecutive pieces of ONE stream: seed once, draw
np.random.normal(mean, sd, 62) block after block. (mean, sd) are the "Mean +- SD" values printed
in the paper's Tables 1 and 2.
  * 13 blocks are the columns themselves (806 cells): Table 1 and the hip OA column of Table 2.
  * 7 blocks (434 cells, the control group's strength, JRS, BBS and TUG columns) are the hip OA
    value of the same row plus or minus a draw from normal(m, s), where (m, s) is the paper's
    "Mean Difference (Mean +- SD)" column of Table 2.
The stream also has two gaps (positions 0-371 and 744-2479) whose draws are not in the workbook;
see README, "Not explained".

Writes compare.csv (published, generated, diff for every reproduced cell) and exits non-zero
unless every reproduced cell agrees with the published value to within 1e-13 (the workbook stores
15-16 significant digits; the largest difference is about 7e-15).

Run:  python replay.py      (needs only numpy)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 62            # participants per group
OA, AS = "Unilateral Hip OA", "Asymptomatic"
ABS_TOL = 1e-13   # absolute agreement required of every cell (values are below 100)

# --- the generating recipe, in stream order ------------------------------------------------
# ("skip", n) draws n standard normals that are not in the workbook;
# (spreadsheet column, group, mean, sd, source) is a column drawn directly;
# ("diff", spreadsheet column, sign, mean, sd, source) is the control column built as
#     hip OA value + sign * normal(mean, sd), row by row.
RECIPE = [
    ("skip", 372),                                                  # positions 0-371 (6 blocks of 62)
    ("Age (years)", OA, 68.1, 4.5, "Table 1"),
    ("BMI (Kg/m2)", OA, 26.4, 3.3, "Table 1"),
    ("VAS pain score (0–100 mm)", OA, 54.76, 11.18, "Table 1"),
    ("HOOS (0–100 score)", OA, 60.8, 9.7, "Table 1"),
    ("Age (years)", AS, 65.7, 3.9, "Table 1"),
    ("BMI (Kg/m2)", AS, 25.8, 3.1, "Table 1"),
    ("skip", 1736),                                                 # positions 744-2479 (28 blocks of 62)
    ("Hip Flexors Strength (Kgf)", OA, 11.68, 2.98, "Table 2"),
    ("Hip Extensors Strength (Kgf)", OA, 10.24, 3.22, "Table 2"),
    ("Hip Abductors Strength (Kgf)", OA, 9.34, 3.98, "Table 2"),
    ("Hip JRS in Flexion (°)", OA, 4.96, 1.09, "Table 2"),
    ("Hip JRS in Abduction (°)", OA, 5.67, 1.88, "Table 2"),
    ("BBS Score", OA, 39.43, 6.34, "Table 2"),
    ("TUG Score", OA, 10.98, 3.34, "Table 2"),
    ("diff", "Hip Flexors Strength (Kgf)", +1, 4.25, 0.12, "Table 2, Mean Difference"),
    ("diff", "Hip Extensors Strength (Kgf)", +1, 3.11, 0.11, "Table 2, Mean Difference"),
    ("diff", "Hip Abductors Strength (Kgf)", +1, 3.98, 0.09, "Table 2, Mean Difference"),
    ("diff", "Hip JRS in Flexion (°)", -1, 2.97, 0.98, "Table 2, Mean Difference"),
    ("diff", "Hip JRS in Abduction (°)", -1, 2.89, 1.08, "Table 2, Mean Difference"),
    ("diff", "BBS Score", -1, 11.34, 3.01, "Table 2, Mean Difference"),
    ("diff", "TUG Score", -1, 3.34, 0.98, "Table 2, Mean Difference"),
]

rs = np.random.RandomState(0)      # np.random.seed(0)
blocks, pos = [], 0                # (column, group, description, first stream position, 62 exact values)
drawn = {}                         # (column, group) -> the 62 values of a directly drawn block
for step in RECIPE:
    if step[0] == "skip":
        rs.normal(0.0, 1.0, step[1])
        pos += step[1]
    elif step[0] == "diff":
        _, col, sign, mean, sd, _ = step
        x = drawn[(col, OA)] + sign * rs.normal(mean, sd, N)
        blocks.append((col, AS, f"hip OA {'+' if sign > 0 else '-'} normal({mean:g}, {sd:g})", pos, x))
        pos += N
    else:
        col, grp, mean, sd, _ = step
        x = rs.normal(mean, sd, N)
        drawn[(col, grp)] = x
        blocks.append((col, grp, f"normal({mean:g}, {sd:g})", pos, x))
        pos += N
LAST = pos - 1

# --- compare with the published workbook ---------------------------------------------------
rows = list(csv.DictReader(open(HERE / "s001_raw_data.csv", encoding="utf-8")))
assert len(rows) == 2 * N
start = {OA: 0, AS: N}
by_cell = {}                       # (column, row index) -> generated value
for col, grp, desc, p0, x in blocks:
    for i, v in enumerate(x):
        assert rows[start[grp] + i]["Group"] == grp
        by_cell[(col, start[grp] + i)] = float(v)
columns = [c for c in rows[0] if c not in ("Subject ID", "Group", "Gender")]
reproduced_cols = list(dict.fromkeys(b[0] for b in blocks))
columns = [c for c in columns if c in reproduced_cols]       # spreadsheet order

out, ok, exact, worst = [], 0, 0, 0.0
for i, r in enumerate(rows):
    o = {"sheet_row": i + 2, "Subject ID": r["Subject ID"], "Group": r["Group"], "Gender": r["Gender"]}
    for col in columns:
        if (col, i) not in by_cell:
            o.update({f"{col}_published": r[col], f"{col}_generated": "", f"{col}_diff": ""})
            continue
        pub, gen = float(r[col]), by_cell[(col, i)]
        d = pub - gen
        worst = max(worst, abs(d))
        ok += abs(d) <= ABS_TOL
        exact += d == 0
        o.update({f"{col}_published": r[col], f"{col}_generated": repr(gen),
                  f"{col}_diff": "0" if d == 0 else f"{d:.2e}"})
    out.append(o)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

# cells of these columns that the recipe does not generate must be empty in the workbook
# (VAS and HOOS for the asymptomatic group)
blank = [(c, i) for i, r in enumerate(rows) for c in columns if (c, i) not in by_cell and r[c] != ""]
empty = sum(1 for i, r in enumerate(rows) for c in columns if (c, i) not in by_cell and r[c] == "")
blank_ok = not blank

print("column                       group               how                                stream positions   cells reproduced")
for col, grp, desc, p0, x in blocks:
    k = sum(abs(float(rows[start[grp] + i][col]) - float(v)) <= ABS_TOL for i, v in enumerate(x))
    print(f"{col:<28} {grp:<19} {desc:<34} {p0:>5}-{p0 + N - 1:<5}  {k:>3} of {N}")
n = len(by_cell)
print(f"\nmaximum absolute difference {worst:.2e}; {exact} cells are bit-identical floats")
print(f"{empty} cells of these columns are empty in the workbook and not generated (VAS pain score, HOOS: asymptomatic rows).")
print(f"{ok} of {n} cells reproduced (20 blocks of {N}, seed 0, stream positions 372-{LAST} with one gap inside).")
if not blank_ok:
    print("UNEXPECTED: a cell the recipe does not generate is not empty")
sys.exit(0 if ok == n and blank_ok else 1)
