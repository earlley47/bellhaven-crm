"""Remembers proposals and decisions between runs (SQLite, in data/)."""
import json
import sqlite3
from datetime import datetime, timezone
from config import DATA


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self, path=None):
        if path is None:
            DATA.mkdir(exist_ok=True)
            path = DATA / "review.db"
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS proposals(
              id INTEGER PRIMARY KEY, key TEXT UNIQUE, body TEXT, state TEXT DEFAULT 'pending',
              first_seen TEXT, decided_at TEXT, reason TEXT, error TEXT, created_id TEXT);
            CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, at TEXT, summary TEXT, confident TEXT);""")

    def sync(self, proposals, confident, summary):
        """Add new proposals, refresh pending ones, drop pending ones that no longer apply.
        Decided items are never touched, so they are never proposed again."""
        keys, added = [p["key"] for p in proposals], 0
        with self.db:
            for p in proposals:
                row = self.db.execute("SELECT state FROM proposals WHERE key=?", (p["key"],)).fetchone()
                if row is None or row["state"] == "withdrawn":
                    added += 1
                    self.db.execute("INSERT INTO proposals(key,body,first_seen) VALUES(?,?,?) ON CONFLICT(key) "
                                    "DO UPDATE SET body=excluded.body,state='pending'", (p["key"], json.dumps(p), now()))
                elif row["state"] == "pending":
                    self.db.execute("UPDATE proposals SET body=? WHERE key=?", (json.dumps(p), p["key"]))
            for row in self.db.execute("SELECT id,key,created_id FROM proposals WHERE state='pending'").fetchall():
                # created_id set = half-finished ownership change; keep it so it can be completed
                if row["key"] not in keys and not row["created_id"]:
                    self.db.execute("UPDATE proposals SET state='withdrawn' WHERE id=?", (row["id"],))
            self.db.execute("INSERT INTO runs(at,summary,confident) VALUES(?,?,?)",
                            (now(), json.dumps({**summary, "new": added}), json.dumps(confident)))
        return added

    def list(self, state):
        return [self._row(r) for r in self.db.execute("SELECT * FROM proposals WHERE state=? ORDER BY id", (state,))]

    def get(self, pid):
        r = self.db.execute("SELECT * FROM proposals WHERE id=?", (pid,)).fetchone()
        return self._row(r) if r else None

    def _row(self, r):
        d = dict(r)
        return {**json.loads(d.pop("body")), **d}

    def set(self, pid, **cols):
        with self.db:
            self.db.execute(f"UPDATE proposals SET {','.join(c + '=?' for c in cols)} WHERE id=?",
                            (*cols.values(), pid))

    def last_run(self):
        r = self.db.execute("SELECT * FROM runs ORDER BY id DESC LIMIT 1").fetchone()
        return {"at": r["at"], **json.loads(r["summary"]), "confident": json.loads(r["confident"])} if r else None
