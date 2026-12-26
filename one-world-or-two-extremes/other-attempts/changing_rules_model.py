#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""규칙 모델의 몸통: 사람들이 결과를 보고 규칙을 고치는 세계 (2026-12-24)

("명세", "설계 점검", "근거 파일"은 이 저장소에 없는 작업 노트다)
아래 규칙은 모델 안의 약속이다. [현실]에 관한 주장이 아니다. 숫자는 모두 예시다.

글쓴이가 정한 것 (바꾸지 않았다)
  - 사람들이 결과를 보고 규칙을 고친다.
  - 묻는 것: 한 값으로 돌아가지 않는 시뮬레이션이 있는가.
  - 앞선 모델에서 이어받은 것: 사람은 '됨' 아니면 '안 됨'. 자녀가 '안 됨'일 확률은 부모 가운데 '안 됨'이
    0 / 1 / 2명이면 10 / 22 / 35%(예시 숫자). 부부마다 자녀 둘.

근거에서 고른 것 (AI가 근거 파일을 보고 골랐다. 근거의 단단함은 명세의 표와 설계 점검 가~절을 볼 것)
  1. a     기준이 움직이는 정도. ref = a*tau + (1-a)*prev.
  2. q     푸는 확률 / 죄는 확률.
  3. unit  누가 고치는가: '집' / '동네' / '나라'.
  4. kappa 남을 보고 따라 하기. '성과'(결과가 가장 좋은 단위의 규칙) / '남들'(이웃 규칙의 가운데값).
  5. band  눈에 띄어야 고친다(문턱).
  6. e     규칙의 실제 효과. 자녀가 '안 됨'일 확률에 exp(-e*r)을 곱한다. e = 0이면 효과 없음.
  7. 충격   한 세대짜리 사건. 그 세대에 태어나는 자녀의 기본 확률에 배수를 곱한다.
  점검이 짚은 것: "결과가 기준보다 나쁘면 죈다"는 고침의 방향 자체는 근거 파일에서 단단함이 '논쟁'이다.
  이 모델에서 고침의 방향은 근거가 아니라 AI의 가정이다(반대 방향 대조 direction = -1을 넣었다).

AI가 정한 것 (명세 그대로 옮긴 것)
  - 판: L x L, 끝이 반대쪽과 이어짐. 칸마다 집 하나(부부). 동네 = block x block칸(기본 5 x 5).
  - 한 세대: (1) 집마다 자녀 둘이 태어나 자란다. (2) 단위가 방금 자란 자녀들을 본다. (3) 규칙을 고친다.
    (4) 따라 한다. (5) 자녀 하나는 집에 남고 하나는 다른 집으로 가서 부부가 된다(walls_model.py와 같은 약속).
    t세대에 고친 규칙은 t+1세대의 자녀에게 걸린다.
  - 규칙 수준 r: 0 이상의 정수, 위 끝 없음, 처음 r0 = 5. 단위마다 하나.
  - 보는 것 K = 단위가 보는 자녀 가운데 '안 됨'의 수. 집: 자기 집과 둘레 8집(18명), 동네: 그 동네(50명), 나라: 전체.
  - 기준: ref = a*tau + (1-a)*prev. tau = x*(5)(처음 규칙의 균형 비율), prev = 한 세대 전에 본 비율(첫 세대는 tau).
  - 고침: gap = K/n - ref. gap > band면 확률 p_up으로 +1. gap < -band면 확률 q*p_up으로 -1(r = 0이면 안 내림).
  - 충격: shock_gen(기본 100)세대에 태어나는 자녀에게만 기본 확률에 배수를 곱한다. 쌍둥이 세계는 같은 난수를 쓴다.

명세가 모호해서 가장 단순한 쪽으로 정한 것
  a. 문턱 비교는 비율이 아니라 '아이 수'로 한다: D = a*(K - n*tau) + (1-a)*w*(K - K_prev)를 band*n과 견준다.
     딱 같으면(동점) 넘지 않은 것으로 친다(명세의 '>'). 부동소수점 반올림에 답이 달리지 않게 1e-9의 여유를 두었다.
  b. 죄기와 풀기의 주사위는 단위마다 세대마다 하나를 늘 던진다(죌 때는 p_up과, 풀 때는 q*p_up과 견준다).
  c. '성과' 따라 하기: 자기와 이웃 단위 가운데 K가 가장 작은 단위. 같으면 무작위(단위마다 뽑은 작은 난수로 가름).
     자기가 가장 좋으면 아무것도 안 바꾼다. 모든 단위가 같은 순간의 값을 보고 한꺼번에 바꾼다.
  d. '남들' 따라 하기: 이웃(집 8, 동네 4)의 r의 가운데값. 짝수 개라 가운데 두 값이 다르면 둘 중 하나를 무작위로.
     (대조: 늘 큰 쪽 '올림', 늘 작은 쪽 '내림'.)
  e. 동네의 이웃: 동네들이 이루는 격자에서 위아래 좌우 4개(끝이 이어짐).
  f. 혼인 '가': 떠나는 아이들을 나라 전체에서 무작위로 섞는다. 우연히 제 집에 돌아오는 것은 막지 않는다.
  g. 혼인 '나': 판을 4 x 4 묶음으로 나누고(세대마다, 세계마다 나누는 자리를 무작위로 민다) 묶음 안에서 떠나는
     아이들을 섞는다. 모든 혼인이 거리 3 이내이고 빠지는 사람이 없다(점검 40의 제안).
  h. 처음 판: 어른마다 따로 확률 x0로 '안 됨'. x0를 안 주면 x*(5). 조건(씨앗)마다 처음 판을 따로 뽑는다.
  i. 시작 r0가 5가 아닐 때도 tau와 처음 '안 됨' 비율은 x*(5)로 둔다(명세: "tau는 x*(5)로 둔 채").
  j. 충격의 배수는 기본 확률(10/22/35%)에 곱하고, 그 뒤 exp(-e*r)을 곱한다. 확률은 1에서 자른다.
  k. '안 됨'의 비율 x(t) = t세대에 자란 자녀 2 x L x L명 가운데 비율(이들이 t+1세대의 부모다).
  l. 걸음 S > 1일 때 r이 S보다 작으면 0까지만 내린다.
  m. e = 0이면 tau = 13.18%, e = 0.3이면 tau = x*(5; e = 0.3) = 2.36%다(tau의 정의를 그대로 따름).

