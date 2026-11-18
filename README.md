# Reproducing data in "Balancing act: Unraveling the link between muscle strength, proprioception, and stability in unilateral hip osteoarthritis" with a random number generator

**Summary**

- All **1,240** numeric cells of the paper's S1 Raw data (62 "Unilateral Hip OA" rows, then 62 "Asymptomatic" rows) are reproduced by one seed-0 stream of NumPy's legacy generator: 13 columns of `np.random.normal(mean, sd, 62)` draws (806 cells), and 7 control columns (434 cells) built as the hip OA value of the same row plus or minus a further draw.
- The 20 `(mean, sd)` pairs are printed in the paper's Tables 1 and 2 (13 group "Mean ± SD" pairs and 7 "Mean Difference" pairs). The workbook's own means and SDs equal none of the 20 group pairs the tables print.
- The paper presents the workbook as the raw data of recruited participants and never mentions simulation.
- None of Table 3's 10 correlations holds in the workbook (largest |r| 0.24, none significant; printed 0.36 to 0.49).

## Paper

Alkhamis B. A., Reddy R. S., Alahmari K. A., Alshahrani M. S., Koura G. M., Ali O. I., Mukherjee D., Elrefaey B. H. "Balancing act: Unraveling the link between muscle strength, proprioception, and stability in unilateral hip osteoarthritis." *PLOS ONE* 2024; 19(2): e0298625, published 16 February 2024. [doi:10.1371/journal.pone.0298625](https://doi.org/10.1371/journal.pone.0298625) · [Europe PMC](https://europepmc.org/article/PMC/PMC10871501).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The only data file is **S1 Raw data (XLSX)** (`pone.0298625.s001.xlsx`, sheet `Sheet1`, transcribed in `s001_raw_data.csv`), with no further caption. Its 14 columns hold age, gender, BMI, VAS pain, HOOS, three hip strengths, two joint reposition sense (JRS) errors, Berg Balance Scale (BBS) and Timed Up and Go (TUG); VAS and HOOS are empty for controls.

What the paper says about the participants and data:
- Methods 2.2: "A total of 122 participants were recruited for this study." and "Two groups were formed: individuals diagnosed with unilateral hip osteoarthritis (n = 56) and asymptomatic individuals (n = 56)" (Abstract agrees; the sample size calculation gives 112).
- Results: "comprising 62 individuals each" (Table 1).
- Data Availability: "All relevant data are within the manuscript and its Supporting Information files."
- "Simulated", "synthetic" and "seed" do not occur. "Random" occurs only in a coin toss for the order of JRS testing (2.5) and in reference titles.

## Finding

```python
import numpy as np
np.random.seed(0)
N = 62                                                    # participants per group
np.random.normal(size=372)                                # positions 0-371: not in the workbook
# Table 1: columns drawn directly as normal(mean, sd, 62)
age_oa  = np.random.normal(68.1, 4.5, N)                 # Age, hip OA (372-433)
bmi_oa  = np.random.normal(26.4, 3.3, N)                 # BMI, hip OA (434-495)
vas_oa  = np.random.normal(54.76, 11.18, N)              # VAS pain score, hip OA (496-557)
hoos_oa = np.random.normal(60.8, 9.7, N)                 # HOOS, hip OA (558-619)
age_ctl = np.random.normal(65.7, 3.9, N)                 # Age, asymptomatic (620-681)
bmi_ctl = np.random.normal(25.8, 3.1, N)                 # BMI, asymptomatic (682-743)
np.random.normal(size=1736)                               # positions 744-2479: not in the workbook
# Table 2, hip OA column
flex_oa = np.random.normal(11.68, 2.98, N)               # Hip Flexors Strength (2480-2541)
ext_oa  = np.random.normal(10.24, 3.22, N)               # Hip Extensors Strength (2542-2603)
abd_oa  = np.random.normal(9.34, 3.98, N)                # Hip Abductors Strength (2604-2665)
jrsf_oa = np.random.normal(4.96, 1.09, N)                # Hip JRS in Flexion (2666-2727)
jrsa_oa = np.random.normal(5.67, 1.88, N)                # Hip JRS in Abduction (2728-2789)
bbs_oa  = np.random.normal(39.43, 6.34, N)               # BBS Score (2790-2851)
tug_oa  = np.random.normal(10.98, 3.34, N)               # TUG Score (2852-2913)
# Table 2, asymptomatic column = hip OA value of the same row +/- a "Mean Difference" draw
flex_ctl = flex_oa + np.random.normal(4.25, 0.12, N)     # Hip Flexors Strength (2914-2975)
ext_ctl  = ext_oa  + np.random.normal(3.11, 0.11, N)     # Hip Extensors Strength (2976-3037)
abd_ctl  = abd_oa  + np.random.normal(3.98, 0.09, N)     # Hip Abductors Strength (3038-3099)
jrsf_ctl = jrsf_oa - np.random.normal(2.97, 0.98, N)     # Hip JRS in Flexion (3100-3161)
jrsa_ctl = jrsa_oa - np.random.normal(2.89, 1.08, N)     # Hip JRS in Abduction (3162-3223)
bbs_ctl  = bbs_oa  - np.random.normal(11.34, 3.01, N)    # BBS Score (3224-3285)
tug_ctl  = tug_oa  - np.random.normal(3.34, 0.98, N)     # TUG Score (3286-3347)
columns = {                                               # sheet columns, hip OA rows then asymptomatic rows
    "Age (years)": np.r_[age_oa, age_ctl], "BMI (Kg/m2)": np.r_[bmi_oa, bmi_ctl],
    "VAS pain score (0–100 mm)": vas_oa, "HOOS (0–100 score)": hoos_oa,
    "Hip Flexors Strength (Kgf)": np.r_[flex_oa, flex_ctl], "Hip Extensors Strength (Kgf)": np.r_[ext_oa, ext_ctl],
    "Hip Abductors Strength (Kgf)": np.r_[abd_oa, abd_ctl], "Hip JRS in Flexion (°)": np.r_[jrsf_oa, jrsf_ctl],
    "Hip JRS in Abduction (°)": np.r_[jrsa_oa, jrsa_ctl], "BBS Score": np.r_[bbs_oa, bbs_ctl],
    "TUG Score": np.r_[tug_oa, tug_ctl]}
for name, values in columns.items():
    print(name, np.round(values[:3], 2))
```

- **Directly drawn: 806 of 806 cells.** Age and BMI (both groups), VAS and HOOS (hip OA) and the seven hip OA outcome columns, each `normal(mean, sd, 62)` with the printed mean and SD.
- **Derived: 434 of 434 cells.** Each control strength, JRS, BBS and TUG value is the hip OA value of its row plus (strengths) or minus (the rest) a draw from `normal(m, s)`, m ± s being Table 2's "Mean Difference". Generated or published hip OA values give the same result (`checks.py` check 8: 1.1e-14).
- **Order.** The blocks are consecutive; two gaps hold 34 blocks of 62 that the workbook does not show. Gender takes no draws: rows are sorted (all M, then all F) with Table 1's counts.
- All cells equal the draws to 7e-15 or better (the workbook stores 14 to 16 significant digits).

Run `python replay.py` (NumPy only). It writes `compare.csv`, exits non-zero on any mismatch and ends with

    1240 of 1240 cells reproduced (20 blocks of 62, seed 0, stream positions 372-3347 with one gap inside).

## Published vs generated values

First and last row of each group, to 6 decimals; `compare.csv` has every pair.

<table>
<thead>
<tr><th rowspan="2">sheet row</th><th rowspan="2">Group</th><th colspan="2">Age (years)</th><th colspan="2">BMI (Kg/m2)</th><th colspan="2">Hip Flexors Strength (Kgf)</th><th colspan="2">Hip Abductors Strength (Kgf)</th><th colspan="2">Hip JRS in Flexion (°)</th><th colspan="2">Hip JRS in Abduction (°)</th><th colspan="2">BBS Score</th><th colspan="2">TUG Score</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
</thead>
<tbody>
<tr><td>2</td><td>Unilateral Hip OA</td><td>71.887341</td><td>71.887341</td><td>23.195355</td><td>23.195355</td><td>13.570472</td><td>13.570472</td><td>8.634993</td><td>8.634993</td><td>5.202967</td><td>5.202967</td><td>4.925288</td><td>4.925288</td><td>37.258600</td><td>37.258600</td><td>10.400148</td><td>10.400148</td></tr>
<tr><td>63</td><td>Unilateral Hip OA</td><td>69.345924</td><td>69.345924</td><td>26.156049</td><td>26.156049</td><td>11.624074</td><td>11.624074</td><td>11.152572</td><td>11.152572</td><td>2.602224</td><td>2.602224</td><td>8.625981</td><td>8.625981</td><td>39.227684</td><td>39.227684</td><td>15.187984</td><td>15.187984</td></tr>
<tr><td>64</td><td>Asymptomatic</td><td>68.338197</td><td>68.338197</td><td>28.141727</td><td>28.141727</td><td>17.849392</td><td>17.849392</td><td>12.499721</td><td>12.499721</td><td>1.138317</td><td>1.138317</td><td>3.833162</td><td>3.833162</td><td>27.776800</td><td>27.776800</td><td>8.169057</td><td>8.169057</td></tr>
<tr><td>125</td><td>Asymptomatic</td><td>70.085235</td><td>70.085235</td><td>25.387736</td><td>25.387736</td><td>16.107566</td><td>16.107566</td><td>15.053684</td><td>15.053684</td><td>-1.616448</td><td>-1.616448</td><td>7.423382</td><td>7.423382</td><td>23.188777</td><td>23.188777</td><td>11.428257</td><td>11.428257</td></tr>
</tbody>
</table>

## Supporting observations (`python checks.py`)

1. (check 1) **Tables 1 and 2 print generator parameters, not the workbook's statistics.** 0 of 20 printed group pairs equal the workbook's own mean (SD). Control JRS in flexion: 2.45 ± 0.23 printed, 1.82 ± 1.44 in the workbook; control BBS: 52.3 ± 3.56 against 27.17 ± 6.73.
2. (check 8) **The control columns follow the hip OA columns row by row.** Across the 62 rows the correlation of control with hip OA is 0.999, 1.000 and 1.000 for the three strengths and 0.74 to 0.96 for the rest, though the groups are different people.
3. (check 3) **Table 2's mean differences are not the differences of its means.** All 7 differ from the difference of the printed group means by 0.22 to 1.53 (flexors: 4.25 against 15.47 − 11.68 = 3.79), but are close to the workbook's row-wise differences.
4. (check 3) **Printed p-values and effect sizes follow neither the table nor the workbook.** For the strengths the printed p is 0.001 to 0.003; Welch tests give 1.5e-10 to 8.7e-06 from the table's means and SDs (n = 62), and 1.1e-13 to 4.5e-07 from the workbook. Printed Cohen's d (0.58 to 0.89) is 0.84 to 3.19 from the table's values.
5. (check 4) **Table 3's correlations are absent.** In the hip OA rows 0 of 10 are significant and 4 of 10 have the printed sign; of 55 column pairs, 2 have p < 0.05.
6. (check 8) **BBS direction.** Table 2 prints control BBS above hip OA (52.3 against 39.43); in the workbook it is lower by 11.82.
7. (check 5) **Values outside the paper's definitions.** JRS is "the absolute difference, measured in degrees", yet 6 of 62 control flexion and 5 of 62 abduction errors are negative, as is 1 control TUG time. BBS (14 tasks each "scored on a five-point ordinal scale") has 0 whole-number totals in 124. 3 of 62 hip OA ages exceed the inclusion limit of 75.

## Not explained

- **Stream positions 0-371 and 744-2479** hold 6 and 28 blocks of 62 that no workbook column reproduces (check 7); perhaps columns drawn and not used.
- **Table 2's control means and SDs** are not parameters of any block; some sit near the workbook's (flexors 15.47 against 16.01), others far (BBS).
- **Table 2's CIs, p-values and effect sizes, and Table 3.** Not reproduced from the table's values or the workbook (observations 4 and 5).
- **Age and BMI of the controls** are drawn directly, the other control columns as differences from hip OA; why is unknown.

## Open checks

- Whether an earlier version of the data exists (thesis, preprint, device exports) was not searched for.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Related reproductions

No repo on GitHub shares an author. Sixteen other flagged papers do (all with a King Khalid University affiliation), each with a NumPy legacy normal stream (seed 0 in four, 42 in twelve).

- Related flagged paper (repo `J-Orthop-Surg-Res-2025-PMC11829552-10.1186--s13018-025-05572-y-ra-cervical-proprioception`, local only): Alkhamis BA et al., *J Orthop Surg Res* 2025; 20: 169; shared authors Alkhamis, Alahmari, Koura, Elrefaey, Reddy.
- Related flagged paper (repo `J-Orthop-Surg-Res-2025-PMC11907991-10.1186--s13018-025-05683-6-hypermobility-lumbar-proprioception`, local only): ALMohiza MA et al., *J Orthop Surg Res* 2025; 20: 285; shared authors Reddy.
- Related flagged paper (repo `J-Orthop-Surg-Res-2025-PMC12254988-10.1186--s13018-025-06054-x-acl-physical-therapy`, local only): Alqahtani TA et al., *J Orthop Surg Res* 2025; 20: 644; shared authors Reddy.
- Related flagged paper (no reproduction repo yet): Anand S et al., *PLOS One* 2025; 20(6): e0323457; shared authors Mukherjee, Koura, Reddy.
- Related flagged paper (no reproduction repo yet): Kandakurti PK et al., *Front Bioeng Biotechnol* 2025; 13: 1622679; shared authors Reddy, Alkhamis, Koura, Mukherjee.
- Related flagged paper (repo `Frontiers-in-Medicine-2026-PMC13066311-10.3389--fmed.2026.1760680-tka-asymmetry-raw-data`, local only): Koura GM et al., *Front Med* 2026; 13: 1760680; shared authors Koura, Reddy.
- Related flagged paper (no reproduction repo yet): Kardm SM et al., *Front Aging Neurosci* 2025; 17: 1615399; shared authors Alkhamis, Reddy.
- Related flagged paper (no reproduction repo yet): Alshahrani MS et al., *Front Aging Neurosci* 2025; 17: 1656854; shared authors Alshahrani, Reddy.
- Related flagged paper (no reproduction repo yet): Alahmari KA et al., *Front Neurol* 2025; 16: 1524324; shared authors Alahmari.
- Related flagged paper (repo `Frontiers-in-Neurology-2025-PMC12133549-10.3389--fneur.2025.1601778-tdcs-parkinsonism`, local only): Reddy RS et al., *Front Neurol* 2025; 16: 1601778; shared authors Reddy.
- Related flagged paper (no reproduction repo yet): Koura G et al., *Front Pediatr* 2025; 13: 1595125; shared authors Koura, Reddy, Alshahrani.
- Related flagged paper (no reproduction repo yet): Alkhamis BA et al., *Front Psychiatry* 2025; 16: 1610894; shared authors Alkhamis, Elrefaey, Alahmari, Alshahrani, Koura, Mukherjee, Reddy.
- Related flagged paper (no reproduction repo yet): Reddy RS et al., *Front Public Health* 2024; 12: 1415882; shared authors Reddy, Alahmari, Alshahrani, Alkhamis, Elrefaey, Koura, Mukherjee.
- Related flagged paper (repo `Frontiers-in-Public-Health-2025-PMC11782224-10.3389--fpubh.2025.1497079-clbp-posture-demographics`, local only): Alshahrani A et al., *Front Public Health* 2025; 13: 1497079; shared authors Reddy.
- Related flagged paper (no reproduction repo yet): Reddy RS et al., *PeerJ* 2024; 12: e17630; shared authors Reddy, Alshahrani, Alkhamis, Koura, Mukherjee.
- Related flagged paper (no reproduction repo yet): Reddy RS et al., *PeerJ* 2025; 13: e20372; shared authors Reddy, Alshahrani, Alkhamis, Koura, Mukherjee.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

## Technical notes

- NumPy's legacy `RandomState`, seed 0; `normal(mean, sd)` is `mean + sd * z`, with `z` from the polar method. Stream positions count standard-normal values; every block starts at an even position.
- `screen/`: the `rngdetect` screen of the 7 control columns alone found 0 hits, since only their difference from the hip OA column is an affine image of the stream (check 8).

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0298625.s001.xlsx [Sheet1], column 'Age (years)' | `np.random.seed(0)`, then `np.random.normal(68.1, 4.5, 434)` | — | 372–433 | 62 of 62 |
| F1B2 | pone.0298625.s001.xlsx [Sheet1], column 'Age (years)' | `np.random.seed(0)`, then `np.random.normal(65.7, 3.9, 682)` | — | 620–681 | 62 of 62 |
| F1B3 | pone.0298625.s001.xlsx [Sheet1], column 'BMI (Kg/m2)' | `np.random.seed(0)`, then `np.random.normal(26.4, 3.3, 496)` | — | 434–495 | 62 of 62 |
| F1B4 | pone.0298625.s001.xlsx [Sheet1], column 'BMI (Kg/m2)' | `np.random.seed(0)`, then `np.random.normal(25.8, 3.1, 744)` | — | 682–743 | 62 of 62 |
| F1B5 | pone.0298625.s001.xlsx [Sheet1], column 'VAS pain score (0–100 mm)' | `np.random.seed(0)`, then `np.random.normal(54.76, 11.18, 558)` | — | 496–557 | 62 of 62 |
| F1B6 | pone.0298625.s001.xlsx [Sheet1], column 'HOOS (0–100 score)' | `np.random.seed(0)`, then `np.random.normal(60.8, 9.7, 620)` | — | 558–619 | 62 of 62 |
| F1B7 | pone.0298625.s001.xlsx [Sheet1], column 'Hip Flexors Strength (Kgf)' | `np.random.seed(0)`, then `np.random.normal(11.68, 2.98, 2542)` | — | 2480–2541 | 62 of 62 |
| F1B8 | pone.0298625.s001.xlsx [Sheet1], column 'Hip Extensors Strength (Kgf)' | `np.random.seed(0)`, then `np.random.normal(10.24, 3.22, 2604)` | — | 2542–2603 | 62 of 62 |
| F1B9 | pone.0298625.s001.xlsx [Sheet1], column 'Hip Abductors Strength (Kgf)' | `np.random.seed(0)`, then `np.random.normal(9.34, 3.98, 2666)` | — | 2604–2665 | 62 of 62 |
| F1B10 | pone.0298625.s001.xlsx [Sheet1], column 'Hip JRS in Flexion (°)' | `np.random.seed(0)`, then `np.random.normal(4.96, 1.09, 2728)` | — | 2666–2727 | 62 of 62 |
| F1B11 | pone.0298625.s001.xlsx [Sheet1], column 'Hip JRS in Abduction (°)' | `np.random.seed(0)`, then `np.random.normal(5.67, 1.88, 2790)` | — | 2728–2789 | 62 of 62 |
| F1B12 | pone.0298625.s001.xlsx [Sheet1], column 'BBS Score' | `np.random.seed(0)`, then `np.random.normal(39.43, 6.34, 2852)` | — | 2790–2851 | 62 of 62 |
| F1B13 | pone.0298625.s001.xlsx [Sheet1], column 'TUG Score' | `np.random.seed(0)`, then `np.random.normal(10.98, 3.34, 2914)` | — | 2852–2913 | 62 of 62 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `s001_raw_data.csv` | S1 Raw data as published (124 rows) |
| `replay.py` | regenerates the 1,240 cells (NumPy only) and writes `compare.csv` |
| `compare.csv` | published, generated and diff for every reproduced cell |
| `checks.py` | the supporting observations (numpy, scipy; openpyxl optional) |
| `screen/` | `rngdetect` screen of the 7 control columns |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | the original workbook; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "This research was funded by King Khalid University, grant number: GRP/193/44."
