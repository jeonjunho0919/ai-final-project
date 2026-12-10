# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv
import sys

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다.

    파일이 없으면 0행으로 넘어가지 않고, 이유를 알리고 멈춘다.
    """
    행들 = []
    try:
        with open(경로, encoding="utf-8") as f:
            for 행 in csv.DictReader(f):
                행들.append(행)
    except FileNotFoundError:
        raise SystemExit("데이터 파일을 찾을 수 없습니다: %s" % 경로)
    return 행들


def 분으로_바꾸기(원값):
    """운동 시간 문자열을 분 단위 정수로 바꾼다.

    "55"      → 55   (단위가 없으면 분으로 본다)
    "55분"    → 55
    "1.7시간" → 102  (시간은 60 을 곱해 분으로 바꾼다)
    숫자로 읽을 수 없으면 ("inf시간" 같은 무한대 포함) ValueError 를 낸다.
    """
    글 = 원값.strip()
    if 글.endswith("시간"):
        try:
            return round(float(글[:-2]) * 60)
        except OverflowError:
            # "inf시간" 처럼 무한대는 정수로 못 바꾼다 → 숫자가 아닌 값으로 본다
            raise ValueError("운동 시간으로 읽을 수 없는 값: %s" % 원값)
    if 글.endswith("분"):
        글 = 글[:-1]
    return int(글)


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = 분으로_바꾸기(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        # 최댓값은 허용되는 가장 큰 값이다 (이하). 최댓값과 같은 값은 남긴다.
        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 종목별_합계_건수_최댓값(남김):
    """분류마다 합계, 건수, 최댓값을 한 번에 구한다."""
    합계 = {}
    건수 = {}
    최대 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 합계:
            합계[분류] = 0
            건수[분류] = 0
            최대[분류] = 값
        합계[분류] = 합계[분류] + 값
        건수[분류] = 건수[분류] + 1
        if 값 > 최대[분류]:
            최대[분류] = 값
    return 합계, 건수, 최대


def 큰_순서_출력(제목, 표, 단위):
    """분류별 값을 큰 순서로 정렬해서 한 줄씩 찍는다."""
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]

    합계, 건수, 최대 = 종목별_합계_건수_최댓값(남김)
    큰_순서_출력("분류별 합계", 합계, 단위)
    큰_순서_출력("분류별 건수", 건수, "건")
    큰_순서_출력("분류별 최댓값", 최대, 단위)

    print()
    if len(남김) > 0:
        전체합 = sum(합계.values())
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def main():
    # sys.argv 는 명령에 적은 단어들의 목록이다 ([0] 은 main.py 자신)
    if len(sys.argv) >= 2:
        이름 = sys.argv[1]               # python main.py 운동기록 → "운동기록"
    else:
        이름 = config.사용할_도메인       # 안 적었으면 config 에 적힌 값을 쓴다
    # 없는 이름이나 오타면 KeyError 대신 쓸 수 있는 이름을 알려 주고 멈춘다
    if 이름 not in config.DOMAINS:
        raise SystemExit("없는 데이터 이름이야: %s\n쓸 수 있는 이름: %s"
                         % (이름, ", ".join(config.DOMAINS)))
    설정 = config.DOMAINS[이름]
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)


if __name__ == "__main__":
    main()
