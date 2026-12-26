#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""inherited_advantage: 쌓이는 우위(앞선 집이 더 앞서게 됨)  (2026-12-23)

규칙은 모두 AI가 정했다. 확률 10/22/35%는 예시 숫자다. 조사 결과가 아니다.

묻는 것
  모이는 모델(부모 영향만 있으면 '안 됨' 비율이 13.18%로 모인다)에
  "집의 형편이 물려지고, 형편과 됨됨이가 서로를 키운다"는 기제를 넣으면
  집 사이의 차이가 어느 값에서 멈추는가, 끝없이 벌어지는가. 무엇이 그것을 가르는가.

규칙
  1. 나라에는 부부(집)가 N쌍 있다. 집마다 형편 w가 있다(로그 눈금의 재산·지위 같은 것. 0이 기준).
  2. 부부마다 자녀가 둘이다. 자녀가 '안 됨'일 확률 p는
         logit(p) = a_k - kappa * w_부모집
     k는 부모 중 '안 됨'인 사람 수(0, 1, 2), a_k = logit(10%, 22%, 35%).
     kappa = 0 이면 형편이 됨됨이에 영향을 주지 않고, 원래 모델(10/22/35%)과 똑같다.
     두 자녀는 같은 p로 따로 뽑는다.
  3. 자녀가 어른이 됐을 때의 형편
         w_자녀 = h * w_부모집 + g * (됨이면 +1, 안 됨이면 -1) + tau * 표준정규
     h는 물려받는 정도, g는 됨됨이가 형편을 바꾸는 크기, tau = 0.3 은 운.
  4. 짝 맺기: 첫째는 집에 남고 둘째가 다른 집으로 옮겨 간다(그래서 집 수는 늘 N).
     남는 사람들을 형편 순으로 줄 세우고, 옮겨 가는 사람들을 '점수' 순으로 줄 세워 같은 순위끼리 맺는다.
         점수 = m * (옮겨 가는 사람의 형편을 그 세대 안에서 표준화한 값) + sqrt(1 - m^2) * 표준정규
     m = 0 이면 점수가 순전히 운이라 무작위 짝, m = 1 이면 형편 순위대로 짝.
     형편이 정규분포에 가까우면 부부 형편의 상관이 m이 된다(실제 상관은 재서 표 A3에 적는다).
  5. 부부의 형편 = 두 사람 형편의 평균. 부부의 k = 두 사람 중 '안 됨'인 사람 수.
  6. 처음: 모든 집의 형편 0, 어른 한 사람 한 사람이 13.18%의 확률로 '안 됨'(원래 모델이 모이는 값).

격자
  h 0.5, 0.8, 1.0 / kappa 0, 0.5, 1.0 / g 0, 0.3 / m 0, 0.6, 0.9, 1.0 / tau 0.3  -> 72조건, 400세대.
  대조(기제 끔)는 kappa = 0, g = 0 (형편은 물려지지만 됨됨이와 서로 아무 영향이 없다).

명세가 모호해서 AI가 가장 단순한 쪽으로 정한 것
  - 형편 w는 절대 눈금이다. 나라 평균과 견준 상대 눈금으로 바꾸지 않았다.
    그래서 g > 0 이면 '됨'이 많은 나라는 평균 형편이 저절로 올라간다.
  - 세대는 겹치지 않는다. 사람 수는 늘지도 줄지도 않는다. 남녀 구분은 없다(첫째/둘째만 있다).
  - 'm = 부부 형편의 상관'은 위 4번의 점수 방식으로 만들었다.
  - 재는 시점: t세대의 '안 됨' 비율 = t번째로 태어난 자녀 2N명 중 '안 됨'의 비율.
    t세대의 집 사이 형편 차이 = 그 자녀들이 이룬 부부 N쌍의 형편 표준편차.
    '형편 아래(위) 10% 집 아이의 안 됨 비율' = 부모 집 형편이 아래(위) 10%인 집에서 t번째로 태어난 아이들.
  - 위 10% 몫은 exp(w)를 재산으로 보고 잰다.
  - 두 무리(두 봉우리) 판정: 한 세계의 집들을 형편 순으로 줄 세우고, 두 무리로 가장 잘 갈리는 자리
    (무리 사이의 차이가 가장 큰 자리. 작은 쪽에도 집이 3채 이상)에서 나눈다.
    갈림 정도 D = 두 무리 평균의 차이 / 무리 안 표준편차.
    한 봉우리인 분포는 D가 3.5를 넘지 않는다(정규분포 2.65, 고른분포 3.46). D >= 5 이면 '두 무리로 갈림'.
    함께 적는 BC(두 봉우리 계수) = (왜도^2 + 1) / 첨도. 정규분포 0.33, 두 점으로 갈리면 1.
  - 시간 출렁임(자 2)은 201~400세대 구간에서 곧은 추세를 빼고 남은 것의 표준편차로 잰다.
    한쪽으로 흘러간 양(추세)은 따로 적는다.

명세와 달라진 점 (스크립트 전체를 10분 안에 끝내기 위해)
  - 세계 수: N=400 과 N=6,400 은 40개, N=102,400 은 8개.
  - N=102,400 은 72조건 중 16조건만 돌린다.
      미리 정한 12개: h 0.8, 1.0 x m 0, 0.9, 1.0 x (대조 / 다 켬 kappa=1, g=0.3)
      작게 돌려 본 뒤 고른 h=1.0 의 4개: (kappa 0.5, g 0.3, m 0.6), (kappa 1, g 0.3, m 0.6),
                                        (kappa 1, g 0, m 1), (kappa 0, g 0.3, m 1)
  - 덧붙인 것 1: 시작점을 바꾼 실험(모든 집 형편 -3, 어른의 90%가 '안 됨'. N=6,400, 세계 4개).
    도착하는 모습이 시작에 달렸는지(자 4)를 보려는 것이다.
  - 덧붙인 것 2: AI가 고른 규칙 두 가지를 달리 정해 본 확인(표 O. 다 켬 8조건, N=6,400, 세계 8개).
      (가) 짝 맺기 점수를 형편 '값'이 아니라 형편 '순위'로 만든다.
           점수 = m * (형편 순위를 정규분포 점수로 바꾼 값) + sqrt(1 - m^2) * 표준정규
           본 규칙에서는 두 무리가 멀어지면 무리 사이의 짝이 저절로 끊기지만, 이 규칙에서는 아무리 멀어도 순위가 가까우면 맺어진다.
      (나) 됨됨이가 형편의 절대 높이가 아니라 나라 평균과의 차이를 따른다.
           logit(p) = a_k - kappa * (w_부모집 - 그 세대 나라 평균 형편)
  - '씨앗만 다른 세계'는 씨앗 하나에서 서로 독립인 난수 줄을 세계 수만큼 뽑아 만든다.

