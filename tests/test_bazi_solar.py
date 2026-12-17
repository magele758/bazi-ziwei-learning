from __future__ import annotations

import json
from pathlib import Path

import pytest
from lunar_python import Solar

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "pillars.json"


def _rows() -> list[dict]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def _pillars(row: dict) -> list[str]:
    """用 lunar_python 默认八字（sect=2），不自行五虎遁，也不 setSect。"""
    solar = Solar.fromYmdHms(row["y"], row["m"], row["d"], row["h"], row["mi"], 0)
    ec = solar.getLunar().getEightChar()
    assert ec.getSect() == 2
    return [ec.getYear(), ec.getMonth(), ec.getDay(), ec.getTime()]


@pytest.mark.parametrize("row", _rows(), ids=lambda row: row["id"])
def test_four_pillars_match_golden(row: dict) -> None:
    assert _pillars(row) == row["expected"]


def test_lichun_year_pillar_changes() -> None:
    """立春前一日与立春当日已过交节，年柱必须不同。"""
    by_id = {row["id"]: _pillars(row) for row in _rows()}
    assert by_id["lichun_before_2000"][0] != by_id["lichun_after_2000"][0]


def test_late_zi_follows_lunar_python_default_day_boundary() -> None:
    """23:00 跟随 lunar_python 默认日界（sect=2，日柱算当天）。

    对照天机司「P0 历法与日界黄金回归」：split/setSect(2) 不换日柱，
    standard/setSect(1) 才换日柱。时柱仍按流派1日干起时，故与次日 00:00 相同。
    """
    by_id = {row["id"]: _pillars(row) for row in _rows()}
    day_2200, time_2200 = by_id["zi_2200"][2], by_id["zi_2200"][3]
    day_2300, time_2300 = by_id["zi_2300"][2], by_id["zi_2300"][3]
    day_0000, time_0000 = by_id["zi_0000"][2], by_id["zi_0000"][3]
    assert day_2300 == day_2200
    assert day_2300 != day_0000
    assert time_2300 != time_2200
    assert time_2300 == time_0000
