"""The only code that writes to the CRM. Called when a reviewer clicks Approve."""
from matcher import must_preserve, same_address, settled
from store import now


class Refused(Exception):
    """The CRM no longer looks the way it did when the change was proposed."""


def apply(p, crm, store):
    if p["state"] != "pending":
        raise Refused("This item was already decided")
    acct = crm.get(p["account_id"]) if p["account_id"] else None

    if acct:
        for field, old in p["before"].items():
            if (acct[field] or None) != (old or None):
                raise Refused(f"{field} changed since this was proposed. Run the pipeline again")
        if "parent_id" in p["changes"] and must_preserve(acct):
            raise Refused("This account now has unpaid billing, so its parent must not change. Run the pipeline again")

    if p["create"]:
        new_id = p["created_id"]
        if not new_id:
            clash = [a for a in crm.accounts() if a["parent_id"] == p["create"]["parent_id"]
                     and not settled(a) and same_address(a, p["create"])]
            if clash:
                raise Refused(f"An account for this address already exists: {clash[0]['id']}")
            new_id = crm.create(p["create"])["id"]
            store.set(p["id"], created_id=new_id)  # saved first, so a retry can't create it twice
        if acct:  # change of ownership: the old account gains the link and nothing else
            crm.update(acct["id"], {"chow": new_id})
    else:
        crm.update(acct["id"], p["changes"])
    store.set(p["id"], state="approved", decided_at=now(), error=None)
