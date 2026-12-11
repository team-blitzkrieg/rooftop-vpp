# Docs

Owner: Mithil Rajapakse (team lead). Tatiana Armstrong and Senesh Fernando write with him.

## Purpose

Documents for the AIconomy challenge, and for anyone reviewing the project later.

## Contents

Start here: **`project-pipeline.md`**. It lists what to do, when, who does it, and the criteria for each gate.

| File | What it is |
|---|---|
| `proposal.pdf` | The one-page proposal. Personal contact details have been removed from this copy. |
| `project-pipeline.md` | Tasks, dates, owners and "done when" criteria up to the 31 December concept paper |
| `scope-decision.md` | What the system does in homes vs on the lab rig. Recommendation and decision record. |
| `ui-ux-changes.md` | Every change needed to the household and technician app screens |
| `edge-unit-plan-for-tatiana.md` | Edge Unit parts, cost tiers, design rules and Tatiana's to-do list |
| `interview-script.md` | The 10-question script for the utility and installer interviews |
| `inverter-landscape-sri-lanka.md` | What is known about inverters in Sri Lanka, and what is not |
| `messages-to-send.md` | Ten drafted messages (pilot owner, team, mentor, organisers, utility, installers, data request) with a send tracker |
| `challenge-rules.md` | What the concept paper must meet, and what the organisers have not published yet |
| `facts-check.md` | Scheme rule, feed-in rates and the national solar number, checked against primary sources |
| `paper-outline.md` | Concept paper outline: sections, owners, page budget, which result goes where |
| `parked-for-later.md` | The prediction model notes and other later tasks |
| `submission-timeline.md` | Day-by-day plan from 11 Dec to submission on Tue 29 Dec |

Still to come:
- The concept paper, due 31 December.
- Interviews were cancelled on 11 Dec 2026. Kept for the Feb 2027 pilot.

## Keeping status in sync

`status.json` is the source of truth for task status. Change it with `python docs/sync_status.py --set ID STATUS "note"`. The script updates `project-pipeline.md` and `pipeline-chart.html`. Run `--check` to find drift. The rules for the other files are in `E:\AIconomy\CLAUDE.md`.
