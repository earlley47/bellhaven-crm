"""python pipeline.py check  - read-only: test the token and field names, save a copy of the CRM
python pipeline.py run    - scrape, match and queue proposals for review (never writes to the CRM)"""
import json
import sys
from collections import Counter
from config import DATA, FIELDS, OPERATOR
from crm import CRM
from matcher import build, parent_of
from scraper import scrape
from store import Store


def check():
    crm = CRM()
    raw, contacts = crm.raw_accounts(), crm.contacts()
    DATA.mkdir(exist_ok=True)
    (DATA / "snapshot.json").write_text(json.dumps({"accounts": raw, "contacts": contacts}, indent=1), encoding="utf-8")
    print(f"Connected. {len(raw)} accounts and {len(contacts)} contacts saved to data/snapshot.json")
    missing = [f for f in FIELDS.values() if f not in raw[0]]
    if missing:
        sys.exit(f"STOP: fields not found: {missing}\nThe API uses: {sorted(raw[0])}")
    parent_of(crm.accounts(), OPERATOR)
    print("All field names match. Next: python pipeline.py run")


def run():
    crm = CRM()
    locations, accounts = scrape(), crm.accounts()
    if not accounts or "name" not in accounts[0] or not accounts[0]["name"]:
        sys.exit("The CRM fields look wrong. Run: python pipeline.py check")
    proposals, confident = build(locations, accounts, crm.contacts())
    added = Store().sync(proposals, confident, {"locations": len(locations), "accounts": len(accounts)})
    print(f"{len(locations)} locations, {len(accounts)} accounts, {len(confident)} already correct")
    for kind, n in Counter(p["kind"] for p in proposals).items():
        print(f"  {n:>2}  {kind}")
    print(f"{added} new for review. Next: python app.py")


if __name__ == "__main__":
    {"check": check, "run": run}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
