# Bellhaven CRM reconciliation

Compares Bellhaven's website with the CRM, proposes corrections, and writes only what a reviewer approves.

## Run it
Needs Python 3.10 or newer.

    pip install -r requirements.txt
    copy .env.example .env        (Mac/Linux: cp) then paste your token into .env
    python pipeline.py check      read-only: tests the token and field names
    python pipeline.py run        queues proposals, writes nothing to the CRM
    python app.py                 review at http://127.0.0.1:5000

Tests: `python -m unittest discover tests`

## How it fits together
| File | Job |
|---|---|
| `scraper.py` | Reads the directory and the home page. Stops if it finds fewer communities than the site states |
| `matcher.py` | Matches, classifies, applies the billing rule. Read-only |
| `store.py` | Remembers proposals and decisions (SQLite) |
| `app.py` | Review page |
| `apply.py` | The only code that writes to the CRM. Re-checks the live account first |
| `schedule/crontab.txt` | Daily schedule |

## Matching rules
1. **Address first.** Streets are normalised (Road/Rd, Northwest/NW). The street must match, plus either the town or the zip, so one bad zip cannot hide a match.
2. **Then name and town**, for accounts with a PO box. A shared name in another town is never a match.
3. **Several accounts at one address:** keep the one with the most evidence (already under Bellhaven, billing history, phone, administrator). The others are marked as duplicates.
4. **Changing owner:** with revenue history and unpaid AR, the old account keeps its parent and only gets `chow_current_account`. Otherwise it is re-parented.
5. **Not on the website:** linked to the new owner if one is found at the same address, otherwise marked Needs Review.

## Safe re-runs
Each proposal has a fingerprint of its subject and outcome. Decided fingerprints are never proposed again. If the facts change so that a different correction is needed, that counts as a new proposal.
