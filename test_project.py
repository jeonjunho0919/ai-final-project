# -*- coding: utf-8 -*-
"""main.py 에서 고친 버그가 다시 생기지 않게 막는 테스트.

실행
    pytest -v
"""
import pytest

import config
import main


def 행_하나(시간):
    """테스트용 운동기록 한 행을 만든다."""
    return {"날짜": "2026-04-11", "종목": "요가", "시간": 시간}


# 경계값 테스트 (300은 남기고, 넘거나 음수면 버림)
def test_최댓값_300은_버리지_않는다():
    남김, 버림 = main.정제([행_하나("300")], config.설정())
    assert len(남김) == 1
    assert 버림["범위 밖"] == 0


def test_최댓값을_넘는_301은_범위_밖으로_버린다():
    남김, 버림 = main.정제([행_하나("301")], config.설정())
    assert len(남김) == 0
    assert 버림["범위 밖"] == 1


def test_음수는_범위_밖으로_버린다():
    남김, 버림 = main.정제([행_하나("-30분")], config.설정())
    assert len(남김) == 0
    assert 버림["범위 밖"] == 1


# 정상 테스트 (분, 시간 단위 처리)
def test_단위가_없거나_분이_붙으면_분으로_읽는다():
    assert main.분으로_바꾸기("55") == 55
    assert main.분으로_바꾸기("55분") == 55


def test_시간은_60을_곱해_분으로_바꾼다():
    assert main.분으로_바꾸기("1.7시간") == 102


# 예외 테스트 (빈 칸, 이상한 값)
def test_빈_칸과_숫자가_아닌_값과_inf시간은_멈추지_않고_버린다():
    행들 = [행_하나(""), 행_하나("abc"), 행_하나("inf시간")]
    남김, 버림 = main.정제(행들, config.설정())
    assert len(남김) == 0
    assert 버림["수치가 비어 있음"] == 1
    assert 버림["숫자가 아님"] == 2


# 예외 테스트 (없는 파일)
def test_없는_파일은_조용히_0행으로_넘어가지_않고_멈춘다():
    with pytest.raises(SystemExit):
        main.읽기("data/없는파일.csv")
