"""axelrod_culture: 상태가 둘이 아니라 여러 갈래이고, 닮은 사람끼리만 서로 닮아 갈 때 (2026-12-23)


앞선 모형('됨/안 됨' 두 상태, 부모 영향 10/22/35%)은 어디서 시작해도 13.18%로 모였다.
여기서는 그 모형을 고치지 않고, 이미 알려진 다른 모형을 그대로 가져와 "상태가 여럿이고 끼리끼리
닮아 간다"는 기제 하나가 결과를 모이지 않게 하는지 본다.
규칙은 모두 AI가 정했다. 확률 10/22/35%는 예시 숫자다(이 실험에는 쓰이지 않는다. 아래 규칙은
Axelrod(1997) "The Dissemination of Culture"의 문화 퍼짐 모형이고, 숫자 F, q, L은 AI가 골랐다).

규칙 (원 모형)
  1. 한 변이 L인 판의 칸마다 집이 하나 있다(집 수 N = L x L).
     집의 문화는 특징 F = 5개이고, 특징마다 값이 q가지 중 하나다. 처음에는 모두 무작위.
  2. 시도 한 번: 집 하나를 고르게 뽑고, 그 집의 이웃(위·아래·왼쪽·오른쪽. 판 끝은 이어지지 않아
     모서리 집은 이웃이 둘, 변의 집은 셋) 하나를 고르게 뽑는다.
     두 집이 같은 값을 가진 특징의 비율(0/5 ~ 5/5)만큼의 확률로 상호작용한다.
     상호작용하면 서로 다른 특징 하나를 고르게 뽑아, 뽑힌 집이 이웃의 값을 따라 한다.
  3. 더 바뀔 것이 없을 때까지 되풀이한다(모든 이웃 쌍이 완전히 같거나 하나도 안 겹치면 얼어붙는다).
  대조(끼리끼리 끔): 2에서 닮은 정도와 상관없이 늘 상호작용한다(다른 특징이 있으면 하나를 따라 한다).
     이때는 모든 이웃 쌍이 완전히 같아질 때까지 멈추지 않는다.

재는 것
  - 지역 수: 끝났을 때 같은 문화(특징 5개가 모두 같음)가 위·아래·왼쪽·오른쪽으로 이어진 덩어리의 수.
  - 가장 큰 지역의 몫: 가장 큰 덩어리의 집 수 / N.
  - 걸린 횟수: 마지막으로 무언가 바뀐 시도의 번호(실패한 시도도 센다. Axelrod의 'event'와 같은 단위).
  - 시간 단위 '세대': 이 모형에는 세대가 없다. 다른 실험과 나란히 보려고 시도 N번(집마다 평균 한 번
    차례가 오는 시간)을 1세대라고 부른다. AI가 정한 환산이다.

빠르게 돌리는 방법(결과의 분포는 원 모형과 같다)
  - 바뀔 수 있는 쌍만 뽑는다: (집, 이웃) 쌍마다 '한 번의 시도에서 이 쌍이 뽑혀 실제로 바뀔 확률'을
    무게로 두고, 무게에 비례해 쌍 하나를 뽑아 바꾼다. 그 사이에 흘려보낸 실패한 시도의 수는
    기하분포에서 뽑아 시계에 더한다. 무게는 정수(12 x 5 x N으로 나누면 확률)라 반올림 오차가 없다.
  - 세계 여러 개를 한 배열에 넣고 걸음마다 세계 하나당 사건 하나씩 한꺼번에 처리한다.
  - 아래 '검산'에서 한 번에 한 쌍씩 그대로 돌린 느린 구현과 비교한다.

격자
  - F = 5. q = 5, 10, 15, 30. L = 5, 10, 15, 20. 끼리끼리 켬/끔 둘 다. 칸마다 세계 40개.
  - L = 30은 q = 30, 끼리끼리 켬만 돌린다(나머지는 10분 안에 끝나지 않아 뺐다. 줄인 것이다).
  - q = 20, 25를 끼리끼리 켬에만 더 넣었다(15와 30 사이에서 결과가 어떻게 넘어가는지 보려고. 늘린 것이다).
  - 같은 (q, L, 세계 번호)는 켬과 끔이 똑같은 처음 판에서 시작한다.
  - 세계마다 씨앗을 따로 주지 않고 한 난수 줄기에서 세계마다 다른 난수를 뽑는다(서로 독립인 것은 같다).

네 가지 자를 이 모형에 맞춘 방법 (AI가 정함)
  자 1 세계 사이의 퍼짐: 같은 (q, L)의 세계 40개 사이에서 끝났을 때 지역 수와 가장 큰 지역 몫의 표준편차.
  자 2 시간에 따른 움직임: (가) 25~400세대 시점에 아직 얼어붙지 않은 세계의 수,
       (나) 200~400세대 구간(뒤쪽 절반)에서 '가장 흔한 문화의 몫'의 시간 표준편차(5세대마다 잰 41점),
       (다) 얼어붙는 데 걸린 세대. 얼어붙은 뒤에는 규칙상 아무것도 바뀌지 않는다.
  자 3 벌어짐: 처음, 25, 50, 100, 200, 400세대, 끝에서
       한 세계 안 집 사이의 차이(아무 두 집이 서로 다른 특징의 비율)와
       세계 사이의 차이(가장 큰 지역 몫의 세계 간 표준편차, 지역 수의 평균과 퍼짐).
  자 4 결과의 가짓수: 끝났을 때 지역 수의 분포, 가장 큰 지역 몫의 분포, 서로 다른 끝 모습의 수.

실행: /usr/bin/python3 axelrod_culture.py  → results/axelrod_culture.txt
걸린 시간: 2026-12-23에 265초(같은 기계에서 다른 실험들이 함께 돌던 때 잰 값). 500초를 넘기면 돌던 세계를
멈추고 '얼어붙지 못한 세계'로 적게 해 두었다(이번에는 0개).
"""
import os
import random
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
LOG = None


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


