"""Review app. Start with: python app.py, then open http://127.0.0.1:5000"""
import secrets
from flask import Flask, abort, redirect, render_template, request
from apply import apply
from crm import CRM
from store import Store, now

app = Flask(__name__)
FORM_KEY = secrets.token_hex(16)  # stops other websites from submitting decisions to this app
LABELS = {"parent_id": "Parent", "duplicate_of": "Duplicate of", "chow": "CHOW current account",
          "care_type": "Care type", "zip": "Zip"}


@app.get("/")
def index():
    store, state = Store(), request.args.get("state", "pending")
    if state not in ("pending", "approved", "rejected"):
        abort(404)
    counts = {s: len(store.list(s)) for s in ("pending", "approved", "rejected")}
    return render_template("index.html", items=store.list(state), state=state, counts=counts,
                           run=store.last_run(), labels=LABELS, form_key=FORM_KEY)


@app.post("/decide/<int:pid>")
def decide(pid):
    if request.form.get("form_key") != FORM_KEY:
        abort(403)
    store = Store()
    p = store.get(pid) or abort(404)
    if p["state"] == "pending":
        if request.form["action"] == "approve":
            try:
                apply(p, CRM(), store)
            except Exception as e:  # show the reviewer what happened; the item stays pending
                store.set(pid, error=str(e))
        elif request.form["action"] == "reject" and not p["created_id"]:
            store.set(pid, state="rejected", decided_at=now(), reason=request.form.get("reason", ""), error=None)
    return redirect("/")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
