"""잣대 모델의 몸통 (2026-12-23)

'됨/안 됨'을 위아래 한 줄로 재던 앞선 모델(../수신제가/이웃_아이들_모델.py)을 고쳐,
사람마다 '강조하는 덕목'이 다르고 그 강조가 곧 남을 재는 잣대가 되게 한 것이다.
아래 규칙은 모델 안의 약속이다. 조사로 확인된 사실이 아니다.

글쓴이가 정한 것
  1. 수신은 절대적인 좋고 나쁨이 아니다. 부모가 가진 상태에 따라 무엇이 좋고 나쁜지가 갈린다.
  2. 그래서 집마다 강조되는 부분과 모자란 부분이 생긴다.
  3. 다른 집단도 마찬가지다.
  4. "하나도 안 겹치는 이웃과는 섞이지 않는다"는 벽을 처음 모델(수신제가)에 넣는다.
  (앞선 모델에서 이어받은 것: 수신은 20년 안에 정해지고 그 뒤로 굳는다. 자녀들끼리 서로 영향을 준다.
   영향은 거리 3 이내의 집끼리만 준다.)

AI가 정한 것 (위 생각을 규칙으로 옮긴 것. 숫자는 모두 예시다)
  - 판: L x L, 끝이 반대쪽과 이어짐. 칸마다 한 집(부부). 부부마다 자녀 둘. 한 명은 남고 한 명은 다른 집으로 간다.
  - 덕목 F가지(기본 8) 가운데 사람마다 정확히 K가지(기본 3)를 '강조'한다. 나머지는 '모자람'.
    모두를 강조할 수는 없다. 그래서 사람 사이의 차이는 위아래가 아니라 옆으로 난다.
  - 물려받기: 덕목마다 무게 = 부모 둘 다 강조 2, 한 명만 1, 아무도 아님 0.05(leak).
    이 무게에 비례해 하나씩, 겹치지 않게 K가지를 뽑는다.
    그 뒤 확률 mu로 강조 하나를 새 덕목 하나로 바꾼다.
  - 잣대: 아이가 집에서 받은 처음 강조 K가지. 자라는 동안 바뀌지 않는다.
    아이가 남을 '됨'으로 보는 조건 = 그 사람의 지금 강조와 내 잣대가 m가지 이상 겹침.
    m 0 = 벽 없음, m 1 = 하나도 안 겹치면 벽, m 2 = 더 엄한 잣대.
  - 또래에게 배우기(20번): 한 번에 아이들의 절반이 거리 3 이내(가로·세로·대각선 3칸, 이웃 48집) 다른 집의
    아이 하나를 고른다. '됨'으로 보면 내 강조 중 상대와 안 겹치는 것 하나를 상대의 강조 중 나와 안 겹치는 것
    하나로 바꾼다(K는 그대로). '안 됨'으로 보면 아무 일도 없다(벽).
  - 어른이 되면 그때의 강조가 굳고, 그것을 자녀에게 물려준다.
  - 혼인 (가) 나라 전체에서 무작위. (나) 거리 3 이내에서 서로 '됨'인 상대를 먼저, 없으면 거리 3 이내 아무나.
  - 집단 딱지 둘(A, B), 처음에 반반 무작위. 딱지가 같으면 잣대에서 겹침 하나를 더 쳐 준다.
      0 없음 / 1 물려받음(평생 그대로) / 2 물려받되 또래에게 배울 때 확률 0.1로 상대 딱지로 바꿈 /
      3 태어날 때 반반(집안과 무관) / 4 = 3 + 물려받기 무게에서 같은 딱지 부모 2, 다른 딱지 부모 0.5.
    (AI가 대조로 더한 것. 명세에 없다)
      5 부부가 늘 A와 B: 집마다 남는 아이는 A, 떠나는 아이는 B. 딱지 3, 4의 단순화(부부가 같은 딱지일 수 있음)를
        걷어 낸 것이다. 대신 'A는 태어난 집에 남고 B는 옮겨 간다'는 약속이 새로 들어간다.
      6 = 5 + 물려받기 무게에서 같은 딱지 부모 2, 다른 딱지 부모 0.5(A인 아이는 A인 부모를, B인 아이는 B인 부모를 더 닮는다).
  - 처음 판(start): '무작위'(기본. 모든 어른이 무작위 K가지) 또는 '같음'(AI가 대조로 더함. 세계마다 무작위 묶음 하나를
    골라 모든 어른이 그 묶음을 갖고 시작한다).
  - 잣대를 어느 때의 강조로 삼는가(yard): '처음'(기본. 명세 그대로, 집에서 받은 처음 강조) 또는 '지금'(AI가 대조로 더함.
    또래를 만날 때마다 그때 자기가 가진 강조로 상대를 잰다. '잣대가 집에서 굳는다'는 약속 하나만 뺀 것이다).

명세가 모호해서 AI가 가장 단순한 쪽으로 정한 것
  a. '아이들의 절반': 아이마다 따로 확률 1/2로 배우는 차례가 된다(앞선 모델과 같다).
     한 번(라운드) 안에서는 모두가 그 라운드가 시작될 때의 상대 모습을 본다(한꺼번에 바꿈).
  b. 상대 고르기: 이웃 48집 가운데 한 집을 고르게, 그 집의 두 아이 가운데 하나를 고르게.
  c. '겹치지 않게 K가지를 뽑는다': 남은 덕목 가운데 무게에 비례해 하나씩 K번 뽑는 것으로 읽었다.
     계산은 Gumbel 최댓값 방식(log 무게 + Gumbel 잡음이 큰 순서로 K개)으로 한다. 분포가 같다(점검에서 비교).
  d. 새것(mu): 지금 강조 가운데 하나를 고르게 뽑아 버리고, 지금 강조하지 않는 F-K가지 가운데 하나를 고르게 넣는다.
     ('아무 덕목'을 이미 가진 것까지 넣으면 K가 깨지므로 뺐다.)
  e. 딱지의 덤: 잣대를 댈 때 두 사람의 지금 딱지가 같으면 겹침 + 1. 딱지 2에서 딱지가 바뀌면 그 뒤로는 바뀐 딱지로 본다.
  f. 딱지 2에서 '또래에게 배울 때': 상대를 '됨'으로 본 만남마다(강조를 실제로 바꿨는지와 상관없이) 확률 0.1.
  g. 혼인 (나)의 '됨': 어른의 강조끼리 m가지 이상 겹침. 딱지 1, 2에서는 딱지의 덤을 여기에도 준다
     (같은 딱지끼리 혼인하기 쉬워진다). 딱지 3, 4는 혼인에 영향을 주지 않는다고 단순화했다
     (성별 같은 딱지인데도 부부가 A-A, A-B, B-B 어느 것이든 될 수 있다. 현실의 성별과 다른 점이다).
  h. 혼인 (나)의 짝짓기 순서: 남는 아이(집마다 하나)가 이웃 48집을 무작위 순서로 한 집씩 본다.
     그 집의 떠나는 아이가 아직 짝이 없고 서로 '됨'이면 청한다. 같은 아이에게 여럿이 청하면 무작위로 한 명.
     48집을 다 본 뒤에도 짝이 없으면 같은 순서로 다시 돌며 '됨'을 묻지 않는다.
     그래도 남으면(이웃의 떠나는 아이가 모두 짝이 있음. 먼저 온 순서대로 맺으면 100쌍에 2쌍쯤 이렇게 남는다)
     이웃 48명 가운데 짝 없는 '됨' > 짝 없는 아무나 > 짝 있는 '됨' > 짝 있는 아무나 순서로 한 명을 골라,
     짝이 있으면 빼앗는다. 빼앗긴 사람은 같은 방법으로 다시 찾는다. 모두 짝이 생길 때까지 되풀이해서
     모든 혼인이 거리 3 이내가 되게 했다(거리 3 밖으로 밀려난 혼인의 몫을 함께 잰다).
  i. 혼인 (가): 떠나는 아이들을 나라 전체에서 무작위로 섞는다. 우연히 제 집에 돌아오는 경우(1/집 수)는 막지 않았다.
  j. 딱지 4의 무게: 부모 딱지가 서로 다르면 아이와 같은 딱지 부모의 강조에 2, 다른 딱지 부모의 강조에 0.5
     (둘 다 강조 2.5 / 같은 딱지 부모만 2 / 다른 딱지 부모만 0.5 / 아무도 아님 0.05).
     부모 딱지가 같으면 아이 딱지와 상관없이 둘 다 1(기본 무게와 같다).
  k. 딱지 1, 2의 물려받기: 두 아이가 저마다 따로 부모 가운데 한 명의 딱지를 받는다.
  l. 세계마다 씨앗을 따로 주지 않고 조건마다 한 난수 줄기에서 세계 W개의 난수를 뽑는다(세계끼리 독립인 것은 같다).
     처음 판(강조와 딱지)은 같은 (L, F, K)면 모든 조건이 똑같다.

재는 것(어른 = 혼인을 마친 부부들, 세계마다 2 x L x L명)
  - 겹침: 두 사람이 함께 강조하는 덕목 수(0 ~ K). '겹침 0' = m 1 기준으로 서로 못 받아들임, '겹침 1 이하' = m 2 기준.
  - 전국 쌍: 서로 다른 두 어른의 모든 쌍(정확히 셈). 이웃 쌍: 거리 3 이내 서로 다른 집의 두 어른의 모든 쌍(정확히 셈).
"""
import numpy as np


