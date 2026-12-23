"""Collect every Bellhaven location from the public website."""
import re
import requests
from bs4 import BeautifulSoup
from config import SITE_URL


class ScrapeError(Exception):
    pass


def _get(path):
    r = requests.get(SITE_URL + path, timeout=30)
    r.raise_for_status()
    return r.text


def links(html):
    return {a["href"] for a in BeautifulSoup(html, "html.parser").select('a[href^="/communities/"]')}


def parse_detail(html, slug):
    soup = BeautifulSoup(html, "html.parser")
    fields = {dt.get_text(strip=True): dt.find_next_sibling("dd") for dt in soup.select("dl.detail dt")}
    lines = list(fields["Address"].stripped_strings) if fields.get("Address") else []
    m = re.fullmatch(r"(.+), ([A-Z]{2}) (\d{5})", lines[-1]) if len(lines) >= 2 else None
    if not m:
        raise ScrapeError(f"Could not read the address on {slug}")
    text = lambda k: fields[k].get_text(strip=True) if fields.get(k) else ""
    care = fields.get("Care Offerings")
    return {
        "slug": slug, "name": soup.h1.get_text(strip=True), "street": " ".join(lines[:-1]),
        "city": m[1], "state": m[2], "zip": m[3],
        "care": [b.get_text(strip=True) for b in care.select(".badge")] if care else [],
        "administrator": text("Administrator"), "phone": text("Phone"),
    }


def scrape(get=_get):
    """Walk the directory AND the home page: a new community can be announced on the
    home page before it is added to the directory (this is how Findlay is found)."""
    found, page, stated = set(), 1, None
    while True:
        html = get(f"/communities?page={page}")
        m = re.search(r"Page (\d+) of (\d+)\D+(\d+) communities", html)
        if not m:
            raise ScrapeError("The directory layout changed: no page count found")
        found |= links(html)
        stated = int(m[3])
        if page >= int(m[2]):
            break
        page += 1
    # A partial scrape would make real locations look closed, so stop instead.
    if len(found) != stated:
        raise ScrapeError(f"The site says {stated} communities but {len(found)} were found")
    extra = links(get("/")) - found
    result = []
    for path in sorted(found | extra):
        loc = parse_detail(get(path), path.rsplit("/", 1)[-1])
        loc["in_directory"] = path in found
        result.append(loc)
    return result
