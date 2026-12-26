"""shared_shocks: 모두에게 한꺼번에 걸리는 충격 (2026-12-23)

규칙은 모두 AI가 정했다. 확률 10/22/35%는 예시 숫자다(조사 결과가 아니다).
충격의 크기(sigma), 충격이 이어지는 정도(rho), 서로 닮기의 세기(beta)도 사실에서 잰 값이 아니라
훑어보려고 고른 값이다.

묻는 것
  부모 영향만 있는 모델은 어디서 시작해도 '안 됨' 비율이 13.18%로 모인다.
  여기에 '한 세대 아이들 모두에게 같이 걸리는 충격'(전쟁, 불황, 유행 같은 것)을 넣으면
  결과가 모이지 않게 되는가. 충격이 없으면 출렁임이 1/sqrt(N)으로 줄고, 충격이 있으면
  큰 나라에서도 남는가. 충격이 큰 나라를 문턱 너머로 넘기는가.

규칙
  1. 나라에 집이 N곳 있다. 집마다 부부 한 쌍. 사람은 '됨' 아니면 '안 됨'.
  2. 부부마다 자녀 둘. 자녀가 '안 됨'일 확률 p는 부모 중 '안 됨'의 수 k(0, 1, 2)에 따라
         logit(p) = a_k + s_t,    a_k = logit(10%), logit(22%), logit(35%)
     s_t는 t세대의 충격이고 그 세대의 모든 아이에게 같다. s_t = 0이면 10/22/35% 그대로다.
  3. 충격: s_t = rho * s_(t-1) + sigma * sqrt(1 - rho^2) * (표준정규 난수).
     sigma는 충격의 크기(오래 재면 s의 표준편차가 sigma), rho는 충격이 다음 세대로 이어지는 정도.
     sigma = 0이 대조(충격 없음)다.
  4. 첫째는 집에 남고, 둘째는 나라 전체에서 무작위로 섞여 다른 집 첫째와 짝을 맺는다. 이들이 다음 세대의 부부다.
  5. 1부(충격만): sigma 0(대조), 0.2, 0.5, 1.0 / rho 0, 0.8 / N 100 ~ 102,400(4배씩 여섯 단계).
  6. 2부(충격 + 서로 닮기): 한 세대 안에서 20번 주고받는다. 한 번에 아이들의 절반이
         logit(p) = a_k + s_t + beta * (f - 0.1318)
     로 상태를 다시 정한다(f = 그때 나라 전체 아이들의 '안 됨' 비율). 주고받기 전의 첫 상태는
     logit(p) = a_k + s_t 로 뽑는다. beta 0(대조), 3.0, 4.5. 스무 번이 끝나면 상태가 굳는다.

명세가 정해 주지 않아 가장 단순한 쪽으로 정한 것
  - 시작: 모든 세계에서 부모 한 사람 한 사람이 13.18% 확률로 '안 됨'. 충격은 s_0 = 0에서 시작.
  - 세계 40개는 한 난수 발생기에서 뽑은 서로 독립인 줄기 40개다(씨앗만 다른 세계 40개와 같은 뜻).
    조건(sigma, rho, N, beta)이 다른 칸끼리도 충격과 우연을 따로 뽑는다.
  - 모든 세계를 400세대 돌린다. 명세는 300세대(앞 50세대 버림)인데 자 3이 400세대까지 재라고 해서다.
    자 1, 자 2, '절반을 넘었는가'는 300세대까지만 쓰고, 자 3과 '넘은 뒤 되돌아왔는가'는 400세대까지 쓴다.
  - 마지막 결과 = 291~300세대 평균(앞선 실험들과 같게). 시간 출렁임 = 151~300세대의 시간 표준편차.
  - 2부의 rho는 명세에 없어서 1부처럼 0과 0.8을 다 돌린다.
  - '아이들의 절반이 다시 정한다' = 아이마다 따로 1/2 확률로 다시 정한다(앞선 이웃-아이들 모델과 같게).
    f는 한 번의 주고받기를 시작할 때 한 번 재고, 자기 자신도 넣어 센다.
  - '되돌아옴' = 처음 절반을 넘은 세대 뒤로 400세대 안에 13.18%(충격 없는 모델이 모이는 값) 이하로
    내려온 세대가 한 번이라도 있음.
  - 표의 'N=무한' 칸은 시뮬레이션이 아니라 계산이다. 사람 수가 끝없이 많아 우연이 사라지고
    충격만 남았다고 칠 때의 값(같은 규칙의 기댓값을 세대마다 따라감)이다.
  - 자 3의 '한 세계 안의 사람·집 사이의 차이'는 재지 않는다. 이 모델에서 집은 부모 중 '안 됨'의 수
    (0, 1, 2)만 다르고 집에 쌓이는 것이 없어서, 그 차이는 나라 전체 비율이 정해지면 따라 정해진다.

짠 방법(명세와 달라진 점)
  - 사람을 하나하나 배열에 두지 않고 '같은 처지인 사람의 수'로 센다. 부모 중 '안 됨'이 k명인 집의 수
    n_k만 들고 다니며, 그 집 아이들 가운데 '안 됨'의 수는 이항분포로, 첫째/둘째로 가르기와
    무작위 짝짓기는 초기하분포로 뽑는다. 짝짓기가 나라 전체에서 무작위이고 f가 나라 전체 비율이므로
    같은 k의 아이들은 서로 구별되지 않아, 사람마다 주사위를 던진 것과 확률적으로 똑같다(어림이 아니다).
    10분 안에 N = 102,400까지 돌리려고 이렇게 했다. 0부에서 사람을 하나하나 둔 구현과 견줘 확인한다.
  - 명세에 없는데 보탠 것: 0부(두 구현 견주기. 표 0-3만 세계 1,000개), 표 1-1b(자 1을 세계 400개로 다시 잼.
    세계 40개로 잰 표준편차의 들쭉날쭉이 어림 오차인지 보려고), 표 2-0(N = 무한일 때 문턱과 넘기는 데 드는
    충격 크기의 계산값), 모든 표의 'N=무한' 칸. 나머지는 모두 세계 40개다.
  - 씨앗은 20261223에서 부마다 따로 잡았다(0부 +0, 1부 +1, 표 1-1b +11, 2부 +2). 다시 돌리면 같은 숫자가 나온다.

실행: /usr/bin/python3 shared_shocks.py   →  results/shared_shocks.txt   (2026-12-23에 두 번 돌려 108초, 83초 걸림)
"""
import math
import os
import time
import unicodedata

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "results")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PATH = os.path.join(OUT_DIR, "shared_shocks.txt")