class Tables:
    """덕목 묶음을 비트로 적을 때 쓰는 표."""

    def __init__(self, F, K):
        self.F, self.K = F, K
        M = 1 << F
        masks = np.arange(M, dtype=np.int64)
        bits = ((masks[:, None] >> np.arange(F)) & 1).astype(bool)      # (M, F)
        self.BITS = bits
        self.POP = bits.sum(axis=1).astype(np.int64)
        # NTH[묶음, k] = k번째(0부터) 켜진 비트의 값(1 << 자리). 없으면 0.
        NTH = np.zeros((M, F), dtype=np.int64)
        rank = np.cumsum(bits, axis=1) - 1
        for f in range(F):
            sel = bits[:, f]
            NTH[masks[sel], rank[sel, f]] = 1 << f
        self.NTH = NTH
        self.FULL = M - 1
        self.valid = masks[self.POP == K]                               # 강조 K가지인 묶음들
        self.IDX = np.full(M, -1, dtype=np.int64)
        self.IDX[self.valid] = np.arange(len(self.valid))
        self.OV = self.POP[self.valid[:, None] & self.valid[None, :]].astype(np.float64)
        self.R1 = (self.OV < 1).astype(np.float64)
        self.R2 = (self.OV < 2).astype(np.float64)
        self.VBITS = bits[self.valid].astype(np.float64)                # (묶음 수, F)


