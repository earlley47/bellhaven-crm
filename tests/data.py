"""A copy of the sandbox accounts that matter here, plus look-alikes. Fictional data."""
B, H, C, J, S, M = "Bellhaven Senior Living", "Harborview Care Group", "Cedar Trail Communities", "Juniper Point Healthcare", "Stonebridge Eldercare", "Millstone Health Partners"
AL, SN, MC = "Assisted Living", "Skilled Nursing", "Memory Care"
# name | parent | phone | street | city | state | zip | revenue | ar | administrator on file
ACCOUNTS = [r.split("|") for r in f"""
Amberly Manor|{J}|7343589267|918 S Nevada Ave|Colorado Springs|CO|80903|0|0|Ned Duval
Arbors at Bellhaven Dayton|{B}|2166599837|2210 Salem Ave|Dayton|OH|45406|0|0|Ray Novak
Bellhaven Care Center of Alliance|{B}|7343584538|1785 Freshley Ave|Alliance|OH|44601|0|0|
Bellhaven Court of Altoona|{B}|5175739493|1125 Logan Boulevard|Altoona|PA|16602|61000|0|Elaine Sorensen
Bellhaven Crossings of Lima|{H}|7348729575|3115 N Cole St|Lima|OH|45801|47000|0|Nadia Sandoval
Bellhaven Gardens of Monroe|{B}|8142912902|750 Stewart Rd|Monroe|MI|48162|0|0|
Bellhaven Health Care Center of Ashland|{B}|7343197813|1631 Claremont Ave|Ashland|OH|44805|0|0|Carla Okafor
Bellhaven Meadows of Findlay||3309752492|1800 N Blanchard St|Findlay|OH|45840|22000|0|Sam Pruitt
Bellhaven Rehab and Nursing of Grove City|{B}|6145557729|3985 Broadway|Grove City|OH|43123|0|0|
Bellhaven Shores of Erie|{B}|4194951741|4930 W Lake Rd|Erie|PA|16505|0|0|Angela Quinn
Bellhaven Terrace of Akron|{B}|2608994605|55 Ridgewood Ave|Akron|OH|44313|101000|9000|Chris Lindqvist
Bellhaven Woods of Toledo|{B}|7343888242|4850 Northwest Sylvania Avenue|Toledo|OH|43623|54000|0|Doug Novak
Bellhaven of Ashtabula|{B}|2604404975|PO Box 517|Ashtabula|OH|44004|0|0|Ned Green
Bellhaven of Coldwater|{B}|8145811138|90 N Michigan Ave|Coldwater|MI|49036|0|0|
Bellhaven of Defiance|{B}|2312384862|700 Carpenter Road|Defiance|OH|43512|66000|9500|Victor Barros
Bellhaven of Goshen|{B}|5174098156|1610 College Avenue|Goshen|IN|46526|121000|0|Tanya Castellano
Bellhaven of Kalamazoo|{B}|2314601964|3222 Gull Road|Kalamazoo|MI|49048|0|0|Chris Ferraro
Bellhaven of Maplewood|{B}|6142509447|210 Orchard Ln|Maplewood|OH|44280|0|0|Nadia Duval
Bellhaven of Marietta|{C}|4193535019|805 Colegate Drive|Marietta|OH|45750|51250|3800|
Bellhaven of Marion|{B}|3303143109|199 Barks Road West|Marion|OH|43302|87000|0|Doug Amato
Bellhaven of Meadville|{B}|4198485389|341 Chestnut Street|Meadville|PA|16335|87000|1000|
Bellhaven of New Carlisle|{B}|6149002177|875 Elm St|New Carlisle|OH|45344|156000|0|Elaine Novak
Bellhaven of Owosso|{B}|7345031363|1120 W Main St|Owosso|MI|48867|0|0|Gloria Lambert
Bellhaven of Owosso|{B}|3303835991|1120 West Main Street|Owosso|MI|48867|0|0|
Bellhaven of Port Clinton|{B}|6145128712|1420 Harbor Point Dr|Port Clinton|OH|43452|0|0|Brenda Whitfield
Bellhaven of Portsmouth|{B}|3304312495|2222 Gallia St|Portsmouth|OH|45626|0|0|Tanya Quinn
Bellhaven of Saline|{B}|6148682766|980 West Michigan Avenue|Saline|MI|48176|0|0|
Bellhaven of Sandusky|{B}|2602121086|2715 Columbus Ave|Sandusky|OH|44870|130000|5200|
Bellhaven of Sycamore Ridge|{B}|4199827764|7420 Sycamore Ridge Dr|Miamisburg|OH|45342|0|0|
Bellhaven of Tiffin|{C}|6148299278|45 St Lawrence Dr|Tiffin|OH|44883|84000|12400|
Bellhaven of Wooster|{B}|5177127557|2301 Cleveland Rd|Wooster|OH|44691|25000|0|
Cedar Trail of Monroe|{C}|2167487799|750 Stewart Road|Monroe|MI|48162|0|0|
Cedar Trail of Zanesville|{C}|5178178191|2680 Maple Avenue|Zanesville|OH|43701|0|0|Dale Amato
Chesterton Senior Commons|{B}|2165513978|1250 Northwest Franklin St|Chesterton|IN|46304|0|0|Karen Reyes
Harborview Nursing & Rehab of Port Clinton|{H}|2163141338|1420 Harbor Point Drive|Port Clinton|OH|43452|0|0|
Harborview Shores of Erie|{H}|5177758456|4930 West Lake Road|Erie|PA|16505|0|0|
Kettering Care Centre|{H}|4196002603|3313 Wilmington Pike|Kettering|OH|45429|0|0|
Kettering Nursing & Rehabilitation||2163453441|3313 Wilmington Pike|Kettering|OH|45429|0|0|
Kettering Senior Campus|{C}|5176468751|3313 Wilmington Pk|Kettering|OH|45429|0|0|
Maplewood Senior Care Center|{S}|6147735688|431 Main St|Maplewood|OH|44280|0|0|
Millstone Care of Sandusky|{M}|6143073608|2715 Columbus Ave|Sandusky|OH|44870|0|0|
Monroe Gardens Care Center|{H}|3305014496|750 Stewart Rd|Monroe|MI|48162|0|0|
Riverbend Manor Care Center|{B}|5174579548|150 River St|Chagrin Falls|OH|44022|0|0|Dale Mabry
Sunny Acres Retirement Home|{B}|2168987925|8060 Willow Creek Lane|Portage|MI|49024|0|0|
Union Square Senior Living|{J}|2607824620|240 Market St|New Albany|OH|43054|0|0|Dale Croft
""".strip().splitlines()]
# name | street | city | state | zip | care | administrator | phone
SITE = [r.split("|") for r in """
Bellhaven of Maplewood|210 Orchard Lane|Maplewood|OH|44280|A|Nadia Duval|6142509447
Bellhaven of New Carlisle|875 Elm Street|New Carlisle|OH|45344|S|Elaine Novak|6149002177
Bellhaven of Wooster|2301 Cleveland Road|Wooster|OH|44691|S|Lorna Sorensen|5177127557
Bellhaven Terrace of Akron|55 Ridgewood Avenue|Akron|OH|44313|A|Chris Lindqvist|2608994605
Bellhaven of Saline|980 W Michigan Ave|Saline|MI|48176|S|Dale Green|6148682766
Bellhaven of Goshen|1610 College Ave|Goshen|IN|46526|A|Tanya Castellano|3304056040
Bellhaven of Meadville|341 Chestnut St|Meadville|PA|16335|S|Chris Pike|4198485389
Bellhaven of Defiance|700 Carpenter Rd|Defiance|OH|43512|S|Victor Barros|3306912711
Bellhaven Woods of Toledo|4850 NW Sylvania Ave|Toledo|OH|43623|M|Doug Novak|7343888242
Bellhaven of Marion|199 Barks Rd W|Marion|OH|43302|S|Doug Amato|5178477948
Bellhaven of Kalamazoo|3222 Gull Rd|Kalamazoo|MI|49048|S|Chris Ferraro|2314601964
Bellhaven Court of Altoona|1125 Logan Blvd|Altoona|PA|16602|A|Elaine Sorensen|5175739493
Bellhaven Rehabilitation & Nursing of Grove City|3985 Broadway|Grove City|OH|43123|S|Marie Vogel|6145557729
Bellhaven at Sycamore Ridge|7420 Sycamore Ridge Dr|Miamisburg|OH|45342|A|Tom Bloom|2603656510
The Arbors at Bellhaven - Dayton|2210 Salem Ave|Dayton|OH|45406|M|Ray Novak|2602547592
Bellhaven Healthcare Centre of Ashland|1631 Claremont Ave|Ashland|OH|44805|S|Carla Okafor|5173145115
Bellhaven of Port Clinton|1420 Harbor Point Dr|Port Clinton|OH|43452|S|Brenda Whitfield|3307336423
Bellhaven Shores of Erie|4930 W Lake Rd|Erie|PA|16505|A|Angela Quinn|6147929343
Bellhaven of Kettering|3313 Wilmington Pike|Kettering|OH|45429|S|Priya Ashby|2312695449
Bellhaven Gardens of Monroe|750 Stewart Rd|Monroe|MI|48162|A|Phil Mabry|8144122218
Bellhaven of Tiffin|45 St Lawrence Dr|Tiffin|OH|44883|S|Walt Osei|2605892589
Bellhaven of Marietta|805 Colegate Dr|Marietta|OH|45750|S|Rosa Dietz|6143371967
Bellhaven Crossings of Lima|3115 N Cole St|Lima|OH|45801|A|Tricia Fitch|2315393617
Bellhaven of Zanesville|2680 Maple Ave|Zanesville|OH|43701|S|Dale Amato|8145992533
Bellhaven of Chagrin Falls|150 River St|Chagrin Falls|OH|44022|A|Dale Mabry|2312837448
Bellhaven Willow Creek|8060 Willow Creek Ln|Portage|MI|49024|M|Walt Mabry|4193945494
Bellhaven of Ashtabula|3156 W Prospect Rd|Ashtabula|OH|44004|S|Ned Green|2604404975
Bellhaven of Owosso|1120 W Main St|Owosso|MI|48867|A|Gloria Lambert|7345031363
Bellhaven of Portsmouth|2222 Gallia St|Portsmouth|OH|45662|S|Tanya Quinn|3304312495
Bellhaven of Batavia|2000 Hospital Dr|Batavia|OH|45103|S|Elaine Lindqvist|2316983092
Bellhaven at Union Square|118 Union Square Dr|New Albany|OH|43054|A|Phil Holloway|3305199639
Bellhaven of Carlisle|640 Walnut Bottom Rd|Carlisle|PA|17015|S|Ken Ashby|2603867765
Amberly Manor|4390 Darrow Rd|Hudson|OH|44236|A|Tom Trent|3302284392
Bellhaven of Chesterton|1250 NW Franklin Street|Chesterton|IN|46304|S|Karen Reyes|2165513978
Bellhaven Meadows of Findlay|1800 N Blanchard St|Findlay|OH|45840|A|Sam Pruitt|2315332969
""".strip().splitlines()]
CARE = {"A": ["Assisted Living"], "S": ["Short-Term Rehabilitation & Nursing"], "M": ["Memory Support"]}


