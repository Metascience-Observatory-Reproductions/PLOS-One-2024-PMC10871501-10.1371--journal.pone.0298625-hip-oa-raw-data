"""Consistency checks between S1 Raw data and the paper's own tables and text.
They need no generator, except checks 8 and 9, which redraw the seed-0 stream.

0. s001_raw_data.csv against the original workbook (if sources/pone.0298625.s001.xlsx is present).
1. Tables 1-2 "mean +- SD" vs the workbook's own means and SDs.
2. Group sizes: Methods, Table 1 and the workbook.
3. Table 2: "Mean Difference", p-values and effect sizes vs the table's own means and SDs, and vs the workbook.
4. Table 3's correlations vs the workbook (hip OA rows).
5. Values outside the scales or definitions the paper gives.
6. Precision and layout of the workbook's columns.
7. Stream layout: which positions are in the workbook and which are not.
8. The control strength / JRS / BBS / TUG columns: row-by-row relation to the hip OA columns, and the
   difference column as an affine image of the seed-0 stream (redraws the stream).

Run:  python checks.py      (numpy and scipy; openpyxl is optional, for check 0)
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "s001_raw_data.csv", encoding="utf-8")))
OA, AS = rows[:62], rows[62:]
OA_NAME, AS_NAME = "Unilateral Hip OA", "Asymptomatic"
assert all(r["Group"] == OA_NAME for r in OA) and all(r["Group"] == AS_NAME for r in AS)


def col(rs, name):
    return np.array([float(r[name]) for r in rs if r[name] != ""])


# Table 1 and Table 2 as printed: column -> (hip OA mean, SD, control mean, SD)
MEANSD = {
    "Age (years)": (68.1, 4.5, 65.7, 3.9),
    "BMI (Kg/m2)": (26.4, 3.3, 25.8, 3.1),
    "VAS pain score (0–100 mm)": (54.76, 11.18, None, None),
    "HOOS (0–100 score)": (60.8, 9.7, None, None),
    "Hip Flexors Strength (Kgf)": (11.68, 2.98, 15.47, 3.05),
    "Hip Extensors Strength (Kgf)": (10.24, 3.22, 13.87, 4.23),
    "Hip Abductors Strength (Kgf)": (9.34, 3.98, 12.45, 3.45),
    "Hip JRS in Flexion (°)": (4.96, 1.09, 2.45, 0.23),
    "Hip JRS in Abduction (°)": (5.67, 1.88, 2.56, 0.98),
    "BBS Score": (39.43, 6.34, 52.3, 3.56),
    "TUG Score": (10.98, 3.34, 6.98, 2.45),
}
TABLE2 = [  # name, printed p, printed mean difference (mean, sd), printed 95% CI, printed Cohen's d
    ("Hip Flexors Strength (Kgf)", "0.003", (4.25, 0.12), "7.01, -20.01", 0.76),
    ("Hip Extensors Strength (Kgf)", "0.002", (3.11, 0.11), "6.03, -17.09", 0.81),
    ("Hip Abductors Strength (Kgf)", "0.001", (3.98, 0.09), "4.09, -16.45", 0.89),
    ("Hip JRS in Flexion (°)", "<0.001", (2.97, 0.98), "-1.34, 8.87", 0.76),
    ("Hip JRS in Abduction (°)", "<0.001", (2.89, 1.08), "-1.45, 9.07", 0.84),
    ("BBS Score", "<0.001", (11.34, 3.01), "31.67, 46.76", 0.67),
    ("TUG Score", "(blank)", (3.34, 0.98), "06.09, 14.98", 0.58),
]
TABLE3 = {  # Hip OA group: (BBS r, BBS p, TUG r, TUG p) as printed
    "Hip Flexors Strength (Kgf)": (0.38, "0.002", -0.39, "0.003"),
    "Hip Extensors Strength (Kgf)": (0.42, "<0.001", -0.41, "0.001"),
    "Hip Abductors Strength (Kgf)": (0.39, "0.001", -0.36, "0.003"),
    "Hip JRS in Flexion (°)": (-0.46, "<0.001", 0.45, "<0.001"),
    "Hip JRS in Abduction (°)": (-0.49, "<0.001", 0.46, "<0.001"),
}
ASYM_NOT_GENERATED = ["Hip Flexors Strength (Kgf)", "Hip Extensors Strength (Kgf)", "Hip Abductors Strength (Kgf)",
                      "Hip JRS in Flexion (°)", "Hip JRS in Abduction (°)", "BBS Score", "TUG Score"]

# 0 -----------------------------------------------------------------------------------------------
print("0. s001_raw_data.csv vs the original workbook")
xlsx = HERE / "sources" / "pone.0298625.s001.xlsx"
try:
    import openpyxl
    if not xlsx.exists():
        raise FileNotFoundError
    ws = openpyxl.load_workbook(xlsx).active
    cells = [[("" if v is None else (repr(v) if isinstance(v, float) else str(v))) for v in r]
             for r in ws.iter_rows(values_only=True)]
    csv_rows = list(csv.reader(open(HERE / "s001_raw_data.csv", encoding="utf-8")))
    print(f"   workbook sheet {ws.title!r}: {len(cells) - 1} data rows x {len(cells[0])} columns; "
          f"csv identical to the workbook: {cells == csv_rows}\n")
except ImportError:
    print("   (openpyxl not installed; skipped)\n")
except FileNotFoundError:
    print("   (sources/pone.0298625.s001.xlsx not present; skipped)\n")

# 1 -----------------------------------------------------------------------------------------------
print("1. Tables 1-2 'mean +- SD' vs the workbook's own mean (SD), n = 62 per group")
print(f"   {'column':<30}{'group':<9}{'table':>16}{'workbook':>20}   equal at printed precision?")
n_equal, n_pairs = 0, 0
for c, v in MEANSD.items():
    dec = 2 if c.startswith(("VAS", "Hip F", "Hip E", "Hip A", "Hip J", "BBS", "TUG")) else 1
    for g, rs, (m, s) in (("hip OA", OA, v[:2]), ("control", AS, v[2:])):
        if m is None:
            continue
        x = col(rs, c)
        same = round(x.mean(), dec) == m and round(x.std(ddof=1), dec) == s
        n_equal += same
        n_pairs += 1
        print(f"   {c:<30}{g:<9}{m:>9.2f} ({s:>5.2f}){x.mean():>11.2f} ({x.std(ddof=1):>5.2f})   {'yes' if same else 'no'}")
print(f"   {n_equal} of {n_pairs} table pairs equal the workbook's own mean (SD) at the printed precision.")
print("   The 13 pairs in the blocks that replay.py draws directly are the table values themselves; the workbook's own")
print("   statistics are those of one sample from them. The 7 control pairs of Table 2 are not parameters of any block.")
z = []
for c, v in MEANSD.items():
    x = col(OA, c)
    z.append((x.mean() - v[0]) / (v[1] / np.sqrt(62)))
print(f"   Hip OA sample mean minus table mean, in standard errors: min {min(z):.2f}, max {max(z):.2f} (11 columns)\n")
z = []
for c, v in MEANSD.items():
    if v[2] is None:
        continue
    x = col(AS, c)
    z.append((c, (x.mean() - v[2]) / (v[3] / np.sqrt(62)), x.mean(), x.std(ddof=1), v[2], v[3]))
print("   Control columns: workbook mean (SD) vs Table 1/2, difference in standard errors of the table mean")
for c, zz, m, s, tm, ts in z:
    print(f"     {c:<30}workbook {m:>6.2f} ({s:>5.2f})  table {tm:>6.2f} ({ts:>5.2f})  {zz:+.1f} SE")
print()

# 2 -----------------------------------------------------------------------------------------------
print("2. Group sizes and counts")
print("   Methods 2.2: 'A total of 122 participants'; hip OA n = 56, asymptomatic n = 56 (sample size 2.3: 56 per group, 112 in total)")
print("   Abstract: 122 participants (hip OA n = 56, asymptomatic n = 56). Results and Table 1: 62 per group (124).")
print(f"   Workbook: {len(OA)} hip OA rows + {len(AS)} asymptomatic rows = {len(rows)}")
from collections import Counter
for g, rs in (("hip OA", OA), ("control", AS)):
    c = Counter(r["Gender"] for r in rs)
    print(f"   Gender {g}: {c['M']} M / {c['F']} F (Table 1: {'32 M / 30 F' if g == 'hip OA' else '34 M / 28 F'})")
order = "".join(r["Gender"] for r in OA)
print(f"   Gender order within hip OA rows: {order} (sorted: all M then all F)")
order = "".join(r["Gender"] for r in AS)
print(f"   Gender order within control rows: {order}\n")

# 3 -----------------------------------------------------------------------------------------------
print("3. Table 2: p-values, mean differences and Cohen's d")
print(f"   {'column':<30}{'p printed':>10}{'p (table, Welch n=62)':>23}{'p (workbook)':>14}{'MD printed':>12}{'MD table':>10}{'MD data':>9}"
      f"{'d printed':>10}{'d table':>8}{'d data':>8}")
for c, p_pr, md, ci, d_pr in TABLE2:
    m1, s1, m2, s2 = MEANSD[c]
    pt = stats.ttest_ind_from_stats(m1, s1, 62, m2, s2, 62, equal_var=False).pvalue
    a, b = col(OA, c), col(AS, c)
    pw = stats.ttest_ind(a, b, equal_var=False).pvalue
    sp = np.sqrt((s1 ** 2 + s2 ** 2) / 2)
    dd = abs(m1 - m2) / sp
    dw = abs(a.mean() - b.mean()) / np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
    print(f"   {c:<30}{p_pr:>10}{pt:>23.1e}{pw:>14.1e}{md[0]:>12.2f}{abs(m1 - m2):>10.2f}{abs(a.mean() - b.mean()):>9.2f}"
          f"{d_pr:>10.2f}{dd:>8.2f}{dw:>8.2f}")
print("   (MD = absolute difference of group means; the CI column is printed as e.g. '7.01, -20.01' for a difference of 3.79)")
print("   Printed 'Mean Difference (Mean +- SD)' vs the mean and SD of the row-by-row difference |control - hip OA| in the workbook:")
for c, p_pr, md, ci, d_pr in TABLE2:
    print(f"     {c:<30}printed {md[0]:>6.2f} +- {md[1]:<5.2f} workbook {abs((col(AS, c) - col(OA, c)).mean()):>6.2f} +- {(col(AS, c) - col(OA, c)).std(ddof=1):<5.2f}")
print("   The printed values are close to the workbook's row-wise differences, but not to the difference of the printed group means.\n")

# 4 -----------------------------------------------------------------------------------------------
print("4. Table 3: correlations within the hip OA rows (n = 62), printed vs workbook")
print(f"   {'column':<30}{'with':<10}{'r printed':>10}{'p printed':>11}{'r workbook':>12}{'p workbook':>12}")
n_sig = 0
n_same_sign = 0
for c, (rb, pb, rt, pt_) in TABLE3.items():
    for o, rp, pp in (("BBS", rb, pb), ("TUG", rt, pt_)):
        r, p = stats.pearsonr(col(OA, c), col(OA, o + " Score"))
        n_sig += p < 0.05
        n_same_sign += np.sign(r) == np.sign(rp)
        print(f"   {c:<30}{o:<10}{rp:>10.2f}{pp:>11}{r:>12.2f}{p:>12.3f}")
print(f"   {n_sig} of 10 workbook correlations are significant at 0.05; {n_same_sign} of 10 have the printed sign.")
allr = []
for c in TABLE3:
    for o in ("BBS Score", "TUG Score"):
        allr.append(stats.pearsonr(col(OA, c), col(OA, o))[0])
print(f"   largest |r| in the workbook: {max(abs(r) for r in allr):.2f}; printed |r| range 0.36-0.49")
x = np.array([[float(r[c]) for c in MEANSD] for r in OA])
cm = np.corrcoef(x, rowvar=False)
off = cm[np.triu_indices_from(cm, 1)]
n_pairs_sig = sum(1 for i, j in zip(*np.triu_indices(11, 1)) if stats.pearsonr(x[:, i], x[:, j])[1] < 0.05)
print(f"   all {len(off)} pairwise correlations among the 11 hip OA columns: largest |r| {abs(off).max():.2f}; "
      f"{n_pairs_sig} of {len(off)} have p < 0.05 (about {0.05 * len(off):.1f} expected by chance among independent columns)\n")

# 5 -----------------------------------------------------------------------------------------------
print("5. Values outside what the paper defines")
for g, rs in (("hip OA", OA), ("control", AS)):
    for c, what in (("Hip JRS in Flexion (°)", "'absolute difference, measured in degrees' (2.5)"),
                    ("Hip JRS in Abduction (°)", "'absolute difference, measured in degrees' (2.5)"),
                    ("TUG Score", "time in seconds to rise, walk 3 m and return (2.6)")):
        x = col(rs, c)
        print(f"   {g:<8}{c:<28}negative values: {int((x < 0).sum()):>2} of {len(x)} (min {x.min():.2f}); {what}")
age = col(OA, "Age (years)")
print(f"   hip OA age: {int((age > 75).sum())} of 62 above 75 (inclusion: 'between 40 to 75 years'; max {age.max():.2f})")
vas = col(OA, "VAS pain score (0–100 mm)")
print(f"   hip OA VAS: {int((vas < 30).sum())} of 62 below 30 mm (inclusion: 'a minimum of 30 mm of pain ... while walking'; min {vas.min():.2f})")
for c in ("BBS Score",):
    for g, rs in (("hip OA", OA), ("control", AS)):
        x = col(rs, c)
        print(f"   {g:<8}{c}: {int((x == np.round(x)).sum())} of {len(x)} are whole numbers (14 tasks scored 0-4, so the total is a whole number 0-56)")
print()

# 6 -----------------------------------------------------------------------------------------------
print("6. Precision of the workbook's numeric columns")
digits = []
for r in rows:
    for c in MEANSD:
        s = r[c]
        if s != "":
            digits.append(len(s.replace("-", "").replace(".", "").lstrip("0")))
print(f"   {len(digits)} numeric cells; significant digits per cell: min {min(digits)}, median {int(np.median(digits))}, max {max(digits)}")
print("   VAS and HOOS are empty for all 62 control rows:", all(r["VAS pain score (0–100 mm)"] == "" and r["HOOS (0–100 score)"] == "" for r in AS))
print("   Methods 2.4: strength 'quantified in Newtons'; the workbook and tables give Kgf with no conversion stated.\n")

# 7 -----------------------------------------------------------------------------------------------
print("7. Stream layout (seed 0, positions of standard-normal draws)")
layout = [("0-371", "not in the workbook", 6), ("372-743", "Age OA, BMI OA, VAS, HOOS, Age control, BMI control", 6),
          ("744-2479", "not in the workbook", 28), ("2480-2913", "7 hip OA columns, Table 2 order", 7),
          ("2914-3347", "7 control-minus-hip-OA difference columns (check 8)", 7)]
for p, w, nb in layout:
    print(f"   {p:<10}{nb:>3} blocks of 62   {w}")
print("   Positions 0-371 and 744-2479 hold 6 and 28 blocks of 62: 34 blocks that no column of the workbook reproduces.\n")

# 8 -----------------------------------------------------------------------------------------------
print("8. Control strength / JRS / BBS / TUG columns vs the hip OA column of the same row")


def affine_hits(v, S):
    """Positions p where v[0:6] is an affine image a + b * S[p:p+6] (any a, any b != 0), to 1e-6."""
    dv = np.diff(v[:6])
    d = np.diff(np.stack([S[i:len(S) - 5 + i] for i in range(6)]), axis=0)
    r = dv[:, None] / d
    ok = np.all(np.abs(r[1:] - r[0]) < 1e-6 * np.abs(r[0]) + 1e-9, axis=0)
    return np.nonzero(ok)[0]


S0 = np.random.RandomState(0).standard_normal(200000)
print(f"   {'column':<30}{'r(control, OA)':>15}{'seed-0 matches of control':>27}{'seed-0 matches of control - OA':>32}{'offset':>9}{'slope':>8}{'max resid':>11}")
for c in ASYM_NOT_GENERATED:
    a, b = col(OA, c), col(AS, c)
    h_ctl = affine_hits(b, S0)
    h = affine_hits(b - a, S0)
    p = int(h[0])
    z = S0[p:p + 62]
    slope, offset = np.polyfit(z, b - a, 1)
    resid = np.abs(offset + slope * z - (b - a)).max()
    print(f"   {c:<30}{np.corrcoef(a, b)[0, 1]:>15.3f}{len(h_ctl):>27}{'position ' + str(p):>32}{offset:>9.2f}{slope:>8.2f}{resid:>11.1e}")
worst = 0.0
for (c, p_pr, md, ci, d_pr), p in zip(TABLE2, range(2914, 3348, 62)):
    sign = 1 if c.startswith("Hip F") or c.startswith("Hip E") or c.startswith("Hip A") else -1
    pred = col(OA, c) + sign * (md[0] + md[1] * S0[p:p + 62])        # published hip OA values, not the generated ones
    worst = max(worst, np.abs(pred - col(AS, c)).max())
print(f"   control = published hip OA value + or - normal(Table 2 mean difference): maximum absolute difference {worst:.1e} over 434 cells")
print("   The control columns are not an affine image of any stream window (first search), but control - hip OA is, at 62-draw")
print("   steps straight after the hip OA blocks, with offset and |slope| equal to Table 2's 'Mean Difference' mean and SD.")
print("   The rngdetect screen of the 7 control columns on their own (all generators, 1,105 seeds, ordered / sorted / trend /")
print("   paired) had 0 hits: see screen/asymptomatic_columns.screen.json.")
print("   Direction in the workbook vs Table 2 (control minus hip OA, workbook mean; Table 2 means as printed):")
for c in ASYM_NOT_GENERATED:
    m1, _, m2, _ = MEANSD[c]
    dw = col(AS, c).mean() - col(OA, c).mean()
    print(f"     {c:<30}workbook {dw:+7.2f}   Table 2 {m2 - m1:+7.2f}   {'same direction' if dw * (m2 - m1) > 0 else 'OPPOSITE direction'}")
