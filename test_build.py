"""Run: python test_build.py  - checks the clean tables against the raw download."""
import json

from build import RAW, build

t = build()
fact, area = t["fact_health"], t["dim_area"]
assert (area.level == "State").sum() == 37 and (area.level == "Zone").sum() == 6
assert area.area.is_unique
assert area[area.level == "State"].zone.notna().all()
assert set(area[area.zone == "North West"].area) == {"North West", "Jigawa", "Kaduna", "Kano", "Katsina", "Kebbi", "Sokoto", "Zamfara"}
assert not fact.duplicated(["survey_id", "area", "indicator_id"]).any()
assert fact.value.notna().all()
assert fact[fact.indicator_id != "CM_ECMR_C_U5M"].value.between(0, 100).all()
# every table row traces back to one raw row with the same value
key = {(r.survey_id, r.area, r.indicator_id): r.value for r in fact.itertuples()}
checked = 0
for path in RAW.glob("*national.json"):
    for r in json.loads(path.read_text(encoding="utf-8")):
        k = (r["SurveyId"], "Nigeria" if path.stem.endswith("_national") else r["CharacteristicLabel"].lstrip("."), r["IndicatorId"])
        if k in key and not r["ByVariableLabel"].startswith("Five"):
            assert key[k] == r["Value"], k
            checked += 1
assert checked == (fact.indicator_id != "ZERO_DOSE").sum()
for r in fact[fact.indicator_id == "ZERO_DOSE"].itertuples():
    assert abs(r.value + key[(r.survey_id, r.area, "CH_VACC_C_DP1")] - 100) < 0.01
print(f"OK: {checked} values match the source")
