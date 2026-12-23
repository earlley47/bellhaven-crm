"""Settings, plus the business facts the matcher relies on."""
import os
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data"

def _load_env():
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip("\"'"))

_load_env()
SITE_URL = os.environ.get("SITE_URL", "https://analyst-assessment-production.up.railway.app").rstrip("/")
API_URL = SITE_URL + "/api/v1"
TOKEN = os.environ.get("CRM_TOKEN", "")

OPERATOR = "Bellhaven Senior Living"

# Operators the website's About page says joined Bellhaven. Only a tie-breaker when
# several CRM accounts share one address: ALL of Harborview joined, but only SOME of Cedar Trail.
ACQUIRED = {"Harborview Care Group": 5, "Cedar Trail Communities": 3}

# Website wording -> CRM care type. The first offering listed is treated as the primary one.
CARE_TYPES = {
    "Short-Term Rehabilitation & Nursing": "Skilled Nursing",
    "Assisted Living": "Assisted Living",
    "Memory Support": "Memory Care",
}

# Our name for a field -> the CRM API's name. `python pipeline.py check` verifies these.
FIELDS = {
    "id": "account_id", "name": "name", "parent_id": "parent_id", "status": "status",
    "care_type": "care_type", "phone": "phone", "street": "billing_street",
    "city": "billing_city", "state": "billing_state", "zip": "billing_zip",
    "revenue": "lifetime_revenue", "ar": "outstanding_ar",
    "chow": "chow_current_account", "duplicate_of": "duplicate_of_account", "note": "note",
}
