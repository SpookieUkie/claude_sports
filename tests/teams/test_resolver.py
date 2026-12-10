from nhl.models.team import UnresolvedName
from nhl.teams.resolver import normalize, resolve


def test_accent(seeded):
    a = resolve(seeded, "nhl_stats", "Montréal Canadiens")
    b = resolve(seeded, "schedule", "Montreal Canadiens")
    assert a is not None and a.id == b.id


def test_case_and_punctuation(seeded):
    assert resolve(seeded, "covers", "UTAH").full_name == "Utah Hockey Club"
    assert resolve(seeded, "schedule", "St Louis Blues").id == resolve(seeded, "schedule", "St. Louis Blues").id
    assert normalize("  Montréal   Canadiens ") == "montreal canadiens"


def test_unknown_recorded(seeded):
    assert resolve(seeded, "schedule", "Quebec Nordiques") is None
    assert resolve(seeded, "schedule", "Quebec Nordiques") is None
    rows = seeded.query(UnresolvedName).all()
    assert [(r.name, r.count) for r in rows] == [("Quebec Nordiques", 2)]