점검을 받아 바꾸거나 더한 것 (지적 번호. 기본값은 모두 명세 그대로이고, 아래는 켜는 손잡이다)
  1   p_up(죄는 확률), direction = -1(나쁘면 푼다: 반대 방향 대조)
  2   q > 1(푸는 쪽이 쉬움: p_up 0.5, q 2), drift(결과와 무관하게 세대마다 확률 drift로 +1)
  3   theta(온도조절기: r > 5이면 gap과 무관하게 확률 theta*(r-5)로 한 단계 더 푼다. 고침 전의 r로 따진다)
  4   w(기준에 지금 값을 섞음: ref = a*tau + (1-a)*[w*prev + (1-w)*x_obs]), a > 1
  6   copy_link = '형제'(집 단위: 본보기 = 이 집에서 떠난 아이가 간 집)
  7   mode = '비례걸음'(문턱을 넘으면 걸음 수 = |gap| / Delta를 확률 반올림)
  8   e < 0, cap(효과 한도: 곱수 = 1 - cap*(1 - exp(-e*r)))
  12  mode = '비례'(문턱도 정수도 없음: r은 실수, r <- r + g*gap/Delta), simulate_country(사람을 수로 뽑아 큰 나라를 돌림)
  14  step(걸음 크기 S), g(비례 세기), 충격 배수 여러 개
  15  tau(목표를 따로 줌)
  16  unit = '동네', block = 3(겹치지 않는 3 x 3 묶음, 18명. 보는 창과 다스리는 범위가 같음), spatial_stats(이웃 상관, 스펙트럼)
  17  see = '표본'(나라가 고치되 무작위 see_n명만 봄), see = '나라'(집·동네가 고치되 나라 전체를 봄), block 3 / 5 / 10
  18  memory = '사람평균'(새 부부의 r과 prev = 두 사람이 자란 집의 평균, 반정수는 확률 반올림), '사람하나'(둘 중 한 집 것)
  19  floor = None(바닥 없음. 확률은 1에서 자름), rmax(위 끝)
  20  개수로 비교(위 a), tie = '넘음'(동점을 넘은 것으로 침), jitter(문턱에 아이 ±0.5명의 고른 흔들림)
  21  copy_when = '앞'(본보기의 고침 전 r을 베낌)
  22  median_tie(위 d)
  23  first_fix = False(첫 세대는 고치지 않고 본 값만 적는다)
  25  see = '끊음'(단위가 보는 값을 실제 결과와 무관한 Bin(n, tau)로 바꿈: 고리를 끊은 판)
  26  twins에 '뒤집기'(가짜 쌍둥이: 충격 세대에 아이 한 명의 상태만 뒤집음), 쓰임새마다 따로인 난수 흐름
  28  copy = '무작위'(성과를 안 보고 아무 이웃이나 베낌)
  29  r_init = '고르게'(처음 r을 단위마다 2~8에서 고르게)
  30~34 세대마다 죈 몫·푼 몫·바닥 몫·가장 큰 r, 스냅숏의 r 분포와 이웃 상관, 동네별 x의 이항 초과 분산
  37  simulate_country(나라 단위를 판 없이), 38  chain_block(단위 하나의 오르내림 사슬)
  받아들이지 않은 것은 changing_rules.py가 쓰는 결과 파일의 '지적마다의 답'에 까닭과 함께 적었다.

난수: 쓰임새마다 흐름이 따로다(처음 판 / 자녀 / 혼인 / 고침 주사위 / 따라 하기 / 보기 / 기억).
  세대마다 뽑는 개수는 상태와 무관하게 늘 같다. 그래서 쌍둥이는 충격 전까지 완전히 같다.
  쌍둥이 갈래(twins)는 같은 난수를 같이 쓰고, 조건(seed)이 다르면 처음 판과 난수가 모두 다르다.
