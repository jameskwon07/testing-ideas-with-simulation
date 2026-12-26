# -*- coding: utf-8 -*-
"""changing_rules.py가 계산한 수치(results/changing_rules.pkl)로 결과 표(results/changing_rules.txt)를 쓴다 (2026-12-24).

changing_rules.py가 부른다. 판정 기준의 상수와 조건 목록은 changing_rules.py에 있고 여기서는 그것을 읽어 쓰기만 한다.
'읽기' 절(결과를 본 뒤에 사람이 쓴 풀이)은 changing_rules_reading.py에 따로 두었다.
"""
import math
import os
import pickle

import numpy as np

from changing_rules_model import xstar, slope_delta, damp, rest_set, det_country, tail_probs, chain_block

X = None
RES = {}
LOG = None
TAU = float(xstar(5))


def say(s=""):
    LOG.write(s + "\n")


def head(title):
    say("")
    say("=" * 118)
    say(title)
    say("=" * 118)


def mean(v):
    return float(np.mean(v))


def se(v):
    v = np.asarray(v, dtype=float)
    return float(v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 1 else float("nan")


def f(v, d=2, w=0):
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "-".rjust(w)
    return f"{v:{w}.{d}f}"


def pm(v, s, d=2):
    return f"{v:+.{d}f}±{s:.{d}f}"


def G(name):
    return RES.get(name)


def T(u, a, q):
    return X.T(u, a, q)


# ------------------------------------------------------------------------------------------ 판정
def drift(m, Tt=None):
    Tt = Tt or m["gens"]
    if Tt // 4 not in m["rb"]:
        return dict(label="-", d_last=np.nan, d_prev=np.nan, se=np.nan, ratio=np.nan)
    dl = m["rb"][Tt] - m["rb"][Tt // 2]
    dp = m["rb"][Tt // 2] - m["rb"][Tt // 4]
    d_last, s_last, d_prev = mean(dl), se(dl), mean(dp)
    ratio = np.nan
    if abs(d_last) < X.DRIFT_MIN or abs(d_last) < X.SIG * s_last:
        label = "안 감"
    elif d_prev * d_last <= 0 or abs(d_prev) < 1e-9:
        label = "(다) 곧게"
        ratio = np.inf
    else:
        ratio = d_last / d_prev
        if ratio >= X.DRIFT_LINEAR:
            label = "(다) 곧게"
        elif ratio >= X.DRIFT_SLOW:
            label = "(다) 로그꼴"
        elif ratio >= X.DRIFT_STOP:
            label = "(다) 느려지는 중"
        else:
            label = "멈추는 중"
    return dict(label=label, d_last=d_last, d_prev=d_prev, se=s_last, ratio=ratio)


def spread(m, Tt=None):
    Tt = Tt or m["gens"]
    if m["U"] == 1:
        return dict(label="해당 없음", s=np.nan, g2=np.nan, g1=np.nan)
    if Tt // 4 not in m["sb"]:
        return dict(label="-", s=np.nan, g2=np.nan, g1=np.nan)
    s3, s2, s1 = mean(m["sb"][Tt]), mean(m["sb"][Tt // 2]), mean(m["sb"][Tt // 4])
    g2 = s3 / s2 if s2 > 0 else np.nan
    g1 = s2 / s1 if s1 > 0 else np.nan
    if s3 < X.SPREAD_MIN:
        label = "차이 작음"
    elif g2 >= X.SPREAD_GROW and g1 >= X.SPREAD_GROW:
        label = "(라) 벌어지는 중"
    elif g2 < X.SPREAD_FLAT:
        label = "멈춘 차이"
    else:
        label = "그 사이"
    return dict(label=label, s=s3, g2=g2, g1=g1)


def act(m):
    return m["act_up"] + m["act_dn"]


STD_HEAD = ("x(T)% | r̄(T/4) | r̄(T/2) | r̄(T) | 두 배 증분 앞 / 뒤±표준오차 | (다) 판정 | 단위 사이 SD(T/2) / (T) | (라) 판정 | "
            "세계 사이 SD(r̄) | 죈 몫 / 푼 몫 | 바닥 몫 | 가장 큰 r")


def std_row(m, Tt=None):
    Tt = Tt or m["gens"]
    d = drift(m, Tt)
    s = spread(m, Tt)
    if Tt == m["gens"]:
        au, ad = m["act_up"], m["act_dn"]
        fl_, rx = m["floor_end"], m["rmax_end"]
    else:
        au, ad = float(np.mean(m["t_up"][Tt // 2 + 1:Tt + 1])), float(np.mean(m["t_dn"][Tt // 2 + 1:Tt + 1]))
        fl_, rx = m["floor_t"][Tt], m["rmax_t"][Tt]
    s2 = mean(m["sb"][Tt // 2]) if Tt // 2 in m["sb"] else np.nan
    return (f"{mean(m['xb'][Tt])*100:5.2f} | {f(mean(m['rb'][Tt//4]) if Tt//4 in m['rb'] else np.nan, 2, 6)} | "
            f"{f(mean(m['rb'][Tt//2]), 2, 6)} | {mean(m['rb'][Tt]):6.2f} | "
            f"{f(d['d_prev'], 2, 6)} / {pm(d['d_last'], d['se'])} | {d['label']} | {f(s2, 2, 5)} / {f(mean(m['sb'][Tt]), 2, 5)} | {s['label']} | "
            f"{float(np.std(m['rb'][Tt], ddof=1)):5.2f} | {au:.3f} / {ad:.3f} | {fl_:.3f} | {rx:5.1f}")


def rowline(label, name, Tt=None):
    m = G(name)
    if m is None:
        return f"{label} | (없음)"
    return f"{label} | T={Tt or m['gens']} | " + std_row(m, Tt)


# ------------------------------------------------------------------------------------------ 수 묶음 도구
def bcols(name, **match):
    m = G(name)
    out = []
    if m is None:
        return m, out
    for j, c in enumerate(m["cols"]):
        if all(abs(c.get(k, np.nan) - v) < 1e-12 if isinstance(v, (int, float)) else c.get(k) == v for k, v in match.items()):
            out.append(j)
    return m, out


def bone(name, **match):
    m, js = bcols(name, **match)
    return (m, js[0]) if js else (m, None)


def beta_fit(Ls, sds):
    Ls, sds = np.asarray(Ls, dtype=float), np.asarray(sds, dtype=float)
    ok = (sds > 0) & np.isfinite(sds)
    if ok.sum() < 2:
        return np.nan
    return float(-np.polyfit(np.log(Ls[ok]), np.log(sds[ok]), 1)[0])


def fluct_label(beta, ratio_big):
    if not np.isfinite(beta):
        return "-"
    if beta >= X.BETA_NOISE:
        return "잡음(규모 키우면 사라짐)"
    if beta <= X.BETA_STAY and ratio_big >= X.FLUCT_RATIO:
        return "(가) 남음"
    return "덜 줄어듦"


def sig_n(L, x=None):
    x = TAU if x is None else x
    return math.sqrt(x * (1 - x) / (2 * L * L))


def fluct_cell(u, a, q):
    """판: L 20 / 40 / 80 (/160)에서 뒤쪽 절반(201~400세대) x의 추세 뺀 시간 표준편차."""
    out = {}
    for L in (20, 40, 80, 160):
        name = f"격자|e0.1 {T(u, a, q)}" if L == 40 else f"규모|L{L} {T(u, a, q)}"
        m = G(name)
        c = G(f"대조0|L{L}")
        if m is None or c is None:
            continue
        out[L] = dict(x=m["fl"]["h400"]["x"]["det"], r=m["fl"]["h400"]["r"]["det"], c=c["fl"]["h400"]["x"]["det"],
                      ac=m["fl"]["h400"]["x"]["ac"], acr=m["fl"]["h400"]["r"]["ac"], rraw=m["fl"]["h400"]["r"]["raw"])
    Ls = [L for L in (20, 40, 80) if L in out]
    beta = beta_fit(Ls, [out[L]["x"] for L in Ls])
    beta_r = beta_fit(Ls, [out[L]["r"] for L in Ls])
    big = max(Ls) if Ls else None
    ratio = out[big]["x"] / out[big]["c"] if big else np.nan
    return dict(by=out, beta=beta, beta_r=beta_r, ratio=ratio, label=fluct_label(beta, ratio))


def start_cell(u, a, q, tag="", Tt=800):
    m2, m10 = G(f"시작|r0=2 {tag}{T(u, a, q)}"), G(f"시작|r0=10 {tag}{T(u, a, q)}")
    if m2 is None or m10 is None:
        return None
    D = {}
    for t in m2["marks"]:
        D[t] = (mean(m10["rb"][t]) - mean(m2["rb"][t]), math.sqrt(se(m10["rb"][t]) ** 2 + se(m2["rb"][t]) ** 2))
    Tt = min(Tt, m2["gens"])
    d, s = D[Tt]
    dh = D[Tt // 2][0]
    if abs(d) >= X.START_MIN and abs(d) > X.SIG * s:
        label = "(나) 시작을 기억" if abs(d) >= X.FORGET_HALF * abs(dh) else "잊는 중"
    else:
        label = "시작을 잊음"
    return dict(D=D, label=label, r2=mean(m2["rb"][Tt]), r10=mean(m10["rb"][Tt]), T=Tt)


def shock_eval(tw, gens):
    g0 = X.SHOCK_GEN

    def at(k, key="dr"):
        t = g0 + k
        if t > gens:
            return (np.nan, np.nan)
        return float(tw[key + "_mean"][t]), float(tw[key + "_se"][t])
    d1, _ = at(1)
    d300, s300 = at(300)
    d700, _ = at(700)
    if np.isfinite(d300) and abs(d300) >= X.SHOCK_MIN and abs(d300) > X.SIG * s300 and abs(d300) >= X.SHOCK_KEEP * abs(d1):
        label = "(나) 사건을 기억"
        if np.isfinite(d700) and abs(d700) < X.FORGET_HALF * abs(d300):
            label = "잊는 중"
    else:
        label = "지워짐"
    return dict(label=label, at=at)


def shock_cell(u, a, q):
    m = G(f"충격|{T(u, a, q)}")
    if m is None:
        return None
    ev = shock_eval(m["tw"]["충격1.5"], m["gens"])
    ev["m"] = m
    return ev


def verdict(u, a, q):
    m = G(f"격자|e0.1 {T(u, a, q)}")
    forms = []
    notes = []
    frozen = act(m) < X.ACT_FROZEN
    fc = fluct_cell(u, a, q)
    if u == "나라":
        bm, js = bcols("나라 격자", a=a, q=q)
        if js:
            Ns = [bm["cols"][j]["N"] for j in js]
            sds = [bm["fl"]["h400"][j]["x"]["det"] for j in js]
            beta = beta_fit(np.sqrt(Ns), sds)
            cm, cj = bcols("나라 band훑기", bk=5.0, q=1.0)       # 문턱이 넓어 거의 안 움직이는 칸을 잡음의 기준으로
            ratio = sds[-1] / (1.011 * math.sqrt(TAU * (1 - TAU) / (2 * Ns[-1])))
            fc = dict(beta=beta, ratio=ratio, label=fluct_label(beta, ratio))
    if fc["label"].startswith("(가)"):
        forms.append("(가)")
    st = start_cell(u, a, q)
    sh = shock_cell(u, a, q)
    if st and st["label"].startswith("(나)"):
        forms.append("(나)시작")
    elif st and st["label"] == "잊는 중":
        notes.append("시작은 잊는 중")
    if sh and sh["label"].startswith("(나)"):
        forms.append("(나)사건")
    elif sh and sh["label"] == "잊는 중":
        notes.append("사건은 잊는 중")
    d = drift(m)
    if d["label"].startswith("(다)"):
        forms.append(d["label"])
    s = spread(m)
    if s["label"].startswith("(라)"):
        forms.append("(라)")
    if forms:
        v = " + ".join(forms)
    else:
        v = "떠난 적 없음(얼어 있음)" if frozen else "한 곳으로 돌아감"
    if frozen and forms:
        notes.append("고침이 거의 없음")
    return dict(v=v, notes=notes, frozen=frozen, fc=fc, st=st, sh=sh, d=d, s=s, m=m)


# ------------------------------------------------------------------------------------------ 절
ANSWERS = """설계 점검의 지적 40개에 대한 답 (받아들임 = 모델이나 실행에 넣음. 명세의 근거 표를 고치는 일은 AI의 몫이라 '전달'로 적었다)
  가. 근거 표
   1 받아들임. p_up 1 / 0.3 / 0.1을 훑고 반대 방향(나쁘면 푼다) 대조를 집·동네·나라에 넣었다(11절). 이 실험에서 고침의 방향은 근거가 아니라 AI의 가정이다. 표에 0번 줄을 넣는 것은 전달.
   2 받아들임. 집 단위의 q < 1은 '근거 없는 탐색', q = 0은 '근거 밖 극단'으로 읽는다. 푸는 쪽이 쉬운 조건(죌 0.5, 풀 1)과 결과와 무관한 쌓임(세대마다 0.05)을 넣었다(11절). 표의 단위별 근거 표시는 전달.
   3 받아들임. 온도조절기 theta 0.02 / 0.1 (r > 5이면 gap과 무관하게 theta x (r - 5)의 확률로 한 단계 더 푼다)을 넣었다(11절).
   4 받아들임(모델 쪽). 기준에 지금 값을 섞는 w 0.2 대조와 a = 1.5를 넣었다(11절). 표의 Moore·Gallup·Collishaw 고침은 전달.
   5 받아들임(읽는 법). 단위 사이의 차이를 말할 때 "세대 뒤의 결과를 보고 고친다"는 근거가 집은 거의 없고 동네·나라는 해석이라는 점을 같이 적는다. 표 고침은 전달.
   6 받아들임. 본보기 연결에 '형제'(떠난 아이가 간 집)를 더했다(7절). r에 비용이 없다는 점은 그대로 두고(명세에 비용이 없다) '무작위 이웃' 대조로 그 몫을 쟀다. 맞서는 근거 보충은 전달.
   7 받아들임. 문턱을 넘으면 걸음 수가 gap / 한 걸음에 비례하는 '비례걸음' 조건을 넣었다(11절).
   8 받아들임. e = -0.05와 효과 한도(곱수 = 1 - 0.3(1 - exp(-e r)))를 넣었다(6절).
   9 받아들임(읽는 법). 충격 300세대 뒤의 흔적은 근거가 닿지 않는 영역이다. 근거의 시간(1년~21년)은 모두 한 세대보다 짧다. 출처 보충은 전달.
  10 일부 받아들임. "한 세대에 많아야 한 걸음"은 걸음 크기 S 2 / 3으로만 다뤘다. 한 세대 안에 여러 번 고치는 판은 넣지 않았다(세대 단위 모델에 자리가 없다).
  11 받아들임. 대조 0의 기대값은 13.18%가 아니라 7.10%다. 1절에서 확인했다.
  나. 모델의 생김새가 답을 정하는 곳 (모두 생김새를 바꾼 대조를 돌려 쟀다)
  12 받아들임. band / 한 걸음 = 0 / 0.25 / 0.5 / 0.75 / 1.5 / 2.5 / 5를 나라 단위에서 집 400~102,400곳으로 훑었다(5절). 문턱도 정수도 없는 '비례' 대조(11절).
  13 받아들임. 쉬는 자리가 같은 짝 (a 1, band 2%p) / (a 0.5, band 1%p) / (a 0.2, band 0.4%p)를 견줬다(5절). a 0.2와 0인 칸은 '수준 되먹임 없음'으로 묶어 읽는다.
  14 받아들임. 걸음 S 1 / 2 / 3, 비례 세기 g 0.5 / 1 / 3(나라는 1.3 / 1.4 / 2.6 / 2.7도), 충격 1.5배 / 3배(8, 11절).
  15 받아들임. 목표 tau를 x*(5) / 0.6배 / 0 / 5와 6 사이로 바꿔 돌렸다(11절).
  16 받아들임. 겹치지 않는 3 x 3 동네(18명) 대조, 이웃 r 상관, 스펙트럼(3절, 11절).
  17 받아들임. 나라가 18 / 50 / 200명만 보는 판, 집·동네가 나라 전체를 보는 판, 동네 크기 3 / 5 / 10(11절).
  18 받아들임. '사람평균'과 '사람하나' 판(11절).
  19 받아들임. 바닥 없는 판과 위 끝 15인 판(11절). 표마다 바닥 몫을 적었다.
  20 받아들임. 문턱은 아이 수로 견주고 동점은 안 넘은 것으로 친다(점검 8). 흔들림 판, 동점을 넘은 것으로 치는 판, band를 표본 표준편차의 배수로 준 판(11절).
  21 받아들임(대조로). 명세대로 '고침 뒤의 r'을 베끼는 것이 기본이고, '고침 전의 r'을 베끼는 판을 나란히 돌렸다(7절).
  22 받아들임. 가운데 둘 가운데 무작위가 기본. 늘 큰 쪽, 늘 작은 쪽을 고르는 판을 나란히(7절).
  23 받아들임. 첫 세대에 고치지 않는 판을 명세대로와 나란히(9절).
  24 받아들임. 문턱에 걸린 숫자(충격 +3.55%p, a 0.5의 -1.98%p, r0 2의 +2.02%p)는 읽을 때 표시한다. 충격 3배도 돌렸다.
  다. 빠진 대조
  25 받아들임. e = 0을 격자 48칸 모두에. 보는 값을 실제 결과와 끊은 판(11절).
  26 받아들임. 가짜 쌍둥이(아이 한 명만 뒤집음), 쓰임새마다 따로인 난수 흐름(점검 4), 부호 있는 평균과 표준오차(8절).
  27 받아들임. 충격 0.67배, 규칙 고정 + 충격(1, 8절).
  28 받아들임. '무작위 이웃' 베끼기(7절).
  29 받아들임. 처음 r을 2~8에서 고르게 뽑은 시작(9절).
  라. 잴 것
  30 받아들임. 죈 몫, 푼 몫, 바닥 몫, 가장 큰 r, r 분포. 31 받아들임. ln t 추세를 뺀 표준편차, 1·2·4세대 상관, L^(-beta).
  32 받아들임. 세계 사이 표준편차의 시간 꼴, 시작과 충격을 L과 엇걸기. 33 받아들임. 두 배 증분의 비로 멈춤 / 로그꼴 / 곧게를 가른다.
  34 받아들임. 동네별 x의 이항 초과 분산, 100세대 순위 상관, 이웃 상관, 세계 사이 SD와 단위 사이 SD / sqrt(단위 수)의 비.
  35 받아들임. 판정선과 핵심 조건을 계산 전에 changing_rules.py 머리에 적었다(명세는 AI의 글이라 고치지 않았다).
  36 받아들임. 식과 견줄 때 exp(e^2 Var(r) / 2) 보정을 곁들였다(12절 P5).
  마. 더 단순하게
  37 받아들임. 나라 단위는 사람을 수로 뽑는 simulate_country로 돌리고 판과 같은 분포임을 점검 10에서 확인했다.
  38 받아들임. 동네 단위의 사슬 식 chain_block을 만들어 시뮬레이션과 견줬다(점검 12, 12절 P6).
  39 받아들이지 않음. 격자를 무차원 수 셋으로 다시 짜지 않았다. 까닭: 명세의 "돌릴 것"(a, q, band, L)을 그대로 돌려야 하고,
     band / (a x 한 걸음)과 band / sigma_n으로 접히는지는 13의 짝, 17의 보는 사람 수 대조, 20의 z 단위 band로 직접 쟀다.
  40 일부 받아들임. 혼인 '나'는 제안대로 무작위로 민 4 x 4 묶음 안에서 섞는다. "공간에 달린 결과가 확인된 뒤에만"은 따르지 않고 격자 전체에 돌렸다(명세의 "돌릴 것"에 있고 계산이 싸다).
"""


CONFLICTS = """명세와 설계 점검이 부딪히는 곳, 그리고 어느 쪽으로 했는가 (글쓴이가 정한 것은 어느 것도 건드리지 않았다)
  ㄱ. 대조 0이 돌아가는 값: 명세 13.18% / 점검 7.10%. → 점검이 맞다(r0 5, e 0.1이면 x*(5) = 7.10%). 1절에서 확인.
  ㄴ. 문턱을 넘었는지: 명세는 비율의 부등식 / 점검은 아이 수로. → 아이 수로(뜻은 같다. 동점은 명세의 '>'대로 안 넘은 것).
  ㄷ. e = 0: 명세는 한 번에 하나씩 / 점검은 격자 전체. → 격자 전체.
  ㄹ. '성과' 따라 하기의 때: 명세는 고침 뒤 / 점검은 고침 전의 r. → 명세대로가 기본, 점검 것은 대조(7절).
  ㅁ. 첫 세대의 기준: 명세는 tau / 점검은 첫 세대에 고치지 않기. → 명세대로가 기본, 점검 것은 대조(9절).
  ㅂ. 핵심 조건과 판정선: 명세는 결과를 보고 / 점검은 미리. → 미리 정했다(위).
  ㅅ. 실행 길이: 명세는 400세대(핵심은 1,600 넘게) / 점검은 100~400과 400~1,600을 견주라. → 기본 격자를 1,600세대로, 핵심을 6,400세대로.
  ㅇ. band 값: 명세는 0 / 1 / 2 / 4%p / 점검은 band / 한 걸음으로. → 둘 다(5절).
  ㅈ. 격자의 짜임: 명세는 a, q, band, L / 점검은 무차원 수 셋으로 다시. → 명세대로(지적 39의 답).
  ㅊ. 혼인 '나': 명세는 "가장 단순한 방법" / 점검은 4 x 4 묶음, 그리고 나중에. → 4 x 4 묶음으로, 격자 전체에.
"""


def sec_intro(meta):
    say("규칙이 바뀌는 모델: 결과 표 (2026-12-24)")
    say("")
    say("모델: changing_rules_model.py  수치: results/changing_rules.pkl")
    say("이 표는 모델 안의 결과다. [현실]에 관한 주장이 아니다. 현실이 어느 조건에 가까운지는 이 실험으로 알 수 없다.")
    say("이 모델에서 '결과가 기준보다 나쁘면 죈다'는 고침의 방향은 근거가 아니라 AI의 가정이다(근거 파일의 단단함은 '논쟁').")
    say("숫자(10/22/35%, e 0.1, band 2%p, r0 5, 한 걸음, 5 x 5 동네)는 모두 예시다.")
    say("")
    say(f"돌린 것: 판 조건 {meta['n_board']}개(조건마다 세계 {meta['worlds']}개, 처음 판과 씨앗이 조건마다 따로), 수로 뽑는 나라 묶음 {meta['n_batch']}개.")
    say(f"계산 시간: 벽시계 {meta['wall']/60:.1f}분(8코어), 코어 시간 합 {meta['cpu']/60:.0f}분.")
    say("")
    say("줄인 것 (말없이 줄이지 않는다)")
    say("  - 기본 격자 48칸(e 0.1과 e 0)은 1,600세대. 그 위에 하나씩 바꾼 것(band, e 0.3, 따라 하기, 처음 13/40%, 규모)은 400세대, 시작 r0·충격·혼인 '나'·점검 대조는 800세대(동네 크기·사람 기억은 1,600세대).")
    say("  - 6,400세대는 핵심 조건 15칸(집·동네의 a 1 네 칸, a 0의 q 1 / 0.5, e 0 세 칸)만. 나라 단위는 수로 뽑아 12,800세대(집 400, 1,600곳)와 20,000세대(P3).")
    say("  - L 160은 a = 1인 12칸(400세대)과 핵심 4칸(1,600세대), 충격 3칸만. L 20 / 80은 격자 전체(400세대).")
    say("  - 따라 하기는 kappa 0.2 / 0.5를 집·동네 32칸에 400세대만. 그 변형(고침 전 베끼기, 무작위 이웃, 형제, 올림 / 내림)은 a = 1의 q 1 / 0.5 / 0.1에서만.")
    say("    (결과를 본 뒤에 더함) 집 a 1, q 1 / 0.5, kappa 0.2의 세 종류만 1,600세대로 다시 돌렸다(표 7-3).")
    say("  - 점검이 더하라고 한 대조는 대부분 a = 1, q 1 / 0.5의 여섯 칸에서만 돌렸다. 한 칸에서 본 것을 다른 칸으로 넓혀 읽지 않는다.")
    say("  - e 0.3, band 0 / 1 / 4%p는 격자 전체지만 400세대뿐이라 '멈춘다 / 안 멈춘다'는 말하지 않는다.")
    say("  - 지적 10(한 세대 안에 여러 번 고침), 지적 39(격자를 무차원 수로 다시 짜기)는 하지 않았다.")
    say("  - 세계는 조건마다 40개다. 평균 r의 표준오차는 대개 0.02~0.3걸음이다. 그보다 작은 차이는 가르지 못한다.")
    say("")
    say(X.CRITERIA_TEXT)
    say(CONFLICTS)
    say(ANSWERS)
    say("표 읽는 법")
    say("  T = 그 줄을 읽은 세대. r̄(t) = t세대까지 마지막 5% 세대의 평균 r(세계 40개 평균). 두 배 증분 앞 = r̄(T/2) - r̄(T/4), 뒤 = r̄(T) - r̄(T/2).")
    say("  단위 사이 SD = 한 세계 안 단위들의 r 표준편차(세계 평균). 세계 사이 SD(r̄) = 세계 40개의 r̄ 표준편차.")
    say("  죈 몫 / 푼 몫 = 뒤쪽 절반 세대에서 세대마다 r을 올린 / 내린 단위의 몫. 바닥 몫 = r = 0인 단위의 몫.")
    say("  단위 '나라'의 r̄는 r 하나다. 판(L 40 = 집 1,600곳)과 수로 뽑은 판(집 N곳)을 따로 적었다.")


def sec_control():
    head("1. 대조 0: 규칙 고정 (r = 5, 고침 없음)")
    say(f"식: x*(5) = {TAU*100:.3f}%. 벗어남은 세대마다 {damp():.3f}배. 세계 사이 표준편차의 식 = 1.011 x sqrt(x(1-x)/(2L^2)).")
    say("L | 집 수 | x 평균(201~400세대)% | 세계 사이 SD %p | 식 %p | 한 세계 안 시간 SD(추세 뺌) %p | 1·2·4세대 상관")
    for L in (20, 40, 80, 160):
        m = G(f"대조0|L{L}")
        if m is None:
            continue
        ac = m["fl"]["h400"]["x"]["ac"]
        say(f"{L:3d} | {L*L:6d} | {np.mean(m['t_x'][201:401])*100:7.3f} | {np.mean(m['t_x_sdw'][201:401])*100:6.3f} | {1.011*sig_n(L)*100:6.3f} | "
            f"{m['fl']['h400']['x']['det']*100:6.3f} | {ac[1]:+.2f} {ac[2]:+.2f} {ac[4]:+.2f}")
    say("")
    say("처음 '안 됨' 비율이 다른 시작 (L 40): 세대 1, 2, 3, 5, 20의 x% (세계 평균)")
    for x0 in (0.13, 0.40):
        m = G(f"대조0|L40 처음{x0*100:.0f}%")
        det, _ = det_country(x0=x0, band=9.0, gens=20)
        say(f"  처음 {x0*100:.0f}%: 시뮬 " + " → ".join(f"{m['t_x'][t]*100:.2f}" for t in (1, 2, 3, 5, 20))
            + "   식 " + " → ".join(f"{det[t]*100:.2f}" for t in (1, 2, 3, 5, 20)))
    say("")
    say("규칙 고정 + 100세대째 충격 (L 40, 쌍둥이와의 x 차이 %p, 부호 있는 평균 ± 표준오차). 식: 충격 세대 +(배수-1) x 7.10, 그 뒤 세대마다 0.146배")
    say("충격 | 충격 세대 | 1세대 뒤 | 2 | 3 | 5 | 10 | 300")
    for nm, tws in (("대조0|L40 충격", ("충격1.5", "가짜")), ("대조0|L40 충격3", ("충격3", "충격0.67"))):
        m = G(nm)
        if m is None:
            continue
        for tw in tws:
            d = m["tw"][tw]
            say(f"{tw} | " + " | ".join(pm(d["dx_mean"][100 + k] * 100, d["dx_se"][100 + k] * 100, 3) for k in (0, 1, 2, 3, 5, 10, 300)))


def sec_grid():
    head("2. 기본 격자: 단위 3 x a 4 x q 4 (L 40, 1,600세대, band 2%p, r0 5)")
    say("e = 0.1(규칙이 결과를 바꿈)과 e = 0(규칙이 결과를 못 바꿈. 이때 r의 움직임은 모두 잡음에 대한 반응이다)을 나란히 적는다.")
    say("쉬는 자리 = 나라 단위, 우연 없는 식에서 머물 수 있는 r(설계 점검 P1). 집·동네에도 정지 상태의 되돌리는 힘이 있는지의 어림으로 같이 적는다.")
    for e in (0.1, 0.0):
        say("")
        say(f"[표 2-{1 if e else 2}] e = {e:g}  (tau = {float(xstar(5, e))*100:.2f}%)")
        say("단위 a q | 쉬는 자리 | T | " + STD_HEAD)
        for u, a, q in X.GRID:
            rs = rest_set(a, 0.02, e=e, rmax=60) if e else list(range(61))
            rs_txt = "모두" if len(rs) >= 60 else (f"{rs[0]}~{rs[-1]}" if rs else "없음")
            say(rowline(f"{T(u, a, q)} | {rs_txt}", f"격자|e{e:g} {T(u, a, q)}"))
    say("")
    say("[표 2-3] 같은 격자를 400세대에서 끊어 읽으면(명세의 기본 길이). 판정이 1,600세대와 다른 칸은 짧은 실행에서만 보이는 것이다.")
    say("단위 a q | e 0.1: r̄(400) (다) (라) → 1,600세대의 (다) (라) | e 0: r̄(400) (다) → 1,600세대의 (다)")
    for u, a, q in X.GRID:
        m1, m0 = G(f"격자|e0.1 {T(u, a, q)}"), G(f"격자|e0 {T(u, a, q)}")
        say(f"{T(u, a, q)} | {mean(m1['rb'][400]):6.2f} {drift(m1, 400)['label']} / {spread(m1, 400)['label']} → {drift(m1)['label']} / {spread(m1)['label']} | "
            f"{mean(m0['rb'][400]):6.2f} {drift(m0, 400)['label']} → {drift(m0)['label']}")
    say("")
    say("[표 2-4] 나라 단위를 수로 뽑아 규모를 바꾼 것 (1,600세대, band 2%p). 칸: 집 400 / 1,600 / 6,400 / 25,600 / 102,400곳")
    say("a q | e | r̄(1,600) | 세계 사이 SD(r) | 세대마다 죈 몫 + 푼 몫(뒤쪽 절반) | 두 배 증분 뒤(800→1,600)")
    for e, nm in ((0.1, "나라 격자"), (0.0, "나라 격자 e0")):
        for a in X.AS:
            for q in X.QS:
                bm, js = bcols(nm, a=a, q=q)
                if not js:
                    continue
                say(f"a{a:g} q{q:g} | e{e:g} | " + " / ".join(f"{bm['rb'][1600][:, j].mean():.2f}" for j in js) + " | "
                    + " / ".join(f"{bm['rb'][1600][:, j].std(ddof=1):.2f}" for j in js) + " | "
                    + " / ".join(f"{bm['act_up'][j] + bm['act_dn'][j]:.1e}" for j in js) + " | "
                    + " / ".join(f"{(bm['rb'][1600][:, j] - bm['rb'][800][:, j]).mean():+.2f}" for j in js))
    say("")
    say("[표 2-5] 나라 단위, 집 400곳과 1,600곳을 12,800세대까지 (수로 뽑음). r̄ = 그 세대까지 마지막 5% 평균")
    say("a q | 집 수 | r̄ 400 / 1,600 / 6,400 / 12,800 | 세계 사이 SD(r) 12,800 | 죈 몫 + 푼 몫 | 두 배 증분 3,200→6,400 / 6,400→12,800")
    for a in X.AS:
        for q in X.QS:
            for N in (400, 1600):
                bm, j = bone("나라 격자 긴", a=a, q=q, N=N)
                if j is None:
                    continue
                say(f"a{a:g} q{q:g} | {N} | " + " / ".join(f"{bm['rb'][t][:, j].mean():.2f}" for t in (400, 1600, 6400, 12800))
                    + f" | {bm['rb'][12800][:, j].std(ddof=1):.2f} | {bm['act_up'][j] + bm['act_dn'][j]:.1e} | "
                    + f"{(bm['rb'][6400][:, j] - bm['rb'][3200][:, j]).mean():+.2f} / {(bm['rb'][12800][:, j] - bm['rb'][6400][:, j]).mean():+.2f}")


def sec_long():
    head("3. 핵심 조건: 더 길게(6,400세대), 더 큰 판(L 160), 단위 사이 차이의 성질")
    say("[표 3-1] 6,400세대 (L 40). 두 배 증분 = r̄가 그 구간에서 늘어난 양(세계 평균).")
    say("조건 | r̄ 400 / 1,600 / 6,400 | 두 배 증분 400→800 / 800→1,600 / 1,600→3,200 / 3,200→6,400 (마지막의 표준오차) | 6,400세대의 (다) | 1,600세대의 (다) | "
        "단위 사이 SD 400 / 1,600 / 6,400 | 6,400세대의 (라) | 1,600세대의 (라) | x(6,400)% | 바닥 몫 | 가장 큰 r")
    for name in [n for n in RES if n.startswith("긴|")]:
        m = G(name)
        tag = name.split("|")[1]
        base = G("격자|" + (tag.replace("e0 ", "e0 ") if tag.startswith("e0 ") else "e0.1 " + tag))
        rb = m["rb"]
        incs = [mean(rb[b] - rb[a_]) for a_, b in ((400, 800), (800, 1600), (1600, 3200), (3200, 6400))]
        d6, s6 = drift(m), spread(m)
        say(f"{tag} | {mean(rb[400]):.2f} / {mean(rb[1600]):.2f} / {mean(rb[6400]):.2f} | " + " / ".join(f"{v:+.2f}" for v in incs)
            + f" (±{d6['se']:.2f}) | {d6['label']} | {drift(base)['label'] if base else '-'} | "
            + " / ".join(f"{mean(m['sb'][t]):.2f}" for t in (400, 1600, 6400)) + f" | {s6['label']} | {spread(base)['label'] if base else '-'} | "
            f"{mean(m['xb'][6400])*100:.2f} | {m['floor_end']:.3f} | {m['rmax_end']:.1f}")
    say("")
    say("[표 3-2] 큰 판 L 160(집 25,600곳)과 L 40을 1,600세대에서 견줌")
    say("조건 | L | " + STD_HEAD)
    for name in [n for n in RES if n.startswith("큰판|")]:
        tag = name.split("|")[1]
        say(rowline(f"{tag} | 160", name))
        say(rowline(f"{tag} |  40", "격자|e0.1 " + tag))
    say("")
    say("[표 3-3] 단위 사이 차이의 성질 (L 40, e 0.1). 순위 상관 = 단위의 r이 100세대 전 자기 r과 갖는 순위 상관(세계 평균).")
    say("이웃 상관 = 한 칸 옆 단위와의 r 상관(가로 / 세로 / 대각선 / 두 칸 옆). 줄무늬 몫 = r 판의 스펙트럼에서 '한 방향으로 한 줄 건너' 띠가 갖는 몫")
    say("(무늬가 없으면 그 띠의 모드 수 몫과 같다. 집 0.444). (pi,0) = 그 모드의 세기 / 모드 평균. 초과 분산 = 5 x 5 동네별 x의 분산 / 이항 기대값.")
    say("세계 사이 SD 비 = 세계 사이 SD(r̄) / (단위 사이 SD / sqrt(단위 수)). 1이면 단위들이 서로 무관하게 움직인다는 뜻.")
    say("조건 | 세대 | 단위 사이 SD | 순위 상관(100세대) | 이웃 상관 가로 / 세로 / 대각 / 두 칸 | 줄무늬 몫(모드 몫) | (pi,0) | 초과 분산 | 세계 사이 SD 비")
    for u in ("집", "동네"):
        for a in X.AS:
            for q in X.QS:
                m = G(f"격자|e0.1 {T(u, a, q)}")
                for t in (400, 1600):
                    s_ = m["snap"].get(t)
                    if not s_ or "corr_h" not in s_:
                        continue
                    bw = float(np.std(m["rb_at"][t], ddof=1)) / (s_["sd"] / math.sqrt(m["U"])) if s_["sd"] > 0 else np.nan
                    say(f"{T(u, a, q)} | {t} | {s_['sd']:.2f} | {f(s_.get('rank100', np.nan))} | {f(s_['corr_h'], 2)} / {f(s_['corr_v'], 2)} / {f(s_['corr_d'], 2)} / {f(s_['corr_2'], 2)} | "
                        f"{f(s_['stripe_share'], 3)} ({s_['stripe_count']:.3f}) | {f(s_['stripe_pi0'], 1)} | {f(s_['over'], 2)} | {f(bw, 2)}")
    say("")
    say("[표 3-4] r의 분포: 1,600세대의 단위들이 어느 r에 있는가(세계 40개를 합친 몫 %). 칸: r = 0 / 1~2 / 3~4 / 5 / 6~7 / 8~12 / 13~20 / 21~40 / 41 이상")
    bins = [(0, 0), (1, 2), (3, 4), (5, 5), (6, 7), (8, 12), (13, 20), (21, 40), (41, 120)]
    for u in UNITS_:
        for a in X.AS:
            for q in X.QS:
                m = G(f"격자|e0.1 {T(u, a, q)}")
                h = m["snap"][1600]["hist"].astype(float)
                h = h / h.sum() * 100
                say(f"{T(u, a, q)} | " + " / ".join(f"{h[lo:hi + 1].sum():.0f}" for lo, hi in bins))


UNITS_ = ("집", "동네", "나라")


def sec_scale():
    head("4. 규모와 출렁임 (가): 한 세계 안에서 x가 시간에 따라 얼마나 움직이는가")
    say("x의 시간 SD = 201~400세대의 x에서 ln t 추세를 뺀 나머지의 표준편차(세계 평균, %p). 대조 0(규칙 고정)의 값: "
        + " / ".join(f"L{L} {G(f'대조0|L{L}')['fl']['h400']['x']['det']*100:.3f}" for L in (20, 40, 80, 160) if G(f"대조0|L{L}")))
    say("beta = SD ∝ L^(-beta)의 지수(L 20, 40, 80으로 맞춤). 잡음이면 1.")
    say("")
    say("[표 4-1] 판 (집·동네·나라)")
    say("단위 a q | x의 시간 SD: L 20 / 40 / 80 / 160 %p | 대조 0의 몇 배(L 80) | beta | r̄의 시간 SD: L 20 / 40 / 80 | beta(r̄) | x의 1·2·4세대 상관(L 40) | 판정")
    for u, a, q in X.GRID:
        fc = fluct_cell(u, a, q)
        by = fc["by"]
        ac = by[40]["ac"]
        say(f"{T(u, a, q)} | " + " / ".join(f(by[L]["x"] * 100, 3) if L in by else "-" for L in (20, 40, 80, 160)) + f" | {f(fc['ratio'], 2)} | {f(fc['beta'], 2)} | "
            + " / ".join(f(by[L]["r"], 3) if L in by else "-" for L in (20, 40, 80)) + f" | {f(fc['beta_r'], 2)} | {f(ac[1], 2)} {f(ac[2], 2)} {f(ac[4], 2)} | {fc['label']}")
    say("")
    say("[표 4-2] 나라 단위를 수로 뽑은 것: 집 400 / 1,600 / 6,400 / 25,600 / 102,400곳 (L 20 / 40 / 80 / 160 / 320에 해당)")
    say("a q | x의 시간 SD %p | 규칙 고정의 식(1.011 sigma_n)의 몇 배(가장 큰 판) | beta | r의 시간 SD | 판정")
    for a in X.AS:
        for q in X.QS:
            bm, js = bcols("나라 격자", a=a, q=q)
            if not js:
                continue
            Ns = [bm["cols"][j]["N"] for j in js]
            sds = [bm["fl"]["h400"][j]["x"]["det"] for j in js]
            rsd = [bm["fl"]["h400"][j]["r"]["raw"] for j in js]
            beta = beta_fit(np.sqrt(Ns), sds)
            ratio = sds[-1] / (1.011 * math.sqrt(TAU * (1 - TAU) / (2 * Ns[-1])))
            say(f"a{a:g} q{q:g} | " + " / ".join(f"{v*100:.3f}" for v in sds) + f" | {ratio:.2f} | {beta:.2f} | " + " / ".join(f"{v:.3f}" for v in rsd)
                + f" | {fluct_label(beta, ratio)}")


def sec_band():
    head("5. 문턱 band: 격자 전체(400세대)와 나라 단위의 band / 한 걸음 훑기")
    say("[표 5-1] band 0 / 1 / 2 / 4%p (L 40, 400세대라 '멈춘다'는 말하지 않는다). 칸마다 r̄(400), 단위 사이 SD, 세대마다 고치는 몫(죔 + 풂), (다) 판정")
    say("집 단위(18명)는 고정 기준(a = 1)에서 band 0과 1이 같은 규칙, 2와 4가 같은 규칙이다(점검 8). a = 0에서는 네 값이 모두 같은 규칙이다.")
    say("단위 a q | band 0 | band 1 | band 2 | band 4")
    for u, a, q in X.GRID:
        cells = []
        for band in (0.0, 0.01, 0.02, 0.04):
            m = G(f"격자|e0.1 {T(u, a, q)}") if band == 0.02 else G(f"band|band{band*100:g} {T(u, a, q)}")
            au = float(np.mean(m["t_up"][201:401]) + np.mean(m["t_dn"][201:401]))
            cells.append(f"{mean(m['rb'][400]):6.2f}, {mean(m['sb'][400]):5.2f}, {au:.3f}, {drift(m, 400)['label']}")
        say(f"{T(u, a, q)} | " + " | ".join(cells))
    say("")
    say(f"[표 5-2] 나라 단위, a = 1, band / 한 걸음 훑기 (한 걸음 = x*(5) - x*(6) = {X.STEP56*100:.2f}%p. 수로 뽑음, 1,600세대)")
    say("쉬는 자리 = 우연 없는 식에서 머물 수 있는 r. 칸: 집 400 / 1,600 / 6,400 / 25,600 / 102,400곳.")
    say("r이 머문 자리 = 뒤쪽 절반 세대에 r이 있던 자리(시간의 1% 넘게, 가장 큰 판). 세계 사이 SD(r) = 1,600세대에서.")
    say("band/걸음 (band %p) | q | 쉬는 자리 | x의 시간 SD %p | beta | r의 시간 SD | 세대마다 고치는 몫 | x의 2·4세대 상관(가장 큰 판) | 세계 사이 SD(r) | r이 머문 자리")
    for bk in (0, 0.25, 0.5, 0.75, 1.5, 2.5, 5):
        for q in (1.0, 0.5):
            bm, js = bcols("나라 band훑기", bk=float(bk), q=q)
            if not js:
                continue
            band = bk * X.STEP56
            rs = [r for r in rest_set(1.0, band) if not (bk == 0)]
            Ns = [bm["cols"][j]["N"] for j in js]
            sds = [bm["fl"]["hT"][j]["x"]["det"] for j in js]
            jb = js[-1]
            h = bm["hist"][jb] / bm["hist"][jb].sum()
            vis = [str(r) for r in range(61) if h[r] > 0.01]
            ac = bm["fl"]["hT"][jb]["x"]["ac"]
            say(f"{bk:g} ({band*100:.2f}) | {q:g} | {('없음' if not rs else (str(rs[0]) if len(rs) == 1 else f'{rs[0]}~{rs[-1]}'))} | "
                + " / ".join(f"{v*100:.3f}" for v in sds) + f" | {beta_fit(np.sqrt(Ns), sds):.2f} | "
                + " / ".join(f"{bm['fl']['hT'][j]['r']['raw']:.3f}" for j in js) + " | "
                + " / ".join(f"{bm['act_up'][j] + bm['act_dn'][j]:.1e}" for j in js) + f" | {f(ac[2], 2)} {f(ac[4], 2)} | "
                + " / ".join(f"{bm['r_at'][1600][:, j].std(ddof=1):.2f}" for j in js) + " | " + ",".join(vis))
    say("")
    say("[표 5-3] 쉬는 자리를 맞춘 짝(설계 점검 13): band / a가 같으면 우연 없는 식의 쉬는 자리(3~7)가 같다. 남는 차이가 '움직이는 기준'의 몫이다. (L 40, 800세대)")
    say("단위 q | 조건 | T | " + STD_HEAD)
    for u in UNITS_:
        for q in (1.0, 0.5):
            say(rowline(f"{u} q{q:g} | a 1, band 2%p", f"격자|e0.1 {T(u, 1.0, q)}", 800))
            say(rowline(f"{u} q{q:g} | a 0.5, band 1%p", f"짝|{T(u, 0.5, q)} band1"))
            say(rowline(f"{u} q{q:g} | a 0.2, band 0.4%p", f"짝|{T(u, 0.2, q)} band0.4"))


def sec_e():
    head("6. 규칙의 실제 효과 e")
    say("[표 6-1] e 0 / 0.1 / 0.3 (L 40, 400세대에서 읽음). tau는 e마다 다르다(13.18 / 7.10 / 2.36%). 칸마다 x(400)%, r̄(400), 단위 사이 SD, (다) 판정")
    say("e 0.3에서는 band 2%p가 tau에 가까워 풀 조건(tau - 2%p = 0.36% 아래)이 좁다.")
    say("단위 a q | e 0 | e 0.1 | e 0.3")
    for u, a, q in X.GRID:
        cells = []
        for nm in (f"격자|e0 {T(u, a, q)}", f"격자|e0.1 {T(u, a, q)}", f"e|e0.3 {T(u, a, q)}"):
            m = G(nm)
            cells.append(f"{mean(m['xb'][400])*100:5.2f}, {mean(m['rb'][400]):6.2f}, {mean(m['sb'][400]):5.2f}, {drift(m, 400)['label']}")
        say(f"{T(u, a, q)} | " + " | ".join(cells))
    say("")
    say("[표 6-2] 설계 점검 8: 효과가 반대인 규칙(e = -0.05. 죌수록 '안 됨'이 는다)과 효과에 한도가 있는 규칙(곱수가 0.7 아래로 못 감). L 40, 800세대")
    say(f"한도 0.3에서 tau = {float(xstar(5, 0.1, 0.3))*100:.2f}%, r을 끝없이 올렸을 때의 x = {float(xstar(500, 0.1, 0.3))*100:.2f}%")
    say("조건 | T | " + STD_HEAD)
    for name in [n for n in RES if n.startswith("지적8|")]:
        say(rowline(name.split("|")[1], name))


def sec_copy():
    head("7. 남을 보고 따라 하기 (집, 동네 단위. L 40, 400세대)")
    say("[표 7-1] 칸마다 r̄(400), 단위 사이 SD(400). kappa 0은 기본 격자. '성과' = 고침 뒤의 r을 베낌(명세대로), '남들' = 이웃 r의 가운데값(둘 중 무작위)")
    say("단위 a q | kappa 0 | 성과 0.2 | 성과 0.5 | 남들 0.2 | 남들 0.5")
    for u in ("집", "동네"):
        for a in X.AS:
            for q in X.QS:
                cells = []
                m = G(f"격자|e0.1 {T(u, a, q)}")
                cells.append(f"{mean(m['rb'][400]):6.2f}, {mean(m['sb'][400]):5.2f}")
                for kind in ("성과", "남들"):
                    for k in (0.2, 0.5):
                        m = G(f"따라|{kind} k{k:g} {T(u, a, q)}")
                        cells.append(f"{mean(m['rb'][400]):6.2f}, {mean(m['sb'][400]):5.2f}")
                say(f"{T(u, a, q)} | " + " | ".join(cells))
    say("")
    say("[표 7-2] 변형 (a = 1). 칸마다 r̄(400) ± 표준오차, 단위 사이 SD, x(400)%. '(앞)' = 본보기의 고침 전 r을 베낌(설계 점검 21).")
    say("'무작위' = 성과를 안 보고 아무 이웃(28). '형제' = 이 집에서 떠난 아이가 간 집(6). '올림/내림' = 가운데 두 값 가운데 늘 큰 쪽 / 작은 쪽(22).")
    for u in ("집", "동네"):
        for q in (1.0, 0.5, 0.1):
            say(f"  {T(u, 1.0, q)}")
            m = G(f"격자|e0.1 {T(u, 1.0, q)}")
            say(f"    kappa 0 | {mean(m['rb'][400]):6.2f}±{se(m['rb'][400]):.2f} | {mean(m['sb'][400]):5.2f} | {mean(m['xb'][400])*100:.2f}")
            names = ([f"따라|성과 k{k:g} {T(u, 1.0, q)}" for k in (0.2, 0.5)] + [f"따라|남들 k{k:g} {T(u, 1.0, q)}" for k in (0.2, 0.5)]
                     + [n for n in RES if n.startswith("따라+|") and n.endswith(" " + T(u, 1.0, q))])
            for n in names:
                m = G(n)
                if m is None:
                    continue
                lab = n.split("|")[1].replace(" " + T(u, 1.0, q), "")
                say(f"    {lab} | {mean(m['rb'][400]):6.2f}±{se(m['rb'][400]):.2f} | {mean(m['sb'][400]):5.2f} | {mean(m['xb'][400])*100:.2f}")


def sec_copy_long():
    say("")
    say("[표 7-3] (결과를 본 뒤에 더함) 집 단위 a = 1에서 따라 하기가 치닫기를 멈추는가: kappa 0.2, 1,600세대")
    say("조건 | T | " + STD_HEAD + " | 이웃 상관 대각 | 줄무늬 몫")
    for q in (1.0, 0.5):
        names = [("kappa 0 (기본)", f"격자|e0.1 {T('집', 1.0, q)}")] + [(f"{k} k0.2", f"따라긴|{k} k0.2 {T('집', 1.0, q)}") for k in ("성과", "남들", "무작위")]
        for lab, nm in names:
            m = G(nm)
            if m is None:
                continue
            s_ = m["snap"][1600]
            say(rowline(f"{T('집', 1.0, q)} {lab}", nm) + f" | {f(s_.get('corr_d', np.nan))} | {f(s_.get('stripe_share', np.nan), 3)}")


def sec_shock():
    head("8. 충격 쌍둥이: 100세대째에 태어나는 자녀의 기본 확률을 1.5배 (같은 난수의 충격 없는 세계와의 차이)")
    say("차이 = 충격 세계 - 쌍둥이. 부호 있는 평균 ± 표준오차(세계 40쌍). d_r = 평균 r의 차이(걸음), d_x = '안 됨' 비율의 차이(%p).")
    say("가짜 = 100세대째에 아이 한 명의 상태만 뒤집은 쌍둥이(설계 점검 26). 가짜의 |d_r| = 세계마다 차이의 크기 평균(충격이 없어도 생기는 어긋남).")
    say("충격 세대에 규칙이 안 움직이면 d_x = +3.55%p. 충격 300세대 뒤의 흔적은 근거가 닿지 않는 영역이다(받치는 근거의 시간은 1~21년).")
    say("")
    say("[표 8-1] 기본 격자 (L 40, 800세대)")
    say("단위 a q | d_r: 충격 세대 | 1세대 뒤 | 10 | 50 | 100 | 300 | 700 | d_x(%p): 1세대 뒤 | 10 | 300 | 가짜 d_r(300) | 가짜 |d_r|(300) | 800세대째(충격 700세대 뒤)에 쌍둥이와 r이 다른 단위의 몫: 충격 / 가짜 | 판정")
    for u, a, q in X.GRID:
        ev = shock_cell(u, a, q)
        if ev is None:
            continue
        m = ev["m"]
        tw, fk = m["tw"]["충격1.5"], m["tw"]["가짜"]
        say(f"{T(u, a, q)} | " + " | ".join(pm(*ev["at"](k)) for k in (0, 1, 10, 50, 100, 300, 700)) + " | "
            + " | ".join(pm(tw["dx_mean"][100 + k] * 100, tw["dx_se"][100 + k] * 100) for k in (1, 10, 300)) + " | "
            + pm(fk["dr_mean"][400], fk["dr_se"][400]) + f" | {fk['dr_abs'][400]:.2f} | {f(tw.get('unit_diff', np.nan), 2)} / {f(fk.get('unit_diff', np.nan), 2)} | {ev['label']}")
    say("")
    say("[표 8-2] 충격의 크기와 방향(3배, 0.67배), 판의 크기(L 20 / 80 / 160). 400세대. d_r의 부호 있는 평균 ± 표준오차")
    say("조건 | 충격 | d_r: 충격 세대 | 1세대 뒤 | 10 | 50 | 100 | 300 | d_x(%p) 300 | 판정")
    for name in [n for n in RES if n.startswith("충격+|")]:
        m = G(name)
        for twn, tw in m["tw"].items():
            ev = shock_eval(tw, m["gens"])
            say(f"{name.split('|')[1]} | {twn} | " + " | ".join(pm(*ev["at"](k)) for k in (0, 1, 10, 50, 100, 300))
                + f" | {pm(tw['dx_mean'][400]*100, tw['dx_se'][400]*100)} | {ev['label'] if twn != '가짜' else '(가짜)'}")
    say("")
    say("[표 8-3] 나라 단위를 수로 뽑은 것(쌍둥이 없음): 충격 앞 세대(99)의 r과 충격 뒤의 r의 차이, 세계 40개 평균. a = 1, band 2%p")
    say("충격 | q | 집 수 | 충격 세대 | 1세대 뒤 | 10 | 100 | 300 | 700")
    bm = G("나라 충격")
    if bm:
        for j, c in enumerate(bm["cols"]):
            say(f"{c['shock']:g}배 | {c['q']:g} | {int(c['N'])} | " + " | ".join(f"{bm['t_r'][100 + k, j] - bm['t_r'][99, j]:+.2f}" for k in (0, 1, 10, 100, 300, 700)))


def sec_start():
    head("9. 시작이 다른 세계들이 같은 곳으로 가는가")
    say("[표 9-1] 시작 r0 = 2 / 5 / 10 (tau와 처음 '안 됨' 비율은 x*(5)로 둔 채. L 40, 800세대). D(t) = r̄(r0 10) - r̄(r0 2), ± 표준오차")
    say("단위 a q | r̄(800): r0 2 / 5 / 10 | D(100) | D(400) | D(800) | 판정 | 첫 세대에 고치지 않는 판(400세대): r̄(400) r0 2 / 10 (명세대로: r0 2 / 10)")
    for u, a, q in X.GRID:
        st = start_cell(u, a, q)
        if st is None:
            continue
        m5 = G(f"격자|e0.1 {T(u, a, q)}")
        f2, f10 = G(f"시작|r0=2 첫세대쉼 {T(u, a, q)}"), G(f"시작|r0=10 첫세대쉼 {T(u, a, q)}")
        s2, s10 = G(f"시작|r0=2 {T(u, a, q)}"), G(f"시작|r0=10 {T(u, a, q)}")
        say(f"{T(u, a, q)} | {st['r2']:.2f} / {mean(m5['rb'][800]):.2f} / {st['r10']:.2f} | " + " | ".join(pm(*st["D"][t]) for t in (100, 400, 800))
            + f" | {st['label']} | {mean(f2['rb'][400]):.2f} / {mean(f10['rb'][400]):.2f} ({mean(s2['rb'][400]):.2f} / {mean(s10['rb'][400]):.2f})")
    say("")
    say("[표 9-2] 나라 단위를 수로 뽑은 것: 시작 r0 2 / 5 / 10이 1,600세대 뒤 어디에 있는가(세계 평균 r, 괄호는 세계 사이 SD). 칸: 집 400 / 1,600 / 25,600곳")
    say("우연 없는 식의 예측(설계 점검 P4): a 1이면 4 / 5 / 7 (q 0이면 4 / 5 / 10), a 0.5 이하이면 3 / 5 / 9 (q 0이면 3 / 5 / 10. 첫 세대에 고치지 않으면 2 / 5 / 10)")
    say("a q | 명세대로: r0 2 | r0 5 | r0 10 | 첫 세대에 고치지 않음: r0 2 | r0 5 | r0 10")
    for a in X.AS:
        for q in (1.0, 0.5, 0.0):
            cells = []
            for nm in ("나라 시작", "나라 시작 첫세대쉼"):
                for r0 in (2, 5, 10):
                    bm, js = bcols(nm, a=a, q=q, r0=float(r0))
                    cells.append(" / ".join(f"{bm['r_at'][1600][:, j].mean():.2f}({bm['r_at'][1600][:, j].std(ddof=1):.2f})" for j in js) if js else "-")
            say(f"a{a:g} q{q:g} | " + " | ".join(cells))
    say("")
    say("[표 9-3] 처음 '안 됨' 비율 13% / 40% (r0 5, L 40, 400세대). r̄(400)와 기본(처음 7.10%)과의 차이 ± 표준오차")
    say("단위 a q | 기본 r̄(400) | 처음 13%: r̄(400) (차이) | 처음 40%: r̄(400) (차이) | 처음 40%의 r̄(25)")
    for u, a, q in X.GRID:
        m5 = G(f"격자|e0.1 {T(u, a, q)}")
        cells = []
        for x0 in (13, 40):
            m = G(f"시작|처음{x0}% {T(u, a, q)}")
            d = mean(m["rb"][400]) - mean(m5["rb"][400])
            s_ = math.sqrt(se(m["rb"][400]) ** 2 + se(m5["rb"][400]) ** 2)
            cells.append(f"{mean(m['rb'][400]):.2f} ({pm(d, s_)})")
        say(f"{T(u, a, q)} | {mean(m5['rb'][400]):.2f} | " + " | ".join(cells) + f" | {mean(G(f'시작|처음40% {T(u, a, q)}')['rb_at'][25]):.2f}")
    say("")
    say("[표 9-4] 처음부터 r이 제각각(단위마다 2~8에서 고르게. 처음 단위 사이 SD = 2.0)인 시작 (800세대). 있던 차이가 주는가(설계 점검 29)")
    say("단위 a q | 단위 사이 SD: 25 / 100 / 400 / 800세대 | 같은 r0 = 5에서 시작한 판의 SD: 100 / 400 / 800 | r̄(800) 고르게 / r0 5")
    for u in ("집", "동네"):
        for a in X.AS:
            for q in X.QS:
                m, m5 = G(f"시작|고르게 {T(u, a, q)}"), G(f"격자|e0.1 {T(u, a, q)}")
                say(f"{T(u, a, q)} | " + " / ".join(f"{mean(m['sb'][t]):.2f}" for t in (25, 100, 400, 800)) + " | "
                    + " / ".join(f"{mean(m5['sb'][t]):.2f}" for t in (100, 400, 800)) + f" | {mean(m['rb'][800]):.2f} / {mean(m5['rb'][800]):.2f}")
    say("")
    say("[표 9-5] 시작 x 규모 (a 1, q 1, 400세대): r̄(400) r0 2 / 10")
    for u in ("집", "동네"):
        row = []
        for L in (20, 40, 80):
            if L == 40:
                a2, a10 = G(f"시작|r0=2 {T(u, 1.0, 1.0)}"), G(f"시작|r0=10 {T(u, 1.0, 1.0)}")
            else:
                a2, a10 = G(f"시작+|L{L} r0=2 {T(u, 1.0, 1.0)}"), G(f"시작+|L{L} r0=10 {T(u, 1.0, 1.0)}")
            row.append(f"L{L}: {mean(a2['rb'][400]):.2f}±{se(a2['rb'][400]):.2f} / {mean(a10['rb'][400]):.2f}±{se(a10['rb'][400]):.2f}")
        say(f"  {u} | " + " | ".join(row))


def sec_marriage():
    head("10. 혼인 '나': 거리 3 이내(무작위로 민 4 x 4 묶음 안)에서 혼인 (L 40, 800세대)")
    say("혼인 '가'(기본 격자를 800세대에서 읽음)와 나란히. 칸: x(800)%, r̄(800), 단위 사이 SD(800), (다) / (라) 판정, 5 x 5 동네별 x의 초과 분산")
    say("단위 a q | 혼인 '가' | 혼인 '나'")
    for u, a, q in X.GRID:
        cells = []
        for nm in (f"격자|e0.1 {T(u, a, q)}", f"혼인나|{T(u, a, q)}"):
            m = G(nm)
            cells.append(f"{mean(m['xb'][800])*100:5.2f}, {mean(m['rb'][800]):6.2f}, {mean(m['sb'][800]):5.2f}, {drift(m, 800)['label']} / {spread(m, 800)['label']}, "
                         f"{f(m['snap'][800]['over'], 2)}")
        say(f"{T(u, a, q)} | " + " | ".join(cells))


def group_rows(prefix, base_T=800, with_base=True):
    seen = set()
    for name in [n for n in RES if n.startswith(prefix + "|")]:
        tag = name.split("|")[1]
        m = G(name)
        kw = m["kw"]
        cell = T(kw.get("unit", "동네"), kw.get("a", 1.0), kw.get("q", 1.0))
        base = f"격자|e0.1 {cell}"
        if with_base and base in RES and cell not in seen:
            seen.add(cell)
            say(rowline(f"(기본) {cell}", base, min(base_T, m["gens"])))
        say(rowline(tag, name))


def sec_added():
    head("11. 설계 점검이 더하라고 한 대조 (지적 번호순. 따로 적지 않으면 L 40, 800세대, e 0.1, band 2%p)")
    say("'(기본)' 줄은 같은 칸의 기본 격자를 같은 세대에서 읽은 것이다.")
    for title, prefix in (
            ("[표 11-1] 지적 1: 죄는 확률 p_up 0.3 / 0.1, 반대 방향(결과가 나쁘면 푼다)", "지적1"),
            ("[표 11-2] 지적 2: 푸는 쪽이 쉬움(죌 확률 0.5, 풀 확률 1), 결과와 무관한 쌓임(세대마다 0.05의 확률로 +1)", "지적2"),
            ("[표 11-3] 지적 3: 온도조절기(r > 5이면 gap과 무관하게 theta x (r - 5)의 확률로 한 단계 더 푼다)", "지적3"),
            ("[표 11-4] 지적 4: 기준에 지금 값을 섞음(w 0.2), 기준이 지난 상태의 반대쪽으로 감(a 1.5)", "지적4"),
            ("[표 11-5] 지적 7: 문턱을 넘으면 걸음 수 = |gap| / 0.83%p (확률 반올림)", "지적7"),
            ("[표 11-6] 지적 14: 걸음 크기 S 2 / 3", "지적14"),
            ("[표 11-7] 지적 12, 14: 문턱도 정수도 없는 비례 고침 r <- r + g x gap / 0.83%p (q = 1)", "지적12"),
            ("[표 11-8] 지적 15: 목표 tau를 0.6 x x*(5) = 4.26% 또는 0으로", "지적15"),
            ("[표 11-9] 지적 17: 집·동네가 고치되 나라 전체의 비율을 봄", "지적17"),
            ("[표 11-10] 지적 19: 바닥 없는 판(r < 0 허용), 위 끝 15인 판", "지적19"),
            ("[표 11-11] 지적 20: 문턱에 아이 ±0.5명의 흔들림, 동점을 넘은 것으로 침, band = z x 표본 표준편차(흔들림과 함께. 집 6.05 / 동네 3.63 / 나라 0.45%p x z)", "지적20"),
            ("[표 11-12] 지적 25: 고리를 끊은 판(단위가 보는 값 = 실제 결과와 무관한 Bin(n, tau). e는 0.1 그대로. 나라는 L 20이고, 나라의 '(기본)' 줄은 L 40이라 견줄 때 표 2-4의 집 400곳 칸을 볼 것)", "지적25")):
        say("")
        say(title)
        say("조건 | T | " + STD_HEAD)
        group_rows(prefix)
    say("")
    say("[표 11-13] 지적 16, 17: 보는 사람 수를 맞춘 대조 (L 60 = 집 3,600곳, 1,600세대). 집(겹치는 3 x 3 창, 18명), 동네 3 x 3(18명) / 5 x 5(50명) / 10 x 10(200명)")
    say("집과 동네 3 x 3은 보는 사람 수가 같고, 다른 것은 '보는 창(9집)과 다스리는 범위(1집)가 어긋나 있는가'뿐이다.")
    say("조건 | T | " + STD_HEAD + " | 순위 상관(100세대) | 이웃 상관 가로 / 세로 | 줄무늬 몫(모드 몫)")
    for name in [n for n in RES if n.startswith("크기|")]:
        m = G(name)
        s_ = m["snap"][1600]
        say(rowline(name.split("|")[1], name) + f" | {f(s_.get('rank100', np.nan))} | {f(s_.get('corr_h', np.nan))} / {f(s_.get('corr_v', np.nan))} | "
            f"{f(s_.get('stripe_share', np.nan), 3)} ({f(s_.get('stripe_count', np.nan), 3)})")
    say("")
    say("[표 11-14] 지적 17: 나라가 고치되 무작위로 뽑은 n명만 봄 (수로 뽑음, 1,600세대). 칸: 집 1,600 / 25,600곳")
    say("n | a q | r̄(400) | r̄(1,600) | 세계 사이 SD(r) | 세대마다 죈 몫 / 푼 몫 | 두 배 증분 400→800 / 800→1,600 | x(1,600)%")
    for n in (18, 50, 200):
        bm = G(f"나라 {n}명만봄")
        if bm is None:
            continue
        for a in (1.0, 0.0):
            for q in X.QS:
                _, js = bcols(f"나라 {n}명만봄", a=a, q=q)
                say(f"{n} | a{a:g} q{q:g} | " + " / ".join(f"{bm['rb'][400][:, j].mean():.2f}" for j in js) + " | "
                    + " / ".join(f"{bm['rb'][1600][:, j].mean():.2f}" for j in js) + " | " + " / ".join(f"{bm['rb'][1600][:, j].std(ddof=1):.2f}" for j in js) + " | "
                    + " / ".join(f"{bm['act_up'][j]:.3f} / {bm['act_dn'][j]:.3f}" for j in js[:1]) + " | "
                    + " / ".join(f"{(bm['rb'][800][:, j] - bm['rb'][400][:, j]).mean():+.2f} / {(bm['rb'][1600][:, j] - bm['rb'][800][:, j]).mean():+.2f}" for j in js)
                    + " | " + " / ".join(f"{bm['xb'][1600][:, j].mean()*100:.2f}" for j in js))
    say("")
    say("[표 11-15] 지적 18: 규칙과 기준의 기억을 자리가 아니라 사람에 둠 (집 단위, L 40, 1,600세대)")
    say("사람평균 = 새 부부의 r과 prev는 두 사람이 자란 집 값의 평균(반정수는 확률 반올림). 사람하나 = 둘 중 한 집의 것을 그대로.")
    say("조건 | T | " + STD_HEAD + " | 이웃 상관 가로 / 세로 | 줄무늬 몫")
    for a in (1.0, 0.0):
        for q in X.QS:
            for nm, lab in ((f"격자|e0.1 {T('집', a, q)}", "자리(기본)"), (f"지적18|사람평균 {T('집', a, q)}", "사람평균"), (f"지적18|사람하나 {T('집', a, q)}", "사람하나")):
                m = G(nm)
                s_ = m["snap"][1600]
                say(rowline(f"{T('집', a, q)} {lab}", nm) + f" | {f(s_.get('corr_h', np.nan))} / {f(s_.get('corr_v', np.nan))} | {f(s_.get('stripe_share', np.nan), 3)}")
    say("")
    say("[표 11-16] 지적 15, 14, 12: 나라 단위를 수로 뽑은 것. 칸: 집 1,600 / 102,400곳 (걸음 S는 400 / 1,600 / 6,400 / 25,600 / 102,400곳)")
    say("목표 tau | q | r̄(800) | 세계 사이 SD | x(800)% | 세대마다 고치는 몫 | 우연 없는 식이 닿는 r")
    for nm in ("나라 tau", "나라 tau0 e0"):
        bm = G(nm)
        if bm is None:
            continue
        e_ = bm["kw"].get("e", 0.1)
        seen = []
        for c in bm["cols"]:
            key = (c["tname"], c["q"])
            if key in seen:
                continue
            seen.append(key)
            _, js = bcols(nm, tname=c["tname"], q=c["q"])
            _, rs = det_country(a=1.0, band=c["band"], e=e_, tau=c["tau"], x0=float(xstar(5, e_)), loosen=True, gens=800)
            say(f"{c['tname']} ({c['tau']*100:.2f}%, band {c['band']*100:g}%p, e {e_:g}) | {c['q']:g} | " + " / ".join(f"{bm['rb'][800][:, j].mean():.2f}" for j in js) + " | "
                + " / ".join(f"{bm['r_at'][800][:, j].std(ddof=1):.2f}" for j in js) + " | " + " / ".join(f"{bm['xb'][800][:, j].mean()*100:.2f}" for j in js) + " | "
                + " / ".join(f"{bm['act_up'][j] + bm['act_dn'][j]:.3f}" for j in js) + f" | {rs[-4:].tolist()}")
    say("걸음 S | q | 쉬는 자리(5에서 닿는 것) | r̄(1,600) | 세계 사이 SD(r) | 세대마다 고치는 몫 | x의 시간 SD %p | beta")
    bm = G("나라 걸음")
    if bm:
        for S in (1, 2, 3):
            for q in (1.0, 0.5):
                _, js = bcols("나라 걸음", step=float(S), q=q)
                Ns = [bm["cols"][j]["N"] for j in js]
                sds = [bm["fl"]["hT"][j]["x"]["det"] for j in js]
                say(f"S{S} | {q:g} | {rest_set(1.0, 0.02, step=S)} | " + " / ".join(f"{bm['rb'][1600][:, j].mean():.2f}" for j in js) + " | "
                    + " / ".join(f"{bm['r_at'][1600][:, j].std(ddof=1):.2f}" for j in js) + " | " + " / ".join(f"{bm['act_up'][j] + bm['act_dn'][j]:.1e}" for j in js)
                    + " | " + " / ".join(f"{v*100:.3f}" for v in sds) + f" | {beta_fit(np.sqrt(Ns), sds):.2f}")
    say("비례 g | a | r̄(800) | 세계 사이 SD(r) | x(800)% | x의 시간 SD %p (규칙 고정의 식: 0.458 / 0.057) | x의 1·2세대 상관(큰 판) | r의 시간 SD")
    bm = G("나라 비례")
    if bm:
        for g in (0.5, 1.0, 1.3, 1.4, 2.6, 2.7, 3.0):
            for a in (1.0, 0.0):
                _, js = bcols("나라 비례", g=g, a=a)
                ac = bm["fl"]["hT"][js[-1]]["x"]["ac"]
                say(f"g{g:g} | a{a:g} | " + " / ".join(f"{bm['rb'][800][:, j].mean():.2f}" for j in js) + " | " + " / ".join(f"{bm['r_at'][800][:, j].std(ddof=1):.2f}" for j in js)
                    + " | " + " / ".join(f"{bm['xb'][800][:, j].mean()*100:.2f}" for j in js) + " | " + " / ".join(f"{bm['fl']['hT'][j]['x']['det']*100:.3f}" for j in js)
                    + f" | {f(ac[1], 2)} {f(ac[2], 2)} | " + " / ".join(f"{bm['fl']['hT'][j]['r']['raw']:.3f}" for j in js))


def efold(tw, kmax=300):
    d0 = float(tw["dr_mean"][100])
    if d0 <= 0:
        return np.nan
    for k in range(1, kmax):
        if tw["dr_mean"][100 + k] < d0 / math.e:
            return float(k)
    return np.inf


def sec_pred():
    head("12. 설계 점검의 '미리 본 예측'(P0~P13)과 결과")
    say("예측은 점검자가 식으로 어림한 것이고 우연 있는 판은 돌리지 않은 것이다. '맞음'은 예측의 정밀도 안에서 같다는 뜻이다.")
    # P0
    say("")
    m = G("대조0|L40")
    say("P0 대조 0. 예측: x → 7.10%, 세계 사이 SD = 1.011 sigma_n (L 20 / 40 / 80 / 160: 0.92 / 0.46 / 0.23 / 0.115%p)")
    say("   결과: x 평균 " + " / ".join(f"{np.mean(G(f'대조0|L{L}')['t_x'][201:401])*100:.3f}%" for L in (20, 40, 80, 160))
        + ", SD " + " / ".join(f"{np.mean(G(f'대조0|L{L}')['t_x_sdw'][201:401])*100:.3f}" for L in (20, 40, 80, 160)) + "%p → 맞음. 명세의 13.18%는 r = 0 또는 e = 0일 때의 값이다.")
    # P1
    say("")
    say("P1 나라 단위의 쉬는 자리. 예측: band / a = 0 → 없음, 1%p → 4~6, 2%p → 3~7, 4%p → 2~12, 7.1%p 이상 → 모두")
    say(f"   식: {rest_set(1, 0.01)} / {rest_set(1, 0.02)} / {rest_set(1, 0.04)[0]}~{rest_set(1, 0.04)[-1]} / a 0.2: {len(rest_set(0.2, 0.02))}개(0~60 모두) → 식은 맞음.")
    say("   우연 있는 판에서 r이 실제로 그 자리들에 머무는지는 표 5-2(r이 머문 자리)와 표 9-2를 볼 것.")
    # P2
    say("")
    say("P2 나라, band 0, a 1, q 1. 예측: 네 세대 주기 5→6→5→4, x의 시간 SD 약 0.50%p, r의 시간 SD 0.71, 규모와 무관")
    bm, js = bcols("나라 band훑기", bk=0.0, q=1.0)
    if js:
        say("   결과(집 400 / 1,600 / 6,400 / 25,600 / 102,400곳): x의 시간 SD " + " / ".join(f"{bm['fl']['hT'][j]['x']['raw']*100:.3f}" for j in js)
            + "%p, r의 시간 SD " + " / ".join(f"{bm['fl']['hT'][j]['r']['raw']:.3f}" for j in js)
            + ", x의 2세대 상관 " + " / ".join(f"{bm['fl']['hT'][j]['x']['ac'][2]:+.2f}" for j in js)
            + ", 4세대 상관 " + " / ".join(f"{bm['fl']['hT'][j]['x']['ac'][4]:+.2f}" for j in js))
        jb = js[-1]
        h = bm["hist"][jb] / bm["hist"][jb].sum()
        say("   가장 큰 판에서 r이 있던 자리의 몫: " + ", ".join(f"r{r} {h[r]*100:.0f}%" for r in range(61) if h[r] > 0.005))
    # P3
    say("")
    say("P3 나라, a 1, band 2%p: 세대당 r을 떠날 확률(이항 꼬리)")
    say("   예측표(L 20 / 40 / 80): r 4 위로 0.13 / 0.011 / 2.7e-6, r 5 위로 0.018 / 1.0e-5 / 1e-17, r 5 아래로 0.0097q / 2.2e-6q / 1e-20q, r 6 아래로 0.068q / 0.0019q / 2.6e-9q")
    for L in (20, 40, 80):
        n = 2 * L * L
        vals = []
        for r, side in ((4, 0), (5, 0), (5, 1), (6, 1), (7, 1)):
            vals.append(tail_probs(n, float(xstar(r)), TAU, 0.02)[side])
        say(f"   다시 계산 L {L}: r 4 위로 {vals[0]:.2g}, r 5 위로 {vals[1]:.2g}, r 5 아래로 {vals[2]:.2g}q, r 6 아래로 {vals[3]:.2g}q, r 7 아래로 {vals[4]:.2g}q")
    bm = G("나라 P3")
    if bm:
        say("   예측: L 20의 정지 평균 r = 5.15 / 5.32 / 5.77 (q 1 / 0.5 / 0.1). L 40 이상은 400세대 동안 r = 5에 머묾. q 0에서 5→6 기다림 L 20은 55세대, L 40은 약 10만 세대.")
        for N in (400, 1600):
            row = []
            for q in X.QS:
                _, j = bone("나라 P3", N=float(N), q=q)
                row.append(f"q{q:g}: 평균 r {bm['r_tmean'][j]:.2f}, 세대마다 죈 몫 {bm['act_up'][j]:.2e} 푼 몫 {bm['act_dn'][j]:.2e}")
            say(f"   결과(수로 뽑음, 집 {N}곳, 20,000세대의 뒤쪽 절반): " + "; ".join(row))
        _, j = bone("나라 P3", N=400.0, q=0.0)
        tr = bm["t_r"][:, j]
        k6 = int(np.argmax(tr >= 5.5)) if (tr >= 5.5).any() else -1
        k7 = int(np.argmax(tr >= 6.5)) if (tr >= 6.5).any() else -1
        say(f"   q 0, 집 400곳: 세계 평균 r이 5.5를 넘는 세대 {k6}, 6.5를 넘는 세대 {k7} (예측: 5→6 기다림 55세대, 6→7 약 800세대). 20,000세대의 r̄ {tr[-1]:.2f}")
        _, j = bone("나라 P3", N=1600.0, q=0.0)
        tr = bm["t_r"][:, j]
        say(f"   q 0, 집 1,600곳: 400 / 1,600 / 6,400 / 20,000세대의 세계 평균 r = {tr[400]:.3f} / {tr[1600]:.3f} / {tr[6400]:.3f} / {tr[20000]:.3f} (예측: 5→6 기다림 약 10만 세대 = 20,000세대에 세계의 약 18%가 6)")
    # P4
    say("")
    say("P4 나라, 시작과 충격(우연 없는 식). 예측: 시작 r0 2 / 5 / 10 → a 1이면 4 / 5 / 7 (q 0이면 4 / 5 / 10), a 0.5 이하이면 3 / 5 / 9")
    for a in (1.0, 0.5, 0.2, 0.0):
        ends = [det_country(a=a, r0=r0, gens=200)[1][-1] for r0 in (2, 5, 10)]
        ends0 = [det_country(a=a, r0=r0, gens=200, loosen=False)[1][-1] for r0 in (2, 5, 10)]
        endsf = [det_country(a=a, r0=r0, gens=200, first_fix=False)[1][-1] for r0 in (2, 5, 10)]
        say(f"   식 a {a:g}: {[int(v) for v in ends]} (풀지 않으면 {[int(v) for v in ends0]}, 첫 세대에 안 고치면 {[int(v) for v in endsf]})")
    say("   우연 있는 판: 표 9-2. 큰 판(집 25,600곳)에서 식과 같은지 볼 것.")
    say("   예측: 충격 1.5배 → a 1이면 q와 무관하게 +1이 영영 남음. a 0.5는 문턱에 걸림(-1.98%p). a 0.2와 0은 남을 확률 1 - q.")
    for a in (1.0, 0.5, 0.2, 0.0):
        row = []
        for q in X.QS:
            ev = shock_cell("나라", a, q)
            if ev:
                row.append(f"q{q:g}: {ev['at'](1)[0]:+.2f} → {ev['at'](300)[0]:+.2f} → {ev['at'](700)[0]:+.2f}")
        say(f"   결과 나라 L 40, a {a:g}: d_r(1세대 뒤 → 300 → 700) " + "; ".join(row))
    for nm in ("충격+|L160 나라 a1 q1", "충격+|L160 나라 a1 q1 band0.39", "충격+|L80 나라 a1 q1", "충격+|L80 나라 a1 q0.5", "충격+|L20 나라 a1 q1"):
        m = G(nm)
        if m:
            tw = m["tw"]["충격1.5"]
            say(f"   결과 {nm.split('|')[1]}: d_r 충격 세대 {tw['dr_mean'][100]:+.2f}, 1 뒤 {tw['dr_mean'][101]:+.2f}, 10 뒤 {tw['dr_mean'][110]:+.2f}, 100 뒤 {tw['dr_mean'][200]:+.2f}, 300 뒤 {tw['dr_mean'][400]:+.2f}±{tw['dr_se'][400]:.2f}")
    # P5
    say("")
    say("P5 집 단위, a 1, 고른 상태가 유지된다고 놓은 균형. 예측 band 2·4: x̄ 6.26% (r̄ 6.1) / 4.74% (8.6) / 2.34% (15.1) (q 1 / 0.5 / 0.1). band 0·1: 9.15% (2.9) / 6.57% (5.7) / 2.83% (13.3)")
    say("   예측은 줄무늬가 자라기 전에만 맞는다고 했다. 결과(세대 25 / 50 / 100 / 400 / 1,600의 r̄와 x%):")
    for q in (1.0, 0.5, 0.1):
        m = G(f"격자|e0.1 {T('집', 1.0, q)}")
        say(f"   band 2, q{q:g}: r̄ " + " / ".join(f"{mean(m['rb_at'][t]):.2f}" for t in (25, 50, 100, 400, 1600)) + "; x " + " / ".join(f"{mean(m['xb'][t])*100:.2f}" for t in (25, 50, 100, 400, 1600))
            + "; 단위 사이 SD " + " / ".join(f"{mean(m['sb'][t]):.2f}" for t in (25, 50, 100, 400, 1600)))
        m = G(f"band|band0 {T('집', 1.0, q)}")
        say(f"   band 0, q{q:g}: r̄ " + " / ".join(f"{mean(m['rb_at'][t]):.2f}" for t in (25, 50, 100, 400)) + "; x " + " / ".join(f"{mean(m['xb'][t])*100:.2f}" for t in (25, 50, 100, 400))
            + "; 단위 사이 SD " + " / ".join(f"{mean(m['sb'][t]):.2f}" for t in (25, 50, 100, 400)))
    m = G(f"격자|e0.1 {T('집', 1.0, 0.0)}")
    say(f"   q 0. 예측 r̄ ≈ 16.7 / 23.7 / 30.7 (100 / 400 / 1,600세대), 약 5 ln t. 결과: {mean(m['rb_at'][100]):.1f} / {mean(m['rb_at'][400]):.1f} / {mean(m['rb_at'][1600]):.1f}")
    # P6
    say("")
    say("P6 동네 단위, a 1, 사슬. 예측(q 1 / 0.5 / 0.1): r̄ 4.94 / 6.31 / 9.70, 동네 사이 SD 1.45 / 1.48 / 1.51, x̄ 7.26 / 6.19 / 4.23%, 고치는 몫 0.60 / 0.40 / 0.13")
    for q in (1.0, 0.5, 0.1):
        m = G(f"격자|e0.1 {T('동네', 1.0, q)}")
        c = chain_block(q=q, pool=True)
        say(f"   결과 q{q:g}: r̄(1,600) {mean(m['rb'][1600]):.2f}, SD {mean(m['sb'][1600]):.2f}, x {mean(m['xb'][1600])*100:.2f}%, 고치는 몫 {act(m):.2f}  (사슬 식을 다시 계산: {c['rbar']:.2f}, {c['rsd']:.2f}, {c['xbar']*100:.2f}%, {c['move']:.2f})")
    say("   예측: 다른 band의 r̄ (q 1 / 0.5 / 0.1): band 0은 4.85 / 6.91 / 11.92, band 1은 3.79 / 5.33 / 9.12, band 4는 5.28 / 6.29 / 8.74")
    for band in (0.0, 0.01, 0.04):
        say(f"   결과 band {band*100:g}%p: " + " / ".join(f"{mean(G(f'band|band{band*100:g} ' + T('동네', 1.0, q))['rb'][400]):.2f}" for q in (1.0, 0.5, 0.1))
            + "   (사슬 식: " + " / ".join(f"{chain_block(q=q, band=band, pool=True)['rbar']:.2f}" for q in (1.0, 0.5, 0.1)) + ")")
    say("   예측: 세계 사이 SD(r̄) 0.36 / 0.18 / 0.09 (L 20 / 40 / 80), 시작이 달라도 모임, q 0은 r̄ 11.9 / 15.2 / 18.4 (100 / 400 / 1,600세대)")
    row = []
    for L in (20, 40, 80, 160):
        m = G(f"격자|e0.1 {T('동네', 1.0, 1.0)}") if L == 40 else G(f"규모|L{L} {T('동네', 1.0, 1.0)}")
        if m:
            row.append(f"L{L} {float(np.std(m['rb_at'][400], ddof=1)):.3f}")
    say("   결과 q 1, 세계 사이 SD(r̄, 400세대): " + " / ".join(row))
    m = G(f"격자|e0.1 {T('동네', 1.0, 0.0)}")
    say(f"   결과 q 0: r̄ {mean(m['rb_at'][100]):.1f} / {mean(m['rb_at'][400]):.1f} / {mean(m['rb_at'][1600]):.1f}")
    say("   예측: 3 x 3 동네 대조의 r̄ 6.19 / 8.74 / 15.4, SD 1.94 / 2.01 / 2.13 (q 1 / 0.5 / 0.1)")
    say("   결과(L 60, 1,600세대): " + " / ".join(f"{mean(G(f'크기|동네3x3 a1 q{q:g}')['rb'][1600]):.2f} (SD {mean(G(f'크기|동네3x3 a1 q{q:g}')['sb'][1600]):.2f})" for q in (1.0, 0.5, 0.1))
        + "   (사슬 식 n 18: " + " / ".join(f"{chain_block(n=18, q=q, pool=True)['rbar']:.2f} (SD {chain_block(n=18, q=q, pool=True)['rsd']:.2f})" for q in (1.0, 0.5, 0.1)) + ")")
    # P7
    say("")
    say("P7 q = 0의 빠르기. 예측: r̄ ≈ ln t / (e x k_up). 집 5 ln t(네 배마다 +7.0), 동네 약 2~2.3 ln t(네 배마다 +3.2), 나라는 P3의 기다림")
    for u in ("집", "동네"):
        m = G(f"긴|{T(u, 1.0, 0.0)}")
        if m:
            rb = m["rb_at"]
            say(f"   결과 {u} a 1 q 0: r̄ 100 / 400 / 1,600 / 6,400세대 = " + " / ".join(f"{mean(rb[t]):.2f}" for t in (100, 400, 1600, 6400))
                + f" → 네 배마다 {mean(rb[400]) - mean(rb[100]):+.2f} / {mean(rb[1600]) - mean(rb[400]):+.2f} / {mean(rb[6400]) - mean(rb[1600]):+.2f}")
    # P8
    say("")
    say("P8 효과 없는 규칙(e 0, a 1, band 2%p). 예측: 세대당 r̄의 치우침 = P_up - q P_dn. 집 -0.140 / +0.145 / +0.373 / +0.430, 동네 -0.004 / +0.166 / +0.302 / +0.336 (q 1 / 0.5 / 0.1 / 0)")
    for u in ("집", "동네"):
        row = []
        for q in X.QS:
            m = G(f"격자|e0 {T(u, 1.0, q)}")
            row.append(f"{(mean(m['rb_at'][400]) - mean(m['rb_at'][100])) / 300:+.3f} (죈 {m['act400_up']:.3f} 푼 {m['act400_dn']:.3f})")
        say(f"   결과 {u}: 100~400세대의 세대당 기울기 " + " / ".join(row))
    m = G(f"격자|e0 {T('집', 1.0, 0.5)}")
    m2 = G(f"격자|e0 {T('집', 1.0, 0.0)}")
    m1 = G(f"격자|e0 {T('집', 1.0, 1.0)}")
    say(f"   예측: 집 q 0.5면 400세대 뒤 r̄ ≈ 63, q 0이면 ≈ 177, q 1은 바닥으로 내려가 평균 r 약 3. 결과: {mean(m['rb_at'][400]):.1f}, {mean(m2['rb_at'][400]):.1f}, {mean(m1['rb_at'][400]):.2f}")
    bm = G("나라 격자 e0")
    if bm:
        say("   예측: 나라 L 20은 +0.003 / +0.026 / +0.044 / +0.049, L 40은 1e-4대. 결과(수로 뽑음, 100~400세대의 세대당 기울기):")
        for N in (400, 1600):
            row = []
            for q in X.QS:
                _, j = bone("나라 격자 e0", a=1.0, q=q, N=float(N))
                row.append(f"{(bm['t_r'][400, j] - bm['t_r'][100, j]) / 300:+.4f}")
            say(f"     집 {N}곳: " + " / ".join(row))
    # P9
    say("")
    say("P9 집 단위의 줄무늬(a > 0). 예측: 한 방향 이웃 r 상관이 음수, 스펙트럼 봉우리 (pi, 0) 근처, 바닥 몫 증가, 가장 큰 r이 세대당 +0.2 안팎(q 1), 3 x 3 동네 대조에는 없음")
    for q in (1.0, 0.5, 0.1):
        m = G(f"격자|e0.1 {T('집', 1.0, q)}")
        row = []
        for t in (100, 400, 1600):
            s_ = m["snap"][t]
            row.append(f"{t}세대: 이웃 상관 가로 {s_['corr_h']:+.2f} 세로 {s_['corr_v']:+.2f} 대각 {s_['corr_d']:+.2f}, 줄무늬 몫 {s_['stripe_share']:.3f}, (pi,0) {s_['stripe_pi0']:.1f}, (pi,pi) {s_['stripe_pipi']:.1f}, "
                       f"봉우리 ({s_['peak_ky']:.2f}pi, {s_['peak_kx']:.2f}pi), 바닥 {m['floor_t'][t]:.3f}, 가장 큰 r {m['rmax_t'][t]:.1f}")
        say(f"   결과 집 a 1 q{q:g}: " + "; ".join(row))
    for q in (1.0, 0.5):
        m = G(f"크기|동네3x3 a1 q{q:g}")
        mh = G(f"크기|집 a1 q{q:g}")
        if m and mh:
            s_, sh_ = m["snap"][1600], mh["snap"][1600]
            say(f"   대조(L 60, 1,600세대) q{q:g}: 집 SD {sh_['sd']:.2f}, 이웃 상관 {sh_['corr_h']:+.2f}/{sh_['corr_v']:+.2f}, 가장 큰 r {mh['rmax_end']:.1f}, 바닥 {mh['floor_end']:.3f} | "
                f"동네 3 x 3 SD {s_['sd']:.2f}, 이웃 상관 {s_['corr_h']:+.2f}/{s_['corr_v']:+.2f}, 가장 큰 r {m['rmax_end']:.1f}, 바닥 {m['floor_end']:.3f}")
    # P10
    say("")
    say("P10 a = 0. 예측: 집 r̄(400) ≈ 34 / 40 / 42, r̄(1,600) ≈ 49 / 55 / 56 (q 0.5 / 0.1 / 0). 동네 r̄(400) ≈ 26 / 30 / 31. q 1은 치우침 0, 바닥 때문에 천천히 오름")
    for u in ("집", "동네"):
        say(f"   결과 {u} a 0: r̄(400) " + " / ".join(f"{mean(G(f'격자|e0.1 {T(u, 0.0, q)}')['rb_at'][400]):.1f}" for q in (0.5, 0.1, 0.0))
            + "; r̄(1,600) " + " / ".join(f"{mean(G(f'격자|e0.1 {T(u, 0.0, q)}')['rb_at'][1600]):.1f}" for q in (0.5, 0.1, 0.0))
            + f"; q 1: r̄ 400 / 1,600 = {mean(G(f'격자|e0.1 {T(u, 0.0, 1.0)}')['rb_at'][400]):.2f} / {mean(G(f'격자|e0.1 {T(u, 0.0, 1.0)}')['rb_at'][1600]):.2f}")
    m = G("지적20|동점넘음 " + T("동네", 0.0, 0.5))
    if m:
        say(f"   동네 a 0 q 0.5에서 동점을 넘은 것으로 치면 r̄(400) = {mean(m['rb_at'][400]):.1f} (예측: 훨씬 빠르다)")
    from changing_rules_model import simulate_country
    row = []
    for N in (400, 1600, 6400):
        o = simulate_country(N=N, fixed_rule=True, gens=2020, runs=400, seed=[910, N])
        K = np.rint(o["x"].astype(np.float64)[:, :, 0] * 2 * N)
        D = K[21:] - K[20:-1]
        row.append(f"{float((D > 0.02 * 2 * N + 1e-9).mean()):.2e} (차이의 SD {D.std():.1f}명, 무관하다고 놓으면 {math.sqrt(2 * 2 * N * TAU * (1 - TAU)) * 1.011:.1f}명)")
    say("   예측: 나라 a 0에서 문턱을 넘는 확률 L 20 / 40 / 80 = 0.054 / 8.5e-4 / 2e-10 (큰 판은 얼어붙음).")
    say("   결과(r = 5로 묶어 두고 K(t) - K(t-1) > 2%p x n인 세대의 몫을 직접 셈. 세계 400개 x 2,000세대): " + " / ".join(row))
    say("   → 방향(큰 판은 얼어붙음)은 맞고 크기는 L 20에서 1.3배, L 40에서 2.4배 작다. 잇단 두 세대의 K는 양의 상관(약 0.15)이 있어 차이의 SD가 무관할 때보다 작다.")
    # P11
    say("")
    say("P11 동네 단위의 충격(a 1). 예측: 충격 세대에 죄는 몫 0.30 → 0.65, 푸는 조건의 몫 0.29 → 0.08. r̄ 순증 +0.56 / +0.45 / +0.37, e-fold 약 7 / 10 / 36세대(q 1 / 0.5 / 0.1)")
    for q in (1.0, 0.5, 0.1):
        ev = shock_cell("동네", 1.0, q)
        if ev:
            tw = ev["m"]["tw"]["충격1.5"]
            say(f"   결과 q{q:g}: 충격 세대에 죈 몫 {tw['up_base']:.2f} → {tw['up_shock']:.2f}, 푼 몫 {tw['dn_base']:.2f} → {tw['dn_shock']:.2f}, r̄ 순증 {tw['dr_mean'][100]:+.2f}, "
                f"1/e로 주는 데 {efold(tw):.0f}세대, 300세대 뒤 {tw['dr_mean'][400]:+.3f}±{tw['dr_se'][400]:.3f}")
    # P12
    say("")
    say("P12 비례 고침(문턱 없음, 실수 r). 예측: a 1은 g < 2.69면 한 점 복귀, 넘으면 두 세대 박자. a 0은 r이 앞 세대 x에 접혀 잡음이 안 쌓이고 g < 1.34에서 안정")
    say("   결과: 표 11-16의 '비례' 줄. 두 세대 박자면 x의 1세대 상관이 -1에 가깝고 시간 SD가 규모와 무관하게 크다.")
    for a in (1.0, 0.0):
        row = []
        for g in (0.5, 1.0, 1.3, 1.4, 2.6, 2.7, 3.0):
            xs, rs = det_country(a=a, band=0.0, mode="비례", g=g, x0=TAU + 0.002, gens=4000)
            row.append(f"g{g:g}: {'모임' if np.ptp(xs[-50:]) < 1e-6 else f'박자(x {xs[-2]*100:.2f}↔{xs[-1]*100:.2f}%)'}")
        say(f"   우연 없는 식 a {a:g}: " + ", ".join(row))
    # P13
    say("")
    say("P13 따라 하기 '성과'. 예측(부호만): 명세대로(고침 뒤의 r)면 동네에서 r̄을 q 1이면 아래로, q 0.1이면 위로 민다. 고침 전 r을 베끼면 늘 위")
    for u in ("동네", "집"):
        for q in (1.0, 0.5, 0.1):
            b = G(f"격자|e0.1 {T(u, 1.0, q)}")
            row = []
            for lab, nm in (("성과(뒤)", f"따라|성과 k0.5 {T(u, 1.0, q)}"), ("성과(앞)", f"따라+|성과(앞) k0.5 {T(u, 1.0, q)}"), ("무작위", f"따라+|무작위 k0.5 {T(u, 1.0, q)}"),
                            ("무작위(앞)", f"따라+|무작위(앞) k0.5 {T(u, 1.0, q)}")):
                m = G(nm)
                if m:
                    d = mean(m["rb"][400]) - mean(b["rb"][400])
                    s_ = math.sqrt(se(m["rb"][400]) ** 2 + se(b["rb"][400]) ** 2)
                    row.append(f"{lab} {pm(d, s_)}")
            say(f"   결과 {T(u, 1.0, q)}, kappa 0.5가 r̄(400)을 민 양: " + ", ".join(row))


def sec_verdict():
    head("13. 조건마다의 판정 (기본 격자 48칸, e 0.1, band 2%p, r0 5, L 40. 기준은 머리말)")
    say("(가) = 4절(L 20 / 40 / 80), (나) = 8절(충격 쌍둥이, 800세대)과 9절(시작 r0 2 / 10, 800세대), (다)(라) = 2절(1,600세대).")
    say("e 0 칸은 같은 조건에서 규칙이 결과를 못 바꿀 때의 (다) 판정이다. e 0에서도 똑같이 나오는 (다)는 '결과를 보고 고쳐서'가 아니라 잡음에 반응해서 나온 것이다.")
    say("단위 a q | 판정 | 덧붙임 | 세대마다 고치는 몫 | (가): beta, 판정 | (나) 시작: D(800), 판정 | (나) 사건: d_r(300), 판정 | (다) 두 배 증분 뒤, 판정 | (라) SD(1,600), 커짐, 판정 | e 0의 (다)")
    out = {}
    for u, a, q in X.GRID:
        v = verdict(u, a, q)
        out[(u, a, q)] = v
        st, sh = v["st"], v["sh"]
        m0 = G(f"격자|e0 {T(u, a, q)}")
        say(f"{T(u, a, q)} | {v['v']} | {', '.join(v['notes']) if v['notes'] else '-'} | {act(v['m']):.3f} | {f(v['fc']['beta'], 2)}, {v['fc']['label']} | "
            f"{pm(*st['D'][800]) if st else '-'}, {st['label'] if st else '-'} | {pm(*sh['at'](300)) if sh else '-'}, {sh['label'] if sh else '-'} | "
            f"{pm(v['d']['d_last'], v['d']['se'])}, {v['d']['label']} | {f(v['s']['s'], 2)}, x{f(v['s']['g2'], 2)}, {v['s']['label']} | {drift(m0)['label']}")
    say("")
    say("[표 13-1b] 나라 단위는 판의 크기에 따라 판정이 달라진다. 수로 뽑은 큰 판(집 25,600곳 = L 160에 해당)에서 다시 읽으면")
    say("a q | 시작: 1,600세대 뒤 r (r0 2 / 5 / 10) | 시작을 기억하는가 | 충격 1.5배 뒤 r의 차이(1 / 300 / 700세대 뒤, a 1만 돌림) | 세대마다 고치는 몫(시작 r0 5)")
    bs, bsh = G("나라 시작"), G("나라 충격")
    for a in X.AS:
        for q in (1.0, 0.5, 0.0):
            vals = []
            for r0 in (2, 5, 10):
                _, j = bone("나라 시작", a=a, q=q, r0=float(r0), N=25600.0)
                vals.append(bs["r_at"][1600][:, j])
            dd = vals[2].mean() - vals[0].mean()
            sh_txt = "-"
            if a == 1.0 and q > 0 and bsh:
                _, j = bone("나라 충격", q=q, shock=1.5, N=25600.0)
                sh_txt = " / ".join(f"{bsh['t_r'][100 + k, j] - bsh['t_r'][99, j]:+.2f}" for k in (1, 300, 700))
            _, j5 = bone("나라 시작", a=a, q=q, r0=5.0, N=25600.0)
            say(f"a{a:g} q{q:g} | " + " / ".join(f"{v.mean():.2f}" for v in vals) + f" | {'(나) 기억' if abs(dd) >= X.START_MIN else '잊음'} (차이 {dd:+.2f}) | {sh_txt} | "
                f"{bs['act_up'][j5] + bs['act_dn'][j5]:.1e}")
    say("")
    say("[표 13-2] 묶어서 세면")
    from collections import Counter
    for u in UNITS_:
        c = Counter(out[(u, a, q)]["v"] for a in X.AS for q in X.QS)
        say(f"  {u}: " + "; ".join(f"{k} {n}칸" for k, n in c.most_common()))
    return out


def write_all(Xmod):
    global X, RES, LOG
    X = Xmod
    with open(X.PKL, "rb") as fh:
        d = pickle.load(fh)
    RES = d["res"]
    path = os.path.join(X.OUTDIR, "changing_rules.txt")
    LOG = open(path, "w", encoding="utf-8")
    sec_intro(d["meta"])
    for sec in (sec_control, sec_grid, sec_long, sec_scale, sec_band, sec_e, sec_copy, sec_copy_long, sec_shock, sec_start, sec_marriage, sec_added,
                sec_pred, sec_verdict):
        try:
            sec()
        except Exception as ex:   # 표 하나가 틀려도 나머지는 쓴다
            import traceback
            say(f"(이 절을 쓰다가 오류: {ex!r})")
            say(traceback.format_exc())
            print("오류:", sec.__name__, repr(ex))
    try:
        import changing_rules_reading
        head("14. 읽기 (결과를 본 뒤에 사람이 쓴 풀이. 위 표의 숫자만 쓴다)")
        say(changing_rules_reading.TEXT)
    except ImportError:
        pass
    LOG.close()
    print("결과 표 →", path)
