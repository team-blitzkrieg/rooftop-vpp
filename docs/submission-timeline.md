# Submission timeline: Fri 11 Dec to Tue 29 Dec 2026

Owners: Mithil (now doing Tatiana's share as well) and Senesh (active). Written Fri 11 Dec 2026.
Submission window: 22-31 Dec. **We submit Tue 29 Dec.** 30-31 Dec are buffer only.

Changes made 11 Dec:
- All interviews cancelled (utility, government, installers). The paper uses published sources and says so in section 8.
- Tatiana unavailable. Her paper work (section 2 hardware text, block diagram, Edge Unit cost) moves to Mithil. Parts, ordering, bench tests and the real inverter read move to Feb pilot prep.
- The rules page still has no concept-paper format (checked 11 Dec). Work to the strict reading in `challenge-rules.md`: PDF, A4, 5 pages including figures and references, under 4 MB.

## Day by day

| Day | Work | Output (done when) | Task IDs |
|---|---|---|---|
| Fri 11 Dec | Docs reset. Install `lightgbm`, run all tests. | `pytest` passes in full | S1 |
| Sat 12 Dec | (Done 11 Dec) Baseline and LightGBM forecast scores on held-out dates | Score table saved in `forecasting/results/` | S3, S5 |
| Sun 13 Dec | **Senesh:** tariff table as data, every number with source and date. **Mithil:** verify each number against `facts-check.md`. | `scheduler/tariffs.yaml` | R4 |
| Mon 14 Dec | **Senesh:** scheduler v0 (use, store, shift, hold) with 5 test cases incl. Net Plus | Tests pass | B2 |
| Tue 15 Dec | **Mithil + Senesh:** re-run the 50-home control result with the scheduler. **Gate 3.** | New table and chart in `grid-sim/results/` | B3 |
| Wed 16 Dec | **Senesh:** sections 3 and 4 (AI, data). **Mithil:** sections 1, 2, 5, 6, 7, 8 drafted 11 Dec; review them. | Text in `Concept-Paper.md` | W2, W3 |
| Thu 17 Dec | **Senesh:** savings report and one app screen for Figure 3. **Mithil:** tighten 2, 5, 7 | Text in `Concept-Paper.md` | W3, W4 |
| Fri 18 Dec | **Mithil:** write out references [1]-[22], generative-AI disclosure. Re-check rates (D5 re-check date). | Every section has text | W2, D5 |
| Sat 19 Dec | **Mithil:** figures 1 (block diagram) and 2 (control chart). **Senesh:** figure 3 (one app screen). | 3 figures placed | W5 |
| Sun 20 Dec | Cut to 5 pages. Export a first PDF. | PDF at 5 pages or less | W9 |
| Mon 21 Dec | Number check: every number has a source or a file | Table at the end of the paper draft | W6 |
| Tue 22 Dec | **Full draft to the mentor (message 10 to mentor only). Gate 4.** Check the rules page again. | Email sent | W7 |
| Wed 23 - Sun 27 Dec | Fix mentor comments as they arrive. Record a short demo video if time allows. | Comment list cleared | W8 |
| Mon 28 Dec | Final read-aloud pass, format check against the rules, final PDF | PDF passes the checklist | W9 |
| **Tue 29 Dec** | **Submit** from the registered leader email. Save the confirmation. **Gate 5.** | Confirmation saved | W10 |
| Wed 30 - Thu 31 Dec | Buffer only | | |

## Cut list if behind (drop in this order)

1. Demo video.
2. LightGBM score (keep the baseline score).
3. Scheduler re-run (keep the stand-in export-limit result already in `grid-sim/results/`).
4. App screen figure (keep 2 figures).

**Never cut:** the 50-home result, the number check, the mentor draft, the submission.
