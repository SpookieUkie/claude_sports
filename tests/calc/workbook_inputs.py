"""Build engine inputs straight from the workbook CSVs, matching names the way Excel MATCH does
(exact text, case-insensitive). Used by the golden test to prove formula parity (TASK-007-03)."""

from __future__ import annotations

from nhl.calc.summary import TeamInputs
from nhl.config import CSV_DIR
from nhl.csvutil import num, read_rows


def _table(fn: str, key_col: int, header_row: int = 0) -> dict[str, dict[str, str]]:
    rows = read_rows(CSV_DIR / fn)
    header = rows[header_row]
    return {r[key_col].casefold(): dict(zip(header, r)) for r in rows[header_row + 1:]
            if len(r) > key_col and r[key_col]}


def workbook_inputs(name: str, side: str) -> TeamInputs:
    k = name.casefold()
    gbp = _table("Goals_by_Period.csv", 1).get(k, {})
    venue = _table("Goals_by_Period_V.csv" if side == "visitor" else "Goals_by_Period_H.csv", 1).get(k, {})
    ats = _table("ATS_1st_P.csv", 2).get(k, {})
    mu_rows = read_rows(CSV_DIR / "NHL_Matchups.csv")
    mu = next((r for r in mu_rows[3:] if len(r) > 25 and r[25].casefold() == k), None)
    gp = num(gbp.get("GP"))

    def vavg(col):
        x, g = num(venue.get(col)), num(venue.get("GP"))
        return x / g if x is not None and g else None

    return TeamInputs(
        gp=gp, w=num(gbp.get("W")), l=num(gbp.get("L")), ot=num(gbp.get("OT")),
        gfa=num(mu[6]) if mu else None, gaa=num(mu[7]) if mu else None,
        pp_gf=num(gbp.get("PP GF")), sh_gf=num(gbp.get("SH GF")),
        gf=num(gbp.get("GF")), ga=num(gbp.get("GA")),
        gf_p1=num(gbp.get("GF in P1")), ga_p1=num(gbp.get("GA in P1")),
        venue_avg_gf_p1=vavg("GF in P1"), venue_avg_ga_p1=vavg("GA in P1"),
        overs=num(ats.get("Over")), unders=num(ats.get("Under")),
        streak_su=mu[22] if mu else None, streak_ou=mu[23] if mu else None,
    )
