"""Download Nigerian child-health indicators from the DHS Program API into data/raw/."""
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(__file__).parent / "data" / "raw"
API = "https://api.dhsprogram.com/rest/dhs"
INDICATORS = [
    "CH_VACC_C_NON", "CH_VACC_C_DP1", "CH_VACC_C_DP3", "CH_VACC_C_MSL", "CH_VACC_C_BAS", "CH_VACC_C_OP1",
    "ML_PMAL_C_RDT", "ML_NETC_C_ITN", "CM_ECMR_C_U5M",
]


def fetch(job):
    name, url = job
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=20) as response:
                payload = json.load(response)
            break
        except OSError:  # dropped connection or DNS failure
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))
    if payload["TotalPages"] > 1:
        raise RuntimeError(f"{name}: more than one page returned, data would be incomplete")
    (RAW / f"{name}.json").write_text(json.dumps(payload["Data"], indent=1), encoding="utf-8")
    return f"{name}: {len(payload['Data'])} rows"


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    jobs = [
        (f"{i}_{level}", f"{API}/data?countryIds=NG&indicatorIds={i}&breakdown={level}&perpage=1000&f=json")
        for i in INDICATORS for level in ("national", "subnational")
    ]
    jobs.append(("indicators", f"{API}/indicators?indicatorIds={','.join(INDICATORS)}&perpage=100&f=json"))
    jobs.append(("surveys", f"{API}/surveys?countryIds=NG&perpage=100&f=json"))
    with ThreadPoolExecutor(6) as pool:
        for line in pool.map(fetch, jobs):
            print(line)
