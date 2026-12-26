#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""overreaction: 사회가 앞 세대를 보고 지나치게 되돌리면 한 값에 서지 못하는가 (2026-12-23)

규칙은 모두 AI가 정했다. 확률 10/22/35%는 예시 숫자다.
이것은 모형 안의 계산이다. 현실을 잰 것이 아니다.

묻는 것
  부모 영향만 있는 모델은 '안 됨'의 비율이 어디서 시작해도 13.18%로 모였다.
  여기에 "앞 세대가 어지러웠으면 다음 아이들을 더 엄하게, 조용했으면 더 느슨하게 기른다"는
  반응 하나만 더한다. 변수는 여전히 하나('안 됨'의 비율)다. 그래도 모이지 않게 되는가.

규칙
  1. 사람은 '됨' 아니면 '안 됨'이다.
  2. 기제를 껐을 때(대조): 자녀가 '안 됨'일 확률 p_k = 부모 중 '안 됨'이 0명 10%, 1명 22%, 2명 35%.
     이때 다음 세대 비율은 x' = 0.10 + 0.24x + 0.01x^2 이고 고정점은 x* = 13.18%다.
  3. 기제(과잉 반응): logit(p) = a_k - gamma * (y - x*).  a_k = logit(p_k), k = 부모 중 '안 됨'의 수.
     y는 사회가 보고 반응하는 '안 됨' 비율, gamma는 반응의 세기다. gamma = 0이면 대조와 똑같다.
     y가 평소(x*)보다 높으면 아이들이 '안 됨'이 될 확률이 내려가고, 낮으면 올라간다.
  4. y는 세 가지로 해 본다.
       (가) 바로 앞 세대의 비율 x(t-1)                    -- 부모 세대를 보고 바로 반응
       (나) 두 세대 앞의 비율 x(t-2)                       -- 반응이 한 세대 늦음
       (다) 앞 세 세대의 평균 (x(t-1)+x(t-2)+x(t-3))/3     -- 길게 보고 반응
  5. 우연 없는 세계(집이 무한히 많음): 부부는 무작위로 맺어진다고 보고, 다음 세대 비율은
       x(t) = (1-x)^2 * s(a_0 - d) + 2x(1-x) * s(a_1 - d) + x^2 * s(a_2 - d)
       여기서 x = x(t-1), d = gamma * (y - x*), s(z) = 1/(1+exp(-z)).
  6. 우연 있는 세계(집 N곳): 한 세대는 2N명이다. 2N명을 무작위로 둘씩 짝지어 집 N곳을 만든다.
     집마다 아이를 2명 낳고, 아이는 저마다 따로 확률 p로 '안 됨'이 된다. 그 아이들 2N명이 다음 세대다.
     N이 무한히 커지면 5번 식과 같아진다. '안 됨'의 비율은 2N명 가운데 비율이다.

명세에서 정하지 않아 가장 단순한 쪽으로 정한 것, 명세와 달라진 것
  - 기준점: 명세의 0.1318은 고정점 13.18%를 반올림한 값이다. 반올림하지 않은 값(0.131808...)을 썼다.
    그래야 gamma가 얼마든 13.18%가 그대로 고정점으로 남는다.
  - 성별은 두지 않았다(아무나 둘이 짝이 된다). 집마다 아이는 꼭 2명이다(식구 수의 우연은 넣지 않음).
  - 처음 상태: 0세대, 그 앞 두 세대의 비율이 모두 같다고 놓았다(과거가 평평함).
  - 우연 있는 세계는 두 가지 출발로 돌렸다. (1) 균형점 13.18%에서 출발, (2) 20%에서 출발
    (모든 세계가 같은 쪽으로 밀려난 채 시작). 박자가 어긋나는지는 출발에 따라 달라지기 때문이다.
  - 계산은 사람을 한 명씩 세지 않고 수로 뽑았다. 짝짓기는 초기하 분포 두 번, 아이는 이항 분포 세 번이다.
    한 명씩 뽑는 것과 확률로 똑같다.
  - 세계 s번의 난수는 씨앗 (s, 실험 번호)로 만든다. 세계 40개는 씨앗만 다르다.
  - 마지막 한 세대만 보면 박자의 어느 박에 걸렸는지에 따라 값이 달라진다. 그래서 '그 세대의 퍼짐'은
    그 세대와 앞 세 세대(4세대)에서 각각 잰 세계 사이 표준편차를 제곱평균한 값으로 적었다.
  - 이 모델에는 집끼리 구별되는 성질이 없다(변수는 비율 하나다). 그래서 자 3의 '한 세계 안의 집 사이의
    차이'는 잴 것이 없고, 세계 사이의 차이만 쟀다.
  - 명세에 없지만 더한 것: 3,200세대까지 늘린 실행(벌어짐이 어디서 멈추는지 보려고), 한 세대·두 세대
    뒤와의 상관(숨은 박자를 보려고), 우연 없는 세계를 훑다가 나온 '출발점에 따라 도착이 갈리는 구간'을
    따로 본 표.

네 가지 자
  자 1 세계 사이의 퍼짐: 같은 조건, 씨앗만 다른 세계 40개의 마지막 결과가 얼마나 다른가.
       (ㄱ) 마지막 4세대(397~400)의 스냅숏, (ㄴ) 세계마다 뒤 절반(201~400세대)을 평균 낸 값.
  자 2 시간에 따른 출렁임: 한 세계 안에서 뒤 절반(201~400세대)의 시간 표준편차. 세계 40개의 가운데값.
  자 3 벌어짐: 세계 사이의 퍼짐을 25, 50, 100, 200, 400세대에서 잰다.
  자 4 결과의 가짓수: 세계마다 긴 평균, 출렁임 크기, 박자 위치를 보고 몇 가지로 갈리는지 센다.

