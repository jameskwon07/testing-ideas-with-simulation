# -*- coding: utf-8 -*-
"""new_customs: 사람들이 서로를 따라 하는데, 가끔 누군가 전에 없던 새것을 들여온다 (2026-12-23)

규칙은 모두 AI가 정했다. 확률 10/22/35%는 예시 숫자다.
(이 시뮬레이션은 그 10/22/35% 모델을 쓰지 않는다. '됨/안 됨' 둘 대신 이름표가 얼마든지 늘 수 있는
 '방식'을 다루는 다른 뼈대다. 그래서 13.18%로 모이던 모델과 숫자를 바로 견줄 수는 없고,
 "새것이 들어오는 길을 열면 무엇이 달라지는가"만 따로 본다.)

물음: 모이는 모델에 '새것이 계속 들어옴'을 넣으면 결과가 모이지 않게 되는가.

규칙
  1. 사람 N명. 각자 방식(이름표) 하나를 가진다. 방식 사이에 좋고 나쁨은 없다(이름만 다르다).
  2. 처음 상태는 모든 세계가 같다: 방식 10가지(0~9번), 각각 N/10명. (명세에 없어 가장 단순하게 정했다.)
  3. 세대마다 사람이 모두 바뀐다. 새 사람 N명이 저마다 따로 방식을 고른다.
     - 확률 1 - mu: 앞 세대의 방식 가운데 하나를 따른다. 방식 i를 고를 확률은 (앞 세대에서 그 방식을 가진 사람 수)^a 에 비례.
     - 확률 mu: 전에 없던 새 방식을 만든다(그 사람 혼자 가진 방식, 1명에서 시작).
  4. a = 1.0 은 아무나 한 사람을 골라 따라 함. a = 1.3 은 많은 쪽을 더 따름(동조). a = 0.7 은 적은 쪽을 더 따름.
  5. 새 방식은 세계마다 다른 것으로 친다(세계 A에서 생긴 새것과 세계 B에서 생긴 새것은 같은 것이 아니다).
     그래서 두 세계가 '같은 방식'을 가질 수 있는 것은 처음의 열 가지뿐이다.
  6. 대조(기제를 끈 경우)는 mu = 0 이다. 새것이 없으면 방식은 사라지기만 하고 생기지 않는다.
     동조의 대조는 a = 1.0 이다.

셈법(벡터 연산)
  - 한 세대 = 새것을 만드는 사람 수 m ~ 이항(N, mu), 나머지 N - m명은 다항분포(확률 = 사람 수^a 를 합이 1이 되게 나눈 것).
    사람 하나하나를 돌리지 않고 방식별 사람 수만 다룬다. 같은 조건의 세계들은 한 배열에 나란히 놓고 한꺼번에 돌린다.
  - 사람 수가 0이 된 방식의 자리는 새 방식이 다시 쓴다(이름표 번호는 새로 매긴다). 빈 자리가 많아지면 배열을 줄인다.

격자
  N = 100, 1,000, 10,000, 100,000 / mu = 0(대조), 0.0001, 0.001, 0.01 / a = 0.7, 1.0, 1.3
  2,000세대. 앞 1,000세대는 버리고 1,001~2,000세대(뒤쪽 절반)에서 잰다.
  세계 수: 조건마다 40개. 세계마다 난수 씨앗만 다르다.

재는 것
  - 1등 몫: 가장 많은 사람이 가진 방식의 비율.
  - 1등이 바뀐 횟수: 이웃한 두 세대에서 1등 방식의 이름표가 다른 횟수(100세대당). 동점이면 배열에서 앞에 있는 쪽.
    (두 방식이 비슷한 크기로 엎치락뒤치락할 때는 한 번의 교체가 여러 번으로 세어진다. 그래서 아래 둘을 함께 적는다.)
  - 1등 해 본 수: 재는 구간 동안 한 번이라도 1등이었던 방식의 수.
  - 같은 1등 유지: 1,001세대의 1등이 2,000세대에도 1등인 세계의 비율.
  - 몫 1%를 넘는 방식의 수: 사람 수 > 0.01 x N 인 방식의 수.
  - 같을 확률: 두 사람을 (같은 사람도 다시 뽑힐 수 있게) 뽑았을 때 방식이 같을 확률 = 몫의 제곱의 합.
  - 세계 사이 내용 거리 = 1 - (서로 다른 두 세계에서 한 사람씩 뽑았을 때 방식이 같을 확률) / (한 세계 안에서 같을 확률의 평균).
    0이면 세계들이 같은 것들로 채워져 있고, 1이면 겹치는 것이 하나도 없다.
  - 두 세계의 1등이 같을 확률: 세계 둘을 뽑았을 때 1등 방식이 같은 것일 확률.

네 가지 자
  (자 1) 세계 사이의 퍼짐: 같은 조건인 세계들 사이에서 마지막 결과의 표준편차. 규모가 커지면 줄어드는가.
  (자 2) 시간에 따른 출렁임: 한 세계 안에서 뒤쪽 절반 구간의 시간 표준편차. 규모가 커지면 줄어드는가.
  (자 3) 벌어짐: 25, 50, 100, 200, 400세대(와 1,000, 2,000세대)에서 세계 사이·사람 사이의 차이.
  (자 4) 결과의 가짓수: 도착하는 모습이 하나인가, 둘인가, 여럿인가.

보충 실험(본 격자만으로는 판가름이 안 나는 것을 따로 돌림. 모두 AI가 덧붙인 것이다)
  보충 1. mu = 0, a = 1.0 에서 하나로 굳을 때까지 돌려 걸린 세대 수를 잰다(규모에 비례하는가).
  보충 2. 처음에 방식 0번이 조금 앞선 채 시작하면(10% + d) 400세대 뒤에도 0번이 1등인가.
  보충 3. a = 1.0 에서 N x mu 가 같은 줄을, 시간을 N에 비례해 늘려 돌린다(모습과 출렁임이 규모와 무관한가).
  보충 4. a 를 0.90~1.20 사이에서 잘게 바꾸고(mu = 0.01), 처음 상태도 둘로 한다
          ('열 가지 동점'과 '모두 제각각' = N명이 모두 다른 방식). 굳음과 끝없는 바뀜의 경계가 어디인가, 처음에 따라 도착이 달라지는가.
  보충 5. 동조가 있을 때(a > 1, mu = 0.01) 50,000세대까지 돌려, 굳은 1등이 끝내 안 바뀌는지 가끔은 바뀌는지 본다.

검산
  a = 1.0 일 때 '같을 확률'의 기댓값은 점화식으로 정확히 계산된다. 잰 값이 이것과 맞는지 본다(표 0).
  a 가 1이 아닐 때는 한 세대 뒤의 몫이 (1 - mu) x 사람 수^a / 합 과 맞는지 본다(표 0).

실행: /usr/bin/python3 new_customs.py  → results/new_customs.txt
"""
import os
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "results")
OUT = os.path.join(OUT_DIR, "new_customs.txt")