def neighbor_tables(L, d=3):
    """NB[칸, 48] = 거리 d 이내 다른 칸. half = 방향이 겹치지 않는 절반(24). PN[아이, 96] = 이웃 집의 아이."""
    assert L >= 2 * d + 1
    offs = [(dy, dx) for dy in range(-d, d + 1) for dx in range(-d, d + 1) if (dy, dx) != (0, 0)]
    y, x = np.divmod(np.arange(L * L), L)
    NB = np.stack([((y + dy) % L) * L + (x + dx) % L for dy, dx in offs], axis=1).astype(np.int64)
    half = np.array([i for i, o in enumerate(offs) if o > (0, 0)])
    child_cell = np.arange(2 * L * L) // 2
    PN = (NB[child_cell][:, :, None] * 2 + np.arange(2)).reshape(2 * L * L, -1)
    return NB, half, PN


def random_bundles(rng, shape, F, K):
    r = rng.random(shape + (F,), dtype=np.float32)
    idx = np.argpartition(r, K - 1, axis=-1)[..., :K]
    return (np.int64(1) << idx).sum(axis=-1)


def inherit(A, B, wa, wb, leak, T, rng):
    """부모 A, B (W, N) → 자녀 둘 (W, N, 2). wa, wb = 부모 강조의 무게(수 하나 또는 (W, N, 2))."""
    bA = T.BITS[A][:, :, None, :]
    bB = T.BITS[B][:, :, None, :]
    w = bA * np.asarray(wa, dtype=np.float64)[..., None] + bB * np.asarray(wb, dtype=np.float64)[..., None]
    w = np.broadcast_to(w, A.shape + (2, T.F)).copy()
    w[w == 0] = leak
    with np.errstate(divide="ignore"):
        key = np.log(w) - np.log(-np.log(1.0 - rng.random(w.shape)))
    idx = np.argpartition(-key, T.K - 1, axis=-1)[..., :T.K]
    return (np.int64(1) << idx).sum(axis=-1)


