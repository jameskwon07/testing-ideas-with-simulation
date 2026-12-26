#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""규칙 모델의 본 실행 (2026-12-24)

쓰는 법
  /usr/bin/python3 changing_rules.py          계산하고(results/changing_rules.pkl) 표를 쓴다(results/changing_rules.txt)
  /usr/bin/python3 changing_rules.py --표만    이미 계산한 수치로 표만 다시 쓴다
  /usr/bin/python3 changing_rules.py --빠진것   수치 파일에 없는 조건만 더 계산하고 표를 쓴다

명세의 "돌릴 것"과 설계 점검이 더하라고 한 대조를 돌린다.
이 파일은 세 부분이다. (1) 판정 기준과 조건 목록(계산 전에 정함) (2) 계산 (3) 표 쓰기(changing_rules_tables.py가 쓰고, 마지막 '읽기' 절은 changing_rules_reading.py의 글).
모델 안의 결과만 다룬다. 현실이 어느 조건에 가까운지는 이 실험으로 알 수 없다.
"""
import math
import os
import pickle
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from changing_rules_model import (xstar, slope_delta, cond_seed, simulate, simulate_country, spatial_stats, rank_corr)   # noqa: E402

OUTDIR = os.path.join(HERE, "results")
os.makedirs(OUTDIR, exist_ok=True)
PKL = os.path.join(OUTDIR, "changing_rules.pkl")
WORLDS = 40
TAU = float(xstar(5))                    # 7.10%
STEP56 = TAU - float(xstar(6))           # 한 걸음(5→6)이 균형 비율을 옮기는 크기 0.78%p
MARKS = (25, 50, 100, 200, 400, 800, 1600, 3200, 6400, 12800)
SNAPS = (100, 200, 300, 400, 700, 800, 1500, 1600, 3100, 3200, 6300, 6400)
SHOCK_GEN = 100
OFFSETS = (0, 1, 2, 3, 5, 10, 20, 50, 100, 300, 700)       # 충격 뒤 몇 세대(0 = 충격 세대)

# ============================================================================================
# (1) 판정 기준. 계산을 돌리기 전에 정했다(설계 점검 35). 결과를 본 뒤에 바꾼 것이 있으면 결과 파일의 '읽기'에 적는다.
# ============================================================================================
ACT_FROZEN = 1e-3      # 뒤쪽 절반에서 세대마다 r을 바꾸는 단위의 몫이 이보다 작으면 '얼어 있음'
DRIFT_MIN = 0.2        # (다) 시간이 두 배 되는 동안 평균 r이 이만큼(걸음) 넘게 움직여야 '간다'
SIG = 3.0              # 세계 40개의 표준오차의 몇 배를 넘어야 0이 아니라고 보는가
DRIFT_STOP = 0.2       # 뒤 두 배 구간의 움직임이 앞 두 배 구간의 이 배수 아래면 '멈춤'
DRIFT_SLOW = 0.5       # 이 배수 아래면 '느려지는 중'
DRIFT_LINEAR = 1.6     # 이 배수 위면 '곧게'(시간에 비례), 그 사이는 '로그꼴'(두 배마다 같은 만큼)
SPREAD_GROW = 1.10     # (라) 시간이 두 배 되는 동안 단위 사이 r의 표준편차가 이 배수 넘게 크면 '벌어지는 중'
SPREAD_FLAT = 1.05     # 이 배수 아래면 '멈춘 차이'
SPREAD_MIN = 0.5       # 단위 사이 표준편차가 이보다 작으면 (라)를 따지지 않는다
BETA_NOISE = 0.75      # (가) 한 세계 안 x의 시간 표준편차 ∝ L^(-beta). beta가 이 위면 '잡음(규모를 키우면 사라짐)'
BETA_STAY = 0.25       # beta가 이 아래이고 가장 큰 판에서 대조 0의 1.5배를 넘으면 '(가) 규모를 키워도 남음'
FLUCT_RATIO = 1.5
START_MIN = 0.5        # (나) 시작 r0 = 10과 2의 평균 r 차이가 이만큼(걸음) 넘게 남으면 '시작을 기억'
SHOCK_MIN = 0.1        # (나) 충격 쌍둥이의 평균 r 차이가 300세대 뒤 이만큼 넘게 남으면 '사건을 기억'
SHOCK_KEEP = 0.25      # 그리고 충격 다음 세대 차이의 이 배수 넘게 남아야 한다
FORGET_HALF = 0.5      # 실행을 두 배로 늘렸을 때 차이가 이 배수 아래로 줄면 '잊는 중'

CRITERIA_TEXT = f"""판정 기준 (계산을 돌리기 전에 정했다. 숫자는 changing_rules.py 머리의 상수)
  기호: r̄ = 한 세계 안 단위들의 평균 규칙 수준. T = 실행 길이. '표' 값 r̄(t)는 t세대까지의 마지막 5% 세대를 평균한 것.
        ± 뒤는 세계 {WORLDS}개 사이의 표준오차(표준편차가 아님)라고 적은 곳만 표준오차다.
  얼어 있음   뒤쪽 절반 세대에서 세대마다 r을 바꾸는 단위의 몫 < {ACT_FROZEN:g}. 이때 "돌아간다"와 "떠난 적이 없다"를 가를 수 없다.
  (다) 한쪽으로 계속 감
      두 배 증분 d_뒤 = r̄(T) - r̄(T/2), d_앞 = r̄(T/2) - r̄(T/4).
      |d_뒤| < {DRIFT_MIN:g}걸음 이거나 표준오차의 {SIG:g}배 아래 → '안 감'.
      아니면 d_뒤 / d_앞 이 {DRIFT_LINEAR:g} 이상 → '(다) 곧게', {DRIFT_SLOW:g}~{DRIFT_LINEAR:g} → '(다) 로그꼴', {DRIFT_STOP:g}~{DRIFT_SLOW:g} → '(다) 느려지는 중',
      {DRIFT_STOP:g} 아래 → '멈추는 중'. "멈춘다 / 안 멈춘다"는 1,600세대(기본 격자)와 6,400세대(핵심 조건)의 같은 판정이 맞을 때만 말한다.
  (라) 안에서 벌어짐
      단위 사이 r의 표준편차 s(t). s(T) / s(T/2) >= {SPREAD_GROW:g}이고 그 앞 두 배 구간도 그러면 '(라) 벌어지는 중',
      s(T) / s(T/2) < {SPREAD_FLAT:g}이면 '멈춘 차이', 나머지는 '그 사이'(느려지는 중이거나 늦게 커지는 중). s(T) < {SPREAD_MIN:g}이면 '차이 작음'.
      집 단위는 3 x 3 동네 대조(보는 창과 다스리는 범위가 같음)와 견준 뒤에만 말한다. 나라 단위는 r이 하나라 해당 없음.
      곁들여 적는 것: 100세대 뒤 자기 r과의 순위 상관, 이웃 한 칸의 r 상관, 5 x 5 동네별 x의 분산 / 이항 기대값.
  (가) 계속 출렁임
      한 세계 안에서 뒤쪽 절반 세대(201~400)의 x에서 ln t 추세를 뺀 나머지의 표준편차. L 20 / 40 / 80에서 재어 ∝ L^(-beta)로 맞춘다.
      beta >= {BETA_NOISE:g} → '잡음(규모를 키우면 사라짐)'. beta <= {BETA_STAY:g}이고 L 80에서 대조 0(규칙 고정)의 {FLUCT_RATIO:g}배 이상 → '(가) 남음'.
      그 사이 → '덜 줄어듦'. 나라 단위는 사람을 수로 뽑아 집 400곳~102,400곳에서 같은 것을 잰다.
  (나) 기억함
      시작: 같은 조건을 r0 = 2와 r0 = 10에서 돌려 평균 r의 차이 D(t)를 잰다(800세대).
            |D(800)| >= {START_MIN:g}걸음이고 표준오차의 {SIG:g}배를 넘고 |D(800)| >= {FORGET_HALF:g} x |D(400)| → '(나) 시작을 기억'.
            넘지만 400 → 800세대에 절반 아래로 줄었으면 '잊는 중'. 아니면 '시작을 잊음'.
      사건: 100세대째 충격 1.5배. 같은 난수의 쌍둥이와 평균 r의 차이 d(충격 뒤 k세대), 부호 있는 평균 ± 표준오차.
            |d(300)| >= {SHOCK_MIN:g}걸음이고 표준오차의 {SIG:g}배를 넘고 |d(300)| >= {SHOCK_KEEP:g} x |d(1)| → '(나) 사건을 기억'.
            d(700)이 d(300)의 {FORGET_HALF:g}배 아래면 '잊는 중'. 아이 한 명만 뒤집은 가짜 쌍둥이의 차이를 나란히 적는다.
  한 곳으로 돌아감
      위 넷이 모두 아니고 얼어 있지도 않을 때. 얼어 있으면 '떠난 적 없음'이라고 적는다.
  핵심 조건(더 길게 6,400세대, 더 큰 판 L 160): 나라 단위의 쉬는 자리가 0개 / 1개 / 여러 개인 칸, 동네 단위 a = 1의 q 네 칸,
      집 단위 a = 1의 q 네 칸과 3 x 3 동네 대조, 집·동네 a = 0의 q 1 / 0.5, 효과 없는 규칙(e = 0) 대조. (설계 점검 35의 제안대로 계산 전에 골랐다.)