실행: /usr/bin/python3 overreaction.py   → results/overreaction.txt
"""
import os
import time

import numpy as np

T_START = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "results")
os.makedirs(OUTDIR, exist_ok=True)
OUTPATH = os.path.join(OUTDIR, "overreaction.txt")
LOG = open(OUTPATH, "w", encoding="utf-8")


def say(s=""):
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


def head(title):
    say("")
    say("=" * 110)
    say(title)
    say("=" * 110)


# ---------------------------------------------------------------------------------------------- 모델
P = np.array([0.10, 0.22, 0.35])            # 예시 숫자
AK = np.log(P / (1.0 - P))
XS = (0.76 - np.sqrt(0.76 ** 2 - 0.004)) / 0.02   # 고정점 0.131808...
KINDS = ("가", "나", "다")
KIND_DESC = {"가": "바로 앞 세대", "나": "두 세대 앞", "다": "앞 세 세대 평균"}
NS = np.array([100, 400, 1600, 6400, 25600, 102400])
WORLDS = 40
GENS = 400
CHECKS = (25, 50, 100, 200, 400)


def sig(z):
    return 1.0 / (1.0 + np.exp(-z))


def react(kind, x1, x2, x3):
    """사회가 보고 반응하는 비율 y."""
    if kind == "가":
        return x1
    if kind == "나":
        return x2
    return (x1 + x2 + x3) / 3.0


def fmap(x, y, g):
    """우연 없는 세계의 다음 세대 비율."""
    d = g * (y - XS)
    return (1 - x) ** 2 * sig(AK[0] - d) + 2 * x * (1 - x) * sig(AK[1] - d) + x * x * sig(AK[2] - d)


def fmap_der(x, y, g):
    """다음 세대 비율과, x와 y에 대한 기울기."""
    d = g * (y - XS)
    s0, s1, s2 = sig(AK[0] - d), sig(AK[1] - d), sig(AK[2] - d)
    w0, w1, w2 = (1 - x) ** 2, 2 * x * (1 - x), x * x
    xn = w0 * s0 + w1 * s1 + w2 * s2
    fx = -2 * (1 - x) * s0 + 2 * (1 - 2 * x) * s1 + 2 * x * s2
    fy = -g * (w0 * s0 * (1 - s0) + w1 * s1 * (1 - s1) + w2 * s2 * (1 - s2))
    return xn, fx, fy


# 고정점에서의 기울기: 벗어남이 1 늘 때 다음 세대가 얼마나 따라가는가(SX), 반응이 얼마나 되돌리는가(-gamma*BY)
_, SX, _fy1 = fmap_der(XS, XS, 1.0)
BY = -_fy1


def eigs(kind, g):
    """고정점 근처에서 벗어남이 세대마다 몇 배가 되는지 정하는 값들(선형화)."""
    b = g * BY
    if kind == "가":
        return np.array([SX - b], dtype=complex)
    if kind == "나":
        return np.roots([1.0, -SX, b]).astype(complex)
    return np.roots([1.0, -(SX - b / 3.0), b / 3.0, b / 3.0]).astype(complex)


def growth(kind, g):
    return float(np.abs(eigs(kind, g)).max())


def gcrit(kind):
    lo, hi = 0.0, 200.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if growth(kind, mid) < 1.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------------------------- 우연 없는 세계 도구
def det_iter(kind, gam, h, v, steps, rec, acc=None):
    """h, v(접선 벡터)를 제자리에서 steps세대 돌린다. 마지막 rec세대의 기록과, 마지막 acc세대로 잰 벌어짐 지수를 돌려준다."""
    n = gam.size
    acc = rec if acc is None else acc
    out = np.empty((rec, n)) if rec else None
    ls = np.zeros(n)
    x1, x2, x3 = h
    v1, v2, v3 = v
    for t in range(steps):
        y = react(kind, x1, x2, x3)
        xn, fx, fy = fmap_der(x1, y, gam)
        if kind == "가":
            vn = (fx + fy) * v1
            nrm = np.abs(vn)
            nrm = np.where(nrm < 1e-290, 1e-290, nrm)
            v1 = vn / nrm
        elif kind == "나":
            vn = fx * v1 + fy * v2
            nrm = np.sqrt(vn * vn + v1 * v1)
            nrm = np.where(nrm < 1e-290, 1e-290, nrm)
            v2 = v1 / nrm
            v1 = vn / nrm
        else:
            vn = fx * v1 + fy * (v1 + v2 + v3) / 3.0
            nrm = np.sqrt(vn * vn + v1 * v1 + v2 * v2)
            nrm = np.where(nrm < 1e-290, 1e-290, nrm)
            v3 = v2 / nrm
            v2 = v1 / nrm
            v1 = vn / nrm
        x3, x2, x1 = x2, x1, xn
        k = t - (steps - rec)
        if rec and k >= 0:
            out[k] = xn
        if t >= steps - acc:
            ls += np.log(nrm)
    h[0], h[1], h[2] = x1, x2, x3
    v[0], v[1], v[2] = v1, v2, v3
    return out, (ls / acc if acc else ls)


def find_period(rec, tol=1e-9, pmax=600):
    """기록이 p세대마다 똑같이 되풀이되는 가장 작은 p. 없으면 0."""
    n = rec.shape[1]
    per = np.zeros(n, dtype=int)
    left = np.arange(n)
    for p in range(1, pmax + 1):
        if left.size == 0:
            break
        r = np.abs(rec[p:, left] - rec[:-p, left]).max(axis=0)
        hit = r < tol
        per[left[hit]] = p
        left = left[~hit]
    return per


def det_scan(kind, gam, x0, burn=20000, rec=2048, max_rounds=14, lyap_long=100000):
    """자리 잡을 때까지 돌려서 긴 뒤의 모습을 가른다. gam, x0는 같은 길이의 1차원 배열."""
    gam = np.asarray(gam, dtype=float)
    n = gam.size
    x0 = np.broadcast_to(np.asarray(x0, dtype=float), gam.shape)
    h = [x0.copy(), x0.copy(), x0.copy()]
    v = [np.ones(n), np.zeros(n), np.zeros(n)]
    record = np.empty((rec, n))
    lyap = np.zeros(n)
    per = np.zeros(n, dtype=int)
    sd_prev = np.full(n, np.nan)
    idx = np.arange(n)
    for r in range(max_rounds):
        sh = [a[idx] for a in h]
        sv = [a[idx] for a in v]
        sg = gam[idx]
        det_iter(kind, sg, sh, sv, burn - rec, 0)
        out, ly = det_iter(kind, sg, sh, sv, rec, rec)
        for a, b in zip(h, sh):
            a[idx] = b
        for a, b in zip(v, sv):
            a[idx] = b
        record[:, idx] = out
        lyap[idx] = ly
        p = find_period(out)
        p[(out.max(axis=0) - out.min(axis=0)) < 1e-7] = 1      # 움직임이 0.00001%p보다 작으면 선 것으로 본다
        per[idx] = p
        sd = out.std(axis=0)
        steady = (np.abs(sd - sd_prev[idx]) <= 0.003 * sd) if r > 0 else np.zeros(idx.size, dtype=bool)
        sd_prev[idx] = sd
        idx = idx[~((p > 0) | steady)]
        if idx.size == 0:
            break
    # 되풀이가 없는 점은 벌어짐 지수를 길게(lyap_long세대) 다시 잰다. 2,048세대로는 0과 작은 양수를 가르지 못한다.
    non = np.flatnonzero(per == 0)
    if non.size:
        sh = [a[non] for a in h]
        sv = [a[non] for a in v]
        _, ly = det_iter(kind, gam[non], sh, sv, lyap_long, 0, acc=lyap_long)
        lyap[non] = ly
    return {"rec": record, "per": per, "lyap": lyap, "unsettled": idx.size}


def window_floor(s, win=200):
    """우연 없는 한 세계의 기록에서, 길이 win인 창을 어디서 끊느냐에 따라 창 평균이 얼마나 달라지는가(표준편차)."""
    c = np.concatenate([[0.0], np.cumsum(s)])
    return float(((c[win:] - c[:-win]) / win).std())


def beat_length(s):
    """평균을 아래에서 위로 넘는 간격의 평균(세대). 출렁이지 않으면 nan."""
    m = s.mean()
    if s.max() - s.min() < 1e-7:
        return np.nan
    up = np.flatnonzero((s[:-1] < m) & (s[1:] >= m))
    if up.size < 2:
        return np.nan
    return (up[-1] - up[0]) / (up.size - 1)


def shape_name(per, lyap):
    if per == 1:
        return "한 값에 섬"
    if per == 2:
        return "두 세대 주기"
    if per > 2:
        return f"{per}세대 주기"
    if lyap > 1e-3:
        return "불규칙(혼돈)"
    return "되풀이 없는 박자(준주기)"


def det_traj(kind, gam, x0, T):
    gam = np.asarray(gam, dtype=float)
    x1 = np.broadcast_to(np.asarray(x0, dtype=float), gam.shape).copy()
    x2, x3 = x1.copy(), x1.copy()
    out = np.empty((T + 1,) + gam.shape)
    out[0] = x1
    for t in range(1, T + 1):
        xn = fmap(x1, react(kind, x1, x2, x3), gam)
        x3, x2, x1 = x2, x1, xn
        out[t] = xn
    return out


# ---------------------------------------------------------------------------------- 우연 있는 세계 도구
def simulate(kind, gammas, start, T, tag, worlds=WORLDS, sizes=NS):
    """돌려주는 배열: [세대 0..T, 세계, gamma, 규모] = '안 됨'의 비율."""
    gam = np.asarray(gammas, dtype=float)[:, None]
    N = np.asarray(sizes, dtype=np.int64)[None, :]
    out = np.empty((T + 1, worlds, gam.shape[0], N.shape[1]))
    for w in range(worlds):
        rng = np.random.default_rng([w, tag])
        M = np.broadcast_to(np.rint(2 * N * start).astype(np.int64), (gam.shape[0], N.shape[1])).copy()
        x1 = M / (2.0 * N)
        x2, x3 = x1.copy(), x1.copy()
        out[0, w] = x1
        for t in range(1, T + 1):
            d = gam * (react(kind, x1, x2, x3) - XS)
            # 2N명을 무작위로 둘씩 짝짓기: 앞자리 N명 가운데 '안 됨'의 수, 그들의 짝 가운데 '안 됨'의 수
            mA = rng.hypergeometric(M, 2 * N - M, N)
            mB = M - mA
            n2 = rng.hypergeometric(mB, N - mB, mA)     # 부모 둘 다 '안 됨'인 집
            n1 = mA + mB - 2 * n2                        # 한 명만 '안 됨'인 집
            n0 = N - n1 - n2                             # 둘 다 '됨'인 집
            M = (rng.binomial(2 * n0, sig(AK[0] - d)) + rng.binomial(2 * n1, sig(AK[1] - d))
                 + rng.binomial(2 * n2, sig(AK[2] - d)))
            x3, x2, x1 = x2, x1, M / (2.0 * N)
            out[t, w] = x1
    return out


def spread_at(tr, c):
    """c세대와 앞 세 세대에서 잰 세계 사이 표준편차의 제곱평균. tr: [세대, 세계, ...]."""
    return np.sqrt(np.mean(tr[c - 3:c + 1].var(axis=1, ddof=1), axis=0))


def loglog_slope(vals):
    v = np.asarray(vals, dtype=float)
    if (v <= 0).any() or not np.isfinite(v).all():
        return np.nan
    return float(np.polyfit(np.log(NS[:v.size]), np.log(v), 1)[0])


def slope_word(b):
    if not np.isfinite(b):
        return "-"
    if b <= -0.35:
        return "줄어듦"
    if b >= -0.15:
        return "남음"
    return "덜 줄어듦"


def fnum(v, w=6, d=2):
    return f"{v:{w}.{d}f}" if np.isfinite(v) else " " * (w - 1) + "-"


# ================================================================================================ 0
head("0. 기본 값")
GC = {k: gcrit(k) for k in KINDS}
say(f"고정점(기제를 껐을 때 모이는 값) x* = {XS*100:.4f}%")
say(f"고정점에서: 벗어남 1%p가 부모를 거쳐 다음 세대에 남기는 것 = {SX:+.4f}%p, "
    f"반응이 되돌리는 것 = gamma x {BY:.4f}%p")
say("")
say("[표 0-1] 경계 gamma: 고정점에서 조금 벗어난 것이 세대마다 줄어드는지(아래) 커지는지(위)가 갈리는 값. 식을 선형화해 구했다.")
say("반응 | 사회가 보는 것 | 경계 gamma | 경계에서의 박자 길이(세대)")
for k in KINDS:
    ev = eigs(k, GC[k])
    lead = ev[np.argmax(np.abs(ev))]
    ang = abs(np.angle(lead))
    per = 2 * np.pi / ang if ang > 1e-9 else np.inf
    say(f"{k} | {KIND_DESC[k]} | {GC[k]:7.3f} | {per:5.2f}")

# 우연 있는 세계에서 쓸 gamma: 대조 0, 경계의 0.5배(한 값에 서는 구간), 0.95배(경계 바로 아래), 1.1배(경계 위), 2배(한참 위)
MULTS = (0.0, 0.5, 0.95, 1.1, 2.0)
GSEL = {k: [round(m * GC[k], 2) for m in MULTS] for k in KINDS}

say("")
say("[표 0-2] gamma가 뜻하는 것: 사회가 본 '안 됨' 비율이 평소(13.18%)보다 5%p 높거나 낮을 때,")
say("         부모 둘 다 '됨'인 집 아이가 '안 됨'이 될 확률(평소 10%)이 얼마로 바뀌는가.")
say("gamma | 5%p 높을 때 % | 5%p 낮을 때 %")
for g in sorted({0.0, 2.0, 5.0, 10.0, 20.0, 40.0} | {round(GC[k], 2) for k in KINDS}):
    say(f"{g:6.2f} | {sig(AK[0] - g*0.05)*100:6.2f} | {sig(AK[0] + g*0.05)*100:6.2f}")

# ================================================================================================ 1
head("1. 우연 없는 세계(집이 무한히 많음): gamma를 0부터 올리며 긴 뒤의 모습을 가른다")
say("돌린 법: gamma마다 자리 잡을 때까지(2만 세대씩, 길게는 28만 세대) 돌리고 마지막 2,048세대를 본다.")
say("        같은 값이 p세대마다 되풀이되면 'p세대 주기', 되풀이가 없으면 벌어짐 지수로 가른다.")
say("벌어짐 지수(리아푸노프 지수): 아주 가까운 두 세계의 차이가 세대마다 exp(지수)배가 된다.")
say("        양수면 기하급수로 벌어짐(혼돈), 0이면 차이가 그대로 남음, 음수면 줄어듦.")
say("        되풀이가 없는 점은 10만 세대를 더 돌려 쟀다. 0.001보다 크면 혼돈으로 가른다(그보다 작은 양수는 0과 가르지 못한다).")
GRID = {"가": np.round(np.arange(0, 60.0001, 0.05), 4),
        "나": np.round(np.arange(0, 60.0001, 0.05), 4),
        "다": np.round(np.r_[np.arange(0, 60, 0.05), np.arange(60, 120.0001, 0.5)], 4)}
STARTS_DET = (("13.28%", XS + 0.001), ("2%", 0.02), ("20%", 0.20), ("50%", 0.50), ("90%", 0.90))
PRIMARY = 2          # 20%에서 시작한 것을 기본으로 본다
SCAN = {}
MULTI = {}
for k in KINDS:
    grid = GRID[k]
    ng = grid.size
    gam = np.tile(grid, len(STARTS_DET))
    x0 = np.repeat([s[1] for s in STARTS_DET], ng)
    t1 = time.time()
    res = det_scan(k, gam, x0)
    rec = res["rec"]
    info = {
        "per": res["per"].reshape(len(STARTS_DET), ng),
        "lyap": res["lyap"].reshape(len(STARTS_DET), ng),
        "min": rec.min(axis=0).reshape(len(STARTS_DET), ng),
        "max": rec.max(axis=0).reshape(len(STARTS_DET), ng),
        "mean": rec.mean(axis=0).reshape(len(STARTS_DET), ng),
        "sd": rec.std(axis=0).reshape(len(STARTS_DET), ng),
        "beat": np.array([beat_length(rec[:, j]) for j in range(rec.shape[1])]).reshape(len(STARTS_DET), ng),
    }
    SCAN[k] = info
    names = np.array([[shape_name(info["per"][s, j], info["lyap"][s, j]) for j in range(ng)]
                      for s in range(len(STARTS_DET))])
    info["name"] = names
    say("")
    say(f"[표 1-1 {k}] 사회가 '{KIND_DESC[k]}'를 볼 때: gamma 구간마다 긴 뒤의 모습 (20%에서 시작, 우연 없음).")
    say(f"   격자: gamma {grid[0]:.2f}~{grid[-1]:.2f}, {ng}점. 자리 잡지 못한 채 끝난 점 {res['unsettled']}개. ({time.time()-t1:.0f}초)")
    say("gamma 구간 | 긴 뒤의 모습 | 박자 길이(세대) 처음~끝 | 구간 처음: 최저%~최고% | 구간 끝: 최저%~최고% | 시간 평균% 처음~끝 | 벌어짐 지수 최대")
    nm = names[PRIMARY]
    a = 0
    for j in range(1, ng + 1):
        if j == ng or nm[j] != nm[a]:
            b = j - 1
            bt = info["beat"][PRIMARY]
            say(f"{grid[a]:6.2f}~{grid[b]:6.2f} | {nm[a]} | {fnum(bt[a],5,2)}~{fnum(bt[b],5,2)} | "
                f"{info['min'][PRIMARY,a]*100:6.2f}~{info['max'][PRIMARY,a]*100:6.2f} | "
                f"{info['min'][PRIMARY,b]*100:6.2f}~{info['max'][PRIMARY,b]*100:6.2f} | "
                f"{info['mean'][PRIMARY,a]*100:6.2f}~{info['mean'][PRIMARY,b]*100:6.2f} | {info['lyap'][PRIMARY,a:j].max():+.5f}")
            a = j
    # 선형 판정과 맞는가
    lin_stable = np.array([growth(k, g) < 1.0 for g in grid])
    got_fixed = info["per"][PRIMARY] == 1
    bad = np.flatnonzero(lin_stable != got_fixed)
    say(f"   선형화로 구한 경계({GC[k]:.3f})와 실제로 돌린 결과가 어긋난 격자점: {bad.size}개"
        + (f" (gamma {', '.join(f'{grid[i]:.2f}' for i in bad[:6])})" if bad.size else ""))
    say(f"   혼돈(벌어짐 지수 > 0.001)이 나온 격자점: 다섯 출발을 모두 합쳐 {(info['lyap'] > 1e-3).sum()}개")
    nonrep = info["per"] == 0
    if nonrep.any():
        say(f"   되풀이가 없는 점 {int(nonrep.sum())}개(다섯 출발 합쳐)의 벌어짐 지수: "
            f"{info['lyap'][nonrep].min():+.6f} ~ {info['lyap'][nonrep].max():+.6f}")
    # 출발점에 따라 도착이 갈리는 곳
    multi = (info["sd"].max(axis=0) - info["sd"].min(axis=0)) > 2e-3
    MULTI[k] = multi

say("")
say("[표 1-2] 출발점에 따라 도착이 갈리는 gamma: 다섯 출발(13.28%, 2%, 20%, 50%, 90%) 가운데 도착한 출렁임 크기가")
say("         0.2%p 넘게 다른 것이 있는 구간. 없으면 '어디서 출발해도 같은 모습'이다.")
BI = {}
for k in KINDS:
    grid = GRID[k]
    info = SCAN[k]
    idx = np.flatnonzero(MULTI[k])
    if idx.size == 0:
        say(f"{k}: 없음. 격자의 모든 gamma에서 다섯 출발이 같은 모습에 닿았다.")
        continue
    # 이어진 구간으로 묶는다
    cuts = np.flatnonzero(np.diff(idx) > 1)
    segs = np.split(idx, cuts + 1)
    for seg in segs:
        lo, hi = grid[seg[0]], grid[seg[-1]]
        say(f"{k}: gamma {lo:.2f}~{hi:.2f} ({seg.size}점)")
        say("   gamma | " + " | ".join(f"출발 {s[0]}: 모습, 시간 표준편차%p" for s in STARTS_DET))
        for j in (seg[0], seg[seg.size // 2], seg[-1]):
            say(f"   {grid[j]:6.2f} | " + " | ".join(
                f"{info['name'][s, j]}, {info['sd'][s, j]*100:5.2f}" for s in range(len(STARTS_DET))))
        if k not in BI or seg.size > BI[k][2]:
            BI[k] = (lo, hi, seg.size)
for k in BI:
    gmid = round(0.5 * (BI[k][0] + BI[k][1]), 2)
    GSEL[k] = sorted(set(GSEL[k] + [gmid]))
    BI[k] = BI[k] + (gmid,)

# 고른 gamma에서의 숫자
say("")
say("[표 1-3] 우연 있는 세계에서 쓸 gamma와, 그 gamma에서 우연 없는 세계가 닿는 모습.")
say("         '세대마다 몇 배' = 고정점에서 조금 벗어난 것이 한 세대에 몇 배가 되는가(1보다 작으면 잦아들고 크면 커진다).")
say("반응 | gamma | 경계의 몇 배 | 세대마다 몇 배 | 출발 | 긴 뒤의 모습 | 박자 길이 | 최저% | 최고% | 시간 평균% | 시간 표준편차%p | 벌어짐 지수")
DET = {}
DET_STARTS = (("13.28%", XS + 0.001), ("20%", 0.20), ("50%", 0.50))
for k in KINDS:
    gl = np.array(GSEL[k])
    for sname, sx0 in DET_STARTS:
        res = det_scan(k, gl, np.full(gl.size, sx0))
        for j, g in enumerate(gl):
            s = res["rec"][:, j]
            DET[(k, g, sname)] = {"name": shape_name(res["per"][j], res["lyap"][j]), "sd": s.std(), "mean": s.mean(),
                                  "min": s.min(), "max": s.max(), "beat": beat_length(s), "lyap": res["lyap"][j],
                                  "floor": window_floor(s)}
    for g in gl:
        base = DET[(k, g, "13.28%")]
        for sname, _ in DET_STARTS:
            d = DET[(k, g, sname)]
            if sname != "13.28%" and abs(d["sd"] - base["sd"]) < 2e-3 and abs(d["mean"] - base["mean"]) < 2e-3:
                continue
            say(f"{k} | {g:6.2f} | {g/GC[k]:5.2f} | {growth(k, g):6.3f} | {sname:>6s} | {d['name']} | {fnum(d['beat'],5,2)} | "
                f"{d['min']*100:6.2f} | {d['max']*100:6.2f} | {d['mean']*100:6.2f} | {d['sd']*100:6.2f} | {d['lyap']:+.5f}")
say("   (출발 20%, 50%의 줄은 13.28%에서 출발한 것과 도착이 다를 때만 적었다.)")


def tagname(k, g):
    """표의 줄 머리: 반응, gamma, 경계의 몇 배, 우연 없는 세계의 모습(출발에 따라 갈리면 그렇게 적는다)."""
    ds = [DET[(k, g, s)] for s, _ in DET_STARTS]
    if max(d["sd"] for d in ds) - min(d["sd"] for d in ds) > 2e-3:
        names = []
        for d in ds:
            if d["name"] not in names:
                names.append(d["name"])
        nm = "출발에 따라 두 모습: " + " 또는 ".join(names)
    else:
        nm = ds[0]["name"]
    return f"{k} | {g:6.2f} | {g/GC[k]:4.2f} | {nm}"


# 0.1%p 다른 두 세계
say("")
say("[표 1-4] 처음 비율이 0.1%p 다른 두 세계의 차이(%p). 우연 없음. 각 칸은 그 세대까지 8세대 동안의 차이 크기 평균.")
say("         짝 1: 20.0%와 20.1%(둘 다 균형점 위쪽). 짝 2: 13.13%와 13.23%(균형점 13.18%를 사이에 둠).")
say("반응 | gamma | 경계의 몇 배 | 모습 | 짝 | 25세대 | 50 | 100 | 200 | 400 | 1만 세대 뒤")
for k in KINDS:
    gl = np.array(GSEL[k])
    for pname, xa, xb in (("1", 0.200, 0.201), ("2", XS - 0.0005, XS + 0.0005)):
        ta = det_traj(k, gl, xa, 10000)
        tb = det_traj(k, gl, xb, 10000)
        df = np.abs(ta - tb) * 100
        for j, g in enumerate(gl):
            cells = " | ".join(f"{df[c-7:c+1, j].mean():8.4f}" for c in CHECKS)
            say(f"{tagname(k, g)} | 짝 {pname} | {cells} | {df[-200:, j].mean():8.4f}")

# ================================================================================================ 2
head("2. 우연 있는 세계: 집 N곳, 씨앗만 다른 세계 40개, 400세대")
say("gamma = 0인 줄이 대조(기제를 끔)다. 세 반응의 gamma = 0은 같은 모델을 서로 다른 씨앗으로 세 번 돌린 것이다.")
say("출발 A = 균형점 13.18%에서 출발. 출발 B = 20%에서 출발(모든 세계가 같은 쪽으로 밀려난 채 시작).")
STARTS = (("A", XS), ("B", 0.20))
SIM = {}
t1 = time.time()
for ki, k in enumerate(KINDS):
    for si, (sname, sx0) in enumerate(STARTS):
        SIM[(k, sname)] = simulate(k, GSEL[k], sx0, GENS, tag=100 + 10 * ki + si)
say(f"(돌리는 데 {time.time()-t1:.0f}초. 나온 비율의 범위: "
    f"{min(v.min() for v in SIM.values())*100:.2f}% ~ {max(v.max() for v in SIM.values())*100:.2f}%)")

NCOLS = " | ".join(f"N={n:,}" for n in NS)
TAIL = slice(GENS // 2 + 1, GENS + 1)      # 201~400세대


def rows():
    for k in KINDS:
        for gi, g in enumerate(GSEL[k]):
            yield k, gi, g


# ---- 긴 평균 수준
say("")
say("[표 2-0] 긴 평균 수준(%): 뒤 절반(201~400세대)의 '안 됨' 비율을 시간과 세계 40개에 걸쳐 평균 낸 값. 출발 A.")
say("         대조에서는 13.18%여야 한다. 'N=무한'은 우연 없는 세계의 값(13.28% 출발).")
say(f"반응 | gamma | 경계의 몇 배 | 우연 없는 세계의 모습 | {NCOLS} | N=무한")
for k, gi, g in rows():
    m = SIM[(k, "A")][TAIL, :, gi, :].mean(axis=(0, 1)) * 100
    say(f"{tagname(k, g)} | " + " | ".join(f"{v:6.2f}" for v in m) + f" | {DET[(k, g, '13.28%')]['mean']*100:6.2f}")

# ---- 자 1
S_SNAP, S_MEAN, T_SD = {}, {}, {}
for sname, _ in STARTS:
    say("")
    say(f"[표 2-1ㄱ 출발 {sname}] 자 1, 스냅숏: 마지막 4세대(397~400)에서 잰 세계 40개 사이의 표준편차(%p).")
    say("         기울기 = 규모가 커질 때 줄어드는 빠르기(로그-로그). -0.5면 1/sqrt(규모)로 줄어든다(우연이 평균에 묻힘). 0이면 규모와 상관없이 남는다.")
    say(f"반응 | gamma | 경계의 몇 배 | 우연 없는 세계의 모습 | {NCOLS} | 기울기 | 판정")
    for k, gi, g in rows():
        v = spread_at(SIM[(k, sname)][:, :, gi, :], GENS) * 100
        S_SNAP[(k, g, sname)] = v
        b = loglog_slope(v)
        say(f"{tagname(k, g)} | " + " | ".join(f"{x:6.2f}" for x in v) + f" | {fnum(b,6,2)} | {slope_word(b)}")
for sname, _ in STARTS:
    dname = "13.28%" if sname == "A" else "20%"
    say("")
    say(f"[표 2-1ㄴ 출발 {sname}] 자 1, 긴 평균: 세계마다 뒤 절반(201~400세대)을 평균 낸 값이 세계 40개 사이에서 얼마나 다른가(표준편차 %p).")
    say("         스냅숏은 달라도 긴 평균이 같으면, 세계들은 박자만 어긋났을 뿐 같은 모습이다.")
    say("         '창 탓' = 우연 없는 한 세계에서 200세대 창을 어디서 끊느냐만 바꿔도 생기는 차이. 박자가 200세대에 딱 떨어지지 않으면 0이 아니다.")
    say("         세계들의 박자가 어긋나 있을 때, 값이 '창 탓'까지만 줄고 멈추면 그것은 수준의 차이가 아니라 재는 창의 차이다.")
    say(f"반응 | gamma | 경계의 몇 배 | 우연 없는 세계의 모습 | {NCOLS} | 창 탓 | 기울기 | 판정")
    for k, gi, g in rows():
        v = SIM[(k, sname)][TAIL, :, gi, :].mean(axis=0).std(axis=0, ddof=1) * 100
        S_MEAN[(k, g, sname)] = v
        b = loglog_slope(v)
        say(f"{tagname(k, g)} | " + " | ".join(f"{x:6.3f}" for x in v)
            + f" | {DET[(k, g, dname)]['floor']*100:6.3f} | {fnum(b,6,2)} | {slope_word(b)}")

# ---- 자 2
for sname, _ in STARTS:
    dname = "13.28%" if sname == "A" else "20%"
    say("")
    say(f"[표 2-2 출발 {sname}] 자 2, 시간에 따른 출렁임: 한 세계 안에서 뒤 절반(201~400세대)의 시간 표준편차(%p). 세계 40개의 가운데값.")
    say("         'N=무한'은 우연 없는 세계의 값. 기울기 -0.5면 우연이 만든 출렁임이고, 0이면 규모와 상관없이 스스로 출렁인다.")
    say(f"반응 | gamma | 경계의 몇 배 | 우연 없는 세계의 모습 | {NCOLS} | N=무한 | 기울기 | 판정")
    for k, gi, g in rows():
        v = np.median(SIM[(k, sname)][TAIL, :, gi, :].std(axis=0), axis=0) * 100
        T_SD[(k, g, sname)] = v
        b = loglog_slope(v)
        say(f"{tagname(k, g)} | " + " | ".join(f"{x:6.2f}" for x in v) + f" | {DET[(k, g, dname)]['sd']*100:6.2f} | {fnum(b,6,2)} | {slope_word(b)}")

say("")
say("[표 2-2ㄴ] 경계 아래에서 우연이 흔들림을 깨우는가: 시간 출렁임이 같은 규모의 대조(gamma=0)의 몇 배인가. 출발 A.")
say("         1이면 대조와 같다. 규모와 상관없이 같은 배수면, 우연이 만든 출렁임을 반응이 그만큼 키운 것이다.")
say(f"반응 | gamma | 경계의 몇 배 | 세대마다 몇 배 | {NCOLS}")
for k, gi, g in rows():
    if g == 0 or g >= GC[k]:
        continue
    r = T_SD[(k, g, "A")] / T_SD[(k, 0.0, "A")]
    say(f"{k} | {g:6.2f} | {g/GC[k]:4.2f} | {growth(k, g):6.3f} | " + " | ".join(f"{x:6.2f}" for x in r))

# ---- 자 3
N3 = (0, 3, 5)      # N = 100, 6,400, 102,400
for sname, _ in STARTS:
    say("")
    say(f"[표 2-3 출발 {sname}] 자 3, 벌어짐: 세계 40개 사이의 퍼짐(%p)을 25, 50, 100, 200, 400세대에서 잰 것(각각 그 세대와 앞 세 세대).")
    say("         '한 세계의 출렁임'은 자 2의 값이다. 세계들의 박자가 완전히 어긋나면 세계 사이의 퍼짐이 이 값과 같아지고, 거기가 천장이다.")
    say("반응 | gamma | 경계의 몇 배 | 우연 없는 세계의 모습 | N | 25세대 | 50 | 100 | 200 | 400 | 한 세계의 출렁임 | 400세대 퍼짐/한 세계의 출렁임")
    for k, gi, g in rows():
        for ni in N3:
            tr = SIM[(k, sname)][:, :, gi, ni]
            sp = [float(spread_at(tr, c)) * 100 for c in CHECKS]
            ts = T_SD[(k, g, sname)][ni]
            say(f"{tagname(k, g)} | {NS[ni]:>7,} | " + " | ".join(f"{x:6.2f}" for x in sp) + f" | {ts:6.2f} | {sp[-1]/ts:5.2f}")

# ---- 자 3 긴 실행
LONG_T = 3200
LONG_CHECKS = (400, 800, 1600, 3200)
say("")
say(f"[표 2-3ㄴ] 자 3을 {LONG_T:,}세대까지: 경계 위(경계의 1.1배), 출발 B(20%)에서 세계 사이의 퍼짐(%p)이 어디서 멈추는가.")
say("         천장 = 한 세계의 시간 출렁임(마지막 400세대, 세계 40개의 가운데값).")
say("반응 | gamma | 우연 없는 세계의 모습 | N | " + " | ".join(f"{c:,}세대" for c in LONG_CHECKS) + " | 천장 | 마지막 퍼짐/천장")
t1 = time.time()
LONG = {}
for ki, k in enumerate(KINDS):
    g = round(1.1 * GC[k], 2)
    trl = simulate(k, [g], 0.20, LONG_T, tag=300 + ki)[:, :, 0, :]
    LONG[k] = trl
    for ni in range(NS.size):
        sp = [float(spread_at(trl[:, :, ni], c)) * 100 for c in LONG_CHECKS]
        ceil = float(np.median(trl[LONG_T - 399:, :, ni].std(axis=0))) * 100
        say(f"{k} | {g:6.2f} | {DET[(k, g, '13.28%')]['name']} | {NS[ni]:>7,} | " + " | ".join(f"{x:6.2f}" for x in sp)
            + f" | {ceil:6.2f} | {sp[-1]/ceil:5.2f}")
say(f"   ({time.time()-t1:.0f}초)")


# ---- 자 4
def phase_counts(k, x):
    """x: [세대, 세계] (마지막 구간). 세계마다 박자 위치를 가려 칸별 세계 수를 돌려준다."""
    T = x.shape[0]
    t = np.arange(T)
    xc = x - x.mean(axis=0)
    if k == "가":
        c = (xc[-40:] * ((-1.0) ** t[-40:])[:, None]).sum(axis=0)
        return [int((c > 0).sum()), int((c <= 0).sum())]
    z = (xc[-20:] * np.exp(-1j * np.pi * t[-20:] / 2)[:, None]).sum(axis=0)
    th = np.angle(z)
    th0 = np.angle(np.mean(np.exp(4j * th))) / 4.0
    b = np.floor(((th - th0 + np.pi / 4) % (2 * np.pi)) / (np.pi / 2)).astype(int) % 4
    return [int((b == i).sum()) for i in range(4)]


def biggest_gap(a):
    """세계 40개의 값을 줄 세웠을 때 이웃 사이의 가장 큰 틈(가운데값에 대한 비율)과 그 위쪽 세계 수. 양쪽에 3개 이상 있을 때만 센다."""
    s = np.sort(a)
    gaps = (s[1:] - s[:-1])[2:-2]          # 아래쪽에 3개 이상, 위쪽에 3개 이상
    i = int(np.argmax(gaps))
    return float(gaps[i] / np.median(s)), int(s.size - (i + 3))


F4 = {}
for sname, _ in STARTS:
    say("")
    say(f"[표 2-4 출발 {sname}] 자 4, 결과의 가짓수: 세계 40개가 몇 가지 모습으로 갈리는가.")
    say("         긴 평균 = 세계마다 뒤 절반(201~400세대)의 평균(%). 세계 40개 가운데 최저~최고.")
    say("         출렁임 = 세계마다 마지막 100세대의 시간 표준편차(%p). 세계 40개 가운데 최저 / 가운데 / 최고.")
    say("         가장 큰 틈 = 출렁임을 작은 것부터 줄 세웠을 때 이웃 사이의 가장 큰 틈(가운데값의 %)과, 그 틈 위쪽에 있는 세계 수.")
    say("                     세계들이 뚜렷이 두 무리로 나뉘면 틈이 크다(대조에서는 2~4%). 다만 한창 옮겨 가는 세계가 틈을 메우면 작게 나오므로")
    say("                     출렁임의 최저와 최고도 함께 본다. 두 무리로 갈리는 조건은 표 2-6에서 따로 센다.")
    say("         박자 위치 = (가) 짝수 세대에 높은 세계 수 / 홀수 세대에 높은 세계 수. (나)(다) 네 박 가운데 어느 박에 높은지로 나눈 세계 수.")
    say("                     출렁임이 우연이 만든 것뿐일 때(한 값에 서는 조건)는 박자 위치에 뜻이 없다.")
    say("         평균선 출렁임 = 세계 40개를 평균 낸 선의 시간 출렁임 ÷ 한 세계의 출렁임. 1이면 모두 같은 박자, 0.16(=1/sqrt(40)) 근처면 제각각.")
    say("반응 | gamma | 경계의 몇 배 | 우연 없는 세계의 모습 | N | 긴 평균 최저~최고 | 출렁임 최저 / 가운데 / 최고 | 가장 큰 틈 %, 위쪽 세계 수 | 박자 위치별 세계 수 | 평균선 출렁임")
    for k, gi, g in rows():
        for ni in range(NS.size):
            tr = SIM[(k, sname)][:, :, gi, ni]
            tail = tr[TAIL]
            mw = tail.mean(axis=0) * 100
            a100 = tr[GENS - 99:].std(axis=0) * 100
            gp, nup = biggest_gap(a100)
            pc = phase_counts(k, tail)
            coh = tail.mean(axis=1).std() / np.median(tail.std(axis=0))
            F4[(k, g, sname, ni)] = (mw.min(), mw.max(), a100.min(), float(np.median(a100)), a100.max(), gp, nup, pc, coh)
            if ni not in N3:
                continue
            say(f"{tagname(k, g)} | {NS[ni]:>7,} | {mw.min():6.2f}~{mw.max():6.2f} | {a100.min():6.2f} / {np.median(a100):6.2f} / {a100.max():6.2f} | "
                f"{gp*100:4.0f}%, {nup:2d} | " + "/".join(str(c) for c in pc) + f" | {coh:4.2f}")

# ---- 숨은 박자
say("")
say("[표 2-5] 숨은 박자: 한 세계 안에서 뒤 절반의 비율이 한 세대 뒤, 두 세대 뒤의 값과 얼마나 함께 움직이는가(상관). 세계 40개의 가운데값. 출발 A.")
say("         한 세대 뒤 상관이 -1에 가까우면 한 세대 걸러 오르내리는 박자, 두 세대 뒤 상관이 -1에 가까우면 네 세대쯤의 박자가 있다.")
say("반응 | gamma | 경계의 몇 배 | 우연 없는 세계의 모습 | N | 한 세대 뒤 상관 | 두 세대 뒤 상관")
for k, gi, g in rows():
    for ni in N3:
        tail = SIM[(k, "A")][TAIL, :, gi, ni]
        xc = tail - tail.mean(axis=0)
        den = (xc * xc).sum(axis=0)
        den = np.where(den > 0, den, np.nan)
        r1 = np.nanmedian((xc[1:] * xc[:-1]).sum(axis=0) / den)
        r2 = np.nanmedian((xc[2:] * xc[:-2]).sum(axis=0) / den)
        say(f"{tagname(k, g)} | {NS[ni]:>7,} | {r1:+5.2f} | {r2:+5.2f}")

# ---- 출발점에 따라 도착이 갈리는 구간
if BI:
    BI_T = 1600
    BI_CHECKS = (100, 200, 400, 800, 1600)
    for ki, k in enumerate(KINDS):
        if k not in BI:
            continue
        lo, hi, npts, gmid = BI[k]
        sds = sorted({round(DET[(k, gmid, s)]["sd"] * 100, 2) for s in ("13.28%", "20%", "50%")})
        small, big = sds[0], sds[-1]
        thr = 0.5 * (small + big)
        say("")
        say(f"[표 2-6] 두 모습이 함께 있는 구간: 반응 ({k}), gamma {lo:.2f}~{hi:.2f} 가운데 {gmid:.2f}. {BI_T:,}세대까지.")
        say(f"         우연 없는 세계에서는 출발점에 따라 작은 출렁임(시간 표준편차 {small:.2f}%p)이나 큰 출렁임({big:.2f}%p)에 닿는다: "
            + ", ".join(f"출발 {s} → {DET[(k, gmid, s)]['name']} {DET[(k, gmid, s)]['sd']*100:.2f}%p" for s, _ in DET_STARTS) + ".")
        say("         (우연 없는 세계는 균형점 13.18%에서 정확히 출발하면 영원히 거기 머문다. 그래서 0.1%p 비킨 13.28%로 쟀다.)")
        say(f"         각 칸 = 그 세대까지 40세대 동안의 시간 표준편차가 {thr:.2f}%p(둘의 가운데)를 넘은 세계의 수 / 40.")
        say("         오간 횟수 = 40세대 토막마다 큰 쪽/작은 쪽을 가렸을 때, 한 세계가 쪽을 바꾼 횟수(세계 40개의 가운데값, 최고).")
        say("출발 | N | " + " | ".join(f"{c:,}세대" for c in BI_CHECKS) + " | 오간 횟수 가운데값 | 최고 | 큰 쪽에 있던 시간의 비율")
        t1 = time.time()
        for si, (sname, sx0) in enumerate((("13.18%", XS), ("20%", 0.20), ("50%", 0.50))):
            trb = simulate(k, [gmid], sx0, BI_T, tag=400 + 10 * ki + si)[:, :, 0, :]
            for ni in range(NS.size):
                blocks = trb[1:, :, ni].reshape(BI_T // 40, 40, WORLDS).std(axis=1) * 100
                isbig = blocks > thr
                sw = (isbig[1:] != isbig[:-1]).sum(axis=0)
                cnt = [int(isbig[c // 40 - 1].sum()) for c in BI_CHECKS]
                say(f"{sname:>6s} | {NS[ni]:>7,} | " + " | ".join(f"{c:2d}/40" for c in cnt)
                    + f" | {np.median(sw):4.1f} | {sw.max():2d} | {isbig.mean():4.2f}")
        say(f"   ({time.time()-t1:.0f}초)")
else:
    say("")
    say("[표 2-6] 두 모습이 함께 있는 gamma 구간은 격자에서 찾지 못했다.")

# ================================================================================================ 3
head("3. 한눈에: 조건마다 네 가지 자")
say("[표 3] 자 1·자 2의 기울기는 규모(집 100곳~102,400곳)가 커질 때 값이 줄어드는 빠르기. -0.5 근처면 1/sqrt(규모)로 줄어듦, 0 근처면 남음.")
say("       판정 규칙: 기울기 -0.35 이하 '줄어듦', -0.15 이상 '남음', 그 사이 '덜 줄어듦'. 세계가 40개라 표준편차 하나의 오차는 11%쯤이다.")
say("       자 3의 두 칸은 집 102,400곳에서 400세대 퍼짐 ÷ 25세대 퍼짐(1보다 크면 그사이 벌어졌다), 그리고 400세대 퍼짐 ÷ 한 세계의 출렁임(1이면 천장).")
say("반응 | gamma | 경계의 몇 배 | 우연 없는 세계의 모습 | 자1 스냅숏 기울기 A | B | 자1 긴 평균 기울기 A | 자2 기울기 A | 자2 값 N=102,400 (%p) | "
    "자3 400/25 A | B | 자3 400/천장 A | B")
for k, gi, g in rows():
    cells = []
    for sname in ("A", "B"):
        b = loglog_slope(S_SNAP[(k, g, sname)])
        cells.append(f"{fnum(b,5,2)} {slope_word(b)}")
    b = loglog_slope(S_MEAN[(k, g, "A")])
    cells.append(f"{fnum(b,5,2)} {slope_word(b)}")
    b = loglog_slope(T_SD[(k, g, "A")])
    cells.append(f"{fnum(b,5,2)} {slope_word(b)}")
    cells.append(f"{T_SD[(k, g, 'A')][-1]:6.2f}")
    r25, rce = [], []
    for sname in ("A", "B"):
        tr = SIM[(k, sname)][:, :, gi, -1]
        s25, s400 = float(spread_at(tr, 25)), float(spread_at(tr, 400))
        r25.append(f"{s400/s25:6.2f}")
        rce.append(f"{s400*100/T_SD[(k, g, sname)][-1]:5.2f}")
    say(f"{tagname(k, g)} | " + " | ".join(cells + r25 + rce))

say("")
say("[표 3ㄴ] 자 4를 한눈에: 세계 40개의 긴 평균(%)과 출렁임(%p, 마지막 100세대)의 최저~최고, 출렁임의 가장 큰 틈, 박자 위치별 세계 수.")
say("        긴 평균과 출렁임의 최저~최고가 좁으면 모습은 하나다. 박자 위치가 한 칸에 몰려 있으면 박자까지 같고, 흩어져 있으면 박자만 다르다.")
say("        출렁임의 최저~최고가 두 배쯤 벌어진 줄은 세계들이 작은 출렁임과 큰 출렁임으로 갈린 곳이다(표 2-6에서 센다).")
say("반응 | gamma | 경계의 몇 배 | 우연 없는 세계의 모습 | N | 긴 평균 A | 출렁임 A | 가장 큰 틈 A | 박자 위치 A | 박자 위치 B | 가장 큰 틈 B")
for k, gi, g in rows():
    for ni in (2, 3, 5):
        a = F4[(k, g, "A", ni)]
        b = F4[(k, g, "B", ni)]
        say(f"{tagname(k, g)} | {NS[ni]:>7,} | {a[0]:6.2f}~{a[1]:6.2f} | {a[2]:6.2f}~{a[4]:6.2f} | {a[5]*100:4.0f}% | "
            + "/".join(str(c) for c in a[7]) + " | " + "/".join(str(c) for c in b[7]) + f" | {b[5]*100:4.0f}%")

say("")
say(f"끝. 걸린 시간 {time.time()-T_START:.0f}초. 결과 파일: {OUTPATH}")
LOG.close()
