"""Small client for the CRM API. Converts between API field names and ours."""
import requests
from config import API_URL, TOKEN, FIELDS


def money(v):
    return float(str(v or 0).replace("$", "").replace(",", ""))


def from_api(raw):
    a = {ours: raw.get(theirs) for ours, theirs in FIELDS.items()}
    a["revenue"], a["ar"] = money(a["revenue"]), money(a["ar"])
    return a


def to_api(changes):
    return {FIELDS[k]: v for k, v in changes.items()}


class CRM:
    def __init__(self):
        if not TOKEN:
            raise SystemExit("No CRM_TOKEN found. Copy .env.example to .env and paste your token in it.")
        self.http = requests.Session()
        self.http.headers["Authorization"] = f"Bearer {TOKEN}"

    def _call(self, method, path, **kw):
        r = self.http.request(method, API_URL + path, timeout=30, **kw)
        if not r.ok:
            raise RuntimeError(f"CRM said {r.status_code} to {method} {path}: {r.text[:300]}")
        return r.json()

    def _all(self, path, key):
        rows, page = {}, 1
        while True:
            body = self._call("GET", path, params={"page": page, "page_size": 50})
            batch = body if isinstance(body, list) else next(
                (v for v in body.values() if isinstance(v, list)), [])
            new = {r[key]: r for r in batch if r[key] not in rows}
            if not new:
                return list(rows.values())
            rows.update(new)
            page += 1

    def raw_accounts(self):
        return self._all("/accounts", FIELDS["id"])

    def accounts(self):
        return [from_api(r) for r in self.raw_accounts()]

    def contacts(self):
        return self._all("/contacts", "contact_id")

    def _one(self, body):
        return from_api(body if FIELDS["id"] in body else next(v for v in body.values() if isinstance(v, dict)))

    def get(self, account_id):
        return self._one(self._call("GET", f"/accounts/{account_id}"))

    def update(self, account_id, changes):
        return self._one(self._call("PATCH", f"/accounts/{account_id}", json=to_api(changes)))

    def create(self, fields):
        return self._one(self._call("POST", "/accounts", json=to_api(fields)))
