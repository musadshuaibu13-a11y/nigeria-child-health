"""Turn data/raw/*.json into a small star schema: CSVs for Power BI and a SQLite database for SQL."""
import json
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
RAW, CLEAN, DB = ROOT / "data" / "raw", ROOT / "data" / "clean", ROOT / "data" / "health.db"
SURVEYS = ["NG2013DHS", "NG2015MIS", "NG2018DHS", "NG2021MIS", "NG2024DHS", "NG2025DHS"]  # state-level data starts in 2013
NAMES = {
    "ZERO_DOSE": "Zero-dose children (no DPT 1)",
    "CH_VACC_C_DP1": "DPT 1 coverage",
    "CH_VACC_C_DP3": "DPT 3 coverage",
    "CH_VACC_C_MSL": "Measles coverage",
    "CH_VACC_C_BAS": "Fully vaccinated (8 basic vaccines)",
    "CH_VACC_C_OP1": "Polio 1 coverage",
    "CH_VACC_C_NON": "No vaccine of any kind",
    "ML_PMAL_C_RDT": "Malaria prevalence (rapid test)",
    "ML_NETC_C_ITN": "Children sleeping under a treated net",
    "CM_ECMR_C_U5M": "Under-five deaths per 1,000 births",
}
HIGHER_IS_WORSE = {"ZERO_DOSE", "CH_VACC_C_NON", "ML_PMAL_C_RDT", "CM_ECMR_C_U5M"}


def load_rows():
    rows = []
    for indicator in NAMES:
        if indicator == "ZERO_DOSE":
            continue
        for level in ("national", "subnational"):
            zone = None
            data = json.loads((RAW / f"{indicator}_{level}.json").read_text(encoding="utf-8"))
            for r in sorted(data, key=lambda r: (r["SurveyId"], r["CharacteristicOrder"])):
                if r["SurveyId"] not in SURVEYS:
                    continue
                # State mortality is only published for ten-year periods, so use ten years nationally too.
                if indicator == "CM_ECMR_C_U5M" and not r["ByVariableLabel"].startswith("Ten"):
                    continue
                label = r["CharacteristicLabel"]
                if level == "national":
                    area, area_level, zone = "Nigeria", "Country", None
                elif label.startswith(".."):  # the API marks a state with dots, listed under its zone
                    area, area_level = label[2:], "State"
                else:
                    area, area_level, zone = label, "Zone", label
                rows.append((r["SurveyId"], area, area_level, zone, indicator, r["Value"],
                             r["CILow"], r["CIHigh"], r["DenominatorUnweighted"]))
    return pd.DataFrame(rows, columns=["survey_id", "area", "level", "zone", "indicator_id",
                                       "value", "ci_low", "ci_high", "sample_size"])


def build():
    df = load_rows()
    for column in ("ci_low", "ci_high", "sample_size"):
        df[column] = pd.to_numeric(df[column], errors="coerce")
    zero = df[df.indicator_id == "CH_VACC_C_DP1"].copy()
    zero["indicator_id"], zero["value"] = "ZERO_DOSE", (100 - zero["value"]).round(1)
    df = pd.concat([df, zero], ignore_index=True)

    area = df[["area", "level", "zone"]].drop_duplicates().sort_values(["level", "area"])
    survey = pd.DataFrame({"survey_id": SURVEYS})
    survey["year"] = survey.survey_id.str[2:6].astype(int)
    indicator = pd.DataFrame({"indicator_id": NAMES.keys(), "indicator": NAMES.values()})
    indicator["higher_is_worse"] = indicator.indicator_id.isin(HIGHER_IS_WORSE).astype(int)
    fact = df.drop(columns=["level", "zone"])
    fact["small_sample"] = (fact.sample_size < 100).astype(int)

    tables = {"dim_area": area, "dim_survey": survey, "dim_indicator": indicator, "fact_health": fact}
    CLEAN.mkdir(parents=True, exist_ok=True)
    DB.unlink(missing_ok=True)
    connection = sqlite3.connect(DB)
    for name, table in tables.items():
        table.to_csv(CLEAN / f"{name}.csv", index=False)
        table.to_sql(name, connection, index=False)
    connection.commit()
    connection.close()
    return tables


if __name__ == "__main__":
    for name, table in build().items():
        print(name, len(table))