def marry_local(c1, c2, l1, l2, m, bonus, T, NB, rng, max_steal=300):
    """혼인 (나). 돌려주는 것: src (W, N) = 각 집에 들어오는 아이가 자란 집, far (W,) = 거리 3 밖으로 밀려난 혼인의 몫.

    1단계: 남는 아이가 이웃 48집을 무작위 순서로 한 집씩 보며, 짝 없는 '됨' 상대에게 청한다.
    2단계: 같은 순서로 다시 돌며 '됨'을 묻지 않는다.
    3단계: 그래도 짝이 없는 사람(이웃의 떠나는 아이가 모두 짝이 있음)은 이웃 48명을 다시 보고
           짝 없는 '됨' > 짝 없는 아무나 > 짝 있는 '됨' > 짝 있는 아무나 순서로 한 명을 고른다(같은 급에서는 무작위).
           고른 상대가 짝이 있으면 그 짝을 빼앗는다. 빼앗긴 사람은 같은 방법으로 다시 찾는다.
           모두 짝이 생길 때까지 되풀이한다(이렇게 해야 모든 혼인이 거리 3 이내가 된다).
           max_steal번 안에 못 끝나면 남은 사람은 나라 전체에서 무작위로 짝짓는다.
    """
    W, N = c1.shape
    nn = NB.shape[1]
    tot = W * N
    order = rng.permuted(np.tile(np.arange(nn, dtype=np.int64), (tot, 1)), axis=1)
    c1f, c2f = c1.ravel(), c2.ravel()
    if bonus:
        l1f, l2f = l1.ravel(), l2.ravel()
    base = np.repeat(np.arange(W) * N, N)
    cell = np.tile(np.arange(N), W)
    src = np.full(tot, -1, dtype=np.int64)      # 남는 아이 → 짝(떠나는 아이)
    dst = np.full(tot, -1, dtype=np.int64)      # 떠나는 아이 → 짝(남는 아이)
    taken = np.zeros(tot, dtype=bool)
    winbuf = np.full(tot, -1, dtype=np.int64)
    un = np.arange(tot)
    for phase in (0, 1):
        for r in range(nn):
            if un.size == 0:
                break
            cand = base[un] + NB[cell[un], order[un, r]]
            ok = ~taken[cand]
            if phase == 0 and m > 0:
                ov = T.POP[c1f[un] & c2f[cand]]
                if bonus:
                    ov = ov + (l1f[un] == l2f[cand])
                ok &= ov >= m
            p, q = un[ok], cand[ok]
            if p.size == 0:
                continue
            sh = rng.permutation(p.size)
            winbuf[q[sh]] = p[sh]            # 같은 아이에게 여럿이 청하면 마지막에 적힌 한 명(무작위 순서)
            won = winbuf[q] == p
            src[p[won]] = q[won]
            dst[q[won]] = p[won]
            taken[q[won]] = True
            un = un[src[un] < 0]
    it = 0
    while un.size and it < max_steal:
        it += 1
        nbr = base[un][:, None] + NB[cell[un]]                # (짝 없는 사람 수, 48)
        free = ~taken[nbr]
        score = 2.0 * free + rng.random(nbr.shape)
        if m > 0:
            ov = T.POP[c1f[un][:, None] & c2f[nbr]]
            if bonus:
                ov = ov + (l1f[un][:, None] == l2f[nbr])
            score += ov >= m
        j = score.argmax(axis=1)
        ar = np.arange(un.size)
        q = nbr[ar, j]
        sh = rng.permutation(un.size)
        winbuf[q[sh]] = un[sh]
        won = winbuf[q] == un
        pw, qw = un[won], q[won]
        victims = dst[qw[~free[ar, j][won]]]
        src[victims] = -1
        src[pw] = qw
        dst[qw] = pw
        taken[qw] = True
        un = np.concatenate([un[~won], victims])
    far = np.zeros(W)
    if un.size:
        un.sort()
        free = np.nonzero(~taken)[0]
        o = np.lexsort((rng.random(free.size), free // N))
        src[un] = free[o]
        far = np.bincount(un // N, minlength=W) / N
    return (src - base).reshape(W, N), far


def measure_state(A, B, LA, LB, T, NB, half, full=True):
    """어른(부부들)의 모습을 잰다. 돌려주는 값은 모두 세계마다 하나((W,) 또는 (W, F))."""
    W, N = A.shape
    K, F = T.K, T.F
    P = 2 * N
    den = P * (P - 1.0)
    people = np.concatenate([A, B], axis=1)
    Mv = len(T.valid)
    wi = np.arange(W)[:, None]
    n = np.bincount((wi * Mv + T.IDX[people]).ravel(), minlength=W * Mv).reshape(W, Mv).astype(np.float64)
    out = {}
    out["rej1_nat"] = ((n @ T.R1) * n).sum(axis=1) / den
    out["rej2_nat"] = (((n @ T.R2) * n).sum(axis=1) - P * (K < 2)) / den
    out["ov_nat"] = (((n @ T.OV) * n).sum(axis=1) - P * K) / den
    share = n / P
    out["n_bundle"] = (share >= 0.01).sum(axis=1).astype(np.float64)
    out["btop"] = share.max(axis=1)
    out["b_eff"] = 1.0 / (share ** 2).sum(axis=1)
    v = (n @ T.VBITS) / P                                               # (W, F) 덕목별 강조 비율
    out["vshare"] = v
    out["vsorted"] = -np.sort(-v, axis=1)
    out["vtop"] = v.max(axis=1)
    out["vtop_id"] = v.argmax(axis=1).astype(np.float64)
    topk = np.argpartition(-v, K - 1, axis=1)[:, :K]
    out["topk_id"] = (np.int64(1) << topk).sum(axis=1).astype(np.float64)   # 가장 강조되는 K가지의 묶음(비트)
    out["topk_in"] = np.zeros((W, F))
    np.put_along_axis(out["topk_in"], topk, 1.0, axis=1)                    # 덕목마다 상위 K 안에 들었는가
    out["btop_id"] = T.valid[share.argmax(axis=1)].astype(np.float64)       # 가장 흔한 묶음(비트)
    out["v_gone"] = (v < 0.02).sum(axis=1).astype(np.float64)
    ovs = T.POP[A & B]
    out["rej1_sp"] = (ovs < 1).mean(axis=1)
    out["rej2_sp"] = (ovs < 2).mean(axis=1)
    out["ov_sp"] = ovs.mean(axis=1)

    lab = LA is not None and full
    An, Bn = A[:, NB[:, half]], B[:, NB[:, half]]                       # (W, N, 24)
    if lab:
        LAn, LBn = LA[:, NB[:, half]], LB[:, NB[:, half]]
    cnt = 4.0 * N * len(half)
    s = np.zeros(W)
    z1 = np.zeros(W)
    z2 = np.zeros(W)
    cs = np.zeros(W)
    ss = np.zeros(W)
    z1s = np.zeros(W)
    z2s = np.zeros(W)
    for X, LX in ((A, LA), (B, LB)):
        for Yn, LYn in ((An, LAn if lab else None), (Bn, LBn if lab else None)):
            ov = T.POP[X[:, :, None] & Yn]
            s += ov.sum(axis=(1, 2))
            r1 = ov < 1
            r2 = ov < 2
            z1 += r1.sum(axis=(1, 2))
            z2 += r2.sum(axis=(1, 2))
            if lab:
                same = LX[:, :, None] == LYn
                cs += same.sum(axis=(1, 2))
                ss += (ov * same).sum(axis=(1, 2))
                z1s += (r1 & same).sum(axis=(1, 2))
                z2s += (r2 & same).sum(axis=(1, 2))
    out["ov_nb"] = s / cnt
    out["rej1_nb"] = z1 / cnt
    out["rej2_nb"] = z2 / cnt

    if lab:
        with np.errstate(invalid="ignore", divide="ignore"):
            cd = cnt - cs
            out["nb_same_frac"] = cs / cnt
            out["ov_nb_same"] = ss / cs
            out["ov_nb_diff"] = (s - ss) / cd
            out["rej1_nb_same"] = z1s / cs
            out["rej1_nb_diff"] = (z1 - z1s) / cd
            out["rej2_nb_same"] = z2s / cs
            out["rej2_nb_diff"] = (z2 - z2s) / cd
            labs = np.concatenate([LA, LB], axis=1)
            idx = T.IDX[people]
            n1 = np.bincount((wi * Mv + idx).ravel(), weights=labs.ravel().astype(np.float64),
                             minlength=W * Mv).reshape(W, Mv)
            n0 = n - n1
            P1 = n1.sum(axis=1)
            P0 = P - P1
            dsame = P0 * (P0 - 1) + P1 * (P1 - 1)
            ddiff = 2 * P0 * P1
            out["label_A"] = P0 / P
            out["label_minor"] = np.minimum(P0, P1) / P
            out["nat_same_frac"] = dsame / den
            for name, G, self_term in (("ov", T.OV, float(K)), ("rej1", T.R1, 0.0), ("rej2", T.R2, float(K < 2))):
                g0 = n0 @ G
                same_num = (g0 * n0).sum(axis=1) + ((n1 @ G) * n1).sum(axis=1) - P * self_term
                diff_num = 2 * (g0 * n1).sum(axis=1)
                out[name + "_nat_same"] = same_num / dsame
                out[name + "_nat_diff"] = diff_num / ddiff
            out["couple_same"] = (LA == LB).mean(axis=1)
    return out


SERIES = ("rej1_nat", "rej2_nat", "rej1_nb", "rej2_nb", "vtop", "vtop_id", "btop", "topk_id", "btop_id")


def simulate(L=20, F=8, K=3, m=1, mu=0.01, marriage="가", label=0, gens=200, runs=40, seed=0,
             checkpoints=(25, 50, 100, 200), leak=0.05, rounds=20, p_flip=0.1, series_from=101,
             init_seed=20261223, keep_maps=0, start="무작위", yard="처음"):
    """세계 runs개를 한꺼번에 gens세대 돌린다.

    돌려주는 것: dict
      cps      잰 세대들(0 = 처음 무작위 판)
      state    {이름: (잰 세대 수, runs[, F])} 어른의 모습
      flow     {이름: (gens + 1, runs)} 세대마다의 흐름(0번은 빈칸): 벽에 막힌 만남, 세대 차이, 혼인,
               쏠림의 기울기(amp_*: 물려받기와 또래 배우기에서 많이 강조되는 덕목이 더 늘어나는 정도)
      series   {이름: (gens - series_from + 1, runs)} 뒤쪽 세대를 매번 잰 것
      maps     {잰 세대: 판 몇 개(남은 쪽 어른의 묶음, 딱지)}
    """
    T = Tables(F, K)
    NB, half, PN = neighbor_tables(L)
    N = L * L
    W = runs
    rng0 = np.random.default_rng([init_seed, L, F, K])
    rng = np.random.default_rng([init_seed, seed])
    A = random_bundles(rng0, (W, N), F, K)
    B = random_bundles(rng0, (W, N), F, K)
    LA0 = (rng0.random((W, N)) < 0.5).astype(np.int8)
    LB0 = (rng0.random((W, N)) < 0.5).astype(np.int8)
    if yard not in ("처음", "지금"):
        raise ValueError(yard)
    if start == "같음":
        A = np.repeat(A[:, :1], N, axis=1)
        B = A.copy()
    elif start != "무작위":
        raise ValueError(start)
    if label in (5, 6):
        LA0 = np.zeros((W, N), dtype=np.int8)
        LB0 = np.ones((W, N), dtype=np.int8)
    LA, LB = (LA0, LB0) if label else (None, None)
    bonus_marry = label in (1, 2)
    rows = np.arange(2 * N)[None, :]

    cps = [0] + list(checkpoints)
    state = {}
    flow_names = ["blocked", "changed", "gap1_any", "gap2_any", "gap1_both", "gap2_both",
                  "birth1_any", "birth2_any", "mar_ok", "mar_far",
                  "amp_birth_num", "amp_birth_den", "amp_peer_num", "amp_peer_den"]
    if label:
        flow_names += ["blocked_same", "blocked_diff", "met_same", "relabel"]
    flow = {k: np.full((gens + 1, W), np.nan) for k in flow_names}
    series = {k: np.full((gens - series_from + 1, W), np.nan) for k in SERIES}

    def vshare(X):
        """덕목마다 강조하는 사람의 비율 (W, F). X는 (W, 사람 수)."""
        return T.BITS[X].mean(axis=1)

    def put_state(i, st):
        for k, val in st.items():
            if k not in state:
                state[k] = np.full((len(cps),) + val.shape, np.nan)
            state[k][i] = val

    maps = {}

    def put_map(g):
        if keep_maps:
            maps[g] = dict(A=A[:keep_maps].reshape(-1, L, L).copy(),
                           LA=None if LA is None else LA[:keep_maps].reshape(-1, L, L).copy())

    put_state(0, measure_state(A, B, LA, LB, T, NB, half))
    put_map(0)

    for g in range(1, gens + 1):
        # ---- 물려받기
        if label in (3, 4):
            Lc = (rng.random((W, N, 2)) < 0.5).astype(np.int8)
        elif label in (5, 6):
            Lc = np.broadcast_to(np.arange(2, dtype=np.int8), (W, N, 2)).copy()   # 남는 아이 A(0), 떠나는 아이 B(1)
        elif label in (1, 2):
            pick = rng.random((W, N, 2)) < 0.5
            Lc = np.where(pick, LA[:, :, None], LB[:, :, None]).astype(np.int8)
        else:
            Lc = None
        if label in (4, 6):
            diffp = (LA != LB)[:, :, None]
            wa = np.where(diffp, np.where(LA[:, :, None] == Lc, 2.0, 0.5), 1.0)
            wb = np.where(diffp, np.where(LB[:, :, None] == Lc, 2.0, 0.5), 1.0)
        else:
            wa = wb = 1.0
        C = inherit(A, B, wa, wb, leak, T, rng)                          # (W, N, 2)
        if mu > 0:
            mut = rng.random(C.shape) < mu
            drop = T.NTH[C, rng.integers(0, K, C.shape)]
            add = T.NTH[T.FULL & ~C, rng.integers(0, F - K, C.shape)]
            C = np.where(mut, (C ^ drop) | add, C)
        C = C.reshape(W, 2 * N)
        Y = C.copy()                                                     # 잣대: 집에서 받은 처음 강조
        v_par = vshare(np.concatenate([A, B], axis=1))
        v_born = vshare(Y)
        if label:
            Lc = Lc.reshape(W, 2 * N)
            Lbirth = Lc.copy()

        # ---- 또래에게 배우기
        n_learn = np.zeros(W)
        n_block = np.zeros(W)
        n_change = np.zeros(W)
        n_same = np.zeros(W)
        n_block_same = np.zeros(W)
        for _ in range(rounds):
            learn = rng.random((W, 2 * N), dtype=np.float32) < 0.5
            pidx = PN[rows, rng.integers(0, PN.shape[1], (W, 2 * N))]
            pm = np.take_along_axis(C, pidx, axis=1)
            if label:
                pl = np.take_along_axis(Lc, pidx, axis=1)
                same = pl == Lc
            if m > 0:
                ov = T.POP[(Y if yard == "처음" else C) & pm]
                if label:
                    ov = ov + same
                okay = ov >= m
                acc = learn & okay
            else:
                acc = learn
            mine = C & ~pm
            theirs = pm & ~C
            nd = T.POP[mine]
            k1 = (rng.random((W, 2 * N)) * nd).astype(np.int64)
            k2 = (rng.random((W, 2 * N)) * nd).astype(np.int64)
            newC = np.where(acc, (C ^ T.NTH[mine, k1]) | T.NTH[theirs, k2], C)
            n_learn += learn.sum(axis=1)
            n_block += (learn & ~acc).sum(axis=1)
            n_change += (acc & (nd > 0)).sum(axis=1)
            if label:
                ls = learn & same
                n_same += ls.sum(axis=1)
                n_block_same += (ls & ~acc).sum(axis=1)
                if label == 2:
                    flip = acc & (rng.random((W, 2 * N), dtype=np.float32) < p_flip)
                    Lc = np.where(flip, pl, Lc)
            C = newC
        assert (T.POP[C] == K).all(), "강조가 K가지가 아닌 사람이 생겼다"
        # 많이 강조되는 덕목이 더 늘어나는가: (늘어난 양)을 (평균보다 많은 정도)에 대어 본 기울기의 분자와 분모
        v_grown = vshare(C)
        dev = v_par - K / F
        flow["amp_birth_num"][g] = ((v_born - v_par) * dev).sum(axis=1)
        flow["amp_birth_den"][g] = (dev * dev).sum(axis=1)
        dev = v_born - K / F
        flow["amp_peer_num"][g] = ((v_grown - v_born) * dev).sum(axis=1)
        flow["amp_peer_den"][g] = (dev * dev).sum(axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            flow["blocked"][g] = n_block / n_learn
            flow["changed"][g] = n_change / n_learn
            if label:
                flow["blocked_same"][g] = n_block_same / n_same
                flow["blocked_diff"][g] = (n_block - n_block_same) / (n_learn - n_same)
                flow["met_same"][g] = n_same / n_learn
                flow["relabel"][g] = (Lc != Lbirth).mean(axis=1)

        # ---- 세대 차이: 어른이 된 자녀와 부모
        C3 = C.reshape(W, N, 2)
        Y3 = Y.reshape(W, N, 2)
        for nm, kid in (("gap", C3), ("birth", Y3)):
            oa = T.POP[kid & A[:, :, None]]
            ob = T.POP[kid & B[:, :, None]]
            flow[nm + "1_any"][g] = ((oa < 1) | (ob < 1)).mean(axis=(1, 2))
            flow[nm + "2_any"][g] = ((oa < 2) | (ob < 2)).mean(axis=(1, 2))
            if nm == "gap":
                flow["gap1_both"][g] = ((oa < 1) & (ob < 1)).mean(axis=(1, 2))
                flow["gap2_both"][g] = ((oa < 2) & (ob < 2)).mean(axis=(1, 2))

        # ---- 혼인: 첫째(0번)는 남고 둘째(1번)는 떠난다
        c1, c2 = C3[:, :, 0], C3[:, :, 1]
        if label:
            L3 = Lc.reshape(W, N, 2)
            l1, l2 = L3[:, :, 0], L3[:, :, 1]
        else:
            l1 = l2 = None
        if marriage == "가":
            src = rng.permuted(np.tile(np.arange(N), (W, 1)), axis=1)
        elif marriage == "나":
            src, flow["mar_far"][g] = marry_local(c1, c2, l1, l2, m, bonus_marry, T, NB, rng)
        else:
            raise ValueError(marriage)
        A = c1
        B = np.take_along_axis(c2, src, axis=1)
        if label:
            LA = l1
            LB = np.take_along_axis(l2, src, axis=1)
        ovm = T.POP[A & B]
        if bonus_marry:
            ovm = ovm + (LA == LB)
        flow["mar_ok"][g] = (ovm >= m).mean(axis=1)         # 맺어진 부부가 (혼인의 잣대로) 서로 '됨'인 몫

        # ---- 재기
        if g in cps:
            put_state(cps.index(g), measure_state(A, B, LA, LB, T, NB, half))
            put_map(g)
        if g >= series_from:
            if g in cps:
                st = {k: state[k][cps.index(g)] for k in SERIES}
            else:
                st = measure_state(A, B, None, None, T, NB, half, full=False)
            for k in SERIES:
                series[k][g - series_from] = st[k]

    out = dict(cps=np.array(cps), state=state, flow=flow, series=series,
               params=dict(L=L, F=F, K=K, m=m, mu=mu, marriage=marriage, label=label, gens=gens,
                           runs=runs, seed=seed, leak=leak, rounds=rounds, start=start, yard=yard))
    if keep_maps:
        out["maps"] = maps
    return out