def load():
    blank = dict(status="Active", care_type=None, phone=None, street=None, city=None, state=None, zip=None,
                 revenue=0.0, ar=0.0, chow=None, duplicate_of=None, note=None, parent_id=None)
    accts = [{**blank, "id": "P-" + p, "name": p + " (Parent Account)"} for p in (B, H, C, J, S, M)]
    contacts = []
    for i, (n, p, ph, st, ci, sta, z, rev, ar, adm) in enumerate(ACCOUNTS):
        accts.append({**blank, "id": f"A{i:02}", "name": n, "parent_id": "P-" + p if p else None, "phone": ph,
                      "street": st, "city": ci, "state": sta, "zip": z, "revenue": float(rev), "ar": float(ar)})
        if adm: contacts.append({"id": f"C{i}", "account_id": f"A{i:02}", "name": adm})
    locs = [dict(slug=n.lower().replace(" ", "-"), name=n, street=st, city=ci, state=sta, zip=z, care=CARE[c],
                 administrator=adm, phone=ph, in_directory="Findlay" not in n) for n, st, ci, sta, z, c, adm, ph in SITE]
    return locs, accts, contacts


class FakeCRM:
    """Behaves like the CRM, in memory, and logs every write."""
    def __init__(self, accts): self.rows, self.writes = {a["id"]: dict(a) for a in accts}, []
    def accounts(self): return [dict(a) for a in self.rows.values()]
    def get(self, i): return dict(self.rows[i])
    def update(self, i, ch): self.writes.append((i, ch)); self.rows[i].update(ch); return self.get(i)
    def create(self, f):
        i = f"N{len(self.rows)}"; self.writes.append(("create", f))
        self.rows[i] = {**dict.fromkeys(next(iter(self.rows.values()))), "revenue": 0.0, "ar": 0.0, **f, "id": i}
        return self.get(i)
