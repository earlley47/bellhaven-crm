"""Compare website locations with CRM accounts and produce proposed changes.
This file only reads and decides. It never writes to the CRM."""
import re
from difflib import SequenceMatcher
from config import OPERATOR, ACQUIRED, CARE_TYPES

ABBREV = {
    "street": "st", "avenue": "ave", "road": "rd", "drive": "dr", "lane": "ln", "boulevard": "blvd",
    "court": "ct", "place": "pl", "pike": "pk", "parkway": "pkwy", "highway": "hwy",
    "north": "n", "south": "s", "east": "e", "west": "w",
    "northwest": "nw", "northeast": "ne", "southwest": "sw", "southeast": "se",
}


def words(s):
    return re.sub(r"[^a-z0-9 ]", " ", (s or "").lower()).split()


def norm_street(s):
    return " ".join(ABBREV.get(w, w) for w in words(s))


def norm_name(s):
    s = " ".join(words((s or "").replace("&", " and ")))
    for a, b in (("health care", "healthcare"), ("centre", "center"), ("rehabilitation", "rehab")):
        s = s.replace(a, b)
    return " ".join(w for w in s.split() if w not in {"the", "of", "at", "and"})


def norm_phone(s):
    return re.sub(r"\D", "", s or "")


def same_town(a, b):
    return (a["city"] or "").lower() == (b["city"] or "").lower() and a["state"] == b["state"]


def same_address(a, b):
    """Same street, and the town or the zip agrees (so one mistyped field can't hide a match)."""
    street = norm_street(a["street"])
    return bool(street) and street == norm_street(b["street"]) and (
        same_town(a, b) or (a["zip"] == b["zip"] and a["state"] == b["state"]))


def same_name(a, b):
    return norm_name(a["name"]) == norm_name(b["name"]) and same_town(a, b)


def must_preserve(acct):
    """Billing SOP: revenue history AND unpaid balance means the parent must not change."""
    return acct["revenue"] > 0 and acct["ar"] > 0


def settled(acct):
    """Already replaced by another account, so it no longer represents the facility."""
    return bool(acct["chow"] or acct["duplicate_of"])


def add_note(acct, text):
    old = (acct["note"] or "").strip()
    return f"{old}\n{text}" if old else text


def parent_of(accounts, operator):
    return next(a for a in accounts if (a["name"] or "").replace("(Parent Account)", "").strip() == operator)