P = np.array([0.10, 0.22, 0.35])
A_K = np.log(P / (1 - P))
F0 = (0.76 - math.sqrt(0.76 ** 2 - 0.004)) / 0.02  # 충격 없는 모델이 모이는 값 0.1318

SEED = 20261223
WORLDS = 40
GENS = 400          # 돌리는 세대 수
G_MAIN = 300        # 자 1, 자 2, '넘었는가'에 쓰는 세대 수
BURN = 50           # 앞에서 버리는 세대 수
SIGMAS = (0.0, 0.2, 0.5, 1.0)
RHOS = (0.0, 0.8)
NS = (100, 400, 1600, 6400, 25600, 102400)
BETAS = (0.0, 3.0, 4.5)
ROUNDS = 20
SNAP = (25, 50, 100, 200, 400)
N_LABELS = [f"{n:,}" for n in NS] + ["무한(계산)"]

LOG = open(OUT_PATH, "w")
T0 = time.time()


# ------------------------------------------------------------------ 찍기
def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


def wlen(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def rj(s, w):
    s = str(s)
    return " " * max(0, w - wlen(s)) + s


def lj(s, w):
    s = str(s)
    return s + " " * max(0, w - wlen(s))


def head(title):
    say("")
    say("=" * 118)
    say(title)
    say("=" * 118)


def row(label, cells, lw=22, cw=11):
    say(lj(label, lw) + "|" + "".join(rj(c, cw) for c in cells))


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


# ------------------------------------------------------------------ 모델
def make_shocks(sigma, rho, gens, worlds, rng):
    """충격 s_t. sigma, rho는 칸마다의 값(길이 C). 돌려주는 것: (gens, C, worlds). s_0 = 0."""
    sigma = np.asarray(sigma, float)[:, None]
    rho = np.asarray(rho, float)[:, None]
    amp = sigma * np.sqrt(1.0 - rho ** 2)
    s = np.zeros((sigma.shape[0], worlds))
    S = np.empty((gens,) + s.shape)
    for t in range(gens):
        s = rho * s + amp * rng.standard_normal(s.shape)
        S[t] = s
    return S


def sim_counts(N, S, beta, rounds, rng):
    """묶어서 세는 구현. N, beta는 칸마다의 값(길이 C), S는 (gens, C, W).
    돌려주는 것: X (gens, C, W) = 세대별 자녀의 '안 됨' 비율."""
    gens, C, W = S.shape
    N = np.asarray(N, np.int64)[:, None] * np.ones((1, W), np.int64)
    beta = np.asarray(beta, float)[:, None]
    a = A_K[:, None, None]
    # 첫 부모: 한 사람 한 사람이 F0 확률로 '안 됨'
    n1 = rng.binomial(N, F0)
    n2 = rng.binomial(N, F0)
    both = rng.hypergeometric(n2, N - n2, n1)
    n = np.stack([N - n1 - n2 + both, n1 + n2 - 2 * both, both])  # 부모 중 '안 됨'이 0, 1, 2명인 집의 수
    X = np.empty((gens, C, W))
    for t in range(gens):
        base = a + S[t][None]
        kids = 2 * n
        m = rng.binomial(kids, sigmoid(base))  # k별 '안 됨' 아이 수(첫 상태)
        for _ in range(rounds):
            f = m.sum(0) / (2.0 * N)
            p = sigmoid(base + beta * (f - F0))
            # 아이마다 1/2 확률로 다시 정한다: '안 됨'이던 아이는 1/2 + p/2로 '안 됨', '됨'이던 아이는 p/2로 '안 됨'
            m = rng.binomial(m, 0.5 + 0.5 * p) + rng.binomial(kids - m, 0.5 * p)
        tot = m.sum(0)
        X[t] = tot / (2.0 * N)
        b1 = rng.hypergeometric(m, kids - m + (kids == 0), n)  # 첫째들 가운데 '안 됨'
        n1 = b1.sum(0)
        n2 = tot - n1
        both = rng.hypergeometric(n2, N - n2, n1)  # 남은 첫째도 들어온 둘째도 '안 됨'인 집
        n = np.stack([N - n1 - n2 + both, n1 + n2 - 2 * both, both])
        assert (n >= 0).all() and (n.sum(0) == N).all()
    assert np.isfinite(X).all() and X.min() >= 0.0 and X.max() <= 1.0
    return X


def sim_agents(N, S, beta, rounds, rng):
    """사람을 하나하나 둔 구현(확인용). N, beta는 숫자 하나, S는 (gens, W). 돌려주는 것: X (gens, W)."""
    gens, W = S.shape
    shape = (W, N)
    a32 = A_K.astype(np.float32)
    A = rng.random(shape, dtype=np.float32) < F0
    B = rng.random(shape, dtype=np.float32) < F0
    X = np.empty((gens, W))
    for t in range(gens):
        k = A.astype(np.int8) + B
        base = a32[k] + S[t].astype(np.float32)[:, None]
        p = 1.0 / (1.0 + np.exp(-base))
        c1 = rng.random(shape, dtype=np.float32) < p
        c2 = rng.random(shape, dtype=np.float32) < p
        for _ in range(rounds):
            f = (c1.sum(1) + c2.sum(1)) / (2.0 * N)
            shift = (beta * (f - F0)).astype(np.float32)[:, None]
            half_p = 0.5 / (1.0 + np.exp(-(base + shift)))
            u = rng.random(shape, dtype=np.float32)
            c1 = np.where(u < 0.5, u < half_p, c1)
            u = rng.random(shape, dtype=np.float32)
            c2 = np.where(u < 0.5, u < half_p, c2)
        X[t] = (c1.sum(1) + c2.sum(1)) / (2.0 * N)
        A = c1
        B = rng.permuted(c2, axis=1)
    return X


def sim_inf(S, beta, rounds):
    """N = 무한일 때의 계산(우연 없음, 충격만). S (gens, C, W), beta 길이 C. 돌려주는 것: X (gens, C, W)."""
    gens, C, W = S.shape
    beta = np.asarray(beta, float)[:, None]
    a = A_K[:, None, None]
    x = np.full((C, W), F0)
    X = np.empty((gens, C, W))
    for t in range(gens):
        q = np.stack([(1 - x) ** 2, 2 * x * (1 - x), x * x])
        base = a + S[t][None]
        y = sigmoid(base)
        for _ in range(rounds):
            f = (q * y).sum(0)
            y = 0.5 * y + 0.5 * sigmoid(base + beta * (f - F0))
        x = (q * y).sum(0)
        X[t] = x
    return X


def mf_step(x, s, beta, rounds):
    """N = 무한일 때 한 세대(숫자 하나짜리)."""
    q = np.array([(1 - x) ** 2, 2 * x * (1 - x), x * x])
    base = A_K + s
    y = sigmoid(base)
    for _ in range(rounds):
        f = float((q * y).sum())
        y = 0.5 * y + 0.5 * sigmoid(base + beta * (f - F0))
    return float((q * y).sum())


def mf_settle(x, beta, rounds, s=0.0, gens=4000):
    for _ in range(gens):
        y = mf_step(x, s, beta, rounds)
        if abs(y - x) < 1e-13:
            return y
        x = y
    return x


def bisect(pred, lo, hi, it=50):
    """pred(lo)는 거짓, pred(hi)는 참일 때 참이 되기 시작하는 곳."""
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        if pred(mid):
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


# ------------------------------------------------------------------ 재는 도구
def sd_w(v):
    """세계 사이 표준편차(마지막 축이 세계)."""
    return v.std(axis=-1, ddof=1)


def slope(ns, sd):
    """log(표준편차) 대 log(N)의 기울기. -0.5면 1/sqrt(N)으로 줄어드는 것, 0이면 안 줄어드는 것."""
    sd = np.asarray(sd, float)
    if (sd <= 0).any():
        return float("nan")
    return float(np.polyfit(np.log(np.asarray(ns, float)), np.log(sd), 1)[0])


def snap_sd(X, T, w=10):
    """T세대까지의 10세대(T-9 ~ T) 동안 세대마다 잰 세계 사이 분산을 평균해 제곱근을 씌운 값."""
    return np.sqrt(X[T - w:T].var(axis=-1, ddof=1).mean(axis=0))


def peaks(v, bins=40):
    """값들의 분포에서 봉우리의 자리(0~1)를 찾는다.
    2.5%p 칸으로 세고 살짝 고른 뒤, 두 봉우리 사이 골짜기가 낮은 쪽 봉우리의 절반보다 깊고
    봉우리 둘레(앞뒤 두 칸)에 전체의 1% 이상이 모여 있을 때만 따로 센다."""
    h = np.histogram(v, bins=bins, range=(0.0, 1.0))[0].astype(float)
    h /= h.sum()
    g = np.convolve(h, [0.25, 0.5, 0.25], mode="same")
    cand = [i for i in range(bins)
            if g[i] > 0 and (i == 0 or g[i] > g[i - 1]) and (i == bins - 1 or g[i] >= g[i + 1])]
    cand.sort(key=lambda i: -g[i])
    kept = []
    for i in cand:
        if h[max(0, i - 2):i + 3].sum() < 0.01:
            continue
        if all(g[min(i, j):max(i, j) + 1].min() <= 0.5 * g[i] for j in kept):
            kept.append(i)
    return sorted((i + 0.5) / bins for i in kept)


def peak_text(v):
    pk = peaks(v)
    return f"{len(pk)}개(" + ", ".join(f"{p * 100:.0f}%" for p in pk) + ")"


def hist_line(v, bins=20):
    h = np.histogram(v, bins=bins, range=(0.0, 1.0))[0] / v.size * 100
    return "".join(rj("." if x == 0 else ("<1" if x < 0.5 else f"{x:.0f}"), 4) for x in h)


def fmt(x, d=3):
    return f"{x:.{d}f}"


def sr_label(sigma, rho):
    return f"sigma {sigma:.1f}" + ("(대조)" if sigma == 0 else "") + f" rho {rho:.1f}"


# ================================================================== 머리
say("shared_shocks 결과 (실행일 2026-12-23). 스크립트: shared_shocks.py")
say("규칙은 모두 AI가 정했다. 확률 10/22/35%는 예시 숫자다. sigma, rho, beta도 훑어보려고 고른 값이다.")
say("기제: 한 세대 아이들 모두에게 같은 충격 s_t가 걸린다. logit(p) = a_k + s_t. sigma = 0이 대조(충격 없음).")
say(f"세계 {WORLDS}개(씨앗만 다름), {GENS}세대. 'x'는 한 세대 자녀의 '안 됨' 비율. 단위: 비율은 %, 표준편차는 %p.")
say(f"세계 40개로 잰 표준편차에는 그 자체로 1할쯤(약 11%)의 어림 오차가 있다. 표의 작은 차이는 읽지 마라.")
say(f"충격 없는 모델이 모이는 값 F0 = {F0 * 100:.2f}%")

# ================================================================== 0부
head("0부. 구현 확인: '묶어서 세는 구현'(이 실험의 본체)과 '사람을 하나하나 둔 구현'이 같은 결과를 내는가")
say("뜻: 두 구현은 난수를 쓰는 길이 달라 숫자가 똑같지는 않다. 평균, 출렁임, 넘는 횟수가 어림 오차 안에서 같으면 된다.")
rng0 = np.random.default_rng(SEED)

say("")
say("표 0-1. 충격 없음(sigma 0), 1부 규칙. 51~300세대, 세계 40개를 한데 모은 x의 평균(%)과 표준편차(%p).")
say("        '어림식' = 0.243 / sqrt(N) (모이는 점 둘레를 직선으로 본 계산값)")
row("N", ["평균(묶음)", "평균(하나)", "표편(묶음)", "표편(하나)", "어림식"], lw=10, cw=13)
for N in (400, 6400):
    S = np.zeros((G_MAIN, 1, WORLDS))
    xc = sim_counts([N], S, [0.0], 0, rng0)[BURN:, 0]
    xa = sim_agents(N, S[:, 0], 0.0, 0, rng0)[BURN:]
    row(f"{N:,}", [fmt(xc.mean() * 100), fmt(xa.mean() * 100), fmt(xc.std() * 100), fmt(xa.std() * 100),
                   fmt(24.3 / math.sqrt(N))], lw=10, cw=13)

say("")
say("표 0-2. 충격 있음(sigma 0.5, rho 0.8), 1부 규칙, N = 6,400. 두 구현에 '같은 충격 줄기'를 넣었다.")
say("        상관 = 두 구현의 x 궤적이 함께 움직이는 정도(1이면 똑같이 움직임). 차이 = 두 궤적 차이의 제곱평균제곱근(%p).")
S = make_shocks([0.5], [0.8], G_MAIN, WORLDS, rng0)
xc = sim_counts([6400], S, [0.0], 0, rng0)[BURN:, 0]
xa = sim_agents(6400, S[:, 0], 0.0, 0, rng0)[BURN:]
row("", ["평균(묶음)", "평균(하나)", "표편(묶음)", "표편(하나)", "상관", "차이"], lw=10, cw=13)
row("6,400", [fmt(xc.mean() * 100), fmt(xa.mean() * 100), fmt(xc.std() * 100), fmt(xa.std() * 100),
              fmt(float(np.corrcoef(xc.ravel(), xa.ravel())[0, 1]), 4),
              fmt(float(np.sqrt(((xc - xa) ** 2).mean())) * 100)], lw=10, cw=13)

say("")
say("표 0-3. 2부 규칙(beta 4.5, 20번 주고받기), 충격 없음, N = 100, 세계 1,000개, 300세대.")
say("        작은 나라가 우연만으로 절반을 넘는 일이 두 구현에서 같은 빈도로 일어나는가. (세계 1,000개면 넘은 세계 수의 어림 오차는 ±15개쯤)")
S = np.zeros((G_MAIN, 1, 1000))
xc = sim_counts([100], S, [4.5], ROUNDS, rng0)[:, 0]
xa = sim_agents(100, S[:, 0], 4.5, ROUNDS, rng0)
row("", ["넘은 세계(묶음)", "넘은 세계(하나)", "절반 위 시간%(묶음)", "절반 위 시간%(하나)"], lw=10, cw=22)
row("100", [f"{int((xc > 0.5).any(0).sum())}/1000", f"{int((xa > 0.5).any(0).sum())}/1000",
            fmt((xc[BURN:] > 0.5).mean() * 100, 1), fmt((xa[BURN:] > 0.5).mean() * 100, 1)], lw=10, cw=22)

say("")
say("표 0-4. 2부 규칙(beta 4.5), 충격 있음(sigma 0.5, rho 0.8), N = 1,600, 세계 40개, 300세대, 같은 충격 줄기.")
S = make_shocks([0.5], [0.8], G_MAIN, WORLDS, rng0)
xc = sim_counts([1600], S, [4.5], ROUNDS, rng0)[:, 0]
xa = sim_agents(1600, S[:, 0], 4.5, ROUNDS, rng0)
row("", ["넘은 세계(묶음)", "넘은 세계(하나)", "절반 위 시간%(묶음)", "절반 위 시간%(하나)", "상관"], lw=10, cw=22)
row("1,600", [f"{int((xc > 0.5).any(0).sum())}/40", f"{int((xa > 0.5).any(0).sum())}/40",
              fmt((xc[BURN:] > 0.5).mean() * 100, 1), fmt((xa[BURN:] > 0.5).mean() * 100, 1),
              fmt(float(np.corrcoef(xc[BURN:].ravel(), xa[BURN:].ravel())[0, 1]), 4)], lw=10, cw=22)
say(f"   ({time.time() - T0:.0f}초)")

# ================================================================== 1부
head("1부. 충격만 (서로 닮기 없음). sigma 0(대조), 0.2, 0.5, 1.0 / rho 0, 0.8 / N 여섯 단계 / 세계 40개")
rng1 = np.random.default_rng(SEED + 1)
sg, rh, nn = np.meshgrid(SIGMAS, RHOS, NS, indexing="ij")  # (4, 2, 6)
S = make_shocks(sg.ravel(), rh.ravel(), GENS, WORLDS, rng1)
X1 = sim_counts(nn.ravel(), S, np.zeros(sg.size), 0, rng1).reshape((GENS,) + sg.shape + (WORLDS,))
sg2, rh2 = np.meshgrid(SIGMAS, RHOS, indexing="ij")
S = make_shocks(sg2.ravel(), rh2.ravel(), GENS, WORLDS, rng1)
XI = sim_inf(S, np.zeros(sg2.size), 0).reshape((GENS,) + sg2.shape + (WORLDS,))
X1 = np.concatenate([X1, XI[:, :, :, None, :]], axis=3)  # N 축 끝에 '무한' 칸을 붙인다: (GENS, 4, 2, 7, W)
say(f"   (돌리기 끝, {time.time() - T0:.0f}초)")
SR = [(i, j) for i in range(len(SIGMAS)) for j in range(len(RHOS))]

say("")
say("표 1-1 (자 1). 마지막 결과(291~300세대 평균)의 세계 사이 표준편차(%p).")
say("뜻: 같은 조건인 세계 40개가 끝에 서로 얼마나 다른가. 기울기 -0.5면 1/sqrt(N)으로 줄어드는 것(우연이 평균에 묻힘), 0이면 규모가 커져도 남는 것.")
row("", N_LABELS + ["기울기(전체)", "기울기(큰 셋)"], cw=14)
final1 = X1[G_MAIN - 10:G_MAIN].mean(0)
sd_final1 = sd_w(final1) * 100
for i, j in SR:
    v = sd_final1[i, j]
    row(sr_label(SIGMAS[i], RHOS[j]), [fmt(x) for x in v] + [fmt(slope(NS, v[:6]), 2), fmt(slope(NS[3:], v[3:6]), 2)], cw=14)

say("")
say("표 1-1b (자 1 확인). 같은 것을 세계 400개로 다시 잰 값(%p). 세계 40개로 잰 표 1-1의 들쭉날쭉이 어림 오차인지 본다(400개면 오차가 약 4%).")
say("뜻: 표 1-1과 같다. 따로 뽑은 세계들이라 표 1-1과 숫자가 조금 다르다.")
row("", N_LABELS[:6] + ["기울기(전체)", "기울기(큰 셋)"], cw=14)
rng1b = np.random.default_rng(SEED + 11)
sgb, rhb, nnb = np.meshgrid(SIGMAS, RHOS, NS, indexing="ij")
S = make_shocks(sgb.ravel(), rhb.ravel(), G_MAIN, 400, rng1b)
XB = sim_counts(nnb.ravel(), S, np.zeros(sgb.size), 0, rng1b).reshape((G_MAIN,) + sgb.shape + (400,))
sd_b = sd_w(XB[G_MAIN - 10:G_MAIN].mean(0)) * 100
for i, j in SR:
    v = sd_b[i, j]
    row(sr_label(SIGMAS[i], RHOS[j]), [fmt(x) for x in v] + [fmt(slope(NS, v), 2), fmt(slope(NS[3:], v[3:]), 2)], cw=14)
del XB

say("")
say("표 1-2 (자 1 보조). 세계마다 51~300세대를 평균한 값: 세계 40개의 평균(%) / 세계 사이 표준편차(%p).")
say("뜻: 한 시점이 아니라 오래 평균하면 세계들이 같은 곳에 있는가. 표준편차가 표 1-1보다 훨씬 작으면 '지금 있는 자리는 달라도 머무는 범위는 같다'는 뜻.")
row("", N_LABELS, cw=16)
long1 = X1[BURN:G_MAIN].mean(0)
for i, j in SR:
    row(sr_label(SIGMAS[i], RHOS[j]),
        [f"{long1[i, j, n].mean() * 100:.2f} / {sd_w(long1[i, j, n]) * 100:.3f}" for n in range(7)], cw=16)

say("")
say("표 1-3 (자 2). 한 세계 안에서 151~300세대 동안 x의 시간 표준편차(%p), 세계 40개의 평균.")
say("뜻: 자리를 잡은 뒤에도 한 나라의 비율이 세대마다 얼마나 움직이는가. 기울기 읽는 법은 표 1-1과 같다.")
row("", N_LABELS + ["기울기(전체)", "기울기(큰 셋)"], cw=14)
tsd1 = X1[G_MAIN // 2:G_MAIN].std(axis=0, ddof=1).mean(-1) * 100
for i, j in SR:
    v = tsd1[i, j]
    row(sr_label(SIGMAS[i], RHOS[j]), [fmt(x) for x in v] + [fmt(slope(NS, v[:6]), 2), fmt(slope(NS[3:], v[3:6]), 2)], cw=14)
say("   참고: 충격 없는 대조의 어림식 0.243/sqrt(N) = " + ", ".join(f"{24.3 / math.sqrt(n):.3f}" for n in NS))

say("")
say("표 1-4 (자 3). 세계 사이 표준편차(%p)를 25, 50, 100, 200, 400세대에서 잰 값. (각 시점까지의 10세대 동안 세대마다 잰 값의 제곱평균)")
say("뜻: 같은 조건인 세계들 사이의 차이가 시간이 갈수록 계속 커지는가. '400/25'가 1 근처면 25세대에 이미 다 벌어져 멈춘 것, 1보다 훨씬 크면 계속 벌어지는 것.")
row("", [f"{t}세대" for t in SNAP] + ["400/25"], lw=34)
for i, j in SR:
    for n in range(7):
        v = [float(snap_sd(X1[:, i, j, n], t)) * 100 for t in SNAP]
        ratio = fmt(v[-1] / v[0], 2) if v[0] > 0 else "-"
        row(sr_label(SIGMAS[i], RHOS[j]) + " N " + N_LABELS[n], [fmt(x) for x in v] + [ratio], lw=34)

say("")
say("표 1-5 (자 3 보조). 1세대부터 T세대까지 평균한 값의 세계 사이 표준편차(%p).")
say("뜻: 세계마다 오래 머무는 자리가 따로 있다면 이 값이 줄지 않는다. 1/sqrt(T)로 줄면(400/100이 0.5 근처) 세계들은 같은 범위를 돌아다니는 것이다.")
row("", [f"~{t}세대" for t in SNAP] + ["400/100"], lw=34)
for i, j in SR:
    for n in (0, 3, 5, 6):
        v = [float(sd_w(X1[:t, i, j, n].mean(0))) * 100 for t in SNAP]
        ratio = fmt(v[-1] / v[2], 2) if v[2] > 0 else "-"
        row(sr_label(SIGMAS[i], RHOS[j]) + " N " + N_LABELS[n], [fmt(x) for x in v] + [ratio], lw=34)

say("")
say("표 1-6 (자 4). 51~300세대, 세계 40개의 x를 한데 모은 분포: 봉우리의 수(자리) / 아래 5% ~ 위 5% 경계(%) / 세계별 오랜 평균의 가장 낮은 ~ 가장 높은(%).")
say("뜻: 도착하는 모습이 하나인가 여럿인가. 봉우리가 하나고 세계별 오랜 평균이 서로 비슷하면 '넓게 출렁이는 한 가지 모습'이다. (봉우리 자리는 2.5%p 칸의 가운데 값)")
for n in (0, 3, 5):
    say(f"  N = {N_LABELS[n]}")
    for i, j in SR:
        v = X1[BURN:G_MAIN, i, j, n]
        lm = long1[i, j, n] * 100
        row("  " + sr_label(SIGMAS[i], RHOS[j]),
            [peak_text(v.ravel()), f"{np.percentile(v, 5) * 100:.1f} ~ {np.percentile(v, 95) * 100:.1f}",
             f"{lm.min():.2f} ~ {lm.max():.2f}"], lw=26, cw=22)
say("")
say("표 1-7 (자 4 보조). 같은 분포를 5%p 칸으로 센 것(%, N = 102,400). 칸은 왼쪽부터 0~5%, 5~10%, ..., 95~100%. '.'은 없음, '<1'은 0.5% 미만.")
say("뜻: 분포의 꼴을 눈으로 확인한다.")
for i, j in SR:
    say(lj("  " + sr_label(SIGMAS[i], RHOS[j]), 26) + "|" + hist_line(X1[BURN:G_MAIN, i, j, 5]))
say(f"   ({time.time() - T0:.0f}초)")

# ================================================================== 2부
head("2부. 충격 + 서로 닮기. beta 0(대조), 3.0, 4.5 / 한 세대 안에서 20번 주고받기 / f는 나라 전체 비율")

say("")
say("표 2-0. N = 무한, 충격 없음(s = 0)일 때의 계산값(시뮬레이션 아님).")
say("뜻: 서로 닮기의 세기마다 도착점이 몇 개인지, 낮은 쪽에서 높은 쪽으로(또는 거꾸로) 넘기려면 충격이 얼마나 커야 하는지. s는 로짓 단위.")
say("     '한 세대' = 한 세대만 걸리고 사라지는 충격으로 낮은 쪽에서 높은 쪽으로 넘기는(높은 쪽에서 낮은 쪽으로 되돌리는) 최소 크기.")
say("     '이어짐' = 충격이 계속 걸려 있을 때 낮은(높은) 도착점이 사라지는 크기. 도착점이 하나뿐인 beta에서는 그 도착점이 절반을 넘게 되는 크기를 적었다.")
row("beta", ["낮은 도착점%", "문턱%", "높은 도착점%", "넘김:한 세대", "넘김:이어짐", "되돌림:한 세대", "되돌림:이어짐"], lw=8, cw=16)
MF = {}
for beta in BETAS:
    lo = mf_settle(F0, beta, ROUNDS)
    hi = mf_settle(0.999, beta, ROUNDS)
    if hi - lo < 1e-6:
        cells = [fmt(lo * 100, 2), "없음", "없음"]
        thr = None
    else:
        mid = 0.5 * (lo + hi)
        thr = bisect(lambda x0: mf_settle(x0, beta, ROUNDS) > mid, lo, hi)
        cells = [fmt(lo * 100, 2), fmt(thr * 100, 2), fmt(hi * 100, 2)]
    if thr is None:
        s_hold = bisect(lambda s: mf_settle(lo, beta, ROUNDS, s) > 0.5, 0.0, 8.0)
        cells += ["-", f"+{s_hold:.2f}", "-", "-"]
        MF[beta] = dict(lo=lo, hi=None, thr=None)
    else:
        mid = 0.5 * (lo + hi)
        s_once = bisect(lambda s: mf_settle(mf_step(lo, s, beta, ROUNDS), beta, ROUNDS) > mid, 0.0, 8.0)
        s_hold = bisect(lambda s: mf_settle(lo, beta, ROUNDS, s) > mid, 0.0, 8.0)
        b_once_ok = mf_settle(mf_step(hi, -12.0, beta, ROUNDS), beta, ROUNDS) < mid
        b_once = bisect(lambda s: mf_settle(mf_step(hi, -s, beta, ROUNDS), beta, ROUNDS) < mid, 0.0, 12.0) if b_once_ok else None
        b_hold = bisect(lambda s: mf_settle(hi, beta, ROUNDS, -s) < mid, 0.0, 12.0)
        cells += [f"+{s_once:.2f}", f"+{s_hold:.2f}", (f"-{b_once:.2f}" if b_once is not None else "안 됨"), f"-{b_hold:.2f}"]
        MF[beta] = dict(lo=lo, hi=hi, thr=thr)
    row(f"{beta:.1f}", cells, lw=8, cw=16)

rng2 = np.random.default_rng(SEED + 2)
bt, rh, sg, nn = np.meshgrid(BETAS, RHOS, SIGMAS, NS, indexing="ij")  # (3, 2, 4, 6)
S = make_shocks(sg.ravel(), rh.ravel(), GENS, WORLDS, rng2)
X2 = sim_counts(nn.ravel(), S, bt.ravel(), ROUNDS, rng2).reshape((GENS,) + bt.shape + (WORLDS,))
say(f"   (돌리기 끝, {time.time() - T0:.0f}초)")
bt2, rh2, sg2 = np.meshgrid(BETAS, RHOS, SIGMAS, indexing="ij")
S = make_shocks(sg2.ravel(), rh2.ravel(), GENS, WORLDS, rng2)
XI = sim_inf(S, bt2.ravel(), ROUNDS).reshape((GENS,) + bt2.shape + (WORLDS,))
X2 = np.concatenate([X2, XI[:, :, :, :, None, :]], axis=4)  # (GENS, 3, 2, 4, 7, W)
BR = [(b, r) for b in range(len(BETAS)) for r in range(len(RHOS))]


def br_label(b, r):
    return f"beta {BETAS[b]:.1f}" + ("(대조)" if BETAS[b] == 0 else "") + f", rho {RHOS[r]:.1f}"


def s_label(i):
    return f"  sigma {SIGMAS[i]:.1f}" + ("(대조)" if SIGMAS[i] == 0 else "")


above = X2[:G_MAIN] > 0.5
crossed = above.any(0)
first = above.argmax(0)
t_idx = np.arange(GENS).reshape((GENS,) + (1,) * (X2.ndim - 1))
returned = crossed & ((X2 <= F0) & (t_idx > first[None])).any(0)
end_high = crossed & (X2[GENS - 10:].mean(0) > 0.5)

say("")
say("표 2-1. 세계 40개 가운데: 300세대 안에 '안 됨'이 한 번이라도 절반을 넘은 세계 수 / 그중 되돌아온 세계 수 / 그중 끝(391~400세대 평균)에 절반 위인 세계 수.")
say("뜻: 충격이 나라를 문턱 너머로 넘기는가, 넘은 나라는 돌아오는가. '되돌아옴' = 처음 넘은 뒤 400세대 안에 13.18% 이하로 내려온 적이 있음.")
for b, r in BR:
    say("  " + br_label(b, r))
    row("", N_LABELS, cw=13)
    for i in range(len(SIGMAS)):
        row(s_label(i), [f"{int(crossed[b, r, i, n].sum())}/{int(returned[b, r, i, n].sum())}/{int(end_high[b, r, i, n].sum())}"
                         for n in range(7)], cw=13)

say("")
say("표 2-2. 51~300세대 가운데 '안 됨'이 절반을 넘어 있던 세대의 비율(%), 세계 40개 평균.")
say("뜻: 넘은 뒤 얼마나 오래 그쪽에 머무는가. 잠깐 넘었다 돌아오면 작고, 눌러앉으면 크다.")
frac_high = (X2[BURN:G_MAIN] > 0.5).mean(axis=(0, -1)) * 100
for b, r in BR:
    say("  " + br_label(b, r))
    row("", N_LABELS, cw=13)
    for i in range(len(SIGMAS)):
        row(s_label(i), [fmt(frac_high[b, r, i, n], 1) for n in range(7)], cw=13)

say("")
say("표 2-3 (자 1). 마지막 결과(291~300세대 평균)의 세계 사이 표준편차(%p).")
say("뜻: 표 1-1과 같다. 기울기 -0.5면 1/sqrt(N)으로 줄어드는 것, 0이면 규모가 커져도 남는 것. beta 0은 1부와 같은 규칙(주고받기를 해도 확률이 같음)이라 대조다.")
sd_final2 = sd_w(X2[G_MAIN - 10:G_MAIN].mean(0)) * 100
for b, r in BR:
    say("  " + br_label(b, r))
    row("", N_LABELS + ["기울기(전체)", "기울기(큰 셋)"], cw=14)
    for i in range(len(SIGMAS)):
        v = sd_final2[b, r, i]
        row(s_label(i), [fmt(x) for x in v] + [fmt(slope(NS, v[:6]), 2), fmt(slope(NS[3:], v[3:6]), 2)], cw=14)

say("")
say("표 2-4 (자 2). 한 세계 안에서 151~300세대 동안 x의 시간 표준편차(%p), 세계 40개의 평균.")
say("뜻: 표 1-3과 같다. 자리를 잡은 뒤에도 얼마나 움직이는가.")
tsd2 = X2[G_MAIN // 2:G_MAIN].std(axis=0, ddof=1).mean(-1) * 100
for b, r in BR:
    say("  " + br_label(b, r))
    row("", N_LABELS + ["기울기(전체)", "기울기(큰 셋)"], cw=14)
    for i in range(len(SIGMAS)):
        v = tsd2[b, r, i]
        row(s_label(i), [fmt(x) for x in v] + [fmt(slope(NS, v[:6]), 2), fmt(slope(NS[3:], v[3:6]), 2)], cw=14)

say("")
say("표 2-5 (자 3). 25/50/100/200/400세대 시점에 '안 됨'이 절반 위에 있는 세계 수(40개 중).")
say("뜻: 높은 쪽에 가 있는 세계가 시간이 갈수록 계속 늘어나는가(계속 벌어짐), 어느 수에서 멈추는가.")
for b, r in BR:
    say("  " + br_label(b, r))
    row("", N_LABELS, cw=17)
    for i in range(len(SIGMAS)):
        row(s_label(i), ["/".join(str(int((X2[t - 1, b, r, i, n] > 0.5).sum())) for t in SNAP) for n in range(7)], cw=17)

say("")
say("표 2-6 (자 3). 세계 사이 표준편차(%p)를 25, 50, 100, 200, 400세대에서 잰 값(각 시점까지의 10세대). N = 102,400.")
say("뜻: 표 1-4와 같다. 큰 나라들 사이의 차이가 계속 커지는가, 멈추는가.")
row("", [f"{t}세대" for t in SNAP] + ["400/25"], lw=40)
for b, r in BR:
    for i in range(len(SIGMAS)):
        v = [float(snap_sd(X2[:, b, r, i, 5], t)) * 100 for t in SNAP]
        ratio = fmt(v[-1] / v[0], 2) if v[0] > 0 else "-"
        row(br_label(b, r) + "," + s_label(i).strip(), [fmt(x) for x in v] + [ratio], lw=40)

say("")
say("표 2-7 (자 4). 51~300세대, 세계 40개의 x를 한데 모은 분포의 봉우리 수(자리). N = 100 / 6,400 / 102,400.")
say("뜻: 도착하는 모습이 하나인가 둘인가. 봉우리가 둘이면 낮은 쪽과 높은 쪽 두 가지 모습이 따로 있는 것이다.")
for b, r in BR:
    say("  " + br_label(b, r))
    row("", [N_LABELS[n] for n in (0, 3, 5)], cw=26)
    for i in range(len(SIGMAS)):
        row(s_label(i), [peak_text(X2[BURN:G_MAIN, b, r, i, n].ravel()) for n in (0, 3, 5)], cw=26)

say("")
say("표 2-8 (자 4 보조). 같은 분포를 5%p 칸으로 센 것(%, N = 102,400). 칸은 왼쪽부터 0~5%, ..., 95~100%. '.'은 없음, '<1'은 0.5% 미만.")
say("뜻: 분포의 꼴을 눈으로 확인한다.")
for b, r in BR:
    for i in range(len(SIGMAS)):
        say(lj(br_label(b, r) + "," + s_label(i).strip(), 40) + "|" + hist_line(X2[BURN:G_MAIN, b, r, i, 5]))

say("")
say("표 2-9 (자 4 보조). 끝(291~300세대 평균)에 세계 40개가 있는 곳: 30% 아래 / 30~70% / 70% 위. N = 100 / 6,400 / 102,400.")
say("뜻: 같은 조건으로 시작한 세계들이 끝에 서로 다른 쪽에 가 있는가.")
fin2 = X2[G_MAIN - 10:G_MAIN].mean(0)
for b, r in BR:
    say("  " + br_label(b, r))
    row("", [N_LABELS[n] for n in (0, 3, 5)], cw=16)
    for i in range(len(SIGMAS)):
        row(s_label(i), [f"{int((fin2[b, r, i, n] < 0.3).sum())}/{int(((fin2[b, r, i, n] >= 0.3) & (fin2[b, r, i, n] <= 0.7)).sum())}/{int((fin2[b, r, i, n] > 0.7).sum())}"
                         for n in (0, 3, 5)], cw=16)

say("")
say(f"끝. 걸린 시간 {time.time() - T0:.0f}초")
LOG.close()
