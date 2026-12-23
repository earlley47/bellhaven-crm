"""Run with: python -m unittest discover tests"""
import sys, unittest
from collections import Counter
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from apply import Refused, apply
from data import FakeCRM, load
from matcher import build
from scraper import ScrapeError, scrape
from store import Store


class Flow(unittest.TestCase):
    def setUp(self):
        self.locs, accts, self.contacts = load()
        self.crm, self.store = FakeCRM(accts), Store(":memory:")
        self.run_pipeline()

    def run_pipeline(self):
        self.props, self.ok = build(self.locs, self.crm.accounts(), self.contacts)
        return self.store.sync(self.props, self.ok, {})

    def named(self, n): return [a for a in self.crm.accounts() if a["name"] == n]
    def pending(self, text): return next(p for p in self.store.list("pending") if text in p["title"])
    def approve_all(self):
        for p in self.store.list("pending"): apply(p, self.crm, self.store)

    def test_counts(self):
        self.assertEqual(Counter(p["kind"] for p in self.props), {
            "Move to Bellhaven": 4, "Change of ownership": 2, "Link old account": 1, "Rename": 3, "Fix zip": 1,
            "Create account": 4, "Duplicate": 7, "Not on website": 2, "Spelling only": 4})

    def test_lookalikes_are_not_matched(self):
        created = {p["location"]["name"] for p in self.props if p["kind"] == "Create account"}
        self.assertEqual(created, {"Amberly Manor", "Bellhaven at Union Square", "Bellhaven of Carlisle", "Bellhaven of Batavia"})
        touched = {p["account_name"] for p in self.props}
        self.assertFalse(touched & {"Amberly Manor", "Union Square Senior Living", "Maplewood Senior Care Center"})

    def test_billing_rule(self):
        before = self.named("Bellhaven of Tiffin")[0]
        apply(self.pending("Tiffin"), self.crm, self.store)
        old, new = self.named("Bellhaven of Tiffin")
        self.assertEqual({k for k in old if old[k] != before[k]}, {"chow"})
        self.assertEqual(old["chow"], new["id"])
        self.assertEqual(new["parent_id"], "P-Bellhaven Senior Living")

    def test_sandusky_links_to_existing_owner(self):
        apply(self.pending("Sandusky"), self.crm, self.store)
        self.assertEqual(self.crm.writes, [(self.named("Bellhaven of Sandusky")[0]["id"],
                                            {"chow": self.named("Millstone Care of Sandusky")[0]["id"]})])

    def test_second_run_proposes_nothing(self):
        self.store.set(self.pending("Sycamore")["id"], state="rejected")
        self.approve_all()
        writes = len(self.crm.writes)
        self.assertEqual(self.run_pipeline(), 0)
        self.assertEqual(self.store.list("pending"), [])
        self.assertEqual(len(self.crm.writes), writes)
        # Independently of remembered decisions, the CRM itself is now clean except the rejected item
        self.assertEqual([p["title"] for p in self.props], ["Bellhaven at Sycamore Ridge"])

    def test_end_state_has_one_live_account_per_location(self):
        self.approve_all()
        live = [a for a in self.crm.accounts() if a["parent_id"] == "P-Bellhaven Senior Living"
                and a["status"] == "Active" and not a["chow"]]
        self.assertEqual(sorted(a["name"] for a in live), sorted(l["name"] for l in self.locs))

    def test_refuses_if_balance_appears_after_proposal(self):
        self.crm.rows[self.named("Bellhaven Crossings of Lima")[0]["id"]]["ar"] = 10.0
        with self.assertRaises(Refused): apply(self.pending("Lima"), self.crm, self.store)
        self.assertEqual(self.crm.writes, [])

    def test_interrupted_ownership_change_does_not_create_twice(self):
        real, self.crm.update = self.crm.update, lambda *a: 1 / 0
        with self.assertRaises(ZeroDivisionError): apply(self.pending("Marietta"), self.crm, self.store)
        self.crm.update = real
        self.run_pipeline()
        apply(self.pending("Marietta"), self.crm, self.store)
        self.assertEqual(len(self.named("Bellhaven of Marietta")), 2)


class Scraping(unittest.TestCase):
    detail = ('<h1>X</h1><dl class="detail"><dt>Address</dt><dd>1 Main St<br>Lima, OH 45801</dd>'
              '<dt>Care Offerings</dt><dd><span class="badge">Assisted Living</span></dd></dl>')

    def site(self, stated):
        return {"/communities?page=1": f'<p>Page 1 of 2 · {stated} communities listed</p><a href="/communities/a">A</a>',
                "/communities?page=2": f'<p>Page 2 of 2 · {stated} communities listed</p><a href="/communities/b">B</a>',
                "/": '<a href="/communities/new">N</a>', **{f"/communities/{s}": self.detail for s in ("a", "b", "new")}}.get

    def test_home_page_location_is_included(self):
        got = scrape(self.site(2))
        self.assertEqual([(l["slug"], l["in_directory"]) for l in got], [("a", True), ("b", True), ("new", False)])
        self.assertEqual((got[0]["street"], got[0]["city"], got[0]["zip"]), ("1 Main St", "Lima", "45801"))

    def test_incomplete_scrape_stops(self):
        with self.assertRaises(ScrapeError): scrape(self.site(3))


if __name__ == "__main__":
    unittest.main()
