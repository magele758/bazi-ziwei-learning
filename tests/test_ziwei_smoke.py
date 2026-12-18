from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = Path(__file__).resolve().parent / "fixtures" / "ziwei_golden.json"
_PY_IZTRO_MISSING = importlib.util.find_spec("py_iztro") is None
_SKIP_PY_IZTRO = pytest.mark.skipif(
    _PY_IZTRO_MISSING,
    reason="DEPENDENCY_MISSING: py_iztro not installed",
)


def _ziwei_mod():
    key = "ziwei_web_dynamic"
    if key not in sys.modules:
        p = ROOT / "ziwei-web" / "app.py"
        spec = importlib.util.spec_from_file_location(key, p)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[key] = mod
        assert spec.loader
        spec.loader.exec_module(mod)
    return sys.modules[key]


def _iztro_chart():
    """按文件加载排盘模块。调用方必须已确认 py_iztro 存在，禁止 mock Astro()。"""
    root_s = str(ROOT)
    zw_s = str(ROOT / "ziwei-web")
    for entry in (root_s, zw_s):
        if entry not in sys.path:
            sys.path.insert(0, entry)
    key = "iztro_chart"
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, ROOT / "ziwei-web" / "iztro_chart.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[key] = mod
        assert spec.loader
        spec.loader.exec_module(mod)
    return sys.modules[key]


@_SKIP_PY_IZTRO
def test_ziwei_post_pan_renders_result() -> None:
    mod = _ziwei_mod()
    app = mod.create_app(testing=True)
    c = app.test_client()
    rv = c.post(
        "/",
        data={
            "year": 2000,
            "month": 6,
            "day": 15,
            "hour": 12,
            "minute": 0,
            "gender": "女",
            "action": "pan",
        },
    )
    assert rv.status_code == 200
    text = rv.get_data(as_text=True)
    assert "命盘总览" in text


@_SKIP_PY_IZTRO
def test_ziwei_professional_chart_golden() -> None:
    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    src = golden["input"]
    chart = _iztro_chart().build_professional_chart(
        src["y"], src["m"], src["d"], src["h"], src["mi"], src["gender"]
    )

    assert chart["time_index_used"] is not None
    assert chart["time_index_used"] == golden["expected_time_index_used"]

    five = chart["five_elements_class"]
    assert isinstance(five, str) and five.strip()
    assert five == golden["expected_five_elements_class"]

    palaces = chart["palaces"]
    assert len(palaces) == golden["expected_palace_count"] == 12
    ming = [p for p in palaces if p.get("name") == "命宫"]
    assert len(ming) == 1
    assert ming[0]["earthly_branch"] == golden["expected_soul_branch"]
    assert ming[0]["heavenly_stem"] == golden["expected_soul_stem"]
    assert chart["earthly_branch_of_soul_palace"] == golden["expected_soul_branch"]