def build(locations, accounts, contacts):
    by_id = {a["id"]: a for a in accounts}
    parent = parent_of(accounts, OPERATOR)
    has_children = {a["parent_id"] for a in accounts}
    live = [a for a in accounts if a["id"] not in has_children and not settled(a)]
    people = {}
    for c in contacts:
        people.setdefault(c.get("account_id"), []).append((c.get("name") or "").lower())

    def pname(a):
        p = by_id.get(a["parent_id"])
        return p["name"].replace("(Parent Account)", "").strip() if p else "no parent"

    def reasons(loc, a):
        out = []
        if same_address(loc, a): out.append(f"Same address: {a['street']}, {a['city']}")
        if same_name(loc, a): out.append("Same name and town")
        if norm_phone(loc["phone"]) and norm_phone(loc["phone"]) == norm_phone(a["phone"]):
            out.append(f"Same phone: {a['phone']}")
        if loc["administrator"] and loc["administrator"].lower() in people.get(a["id"], []):
            out.append(f"Same administrator: {loc['administrator']}")
        return out

    def score(loc, a):
        """Which copy should survive when several accounts are the same facility."""
        r = " ".join(reasons(loc, a))
        return (100 * (a["parent_id"] == parent["id"]) + 30 * (a["revenue"] > 0) + 20 * ("phone" in r)
                + 15 * ("administrator" in r) + 10 * ("Same name" in r)
                + 2 * len(people.get(a["id"], [])) + ACQUIRED.get(pname(a), 0))

    proposals, confident, used = [], [], set()

    def propose(kind, title, why, changes=None, account=None, create=None, link=None,
                confidence="High", loc=None):
        subject = account["id"] if account else loc["slug"]
        # The fingerprint is what "already decided" means: same subject, same outcome.
        outcome = {**(changes or {}), **(create or {}), **({"link": link} if link else {})}
        outcome.pop("note", None)
        proposals.append({
            "key": f"{kind}|{subject}|" + "|".join(f"{k}={outcome[k]}" for k in sorted(outcome)),
            "kind": kind, "title": title, "why": why, "confidence": confidence,
            "account_id": account["id"] if account else None,
            "account_name": account["name"] if account else None,
            "before": {k: account[k] for k in (changes or {})} if account else {},
            "money": {"revenue": account["revenue"], "ar": account["ar"]} if account else None,
            "changes": changes or {}, "create": create, "location": loc,
        })

    def new_account(loc):
        return {"name": loc["name"], "parent_id": parent["id"], "status": "Active",
                "care_type": CARE_TYPES.get(loc["care"][0]) if loc["care"] else None,
                "phone": loc["phone"], "street": loc["street"], "city": loc["city"],
                "state": loc["state"], "zip": loc["zip"]}

    for loc in locations:
        group = [a for a in live if same_address(loc, a) or same_name(loc, a)]
        used |= {a["id"] for a in group}

        if not group:
            why = ["No CRM account has this address, or this name in this town"]
            for a in live:
                close = SequenceMatcher(None, norm_name(loc["name"]), norm_name(a["name"])).ratio() > 0.8
                if a["parent_id"] != parent["id"] and (close or (same_town(loc, a) and
                        set(norm_name(loc["name"]).split()) - {"bellhaven"} & set(norm_name(a["name"]).split()))):
                    why.append(f"Looked at and ruled out: {a['name']} ({pname(a)}), "
                               f"{a['street']}, {a['city']}, {a['state']}")
            propose("Create account", f"{loc['name']} has no CRM account", why, create=new_account(loc), loc=loc)
            continue

        ranked = sorted(group, key=lambda a: (-score(loc, a), a["id"]))
        best, rest = ranked[0], ranked[1:]
        why = reasons(loc, best)
        margin = score(loc, best) - score(loc, rest[0]) if rest else 99
        confidence = "High" if margin >= 10 else "Medium"
        if confidence == "Medium":
            why.append("Judgement call: several accounts share this address and none is clearly the main one. "
                       f"This one was kept because its owner is {pname(best)}")

        if best["parent_id"] != parent["id"] and must_preserve(best):
            propose("Change of ownership", f"{loc['name']}: new account under {OPERATOR}",
                    why + [f"Currently under {pname(best)}, but the website lists it as {OPERATOR}",
                           f"Billing rule applies: ${best['revenue']:,.0f} revenue and ${best['ar']:,.0f} unpaid, "
                           "so the old account keeps its parent and only gains a link to the new one"],
                    account=best, create=new_account(loc), confidence=confidence, loc=loc)
        else:
            changes = {}
            if best["parent_id"] != parent["id"]:
                changes["parent_id"] = parent["id"]
                why.append(f"Currently under {pname(best)}. Safe to move: ${best['revenue']:,.0f} revenue, "
                           f"${best['ar']:,.0f} unpaid")
            spelling = norm_name(best["name"]) == norm_name(loc["name"])
            if best["name"] != loc["name"]:
                changes["name"] = loc["name"]
                why.append("Spelling difference only, optional" if spelling else "The CRM still has an old name")
            if best["zip"] != loc["zip"]:
                changes["zip"] = loc["zip"]
                why.append(f"Zip differs from the website: {best['zip']} vs {loc['zip']}")
            if changes:
                kind = ("Move to Bellhaven" if "parent_id" in changes else
                        "Fix zip" if "zip" in changes else "Spelling only" if spelling else "Rename")
                propose(kind, loc["name"], why, changes, best, confidence=confidence, loc=loc)
            else:
                confident.append({"location": loc["name"], "account": best["name"],
                                  "account_id": best["id"], "why": reasons(loc, best)})

        for a in rest:
            if a["parent_id"] != parent["id"] and must_preserve(a):
                propose("Link old account", f"{a['name']} is now {loc['name']}",
                        reasons(loc, a) + ["Has unpaid billing, so it is linked and otherwise left alone"],
                        {"chow": best["id"]}, a, loc=loc)
            else:
                propose("Duplicate", f"{a['name']} duplicates {best['name']}",
                        reasons(loc, a) + [f"Keeping {best['name']} ({best['id']}, under {pname(best)}): "
                                           + "; ".join(reasons(loc, best))],
                        {"duplicate_of": best["id"], "status": "Inactive",
                         "note": add_note(a, f"Duplicate of {best['id']}: same facility at {loc['street']}, {loc['city']}.")},
                        a, confidence=confidence, loc=loc)

    # Accounts under Bellhaven that the website no longer lists
    for a in live:
        if a["parent_id"] != parent["id"] or a["id"] in used or a["status"] != "Active":
            continue
        why = ["Under Bellhaven in the CRM, but not on the website"]
        other = next((b for b in live if b["id"] != a["id"] and b["parent_id"] not in (None, "", parent["id"])
                      and same_address(a, b)), None)
        if other:
            why.append(f"{other['name']} (under {pname(other)}) is at the same address, so it appears to have been sold")
        if other and must_preserve(a):
            propose("Link old account", f"{a['name']} was sold to {pname(other)}",
                    why + [f"Billing rule applies: ${a['revenue']:,.0f} revenue and ${a['ar']:,.0f} unpaid, so it "
                           "keeps its parent. The new owner's account already exists, so no new one is needed"],
                    {"chow": other["id"]}, a)
        elif other:
            propose("Duplicate", f"{a['name']} was replaced by {other['name']}", why,
                    {"duplicate_of": other["id"], "status": "Inactive",
                     "note": add_note(a, f"Now operated by {pname(other)}; see {other['id']}.")}, a)
        else:
            propose("Not on website", f"{a['name']}: check whether it closed or was sold",
                    why + ["Nothing shows who owns it now, so it is flagged and its parent is left alone"],
                    {"status": "Needs Review",
                     "note": add_note(a, "No longer listed on the Bellhaven website. Confirm whether it closed or was sold.")},
                    a, confidence="Medium")
    return proposals, confident