def note(*a):
    print(" ".join(str(x) for x in a), flush=True)


# ------------------------------------------------------------------ 설정
F = 5
QS = (5, 10, 15, 30)
QS_MORE = (20, 25)          # 끼리끼리 켬에만 더 넣는 q
LS = (5, 10, 15, 20)
EXTRA = (30, 30)            # (L, q): 끼리끼리 켬만
RUNS = 40
SEED = 20261223
CPS = (0, 25, 50, 100, 200, 400)    # 세대(시도 N번 = 1세대)
SAMPLE_EVERY = 5                    # 5세대마다 판을 찍어 둔다
NSAMP = 400 // SAMPLE_EVERY + 1     # 0, 5, ..., 400세대
CP_IDX = [c // SAMPLE_EVERY for c in CPS]
TIME_LIMIT = 500.0                  # 초. 넘으면 돌던 세계를 멈추고 '얼어붙지 않음'으로 적는다

DOFF_DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))     # 위, 아래, 왼쪽, 오른쪽
OPP = np.array([1, 0, 3, 2])
PW = np.array([1, 32, 1024, 32768, 1048576], dtype=np.int32)   # 문화를 정수 하나로(32진법)
# 무게 = G[끼리끼리 끔?][겹치는 특징 수] x (12 / 이웃 수).  12 x F x N으로 나누면 확률.
GT = np.array([[0, 1, 2, 3, 4, 0],          # 켬: 겹치는 비율만큼. 0개나 5개면 바뀔 것이 없다
               [F, F, F, F, F, 0]],         # 끔: 다른 특징이 있으면 늘
              dtype=np.int64)
BIG = np.int64(2 ** 62)