NS = (100, 1000, 10000, 100000)
MUS = (0.0, 0.0001, 0.001, 0.01)
AS = (0.7, 1.0, 1.3)
G = 2000
BURN = 1000
SNAPS = (25, 50, 100, 200, 400, 1000, 2000)
K0 = 10
WORLDS = {100: 40, 1000: 40, 10000: 40, 100000: 40}
CHUNKS = {100: 1, 1000: 1, 10000: 4, 100000: 8}
BASE_SEED = 20261223
PROCS = 6


# ---------------------------------------------------------------------------------------------- 모델
def simulate(N, mu, a, W, G, burn, seed, init=None, snaps=SNAPS, stride=1):
    """세계 W개를 한꺼번에 G세대 돌린다. 방식별 사람 수 배열 cnt[세계, 자리]만 다룬다."""
    rng = np.random.default_rng(seed)
    if init is None:
        init = np.full(K0, N // K0, dtype=np.int64)
    init = np.asarray(init, dtype=np.int64)
    assert init.sum() == N
    k0 = init.size
    cap = max(32, k0 + k0 // 4 + 8)
    cnt = np.zeros((W, cap), np.int64)
    cnt[:, :k0] = init
    ids = np.full((W, cap), -1, np.int64)
    ids[:, :k0] = np.arange(k0)
    next_id = np.full(W, k0, np.int64)
    tbl = None if a == 1.0 else np.arange(N + 1, dtype=np.float64) ** a
    ar = np.arange(W)
    thr = 0.01 * N
    nrec = G // stride + 1
    S1 = np.full((W, nrec), np.nan)
    FF = np.full((W, nrec), np.nan)
    N1 = np.full((W, nrec), -1, np.int64)
    KL = np.full((W, nrec), -1, np.int64)
    TOP = np.full((W, nrec), -1, np.int64)
    snapidx = {s: i for i, s in enumerate(snaps)}
    XO = np.zeros((W, len(snaps), k0))
    changes = np.zeros(W, np.int64)
    fix_t = np.zeros(W, np.int64)
    prev_top = None
    leaks = 0
    for t in range(1, G + 1):
        w = cnt.astype(np.float64) if tbl is None else tbl[cnt]
        p = w / w.sum(axis=1, keepdims=True)
        if mu > 0.0:
            m = rng.binomial(N, mu, size=W)
            new = rng.multinomial(N - m, p)
        else:
            m = None
            new = rng.multinomial(N, p)
        # 다항분포 셈의 반올림 때문에 남은 사람이 빈 마지막 자리로 새는 일을 막는다(일어나면 세어 둔다)
        last = new[:, -1]
        if last.any():
            bad = np.flatnonzero((last > 0) & (cnt[:, -1] == 0))
            for r in bad:
                j = np.flatnonzero(cnt[r] > 0)[-1]
                new[r, j] += new[r, -1]
                new[r, -1] = 0
                leaks += 1
        if m is not None:
            rows = np.flatnonzero(m)
            if rows.size:
                short = int((m - (cap - np.count_nonzero(new, axis=1))).max())
                if short > 0:
                    add = max(short + 8, cap // 2)
                    new = np.concatenate([new, np.zeros((W, add), np.int64)], axis=1)
                    ids = np.concatenate([ids, np.full((W, add), -1, np.int64)], axis=1)
                    cap += add
                if rows.size == W:
                    sub, idsub, need, nid = new, ids, m, next_id
                else:
                    sub, idsub, need, nid = new[rows], ids[rows], m[rows], next_id[rows]
                empty = sub == 0
                rank = np.cumsum(empty, axis=1, dtype=np.int32)
                place = empty & (rank <= need[:, None])
                rr, cc = np.nonzero(place)
                sub[rr, cc] = 1
                idsub[rr, cc] = nid[rr] + rank[rr, cc] - 1
                if rows.size != W:
                    new[rows] = sub
                    ids[rows] = idsub
                next_id[rows] += need
        cnt = new
        # 빈 자리가 절반을 넘으면 살아 있는 방식을 앞으로 모으고 배열을 줄인다(순서는 그대로)
        if cap > 96 and t % 32 == 0:
            live = int(np.count_nonzero(cnt, axis=1).max())
            newcap = live + live // 4 + 32
            if newcap * 2 < cap:
                order = np.argsort(cnt == 0, axis=1, kind="stable")[:, :newcap]
                cnt = np.take_along_axis(cnt, order, axis=1)
                ids = np.take_along_axis(ids, order, axis=1)
                cap = newcap
        am = cnt.argmax(axis=1)
        topc = cnt[ar, am]
        topid = ids[ar, am]
        if prev_top is not None and t > burn + 1:
            changes += topid != prev_top
        prev_top = topid
        newly = (fix_t == 0) & (topc == N)
        if newly.any():
            fix_t[newly] = t
        if t % stride == 0 and (t > burn or t in snapidx):
            k = t // stride
            S1[:, k] = topc / N
            TOP[:, k] = topid
            N1[:, k] = (cnt > thr).sum(axis=1)
            FF[:, k] = (cnt * cnt).sum(axis=1) / float(N) ** 2
            KL[:, k] = np.count_nonzero(cnt, axis=1)
        if t in snapidx:
            si = snapidx[t]
            for i in range(k0):
                XO[:, si, i] = (cnt * (ids == i)).sum(axis=1) / N
    assert (cnt.sum(axis=1) == N).all()
    return dict(S1=S1, F=FF, N1=N1, KL=KL, TOP=TOP, XO=XO, changes=changes, fix_t=fix_t,
                leaks=np.array([leaks]), cap=np.array([cap]))


def fixation(N, W, gmax, seed):
    """보충 1: mu = 0, a = 1.0 에서 하나로 굳는 세대를 잰다. 굳은 세계는 더 돌리지 않는다."""
    rng = np.random.default_rng(seed)
    cnt = np.zeros((W, K0), np.int64)
    cnt[:] = N // K0
    fix_t = np.zeros(W, np.int64)
    win = np.full(W, -1, np.int64)
    act = np.arange(W)
    t = 0
    while act.size and t < gmax:
        t += 1
        new = rng.multinomial(N, cnt[act] / float(N))
        cnt[act] = new
        done = new.max(axis=1) == N
        if done.any():
            fix_t[act[done]] = t
            win[act[done]] = new[done].argmax(axis=1)
            act = act[~done]
    return dict(fix_t=fix_t, win=win)


def check_H(N, mu, W, G, snaps, seed):
    """검산: a = 1.0 에서 '같을 확률'의 세계 평균과 표준오차(세계를 아주 많이 돌림)."""
    r = simulate(N, mu, 1.0, W, G, G, seed, snaps=snaps)
    f = r["F"][:, list(snaps)]
    return dict(mean=f.mean(axis=0), se=f.std(axis=0, ddof=1) / np.sqrt(W), leaks=r["leaks"])


def check_rule(a, N, mu, W, init, seed):
    """검산: 한 세대 뒤 처음 방식들의 몫의 세계 평균과 표준오차."""
    r = simulate(N, mu, a, W, 1, 1, seed, init=init, snaps=(1,))
    x = r["XO"][:, 0, :]
    return dict(mean=x.mean(axis=0), se=x.std(axis=0, ddof=1) / np.sqrt(W), leaks=r["leaks"])


def job(task):
    kind, key, kw = task
    t0 = time.time()
    if kind == "fix":
        r = fixation(**kw)
    elif kind == "chkH":
        r = check_H(**kw)
    elif kind == "chkR":
        r = check_rule(**kw)
    else:
        r = simulate(**kw)
    return kind, key, r, time.time() - t0


# ---------------------------------------------------------------------------------------------- 출력
LOG = None


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


def head(title, meaning):
    say("")
    say("=" * 118)
    say(title)
    say("  뜻: " + meaning)
    say("=" * 118)


def slope(ns, vals):
    """log(값) 대 log(N)의 기울기. -0.5면 1/sqrt(N)로 줄어드는 것, 0이면 규모와 무관."""
    ns = np.asarray(ns, float)
    vals = np.asarray(vals, float)
    ok = vals > 0
    if ok.sum() < 3:
        return None
    return float(np.polyfit(np.log(ns[ok]), np.log(vals[ok]), 1)[0])


def fs(x, nd=2):
    return "    -" if x is None else f"{x:+.{nd}f}"


def merge(parts):
    keys = parts[0].keys()
    return {k: np.concatenate([p[k] for p in parts], axis=0) for k in keys}


def pair_same(tops):
    """세계 둘을 뽑았을 때 1등이 같은 것일 확률. 새 방식(번호 >= K0)은 세계마다 다른 것으로 친다."""
    W = tops.size
    c = np.bincount(tops[tops < K0], minlength=K0)
    return float((c * (c - 1)).sum()) / (W * (W - 1))


def content_distance(XO, Fsnap):
    """세계 사이 내용 거리. XO[세계, 시점, 처음 열 가지의 몫], Fsnap[세계, 시점]."""
    W = XO.shape[0]
    tot = XO.sum(axis=0)
    between = ((tot * tot).sum(axis=1) - (XO * XO).sum(axis=(0, 2))) / (W * (W - 1))
    within = Fsnap.mean(axis=0)
    return 1.0 - between / within, between, within


def expected_H(N, mu, t_from, t_to):
    """a = 1.0 일 때 '같을 확률'의 기댓값(정확한 점화식): H' = 1/N + (1 - 1/N)(1 - mu)^2 H, H0 = 0.1."""
    lam = (1.0 - 1.0 / N) * (1.0 - mu) ** 2
    hstar = (1.0 / N) / (1.0 - lam)
    t = np.arange(t_from, t_to + 1)
    h = hstar + (0.1 - hstar) * lam ** t
    return hstar, float(h.mean()), 1.0 / (1.0 - lam)


# ---------------------------------------------------------------------------------------------- 실행
def main():
    global LOG
    os.makedirs(OUT_DIR, exist_ok=True)
    LOG = open(OUT, "w")
    T0 = time.time()

    tasks = []
    # 본 격자
    for ia, a in enumerate(AS):
        for im, mu in enumerate(MUS):
            for iN, N in enumerate(NS):
                W = WORLDS[N]
                nch = CHUNKS[N]
                for c in range(nch):
                    kw = dict(N=N, mu=mu, a=a, W=W // nch, G=G, burn=BURN, seed=[BASE_SEED, 1, ia, im, iN, c])
                    cost = N * (mu + 1e-5) * (30.0 if a < 1 else 1.0)
                    tasks.append((cost, ("grid", (a, mu, N, c), kw)))
    # 보충 1: 굳는 시간
    FIX_N = (100, 1000, 10000, 100000)
    for iN, N in enumerate(FIX_N):
        kw = dict(N=N, W=WORLDS[N], gmax=20 * N, seed=[BASE_SEED, 2, iN])
        tasks.append((N * 1e-4, ("fix", N, kw)))
    # 보충 2: 조금 앞선 채 시작
    HEAD_D = (0.0, 0.01, 0.02, 0.05, 0.10)
    HEAD_SET = [(0.0, 0.7), (0.0, 1.0), (0.0, 1.3), (0.001, 1.0), (0.001, 1.3)]
    for ih, (mu, a) in enumerate(HEAD_SET):
        for iN, N in enumerate(NS):
            for idd, d in enumerate(HEAD_D):
                n0 = int(round(N * (0.10 + d)))
                rest = N - n0
                init = np.full(K0, rest // (K0 - 1), dtype=np.int64)
                init[0] = n0
                init[1:1 + rest % (K0 - 1)] += 1
                kw = dict(N=N, mu=mu, a=a, W=40, G=400, burn=400, seed=[BASE_SEED, 3, ih, iN, idd],
                          init=init, snaps=(400,))
                tasks.append((N * (mu + 1e-5) * 0.2, ("head", (mu, a, N, d), kw)))
    # 보충 3: 시간을 N에 비례해 늘린 실행 (a = 1.0)
    LONG = [  # (N x mu, N, mu, 총 세대 = mult x N, 조각 수)
        (1, 100, 0.01, 20, 1), (1, 1000, 0.001, 20, 1), (1, 10000, 0.0001, 20, 2),
        (10, 1000, 0.01, 2, 1), (10, 10000, 0.001, 2, 2), (10, 100000, 0.0001, 2, 4),
    ]
    for il, (nm, N, mu, mult, nch) in enumerate(LONG):
        W = WORLDS[N]
        for c in range(nch):
            kw = dict(N=N, mu=mu, a=1.0, W=W // nch, G=mult * N, burn=mult * N // 2, seed=[BASE_SEED, 4, il, c],
                      snaps=(), stride=max(1, N // 100))
            tasks.append((N * mult * 2e-4, ("long", (nm, N, mu, c), kw)))
    # 보충 4: a 를 잘게 바꿈, 처음 상태 둘
    SW_A = (0.90, 0.95, 0.98, 0.99, 1.00, 1.01, 1.02, 1.05, 1.10, 1.20)
    SW_N = (100, 1000, 10000)
    SW_MU = 0.01
    SW_START = ("열 가지 동점", "모두 제각각")
    for iN, N in enumerate(SW_N):
        for ia, a in enumerate(SW_A):
            for ist, st in enumerate(SW_START):
                init = None if ist == 0 else np.ones(N, dtype=np.int64)
                kw = dict(N=N, mu=SW_MU, a=a, W=40, G=G, burn=BURN, seed=[BASE_SEED, 5, iN, ia, ist],
                          init=init, snaps=())
                cost = N * SW_MU * (8.0 if a < 1 else (2.0 if a == 1 else 0.3)) * (1 + ist)
                tasks.append((cost, ("sweep", (N, a, ist), kw)))
    # 보충 5: 굳은 것은 끝내 안 바뀌는가 (긴 실행)
    LOCK = [(100, 1.02), (100, 1.05), (100, 1.10), (100, 1.30), (1000, 1.01), (1000, 1.02), (1000, 1.05)]
    LOCK_G, LOCK_BURN, LOCK_ST = 50000, 1000, 50
    for i, (N, a) in enumerate(LOCK):
        kw = dict(N=N, mu=SW_MU, a=a, W=40, G=LOCK_G, burn=LOCK_BURN, seed=[BASE_SEED, 8, i], snaps=(), stride=LOCK_ST)
        tasks.append((8.0, ("lock", (N, a), kw)))
    # 검산
    CHK_H = [(100, 0.01, 10000, 100, (10, 30, 100)), (1000, 0.001, 4000, 400, (50, 150, 400))]
    for i, (N, mu, W, g, sn) in enumerate(CHK_H):
        tasks.append((5.0, ("chkH", i, dict(N=N, mu=mu, W=W, G=g, snaps=sn, seed=[BASE_SEED, 6, i]))))
    CHK_INIT = np.array([500, 300, 200], dtype=np.int64)
    CHK_R = (0.7, 1.3)
    for i, a in enumerate(CHK_R):
        tasks.append((1.0, ("chkR", a, dict(a=a, N=1000, mu=0.01, W=4000, init=CHK_INIT, seed=[BASE_SEED, 7, i]))))

    tasks.sort(key=lambda x: -x[0])
    tasks = [t for _, t in tasks]
    res = {}
    spent = {}
    with Pool(PROCS) as pool:
        for kind, key, r, dt in pool.imap_unordered(job, tasks, chunksize=1):
            res[(kind, key)] = r
            spent[(kind, key)] = dt
    t_sim = time.time() - T0

    # 조각 합치기
    grid = {}
    for a in AS:
        for mu in MUS:
            for N in NS:
                grid[(a, mu, N)] = merge([res[("grid", (a, mu, N, c))] for c in range(CHUNKS[N])])
    longr = {}
    for nm, N, mu, mult, nch in LONG:
        longr[(nm, N)] = merge([res[("long", (nm, N, mu, c))] for c in range(nch)])

    win = slice(BURN + 1, G + 1)
    half = (G - BURN) // 2
    w1 = slice(BURN + 1, BURN + half + 1)
    w2 = slice(BURN + half + 1, G + 1)
    ncomp = G - BURN - 1

    say("new_customs: 사람들이 서로를 따라 하는데, 가끔 누군가 전에 없던 새것을 들여온다 (2026-12-23)")
    say("규칙은 모두 AI가 정했다. 확률 10/22/35%는 예시 숫자다(이 시뮬레이션은 그 숫자를 쓰지 않는다).")
    say("처음 상태: 방식 10가지, 각각 N/10명(모든 세계가 같다). 세대마다 N명이 새로 방식을 고른다.")
    say("  확률 1 - mu 로 앞 세대를 따름(방식 i를 고를 확률은 사람 수^a 에 비례), 확률 mu 로 전에 없던 새 방식을 만듦.")
    say("  a = 1.0 아무나 따라 함 / a = 1.3 많은 쪽을 더 따름(동조) / a = 0.7 적은 쪽을 더 따름. mu = 0 이 대조(새것 없음).")
    say("  새 방식은 세계마다 다른 것으로 친다. 방식 사이에 좋고 나쁨은 없다.")
    say("2,000세대, 재는 구간은 1,001~2,000세대. 세계는 조건마다 40개, 씨앗만 다르다.")
    say("몫과 확률은 모두 %로 적는다. '퍼짐'과 '출렁임'은 표준편차(%p).")
    leaks = int(sum(int(r["leaks"].sum()) for r in res.values() if "leaks" in r))
    say(f"셈 점검: 세대마다 사람 수 합 = N 확인. 반올림으로 빈 자리에 사람이 샌 일 {leaks}번.")

    # ------------------------------------------------------------------ 표 0: 검산
    head("[표 0] 검산: 시뮬레이션이 규칙대로 짜였는가",
         "잰 값과 계산값의 차이가 표준오차의 3배 안이면 맞는 것이다(차이/오차 열).")
    say("  (가) a = 1.0, 본 격자: '두 사람의 방식이 같을 확률'의 구간 평균을 정확한 계산식과 견줌.")
    say("      계산식: 다음 세대의 같을 확률 = 1/N + (1 - 1/N)(1 - mu)^2 x 지금의 같을 확률, 처음 값 10%.")
    say("      '자리 잡는 시간' = 처음 흔적이 1/e 로 줄어드는 세대 수. 이것이 1,000에 가깝거나 더 크면 재는 구간에서도 아직 가는 중이다.")
    say(f"{'mu':>7s} {'N':>7s} {'N x mu':>7s} | {'자리 잡는 시간':>12s} {'끝값(계산)':>10s} | {'구간 평균(계산)':>13s} {'구간 평균(잰 값)':>14s} {'표준오차':>8s} {'차이/오차':>8s}")
    for mu in MUS:
        for N in NS:
            r = grid[(1.0, mu, N)]
            hstar, hexp, tau = expected_H(N, mu, BURN + 1, G)
            per = r["F"][:, win].mean(axis=1)
            se = per.std(ddof=1) / np.sqrt(per.size)
            z = (per.mean() - hexp) / se if se > 0 else float("nan")
            say(f"{mu:>7.4f} {N:>7d} {N*mu:>7.2f} | {tau:>14.0f} {100*hstar:>12.3f} | {100*hexp:>15.3f} {100*per.mean():>16.3f} {100*se:>10.3f} {z:>+9.2f}")
    say("")
    say("  (나) a = 1.0, 세계를 아주 많이 돌린 정밀 검산: 같은 계산식과 세 시점에서 견줌.")
    say(f"{'mu':>7s} {'N':>7s} {'세계':>6s} {'세대':>5s} | {'계산':>9s} {'잰 값':>9s} {'표준오차':>8s} {'차이/오차':>8s}")
    for i, (N, mu, W, g, sn) in enumerate(CHK_H):
        r = res[("chkH", i)]
        for j, s in enumerate(sn):
            e = expected_H(N, mu, s, s)[1]
            say(f"{mu:>7.4f} {N:>7d} {W:>7d} {s:>6d} | {100*e:>10.4f} {100*r['mean'][j]:>10.4f} {100*r['se'][j]:>10.4f} {(r['mean'][j]-e)/r['se'][j]:>+9.2f}")
    say("")
    say("  (다) a 가 1이 아닐 때의 고르는 규칙: 처음 몫 50/30/20%(N 1,000, mu 0.01, 세계 4,000개)에서 한 세대 뒤의 몫.")
    say("      계산: (1 - mu) x 사람 수^a / 합.")
    say(f"{'a':>4s} {'방식':>4s} | {'계산':>9s} {'잰 값':>9s} {'표준오차':>8s} {'차이/오차':>8s}")
    for a in CHK_R:
        r = res[("chkR", a)]
        wgt = CHK_INIT.astype(float) ** a
        e = (1 - 0.01) * wgt / wgt.sum()
        for j in range(3):
            say(f"{a:>4.1f} {j:>5d} | {100*e[j]:>10.4f} {100*r['mean'][j]:>10.4f} {100*r['se'][j]:>10.4f} {(r['mean'][j]-e[j])/r['se'][j]:>+9.2f}")

    # ------------------------------------------------------------------ 표 1: 모습
    head("[표 1] 모습: 재는 구간(1,001~2,000세대)의 시간·세계 평균",
         "새것이 들어오는 빠르기(mu), 따르는 방식(a), 규모(N)에 따라 세상의 모습이 어떻게 달라지는가.")
    say("  '변화' = 구간 뒤 500세대 평균이 앞 500세대 평균보다 몇 % 달라졌나. 0에서 멀면 아직 자리 잡지 못하고 가는 중이다.")
    say("  '굳은 세계' = 2,000세대 안에 한 방식이 100%가 된 세계 수(mu = 0 인 줄에만 적는다).")
    say(f"{'a':>4s} {'mu':>7s} {'N':>7s} | {'1등 몫':>9s} {'1%넘는 수':>8s} {'같을 확률':>9s} {'살아 있는 방식 수':>14s} | {'1등 몫 변화':>10s} {'방식 수 변화':>10s} | {'굳은 세계':>8s}")
    shape = {}
    for a in AS:
        for mu in MUS:
            for N in NS:
                r = grid[(a, mu, N)]
                W = r["S1"].shape[0]
                s1 = r["S1"][:, win].mean()
                n1 = r["N1"][:, win].mean()
                f = r["F"][:, win].mean()
                kl = r["KL"][:, win].mean()
                ds = 100 * (r["S1"][:, w2].mean() / r["S1"][:, w1].mean() - 1)
                dk = 100 * (r["KL"][:, w2].mean() / r["KL"][:, w1].mean() - 1)
                nfix = f"{int((r['fix_t'] > 0).sum()):>5d}/{W}" if mu == 0 else "       -"
                shape[(a, mu, N)] = (s1, n1, f, kl)
                say(f"{a:>4.1f} {mu:>7.4f} {N:>7d} | {100*s1:>10.3f} {n1:>10.2f} {100*f:>10.3f} {kl:>16.1f} | {ds:>+10.1f}% {dk:>+10.1f}% | {nfix}")
            say("")

    # ------------------------------------------------------------------ 표 2: 자 1
    head("[표 2] 자 1 - 세계 사이의 퍼짐: 같은 조건·다른 씨앗인 세계들 사이에서 1등 몫의 표준편차(%p)",
         "우연이 평균에 묻히면 퍼짐이 1/sqrt(N)로 줄어든다(기울기 -0.5). 기울기가 0에 가까우면 규모가 커져도 퍼짐이 남는다.")
    say("  '마지막' = 2,000세대째 한 시점. '열 시점' = 1,100, 1,200, ..., 2,000세대에서 잰 퍼짐의 제곱평균제곱근(덜 흔들리는 값).")
    say("  '기울기' = log(퍼짐) 대 log(N)의 기울기(네 규모, 열 시점 값으로). 퍼짐이 0인 칸이 둘 이상이면 '-'.")
    say("  '상대 퍼짐' = 열 시점 퍼짐 / 1등 몫의 평균(%). 1등 몫 자체가 규모에 따라 달라질 때는 이쪽을 본다.")
    say("  주의: 표 1에서 '변화'가 큰 칸(a = 1.0 의 여러 칸)은 아직 가는 중이라, 그 기울기는 자리 잡은 뒤의 값이 아니다.")
    say(f"{'a':>4s} {'mu':>7s} | " + " ".join(f"{'N=' + str(N):>19s}" for N in NS) + f" | {'기울기':>6s} | 상대 퍼짐(%): " + " ".join(f"{'N=' + str(N):>9s}" for N in NS))
    say(f"{'':>4s} {'':>7s} | " + " ".join(f"{'마지막':>8s} {'열 시점':>8s}" for N in NS) + " |")
    ten = [BURN + 100 * i for i in range(1, 11)]
    spread = {}
    for a in AS:
        for mu in MUS:
            cells, vals, rcells = [], [], []
            for N in NS:
                r = grid[(a, mu, N)]
                last = r["S1"][:, G].std()
                rms = float(np.sqrt((r["S1"][:, ten].var(axis=0)).mean()))
                spread[(a, mu, N)] = (last, rms)
                vals.append(rms)
                cells.append(f"{100*last:>10.4f} {100*rms:>10.4f}")
                rcells.append(f"{100*rms/shape[(a, mu, N)][0]:>9.2f}")
            say(f"{a:>4.1f} {mu:>7.4f} | " + " ".join(cells) + f" | {fs(slope(NS, vals)):>6s} |               " + " ".join(rcells))
        say("")

    # ------------------------------------------------------------------ 표 3: 자 2
    head("[표 3] 자 2 - 시간에 따른 출렁임: 한 세계 안에서 1,001~2,000세대 동안 1등 몫의 시간 표준편차(%p), 세계 평균",
         "자리 잡은 뒤에도 계속 움직이는가. 기울기 -0.5면 규모가 커질수록 1/sqrt(N)로 잔잔해지는 것이다.")
    say("  '상대' = 시간 출렁임 / 1등 몫의 평균(%).")
    say("  '1등 바뀜' = 이웃한 두 세대에서 1등 방식의 이름표가 다른 횟수(100세대당, 세계 평균). 엎치락뒤치락도 다 센다.")
    say("  '1등 해 본 수' = 한 세계에서 1,000세대 동안 1등을 해 본 방식의 수(세계 평균).")
    say("  '같은 1등 유지' = 1,001세대의 1등이 2,000세대에도 1등인 세계의 비율(%). '처음 것이 1등' = 2,000세대째 1등이 처음 열 가지 가운데 하나인 세계의 비율(%).")
    say(f"{'a':>4s} {'mu':>7s} {'N':>7s} | {'시간 출렁임':>10s} {'x sqrt(N)':>10s} {'상대(%)':>8s} | {'1등 바뀜/100세대':>14s} {'1등 해 본 수':>11s} {'같은 1등 유지':>12s} {'처음 것이 1등':>12s}")
    tstd = {}
    for a in AS:
        for mu in MUS:
            vals = []
            for N in NS:
                r = grid[(a, mu, N)]
                ts = r["S1"][:, win].std(axis=1).mean()
                ch = r["changes"].mean() * 100.0 / ncomp
                nd = np.mean([np.unique(row).size for row in r["TOP"][:, win]])
                keep = 100.0 * (r["TOP"][:, BURN + 1] == r["TOP"][:, G]).mean()
                orig = 100.0 * (r["TOP"][:, G] < K0).mean()
                tstd[(a, mu, N)] = (ts, ch, nd, orig, keep)
                vals.append(ts)
                say(f"{a:>4.1f} {mu:>7.4f} {N:>7d} | {100*ts:>11.4f} {100*ts*np.sqrt(N):>10.2f} {100*ts/shape[(a, mu, N)][0]:>9.2f} | {ch:>16.2f} {nd:>13.1f} {keep:>13.1f} {orig:>13.1f}")
            say(f"{'':>4s} {'':>7s} {'':>7s} | 기울기 {fs(slope(NS, vals))}")
            say("")

    # ------------------------------------------------------------------ 표 4: 자 3
    head("[표 4-가] 자 3 - 벌어짐: 세계 사이 내용 거리(%)의 시간 변화",
         "같은 처음에서 출발한 세계들이 서로 얼마나 다른 것들로 채워지는가. 0 = 같은 것들, 100 = 겹치는 것이 없음.")
    say("  내용 거리 = 1 - (다른 두 세계에서 한 사람씩 뽑아 방식이 같을 확률) / (한 세계 안에서 같을 확률의 평균).")
    say("  열 가지 가운데 하나로 제각각 굳으면 90%가 된다(두 세계가 우연히 같은 것으로 굳을 확률 10%). 100%는 처음 열 가지가 다 사라졌다는 뜻이다.")
    hdr = f"{'a':>4s} {'mu':>7s} {'N':>7s} | " + " ".join(f"{str(s) + '세대':>8s}" for s in SNAPS)
    say(hdr)
    for a in AS:
        for mu in MUS:
            for N in NS:
                r = grid[(a, mu, N)]
                d, b, wi = content_distance(r["XO"], r["F"][:, list(SNAPS)])
                say(f"{a:>4.1f} {mu:>7.4f} {N:>7d} | " + " ".join(f"{100*x:>10.2f}" for x in d))
            say("")

    head("[표 4-나] 자 3 - 벌어짐: 두 세계의 1등이 같은 것일 확률(%)의 시간 변화",
         "같은 처음에서 출발한 두 세계에서 1등 방식이 같은가. 열 가지 가운데 제각각이면 10% 안팎, 모두 새것으로 바뀌면 0%.")
    say("  0세대에는 열 가지가 동점이라 1등이 없다. 그래서 25세대부터 적는다.")
    say(hdr)
    for a in AS:
        for mu in MUS:
            for N in NS:
                r = grid[(a, mu, N)]
                say(f"{a:>4.1f} {mu:>7.4f} {N:>7d} | " + " ".join(f"{100*pair_same(r['TOP'][:, s]):>10.1f}" for s in SNAPS))
            say("")

    head("[표 4-다] 자 3 - 벌어짐: 세계 사이 1등 몫의 표준편차(%p)의 시간 변화",
         "세계마다 1등의 크기가 얼마나 달라지는가. 시간이 가도 계속 커지는지, 어느 값에서 멈추는지 본다.")
    say(hdr)
    for a in AS:
        for mu in MUS:
            for N in NS:
                r = grid[(a, mu, N)]
                say(f"{a:>4.1f} {mu:>7.4f} {N:>7d} | " + " ".join(f"{100*r['S1'][:, s].std():>10.4f}" for s in SNAPS))
            say("")

    head("[표 4-라] 자 3 - 벌어짐: 한 세계 안에서 두 사람의 방식이 다를 확률(%)의 시간 변화, 세계 평균",
         "한 세계 안의 사람 사이 차이가 커지는가 줄어드는가. 처음 값은 90%(열 가지가 똑같이 나뉨). 0이면 모두 같은 방식.")
    say(hdr)
    for a in AS:
        for mu in MUS:
            for N in NS:
                r = grid[(a, mu, N)]
                say(f"{a:>4.1f} {mu:>7.4f} {N:>7d} | " + " ".join(f"{100*(1 - r['F'][:, s].mean()):>10.3f}" for s in SNAPS))
            say("")

    # ------------------------------------------------------------------ 표 5: 자 4
    head("[표 5] 자 4 - 결과의 가짓수: 2,000세대째 세계들이 어떤 모습에 있는가",
         "도착하는 모습이 하나인가 여럿인가. 세계 수를 1등 몫으로 네 칸에 나눠 센다.")
    say("  독점 = 1등 몫 90% 이상 / 과점 = 50~90% / 여럿 = 10~50% / 잘게 = 10% 미만.")
    say("  '시간 비율' = 1,001~2,000세대의 모든 세계·세대를 같은 네 칸으로 나눈 비율(%). 한 세계가 칸 사이를 오가는지 본다.")
    say("  '1등의 가짓수' = 2,000세대째 세계들의 1등 방식이 몇 가지인가(새 방식은 세계마다 다른 것으로 셈).")
    say(f"{'a':>4s} {'mu':>7s} {'N':>7s} | {'독점':>4s} {'과점':>4s} {'여럿':>4s} {'잘게':>4s} | {'1등 몫 최소~최대':>18s} | {'1등의 가짓수':>10s} | 시간 비율: {'독점':>5s} {'과점':>5s} {'여럿':>5s} {'잘게':>5s}")
    for a in AS:
        for mu in MUS:
            for N in NS:
                r = grid[(a, mu, N)]
                W = r["S1"].shape[0]
                s = r["S1"][:, G]
                c = [int((s >= 0.9).sum()), int(((s >= 0.5) & (s < 0.9)).sum()),
                     int(((s >= 0.1) & (s < 0.5)).sum()), int((s < 0.1).sum())]
                sw = r["S1"][:, win]
                tf = [100 * (sw >= 0.9).mean(), 100 * ((sw >= 0.5) & (sw < 0.9)).mean(),
                      100 * ((sw >= 0.1) & (sw < 0.5)).mean(), 100 * (sw < 0.1).mean()]
                tops = r["TOP"][:, G]
                nkinds = np.unique(tops[tops < K0]).size + int((tops >= K0).sum())
                say(f"{a:>4.1f} {mu:>7.4f} {N:>7d} | {c[0]:>5d} {c[1]:>5d} {c[2]:>5d} {c[3]:>5d} | {100*s.min():>9.3f} ~ {100*s.max():<9.3f} | {nkinds:>7d}/{W:<3d} |          "
                    + " ".join(f"{x:>6.1f}" for x in tf))
            say("")

    # ------------------------------------------------------------------ 표 6: N x mu 가 같은 줄
    head("[표 6] a = 1.0 에서 N x mu 가 같은 조건끼리 나란히 놓기 (본 격자, 같은 2,000세대)",
         "한 세대에 들어오는 새것의 수(N x mu)가 같으면 규모가 달라도 모습이 같은가, 무엇이 달라지는가.")
    say("  자리 잡는 시간이 1,000세대에 가깝거나 더 긴 줄은 아직 가는 중이라 모습을 견줄 수 없다(보충 3에서 시간을 늘려 다시 잰다).")
    say(f"{'N x mu':>7s} {'N':>7s} {'mu':>7s} | {'자리 잡는 시간':>12s} | {'1등 몫':>8s} {'1%넘는 수':>8s} {'같을 확률':>9s} | {'세계 사이 퍼짐':>12s} {'시간 출렁임':>10s} | {'바뀜/100세대':>11s} {'1등 해 본 수':>11s} {'같은 1등 유지':>12s}")
    for nm in (0.1, 1.0, 10.0, 100.0):
        for N in NS:
            for mu in MUS:
                if mu > 0 and abs(N * mu - nm) < 1e-9:
                    s1, n1, f, kl = shape[(1.0, mu, N)]
                    _, _, tau = expected_H(N, mu, 1, 2)
                    ts, ch, nd, orig, keep = tstd[(1.0, mu, N)]
                    say(f"{nm:>7.1f} {N:>7d} {mu:>7.4f} | {tau:>14.0f} | {100*s1:>9.3f} {n1:>10.2f} {100*f:>10.3f} | {100*spread[(1.0, mu, N)][1]:>14.4f} {100*ts:>11.4f} | {ch:>13.2f} {nd:>13.1f} {keep:>13.1f}")
        say("")

    # ------------------------------------------------------------------ 보충 1
    head("[보충 1] 대조(mu = 0, a = 1.0)를 하나로 굳을 때까지 돌림: 굳는 데 걸린 세대 수",
         "새것이 없으면 결국 하나로 굳는다. 그런데 걸리는 시간이 규모에 비례하면, 큰 세계는 오랫동안 '아직 가는 중'으로 보인다.")
    say("  최대 20 x N 세대까지 돌렸다. '이긴 방식의 가짓수' = 세계들이 굳은 방식이 처음 열 가지 가운데 몇 가지인가.")
    say("  참고: 확산 근사 계산식으로는 평균 약 1.90 x N 세대(-2N x 합[(1 - p) ln(1 - p)], p = 0.1이 열 개. AI가 기억으로 적은 식이다).")
    say(f"{'N':>7s} {'세계':>4s} | {'굳은 세계':>8s} | {'가장 이른':>9s} {'가운데':>9s} {'평균':>10s} {'가장 늦은':>9s} | {'평균/N':>7s} | {'이긴 방식의 가짓수':>14s}")
    for N in FIX_N:
        r = res[("fix", N)]
        ft = r["fix_t"]
        W = ft.size
        done = ft[ft > 0]
        if done.size:
            say(f"{N:>7d} {W:>5d} | {done.size:>6d}/{W:<3d} | {done.min():>10d} {int(np.median(done)):>10d} {done.mean():>11.0f} {done.max():>10d} | {done.mean()/N:>7.2f} | {np.unique(r['win'][r['win'] >= 0]).size:>10d}")
        else:
            say(f"{N:>7d} {W:>5d} | {0:>6d}/{W:<3d} |          -          -           -          - |       - |          -")
    say("  본 격자(mu = 0, 2,000세대)에서 굳은 세계 수, a별:")
    say(f"{'a':>6s} | " + " ".join(f"{'N=' + str(N):>12s}" for N in NS) + "   (굳은 세계 수/세계 수, 괄호는 굳은 세대의 가운데 값)")
    for a in AS:
        cells = []
        for N in NS:
            ft = grid[(a, 0.0, N)]["fix_t"]
            done = ft[ft > 0]
            med = f"({int(np.median(done))})" if done.size else "(-)"
            cells.append(f"{str(done.size) + '/' + str(ft.size) + med:>12s}")
        say(f"{a:>6.1f} | " + " ".join(cells))

    # ------------------------------------------------------------------ 보충 2
    head("[보충 2] 처음에 방식 0번이 조금 앞선 채 시작하면: 400세대째 0번이 1등인 세계의 비율(%), 세계 40개",
         "본 격자는 열 가지가 동점에서 출발해 1등이 우연으로 정해진다. 조금이라도 앞선 쪽이 있으면 우연이 뒤집을 수 있는가.")
    say("  처음 몫: 0번 = 10% + d, 나머지 아홉 가지가 남은 사람을 똑같이 나눔(나누어떨어지지 않으면 1명씩 차이).")
    say("  d = 0 은 동점이라 10% 안팎이 나와야 한다. 100%면 앞선 쪽이 반드시 이기는 것이고(우연이 못 뒤집음), 그 사이면 씨앗에 따라 갈린 것이다.")
    say("  세계가 40개라 한 칸의 오차는 +-5~8%p쯤 된다.")
    say(f"{'mu':>7s} {'a':>4s} {'N':>7s} | " + " ".join(f"{'d=' + str(int(round(d * 100))) + '%p':>8s}" for d in HEAD_D))
    for mu, a in HEAD_SET:
        for N in NS:
            cells = []
            for d in HEAD_D:
                r = res[("head", (mu, a, N, d))]
                cells.append(f"{100.0 * (r['TOP'][:, 400] == 0).mean():>8.1f}")
            say(f"{mu:>7.4f} {a:>4.1f} {N:>7d} | " + " ".join(cells))
        say("")

    # ------------------------------------------------------------------ 보충 3
    head("[보충 3] a = 1.0, N x mu 가 같은 줄을 시간을 N에 비례해 늘려 돌림",
         "시간을 규모에 맞춰 늘리면 모습과 출렁임의 크기가 규모와 무관해지는가(= 규모는 빠르기만 바꾸는가).")
    say("  N x mu = 1 인 줄: 총 20 x N 세대, 뒤 10 x N 세대에서 잼.  N x mu = 10 인 줄: 총 2 x N 세대, 뒤 N 세대에서 잼.")
    say("  몫은 N/100 세대마다 적어 평균했다. '세계 사이 퍼짐' = 구간 안 열 시점에서 잰 퍼짐의 제곱평균제곱근.")
    say("  '같을 확률(계산)' = 표 0의 계산식으로 구한 끝값.")
    say("  '바뀜/100세대' = 이웃한 두 세대 사이에서 센 값. '간격 바뀜' = N/100 세대 간격으로 본 1등이 달라진 횟수를 N세대당으로 고친 값.")
    say("  '1등 해 본 수' = 재는 구간에서 N/100 세대 간격으로 봤을 때 1등이었던 방식의 수(세계 평균). 같은 줄끼리는 구간 길이가 N의 같은 배수다.")
    say(f"{'N x mu':>7s} {'N':>7s} {'mu':>7s} {'총 세대':>8s} {'세계':>4s} | {'1등 몫':>8s} {'1%넘는 수':>8s} {'같을 확률':>9s} {'(계산)':>8s} | {'세계 사이 퍼짐':>12s} {'시간 출렁임':>10s} | {'바뀜/100세대':>11s} {'간격 바뀜/N세대':>13s} {'1등 해 본 수':>11s}")
    for nm, N, mu, mult, nch in LONG:
        r = longr[(nm, N)]
        st = max(1, N // 100)
        Gl = mult * N
        k0, k1 = (Gl // 2) // st + 1, Gl // st
        wl = slice(k0, k1 + 1)
        s1 = r["S1"][:, wl]
        tenk = [k0 - 1 + (k1 - k0 + 1) * i // 10 for i in range(1, 11)]
        rms = float(np.sqrt(r["S1"][:, tenk].var(axis=0).mean()))
        ch = r["changes"].mean() * 100.0 / (Gl - Gl // 2 - 1)
        tp = r["TOP"][:, wl]
        chs = (tp[:, 1:] != tp[:, :-1]).sum(axis=1).mean() / (mult / 2.0)
        nd = np.mean([np.unique(row).size for row in tp])
        hstar, _, _ = expected_H(N, mu, 1, 2)
        say(f"{nm:>7d} {N:>7d} {mu:>7.4f} {Gl:>9d} {s1.shape[0]:>5d} | {100*s1.mean():>9.3f} {r['N1'][:, wl].mean():>10.2f} {100*r['F'][:, wl].mean():>10.3f} {100*hstar:>9.3f} | "
            f"{100*rms:>14.4f} {100*s1.std(axis=1).mean():>11.4f} | {ch:>13.3f} {chs:>15.1f} {nd:>13.1f}")
        if N == LONG[2][1] and nm == 1:
            say("")

    # ------------------------------------------------------------------ 보충 4
    head("[보충 4] 따르는 방식 a 를 잘게 바꿈 (mu = 0.01, 2,000세대, 세계 40개), 처음 상태 둘",
         "끝없이 바뀌는 쪽과 굳는 쪽의 경계가 어디인가. 처음 상태가 달라도 같은 모습에 도착하는가.")
    say("  처음 상태: '열 가지 동점' = 본 격자와 같음. '모두 제각각' = N명이 모두 다른 방식에서 시작.")
    say("  '1등 몫' = 1,001~2,000세대 평균(%). '최소~최대' = 2,000세대째 세계들의 1등 몫 범위(%).")
    say("  '유지' = 1,001세대의 1등이 2,000세대에도 1등인 세계의 비율(%). '해 본 수' = 1,000세대 동안 1등을 해 본 방식의 수(세계 평균).")
    say(f"{'N':>7s} {'a':>5s} | 열 가지 동점: {'1등 몫':>7s} {'최소~최대':>17s} {'유지':>6s} {'해 본 수':>7s} | 모두 제각각: {'1등 몫':>7s} {'최소~최대':>17s} {'유지':>6s} {'해 본 수':>7s}")
    for N in SW_N:
        for a in SW_A:
            cells = []
            for ist in range(2):
                r = res[("sweep", (N, a, ist))]
                s1 = 100 * r["S1"][:, win].mean()
                lastv = 100 * r["S1"][:, G]
                keep = 100.0 * (r["TOP"][:, BURN + 1] == r["TOP"][:, G]).mean()
                nd = np.mean([np.unique(row).size for row in r["TOP"][:, win]])
                cells.append(f"{s1:>9.2f} {lastv.min():>8.2f} ~ {lastv.max():<8.2f} {keep:>6.1f} {nd:>8.1f}")
            say(f"{N:>7d} {a:>5.2f} |              {cells[0]} |              {cells[1]}")
        say("")

    # ------------------------------------------------------------------ 보충 5
    head("[보충 5] 동조가 있을 때 굳은 1등은 끝내 안 바뀌는가: 50,000세대 실행 (mu = 0.01, 세계 40개, 열 가지 동점에서 시작)",
         "보충 4의 '유지 100%'는 1,000세대 동안의 일이다. 50배 길게 보면 바뀌는 일이 있는가, 규모와 동조 세기에 따라 얼마나 드물어지는가.")
    say("  1,001~50,000세대(49,000세대)에서 잰다. '안 바뀐 세계' = 그동안 1등이 한 번도 안 바뀐 세계의 비율(%).")
    say("  '간격 바뀜' = 50세대 간격으로 본 1등이 달라진 횟수(10,000세대당, 세계 평균). '1등 해 본 수' = 50세대 간격으로 봤을 때 1등이었던 방식의 수(세계 평균).")
    say(f"{'N':>7s} {'a':>5s} | {'1등 몫':>8s} {'시간 출렁임':>10s} | {'안 바뀐 세계':>10s} {'간격 바뀜/1만 세대':>15s} {'1등 해 본 수':>11s}")
    for N, a in LOCK:
        r = res[("lock", (N, a))]
        kb = LOCK_BURN // LOCK_ST + 1
        s1 = r["S1"][:, kb:]
        tp = r["TOP"][:, kb:]
        never = 100.0 * (r["changes"] == 0).mean()
        chs = (tp[:, 1:] != tp[:, :-1]).sum(axis=1).mean() * 10000.0 / (LOCK_G - LOCK_BURN)
        nd = np.mean([np.unique(row).size for row in tp])
        say(f"{N:>7d} {a:>5.2f} | {100*s1.mean():>9.3f} {100*s1.std(axis=1).mean():>11.4f} | {never:>12.1f} {chs:>17.2f} {nd:>13.2f}")

    say("")
    say(f"끝. 시뮬레이션 {t_sim:.0f}초, 전체 {time.time()-T0:.0f}초 (프로세스 {PROCS}개). 가장 오래 걸린 조각: "
        + ", ".join(f"{k[0]}{k[1]} {v:.0f}초" for k, v in sorted(spent.items(), key=lambda x: -x[1])[:3]))
    LOG.close()


if __name__ == "__main__":
    main()