"""

# ============================================================================================
# 조건 목록
# ============================================================================================
UNITS = ("집", "동네", "나라")
AS = (1.0, 0.5, 0.2, 0.0)
QS = (1.0, 0.5, 0.1, 0.0)
GRID = [(u, a, q) for u in UNITS for a in AS for q in QS]
KEY = [(u, 1.0, q) for u in UNITS for q in (1.0, 0.5)]
TW3 = (("없음", 1.0), ("충격1.5", 1.5), ("가짜", "뒤집기"))
TW3B = (("없음", 1.0), ("충격3", 3.0), ("충격0.67", 0.67))
CONDS = {}
BATCH = {}


def T(u, a, q):
    return f"{u} a{a:g} q{q:g}"


def add(group, tag, gens=400, **kw):
    name = group + "|" + tag
    assert name not in CONDS, name
    CONDS[name] = dict(name=name, group=group, gens=gens, kw=kw)
    return name


def addc(name, gens=400, runs=WORLDS, cols=None, **kw):
    """수로 뽑는 나라 판의 묶음. cols = [(이름표 dict, 배열로 줄 값 dict)]."""
    assert name not in BATCH, name
    BATCH[name] = dict(name=name, gens=gens, runs=runs, cols=cols, kw=kw)


def register():
    # ---- 대조 0: 규칙 고정
    for L in (20, 40, 80, 160):
        add("대조0", f"L{L}", unit="나라", L=L, fixed_rule=True)
    for x0 in (0.13, 0.40):
        add("대조0", f"L40 처음{x0*100:.0f}%", unit="나라", L=40, x0=x0, fixed_rule=True)
    add("대조0", "L40 충격", unit="나라", L=40, fixed_rule=True, twins=TW3)
    add("대조0", "L40 충격3", unit="나라", L=40, fixed_rule=True, twins=TW3B)

    # ---- 기본 격자: 단위 3 x a 4 x q 4, e = 0.1과 e = 0(설계 점검 25). 1,600세대
    for e in (0.1, 0.0):
        for u, a, q in GRID:
            add("격자", f"e{e:g} {T(u, a, q)}", gens=1600, unit=u, a=a, q=q, e=e)
    # ---- 핵심 조건: 더 길게(6,400세대), 더 큰 판(L 160)
    for u in ("집", "동네"):
        for q in QS:
            add("긴", T(u, 1.0, q), gens=6400, unit=u, a=1.0, q=q)
        for q in (1.0, 0.5):
            add("긴", T(u, 0.0, q), gens=6400, unit=u, a=0.0, q=q)
    for u, a, q in (("집", 1.0, 1.0), ("집", 1.0, 0.5), ("동네", 1.0, 0.5)):
        add("긴", "e0 " + T(u, a, q), gens=6400, unit=u, a=a, q=q, e=0.0)
    for u, a, q in (("동네", 1.0, 1.0), ("동네", 1.0, 0.1), ("집", 1.0, 1.0), ("집", 1.0, 0.5)):
        add("큰판", T(u, a, q), gens=1600, unit=u, a=a, q=q, L=160)

    # ---- 규모: L 20, 80은 격자 전체, L 160은 a = 1인 칸
    for L in (20, 80):
        for u, a, q in GRID:
            add("규모", f"L{L} {T(u, a, q)}", unit=u, a=a, q=q, L=L)
    for u, a, q in GRID:
        if a == 1.0:
            add("규모", f"L160 {T(u, a, q)}", unit=u, a=a, q=q, L=160)

    # ---- band 0 / 1 / 4%p (2%p는 격자), 쉬는 자리를 맞춘 짝(설계 점검 13)
    for band in (0.0, 0.01, 0.04):
        for u, a, q in GRID:
            add("band", f"band{band*100:g} {T(u, a, q)}", unit=u, a=a, q=q, band=band)
    for u in UNITS:
        for q in (1.0, 0.5):
            add("짝", T(u, 0.5, q) + " band1", gens=800, unit=u, a=0.5, q=q, band=0.01)
            add("짝", T(u, 0.2, q) + " band0.4", gens=800, unit=u, a=0.2, q=q, band=0.004)

    # ---- e 0.3 (0과 0.1은 격자), e < 0과 효과 한도(설계 점검 8)
    for u, a, q in GRID:
        add("e", f"e0.3 {T(u, a, q)}", unit=u, a=a, q=q, e=0.3)
    for u, a, q in KEY:
        add("지적8", f"e-0.05 {T(u, a, q)}", gens=800, unit=u, a=a, q=q, e=-0.05)
    for u in UNITS:
        for q in QS:
            add("지적8", f"한도0.3 {T(u, 1.0, q)}", gens=800, unit=u, a=1.0, q=q, cap=0.3)

    # ---- 따라 하기
    for u in ("집", "동네"):
        for a in AS:
            for q in QS:
                for kappa in (0.2, 0.5):
                    for kind in ("성과", "남들"):
                        add("따라", f"{kind} k{kappa:g} {T(u, a, q)}", unit=u, a=a, q=q, kappa=kappa, copy=kind)
        for q in (1.0, 0.5, 0.1):
            for kappa in (0.2, 0.5):
                add("따라+", f"성과(앞) k{kappa:g} {T(u, 1.0, q)}", unit=u, a=1.0, q=q, kappa=kappa, copy="성과", copy_when="앞")
                add("따라+", f"무작위 k{kappa:g} {T(u, 1.0, q)}", unit=u, a=1.0, q=q, kappa=kappa, copy="무작위")
            add("따라+", f"무작위(앞) k0.5 {T(u, 1.0, q)}", unit=u, a=1.0, q=q, kappa=0.5, copy="무작위", copy_when="앞")
            add("따라+", f"남들(올림) k0.5 {T(u, 1.0, q)}", unit=u, a=1.0, q=q, kappa=0.5, copy="남들", median_tie="올림")
            add("따라+", f"남들(내림) k0.5 {T(u, 1.0, q)}", unit=u, a=1.0, q=q, kappa=0.5, copy="남들", median_tie="내림")
            if u == "집":
                add("따라+", f"형제 성과 k0.5 {T(u, 1.0, q)}", unit=u, a=1.0, q=q, kappa=0.5, copy="성과", copy_link="형제")
                add("따라+", f"형제 성과(앞) k0.5 {T(u, 1.0, q)}", unit=u, a=1.0, q=q, kappa=0.5, copy="성과", copy_link="형제", copy_when="앞")
                add("따라+", f"형제 무작위 k0.5 {T(u, 1.0, q)}", unit=u, a=1.0, q=q, kappa=0.5, copy="무작위", copy_link="형제")

    # 결과를 본 뒤에 더한 것(읽기 절에 적음): 집 단위에서 따라 하기가 치닫기를 '멈추는지'는 400세대로 말할 수 없어 1,600세대로 다시 돌린다
    for q in (1.0, 0.5):
        for kind in ("성과", "남들", "무작위"):
            add("따라긴", f"{kind} k0.2 {T('집', 1.0, q)}", gens=1600, unit="집", a=1.0, q=q, kappa=0.2, copy=kind)

    # ---- 충격 쌍둥이
    for u, a, q in GRID:
        add("충격", T(u, a, q), gens=800, unit=u, a=a, q=q, twins=TW3)
    for u in UNITS:
        for a, q in ((1.0, 1.0), (1.0, 0.5), (0.0, 1.0)):
            add("충격+", "3배 " + T(u, a, q), unit=u, a=a, q=q, twins=TW3B)
            for L in (20, 80):
                add("충격+", f"L{L} " + T(u, a, q), unit=u, a=a, q=q, L=L, twins=TW3)
    add("충격+", "L160 나라 a1 q1", unit="나라", a=1.0, q=1.0, L=160, twins=TW3)
    add("충격+", "L160 나라 a1 q1 band0.39", unit="나라", a=1.0, q=1.0, L=160, band=0.5 * STEP56, twins=TW3)
    add("충격+", "L160 동네 a1 q1", unit="동네", a=1.0, q=1.0, L=160, twins=TW3)

    # ---- 시작
    for r0 in (2, 10):
        for u, a, q in GRID:
            add("시작", f"r0={r0} {T(u, a, q)}", gens=800, unit=u, a=a, q=q, r0=r0)
            add("시작", f"r0={r0} 첫세대쉼 {T(u, a, q)}", unit=u, a=a, q=q, r0=r0, first_fix=False)
    for x0 in (0.13, 0.40):
        for u, a, q in GRID:
            add("시작", f"처음{x0*100:.0f}% {T(u, a, q)}", unit=u, a=a, q=q, x0=x0)
    for u in ("집", "동네"):
        for a in AS:
            for q in QS:
                add("시작", f"고르게 {T(u, a, q)}", gens=800, unit=u, a=a, q=q, r_init="고르게")
    for u in ("집", "동네"):
        for L in (20, 80):
            for r0 in (2, 10):
                add("시작+", f"L{L} r0={r0} {T(u, 1.0, 1.0)}", unit=u, a=1.0, q=1.0, r0=r0, L=L)

    # ---- 혼인 '나'
    for u, a, q in GRID:
        add("혼인나", T(u, a, q), gens=800, unit=u, a=a, q=q, marriage="나")

    # ---- 설계 점검이 더하라고 한 대조(지적 번호)
    for u, a, q in KEY:
        for p_up in (0.3, 0.1):
            add("지적1", f"p_up{p_up:g} {T(u, a, q)}", gens=800, unit=u, a=a, q=q, p_up=p_up)
        add("지적1", f"반대방향 {T(u, a, q)}", gens=800, unit=u, a=a, q=q, direction=-1)
        add("지적7", f"비례걸음 {T(u, a, q)}", gens=800, unit=u, a=a, q=q, mode="비례걸음")
        for S in (2, 3):
            add("지적14", f"S{S} {T(u, a, q)}", gens=800, unit=u, a=a, q=q, step=S)
        for tname, tv in (("0.6x", 0.6 * TAU), ("0", 0.0)):
            add("지적15", f"tau{tname} {T(u, a, q)}", gens=800, unit=u, a=a, q=q, tau=tv)
        for z in (1.0, 2.0):
            n = {"집": 18, "동네": 50, "나라": 3200}[u]
            add("지적20", f"z{z:g} {T(u, a, q)}", gens=800, unit=u, a=a, q=q, jitter=True,
                band=z * math.sqrt(TAU * (1 - TAU) / n))
    for u in UNITS:
        add("지적2", f"풀기쉬움 {u} a1", gens=800, unit=u, a=1.0, q=2.0, p_up=0.5)
        add("지적2", f"쌓임0.05 {u} a1 q1", gens=800, unit=u, a=1.0, q=1.0, drift=0.05)
        for theta in (0.02, 0.1):
            for a, q in ((1.0, 0.5), (1.0, 0.1), (1.0, 0.0), (0.0, 0.5)):
                add("지적3", f"온도{theta:g} {T(u, a, q)}", gens=800, unit=u, a=a, q=q, theta=theta)
        for a in (0.5, 0.0):
            for q in (1.0, 0.5):
                add("지적4", f"w0.2 {T(u, a, q)}", gens=800, unit=u, a=a, q=q, w=0.2)
        for q in (1.0, 0.5):
            add("지적4", f"a1.5 {T(u, 1.5, q)}", gens=800, unit=u, a=1.5, q=q)
        for g in (0.5, 1.0, 3.0):
            for a in (1.0, 0.0):
                add("지적12", f"비례 g{g:g} {u} a{a:g}", gens=800, unit=u, a=a, q=1.0, mode="비례", g=g)
        for a in (1.0, 0.0):
            for q in (1.0, 0.5):
                add("지적20", f"흔들림 {T(u, a, q)}", gens=800, unit=u, a=a, q=q, jitter=True)
            for q in (1.0, 0.5, 0.1):
                add("지적25", f"끊음 {T(u, a, q)}", gens=800, unit=u, a=a, q=q, see="끊음", L=(20 if u == "나라" else 40))
    for q in (1.0, 0.5):
        add("지적20", f"동점넘음 {T('동네', 0.0, q)}", gens=800, unit="동네", a=0.0, q=q, tie="넘음")
    # 지적 16, 17: 보는 사람 수를 맞춘 대조. L 60(3, 5, 10으로 나누어떨어지고 혼인 '가'라 4의 배수일 필요가 없다)
    for a in (1.0, 0.0):
        for q in QS:
            add("크기", f"집 a{a:g} q{q:g}", gens=1600, unit="집", a=a, q=q, L=60)
            for b in (3, 5, 10):
                add("크기", f"동네{b}x{b} a{a:g} q{q:g}", gens=1600, unit="동네", block=b, a=a, q=q, L=60)
    for q in QS:
        add("크기", f"e0 집 a1 q{q:g}", gens=1600, unit="집", a=1.0, q=q, L=60, e=0.0)
        add("크기", f"e0 동네3x3 a1 q{q:g}", gens=1600, unit="동네", block=3, a=1.0, q=q, L=60, e=0.0)
    for u in ("집", "동네"):
        for a in (1.0, 0.0):
            for q in (1.0, 0.5):
                add("지적17", f"전체를봄 {T(u, a, q)}", gens=800, unit=u, a=a, q=q, see="나라")
                add("지적19", f"바닥없음 {T(u, a, q)}", gens=800, unit=u, a=a, q=q, floor=None)
        for q in (0.1, 0.0):
            add("지적19", f"위끝15 {T(u, 1.0, q)}", gens=800, unit=u, a=1.0, q=q, rmax=15)
    for a in (1.0, 0.0):
        for q in QS:
            for mem in ("사람평균", "사람하나"):
                add("지적18", f"{mem} {T('집', a, q)}", gens=1600, unit="집", a=a, q=q, memory=mem)

    # ---- 나라 단위를 수로 뽑는 묶음
    NS = (400, 1600, 6400, 25600, 102400)
    cols = [dict(N=N, a=1.0, q=q, band=k * STEP56, bk=k) for k in (0, 0.25, 0.5, 0.75, 1.5, 2.5, 5) for q in (1.0, 0.5) for N in NS]
    addc("나라 band훑기", gens=1600, cols=cols)
    cols = [dict(N=N, a=a, q=q, band=0.02) for a in AS for q in QS for N in NS]
    addc("나라 격자", gens=1600, cols=cols)
    addc("나라 격자 e0", gens=1600, cols=cols, e=0.0)
    cols = [dict(N=N, a=a, q=q, band=0.02) for a in AS for q in QS for N in (400, 1600)]
    addc("나라 격자 긴", gens=12800, cols=cols)
    cols = [dict(N=N, a=a, q=q, band=0.02, r0=r0) for r0 in (2, 5, 10) for a in AS for q in (1.0, 0.5, 0.0) for N in (400, 1600, 25600)]
    addc("나라 시작", gens=1600, cols=cols)
    addc("나라 시작 첫세대쉼", gens=1600, cols=cols, first_fix=False)
    cols = [dict(N=N, a=a, q=q, band=0.02) for a in (1.0, 0.0) for q in QS for N in (1600, 25600)]
    for n in (18, 50, 200):
        addc(f"나라 {n}명만봄", gens=1600, cols=cols, see_n=n)
    cols = ([dict(N=N, a=1.0, q=q, band=0.02, tau=tv, tname=tn) for tn, tv in (("x*(5)", TAU), ("0.6x", 0.6 * TAU), ("0", 0.0))
             for q in (1.0, 0.5) for N in (1600, 102400)]
            + [dict(N=N, a=1.0, q=q, band=0.003, tau=0.5 * (TAU + float(xstar(6))), tname="5와6사이") for q in (1.0, 0.5) for N in (1600, 102400)])
    addc("나라 tau", gens=800, cols=cols)
    addc("나라 tau0 e0", gens=800, cols=[dict(N=N, a=1.0, q=q, band=0.02, tau=0.0, tname="0") for q in (1.0, 0.5) for N in (1600, 102400)], e=0.0)
    cols = [dict(N=N, a=1.0, q=q, band=0.02, step=S) for S in (1, 2, 3) for q in (1.0, 0.5) for N in NS]
    addc("나라 걸음", gens=1600, cols=cols)
    cols = [dict(N=N, a=a, q=1.0, band=0.0, g=g) for g in (0.5, 1.0, 1.3, 1.4, 2.6, 2.7, 3.0) for a in (1.0, 0.0) for N in (1600, 102400)]
    addc("나라 비례", gens=800, cols=cols, mode="비례")
    cols = [dict(N=N, a=1.0, q=q, band=0.02) for q in QS for N in (400, 1600)]
    addc("나라 P3", gens=20000, cols=cols)
    cols = [dict(N=N, a=1.0, q=q, band=0.02, shock=s) for s in (1.5, 3.0, 0.67) for q in (1.0, 0.5) for N in (1600, 25600, 102400)]
    addc("나라 충격", gens=800, cols=cols, shock_gen=SHOCK_GEN)

    seeds = [cond_seed(n) for n in list(CONDS) + list(BATCH)]
    assert len(set(seeds)) == len(seeds), "씨앗이 겹치는 조건이 있다"


# ============================================================================================
# (2) 계산
# ============================================================================================
def win(t):
    return max(1, int(round(0.05 * t)))


def tstats(y, t0, t1):
    """y [세대, 세계]. t0+1..t1세대에서 세계마다: 그냥 표준편차, ln t 추세를 뺀 표준편차, 1·2·4세대 상관, ln t에 대한 기울기."""
    t = np.arange(t0 + 1, t1 + 1)
    z = y[t0 + 1:t1 + 1].astype(float)
    lt = np.log(t)
    lt = lt - lt.mean()
    zc = z - z.mean(axis=0)
    b = (lt[:, None] * zc).sum(axis=0) / (lt ** 2).sum()
    res = zc - b * lt[:, None]
    v = (res ** 2).mean(axis=0)
    ac = {}
    with np.errstate(invalid="ignore", divide="ignore"):
        for lag in (1, 2, 4):
            ac[lag] = float(np.nanmean(np.where(v > 0, (res[lag:] * res[:-lag]).mean(axis=0) / v, np.nan))) if (v > 0).any() else np.nan
    return dict(raw=float(z.std(axis=0).mean()), det=float(res.std(axis=0).mean()), ac=ac,
                slope=float(b.mean()), slope_se=float(b.std(ddof=1) / math.sqrt(len(b))),
                tavg_sdw=float(z.mean(axis=0).std(ddof=1)))


def measure(o, kw, gens):
    x, rbar = o["x"], o["rbar"]
    C, W = x.shape[1], x.shape[2]
    m = dict(gens=gens, U=o["U"], n_see=o["n_see"], tau=o["tau"], twins=o["twins"], W=W, kw=kw)
    for k in ("x", "rbar", "rsd", "up", "dn", "cp", "floor", "rmax"):
        v = o[k][:, 0].astype(float)
        ok = ~np.isnan(v)
        cnt = ok.sum(axis=1)
        m["t_" + k] = (np.where(ok, v, 0.0).sum(axis=1) / np.maximum(cnt, 1)).astype(np.float32)
        m["t_" + k][cnt == 0] = np.nan
    m["t_x_sdw"] = x[:, 0].std(axis=1, ddof=1).astype(np.float32)
    m["t_rbar_sdw"] = rbar[:, 0].std(axis=1, ddof=1).astype(np.float32)
    marks = [t for t in MARKS if t <= gens]
    m["marks"] = marks
    m["rb"] = {t: rbar[t - win(t) + 1:t + 1, 0].mean(axis=0) for t in marks}
    m["xb"] = {t: x[t - win(t) + 1:t + 1, 0].mean(axis=0) for t in marks}
    m["sb"] = {t: o["rsd"][t - win(t) + 1:t + 1, 0].mean(axis=0) for t in marks}
    m["rb_at"] = {t: rbar[t, 0].copy() for t in marks}
    m["x_at"] = {t: x[t, 0].copy() for t in marks}
    fl = {}
    for nm, (t0, t1) in (("h400", (200, 400)), ("hT", (gens // 2, gens))):
        if t1 <= gens:
            fl[nm] = dict(x=tstats(x[:, 0], t0, t1), r=tstats(rbar[:, 0], t0, t1))
    m["fl"] = fl
    h0 = gens // 2
    m["act_up"] = float(o["up"][h0 + 1:, 0].mean())
    m["act_dn"] = float(o["dn"][h0 + 1:, 0].mean())
    m["act400_up"] = float(o["up"][201:401, 0].mean())
    m["act400_dn"] = float(o["dn"][201:401, 0].mean())
    m["floor_end"] = float(o["floor"][gens - win(gens) + 1:, 0].mean())
    m["rmax_end"] = float(o["rmax"][gens, 0].mean())
    m["rmax_t"] = {t: float(o["rmax"][t, 0].mean()) for t in marks}
    m["floor_t"] = {t: float(o["floor"][t, 0].mean()) for t in marks}
    # 스냅숏
    unit = kw.get("unit", "동네")
    L = kw.get("L", 40)
    side = L if unit == "집" else (L // kw.get("block", 5) if unit == "동네" else 1)
    sn = {}
    for t, r in o["snap"].items():
        r0_ = r[0]
        d = dict(hist=np.bincount(np.clip(np.rint(r0_), 0, 120).astype(np.int64).ravel(), minlength=121),
                 over=float(np.mean(o["over"][t, 0])), sd=float(r0_.std(axis=1).mean()), mean=float(r0_.mean()))
        if side >= 4 and o["U"] > 1:
            d.update(spatial_stats(r0_, side))
        if (t - 100) in o["snap"]:
            d["rank100"] = rank_corr(o["snap"][t - 100][0], r0_)
        sn[t] = d
    m["snap"] = sn
    # 쌍둥이
    if C > 1:
        tw = {}
        for c in range(1, C):
            dr = (rbar[:, c] - rbar[:, 0]).astype(float)
            dx = (x[:, c] - x[:, 0]).astype(float)
            d = dict(dr_mean=dr.mean(axis=1).astype(np.float32), dr_se=(dr.std(axis=1, ddof=1) / math.sqrt(W)).astype(np.float32),
                     dr_abs=np.abs(dr).mean(axis=1).astype(np.float32), dx_mean=dx.mean(axis=1).astype(np.float32),
                     dx_se=(dx.std(axis=1, ddof=1) / math.sqrt(W)).astype(np.float32), dx_abs=np.abs(dx).mean(axis=1).astype(np.float32),
                     up_shock=float(o["up"][SHOCK_GEN, c].mean()), dn_shock=float(o["dn"][SHOCK_GEN, c].mean()),
                     up_base=float(o["up"][SHOCK_GEN, 0].mean()), dn_base=float(o["dn"][SHOCK_GEN, 0].mean()))
            if (gens in o["snap"]) and o["U"] > 1:
                d["unit_diff"] = float((o["snap"][gens][c] != o["snap"][gens][0]).mean())
            tw[o["twins"][c]] = d
        m["tw"] = tw
    return m


def run_board(c):
    t0 = time.time()
    kw = dict(c["kw"])
    gens = c["gens"]
    o = simulate(seed=cond_seed(c["name"]), gens=gens, runs=WORLDS, shock_gen=SHOCK_GEN,
                 snaps=tuple(t for t in SNAPS if t <= gens), **kw)
    m = measure(o, kw, gens)
    m["secs"] = time.time() - t0
    return c["name"], m


def run_batch(b):
    t0 = time.time()
    cols = b["cols"]
    keys = ("N", "a", "q", "band", "r0", "tau", "step", "g", "shock")
    arr = {k: np.array([c[k] for c in cols], dtype=float) for k in keys if k in cols[0]}
    gens = b["gens"]
    o = simulate_country(seed=cond_seed(b["name"]), gens=gens, runs=b["runs"], **arr, **b["kw"])
    x, r = o["x"], o["r"]
    W = x.shape[1]
    m = dict(gens=gens, cols=cols, W=W, kw=b["kw"])
    marks = [t for t in MARKS if t <= gens]
    m["marks"] = marks
    m["rb"] = {t: r[t - win(t) + 1:t + 1].mean(axis=0) for t in marks}          # (세계, 조건)
    m["xb"] = {t: x[t - win(t) + 1:t + 1].mean(axis=0) for t in marks}
    m["r_at"] = {t: r[t].copy() for t in marks}
    P = x.shape[2]
    fl = {}
    for nm, (a0, a1) in (("h400", (200, 400)), ("hT", (gens // 2, gens))):
        if a1 <= gens:
            fl[nm] = [dict(x=tstats(x[:, :, j], a0, a1), r=tstats(r[:, :, j], a0, a1)) for j in range(P)]
    m["fl"] = fl
    h0 = gens // 2
    m["act_up"] = o["up"][h0 + 1:].mean(axis=0)
    m["act_dn"] = o["dn"][h0 + 1:].mean(axis=0)
    m["act_all_up"] = o["up"][1:].mean(axis=0)
    m["act_all_dn"] = o["dn"][1:].mean(axis=0)
    rr = np.clip(np.rint(r[h0 + 1:]), 0, 60).astype(np.int64)
    m["hist"] = np.stack([np.bincount(rr[:, :, j].ravel(), minlength=61) for j in range(P)])
    m["r_tmean"] = r[h0 + 1:].mean(axis=(0, 1))
    m["x_tmean"] = x[h0 + 1:].mean(axis=(0, 1))
    m["t_r"] = r.mean(axis=1).astype(np.float32)            # [세대, 조건]
    m["t_x"] = x.mean(axis=1).astype(np.float32)
    if "shock_gen" in b["kw"]:
        m["r_before"] = r[SHOCK_GEN - 1].copy()
    m["secs"] = time.time() - t0
    return b["name"], m


def cost(c):
    kw = c["kw"]
    L = kw.get("L", 40)
    return (L / 40.0) ** 2 * c["gens"] / 400.0 * len(kw.get("twins", (1,))) * (1.3 if kw.get("unit") == "집" else 1.0)


def _job(item):
    kind, c = item
    return run_board(c) if kind == "판" else run_batch(c)


def compute(only_missing=False):
    res = {}
    if only_missing and os.path.exists(PKL):
        with open(PKL, "rb") as f:
            res = pickle.load(f)["res"]
    jobs = [("판", c) for n, c in CONDS.items() if n not in res]
    jobs.sort(key=lambda j: -cost(j[1]))
    jobs = [("수", b) for n, b in BATCH.items() if n not in res] + jobs
    tot = sum(cost(c) for k, c in jobs if k == "판")
    print(f"돌릴 조건 {len(jobs)}개 (판 {sum(k == '판' for k, _ in jobs)}, 수 묶음 {sum(k == '수' for k, _ in jobs)}). "
          f"어림한 계산량 {tot:.0f}(L 40, 400세대 한 번 = 1)", flush=True)
    t0 = time.time()
    done = 0
    with Pool(8) as pool:
        for name, m in pool.imap_unordered(_job, jobs, chunksize=1):
            res[name] = m
            done += 1
            if done % 50 == 0 or m["secs"] > 60:
                print(f"  {done}/{len(jobs)}  {time.time() - t0:6.0f}초  방금 끝난 것: {name} ({m['secs']:.0f}초)", flush=True)
    wall = time.time() - t0
    meta = dict(wall=wall, cpu=sum(m["secs"] for m in res.values()), n_board=len(CONDS), n_batch=len(BATCH), worlds=WORLDS)
    if only_missing and os.path.exists(PKL):
        with open(PKL, "rb") as f:
            old = pickle.load(f)["meta"]
        meta["wall"] = old.get("wall", 0) + wall
    with open(PKL, "wb") as f:
        pickle.dump(dict(res=res, meta=meta), f, protocol=4)
    print(f"계산 끝. 벽시계 {wall:.0f}초, 코어 시간 합 {meta['cpu']:.0f}초. → {PKL}", flush=True)


if __name__ == "__main__":
    register()
    if "--표만" not in sys.argv:
        compute(only_missing="--빠진것" in sys.argv)
    import changing_rules_tables
    changing_rules_tables.write_all(sys.modules["__main__"])