def make_mu(L):
    """MU[x, y, d] = 12 / (집 (x,y)의 이웃 수), d 방향에 이웃이 없으면 0. 판 둘레에 벽을 한 겹 두른 좌표."""
    P = L + 2
    deg = np.full((L, L), 4, dtype=np.int64)
    deg[0, :] -= 1
    deg[-1, :] -= 1
    deg[:, 0] -= 1
    deg[:, -1] -= 1
    mu = np.zeros((P, P, 4), dtype=np.int64)
    for d in range(4):
        ex = np.ones((L, L), dtype=bool)
        if d == 0:
            ex[0, :] = False
        elif d == 1:
            ex[-1, :] = False
        elif d == 2:
            ex[:, 0] = False
        else:
            ex[:, -1] = False
        mu[1:-1, 1:-1, d] = np.where(ex, 12 // deg, 0)
    return mu


def weights_from_scratch(S, mode, mu):
    """판 S(벽 포함)에서 (집, 방향)마다의 무게를 처음부터 센다."""
    W, P = S.shape[0], S.shape[1]
    Wd = np.zeros((W, P, P, 4), dtype=np.int64)
    core = S[:, 1:-1, 1:-1]
    for d, (dx, dy) in enumerate(DOFF_DIRS):
        nb = S[:, 1 + dx:P - 1 + dx, 1 + dy:P - 1 + dy]
        ov = (core == nb).sum(axis=3)
        Wd[:, 1:-1, 1:-1, d] = GT[mode[:, None, None], ov] * mu[1:-1, 1:-1, d]
    return Wd


def codes_of(Sa):
    """벽 포함 판 하나 (P, P, F) → 집마다 문화 번호 (N,)"""
    return (Sa[1:-1, 1:-1].astype(np.int32) * PW).sum(axis=2).ravel()


def run_batch(L, init, mode, rng, deadline):
    """세계 W개를 한꺼번에 얼어붙을 때까지 돌린다. init (W, L, L, F), mode (W,) 0=끼리끼리 켬, 1=끔."""
    W = init.shape[0]
    N = L * L
    P = L + 2
    PP = P * P
    DOFF = np.array([-P, P, -1, 1])
    mu = make_mu(L)
    MU2 = mu.reshape(PP, 4)
    MU1 = mu.reshape(-1)
    GT1 = GT.reshape(-1)
    S = np.full((W, P, P, F), -1, dtype=np.int16)      # 벽의 값은 -1: 어느 집과도 겹치지 않는다
    S[:, 1:-1, 1:-1] = init
    mode = mode.copy()
    Wd = weights_from_scratch(S, mode, mu)
    Ws = Wd.sum(axis=3)
    R = Ws.sum(axis=2)
    tot = R.sum(axis=1)
    clock = np.zeros(W, dtype=np.int64)
    events = np.zeros(W, dtype=np.int64)
    wid = np.arange(W)
    next_k = np.zeros(W, dtype=np.int64)
    next_T = np.zeros(W, dtype=np.int64)
    step_T = SAMPLE_EVERY * N
    inv_denom = 1.0 / (12.0 * F * N)

    snaps = np.full((W, NSAMP, N), -1, dtype=np.int32)
    fin_code = np.zeros((W, N), dtype=np.int32)
    fin_clock = np.zeros(W, dtype=np.int64)
    fin_events = np.zeros(W, dtype=np.int64)
    frozen = np.zeros(W, dtype=bool)
    left_active = np.zeros(W, dtype=np.int64)   # 얼어붙었다고 본 판에 실제로 남은 바뀔 수 있는 쌍(검산)
    steps = 0
    timed_out = False
    checks = 0

    while True:
        z = tot == 0
        if z.any():
            idx = np.nonzero(z)[0]
            chk = weights_from_scratch(S[idx], mode[idx], mu).reshape(len(idx), -1).sum(axis=1)
            for n_, a in enumerate(idx):
                w = wid[a]
                code = codes_of(S[a])
                fin_code[w] = code
                fin_clock[w] = clock[a]
                fin_events[w] = events[a]
                frozen[w] = True
                left_active[w] = chk[n_]
                snaps[w, next_k[a]:] = code
            keep = ~z
            S = S[keep]
            Wd = Wd[keep]
            Ws = Ws[keep]
            R = R[keep]
            tot = tot[keep]
            clock = clock[keep]
            events = events[keep]
            wid = wid[keep]
            mode = mode[keep]
            next_k = next_k[keep]
            next_T = next_T[keep]
        A = len(wid)
        if A == 0 or timed_out:
            break
        S = np.ascontiguousarray(S)
        Wd = np.ascontiguousarray(Wd)
        Ws = np.ascontiguousarray(Ws)
        R = np.ascontiguousarray(R)
        S2 = S.reshape(A * PP, F)
        Wd2 = Wd.reshape(A * PP, 4)
        Wd1 = Wd.reshape(-1)
        Ws2 = Ws.reshape(A * P, P)
        Ws1 = Ws.reshape(-1)
        R1 = R.reshape(-1)
        ar = np.arange(A)
        base = ar * PP
        rbase = ar * P
        mode6 = (mode * (F + 1))[:, None]
        while True:
            # 실패한 시도를 건너뛴다: 다음 성공까지의 시도 수는 기하분포
            clock += rng.geometric(tot * inv_denom)
            due = next_T < clock
            if due.any():
                for a in np.nonzero(due)[0]:
                    k1 = min(NSAMP, (int(clock[a]) - 1) // step_T + 1)
                    snaps[wid[a], next_k[a]:k1] = codes_of(S[a])
                    next_k[a] = k1
                    next_T[a] = k1 * step_T if k1 < NSAMP else BIG
            # 무게에 비례해 (집, 방향) 하나를 뽑는다: 줄 → 집 → 방향
            u = rng.integers(0, tot)
            cR = np.cumsum(R, axis=1)
            x = (cR <= u[:, None]).sum(axis=1)
            rx = rbase + x
            u -= cR.reshape(-1)[rx] - R1[rx]
            c = np.cumsum(Ws2[rx], axis=1)
            y = (c <= u[:, None]).sum(axis=1)
            loc = x * P + y
            sidx = base + loc
            u -= c.reshape(-1)[rbase + y] - Ws1[sidx]
            c4 = np.cumsum(Wd2[sidx], axis=1)
            d = (c4 <= u[:, None]).sum(axis=1)
            # 뽑힌 집이 이웃과 다른 특징 하나를 따라 한다
            si = S2[sidx]
            sj = S2[sidx + DOFF[d]]
            f = np.argmax((rng.random((A, F)) + 1.0) * (si != sj), axis=1)
            nv = sj[ar, f]
            S2[sidx, f] = nv
            si[ar, f] = nv
            # 바뀐 집 둘레 네 쌍의 무게를 고친다
            nidx = sidx[:, None] + DOFF
            ov = (S2[nidx] == si[:, None, :]).sum(axis=2)
            g = GT1[mode6 + ov]
            new_i = g * MU2[loc]
            new_n = g * MU1[(loc[:, None] + DOFF) * 4 + OPP]
            n4 = nidx * 4 + OPP
            dN = new_n - Wd1[n4]
            Wd1[n4] = new_n
            Wd2[sidx] = new_i
            di = new_i.sum(axis=1) - c4[:, 3]
            Ws1[sidx] += di
            Ws1[nidx] += dN
            R1[rx] += di + dN[:, 2] + dN[:, 3]
            R1[rx - 1] += dN[:, 0]
            R1[rx + 1] += dN[:, 1]
            tot = R.sum(axis=1)
            events += 1
            steps += 1
            if tot.min() == 0:
                break
            if (steps & 4095) == 0:
                if time.time() > deadline:
                    timed_out = True
                    break
                if (steps & 16383) == 0:
                    # 검산: 고쳐 온 무게가 처음부터 다시 센 무게와 같은가
                    ref = weights_from_scratch(S, mode, mu)
                    if not (np.array_equal(ref, Wd) and np.array_equal(ref.sum(axis=3), Ws)
                            and np.array_equal(Ws.sum(axis=2), R)):
                        raise RuntimeError("무게 장부가 어긋났다")
                    checks += 1

    for a in range(len(wid)):       # 시간 안에 얼어붙지 못한 세계
        w = wid[a]
        code = codes_of(S[a])
        fin_code[w] = code
        fin_clock[w] = clock[a]
        fin_events[w] = events[a]
        snaps[w, next_k[a]:] = code
    return dict(code=fin_code, clock=fin_clock, events=fin_events, frozen=frozen, snaps=snaps,
                steps=steps, left_active=left_active, checks=checks)


# ------------------------------------------------------------------ 재는 도구
def label_regions(codes):
    """codes (n, L, L) → 판마다 (지역 수, 가장 큰 지역의 집 수). 같은 문화가 네 방향으로 이어진 덩어리."""
    n, L, _ = codes.shape
    N = L * L
    own = np.arange(N, dtype=np.int32).reshape(L, L)
    lab = np.broadcast_to(own, codes.shape).copy()
    sh = codes[:, :, 1:] == codes[:, :, :-1]
    sv = codes[:, 1:, :] == codes[:, :-1, :]
    while True:
        before = lab.copy()
        m = np.minimum(lab[:, :, 1:], lab[:, :, :-1])
        np.minimum(lab[:, :, 1:], m, out=lab[:, :, 1:], where=sh)
        np.minimum(lab[:, :, :-1], m, out=lab[:, :, :-1], where=sh)
        m = np.minimum(lab[:, 1:, :], lab[:, :-1, :])
        np.minimum(lab[:, 1:, :], m, out=lab[:, 1:, :], where=sv)
        np.minimum(lab[:, :-1, :], m, out=lab[:, :-1, :], where=sv)
        if np.array_equal(lab, before):
            break
    nreg = (lab == own).sum(axis=(1, 2))
    flat = lab.reshape(n, N).astype(np.int64) + (np.arange(n, dtype=np.int64) * N)[:, None]
    cnt = np.bincount(flat.ravel(), minlength=n * N).reshape(n, N)
    return nreg, cnt.max(axis=1)


def label_regions_slow(code2d):
    """검산용: 판 하나를 하나씩 따라가며 센다."""
    L = len(code2d)
    seen = [[False] * L for _ in range(L)]
    nreg = 0
    best = 0
    for x in range(L):
        for y in range(L):
            if seen[x][y]:
                continue
            nreg += 1
            seen[x][y] = True
            stack = [(x, y)]
            size = 0
            while stack:
                a, b = stack.pop()
                size += 1
                for dx, dy in DOFF_DIRS:
                    p, r = a + dx, b + dy
                    if 0 <= p < L and 0 <= r < L and not seen[p][r] and code2d[p][r] == code2d[a][b]:
                        seen[p][r] = True
                        stack.append((p, r))
            best = max(best, size)
    return nreg, best


def top_share(codes):
    """codes (n, N) → (가장 흔한 문화의 집 수, 서로 다른 문화의 수). 이어져 있는지는 따지지 않는다."""
    s = np.sort(codes, axis=1)
    n, N = s.shape
    new = np.ones((n, N), dtype=bool)
    new[:, 1:] = s[:, 1:] != s[:, :-1]
    idx = np.arange(N)
    start = np.maximum.accumulate(np.where(new, idx, 0), axis=1)
    return (idx - start + 1).max(axis=1), new.sum(axis=1)


def pair_diff(codes):
    """codes (n, N) → 아무 두 집을 뽑았을 때 서로 다른 특징의 비율(0~1)."""
    n, N = codes.shape
    off = (np.arange(n, dtype=np.int64) * 32)[:, None]
    same = np.zeros(n)
    for f in range(F):
        v = (codes >> (5 * f)) & 31
        cnt = np.bincount((v + off).ravel(), minlength=n * 32).reshape(n, 32)
        same += (cnt * (cnt - 1)).sum(axis=1) / (N * (N - 1))
    return 1.0 - same / F


def naive_world(L, q, homophily, rnd):
    """원 모형을 한 번에 한 쌍씩 그대로 돌린다(느림. 검산용). → (집마다 문화 번호, 걸린 횟수)"""
    N = L * L
    cult = [[rnd.randrange(q) for _ in range(F)] for _ in range(N)]
    nbrs = []
    for x in range(L):
        for y in range(L):
            nb = []
            if x > 0:
                nb.append((x - 1) * L + y)
            if x < L - 1:
                nb.append((x + 1) * L + y)
            if y > 0:
                nb.append(x * L + y - 1)
            if y < L - 1:
                nb.append(x * L + y + 1)
            nbrs.append(nb)
    bonds = [(i, j) for i in range(N) for j in nbrs[i] if i < j]
    rr = rnd.random
    t = 0
    last = 0
    while True:
        for _ in range(20 * N):
            t += 1
            i = int(rr() * N)
            nb = nbrs[i]
            a = cult[i]
            b = cult[nb[int(rr() * len(nb))]]
            dif = [k for k in range(F) if a[k] != b[k]]
            nd = len(dif)
            if nd == 0:
                continue
            if homophily and (nd == F or rr() >= (F - nd) / F):
                continue
            k = dif[int(rr() * nd)]
            a[k] = b[k]
            last = t
        active = False
        for i, j in bonds:
            same = sum(1 for k in range(F) if cult[i][k] == cult[j][k])
            if (0 < same < F) if homophily else (same < F):
                active = True
                break
        if not active:
            break
    code = [sum(c[k] * int(PW[k]) for k in range(F)) for c in cult]
    return code, last


def fmt_ms(v):
    return f"{np.mean(v):.2f}±{np.std(v) / np.sqrt(len(v)):.2f}"


def main():
    global LOG
    os.makedirs(OUT, exist_ok=True)
    LOG = open(os.path.join(OUT, "axelrod_culture.txt"), "w")
    T0 = time.time()
    MODE_NAME = {0: "켬", 1: "끔"}

    say("axelrod_culture: 상태가 여럿(여러 갈래의 문화)이고 닮은 사람끼리만 닮아 갈 때 — Axelrod(1997) 문화 퍼짐 모형")
    say("기준일 2026-12-23. 규칙은 모두 AI가 정했다. 확률 10/22/35%는 예시 숫자다(이 실험에는 쓰이지 않는다).")
    say(f"특징 F = {F}. 값의 가짓수 q = {QS} (+ 끼리끼리 켬에만 q = {QS_MORE}). 한 변 L = {LS} (+ L = {EXTRA[0]}은 q = {EXTRA[1]}, 끼리끼리 켬만). 칸마다 세계 {RUNS}개.")
    say("끼리끼리 '켬' = 원 모형(닮은 만큼의 확률로만 상호작용). '끔' = 대조(닮은 정도와 상관없이 늘 상호작용).")
    say("1세대 = 시도 N번(N = 집 수 = L x L). 퍼짐 = 세계들 사이의 표준편차.")
    say("")

    # ------------------------------------------------------------------ 0. 검산
    say("=" * 110)
    say("표 0. 검산: 빠른 방식(바뀔 수 있는 쌍만 뽑기)이 한 번에 한 쌍씩 그대로 돌린 느린 구현과 같은 분포를 내는가")
    say("   뜻: 두 줄의 평균이 오차(±) 안에서 같으면 빠른 방식은 원 모형을 바꾸지 않은 것이다. '어긋남' = 차이 / 두 오차의 합성.")
    say("=" * 110)
    say(f"{'끼리끼리':<6s} {'q':>3s} {'L':>3s} {'방식':<6s} {'세계':>5s} | {'지역 수 평균':>12s} {'가장 큰 몫(%) 평균':>16s} {'걸린 시도 평균':>18s}")
    CHECKS = ((0, 10, 5, 1000), (1, 10, 5, 1000), (0, 15, 10, 300))
    worst = 0.0
    label_bad = 0
    label_n = 0
    for m, q, L, nw in CHECKS:
        N = L * L
        rnd = random.Random(SEED + 17 * L + q + 1000 * m)
        nr_s, big_s, tm_s = [], [], []
        for _ in range(nw):
            code, last = naive_world(L, q, m == 0, rnd)
            c2 = [code[x * L:(x + 1) * L] for x in range(L)]
            a, b = label_regions_slow(c2)
            nr_s.append(a)
            big_s.append(100.0 * b / N)
            tm_s.append(last)
        nw_f = 1000
        rg = np.random.default_rng([SEED, 7, L, q, m])
        init = rg.integers(0, q, size=(nw_f, L, L, F))
        r = run_batch(L, init, np.full(nw_f, m), rg, T0 + TIME_LIMIT)
        nr_f, big_f = label_regions(r["code"].reshape(nw_f, L, L))
        for w in range(nw_f):               # 덩어리 세는 도구도 느린 것과 견준다
            a, b = label_regions_slow(r["code"][w].reshape(L, L).tolist())
            label_n += 1
            if a != nr_f[w] or b != big_f[w]:
                label_bad += 1
        big_f = 100.0 * big_f / N
        tm_f = r["clock"]
        say(f"{MODE_NAME[m]:<6s} {q:>3d} {L:>3d} {'느린':<6s} {nw:>5d} | {fmt_ms(nr_s):>14s} {fmt_ms(big_s):>18s} {np.mean(tm_s):>12.0f}±{np.std(tm_s) / np.sqrt(nw):<8.0f}")
        say(f"{MODE_NAME[m]:<6s} {q:>3d} {L:>3d} {'빠른':<6s} {nw_f:>5d} | {fmt_ms(nr_f):>14s} {fmt_ms(big_f):>18s} {np.mean(tm_f):>12.0f}±{np.std(tm_f) / np.sqrt(nw_f):<8.0f}")
        zs = []
        for s_, f_ in ((nr_s, nr_f), (big_s, big_f), (tm_s, tm_f)):
            se = np.sqrt(np.var(s_) / len(s_) + np.var(f_) / len(f_))
            zs.append(abs(np.mean(s_) - np.mean(f_)) / se if se > 0 else 0.0)
        worst = max(worst, max(zs))
        say(f"{'':<6s} {'':>3s} {'':>3s} {'어긋남':<6s} {'':>5s} | {zs[0]:>14.2f} {zs[1]:>18.2f} {zs[2]:>14.2f}")
        note(f"   ({time.time() - T0:.0f}초)")
    say(f"   가장 큰 어긋남 {worst:.2f} (3을 넘으면 의심한다). 덩어리 세는 도구: 판 {label_n}개 중 느린 것과 다른 판 {label_bad}개.")
    say("   알려진 값: Axelrod(1997)은 10x10, 특징 5, 값 15에서 안정된 지역이 평균 20개라고 보고했다(10번 돌림).")
    say("   되풀이 연구(arXiv:physics/0701333)는 100번 돌려 평균 19.55개. [2026-12-23 웹 검색 요약으로 확인. 원 논문 본문은 열어 보지 못했다]")
    say("")

    # ------------------------------------------------------------------ 본 실험
    RES = {}        # (mode, q, L) → dict
    ROWS = []       # 표에 찍는 차례
    ENGINE_NOTES = []

    def analyse(L, r, tags):
        """한 묶음의 결과를 (mode, q)별로 나눠 RES에 넣는다."""
        N = L * L
        W = r["code"].shape[0]
        nreg, big = label_regions(r["code"].reshape(W, L, L))
        cp = r["snaps"][:, CP_IDX, :]                                   # (W, 6, N)
        cp_nreg, cp_big = label_regions(cp.reshape(W * len(CPS), L, L))
        cp_nreg = cp_nreg.reshape(W, len(CPS))
        cp_big = cp_big.reshape(W, len(CPS)) / N
        cp_diff = pair_diff(cp.reshape(W * len(CPS), N)).reshape(W, len(CPS))
        fin_diff = pair_diff(r["code"])
        top, _ = top_share(r["snaps"].reshape(W * NSAMP, N))
        top = top.reshape(W, NSAMP) / N
        half = NSAMP // 2
        tstd = top[:, half:].std(axis=1)
        sweeps = r["clock"] / N
        tags = np.asarray(tags)
        for m, q in sorted(set(map(tuple, tags.tolist()))):
            sel = (tags[:, 0] == m) & (tags[:, 1] == q)
            maps = set(r["code"][w].tobytes() for w in np.nonzero(sel)[0])
            RES[(m, q, L)] = dict(
                n=int(sel.sum()), frozen=int(r["frozen"][sel].sum()), left=int(r["left_active"][sel].sum()),
                nreg=nreg[sel], big=big[sel] / N, clock=r["clock"][sel], sweeps=sweeps[sel],
                cp_nreg=cp_nreg[sel], cp_big=cp_big[sel], cp_diff=cp_diff[sel], fin_diff=fin_diff[sel],
                tstd=tstd[sel], nmaps=len(maps))
            ROWS.append((m, q, L))

    for L in LS:
        t1 = time.time()
        inits, modes, tags = [], [], []
        for m in (0, 1):
            for q in (sorted(QS + QS_MORE) if m == 0 else QS):
                rg0 = np.random.default_rng([SEED, 1, L, q])           # 켬과 끔이 같은 처음 판
                inits.append(rg0.integers(0, q, size=(RUNS, L, L, F)))
                modes.append(np.full(RUNS, m))
                tags += [(m, q)] * RUNS
        r = run_batch(L, np.concatenate(inits), np.concatenate(modes), np.random.default_rng([SEED, 2, L]),
                      T0 + TIME_LIMIT)
        analyse(L, r, tags)
        ENGINE_NOTES.append(f"L={L}: 세계 {len(tags)}개, 걸음 {r['steps']}, 장부 검산 {r['checks']}번 통과, {time.time() - t1:.0f}초")
        note(f"   L={L} 끝 ({time.time() - T0:.0f}초)")

    if time.time() - T0 < TIME_LIMIT - 120:
        L, q = EXTRA
        t1 = time.time()
        rg0 = np.random.default_rng([SEED, 1, L, q])
        init = rg0.integers(0, q, size=(RUNS, L, L, F))
        r = run_batch(L, init, np.zeros(RUNS, dtype=np.int64), np.random.default_rng([SEED, 2, L]), T0 + TIME_LIMIT)
        analyse(L, r, [(0, q)] * RUNS)
        ENGINE_NOTES.append(f"L={L}(q={q}, 켬만): 세계 {RUNS}개, 걸음 {r['steps']}, 장부 검산 {r['checks']}번 통과, {time.time() - t1:.0f}초")
        note(f"   L={L} 끝 ({time.time() - T0:.0f}초)")
    else:
        ENGINE_NOTES.append(f"L={EXTRA[0]}: 시간이 모자라 돌리지 않았다")

    ROWS.sort(key=lambda k: (k[0], k[1], k[2]))

    def head(mqL):
        m, q, L = mqL
        return f"{MODE_NAME[m]:<4s} {q:>3d} {L:>3d} {L * L:>5d}"

    HEAD = f"{'끼리':<4s} {'q':>3s} {'L':>3s} {'집 수':>5s}"

    def sep(prev, cur):
        if prev is not None and (prev[0], prev[1]) != (cur[0], cur[1]):
            say("")

    # ------------------------------------------------------------------ 표 1
    say("=" * 110)
    say("표 1. 끝났을 때의 모습 (세계 40개의 분포)")
    say("   뜻: 같은 규칙·같은 크기에서 씨앗만 바꾼 세계들이 얼어붙었을 때 문화 지역이 몇 개 남고, 가장 큰 지역이 판의 몇 %이며, 얼마나 걸렸는가.")
    say("=" * 110)
    say(f"{HEAD} | {'얼어붙음':>7s} | {'지역 수: 최소':>10s} {'가운데':>6s} {'평균':>7s} {'최대':>5s} | {'가장 큰 몫%: 최소':>13s} {'가운데':>6s} {'최대':>6s} | {'걸린 시도(가운데)':>14s} {'세대: 가운데':>10s} {'최대':>8s}")
    prev = None
    for k in ROWS:
        sep(prev, k)
        prev = k
        v = RES[k]
        say(f"{head(k)} | {v['frozen']:>4d}/{v['n']:<3d} | {v['nreg'].min():>12d} {np.median(v['nreg']):>7.1f} {v['nreg'].mean():>8.2f} {v['nreg'].max():>6d} | "
            f"{v['big'].min() * 100:>16.1f} {np.median(v['big']) * 100:>7.1f} {v['big'].max() * 100:>7.1f} | "
            f"{np.median(v['clock']):>16.0f} {np.median(v['sweeps']):>12.0f} {v['sweeps'].max():>9.0f}")
    tot_left = sum(RES[k]["left"] for k in ROWS)
    tot_unf = sum(RES[k]["n"] - RES[k]["frozen"] for k in ROWS)
    say(f"   검산: 얼어붙었다고 본 판을 처음부터 다시 세었을 때 남은 '바뀔 수 있는 쌍'의 무게 합 = {tot_left} (0이어야 한다). 시간 안에 얼어붙지 못한 세계 = {tot_unf}개.")
    say("")

    # ------------------------------------------------------------------ 표 2 (자 1)
    say("=" * 110)
    say("표 2 (자 1). 세계 사이의 퍼짐: 끝났을 때 지역 수와 가장 큰 지역 몫의 표준편차(세계 40개 사이)")
    say("   뜻: 퍼짐이 규모와 함께 1/sqrt(집 수) = 1/L로 줄면 'x L' 칸이 L에 따라 일정하다(우연이 평균에 묻힘). 'x L'이 L과 함께 커지면 퍼짐이 남는 것이다.")
    say("=" * 110)
    say(f"{HEAD} | {'지역 수 평균':>10s} {'퍼짐':>7s} {'퍼짐/평균':>8s} {'(퍼짐/평균)xL':>12s} | {'가장 큰 몫% 평균':>13s} {'퍼짐(%p)':>8s} {'퍼짐xL':>8s} | {'집 100개당 지역 수':>14s}")
    prev = None
    for k in ROWS:
        sep(prev, k)
        prev = k
        v = RES[k]
        L = k[2]
        mean_n, sd_n = v["nreg"].mean(), v["nreg"].std()
        mean_b, sd_b = v["big"].mean() * 100, v["big"].std() * 100
        say(f"{head(k)} | {mean_n:>12.2f} {sd_n:>8.2f} {sd_n / mean_n:>10.3f} {sd_n / mean_n * L:>14.2f} | "
            f"{mean_b:>16.1f} {sd_b:>10.2f} {sd_b * L:>9.1f} | {mean_n / (L * L) * 100:>16.2f}")
    say("")

    # ------------------------------------------------------------------ 표 3 (자 4)
    say("=" * 110)
    say("표 3 (자 4). 결과의 가짓수: 끝났을 때 지역 수의 분포와 가장 큰 지역 몫의 분포 (칸의 숫자 = 세계 수)")
    say("   뜻: 한 칸에만 몰리면 도착하는 모습이 한 가지, 떨어진 두 칸에 나뉘면 두 가지, 넓게 퍼지면 여러 가지다.")
    say("   '다른 끝 모습' = 세계 40개의 끝난 판(집마다의 문화까지) 가운데 서로 다른 것의 수. 지역이 하나뿐이어도 어느 문화가 남았는지가 다르면 다른 모습이다.")
    say("=" * 110)
    NB = ((1, 1), (2, 2), (3, 5), (6, 10), (11, 20), (21, 50), (51, 10 ** 9))
    NB_NAME = ("1", "2", "3~5", "6~10", "11~20", "21~50", "51~")
    say(f"{HEAD} | 지역 수: " + " ".join(f"{s:>5s}" for s in NB_NAME) + " | 가장 큰 몫: " + " ".join(f"{s:>7s}" for s in ("90%~", "50~90%", "10~50%", "~10%")) + " | 다른 끝 모습")
    prev = None
    for k in ROWS:
        sep(prev, k)
        prev = k
        v = RES[k]
        hist = [int(((v["nreg"] >= lo) & (v["nreg"] <= hi)).sum()) for lo, hi in NB]
        b = v["big"]
        bh = [int((b >= 0.9).sum()), int(((b >= 0.5) & (b < 0.9)).sum()), int(((b >= 0.1) & (b < 0.5)).sum()), int((b < 0.1).sum())]
        say(f"{head(k)} |          " + " ".join(f"{h:>5d}" for h in hist) + " |            " + " ".join(f"{h:>7d}" for h in bh) + f" | {v['nmaps']:>6d}/{v['n']}")
    say("")

    # ------------------------------------------------------------------ 표 4 (자 2)
    say("=" * 110)
    say("표 4 (자 2). 시간에 따른 움직임: 아직 얼어붙지 않은 세계 수, 200~400세대 구간의 출렁임, 얼어붙는 데 걸린 세대")
    say("   뜻: '아직 움직이는 세계'가 0이 되면 그 뒤로는 규칙상 아무것도 바뀌지 않는다(출렁임 0). 판이 클수록 그때가 늦어지는지를 본다.")
    say("   출렁임 = 한 세계 안에서 200~400세대 동안 '가장 흔한 문화의 몫'(5세대마다 41점)의 표준편차(%p). 세계 40개의 평균과 최대.")
    say("=" * 110)
    say(f"{HEAD} | 아직 움직이는 세계: " + " ".join(f"{c:>4d}세대" for c in CPS[1:]) + f" | {'출렁임 평균':>9s} {'최대':>6s} | {'걸린 세대: 가운데':>13s} {'최대':>8s} {'가운데/집 수':>10s}")
    prev = None
    for k in ROWS:
        sep(prev, k)
        prev = k
        v = RES[k]
        L = k[2]
        moving = [int((v["sweeps"] > c).sum()) for c in CPS[1:]]
        say(f"{head(k)} |                    " + " ".join(f"{mv:>7d}" for mv in moving) +
            f" | {v['tstd'].mean() * 100:>11.2f} {v['tstd'].max() * 100:>7.2f} | {np.median(v['sweeps']):>16.0f} {v['sweeps'].max():>9.0f} {np.median(v['sweeps']) / (L * L):>11.2f}")
    say("")

    # ------------------------------------------------------------------ 표 5 (자 3)
    CPN = ["처음"] + [f"{c}세대" for c in CPS[1:]] + ["끝"]
    say("=" * 110)
    say("표 5-가 (자 3). 한 세계 안 집 사이의 차이: 아무 두 집을 뽑았을 때 서로 다른 특징의 비율(%), 세계 40개의 평균")
    say("   뜻: 100에 가까우면 집들이 제각각, 0이면 모두 같은 문화다. 시간이 갈수록 커지는지 줄어드는지, 어느 값에서 멈추는지('끝')를 본다.")
    say("=" * 110)
    say(f"{HEAD} | " + " ".join(f"{s:>8s}" for s in CPN))
    prev = None
    for k in ROWS:
        sep(prev, k)
        prev = k
        v = RES[k]
        vals = list(v["cp_diff"].mean(axis=0) * 100) + [v["fin_diff"].mean() * 100]
        say(f"{head(k)} | " + " ".join(f"{x:>9.1f}" for x in vals))
    say("")

    say("=" * 110)
    say("표 5-나 (자 3). 세계 사이의 차이: 가장 큰 지역 몫(%)의 세계 간 표준편차(%p)")
    say("   뜻: 처음에는 모든 세계가 비슷하다(거의 0). 시간이 가며 세계들이 서로 달라지는지, 그 차이가 어느 값에서 멈추는지('끝')를 본다.")
    say("=" * 110)
    say(f"{HEAD} | " + " ".join(f"{s:>8s}" for s in CPN))
    prev = None
    for k in ROWS:
        sep(prev, k)
        prev = k
        v = RES[k]
        vals = list(v["cp_big"].std(axis=0) * 100) + [v["big"].std() * 100]
        say(f"{head(k)} | " + " ".join(f"{x:>9.2f}" for x in vals))
    say("")

    say("=" * 110)
    say("표 5-다 (자 3). 지역 수: 세계 40개의 평균(괄호 안은 세계 간 표준편차)")
    say("   뜻: 처음에는 거의 집마다 다른 지역이다(지역 수 ≈ 집 수). 지역이 합쳐지는 속도와, 멈췄을 때 몇 개가 남는지를 본다.")
    say("=" * 110)
    say(f"{HEAD} | " + " ".join(f"{s:>13s}" for s in CPN))
    prev = None
    for k in ROWS:
        sep(prev, k)
        prev = k
        v = RES[k]
        cells = [f"{a:.1f}({b:.1f})" for a, b in zip(v["cp_nreg"].mean(axis=0), v["cp_nreg"].std(axis=0))]
        cells.append(f"{v['nreg'].mean():.1f}({v['nreg'].std():.1f})")
        say(f"{head(k)} | " + " ".join(f"{c:>14s}" for c in cells))
    say("")

    say("=" * 110)
    say("돌린 기록")
    say("=" * 110)
    for s in ENGINE_NOTES:
        say("   " + s)
    say(f"끝. 걸린 시간 {time.time() - T0:.0f}초")
    LOG.close()


if __name__ == "__main__":
    main()
