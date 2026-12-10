from nhl.config import CSV_DIR
from nhl.csvutil import read_rows
from nhl.odds.parser import parse_odds_rows


def _by_team(fn):
    return {p.team: p for p in parse_odds_rows(read_rows(CSV_DIR / fn)[3:])}


def test_full_game_csv():
    o = _by_team("Odds.csv")
    c, nj = o["Calgary Flames"], o["New Jersey Devils"]
    assert (c.spread_line, c.spread_price, c.moneyline, c.total_line, c.total_price) == (1.5, -170, 152, 5.5, 112)
    assert (nj.spread_line, nj.spread_price, nj.moneyline, nj.total_line, nj.total_price) == (-1.5, 150, -171, 5.5, -128)
    assert c.start_time_text == "7:07 PM EDT"


def test_first_period_csv():
    cbj = _by_team("Odds_1P.csv")["Columbus Blue Jackets"]
    assert (cbj.spread_line, cbj.spread_price, cbj.moneyline, cbj.total_line, cbj.total_price) == (0.5, -177, 122, 1.5, -120)


def test_ignores_debris():
    rows = [["7:07 PM EDT", "SPREAD", "MONEYLINE", "TOTAL"], ["Team A", "+1.5 (-170)", "152", "arrow"],
            ["", "", "", "5.5 (+112)"], ["", "", "0", "#REF!"], ["", "", "", "TOTAL"]]
    out = parse_odds_rows(rows)
    assert len(out) == 1 and out[0].total_line == 5.5