속도를 위한 구현(규칙은 바꾸지 않는다)
  - 계산은 32비트 실수. 한 사람의 형편 값 맨 끝 비트(약 천만분의 일 크기)를 '안 됨' 표시로 쓴다.
    그러면 사람들을 형편 순으로 줄 세울 때 정렬 한 번이면 됨됨이가 함께 따라온다.
  - 옮겨 가는 사람은 64비트 정수 하나로 만든다(위 절반 = 점수, 아래 절반 = 위의 형편 값). 이것도 정렬 한 번.
  - 이 빠른 방식이 느린(곧이곧대로) 방식과 같은 답을 내는지 표 A1에서 검산한다.

쓰는 법
  /usr/bin/python3 inherited_advantage.py            -> results/inherited_advantage.txt 에 쓴다
  프로세스 8개로 나눠 돈다. 2026-12-23에 다른 시뮬레이션들과 함께 돌렸을 때 약 4분 걸렸다.
  씨앗은 (조건, 규모, 묶음)마다 정해져 있어 다시 돌려도 같은 숫자가 나온다.
"""
import math
import os
import sys
import time
import numpy as np
from multiprocessing import Pool

# ----------------------------------------------------------------------------- 설정
P_BASE = np.array([0.10, 0.22, 0.35])
A_K = np.log(P_BASE / (1 - P_BASE)).astype(np.float32)       # logit(10%, 22%, 35%)
X0 = (0.76 - (0.76 ** 2 - 0.004) ** 0.5) / 0.02              # 원래 모델이 모이는 값 0.1318
TAU = 0.3
T = 400
CHECK = (25, 50, 100, 200, 400)
HS = (0.5, 0.8, 1.0)
KAPPAS = (0.0, 0.5, 1.0)
GS = (0.0, 0.3)
MS = (0.0, 0.6, 0.9, 1.0)
CONDS = [(h, ka, g, m) for h in HS for ka in KAPPAS for g in GS for m in MS]   # 72조건
NS = (400, 6400, 102400)
WORLDS = {400: 40, 6400: 40, 102400: 8}
BIG_CONDS = [(h, ka, g, m) for h in (0.8, 1.0) for (ka, g) in ((0.0, 0.0), (1.0, 0.3)) for m in (0.0, 0.9, 1.0)]
BIG_CONDS += [(1.0, 0.5, 0.3, 0.6), (1.0, 1.0, 0.3, 0.6), (1.0, 1.0, 0.0, 1.0), (1.0, 0.0, 0.3, 1.0)]
ALT_N, ALT_W, ALT_W0, ALT_X0 = 6400, 4, -3.0, 0.90           # 시작점을 바꾼 실험
VAR_CONDS = [(h, 1.0, 0.3, m) for h in (0.8, 1.0) for m in MS]   # 규칙을 달리 정해 보는 확인(다 켬 8조건)
VAR_N, VAR_W = 6400, 8
D_SPLIT = 5.0                                                # 갈림 정도 D가 이 값 이상이면 '두 무리'
SEED = 20261223
F4 = np.float32
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "inherited_advantage.txt")


# ----------------------------------------------------------------------------- 도구
def pack(w, bad):
    """형편 값(32비트 실수)의 맨 끝 비트에 '안 됨'(1) / '됨'(0)을 적는다. w를 그 자리에서 고친다."""
    u = w.view(np.uint32)
    u &= np.uint32(0xFFFFFFFE)
    u |= bad
    return w


def order_key(score):
    """32비트 실수를, 크기 순서가 그대로 유지되는 32비트 정수로 바꾼다(음수는 비트를 모두 뒤집고, 0 이상은 맨 윗비트를 켠다)."""
    u = score.view(np.uint32)
    return np.where(score < 0, ~u, u | np.uint32(0x80000000))


_SCORES = {}


def normal_scores(N):
    """순위 0..N-1 을 정규분포 점수로 바꾼 표(가장 낮은 순위가 가장 작은 값)."""
    if N not in _SCORES:
        xs = np.linspace(-6.0, 6.0, 24001)
        cdf = 0.5 * (1.0 + np.array([math.erf(v / math.sqrt(2.0)) for v in xs]))
        _SCORES[N] = np.interp((np.arange(N) + 0.5) / N, cdf, xs).astype(F4)
    return _SCORES[N]


def split2(srt, nmin=3):
    """형편 순으로 줄 세운 집들(세계 x 집)을 두 무리로 가장 잘 갈리는 자리에서 나눈다.

    돌려주는 것: 갈림 정도 D(두 무리 평균의 차이 / 무리 안 표준편차), 작은 무리가 차지하는 몫.
    """
    W, N = srt.shape
    d = srt - srt.mean(axis=1, keepdims=True)
    c1 = np.cumsum(d, axis=1)
    c2 = np.cumsum(d * d, axis=1)
    nL = np.arange(1, N, dtype=np.float64)
    nR = N - nL
    sL = c1[:, :-1]
    sR = c1[:, -1:] - sL
    between = (sL / nL - sR / nR) ** 2 * nL * nR             # 무리 사이의 차이(크기를 곱한 것)
    between[:, :nmin - 1] = -1.0
    between[:, N - nmin:] = -1.0
    i = np.argmax(between, axis=1)
    r = np.arange(W)
    muL = sL[r, i] / nL[i]
    muR = sR[r, i] / nR[i]
    vL = c2[r, i] / nL[i] - muL ** 2
    vR = (c2[r, -1] - c2[r, i]) / nR[i] - muR ** 2
    D = np.abs(muL - muR) / np.sqrt(np.maximum((vL + vR) / 2.0, 1e-300))
    return D, np.minimum(nL[i], nR[i]) / N


def run_worlds(h, kappa, g, m, N, W, seed, w0=0.0, x0=X0, gens=T, plain=None, rank=False, relative=False):
    """같은 조건의 세계 W개를 한꺼번에 돌린다(줄 하나가 세계 하나).

    plain 은 검산용이다. 둘 다 '안 됨' 여부를 따로 들고 다니며 argsort로 곧이곧대로 짝을 맺는다.
      "same": 형편 값의 끝 비트만 빠른 방식과 똑같이 맞춘다 -> 빠른 방식과 한 치도 다르지 않아야 한다.
      "free": 비트를 전혀 건드리지 않는다 -> 미세한 차이가 동률 근처의 순서를 바꿔 세계가 달라지므로, 통계로 견준다.
    rank, relative 는 표 O의 확인용이다(머리말 '덧붙인 것 2'의 (가), (나)).
    """
    assert not (plain and rank)
    rank = rank and 0.0 < m < 1.0
    rng = np.random.default_rng(seed)
    shape = (W, N)
    hh, kap, gg, tau = F4(h), F4(kappa), F4(g), F4(TAU)
    mm, nn = F4(m), F4(np.sqrt(max(0.0, 1.0 - m * m)))
    q = N // 10
    wH = np.full(shape, w0, dtype=F4)
    k = (rng.random(shape, dtype=F4) < x0).astype(np.intp) + (rng.random(shape, dtype=F4) < x0)
    x = np.empty((W, gens + 1)); mH = np.empty((W, gens + 1)); sH = np.empty((W, gens + 1))
    x[:, 0] = k.sum(axis=1) / (2.0 * N); mH[:, 0] = w0; sH[:, 0] = 0.0
    ck = {name: np.full((W, len(CHECK)), np.nan) for name in ("low", "top", "rho", "share", "bc", "dsep", "msh")}
    for t in range(1, gens + 1):
        # 규칙 2: 자녀 둘의 됨됨이
        ref = wH.mean(axis=1, keepdims=True) if relative else F4(0.0)
        with np.errstate(over="ignore"):
            p = 1.0 / (1.0 + np.exp(kap * (wH - ref) - A_K[k]))
        b1 = rng.random(shape, dtype=F4) < p
        b2 = rng.random(shape, dtype=F4) < p
        # 규칙 3: 자녀의 형편
        base = hh * wH
        w1 = base + np.where(b1, -gg, gg) + tau * rng.standard_normal(shape, dtype=F4)
        w2 = base + np.where(b2, -gg, gg) + tau * rng.standard_normal(shape, dtype=F4)
        x[:, t] = (np.count_nonzero(b1, axis=1) + np.count_nonzero(b2, axis=1)) / (2.0 * N)
        j = CHECK.index(t) if t in CHECK else -1
        if j >= 0:
            part = np.partition(wH, (q - 1, N - q), axis=1)
            low = wH <= part[:, q - 1:q]
            top = wH >= part[:, N - q:N - q + 1]
            kb = b1.astype(np.int8) + b2
            ck["low"][:, j] = (kb * low).sum(axis=1) / (2.0 * low.sum(axis=1))
            ck["top"][:, j] = (kb * top).sum(axis=1) / (2.0 * top.sum(axis=1))
        # 규칙 4: 짝 맺기
        if m < 1.0:
            e = rng.standard_normal(shape, dtype=F4)
            if rank:
                score = None                                  # 형편 순으로 줄 세운 뒤에 만든다(아래)
            elif m > 0.0:
                mu = w2.mean(axis=1, keepdims=True)
                sd = np.maximum(w2.std(axis=1, keepdims=True), F4(1e-12))
                score = (mm / sd) * (w2 - mu) + nn * e
            else:
                score = e
        if plain:
            if plain == "same":
                pack(w1, b1); pack(w2, b2)
            o1 = np.argsort(w1, axis=1, kind="stable")
            c1 = np.take_along_axis(w1, o1, axis=1); s1 = np.take_along_axis(b1, o1, axis=1)
            if m >= 1.0:
                o2 = np.argsort(w2, axis=1, kind="stable")
            elif plain == "same":
                o2 = np.lexsort((w2.view(np.uint32), score), axis=1)   # 점수 순, 점수가 똑같으면 빠른 방식과 같은 차례
            else:
                o2 = np.argsort(score, axis=1, kind="stable")
            c2 = np.take_along_axis(w2, o2, axis=1); s2 = np.take_along_axis(b2, o2, axis=1)
            k = s1.astype(np.intp) + s2
        else:
            c1 = pack(w1, b1)
            c1.sort(axis=1)                                   # 남는 사람: 형편 순
            if m >= 1.0:
                c2 = pack(w2, b2)
                c2.sort(axis=1)                               # 옮겨 가는 사람: 형편 순
            else:
                c2 = pack(w2, b2)
                if rank:
                    c2.sort(axis=1)                           # 형편 순으로 세우면 자리가 곧 순위
                    score = mm * normal_scores(N) + nn * e
                key = order_key(score).astype(np.uint64)      # 위 절반: 점수
                key <<= np.uint64(32)
                key |= c2.view(np.uint32)                     # 아래 절반: 형편 값(+ '안 됨' 표시)
                key.sort(axis=1)                              # 옮겨 가는 사람: 점수 순
                key &= np.uint64(0xFFFFFFFF)
                c2 = key.astype(np.uint32).view(F4)
            k = ((c1.view(np.uint32) & np.uint32(1)) + (c2.view(np.uint32) & np.uint32(1))).astype(np.intp)
        # 규칙 5: 새 부부
        wH = (c1 + c2) * F4(0.5)
        mH[:, t] = wH.mean(axis=1)
        sH[:, t] = wH.std(axis=1)
        if j >= 0:
            a = c1.astype(np.float64); b = c2.astype(np.float64)
            a -= a.mean(axis=1, keepdims=True); b -= b.mean(axis=1, keepdims=True)
            ck["rho"][:, j] = (a * b).sum(axis=1) / np.sqrt((a * a).sum(axis=1) * (b * b).sum(axis=1))
            srt = np.sort(wH, axis=1).astype(np.float64)
            ex = np.exp(srt - srt[:, -1:])
            ck["share"][:, j] = ex[:, N - q:].sum(axis=1) / ex.sum(axis=1)
            d = srt - srt.mean(axis=1, keepdims=True)
            m2 = (d ** 2).mean(axis=1); m3 = (d ** 3).mean(axis=1); m4 = (d ** 4).mean(axis=1)
            ck["bc"][:, j] = (m3 ** 2 / m2 ** 3 + 1.0) / (m4 / m2 ** 2)
            ck["dsep"][:, j], ck["msh"][:, j] = split2(srt)
    if not np.isfinite(wH).all():
        raise FloatingPointError("형편 값이 터졌다: %r" % ((h, kappa, g, m, N),))
    out = {"x": x, "mH": mH, "sH": sH}
    out.update(ck)
    return out


def work(task):
    kind, ci, N, chunk, W = task
    h, ka, g, m = CONDS[ci]
    seed = np.random.SeedSequence([SEED, {"std": 0, "alt": 1, "rank": 2, "rel": 3}[kind], ci, N, chunk])
    if kind == "alt":
        res = run_worlds(h, ka, g, m, N, W, seed, w0=ALT_W0, x0=ALT_X0)
    elif kind == "rank":
        res = run_worlds(h, ka, g, m, N, W, seed, rank=True)
    elif kind == "rel":
        res = run_worlds(h, ka, g, m, N, W, seed, relative=True)
    else:
        res = run_worlds(h, ka, g, m, N, W, seed)
    return (kind, ci, N, chunk), res


def make_tasks():
    """(종류, 조건 번호, 규모, 묶음 번호, 묶음 안 세계 수). 한 묶음이 한 번에 다루는 집이 13만 채를 넘지 않게 나눈다."""
    def chunks(kind, ci, N, W):
        per = max(1, min(W, 131072 // N))
        return [(kind, ci, N, c, min(per, W - c * per)) for c in range((W + per - 1) // per)]

    tasks = []
    for ci, c in enumerate(CONDS):
        if c in BIG_CONDS:
            tasks += chunks("std", ci, 102400, WORLDS[102400])
    for ci in range(len(CONDS)):
        tasks += chunks("std", ci, 6400, WORLDS[6400])
    for ci in range(len(CONDS)):
        tasks += chunks("alt", ci, ALT_N, ALT_W)
    for ci, c in enumerate(CONDS):
        if c in VAR_CONDS:
            tasks += chunks("rel", ci, VAR_N, VAR_W)
            if 0.0 < c[3] < 1.0:
                tasks += chunks("rank", ci, VAR_N, VAR_W)
    for ci in range(len(CONDS)):
        tasks += chunks("std", ci, 400, WORLDS[400])
    return tasks


# ----------------------------------------------------------------------------- 표
def label(c):
    h, ka, g, m = c
    return "h=%.1f κ=%.1f g=%.1f m=%.1f" % (h, ka, g, m)


def is_control(c):
    return c[1] == 0.0 and c[2] == 0.0


def name(c):
    return label(c) + (" (대조)" if is_control(c) else "")


def wobble(series):
    """201~400세대 구간(세계 x 200)에서 곧은 추세를 빼고 남은 출렁임의 표준편차와, 그 구간에서 흘러간 양. 세계 평균."""
    n = series.shape[1]
    t = np.arange(n) - (n - 1) / 2.0
    dev = series - series.mean(axis=1, keepdims=True)
    slope = (dev * t).sum(axis=1) / (t * t).sum()
    resid = dev - slope[:, None] * t
    return np.sqrt((resid ** 2).sum(axis=1) / (n - 2)).mean(), (slope * n).mean()


def main():
    t0 = time.time()
    lines = []

    def say(s=""):
        lines.append(s)

    # ---- 돌리기
    tasks = make_tasks()
    res = {}
    nproc = min(8, os.cpu_count() or 1)
    with Pool(nproc) as pool:
        done = 0
        for key, r in pool.imap_unordered(work, tasks, chunksize=1):
            kind, ci, N, chunk = key
            slot = res.setdefault((kind, ci, N), {})
            for nm, arr in r.items():
                slot.setdefault(nm, []).append((chunk, arr))
            done += 1
            if done % 40 == 0:
                sys.stderr.write("  %d / %d 묶음, %.0f초\n" % (done, len(tasks), time.time() - t0))
    for slot in res.values():
        for nm in list(slot):
            slot[nm] = np.concatenate([a for _, a in sorted(slot[nm], key=lambda z: z[0])], axis=0)
    t_run = time.time() - t0

    def R(ci, N, kind="std"):
        return res.get((kind, ci, N))

    def jx(t):
        return CHECK.index(t)

    W4, W64, WB = WORLDS[400], WORLDS[6400], WORLDS[102400]
    say("inherited_advantage: 쌓이는 우위(앞선 집이 더 앞서게 됨) — 결과")
    say("돌린 날: 2026-12-23. 규칙은 모두 AI가 정했다. 확률 10/22/35%는 예시 숫자다.")
    say("조건 표기: h = 형편을 물려받는 정도, κ = 형편이 됨됨이에 주는 영향, g = 됨됨이가 형편을 바꾸는 크기, m = 끼리끼리 맺는 정도. 운 tau = %.1f." % TAU)
    say("대조(기제 끔) = κ=0, g=0. 세계 수: N=400 은 %d개, N=6,400 은 %d개, N=102,400 은 %d개(%d조건만). 400세대." % (W4, W64, WB, len(BIG_CONDS)))
    say("처음: 모든 집 형편 0, 어른의 13.18%가 '안 됨'. '-' 는 돌리지 않은 칸이다.")
    say("돌리는 데 걸린 시간: %.0f초 (프로세스 %d개)" % (t_run, nproc))
    say()

    # ---- 표 A1: 검산
    say("== 표 A1. 검산: 빠른 방식(비트 묶기 + 정렬 한 번)이 느린 방식(곧이곧대로 argsort)과 같은 답을 내는가 ==")
    say("뜻 (가): 같은 난수, 같은 숫자로 두 방식을 60세대 돌렸을 때의 차이 최대값. 모두 0이면 짝 맺기 계산이 똑같다는 뜻이다. N=2,000, 세계 3개.")
    say("조건 | '안 됨' 비율 차이 최대 | 평균 형편 차이 최대 | 집 사이 표준편차 차이 최대 | 위 10% 몫 차이 최대")
    for c in ((0.8, 1.0, 0.3, 0.6), (1.0, 1.0, 0.3, 1.0), (0.5, 0.5, 0.3, 0.0), (1.0, 0.0, 0.0, 0.9), (1.0, 1.0, 0.3, 0.9)):
        a = run_worlds(*c, 2000, 3, 12345, gens=60)
        b = run_worlds(*c, 2000, 3, 12345, gens=60, plain="same")
        say("%s | %.1e | %.1e | %.1e | %.1e" % (label(c), np.abs(a["x"] - b["x"]).max(), np.abs(a["mH"] - b["mH"]).max(),
                                                np.abs(a["sH"] - b["sH"]).max(), np.nanmax(np.abs(a["share"] - b["share"]))))
    say("뜻 (나): 형편 값의 끝 비트를 표시로 쓰는 것이 결과를 바꾸는가. 비트를 건드리지 않는 방식과 세계 100개씩(N=1,000, 50세대) 돌려 평균 ± 표준오차를 견준다. 차이가 표준오차 두세 배 안이면 같다.")
    say("조건 | '안 됨'% 빠른 방식 | 느린 방식 | 집 사이 표준편차 빠른 방식 | 느린 방식")
    for c in ((0.8, 1.0, 0.3, 0.6), (1.0, 1.0, 0.3, 0.9)):
        a = run_worlds(*c, 1000, 100, 777, gens=50)
        b = run_worlds(*c, 1000, 100, 778, gens=50, plain="free")
        se = lambda v: v.std(ddof=1) / np.sqrt(len(v))
        say("%s | %.3f ± %.3f | %.3f ± %.3f | %.4f ± %.4f | %.4f ± %.4f" % (
            label(c), a["x"][:, 50].mean() * 100, se(a["x"][:, 50]) * 100, b["x"][:, 50].mean() * 100, se(b["x"][:, 50]) * 100,
            a["sH"][:, 50].mean(), se(a["sH"][:, 50]), b["sH"][:, 50].mean(), se(b["sH"][:, 50])))
    say()

    # ---- 표 A2: 대조의 '안 됨' 비율
    say("== 표 A2. 대조(κ=0, g=0)에서 '안 됨' 비율이 원래 모델의 13.18%로 모이는가 ==")
    say("뜻: 형편이 됨됨이와 끊겨 있으면 형편이 어떻게 퍼지든 '안 됨' 비율은 원래 값이어야 한다. 201~400세대와 모든 세계의 평균(%).")
    say("조건 | N=400 | N=6,400 | N=102,400")
    for ci, c in enumerate(CONDS):
        if not is_control(c):
            continue
        cells = []
        for N in NS:
            r = R(ci, N)
            cells.append("%6.2f" % (r["x"][:, 201:].mean() * 100) if r else "-")
        say("%s | %s" % (label(c), " | ".join(cells)))
    say()

    # ---- 표 A3: 실제 부부 상관
    say("== 표 A3. m을 넣었을 때 실제로 나온 부부 형편의 상관 ==")
    say("뜻: 짝 맺기 규칙이 뜻한 만큼 끼리끼리를 만들었는지 본다. 400세대의 값(세계 평균). '대조' 는 대조 12조건 가운데, '전체' 는 돌린 모든 조건 가운데 가장 작은 값 ~ 가장 큰 값. 형편이 두 무리로 갈린 조건에서는 m보다 훨씬 커진다(같은 무리끼리만 맺게 되므로).")
    say("m | 대조 N=400 | 대조 N=6,400 | 전체 N=400 | 전체 N=6,400 | 전체 N=102,400")
    for m in MS:
        cells = []
        for only_control, N in ((True, 400), (True, 6400), (False, 400), (False, 6400), (False, 102400)):
            v = [R(ci, N)["rho"][:, jx(400)].mean() for ci, c in enumerate(CONDS)
                 if c[3] == m and R(ci, N) and (is_control(c) or not only_control)]
            cells.append("%.4f ~ %.4f" % (min(v), max(v)) if v else "-")
        say("%.1f | %s" % (m, " | ".join(cells)))
    say()

    # ---- 표 B: 대조
    say("== 표 B. 대조(κ=0, g=0): 형편만 물려지고 됨됨이와는 아무 영향이 없을 때 ==")
    say("뜻: 기제를 끈 바탕. 집 사이 형편 표준편차가 세대에 따라 어떻게 되는지(세계 평균), 그리고 '안 됨' 비율. '식' = 운^2 (1+m)/2 / (1 - h^2 (1+m)/2) 의 제곱근. 분모가 0이면(h=1, m=1) 멈춤값이 없어 '끝없음'.")
    say("조건 | N | 표준편차 25세대 | 50 | 100 | 200 | 400 | 식으로 구한 멈춤값 | 400세대 '안 됨'% (세계 평균 ± 세계 사이 표준편차)")
    for ci, c in enumerate(CONDS):
        if not is_control(c):
            continue
        for N in NS:
            r = R(ci, N)
            if not r:
                continue
            den = 1 - c[0] ** 2 * (1 + c[3]) / 2
            th = "끝없음" if den <= 1e-9 else "%.3f" % np.sqrt(TAU ** 2 * (1 + c[3]) / 2 / den)
            say("%s | %7s | %s | %s | %5.2f ± %.2f" % (label(c), format(N, ","), " | ".join("%7.3f" % r["sH"][:, t].mean() for t in CHECK), th,
                                                       r["x"][:, 400].mean() * 100, r["x"][:, 400].std(ddof=1) * 100))
    say()

    # ---- 표 C~H: 5개 시점의 여섯 가지 (N=6,400, 72조건)
    def verdict(r):
        ratio = r["sH"][:, 400].mean() / r["sH"][:, 200].mean()
        if ratio < 1.05:
            return ratio, "멈춤"
        if ratio < 1.25:
            return ratio, "느리게 벌어짐"
        return ratio, "계속 벌어짐"

    say("== 표 C. (자 3) 집 사이 형편의 표준편차: 시간이 갈수록 커지는가 (N=6,400, 세계 %d개 평균) ==" % W64)
    say("뜻: 한 세계 안에서 집과 집의 차이. '400/200' 은 200세대에서 400세대 사이에 몇 배가 됐는가(1.00 = 멈춤, 1.41 = 제곱근으로 커짐, 2.00 = 곧게 커짐). 판정: 1.05 미만 멈춤, 1.25 미만 느리게 벌어짐, 그 이상 계속 벌어짐.")
    say("조건 | 25세대 | 50 | 100 | 200 | 400 | 400/200 | 판정")
    for ci, c in enumerate(CONDS):
        r = R(ci, 6400)
        ratio, v = verdict(r)
        say("%s | %s | %.2f | %s" % (name(c), " | ".join("%8.3f" % r["sH"][:, t].mean() for t in CHECK), ratio, v))
    say()

    say("== 표 C2. 규모에 따라 결과 자체가 달라지는가: 400세대의 집 사이 형편 표준편차와 나라의 '안 됨' 비율(세계 평균) ==")
    say("뜻: 나라가 커지면 닿는 값이 바뀌는지 본다(퍼짐이 아니라 값 자체). 괄호는 400/200 배수(1.00 = 멈춤).")
    say("조건 | 표준편차 N=400 | N=6,400 | N=102,400 | '안 됨'% N=400 | N=6,400 | N=102,400")
    for ci, c in enumerate(CONDS):
        cs, cx = [], []
        for N in NS:
            r = R(ci, N)
            if not r:
                cs.append("-"); cx.append("-")
                continue
            cs.append("%7.3f (%.2f)" % (r["sH"][:, 400].mean(), verdict(r)[0]))
            cx.append("%6.2f" % (r["x"][:, 400].mean() * 100))
        say("%s | %s | %s" % (name(c), " | ".join(cs), " | ".join(cx)))
    say()

    def five(title, meaning, fn, fmt):
        say(title)
        say(meaning)
        say("조건 | 25세대 | 50 | 100 | 200 | 400")
        for ci, c in enumerate(CONDS):
            r = R(ci, 6400)
            say("%s | %s" % (name(c), " | ".join(fmt % fn(r, t) for t in CHECK)))
        say()

    five("== 표 D. 위 10%% 집이 가진 몫(%%) (N=6,400, 세계 %d개 평균) ==" % W64,
         "뜻: exp(형편)을 재산으로 볼 때 잘사는 열 집 중 한 집이 나라 재산의 몇 %를 갖는가. 모두 같으면 10, 한쪽이 다 가지면 100.",
         lambda r, t: r["share"][:, jx(t)].mean() * 100, "%6.1f")
    five("== 표 E. 나라의 '안 됨' 비율(%%) (N=6,400, 세계 %d개 평균) ==" % W64,
         "뜻: 나라 전체의 평균. 원래 모델은 13.18. 집 사이 차이가 벌어져도 이 값이 그대로인 조건이 있는지 표 C와 견줘 본다.",
         lambda r, t: r["x"][:, t].mean() * 100, "%6.2f")
    five("== 표 F. 형편 아래 10%% 집 아이의 '안 됨' 비율(%%) (N=6,400, 세계 %d개 평균) ==" % W64,
         "뜻: 형편이 가장 나쁜 열 집 중 한 집에서 태어난 아이가 '안 됨'이 되는 비율.",
         lambda r, t: r["low"][:, jx(t)].mean() * 100, "%6.2f")
    five("== 표 G. 형편 위 10%% 집 아이의 '안 됨' 비율(%%) (N=6,400, 세계 %d개 평균) ==" % W64,
         "뜻: 형편이 가장 좋은 열 집 중 한 집에서 태어난 아이가 '안 됨'이 되는 비율. 표 F와의 차이가 집안에 따른 갈림이다.",
         lambda r, t: r["top"][:, jx(t)].mean() * 100, "%6.2f")

    def split_stats(r, t=400):
        flag = r["dsep"][:, jx(t)] >= D_SPLIT
        msh = r["msh"][:, jx(t)][flag] * 100
        return flag.mean() * 100, (msh.mean() if len(msh) else np.nan), (msh.std(ddof=1) if len(msh) > 1 else np.nan)

    say("== 표 H. 형편의 분포가 두 봉우리(두 무리)로 갈리는가 (N=6,400, 세계 %d개) ==" % W64)
    say("뜻: 두 무리로 판정(갈림 정도 D >= %.0f)된 세계의 비율(%%)을 시점마다. 그 뒤는 400세대의 D(세계 평균. 한 봉우리면 2.6~3.5), 갈린 세계에서 작은 무리가 집의 몇 %%인가, BC(정규분포 0.33, 두 점으로 갈리면 1)." % D_SPLIT)
    say("조건 | 25세대 | 50 | 100 | 200 | 400 | D(400세대) | 작은 무리의 몫% | BC(400세대)")
    for ci, c in enumerate(CONDS):
        r = R(ci, 6400)
        fl, ms, _ = split_stats(r)
        say("%s | %s | %7.2f | %s | %.2f" % (name(c), " | ".join("%4.0f" % split_stats(r, t)[0] for t in CHECK),
                                             r["dsep"][:, jx(400)].mean(), ("%6.2f" % ms) if np.isfinite(ms) else "-", r["bc"][:, jx(400)].mean()))
    say()

    say("== 표 H2. 두 무리로 갈리는 것이 규모에 달렸는가 (400세대) ==")
    say("뜻: 어느 규모에서든 한 세계라도 갈린 조건만 적는다. 칸마다 '갈린 세계의 비율% / 작은 무리의 몫%(갈린 세계 평균 ± 세계 사이 표준편차)'. 작은 나라에서 비율이 0과 100 사이면, 같은 조건인데 어떤 세계는 갈리고 어떤 세계는 안 갈린 것이다.")
    say("조건 | N=400 (%d개) | N=6,400 (%d개) | N=102,400 (%d개)" % (W4, W64, WB))
    for ci, c in enumerate(CONDS):
        st = [split_stats(R(ci, N)) if R(ci, N) else None for N in NS]
        if not any(s and s[0] > 0 for s in st):
            continue
        cells = []
        for s in st:
            if s is None:
                cells.append("-")
            elif s[0] == 0:
                cells.append("0 / -")
            else:
                cells.append("%.0f / %.3f ± %s" % (s[0], s[1], ("%.3f" % s[2]) if np.isfinite(s[2]) else "-"))
        say("%s | %s" % (name(c), " | ".join(cells)))
    say()

    # ---- 표 I: (자 1) 세계 사이의 퍼짐과 규모
    def spread_table(title, meaning, getter, scale, fmt, floor=False):
        say(title)
        say(meaning)
        head = "조건 | N=400 | N=6,400 | N=102,400 | 줄어든 배수 400→6,400 | 6,400→102,400"
        if floor:
            head += " | 우연의 바닥 대비 N=400 | N=6,400 | N=102,400"
        say(head)
        for ci, c in enumerate(CONDS):
            sds, fl = [], []
            for N in NS:
                r = R(ci, N)
                if not r:
                    sds.append(np.nan); fl.append(np.nan)
                    continue
                v = getter(r)
                sds.append(v.std(ddof=1) * scale)
                xb = r["x"][:, 400].mean()
                fl.append(v.std(ddof=1) / np.sqrt(xb * (1 - xb) / (2 * N)) if 0 < xb < 1 else np.nan)
            cells = [(fmt % s) if np.isfinite(s) else "-" for s in sds]
            r1 = "%.1f" % (sds[0] / sds[1]) if sds[1] > 0 else "-"
            r2 = "%.1f" % (sds[1] / sds[2]) if np.isfinite(sds[2]) and sds[2] > 0 else "-"
            row = "%s | %s | %s | %s" % (name(c), " | ".join(cells), r1, r2)
            if floor:
                row += " | " + " | ".join(("%.2f" % f) if np.isfinite(f) else "-" for f in fl)
            say(row)
        say()

    say("(자 1) 아래 세 표에서 '줄어든 배수'가 4.0 이면 규모가 16배 될 때 퍼짐이 1/4, 곧 1/sqrt(규모)로 줄어든 것이다(우연이 평균에 묻힘). 1.0 이면 규모를 키워도 퍼짐이 남는 것이다.")
    say("세계 수가 %d/%d/%d개라 표준편차 자체의 오차가 각각 11%%/11%%/27%%쯤 있다. 배수는 400→6,400 에서 3.4~4.7, 6,400→102,400 에서 2.6~6.1 사이면 4와 구별되지 않는다." % (W4, W64, WB))
    say()
    spread_table("== 표 I1. (자 1) 세계 사이의 퍼짐: 400세대 '안 됨' 비율의 세계 사이 표준편차(%p) ==",
                 "뜻: 같은 조건, 씨앗만 다른 세계들이 400세대에 닿은 '안 됨' 비율이 서로 얼마나 다른가. '우연의 바닥 대비' = 2N명을 그 비율로 한 번 뽑을 때 생기는 표준편차의 몇 배인가(1 안팎이면 뽑기 우연뿐).",
                 lambda r: r["x"][:, 400], 100, "%7.3f", floor=True)
    spread_table("== 표 I2. (자 1) 세계 사이의 퍼짐: 400세대 '집 사이 형편 표준편차'의 세계 사이 표준편차 ==",
                 "뜻: 집 사이의 벌어진 정도 자체가 세계마다 얼마나 다른가.",
                 lambda r: r["sH"][:, 400], 1, "%8.4f")
    spread_table("== 표 I3. (자 1) 세계 사이의 퍼짐: 400세대 '나라 평균 형편'의 세계 사이 표준편차 ==",
                 "뜻: 나라 전체의 형편 수준이 세계마다 얼마나 다른가.",
                 lambda r: r["mH"][:, 400], 1, "%8.4f")

    # ---- 표 J: (자 2) 시간 출렁임
    def wobble_table(title, meaning, nm, scale, fmt, floor=False):
        say(title)
        say(meaning)
        say("조건 | N=400 | N=6,400 | N=102,400")
        for ci, c in enumerate(CONDS):
            cells = []
            for N in NS:
                r = R(ci, N)
                if not r:
                    cells.append("-")
                    continue
                wob, drift = wobble(r[nm][:, 201:])
                cell = fmt % (wob * scale)
                if floor:
                    xb = r["x"][:, 201:].mean()
                    cell += " (%.2f)" % (wob / np.sqrt(xb * (1 - xb) / (2 * N))) if 0 < xb < 1 else " (-)"
                cells.append(cell + " / " + ("%+" + fmt[1:]) % (drift * scale))
            say("%s | %s" % (name(c), " | ".join(cells)))
        say()

    say("(자 2) 아래 세 표의 칸은 '출렁임 / 흘러간 양'. 출렁임 = 201~400세대에서 곧은 추세를 빼고 남은 시간 표준편차(세계 평균). 흘러간 양 = 그 200세대 동안 추세가 옮겨 간 크기(세계 평균, 부호 있음).")
    say()
    wobble_table("== 표 J1. (자 2) 시간에 따른 출렁임: 나라의 '안 됨' 비율(%p) ==",
                 "뜻: 자리를 잡은 뒤에도 나라의 평균이 계속 움직이는가. 괄호는 우연의 바닥(2N명을 한 번 뽑을 때의 표준편차)의 몇 배인가. 1 안팎이면 매 세대의 뽑기 우연뿐이고, 규모가 16배면 1/4이 된다.",
                 "x", 100, "%.3f", floor=True)
    wobble_table("== 표 J2. (자 2) 시간에 따른 출렁임: 나라 평균 형편 ==",
                 "뜻: 나라 전체의 형편 수준이 자리를 잡는가, 흘러가는가.", "mH", 1, "%.4f")
    wobble_table("== 표 J3. (자 2) 시간에 따른 출렁임: 집 사이 형편 표준편차 ==",
                 "뜻: 집 사이의 차이가 자리를 잡는가, 흘러가는가(흘러간 양이 0보다 크면 201~400세대에도 벌어지는 중).", "sH", 1, "%.4f")

    # ---- 표 K: (자 3) 세계 사이 퍼짐의 시간 변화
    def world_spread_time(title, meaning, nm, scale, fmt, N):
        say(title)
        say(meaning)
        say("조건 | 25세대 | 50 | 100 | 200 | 400 | 400/25")
        for ci, c in enumerate(CONDS):
            r = R(ci, N)
            v = [r[nm][:, t].std(ddof=1) * scale for t in CHECK]
            say("%s | %s | %s" % (name(c), " | ".join(fmt % s for s in v), ("%.1f" % (v[-1] / v[0])) if v[0] > 0 else "-"))
        say()

    world_spread_time("== 표 K1. (자 3) 세계들 사이의 차이가 시간이 갈수록 커지는가: '안 됨' 비율의 세계 사이 표준편차(%%p), N=400, 세계 %d개 ==" % W4,
                      "뜻: 같은 조건의 세계들이 시간이 갈수록 서로 멀어지는가. '400/25' 가 1 안팎이면 멀어지지 않는 것이다(세계 40개라 0.7~1.4는 1과 구별되지 않는다).", "x", 100, "%6.2f", 400)
    world_spread_time("== 표 K2. (자 3) 세계들 사이의 차이: '나라 평균 형편'의 세계 사이 표준편차, N=400, 세계 %d개 ==" % W4,
                      "뜻: 나라의 형편 수준이 세계마다 시간이 갈수록 멀어지는가. 제곱근으로 커지면 400/25 = 4.", "mH", 1, "%7.4f", 400)
    world_spread_time("== 표 K3. (자 3) 세계들 사이의 차이: '나라 평균 형편'의 세계 사이 표준편차, N=6,400, 세계 %d개 ==" % W64,
                      "뜻: 표 K2와 같은 것을 16배 큰 나라에서. 값이 표 K2의 1/4이면 규모가 우연을 묻는 것이다.", "mH", 1, "%7.4f", 6400)

    # ---- 표 L: (자 4) 시작점
    say("== 표 L. (자 4) 시작을 바꾸면 다른 곳에 닿는가 (N=6,400, 400세대) ==")
    say("뜻: 보통 시작(모든 집 형편 0, '안 됨' 13.18%%, 세계 %d개)과 나쁜 시작(모든 집 형편 %.0f, '안 됨' %.0f%%, 세계 %d개)이 닿은 곳. 같으면 도착하는 모습이 하나, 다르면 시작을 기억하는 것이다." % (W64, ALT_W0, ALT_X0 * 100, ALT_W))
    say("판정: '안 됨' 비율이 1%p 넘게 다르면 '됨됨이가 시작을 기억', 평균 형편이 0.3 넘게 다르면 '형편이 시작을 기억'.")
    say("조건 | '안 됨'% 보통 시작 | 나쁜 시작 | 평균 형편 보통 시작 | 나쁜 시작 | 집 사이 표준편차 보통 시작 | 나쁜 시작 | 판정")
    memory = {}
    for ci, c in enumerate(CONDS):
        a, b = R(ci, 6400), R(ci, ALT_N, "alt")
        xa, xb = a["x"][:, 400].mean() * 100, b["x"][:, 400].mean() * 100
        ma, mb = a["mH"][:, 400].mean(), b["mH"][:, 400].mean()
        sa, sb = a["sH"][:, 400].mean(), b["sH"][:, 400].mean()
        tags = []
        if abs(xa - xb) > 1.0:
            tags.append("됨됨이가 시작을 기억")
        if abs(ma - mb) > 0.3:
            tags.append("형편이 시작을 기억")
        memory[ci] = tags
        say("%s | %6.2f | %6.2f | %8.3f | %8.3f | %7.3f | %7.3f | %s" % (
            name(c), xa, xb, ma, mb, sa, sb, ", ".join(tags) if tags else "같은 곳"))
    say()

    # ---- 표 M: 세계들의 끝값 범위 (자 4)
    say("== 표 M. (자 4) 같은 시작에서 세계마다 다른 곳에 닿는가: 400세대 '안 됨' 비율의 최소 ~ 최대(%) ==")
    say("뜻: 씨앗만 다른 세계들의 끝값이 한 덩어리인지, 둘로 갈리는지. 범위가 세계 사이 표준편차(표 I1)의 4~5배 안이면 한 덩어리다.")
    say("조건 | N=400 (%d개) | N=6,400 (%d개) | N=102,400 (%d개)" % (W4, W64, WB))
    for ci, c in enumerate(CONDS):
        cells = []
        for N in NS:
            r = R(ci, N)
            cells.append("%6.2f ~ %6.2f" % (r["x"][:, 400].min() * 100, r["x"][:, 400].max() * 100) if r else "-")
        say("%s | %s" % (name(c), " | ".join(cells)))
    say()

    # ---- 표 O: 규칙을 달리 정해 본 확인
    say("== 표 O. 덧붙인 확인: AI가 고른 규칙 두 가지를 달리 정하면 결과가 달라지는가 (다 켬 κ=1, g=0.3. N=6,400, 400세대) ==")
    say("뜻: 본 규칙의 결과가 규칙을 고른 방식 탓인지 본다. (가) 순위 점수 = 짝 맺기 점수를 형편 '값' 대신 '순위'로 만든다(무리 사이가 아무리 멀어도 순위가 가까우면 맺어진다. m=0 과 m=1 은 본 규칙과 같아 돌리지 않았다). (나) 평균 대비 = 됨됨이가 형편의 절대 높이가 아니라 나라 평균과의 차이를 따른다.")
    say("본 규칙은 세계 %d개, 바꾼 규칙은 %d개. '출렁임' = 201~400세대 '안 됨' 비율의 시간 표준편차(추세 뺌)가 우연의 바닥의 몇 배인가. '세계 사이' = 400세대 '안 됨' 비율의 세계 사이 표준편차(%%p)." % (W64, VAR_W))
    say("조건 | 규칙 | 집 사이 표준편차(400세대) | 400/200 | 나라 '안 됨'% | 아래10% 아이 | 위10% 아이 | 갈린 세계% | 작은 무리의 몫% | 출렁임 | 세계 사이")
    for ci, c in enumerate(CONDS):
        if c not in VAR_CONDS:
            continue
        for kind, nm in (("std", "본 규칙"), ("rank", "(가) 순위 점수"), ("rel", "(나) 평균 대비")):
            r = R(ci, VAR_N, kind)
            if not r:
                continue
            fl, ms, _ = split_stats(r)
            wob, _ = wobble(r["x"][:, 201:])
            xb = r["x"][:, 201:].mean()
            say("%s | %s | %8.3f | %.2f | %6.2f | %6.2f | %6.2f | %4.0f | %s | %s | %.3f" % (
                label(c), nm, r["sH"][:, 400].mean(), verdict(r)[0], r["x"][:, 400].mean() * 100,
                r["low"][:, jx(400)].mean() * 100, r["top"][:, jx(400)].mean() * 100, fl,
                ("%.2f" % ms) if np.isfinite(ms) else "-",
                ("%.2f" % (wob / np.sqrt(xb * (1 - xb) / (2 * VAR_N)))) if 0 < xb < 1 else "-",
                r["x"][:, 400].std(ddof=1) * 100))
    say()

    # ---- 표 N: 요약
    say("== 표 N. 요약: 조건마다 닿은 모습 (N=6,400 기준) ==")
    say("뜻: 표 C(벌어짐), 표 H(두 무리), 표 L(시작 기억), 표 E·F·G(나라 평균과 집안별 차이)를 한 줄로 모았다. '두 무리' = 세계의 절반 이상이 갈림. '평균 그대로' = 400세대 '안 됨' 비율이 13.18%에서 1%p 안.")
    say("조건 | 집 사이 차이 | 400세대 표준편차 | 갈린 세계% | 나라 '안 됨'% | 아래10% 아이 | 위10% 아이 | 나라 평균 | 시작")
    count = {}
    widen_same = []
    for ci, c in enumerate(CONDS):
        r = R(ci, 6400)
        ratio, v = verdict(r)
        fl = split_stats(r)[0]
        xm = r["x"][:, 400].mean() * 100
        same = "그대로" if abs(xm - X0 * 100) < 1.0 else "달라짐"
        shape = v + (", 두 무리" if fl >= 50 else "")
        count[shape] = count.get(shape, 0) + 1
        if v != "멈춤" and same == "그대로":
            widen_same.append(label(c))
        say("%s | %s | %8.3f | %4.0f | %6.2f | %6.2f | %6.2f | %s | %s" % (
            name(c), shape, r["sH"][:, 400].mean(), fl, xm,
            r["low"][:, jx(400)].mean() * 100, r["top"][:, jx(400)].mean() * 100, same,
            ", ".join(memory[ci]) if memory[ci] else "같은 곳"))
    say()
    say("모습별 조건 수(72조건 중): " + ", ".join("%s %d" % kv for kv in sorted(count.items(), key=lambda z: -z[1])))
    say("집 사이 차이는 벌어지는데 나라의 '안 됨' 비율은 그대로인 조건: " + (" / ".join(widen_same) if widen_same else "없음"))
    for hv in HS:
        n_stop = sum(1 for ci, c in enumerate(CONDS) if c[0] == hv and verdict(R(ci, 6400))[1] == "멈춤")
        n_all = sum(1 for c in CONDS if c[0] == hv)
        say("h=%.1f 인 %d조건 중 집 사이 차이가 멈춘 조건: %d" % (hv, n_all, n_stop))
    say()
    say("전체 걸린 시간: %.0f초" % (time.time() - t0))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    sys.stderr.write("결과: %s (%.0f초)\n" % (OUT, time.time() - t0))


if __name__ == "__main__":
    main()