"""
import math
import zlib

import numpy as np

P_BASE = np.array([0.10, 0.22, 0.35])        # 글쓴이가 정한 예시 숫자
BASE_SEED = 20261224
EPS = 1e-9
R_REF = 5


def cond_seed(name):
    """조건의 이름에서 씨앗을 만든다. 이름이 다르면 씨앗이 다르다(changing_rules.py가 겹침이 없는지 따로 확인한다)."""
    return zlib.crc32(name.encode("utf-8"))


def cross(K, Kprev, n, tau, a=1.0, w=1.0, band=0.02, tie="안넘음", jit=None):
    """문턱을 넘었는가를 '아이 수'로 따진다. 돌려주는 것: (위로 넘음, 아래로 넘음, D).

    D = a*(K - n*tau) + (1-a)*w*(K - Kprev) = n*gap.  위로: D > band*n, 아래로: D < -band*n.
    딱 같으면 tie = '안넘음'이면 안 넘은 것, '넘음'이면 넘은 것. jit는 아이 수 단위의 흔들림(없으면 None).
    """
    D = a * (K - n * tau) + (1.0 - a) * w * (K - Kprev)
    if jit is not None:
        D = D + jit
    T = band * n
    if tie == "안넘음":
        return D > T + EPS, D < -T - EPS, D
    if tie == "넘음":
        return D >= T - EPS, D <= -T + EPS, D
    raise ValueError(tie)


# ============================================================================================ 우연 없는 식
def mult(r, e, cap=None):
    """규칙 수준 r이 '안 됨' 확률에 곱하는 수."""
    m = np.exp(-e * np.asarray(r, dtype=float))
    if cap is not None:
        m = 1.0 - cap * (1.0 - m)
    return m


def fmap(x, m, fac=1.0):
    """우연 없는 식: 부모 세대의 비율 x, 곱수 m → 자녀 세대의 비율."""
    p0 = np.minimum(P_BASE[0] * fac * m, 1.0)
    p1 = np.minimum(P_BASE[1] * fac * m, 1.0)
    p2 = np.minimum(P_BASE[2] * fac * m, 1.0)
    return p0 * (1 - x) ** 2 + 2 * p1 * x * (1 - x) + p2 * x * x


def xstar_closed(r, e=0.1):
    """균형 비율 x*(r)의 닫힌 식(확률이 1에서 잘리지 않을 때): 0.01m x^2 + (0.24m - 1)x + 0.10m = 0."""
    m = mult(r, e)
    b = 1.0 - 0.24 * m
    return 0.2 * m / (b + np.sqrt(b * b - 0.004 * m * m))        # 작은 쪽 근(뺄셈으로 자릿수를 잃지 않는 꼴)


def xstar(r, e=0.1, cap=None, iters=400):
    """균형 비율 x*(r). 식을 되풀이해 구한다(확률이 잘리는 경우에도 쓸 수 있다)."""
    m = mult(r, e, cap)
    x = np.full(np.shape(m), 0.1)
    for _ in range(iters):
        x = fmap(x, m)
    return x if np.ndim(x) else float(x)


def slope_delta(r=R_REF, e=0.1, cap=None, h=1e-4):
    """한 걸음이 균형 비율을 옮기는 크기(r에서의 기울기의 크기)."""
    return abs(float(xstar(r + h, e, cap)) - float(xstar(r - h, e, cap))) / (2 * h)


def damp(r=R_REF, e=0.1, cap=None):
    """규칙이 그대로일 때 벗어남이 한 세대에 몇 배가 되는가(s)."""
    x = float(xstar(r, e, cap))
    m = float(mult(r, e, cap))
    return m * (0.24 + 0.02 * x)


def rest_set(a=1.0, band=0.02, e=0.1, tau=None, rmax=60, step=1, r0=R_REF):
    """나라 단위, 우연 없음: 머물 수 있는 r의 집합 {r : a*|x*(r) - tau| <= band}. step > 1이면 r0에서 닿는 자리만."""
    tau = float(xstar(R_REF, e)) if tau is None else tau
    out = []
    for r in range(0, rmax + 1):
        if step > 1 and (r - r0) % step:
            continue
        if a * abs(float(xstar(r, e)) - tau) <= band + EPS:
            out.append(r)
    return out


def det_country(a=1.0, band=0.02, e=0.1, r0=R_REF, x0=None, tau=None, loosen=True, step=1, gens=400,
                shock_gen=None, shock=1.0, mode="문턱", g=1.0, w=1.0, first_fix=True, cap=None, floor=0.0,
                delta=None, direction=1):
    """나라 단위의 우연 없는 식. loosen = False면 풀지 않는다(q = 0). 돌려주는 것: x[0..gens], r[0..gens]."""
    x_eq = float(xstar(R_REF, e, cap))
    tau = x_eq if tau is None else tau
    x = x_eq if x0 is None else x0
    delta = slope_delta(R_REF, e, cap) if delta is None else delta
    r = float(r0)
    prev = tau
    xs, rs = [x], [r]
    for t in range(1, gens + 1):
        fac = shock if (shock_gen is not None and t == shock_gen) else 1.0
        x = float(fmap(x, float(mult(r, e, cap)), fac))
        gap = a * (x - tau) + (1 - a) * w * (x - prev)
        if first_fix or t > 1:
            if mode == "비례":
                dr = g * gap / delta
                if dr < 0 and not loosen:
                    dr = 0.0
                r = r + direction * dr
            else:
                st = step
                if mode == "비례걸음":
                    st = round(abs(gap) / delta)
                if gap > band + EPS:
                    r = r + st if direction == 1 else (r - st if loosen else r)
                elif gap < -band - EPS:
                    r = (r - st if loosen else r) if direction == 1 else r + st
            if floor is not None:
                r = max(r, floor)
        prev = x
        xs.append(x)
        rs.append(r)
    return np.array(xs), np.array(rs)


# ============================================================================================ 이항 분포 도구
def binom_pmf(n, p):
    """Bin(n, p)의 확률 질량 (n+1,). scipy 없이 로그 감마로."""
    k = np.arange(n + 1)
    if p <= 0:
        out = np.zeros(n + 1)
        out[0] = 1.0
        return out
    if p >= 1:
        out = np.zeros(n + 1)
        out[-1] = 1.0
        return out
    lg = np.array([math.lgamma(v + 1) for v in range(n + 1)])
    logp = lg[n] - lg[k] - lg[n - k] + k * math.log(p) + (n - k) * math.log1p(-p)
    return np.exp(logp)


def tail_probs(n, p, tau, band, tie="안넘음"):
    """K ~ Bin(n, p)일 때 (K - n*tau > band*n일 확률, K - n*tau < -band*n일 확률). 고정 기준(a = 1)용."""
    pmf = binom_pmf(n, p)
    k = np.arange(n + 1)
    d = k - n * tau
    t = band * n
    if tie == "안넘음":
        return float(pmf[d > t + EPS].sum()), float(pmf[d < -t - EPS].sum())
    return float(pmf[d >= t - EPS].sum()), float(pmf[d <= -t + EPS].sum())


def chain_block(n=50, q=1.0, band=0.02, e=0.1, tau=None, p_up=1.0, rmax=80, pool=True, iters=200):
    """동네 단위(a = 1, 혼인 '가')를 단위 하나의 오르내림 사슬로 푼 것(점검 38).

    pool = False: 단위가 본 K ~ Bin(n, x*(r)) (점검의 계산과 같은 가정: 단위가 따로 논다).
    pool = True : 부모의 절반(남은 사람)은 이 단위에서, 절반(온 사람)은 나라 전체에서 자랐다고 보고
                  자녀의 확률을 m(r)*(0.10 + 0.12*(x_loc + xbar) + 0.01*x_loc*xbar)로 둔다. x_loc은 같은 r에서의
                  고정점, xbar는 정지 분포로 평균한 값(스스로 맞을 때까지 되풀이).
    돌려주는 것: dict(pi, rbar, rsd, xbar, move=세대마다 r을 바꾸는 몫)
    """
    tau = float(xstar(R_REF, e)) if tau is None else tau
    rs = np.arange(rmax + 1)
    m = mult(rs, e)
    xbar = tau
    for _ in range(iters if pool else 1):
        if pool:
            xl = np.full(rs.shape, xbar)
            for _ in range(60):
                xl = m * (0.10 + 0.12 * (xl + xbar) + 0.01 * xl * xbar)
            pk = np.minimum(xl, 1.0)
        else:
            pk = xstar(rs, e)
        up = np.empty(rmax + 1)
        dn = np.empty(rmax + 1)
        for r in rs:
            up[r], dn[r] = tail_probs(n, float(pk[r]), tau, band)
        up = up * p_up
        dn = dn * q * p_up
        dn[0] = 0.0
        up[-1] = 0.0
        logpi = np.zeros(rmax + 1)
        for r in range(1, rmax + 1):
            if dn[r] <= 0 or up[r - 1] <= 0:
                logpi[r] = logpi[r - 1] + (50.0 if up[r - 1] > 0 else -50.0)
            else:
                logpi[r] = logpi[r - 1] + math.log(up[r - 1]) - math.log(dn[r])
        pi = np.exp(logpi - logpi.max())
        pi /= pi.sum()
        xnew = float((pi * pk).sum())
        if abs(xnew - xbar) < 1e-12:
            xbar = xnew
            break
        xbar = xnew
    rbar = float((pi * rs).sum())
    return dict(pi=pi, rbar=rbar, rsd=float(np.sqrt((pi * (rs - rbar) ** 2).sum())), xbar=xbar,
                move=float((pi * (up + dn)).sum()), up=up, dn=dn)


# ============================================================================================ 판 도구
def unit_layout(unit, L, block=5):
    """(단위 수, 집 → 단위 번호, 단위가 보는 자녀 수)."""
    N = L * L
    if unit == "집":
        return N, np.arange(N), 18
    if unit == "동네":
        if L % block:
            raise ValueError(f"L {L}이 동네 크기 {block}로 나누어떨어지지 않는다")
        Lb = L // block
        y, x = np.divmod(np.arange(N), L)
        return Lb * Lb, (y // block) * Lb + (x // block), 2 * block * block
    if unit == "나라":
        return 1, np.zeros(N, dtype=np.int64), 2 * N
    raise ValueError(unit)


def observe(kids, unit, L, block):
    """kids (C, W, N) = 집마다 '안 됨'인 자녀 수 → 단위가 본 '안 됨'의 수 (C, W, U)."""
    C, W, N = kids.shape
    if unit == "집":
        g = kids.reshape(C, W, L, L).astype(np.int16)
        s = g + np.roll(g, 1, 2) + np.roll(g, -1, 2)
        s = s + np.roll(s, 1, 3) + np.roll(s, -1, 3)
        return s.reshape(C, W, N)
    if unit == "동네":
        Lb = L // block
        return kids.reshape(C, W, Lb, block, Lb, block).sum(axis=(3, 5), dtype=np.int32).reshape(C, W, Lb * Lb)
    return kids.sum(axis=2, dtype=np.int64)[..., None]


OFFS8 = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0)]
OFFS4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def nb_stack(v, side, offs):
    """v (C, W, side*side) → 이웃들의 값 (C, W, side*side, 이웃 수)."""
    C, W, U = v.shape
    g = v.reshape(C, W, side, side)
    return np.stack([np.roll(np.roll(g, dy, 2), dx, 3).reshape(C, W, U) for dy, dx in offs], axis=-1)


def marry_far(rng, W, N):
    """혼인 '가': src (W, N) = 각 집에 들어오는 사람이 자란 집."""
    return rng.permuted(np.tile(np.arange(N, dtype=np.int64), (W, 1)), axis=1)


def marry_near(rng, W, L):
    """혼인 '나': 무작위로 민 4 x 4 묶음 안에서 섞는다. src (W, N)."""
    if L % 4:
        raise ValueError("혼인 '나'는 L이 4의 배수여야 한다")
    N = L * L
    oy = rng.integers(0, 4, W)[:, None]
    ox = rng.integers(0, 4, W)[:, None]
    y, x = np.divmod(np.arange(N), L)
    bid = (((y[None] + oy) % L) // 4) * (L // 4) + ((x[None] + ox) % L) // 4
    u = rng.random((W, N))
    fixed = np.argsort(bid, axis=1, kind="stable")
    rnd = np.argsort(bid + u, axis=1)
    src = np.empty((W, N), dtype=np.int64)
    np.put_along_axis(src, fixed, rnd, axis=1)
    return src


def spatial_stats(r, side):
    """r (W, side*side): 한 칸 이웃의 r 상관(가로, 세로, 대각선)과 스펙트럼에서 '한 줄 건너' 무늬의 몫."""
    W = r.shape[0]
    g = r.reshape(W, side, side).astype(float)
    d = g - g.mean(axis=(1, 2), keepdims=True)
    var = (d * d).mean(axis=(1, 2))
    out = {}
    with np.errstate(invalid="ignore", divide="ignore"):
        out["corr_h"] = float(np.nanmean((d * np.roll(d, 1, 2)).mean(axis=(1, 2)) / var))
        out["corr_v"] = float(np.nanmean((d * np.roll(d, 1, 1)).mean(axis=(1, 2)) / var))
        out["corr_d"] = float(np.nanmean((d * np.roll(np.roll(d, 1, 1), 1, 2)).mean(axis=(1, 2)) / var))
        out["corr_2"] = float(np.nanmean((d * np.roll(d, 2, 2)).mean(axis=(1, 2)) / var))
        F = (np.abs(np.fft.fft2(d)) ** 2).mean(axis=0)
        tot = F.sum()
        k = np.abs(2 * np.pi * np.fft.fftfreq(side))
        hi = k > 2 * np.pi / 3 + 1e-12
        lo = k < 2 * np.pi / 3 - 1e-12
        bandm = (hi[:, None] & lo[None, :]) | (lo[:, None] & hi[None, :])
        out["stripe_share"] = float(F[bandm].sum() / tot) if tot > 0 else np.nan     # 점검 16의 '불안정 띠'의 몫
        out["stripe_count"] = float(bandm.sum() / (side * side - 1))                  # 띠가 차지하는 모드 수의 몫
        if side % 2 == 0 and tot > 0:
            per_mode = tot / (side * side - 1)
            out["stripe_pi0"] = float((F[side // 2, 0] + F[0, side // 2]) / 2 / per_mode)
            out["stripe_pipi"] = float(F[side // 2, side // 2] / per_mode)
        else:
            out["stripe_pi0"] = np.nan
            out["stripe_pipi"] = np.nan
        j = int(np.argmax(F))
        ky, kx = divmod(j, side)
        out["peak_ky"] = float(k[ky] / np.pi)
        out["peak_kx"] = float(k[kx] / np.pi)
    return out


def rank_corr(r1, r2):
    """세계마다 두 스냅숏의 순위 상관(같은 값은 평균 순위)을 내어 평균한다. r1, r2: (W, U)."""
    def ranks(v):
        o = np.argsort(v, kind="stable")
        s = v[o]
        rk = np.empty(len(v))
        # 같은 값의 묶음마다 평균 순위
        b = np.flatnonzero(np.r_[True, s[1:] != s[:-1], True])
        for i in range(len(b) - 1):
            rk[o[b[i]:b[i + 1]]] = 0.5 * (b[i] + b[i + 1] - 1)
        return rk
    cs = []
    for a_, b_ in zip(r1, r2):
        if a_.std() == 0 or b_.std() == 0:
            continue
        cs.append(np.corrcoef(ranks(a_), ranks(b_))[0, 1])
    return float(np.mean(cs)) if cs else np.nan


# ============================================================================================ 판 시뮬레이션
def make_rngs(seed):
    """쓰임새마다 따로인 난수 흐름. seed는 정수 하나 또는 정수 여럿."""
    key = [BASE_SEED] + list(np.atleast_1d(seed).astype(np.int64) % (2 ** 32))
    names = ("init", "child", "marry", "fix", "copy", "see", "mem")
    kids = np.random.SeedSequence(key).spawn(len(names))
    return {nm: np.random.default_rng(s) for nm, s in zip(names, kids)}


def simulate(unit="동네", L=40, block=5, a=1.0, q=1.0, e=0.1, band=0.02, r0=5, r_init="고정", x0=None, tau=None,
             p_up=1.0, step=1, mode="문턱", g=1.0, delta=None, tie="안넘음", jitter=False, theta=0.0, drift=0.0,
             direction=1, w=1.0, cap=None, floor=0.0, rmax=None, memory="자리", first_fix=True,
             see="자기", see_n=None, kappa=0.0, copy=None, copy_when="뒤", copy_link="공간", median_tie="무작위",
             marriage="가", gens=400, runs=40, seed=0, twins=(("없음", 1.0),), shock_gen=100, fixed_rule=False,
             snaps=(), return_final=False):
    """세계 runs개를 한꺼번에 gens세대 돌린다. 쌍둥이 갈래 C = len(twins)개가 같은 난수를 같이 쓴다.

    twins: (이름, 배수) 여럿. 배수가 수면 shock_gen세대의 기본 확률에 곱한다(1.0 = 충격 없음).
           배수가 '뒤집기'면 shock_gen세대에 0번 집 첫째 아이의 상태만 뒤집는다(가짜 쌍둥이).
    돌려주는 것: dict. 세대별 기록은 [세대 0..gens, 갈래, 세계] 꼴이다(0번 세대 = 처음 판).
      x 자녀 세대의 '안 됨' 비율, rbar 평균 규칙 수준, rsd 단위 사이 r의 표준편차, up/dn 그 세대에 죈/푼 단위의 몫
      (따라 하기 전 기준), cp 따라 해서 r이 바뀐 몫, floor r = 0인 몫, rmax 가장 큰 r, over 5 x 5 동네별 x의
      분산 / 이항 기대값(스냅숏 세대만), snap {세대: r (갈래, 세계, 단위)}
    """
    N = L * L
    W = runs
    U, uoh, n_nat = unit_layout(unit, L, block)
    x_eq = float(xstar(R_REF, e, cap))
    tau_v = x_eq if tau is None else float(tau)
    x0_v = x_eq if x0 is None else float(x0)
    if mode in ("비례", "비례걸음"):
        delta_v = slope_delta(R_REF, e, cap) if delta is None else float(delta)
    if see in ("자기", "끊음"):
        n = n_nat
    elif see == "나라":
        n = 2 * N
    elif see == "표본":
        if unit != "나라":
            raise ValueError("see = '표본'은 나라 단위에서만 쓴다")
        n = int(see_n)
    else:
        raise ValueError(see)
    if copy is not None and kappa > 0:
        if unit == "나라":
            raise ValueError("따라 하기는 집, 동네 단위에서만")
        side = L if unit == "집" else L // block
        offs = OFFS8 if unit == "집" else OFFS4
        if copy_link == "형제" and unit != "집":
            raise ValueError("형제 연결은 집 단위에서만")
    if memory != "자리" and unit != "집":
        raise ValueError("사람 기억은 집 단위에서만")
    if q * p_up > 1 + EPS or p_up > 1 + EPS:
        raise ValueError("확률이 1을 넘는다")

    C = len(twins)
    fac = np.ones(C)
    flip = np.zeros(C, dtype=bool)
    for i, (_, f) in enumerate(twins):
        if isinstance(f, str):
            if f != "뒤집기":
                raise ValueError(f)
            flip[i] = True
        else:
            fac[i] = float(f)
    shock_on = bool((fac != 1.0).any())

    R = make_rngs(seed)
    A0 = R["init"].random((W, N)) < x0_v
    B0 = R["init"].random((W, N)) < x0_v
    A = np.broadcast_to(A0, (C, W, N)).copy()
    B = np.broadcast_to(B0, (C, W, N)).copy()
    if r_init == "고정":
        r = np.full((C, W, U), float(r0))
    elif r_init == "고르게":
        r = np.broadcast_to(R["init"].integers(2, 9, (W, U)).astype(float), (C, W, U)).copy()
    else:
        raise ValueError(r_init)
    Kprev = np.full((C, W, U), n * tau_v)

    rec = {k: np.full((gens + 1, C, W), np.nan, dtype=np.float32)
           for k in ("x", "rbar", "rsd", "up", "dn", "cp", "floor", "rmax", "over")}
    rec["x"][0] = (A.mean(axis=2) + B.mean(axis=2)) / 2
    rec["rbar"][0] = r.mean(axis=2)
    rec["rsd"][0] = r.std(axis=2)
    snap = {}
    if 0 in snaps:
        snap[0] = r.astype(np.float32)
    PB = P_BASE
    over_ok = (L % 5 == 0)

    for t in range(1, gens + 1):
        # ---- (1) 자녀가 태어나 자란다
        k = A.view(np.int8) + B.view(np.int8)
        rh = r if unit == "집" else (r if unit == "나라" else r[..., uoh])
        p = PB[k] * mult(rh, e, cap)
        if shock_on and t == shock_gen:
            p = p * fac[:, None, None]
        np.minimum(p, 1.0, out=p)
        u = R["child"].random((W, N, 2), dtype=np.float32)
        child = u[None] < p[..., None]
        if t == shock_gen and flip.any():
            child[flip, :, 0, 0] ^= True
        c1 = child[..., 0]
        c2 = child[..., 1]
        kids = c1.view(np.int8) + c2.view(np.int8)

        # ---- (2) 단위가 본다
        if see == "자기":
            K = observe(kids, unit, L, block).astype(float)
        elif see == "나라":
            K = np.broadcast_to(kids.sum(axis=2, dtype=np.int64)[..., None], (C, W, U)).astype(float)
        elif see == "표본":
            pick = np.argpartition(R["see"].random((W, 2 * N), dtype=np.float32), n, axis=1)[:, :n]
            allkids = child.reshape(C, W, 2 * N)
            K = np.take_along_axis(allkids, np.broadcast_to(pick, (C, W, n)), axis=2).sum(axis=2)[..., None].astype(float)
        else:   # 끊음
            K = np.broadcast_to(R["see"].binomial(n, tau_v, (W, U)), (C, W, U)).astype(float)

        # ---- (3) 고친다
        r_old = r
        if fixed_rule or (t == 1 and not first_fix):
            r_new = r_old.copy()
        else:
            if mode == "비례":
                D = a * (K - n * tau_v) + (1.0 - a) * w * (K - Kprev)
                dr = g * (D / n) / delta_v
                if q != 1.0:
                    dr = np.where(dr < 0, q * dr, dr)
                r_new = r_old + direction * dr
            else:
                jit = (R["fix"].random((W, U)) - 0.5) if jitter else None
                upc, dnc, D = cross(K, Kprev, n, tau_v, a, w, band, tie, jit)
                dice = R["fix"].random((W, U))
                tight = dice < p_up
                loose = dice < q * p_up
                if direction == 1:
                    do_up = upc & tight
                    do_dn = dnc & loose
                else:
                    do_up = dnc & tight
                    do_dn = upc & loose
                if mode == "비례걸음":
                    z = np.abs(D) / (n * delta_v)
                    fl = np.floor(z)
                    st = fl + (R["fix"].random((W, U)) < (z - fl))
                elif mode == "문턱":
                    st = float(step)
                else:
                    raise ValueError(mode)
                r_new = r_old + st * do_up - st * do_dn
            if theta > 0:
                r_new = r_new - ((r_old > R_REF) & (R["fix"].random((W, U)) < theta * (r_old - R_REF)))
            if drift > 0:
                r_new = r_new + (R["fix"].random((W, U)) < drift)
            if floor is not None:
                np.maximum(r_new, floor, out=r_new)
            if rmax is not None:
                np.minimum(r_new, rmax, out=r_new)
        rec["up"][t] = (r_new > r_old).mean(axis=2)
        rec["dn"][t] = (r_new < r_old).mean(axis=2)

        # ---- 혼인의 짝(따라 하기의 '형제' 연결이 쓰므로 먼저 뽑는다)
        if marriage == "가":
            src = marry_far(R["marry"], W, N)
        elif marriage == "나":
            src = marry_near(R["marry"], W, L)
        else:
            raise ValueError(marriage)

        # ---- (4) 따라 한다
        if copy is not None and kappa > 0:
            want = R["copy"].random((W, U)) < kappa
            noise = R["copy"].random((W, U))
            r_src = r_new if copy_when == "뒤" else r_old
            if copy_link == "공간":
                if copy == "성과":
                    score = K + 0.5 * noise                       # K는 정수라 0.5 미만의 난수는 동점만 가른다
                    cand = np.concatenate([score[..., None], nb_stack(score, side, offs)], axis=-1)
                    best = cand.argmin(axis=-1)
                    rs = np.concatenate([r_new[..., None], nb_stack(r_src, side, offs)], axis=-1)
                    model = np.take_along_axis(rs, best[..., None], axis=-1)[..., 0]
                elif copy == "남들":
                    srt = np.sort(nb_stack(r_new, side, offs), axis=-1)
                    h = len(offs) // 2
                    lo_, hi_ = srt[..., h - 1], srt[..., h]
                    if median_tie == "무작위":
                        model = np.where(noise < 0.5, lo_, hi_)
                    elif median_tie == "올림":
                        model = hi_
                    elif median_tie == "내림":
                        model = lo_
                    else:
                        raise ValueError(median_tie)
                elif copy == "무작위":
                    j = np.minimum((noise * len(offs)).astype(np.int64), len(offs) - 1)
                    model = np.take_along_axis(nb_stack(r_src, side, offs),
                                               np.broadcast_to(j, (C, W, U))[..., None], axis=-1)[..., 0]
                else:
                    raise ValueError(copy)
            elif copy_link == "형제":
                dest = np.empty_like(src)                          # dest[i] = i 집에서 떠난 아이가 간 집
                np.put_along_axis(dest, src, np.broadcast_to(np.arange(N), (W, N)).copy(), axis=1)
                dC = np.broadcast_to(dest, (C, W, N))
                r_sib = np.take_along_axis(r_src, dC, axis=2)
                if copy == "성과":
                    score = K + 0.5 * noise
                    better = np.take_along_axis(score, dC, axis=2) < score
                    model = np.where(better, r_sib, r_new)
                elif copy in ("무작위", "남들"):
                    model = r_sib
                else:
                    raise ValueError(copy)
            else:
                raise ValueError(copy_link)
            r_fin = np.where(want, model, r_new)
            rec["cp"][t] = (r_fin != r_new).mean(axis=2)
        else:
            r_fin = r_new

        # ---- (5) 혼인. 첫째는 남고 둘째는 떠난다
        srcC = np.broadcast_to(src, (C, W, N))
        A = c1
        B = np.take_along_axis(c2, srcC, axis=2)
        if memory == "자리":
            r = r_fin
            Kprev = K
        else:
            coin = R["mem"].random((W, N))
            r_in = np.take_along_axis(r_fin, srcC, axis=2)
            K_in = np.take_along_axis(K, srcC, axis=2)
            if memory == "사람평균":
                tot = r_fin + r_in
                if mode == "비례":
                    r = tot / 2
                else:
                    half = np.floor(tot / 2)
                    r = half + ((tot - 2 * half > 0.5) & (coin < 0.5))
                Kprev = (K + K_in) / 2
            elif memory == "사람하나":
                mine = coin < 0.5
                r = np.where(mine, r_fin, r_in)
                Kprev = np.where(mine, K, K_in)
            else:
                raise ValueError(memory)

        # ---- 기록
        rec["x"][t] = kids.sum(axis=2, dtype=np.int64) / (2.0 * N)
        rec["rbar"][t] = r.mean(axis=2)
        rec["rsd"][t] = r.std(axis=2)
        rec["floor"][t] = (r <= 0).mean(axis=2)
        rec["rmax"][t] = r.max(axis=2)
        if t in snaps:
            snap[t] = r.astype(np.float32)
            if over_ok:
                bx = kids.reshape(C, W, L // 5, 5, L // 5, 5).sum(axis=(3, 5)).reshape(C, W, -1) / 50.0
                xb = bx.mean(axis=2)
                with np.errstate(invalid="ignore", divide="ignore"):
                    rec["over"][t] = bx.var(axis=2) / (xb * (1 - xb) / 50.0)

    out = dict(rec)
    out["snap"] = snap
    out["tau"] = tau_v
    out["n_see"] = n
    out["U"] = U
    out["twins"] = [nm for nm, _ in twins]
    if return_final:
        out["final"] = dict(A=A, B=B, r=r)
    return out


# ============================================================================================ 나라 단위를 수로 뽑기
def simulate_country(N=1600, a=1.0, q=1.0, band=0.02, e=0.1, r0=5, x0=None, tau=None, p_up=1.0, step=1,
                     gens=400, runs=40, seed=0, mode="문턱", g=1.0, delta=None, w=1.0, first_fix=True,
                     shock_gen=None, shock=1.0, see_n=None, tie="안넘음", jitter=False, theta=0.0, floor=0.0,
                     fixed_rule=False, cap=None, direction=1):
    """나라 단위(혼인 '가')를 사람 하나씩 세지 않고 수로 뽑는다. 판 시뮬레이션과 분포가 똑같다(점검에서 비교).

    N, a, q, band, r0, x0, tau, p_up, step, g, shock, w는 수 하나 또는 길이 P인 배열(조건 P개를 한꺼번에).
    상태는 (세계 runs, 조건 P). 한 난수 흐름에서 칸마다 따로 뽑으므로 칸끼리(세계끼리, 조건끼리) 독립이고 처음 판도 따로다.
      남는 아이 가운데 '안 됨' mA, 떠나는 아이 가운데 mB(집 종류별 이항의 합, 서로 따로),
      부부 맺기: 둘 다 '안 됨'인 집 n2 ~ 초기하(mB, N - mB, mA).
    돌려주는 것: dict(x, r: [세대 0..gens, 세계, 조건], up, dn: 그 세대에 죈/푼 몫)
    """
    arrs = np.broadcast_arrays(*[np.atleast_1d(np.asarray(v, dtype=float))
                                 for v in (N, a, q, band, r0, p_up, step, g, shock, w)])
    Nf, a_, q_, band_, r0_, pup_, step_, g_, shock_, w_ = arrs
    P = Nf.shape[0]
    Ni = Nf.astype(np.int64)
    x_eq = float(xstar(R_REF, e, cap))
    tau_ = np.broadcast_to(np.atleast_1d(np.asarray(x_eq if tau is None else tau, dtype=float)), (P,))
    x0_ = np.broadcast_to(np.atleast_1d(np.asarray(x_eq if x0 is None else x0, dtype=float)), (P,))
    delta_v = slope_delta(R_REF, e, cap) if delta is None else float(delta)
    W = runs
    rng = np.random.default_rng([BASE_SEED, 7] + list(np.atleast_1d(seed).astype(np.int64) % (2 ** 32)))
    n = 2 * Nf if see_n is None else np.full(P, float(see_n))
    mA = rng.binomial(Ni, x0_, (W, P))
    mB = rng.binomial(Ni, x0_, (W, P))
    r = np.broadcast_to(r0_, (W, P)).copy()
    Kprev = np.broadcast_to(n * tau_, (W, P)).copy()
    xs = np.empty((gens + 1, W, P), dtype=np.float32)
    rs = np.empty((gens + 1, W, P), dtype=np.float32)
    ups = np.zeros((gens + 1, P), dtype=np.float32)
    dns = np.zeros((gens + 1, P), dtype=np.float32)
    xs[0] = (mA + mB) / (2.0 * Nf)
    rs[0] = r
    for t in range(1, gens + 1):
        m = mult(r, e, cap)
        fac = shock_ if (shock_gen is not None and t == shock_gen) else 1.0
        n2 = rng.hypergeometric(mB, Ni - mB, mA)
        n1 = mA + mB - 2 * n2
        n0 = Ni - n1 - n2
        p0 = np.minimum(P_BASE[0] * fac * m, 1.0)
        p1 = np.minimum(P_BASE[1] * fac * m, 1.0)
        p2 = np.minimum(P_BASE[2] * fac * m, 1.0)
        mA = rng.binomial(n0, p0) + rng.binomial(n1, p1) + rng.binomial(n2, p2)
        mB = rng.binomial(n0, p0) + rng.binomial(n1, p1) + rng.binomial(n2, p2)
        Ktot = mA + mB
        if see_n is None:
            K = Ktot.astype(float)
        else:
            K = rng.hypergeometric(Ktot, 2 * Ni - Ktot, int(see_n)).astype(float)
        r_old = r
        if fixed_rule or (t == 1 and not first_fix):
            r = r_old.copy()
        else:
            if mode == "비례":
                D = a_ * (K - n * tau_) + (1.0 - a_) * w_ * (K - Kprev)
                dr = g_ * (D / n) / delta_v
                dr = np.where(dr < 0, q_ * dr, dr)
                r = r_old + direction * dr
            else:
                jit = (rng.random((W, P)) - 0.5) if jitter else None
                upc, dnc, D = cross(K, Kprev, n, tau_, a_, w_, band_, tie, jit)
                dice = rng.random((W, P))
                if direction == 1:
                    do_up = upc & (dice < pup_)
                    do_dn = dnc & (dice < q_ * pup_)
                else:
                    do_up = dnc & (dice < pup_)
                    do_dn = upc & (dice < q_ * pup_)
                if mode == "비례걸음":
                    z = np.abs(D) / (n * delta_v)
                    fl = np.floor(z)
                    st = fl + (rng.random((W, P)) < (z - fl))
                else:
                    st = step_
                r = r_old + st * do_up - st * do_dn
            if theta > 0:
                r = r - ((r_old > R_REF) & (rng.random((W, P)) < theta * (r_old - R_REF)))
            if floor is not None:
                r = np.maximum(r, floor)
        Kprev = K
        xs[t] = Ktot / (2.0 * Nf)
        rs[t] = r
        ups[t] = (r > r_old).mean(axis=0)
        dns[t] = (r < r_old).mean(axis=0)
    return dict(x=xs, r=rs, up=ups, dn=dns, tau=tau_, n=n)
