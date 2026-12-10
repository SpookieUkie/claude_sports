"""Pure calculation engine for the Summary tab (TASK-007-01/02).

Column letters in comments refer to the workbook's Summary tab.
"""

from __future__ import annotations

from dataclasses import dataclass

PLAY_LABEL = "OVER 1.5"


@dataclass
class TeamInputs:
    gp: float | None = None  # I
    w: float | None = None  # J
    l: float | None = None  # K
    ot: float | None = None  # L
    gfa: float | None = None  # M  (covers GFA)
    gaa: float | None = None  # N  (covers GAA)
    pp_gf: float | None = None  # O
    sh_gf: float | None = None  # P
    gf: float | None = None  # Q
    ga: float | None = None  # R
    gf_p1: float | None = None  # S
    ga_p1: float | None = None  # T
    venue_avg_gf_p1: float | None = None  # W  (road split for visitor, home split for home)
    venue_avg_ga_p1: float | None = None  # X
    overs: float | None = None  # Y
    unders: float | None = None  # Z
    streak_su: str | None = None  # AE
    streak_ou: str | None = None  # AF


@dataclass
class TeamRow:
    inputs: TeamInputs
    avg_gf_p1: float | None  # U = S / I
    avg_ga_p1: float | None  # V = T / I
    pct_over: float | None  # AA = Y / I
    pct_under: float | None  # AB = Z / I


@dataclass
class GameRow:
    pct_chance_over: float | None  # AC
    proj_total_p1: float | None  # AD
    proj_total_game: float | None  # AG
    play: str  # AH


def _div(a: float | None, b: float | None) -> float | None:
    if a is None or b is None or b == 0:
        return None
    return a / b


def team_metrics(t: TeamInputs) -> TeamRow:
    return TeamRow(
        inputs=t,
        avg_gf_p1=_div(t.gf_p1, t.gp),
        avg_ga_p1=_div(t.ga_p1, t.gp),
        pct_over=_div(t.overs, t.gp),
        pct_under=_div(t.unders, t.gp),
    )


def excel_average(*values: float | None) -> float | None:
    """Excel AVERAGE: mean of the numeric values, ignoring blanks; None if there are none."""
    nums = [v for v in values if v is not None]
    return sum(nums) / len(nums) if nums else None


def _sum(*values: float | None) -> float | None:
    return None if any(v is None for v in values) else sum(values)  # type: ignore[arg-type]


def _proj(f_v, f_h, a_v, a_h, gp_v, gp_h) -> float | None:
    gp = _sum(gp_v, gp_h)
    f, a = _div(_sum(f_v, f_h), gp), _div(_sum(a_v, a_h), gp)
    return None if f is None or a is None else f + a


def game_metrics(v: TeamRow, h: TeamRow, threshold: float = 0.58) -> GameRow:
    vi, hi = v.inputs, h.inputs
    pct = excel_average(v.pct_over, h.pct_over)
    return GameRow(
        pct_chance_over=pct,
        proj_total_p1=_proj(vi.gf_p1, hi.gf_p1, vi.ga_p1, hi.ga_p1, vi.gp, hi.gp),
        proj_total_game=_proj(vi.gf, hi.gf, vi.ga, hi.ga, vi.gp, hi.gp),
        play=PLAY_LABEL if pct is not None and pct > threshold else "",
    )
