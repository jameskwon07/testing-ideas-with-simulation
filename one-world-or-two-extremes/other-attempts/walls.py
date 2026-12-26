"""잣대 모델의 실험 (2026-12-23)

쓰는 법: /usr/bin/python3 walls.py            → results/walls.txt, results/walls.pkl
         /usr/bin/python3 walls.py --표만     → 저장해 둔 자료로 표만 다시 찍는다
규칙은 walls_model.py 머리말에 있다. 아래에 글쓴이가 정한 것과 AI가 정한 것을 다시 나눠 적는다.


글쓴이가 정한 것
  1. 수신은 절대적인 좋고 나쁨이 아니다. 부모가 가진 상태에 따라 무엇이 좋고 나쁜지가 갈린다.
  2. 그래서 집마다 강조되는 부분과 모자란 부분이 생긴다.
  3. 다른 집단도 마찬가지다.
  4. "안 겹치면 섞이지 않는다"는 벽을 처음 모델에 넣는다.

AI가 정한 것 (사실로 확인된 규칙이 아니다. 숫자는 예시다)
  - 덕목 F가지 중 K가지 강조, 물려받기의 무게(2 / 1 / 0.05), 새것 mu, 잣대 m, 또래에게 배우기 20번, 거리 3,
    혼인 두 가지, 딱지 다섯 가지와 '같은 딱지는 겹침 하나 더', 딱지 2의 바꿀 확률 0.1, 딱지 4의 무게(2 / 0.5).
  - 딱지 3, 4(성별 같은 것)는 혼인에 영향을 주지 않는다고 단순화했다. 부부가 같은 딱지일 수도 있다.
  - 모호한 곳을 정한 방법(a ~ l)은 walls_model.py 머리말에 적었다.

돌리는 것 (조건마다 세계 40개, 200세대. 같은 크기면 모든 조건이 같은 처음 판에서 시작한다)
  명세에 있는 것
    격자 1  딱지 없음: m 0, 1, 2 x 혼인 가, 나 x mu 0, 0.01                     (L 20, F 8, K 3)
    격자 2  딱지 1 ~ 4 x m 1, 2 x 혼인 가, 나, mu 0.01                          (L 20)
    규모    L 10, 20, 40 x (m 0, 1, 2 x 혼인 가, 나), 딱지 없음, mu 0.01. 딱지 1의 m 2도 L 10, 40에서.
    덕목 많음  F 12, K 3: m 1, 2 x 혼인 가, 나
  AI가 더한 것 (명세에 없다. 예상과 다른 결과가 규칙의 어느 부분에서 나왔는지 가리려고 넣었다)
    대조    딱지 4의 벽 없음(m 0), F 12의 벽 없음(m 0)
    보탬 가  물려받기에서 '부모 아무도 강조하지 않은 덕목'의 무게 0.05를 0.005, 0으로 줄인 것(F 8과 F 12)
    보탬 나  벽 m 2에서 덕목 수 F를 8, 9, 10, 11, 12로 바꾼 것(벽이 모으는 쪽과 흩는 쪽의 경계)
    보탬 다  처음 판이 '모두 같은 묶음'인 나라(같은 규칙에서 처음이 다르면 끝도 다른가)
    보탬 라  부부가 늘 A와 B인 딱지(5, 6). 딱지 3, 4의 단순화를 걷어 낸 것.
    보탬 마  벽 m 2, F 11과 12를 1,000세대까지(200세대의 모습이 더 가도 그대로인가)
    보탬 바  L 80(집 6,400. 세계 16개): 큰 판에서 사는 곳에 따른 조각이 더 오래 가는가
    보탬 사  잣대를 '집에서 받은 처음 강조'가 아니라 '그때그때 자기가 가진 강조'로 삼는 것(벽 m 1, 2 x 혼인 가, 나).
             벽이 나라를 모으는 힘이 '잣대가 집에서 굳는다'는 약속에서 나오는지 가린다.
    보탬 아  F 12, 벽 m 2(딱지 없이는 만남의 85%가 벽에 막히는 조건)에 딱지 1 ~ 4를 얹은 것(혼인 가, 나).
             격자 2에서 딱지가 갈등선이 되지 않은 것이 F 8의 벽이 약해서인지 가린다.

재는 것은 표마다 한 줄로 적는다. '±' 뒤는 세계 40개 사이의 표준편차다(표준오차가 아니다).
걸린 시간: 결과 파일 맨 끝에 적는다(2026-12-23에 8개씩 한꺼번에 돌려 7 ~ 8분).
"""
import os
import pickle
import sys
import time
import unicodedata
import warnings
import zlib
from multiprocessing import Pool

import numpy as np

from walls_model import simulate

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "results")
OUT = os.path.join(OUTDIR, "walls.txt")
CACHE = os.path.join(OUTDIR, "walls.pkl")
RUNS = 40
GENS = 200
CPS = (25, 50, 100, 200)
LONG_GENS = 1000
LONG_CPS = (25, 50, 100, 200, 400, 600, 800, 1000)
WORKERS = 8
lines = []


def say(s=""):
    print(s, flush=True)
    lines.append(s)


def flush():
    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")


# ------------------------------------------------------------------ 조건
def cond(L=20, F=8, m=1, mar="가", mu=0.01, label=0, leak=0.05, start="무작위", gens=GENS, runs=RUNS, yard="처음"):
    return dict(L=L, F=F, K=3, m=m, mar=mar, mu=mu, label=label, leak=leak, start=start, gens=gens, runs=runs, yard=yard)


def key_of(c):
    return (f"L{c['L']}_F{c['F']}_m{c['m']}_{c['mar']}_mu{c['mu']}_lab{c['label']}_leak{c['leak']}_{c['start']}"
            + ("" if c["gens"] == GENS else f"_{c['gens']}세대") + ("" if c["runs"] == RUNS else f"_세계{c['runs']}")
            + ("" if c["yard"] == "처음" else f"_잣대{c['yard']}"))


def cps_of(c):
    return CPS if c["gens"] == GENS else LONG_CPS


MS = (0, 1, 2)
MARS = ("가", "나")
GRID1 = [cond(m=m, mar=mar, mu=mu) for mu in (0.01, 0.0) for m in MS for mar in MARS]
CORE = GRID1[:6]
GRID2 = [cond(m=m, mar=mar, label=lab) for lab in (1, 2, 3, 4) for m in (1, 2) for mar in MARS]
GRID2_REF = [cond(m=m, mar=mar) for m in (1, 2) for mar in MARS]
GRID2_M0 = [cond(m=0, mar=mar, label=4) for mar in MARS]
SCALE = [cond(L=L, m=m, mar=mar) for m in MS for mar in MARS for L in (10, 20, 40)]
SCALE_LAB = [cond(L=L, m=2, mar=mar, label=1) for mar in MARS for L in (10, 20, 40)]
F12 = [cond(F=12, m=m, mar=mar) for m in MS for mar in MARS]
LEAKS = ((0.05, 0.01), (0.005, 0.01), (0.0, 0.01), (0.0, 0.0))
LEAK8 = [cond(m=m, mar=mar, mu=mu, leak=leak) for (leak, mu) in LEAKS for m in MS for mar in MARS]
LEAK12 = [cond(F=12, m=m, mar=mar, mu=mu, leak=leak) for (leak, mu) in LEAKS for m in (1, 2) for mar in MARS]
FSWEEP = [cond(F=F, m=2, mar=mar) for mar in MARS for F in (8, 9, 10, 11, 12)]
START = [cond(F=F, m=m, mar=mar, start=st) for F in (8, 12) for m in MS for mar in MARS for st in ("무작위", "같음")]
GENDER = [cond(m=m, mar=mar, label=lab) for lab in (3, 4, 5, 6) for m in (1, 2) for mar in MARS]
BIG_RUNS = 16
BIG = [cond(L=80, m=m, mar="나", runs=BIG_RUNS) for m in MS] + [cond(L=80, m=2, mar="가", runs=BIG_RUNS)]
BIG_REF = [cond(L=40, m=m, mar="나") for m in MS] + [cond(L=40, m=2, mar="가")]
LONG = ([cond(F=11, m=2, mar=mar, gens=LONG_GENS) for mar in MARS]
        + [cond(F=12, m=2, mar=mar, start=st, gens=LONG_GENS) for mar in MARS for st in ("무작위", "같음")])
YARD = [cond(m=m, mar=mar, yard="지금") for m in (1, 2) for mar in MARS]
YARD_REF = [cond(m=m, mar=mar) for m in MS for mar in MARS]
F12LAB = [cond(F=12, m=2, mar=mar, label=lab) for lab in (1, 2, 3, 4) for mar in MARS]
F12LAB_REF = [cond(F=12, m=m, mar=mar) for m in (1, 2) for mar in MARS]


def all_conds():
    seen, out = set(), []
    for c in (GRID1 + GRID2 + GRID2_REF + GRID2_M0 + SCALE + SCALE_LAB + F12 + LEAK8 + LEAK12 + FSWEEP + START + GENDER + LONG + BIG + YARD + F12LAB):
        k = key_of(c)
        if k not in seen:
            seen.add(k)
            out.append(c)
    return out


def run_cond(c):
    t = time.time()
    k = key_of(c)
    r = simulate(L=c["L"], F=c["F"], K=c["K"], m=c["m"], mu=c["mu"], marriage=c["mar"], label=c["label"],
                 leak=c["leak"], start=c["start"], yard=c["yard"], gens=c["gens"], runs=c["runs"], checkpoints=cps_of(c),
                 series_from=c["gens"] - 99, seed=zlib.crc32(k.encode()), keep_maps=2)
    # 흐름은 잰 세대의 값과 전체 평균만 남긴다(파일을 작게)
    flow = {}
    for name, arr in r["flow"].items():
        flow[name] = {g: arr[g].copy() for g in cps_of(c)}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=RuntimeWarning)       # 모두 빈칸인 흐름(혼인 가의 '밀려남')
            flow[name]["평균"] = np.nanmean(arr[1:], axis=0)
        if name.startswith("amp_"):
            flow[name]["처음10"] = arr[1:11].sum(axis=0)
            flow[name]["뒤100"] = arr[-100:].sum(axis=0)
    r["flow"] = flow
    r["series"] = {name: arr.astype(np.float32) for name, arr in r["series"].items()}
    r["secs"] = time.time() - t
    return k, r


# ------------------------------------------------------------------ 표 찍는 도구
def width(s):
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in s)


def pad(s, w, left=False):
    gap = max(0, w - width(s))
    return s + " " * gap if left else " " * gap + s


def ms(x, scale=1.0, d=1):
    x = np.asarray(x, dtype=float)
    x = x[~np.isnan(x)]
    if x.size == 0:
        return "-"
    sd = x.std(ddof=1) if x.size > 1 else 0.0
    return f"{x.mean()*scale:.{d}f}±{sd*scale:.{d}f}"


RES = {}
NAN = np.full(RUNS, np.nan)


def S(c, name, g):
    r = RES[key_of(c)]
    if name not in r["state"]:
        return NAN
    return r["state"][name][list(r["cps"]).index(g)]


def Fl(c, name, g):
    r = RES[key_of(c)]
    if name not in r["flow"] or g not in r["flow"][name]:
        return NAN
    return r["flow"][name][g]


def wall(c):
    return "벽 없음" if c["m"] == 0 else f"벽 m{c['m']}"


LABN = {0: "딱지 없음", 1: "딱지1 물려받음", 2: "딱지2 바꿀수있음", 3: "딱지3 가로지름", 4: "딱지4 가로+같은부모",
        5: "딱지5 부부는 A+B", 6: "딱지6 A+B+같은부모"}


def table(title, meaning, conds, labeler, cols, gens=CPS, lab_w=34):
    """cols = [(머리, 너비, 함수(c, g) → 글자)]"""
    say("-" * 110)
    say(title)
    for i, mline in enumerate(meaning.split("\n")):
        say(("   뜻: " if i == 0 else "       ") + mline)
    say(pad("조건", lab_w, True) + pad("세대", 8) + " |" + "".join(pad(h, w) for h, w, _ in cols))
    for c in conds:
        for i, g in enumerate(gens):
            lab = labeler(c) if i == 0 else ""
            say(pad(lab, lab_w, True) + pad(str(g), 8) + " |" + "".join(pad(fn(c, g), w) for _, w, fn in cols))
        if len(gens) > 1:
            say()
    flush()


# ------------------------------------------------------------------ 표의 열들
COLS_REJECT = [("전국 겹침0 %", 14, lambda c, g: ms(S(c, "rej1_nat", g), 100)),
               ("전국 겹침≤1 %", 15, lambda c, g: ms(S(c, "rej2_nat", g), 100)),
               ("이웃 겹침0 %", 14, lambda c, g: ms(S(c, "rej1_nb", g), 100)),
               ("이웃 겹침≤1 %", 15, lambda c, g: ms(S(c, "rej2_nb", g), 100)),
               ("부부 겹침0 %", 14, lambda c, g: ms(S(c, "rej1_sp", g), 100)),
               ("부부 겹침≤1 %", 15, lambda c, g: ms(S(c, "rej2_sp", g), 100)),
               ("벽에 막힌 만남 %", 18, lambda c, g: ms(Fl(c, "blocked", g), 100)),
               ("강조 바꾼 만남 %", 18, lambda c, g: ms(Fl(c, "changed", g), 100))]

COLS_PIECES = [("몫 1%↑ 묶음 수", 16, lambda c, g: ms(S(c, "n_bundle", g))),
               ("1등 묶음 몫 %", 15, lambda c, g: ms(S(c, "btop", g), 100)),
               ("묶음 유효 수", 14, lambda c, g: ms(S(c, "b_eff", g))),
               ("이웃 평균 겹침", 16, lambda c, g: ms(S(c, "ov_nb", g), 1, 3)),
               ("전국 평균 겹침", 16, lambda c, g: ms(S(c, "ov_nat", g), 1, 3)),
               ("이웃-전국", 14, lambda c, g: ms(S(c, "ov_nb", g) - S(c, "ov_nat", g), 1, 3))]


def top_dist(c, g):
    cnt = np.bincount(S(c, "vtop_id", g).astype(int), minlength=c["F"])
    return "/".join(str(int(x)) for x in cnt)


def topk_dist(c, g):
    return "/".join(str(int(x)) for x in S(c, "topk_in", g).sum(axis=0))


def same_as_start(c, g):
    return str(int((S(c, "vtop_id", g) == S(c, "vtop_id", 0)).sum()))


def start_in_top(c, g):
    """처음 판에서 1등이던 덕목이 그 세대에 상위 K 안에 든 세계 수."""
    first = S(c, "vtop_id", 0).astype(int)
    return str(int(S(c, "topk_in", g)[np.arange(len(first)), first].sum()))


COLS_VIRT = [("1등 덕목 %", 12, lambda c, g: ms(S(c, "vsorted", g)[:, 0], 100)),
             ("2등 %", 11, lambda c, g: ms(S(c, "vsorted", g)[:, 1], 100)),
             ("3등 %", 11, lambda c, g: ms(S(c, "vsorted", g)[:, 2], 100)),
             ("4등 %", 11, lambda c, g: ms(S(c, "vsorted", g)[:, 3], 100)),
             ("5등 %", 11, lambda c, g: ms(S(c, "vsorted", g)[:, 4], 100)),
             ("꼴찌 %", 10, lambda c, g: ms(S(c, "vsorted", g)[:, -1], 100)),
             ("2%↓ 덕목 수", 13, lambda c, g: ms(S(c, "v_gone", g), 1, 2)),
             ("처음 1등 그대로", 16, same_as_start),
             ("처음 1등이 상위3", 17, start_in_top),
             ("  덕목별 1등인 세계 수", 38, top_dist),
             ("  덕목별 상위 3에 든 세계 수", 42, topk_dist)]

VIRT_MEANING = ("덕목마다 나라에서 강조하는 사람의 비율을 큰 순서로 세운 것(처음 무작위 판은 모두 37.5% 안팎, F 12면 25%). '2%↓ 덕목 수' = 사라지다시피 한 덕목.\n"
                "'처음 1등 그대로' = 처음 판에서 우연히 1등이던 덕목이 그 세대에도 1등인 세계 수(우연이면 40개 중 5개, F 12면 3.3개).\n"
                "'처음 1등이 상위3' = 그 덕목이 그 세대에 가장 강조되는 세 덕목 안에 든 세계 수(우연이면 40개 중 15개, F 12면 10개).\n"
                "오른쪽 둘 = 덕목 1번, 2번, ... 이 저마다 몇 개 세계에서 1등인가(고르면 5씩) / 상위 3 안에 드는가(고르면 15씩. F 12면 3.3, 10).")

COLS_GAP = [("부모 하나라도 겹침0 %", 22, lambda c, g: ms(Fl(c, "gap1_any", g), 100)),
            ("부모 하나라도 겹침≤1 %", 23, lambda c, g: ms(Fl(c, "gap2_any", g), 100)),
            ("둘 다와 겹침0 %", 16, lambda c, g: ms(Fl(c, "gap1_both", g), 100)),
            ("둘 다와 겹침≤1 %", 17, lambda c, g: ms(Fl(c, "gap2_both", g), 100)),
            ("태어날 때 겹침0 %", 18, lambda c, g: ms(Fl(c, "birth1_any", g), 100)),
            ("태어날 때 겹침≤1 %", 19, lambda c, g: ms(Fl(c, "birth2_any", g), 100)),
            ("부부가 서로 됨 %", 17, lambda c, g: ms(Fl(c, "mar_ok", g), 100))]

GAP_MEANING = ("어른이 된 자녀의 강조가 부모(둘 중 하나라도 / 둘 다)의 강조와 겹침 0, 겹침 1 이하인 비율 = 부모가 자식을 '안 됨'으로 보게 되는 비율.\n"
               "'태어날 때' = 또래에게 배우기 전, 집에서 받은 처음 강조(잣대)로 '부모 하나라도'를 잰 값. 둘의 차이가 또래가 벌린 몫이다.\n"
               "맨 오른쪽은 그 세대에 맺어진 부부가 (혼인의 잣대로) 서로 '됨'인 몫. 딱지 덤 없이 강조만으로 잰다(딱지 1, 2의 '부부가 서로 됨'만 덤 포함).")


def amp(c, kind, window):
    """쏠림의 기울기: 세계 40개와 그 구간의 세대를 한데 모아 낸 값 ± 세계별 값의 표준편차."""
    num, den = Fl(c, f"amp_{kind}_num", window), Fl(c, f"amp_{kind}_den", window)
    with np.errstate(invalid="ignore", divide="ignore"):
        each = num / den
    each = each[np.isfinite(each)]
    return f"{num.sum() / den.sum():+.3f}±{each.std(ddof=1):.3f}"


COLS_AMP = [("또래 배우기: 처음 10세대", 26, lambda c, g: amp(c, "peer", "처음10")),
            ("마지막 100세대", 16, lambda c, g: amp(c, "peer", "뒤100")),
            ("물려받기: 처음 10세대", 24, lambda c, g: amp(c, "birth", "처음10")),
            ("마지막 100세대", 16, lambda c, g: amp(c, "birth", "뒤100")),
            ("둘을 더한 것: 처음 10세대", 27, lambda c, g: f"{float(amp(c, 'peer', '처음10').split('±')[0]) + float(amp(c, 'birth', '처음10').split('±')[0]):+.3f}")]

AMP_MEANING = ("한 세대 안에서 덕목 하나의 몫이 늘어난 양을, 그 덕목이 평균(K/F)보다 얼마나 많이 강조되고 있었는지에 대어 본 기울기.\n"
               "0보다 크면 많이 강조되는 덕목이 더 늘어난다(쏠림을 키운다). 0보다 작으면 평균으로 되돌린다. 0이면 어느 쪽도 아니다.\n"
               "또래 배우기 = 태어날 때의 강조 → 어른이 된 강조. 물려받기 = 부모 세대의 강조 → 자녀가 태어날 때의 강조.\n"
               "값은 세계 40개와 그 구간의 세대를 한데 모아 낸 기울기, ± 뒤는 세계별 기울기의 표준편차.")


def series(c, name):
    return RES[key_of(c)]["series"][name].astype(np.float64)   # (100, W): 마지막 100세대(101 ~ 200, 긴 실행은 901 ~ 1000)


def tsd(c, name, scale=100.0, d=2):
    x = series(c, name)
    return f"{np.nanmean(x)*scale:.{d}f} / {x.std(axis=0, ddof=1).mean()*scale:.{d}f}"


def trend(c, name, scale=100.0, d=2):
    x = series(c, name)
    return f"{(x[50:].mean() - x[:50].mean())*scale:+.{d}f}"


def switches(c, name):
    ids = series(c, name)
    return f"{(ids[1:] != ids[:-1]).sum(axis=0).mean():.1f}"


def changed(c, name):
    ids = series(c, name)
    return str(int((ids[0] != ids[-1]).sum()))


COLS_MOVE = [("전국 겹침0 %", 16, lambda c, g: tsd(c, "rej1_nat")),
             ("전국 겹침≤1 %", 16, lambda c, g: tsd(c, "rej2_nat")),
             ("이웃 겹침0 %", 16, lambda c, g: tsd(c, "rej1_nb")),
             ("이웃 겹침≤1 %", 16, lambda c, g: tsd(c, "rej2_nb")),
             ("1등 덕목 %", 16, lambda c, g: tsd(c, "vtop")),
             ("1등 묶음 %", 16, lambda c, g: tsd(c, "btop")),
             ("뒤-앞: 겹침≤1", 15, lambda c, g: trend(c, "rej2_nat")),
             ("뒤-앞: 1등덕목", 15, lambda c, g: trend(c, "vtop")),
             ("1등 덕목 바뀜", 14, lambda c, g: switches(c, "vtop_id")),
             ("상위3 바뀜", 11, lambda c, g: switches(c, "topk_id")),
             ("상위3 다른 세계", 16, lambda c, g: changed(c, "topk_id")),
             ("1등 묶음 다른 세계", 19, lambda c, g: changed(c, "btop_id"))]

MOVE_MEANING = ("101 ~ 200세대를 매 세대 잰 것. 앞의 여섯 칸은 '그 구간의 평균 / 한 세계 안에서의 시간 표준편차(세계 40개 평균)'.\n"
                "'뒤-앞' = 151~200세대 평균 - 101~150세대 평균(%p. 0에 가까우면 한쪽으로 흘러가는 중이 아니다).\n"
                "'1등 덕목 바뀜', '상위3 바뀜' = 100세대 동안 가장 강조되는 덕목 / 가장 강조되는 세 덕목의 짝이 바뀐 횟수(세계 평균).\n"
                "'상위3 다른 세계', '1등 묶음 다른 세계' = 101세대와 200세대에 상위 세 덕목 / 가장 흔한 묶음이 서로 다른 세계 수(40개 중).")


def own(c, kind, g, where="nat"):
    """조건의 잣대(m)로 본 '강조만' 못 받아들임. m 0이면 m 1 기준."""
    return S(c, f"rej{max(c['m'], 1)}_{where}_{kind}", g)


def bonus_rej(c, kind, g):
    """딱지 덤까지 넣은 실제 잣대: 같은 딱지 쌍은 겹침 m-1 미만, 다른 딱지 쌍은 겹침 m 미만이면 못 받아들인다."""
    mm = c["m"]
    live = np.where(np.isnan(S(c, "ov_nat_same", g)), np.nan, 0.0)
    if mm == 0 or (kind == "same" and mm == 1):
        return live
    return S(c, f"rej{mm-1}_nat_same", g) if kind == "same" else S(c, f"rej{mm}_nat_diff", g)


COLS_LAB_OV = [("전국 겹침: 같은 딱지", 22, lambda c, g: ms(S(c, "ov_nat_same", g), 1, 3)),
               ("다른 딱지", 14, lambda c, g: ms(S(c, "ov_nat_diff", g), 1, 3)),
               ("같은-다른", 14, lambda c, g: ms(S(c, "ov_nat_same", g) - S(c, "ov_nat_diff", g), 1, 3)),
               ("이웃 겹침: 같은 딱지", 24, lambda c, g: ms(S(c, "ov_nb_same", g), 1, 3)),
               ("다른 딱지", 14, lambda c, g: ms(S(c, "ov_nb_diff", g), 1, 3)),
               ("같은-다른", 14, lambda c, g: ms(S(c, "ov_nb_same", g) - S(c, "ov_nb_diff", g), 1, 3))]

LAB_OV_MEANING = ("강조만으로 본 평균 겹침을 같은 딱지 쌍과 다른 딱지 쌍으로 나눈 것. '같은-다른'이 0보다 크면 딱지를 따라 문화가 갈린 것이다.\n"
                  "전국 쌍은 사는 곳의 효과가 섞인다(같은 딱지가 모여 살면 저절로 닮는다). 이웃 쌍끼리의 '같은-다른'은 사는 곳을 맞춘 비교다.\n"
                  "한 딱지가 사라진 세계는 빼고 평균을 냈다.")

COLS_LAB_REJ = [("강조만: 같은 딱지 %", 21, lambda c, g: ms(own(c, "same", g), 100)),
                ("다른 딱지 %", 13, lambda c, g: ms(own(c, "diff", g), 100)),
                ("이웃 같은 %", 13, lambda c, g: ms(own(c, "same", g, "nb"), 100)),
                ("이웃 다른 %", 13, lambda c, g: ms(own(c, "diff", g, "nb"), 100)),
                ("덤 포함: 같은 딱지 %", 22, lambda c, g: ms(bonus_rej(c, "same", g), 100)),
                ("다른 딱지 %", 13, lambda c, g: ms(bonus_rej(c, "diff", g), 100)),
                ("벽에 막힘: 같은 딱지 %", 24, lambda c, g: ms(Fl(c, "blocked_same", g), 100)),
                ("다른 딱지 %", 13, lambda c, g: ms(Fl(c, "blocked_diff", g), 100))]

LAB_REJ_MEANING = ("'강조만' = 조건의 m 기준(벽 m1은 겹침0, 벽 m2는 겹침≤1. 벽 없음은 겹침0)으로 강조만 볼 때 못 받아들이는 쌍의 비율, 전국 쌍과 이웃 쌍.\n"
                   "'덤 포함' = 모델 안 사람들이 실제로 쓰는 잣대(같은 딱지면 겹침 하나 더)로 본 전국 쌍. 벽 m1에서 같은 딱지 쌍은 규칙상 늘 0이다.\n"
                   "'벽에 막힘' = 그 세대 아이들의 또래 만남 가운데 벽에 막힌 비율을 상대가 같은 딱지일 때와 다른 딱지일 때로 나눈 것.")

COLS_LAB_GEO = [("이웃이 같은 딱지 %", 20, lambda c, g: ms(S(c, "nb_same_frac", g), 100)),
                ("전국 쌍이 같은 딱지 %", 23, lambda c, g: ms(S(c, "nat_same_frac", g), 100)),
                ("이웃-전국 %p", 14, lambda c, g: ms(S(c, "nb_same_frac", g) - S(c, "nat_same_frac", g), 100)),
                ("부부가 같은 딱지 %", 20, lambda c, g: ms(S(c, "couple_same", g), 100)),
                ("적은 쪽 딱지 몫 %", 19, lambda c, g: ms(S(c, "label_minor", g), 100)),
                ("한 딱지가 사라진 세계", 23, lambda c, g: str(int((S(c, "label_minor", g) == 0).sum()))),
                ("자라며 딱지 바꾼 아이 %", 25, lambda c, g: ms(Fl(c, "relabel", g), 100))]

LAB_GEO_MEANING = ("이웃 쌍이 같은 딱지인 비율과 전국 쌍이 같은 딱지인 비율(딱지 몫이 한쪽으로 쏠리면 둘 다 오른다. 차이가 사는 곳의 갈림이다).\n"
                   "부부가 같은 딱지인 비율, 적은 쪽 딱지의 몫(처음 약 48%), 한 딱지가 아예 사라진 세계 수, 자라는 동안 딱지를 바꾼 아이(딱지2만).")

COLS_LOOK = [("전국 겹침0 %", 13, lambda c, g: ms(S(c, "rej1_nat", g), 100)),
             ("전국 겹침≤1 %", 14, lambda c, g: ms(S(c, "rej2_nat", g), 100)),
             ("이웃 겹침≤1 %", 14, lambda c, g: ms(S(c, "rej2_nb", g), 100)),
             ("묶음 수", 10, lambda c, g: ms(S(c, "n_bundle", g))),
             ("1등 묶음 %", 12, lambda c, g: ms(S(c, "btop", g), 100)),
             ("1등 덕목 %", 12, lambda c, g: ms(S(c, "vtop", g), 100)),
             ("2%↓ 덕목", 11, lambda c, g: ms(S(c, "v_gone", g), 1, 2)),
             ("세대차 겹침≤1 %", 16, lambda c, g: ms(Fl(c, "gap2_any", g), 100)),
             ("벽에 막힘 %", 13, lambda c, g: ms(Fl(c, "blocked", g), 100)),
             ("이웃-전국 겹침", 15, lambda c, g: ms(S(c, "ov_nb", g) - S(c, "ov_nat", g), 1, 3))]

LOOK_COLS_NOTE = ("열: 전국 쌍의 겹침0, 겹침≤1 / 이웃 쌍의 겹침≤1 / 몫 1% 이상 묶음 수 / 가장 흔한 묶음의 몫 / 가장 강조되는 덕목의 비율 /\n"
                  "2% 미만 덕목 수 / 자녀가 부모 하나라도와 겹침≤1인 비율 / 또래 만남이 벽에 막힌 비율 / 이웃 평균 겹침 - 전국 평균 겹침.")


def one_look(conds, labeler, title, meaning, g=200, lab_w=34):
    table(title, meaning, conds, labeler, COLS_LOOK, gens=(g,), lab_w=lab_w)


# ------------------------------------------------------------------ 지도
def draw_map(c, world=0, g=None):
    maps = RES[key_of(c)]["maps"]
    A = maps[max(maps) if g is None else g]["A"][world]
    L = A.shape[0]
    vals, cnt = np.unique(A, return_counts=True)
    order = np.argsort(-cnt)
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    sym, legend = {}, []
    sep = "" if c["F"] < 10 else ","
    for rank, i in enumerate(order):
        share = cnt[i] / A.size
        if rank < len(letters) and share >= 0.02:
            sym[int(vals[i])] = letters[rank]
            bits = sep.join(str(f + 1) for f in range(c["F"]) if (int(vals[i]) >> f) & 1)
            legend.append(f"{letters[rank]}={{{bits}}} {share*100:.0f}%")
    rows = ["".join(sym.get(int(x), "·") for x in A[y]) for y in range(L)]
    return rows, "  ".join(legend) if legend else "(몫 2% 이상인 묶음 없음)"


def maps_side(conds, labeler, world=0, gens=None):
    """conds를 나란히 그린다. gens를 주면 조건 하나(conds[0])를 세대별로 나란히 그린다."""
    if gens is None:
        blocks = [(labeler(c),) + draw_map(c, world) for c in conds]
    else:
        blocks = [(f"{labeler(conds[0])} {g}세대",) + draw_map(conds[0], world, g) for g in gens]
    L = len(blocks[0][1])
    w = max([L + 4] + [width(b[0]) + 3 for b in blocks])
    say("".join(pad(b[0], w, True) for b in blocks))
    for y in range(L):
        say("".join(pad(b[1][y], w, True) for b in blocks))
    for b in blocks:
        say(f"   {b[0]}: {b[2]}")
    say()


# ------------------------------------------------------------------ 본문
def report(total_secs):
    say("잣대 모델 — 결과 (기준일 2026-12-23)")
    say("사람마다 덕목 F가지 중 K가지를 '강조'하고, 그 강조가 남을 재는 잣대가 된다. 규칙은 walls_model.py 머리말에 있다.")
    say("글쓴이가 정한 것: 수신은 절대적 좋고 나쁨이 아니라 부모의 상태에 따라 갈린다 / 그래서 강조와 모자람이 생긴다 /")
    say("  다른 집단도 마찬가지다 / '안 겹치면 섞이지 않는다'는 벽을 처음 모델에 넣는다.")
    say("AI가 정한 것: 나머지 모든 규칙과 숫자(예시). 모델 안의 결과이고 [현실]에 관한 주장이 아니다.")
    say()
    say("읽는 법")
    say("  - 조건마다 세계 40개(씨앗만 다름), 200세대. '평균±표준편차'의 표준편차는 세계 40개 사이의 퍼짐이다.")
    say("  - 겹침 = 두 사람이 함께 강조하는 덕목 수(0 ~ 3). '겹침0' = m 1의 잣대로 서로 못 받아들이는 쌍, '겹침≤1' = m 2의 잣대로 못 받아들이는 쌍.")
    say("    벽 m1 조건에서 자기 잣대는 '겹침0' 열, 벽 m2 조건에서는 '겹침≤1' 열이다. 벽 없음(m0)은 견주려고 두 열을 다 잰다.")
    say("  - 전국 쌍 = 나라 안 서로 다른 두 어른의 모든 쌍. 이웃 쌍 = 거리 3 이내 다른 집에 사는 두 어른의 모든 쌍.")
    say("  - 혼인 가 = 나라 전체에서 무작위. 혼인 나 = 거리 3 이내에서 서로 '됨'인 상대 먼저, 없으면 이웃 아무나.")
    say("  - 0세대 = 처음 무작위 판. 무작위일 때의 값: 겹침0 17.9%(= 10/56), 겹침≤1 71.4%(= 40/56), 평균 겹침 1.125, 덕목마다 37.5%.")
    say(f"    (F 12면 겹침0 {84/220*100:.1f}%, 겹침≤1 {(84+108)/220*100:.1f}%, 평균 겹침 0.75, 덕목마다 25%.)")
    say("  - 물려받기의 무게 0.05 때문에, 부모가 똑같은 강조를 가져도 자녀의 19.7%는 부모에게 없는 덕목 하나를 갖고 태어난다(F 12면 31.7%).")
    say("    mu 0.01보다 훨씬 큰 '새것의 문'이다. 5장(보탬 가)에서 이 무게를 줄여 본다.")
    say("  - 세대 흐름(벽에 막힌 만남, 세대 차이, 혼인)은 그 세대 한 번의 값이다.")
    say("  - 1 ~ 4장은 명세에 있는 실험, 5 ~ 12장은 AI가 더한 실험이다(예상과 다른 결과가 규칙의 어디에서 나왔는지 가리려고).")
    say()

    lab1 = lambda c: f"{wall(c)} 혼인 {c['mar']} mu {c['mu']}"
    lab2 = lambda c: f"{LABN[c['label']]} {wall(c)} {c['mar']}"
    labS = lambda c: (f"딱지1 {wall(c)} 혼인 {c['mar']} L {c['L']}" if c["label"] else f"{wall(c)} 혼인 {c['mar']} L {c['L']}(집 {c['L']**2})")
    labF = lambda c: f"F {c['F']} {wall(c)} 혼인 {c['mar']}"
    labK = lambda c: f"F {c['F']} 무게 {c['leak']} mu {c['mu']} {wall(c)} {c['mar']}"
    labT = lambda c: f"F {c['F']} {wall(c)} {c['mar']} 처음 {c['start']}"

    # ------------------------------------------------------------ 0
    say("=" * 110)
    say("0. 한눈에 보기 (200세대)")
    say("   " + LOOK_COLS_NOTE.replace("\n", "\n   "))
    say("=" * 110)
    one_look(CORE, lab1, "표 0-1. 벽 없음 대 벽 있음, 혼인 가 대 나 (딱지 없음, L 20, F 8, mu 0.01)",
             "벽을 넣으면 나라가 갈라지는가(전국 겹침0, 겹침≤1이 커지는가), 묶음이 몇 개 남는가, 강조가 얼마나 쏠리는가.")
    say()
    one_look(GRID2_REF + GRID2, lab2, "표 0-2. 딱지 없음 대 딱지 있음 (L 20, F 8, mu 0.01)",
             "같은 벽에 딱지를 얹으면 위 값들이 달라지는가. 딱지별 갈등선은 2장의 표에 있다.")
    say()
    one_look(F12, labF, "표 0-3. 덕목이 많을 때 (F 12, L 20, mu 0.01)",
             "F 12의 무작위 판은 겹침0 38.2%, 겹침≤1 87.3%. 벽 m2에서 F 8과 정반대의 결과가 나온다(4장, 6장).")
    say()

    # ------------------------------------------------------------ 1
    say("=" * 110)
    say("1. 격자 1: 딱지 없음 (L 20 = 집 400, F 8, K 3)")
    say("=" * 110)
    table("표 1-1. 서로 못 받아들임",
          "어른 둘을 뽑았을 때 겹침이 0인 쌍, 1 이하인 쌍의 비율. 전국 쌍 / 이웃 쌍 / 부부. 오른쪽 둘은 그 세대 아이들의 또래 만남 가운데\n"
          "벽에 막힌 것과 실제로 강조를 바꾼 것의 비율. 0세대(처음 무작위 판)는 모든 조건이 같다: 겹침0 17.9%, 겹침≤1 71.4%.",
          GRID1, lab1, COLS_REJECT)
    table("표 1-2. 조각",
          "몫이 1% 이상인 강조 묶음의 수(처음 무작위 판은 56가지가 고루 1.8%씩), 가장 흔한 묶음의 몫, 묶음 유효 수(1 / 몫 제곱의 합),\n"
          "이웃끼리의 평균 겹침과 전국 무작위 쌍의 평균 겹침. '이웃-전국'이 크면 문화가 사는 곳을 따라 갈린 것이다.",
          GRID1, lab1, COLS_PIECES)
    table("표 1-3. 강조와 모자람", VIRT_MEANING, GRID1, lab1, COLS_VIRT)
    table("표 1-4. 세대 차이", GAP_MEANING, GRID1, lab1, COLS_GAP)
    table("표 1-5. 자리 잡은 뒤에도 움직이는가", MOVE_MEANING, GRID1, lab1, COLS_MOVE, gens=("101~200",))
    table("표 1-6. (AI가 더함) 벽은 왜 모으는가: 많이 강조되는 덕목이 더 늘어나는가", AMP_MEANING, GRID1, lab1, COLS_AMP, gens=("",))
    say()

    # ------------------------------------------------------------ 2
    say("=" * 110)
    say("2. 격자 2: 딱지 (L 20, F 8, mu 0.01). 딱지가 같으면 잣대에서 겹침 하나를 더 쳐 준다.")
    say("   딱지1 = 물려받음(인종 같은 것), 딱지2 = 물려받되 또래에게 배울 때 0.1로 바꿈(종교 같은 것),")
    say("   딱지3 = 태어날 때 반반, 집을 가로지름(성별 같은 것), 딱지4 = 3 + 같은 딱지의 부모를 더 닮음.")
    say("   맨 아래 두 조건(딱지4의 벽 없음)은 AI가 더한 대조다.")
    say("=" * 110)
    G2 = GRID2 + GRID2_M0
    table("표 2-1. 문화가 딱지를 따라 갈렸는가", LAB_OV_MEANING, G2, lab2, COLS_LAB_OV)
    table("표 2-2. 서로 못 받아들임을 딱지로 나누면", LAB_REJ_MEANING, G2, lab2, COLS_LAB_REJ)
    table("표 2-3. 딱지가 사는 곳과 혼인으로 갈리는가", LAB_GEO_MEANING, G2, lab2, COLS_LAB_GEO)
    G2all = GRID2_REF + GRID2 + GRID2_M0
    table("표 2-4. 서로 못 받아들임 (딱지 없음 네 조건을 맨 위에 다시 적음)",
          "표 1-1과 같은 것. 강조만으로 잰다(딱지 덤 없이).", G2all, lab2, COLS_REJECT)
    table("표 2-5. 조각", "표 1-2와 같은 것.", G2all, lab2, COLS_PIECES)
    table("표 2-6. 강조와 모자람", "표 1-3과 같은 것.", G2all, lab2, COLS_VIRT)
    table("표 2-7. 세대 차이", "표 1-4와 같은 것.", G2all, lab2, COLS_GAP)
    table("표 2-8. 자리 잡은 뒤에도 움직이는가", MOVE_MEANING, G2all, lab2, COLS_MOVE, gens=("101~200",))
    say()

    # ------------------------------------------------------------ 3
    say("=" * 110)
    say("3. 규모: L 10(집 100), 20(집 400), 40(집 1,600). F 8, 딱지 없음, mu 0.01. 마지막에 딱지1의 벽 m2.")
    say("=" * 110)
    SC = SCALE + SCALE_LAB
    table("표 3-1. 서로 못 받아들임", "표 1-1과 같은 것. 규모가 커지면 평균과 세계 사이 퍼짐(±)이 어떻게 달라지는가.", SC, labS, COLS_REJECT)
    table("표 3-2. 조각", "표 1-2와 같은 것. '몫 1%↑ 묶음 수'는 사람 수가 달라도 같은 기준(1%)이다.", SC, labS, COLS_PIECES)
    table("표 3-3. 강조와 모자람", "표 1-3과 같은 것.", SC, labS, COLS_VIRT)
    table("표 3-4. 세대 차이", "표 1-4와 같은 것.", SC, labS, COLS_GAP)
    table("표 3-5. 자리 잡은 뒤에도 움직이는가", MOVE_MEANING, SC, labS, COLS_MOVE, gens=("101~200",))
    table("표 3-6. 딱지1(물려받음), 벽 m2의 갈등선을 규모별로", "표 2-1과 같은 것.", SCALE_LAB, labS, COLS_LAB_OV)
    table("표 3-7. 딱지1, 벽 m2에서 딱지가 사는 곳과 혼인으로 갈리는가", "표 2-3과 같은 것.", SCALE_LAB, labS, COLS_LAB_GEO)
    say()

    # ------------------------------------------------------------ 4
    say("=" * 110)
    say("4. 덕목이 많을 때: F 12, K 3 (L 20, 딱지 없음, mu 0.01). 견주려고 F 8의 같은 조건을 아래에 다시 적는다.")
    say(f"   F 12의 처음 무작위 판: 겹침0 {84/220*100:.1f}%, 겹침≤1 {(84+108)/220*100:.1f}%, 평균 겹침 0.75, 묶음 220가지(저마다 0.45%).")
    say("   벽 없음(m 0)은 명세에 없던 것을 AI가 대조로 더했다.")
    say("=" * 110)
    FF = F12 + CORE
    table("표 4-1. 서로 못 받아들임", "표 1-1과 같은 것.", FF, labF, COLS_REJECT)
    table("표 4-2. 조각", "표 1-2와 같은 것.", FF, labF, COLS_PIECES)
    table("표 4-3. 강조와 모자람", "표 1-3과 같은 것.", FF, labF, COLS_VIRT)
    table("표 4-4. 세대 차이", "표 1-4와 같은 것.", FF, labF, COLS_GAP)
    table("표 4-5. 자리 잡은 뒤에도 움직이는가", MOVE_MEANING, FF, labF, COLS_MOVE, gens=("101~200",))
    table("표 4-6. (AI가 더함) 많이 강조되는 덕목이 더 늘어나는가", AMP_MEANING, FF, labF, COLS_AMP, gens=("",))
    say()

    # ------------------------------------------------------------ 5
    say("=" * 110)
    say("5. 보탬 가(AI가 더함): '부모 아무도 강조하지 않은 덕목'의 무게 0.05를 줄이면")
    say("   무게 0.05 = 명세 그대로. 0.005 = 열 배 줄임. 0 = 부모에게 없는 덕목은 mu로만 들어옴. 마지막 묶음은 무게 0, mu 0(새것이 전혀 없음).")
    say("   L 20, 딱지 없음. F 8과 F 12.")
    say("=" * 110)
    one_look(LEAK8, labK, "표 5-1. 한눈에: F 8 (200세대)", "표 0-1과 같은 열. 새것의 문을 좁히면 벽 없음과 벽 있음이 어떻게 달라지는가.", lab_w=38)
    say()
    one_look(LEAK12, labK, "표 5-2. 한눈에: F 12 (200세대)", "표 0-1과 같은 열. F 12의 벽 m1, m2에서 새것의 문을 좁히면.", lab_w=38)
    say()
    LK = LEAK8[6:] + LEAK12[4:]
    table("표 5-3. 서로 못 받아들임", "표 1-1과 같은 것.", LK, labK, COLS_REJECT, lab_w=38)
    table("표 5-4. 조각", "표 1-2와 같은 것.", LK, labK, COLS_PIECES, lab_w=38)
    table("표 5-5. 강조와 모자람", "표 1-3과 같은 것.", LK, labK, COLS_VIRT, lab_w=38)
    table("표 5-6. 세대 차이", "표 1-4와 같은 것.", LK, labK, COLS_GAP, lab_w=38)
    table("표 5-7. 자리 잡은 뒤에도 움직이는가", MOVE_MEANING, LK, labK, COLS_MOVE, gens=("101~200",), lab_w=38)
    say()

    # ------------------------------------------------------------ 6
    say("=" * 110)
    say("6. 보탬 나(AI가 더함): 벽 m2에서 덕목 수 F를 8 ~ 12로 (L 20, 딱지 없음, 무게 0.05, mu 0.01)")
    say("   F가 커지면 처음 무작위 판에서 서로 '됨'인 쌍(겹침 2 이상)이 줄어든다: "
        + ", ".join(f"F {F} {100*(1 + 3*(F-3))/(F*(F-1)*(F-2)/6):.1f}%" for F in (8, 9, 10, 11, 12)) + ".")
    say("=" * 110)
    one_look(FSWEEP, labF, "표 6-1. 한눈에 (200세대)", "벽 m2가 나라를 한 묶음으로 모으는 쪽에서 서로 못 받아들이는 채로 두는 쪽으로 넘어가는 자리.")
    say()
    table("표 6-2. 서로 못 받아들임", "표 1-1과 같은 것.", FSWEEP, labF, COLS_REJECT)
    table("표 6-3. 조각", "표 1-2와 같은 것.", FSWEEP, labF, COLS_PIECES)
    table("표 6-4. 세대 차이", "표 1-4와 같은 것.", FSWEEP, labF, COLS_GAP)
    table("표 6-5. 자리 잡은 뒤에도 움직이는가", MOVE_MEANING, FSWEEP, labF, COLS_MOVE, gens=("101~200",))
    table("표 6-6. 많이 강조되는 덕목이 더 늘어나는가", AMP_MEANING, FSWEEP, labF, COLS_AMP, gens=("",))
    say()

    # ------------------------------------------------------------ 7
    say("=" * 110)
    say("7. 보탬 다(AI가 더함): 처음 판이 '모두 같은 묶음'인 나라 (L 20, 딱지 없음, 무게 0.05, mu 0.01)")
    say("   같은 규칙인데 처음만 다르다. 두 줄(처음 무작위 / 처음 같음)이 200세대에 같아지면 처음은 잊힌 것이고, 다르면 처음이 끝을 정한 것이다.")
    say("=" * 110)
    one_look(START, labT, "표 7-1. 한눈에 (200세대)", "표 0-1과 같은 열.", lab_w=36)
    say()
    table("표 7-2. 서로 못 받아들임", "표 1-1과 같은 것.", START, labT, COLS_REJECT, lab_w=36)
    table("표 7-3. 조각", "표 1-2와 같은 것.", START, labT, COLS_PIECES, lab_w=36)
    table("표 7-4. 자리 잡은 뒤에도 움직이는가", MOVE_MEANING, START, labT, COLS_MOVE, gens=("101~200",), lab_w=36)
    say()

    # ------------------------------------------------------------ 8
    say("=" * 110)
    say("8. 보탬 라(AI가 더함): 부부가 늘 A와 B인 딱지 (L 20, F 8, 무게 0.05, mu 0.01)")
    say("   딱지 3, 4는 '혼인에 영향을 주지 않는다'고 단순화해서 부부의 절반이 같은 딱지다. 여기서는 집마다 남는 아이가 A, 떠나는 아이가 B라서")
    say("   부부가 늘 A와 B다(딱지5). 딱지6은 여기에 '같은 딱지의 부모를 더 닮음'(무게 2 / 0.5)을 얹은 것이다. 견주려고 딱지 3, 4를 위에 다시 적는다.")
    say("=" * 110)
    one_look(GENDER, lab2, "표 8-1. 한눈에 (200세대)", "표 0-1과 같은 열.")
    say()
    table("표 8-2. 문화가 딱지를 따라 갈렸는가", LAB_OV_MEANING, GENDER, lab2, COLS_LAB_OV)
    table("표 8-3. 서로 못 받아들임을 딱지로 나누면", LAB_REJ_MEANING, GENDER, lab2, COLS_LAB_REJ)
    say()

    # ------------------------------------------------------------ 9
    say("=" * 110)
    say("9. 보탬 마(AI가 더함): 더 길게, 1,000세대 (L 20, 벽 m2, 딱지 없음, 무게 0.05, mu 0.01)")
    say("   200세대에 '서로 못 받아들이는 채로' 있던 나라(F 11, F 12의 처음 무작위)와 '모인 채로' 있던 나라(F 12의 처음 같음)가 더 가면 달라지는가.")
    say("=" * 110)
    labL = lambda c: f"F {c['F']} {wall(c)} {c['mar']} 처음 {c['start']}"
    table("표 9-1. 한눈에", "표 0-1과 같은 열을 200, 400, 600, 800, 1,000세대에서.", LONG, labL, COLS_LOOK, gens=LONG_CPS[3:], lab_w=36)
    say("표 9-2. 세계 하나하나: 1,000세대에 전국 겹침≤1이 50% 미만인(= 모인) 세계 수")
    say("   뜻: 평균이 아니라 세계 40개가 저마다 어느 쪽에 있는지. 세대가 지나며 수가 늘면 '못 받아들이는 나라'가 하나씩 모이는 쪽으로 넘어간 것이다.")
    say(pad("조건", 36, True) + "".join(pad(f"{g}세대", 10) for g in LONG_CPS))
    for c in LONG:
        say(pad(labL(c), 36, True) + "".join(pad(f"{int((S(c, 'rej2_nat', g) < 0.5).sum())}/40", 10) for g in LONG_CPS))
    say()
    table("표 9-3. 마지막 100세대(901 ~ 1,000)에도 움직이는가", MOVE_MEANING.replace("101 ~ 200세대", "901 ~ 1,000세대").replace("151~200세대 평균 - 101~150세대 평균", "951~1,000세대 평균 - 901~950세대 평균").replace("101세대와 200세대", "901세대와 1,000세대"),
          LONG, labL, COLS_MOVE, gens=("901~1000",), lab_w=36)
    say()

    # ------------------------------------------------------------ 10
    say("=" * 110)
    say(f"10. 보탬 바(AI가 더함): 더 큰 판, L 80(집 6,400). F 8, 딱지 없음, 무게 0.05, mu 0.01. L 80만 세계 {BIG_RUNS}개(나머지는 40개).")
    say("    L 40의 혼인 나, 벽 m2에서 25세대에 이웃끼리만 닮은 때(이웃-전국 겹침이 큼)가 있었다. 판이 더 크면 그 조각이 더 오래 가는가.")
    say("=" * 110)
    BG = [x for pair in zip(BIG_REF, BIG) for x in pair]
    labB = lambda c: f"{wall(c)} 혼인 {c['mar']} L {c['L']}"
    table("표 10-1. 한눈에: 25, 50, 100, 200세대", "표 0-1과 같은 열. '이웃 겹침≤1'이 '전국 겹침≤1'보다 뚜렷이 작고 '이웃-전국 겹침'이 크면 사는 곳에 따라 조각난 것이다.",
          BG, labB, COLS_LOOK)
    table("표 10-2. 조각", "표 1-2와 같은 것.", BG, labB, COLS_PIECES)
    say()

    # ------------------------------------------------------------ 11
    say("=" * 110)
    say("11. 보탬 사(AI가 더함): 잣대를 '집에서 받은 처음 강조'가 아니라 '그때그때 자기가 가진 강조'로 삼으면 (L 20, F 8, 딱지 없음, 무게 0.05, mu 0.01)")
    say("    명세의 잣대는 집에서 받은 처음 강조로 굳는다(자라며 내 강조가 바뀌어도 남을 재는 눈은 그대로다). 여기서는 그 약속 하나만 빼서,")
    say("    아이가 또래를 만날 때마다 그때 자기가 가진 강조로 상대를 잰다. 그러면 '내가 너를 됨으로 봄'과 '네가 나를 됨으로 봄'이 늘 같아진다.")
    say("    벽 없음은 잣대를 쓰지 않으므로 두 경우가 같다(견주려고 위에 다시 적는다).")
    say("=" * 110)
    labY = lambda c: f"{wall(c)} 혼인 {c['mar']} 잣대 {c['yard']}"
    YY = YARD_REF[:2] + [x for pair in zip(YARD_REF[2:], YARD) for x in pair]
    one_look(YY, labY, "표 11-1. 한눈에 (200세대)",
             "표 0-1과 같은 열. 같은 벽인데 잣대가 굳지 않으면 나라가 모이는가, 갈라지는가, 벽 없음과 같아지는가.")
    say()
    table("표 11-2. 많이 강조되는 덕목이 더 늘어나는가", AMP_MEANING, YY, labY, COLS_AMP, gens=("",))
    table("표 11-3. 서로 못 받아들임", "표 1-1과 같은 것.", YY[2:], labY, COLS_REJECT)
    table("표 11-4. 조각", "표 1-2와 같은 것.", YY[2:], labY, COLS_PIECES)
    say()

    # ------------------------------------------------------------ 12
    say("=" * 110)
    say("12. 보탬 아(AI가 더함): 벽이 실제로 막는 나라에 딱지를 얹으면 (F 12, 벽 m2, L 20, 무게 0.05, mu 0.01)")
    say("    격자 2(F 8)에서는 또래 만남 가운데 벽에 막힌 것이 3 ~ 8%뿐이었다. '딱지가 갈등선이 되지 않았다'는 결과가 벽이 약해서인지 가리려고,")
    say("    딱지 없이는 만남의 85%가 벽에 막히고 나라가 모이지 않던 조건(F 12, 벽 m2)에 딱지 네 가지를 얹는다.")
    say("    견주려고 딱지 없는 F 12의 벽 m1, m2를 위에 다시 적는다. 같은 딱지끼리는 벽 m2가 사실상 m1이 된다(겹침 하나를 더 쳐 주므로).")
    say("=" * 110)
    labFL = lambda c: f"F {c['F']} {LABN[c['label']]} {wall(c)} {c['mar']}"
    one_look(F12LAB_REF + F12LAB, labFL, "표 12-1. 한눈에 (200세대)",
             "표 0-1과 같은 열. 딱지를 얹으면 나라가 더 갈라지는가, 덜 갈라지는가.", lab_w=36)
    say()
    table("표 12-2. 문화가 딱지를 따라 갈렸는가", LAB_OV_MEANING, F12LAB, labFL, COLS_LAB_OV, lab_w=36)
    table("표 12-3. 서로 못 받아들임을 딱지로 나누면", LAB_REJ_MEANING, F12LAB, labFL, COLS_LAB_REJ, lab_w=36)
    table("표 12-4. 딱지가 사는 곳과 혼인으로 갈리는가", LAB_GEO_MEANING, F12LAB, labFL, COLS_LAB_GEO, gens=(200,), lab_w=36)
    say()

    # ------------------------------------------------------------ 13
    say("=" * 110)
    say("13. 지도 (200세대, 세계 하나. 칸 = 그 집에 남은 쪽 어른의 강조 묶음)")
    say("   뜻: 글자 하나가 묶음 하나다(그 세계에서 흔한 순서로 A, B, C ...). 몫 2% 미만인 묶음은 '·'. 지도마다 글자의 뜻이 다르다.")
    say("       같은 글자가 덩어리로 모여 있으면 문화가 사는 곳을 따라 갈린 것이고, 고루 섞여 있으면 아니다.")
    say("=" * 110)
    labM = lambda c: (f"F{c['F']} {wall(c)} {c['mar']} L{c['L']}" + (f" 무게{c['leak']}" if c["leak"] != 0.05 else "")
                      + (f" mu{c['mu']}" if c["mu"] != 0.01 else ""))
    say("L 20, F 8, 딱지 없음, 무게 0.05, mu 0.01")
    maps_side(CORE, labM)
    say("L 40, F 8, 딱지 없음, 무게 0.05, mu 0.01: 혼인 나")
    maps_side([cond(L=40, m=m, mar="나") for m in MS], labM)
    say("L 40: 혼인 가")
    maps_side([cond(L=40, m=m, mar="가") for m in MS], labM)
    say("L 40, 벽 m2, 혼인 나: 같은 세계를 25, 50, 200세대에 (조각이 생겼다가 사라지는가)")
    maps_side([cond(L=40, m=2, mar="나")], labM, gens=(25, 50, 200))
    say("L 40, 벽 m2, 혼인 가: 같은 세계를 25, 50, 200세대에")
    maps_side([cond(L=40, m=2, mar="가")], labM, gens=(25, 50, 200))
    say("L 80, 벽 m2, 혼인 나: 같은 세계를 25, 100세대에 (보탬 바)")
    maps_side([cond(L=80, m=2, mar="나", runs=BIG_RUNS)], labM, gens=(25, 100))
    say("L 20, F 8, 무게 0 · mu 0.01 (보탬 가)")
    maps_side([cond(m=m, mar=mar, leak=0.0) for m in MS for mar in MARS], labM)
    say("L 20, F 8, 무게 0 · mu 0 (보탬 가. 새것이 전혀 없음)")
    maps_side([cond(m=m, mar=mar, leak=0.0, mu=0.0) for m in MS for mar in MARS], labM)
    say("L 20, F 8, 잣대 '지금' (보탬 사)")
    maps_side(YARD, lambda c: labM(c) + " 잣대지금")
    say("L 20, F 12 (4장, 보탬 가)")
    maps_side([cond(F=12, m=1, mar="나"), cond(F=12, m=2, mar="가"), cond(F=12, m=2, mar="나"),
               cond(F=12, m=2, mar="가", leak=0.0), cond(F=12, m=2, mar="나", leak=0.0),
               cond(F=12, m=2, mar="나", leak=0.0, mu=0.0)], labM)
    say()

    # ------------------------------------------------------------ 14
    say("=" * 110)
    say("14. 돌린 기록")
    say("=" * 110)
    far = [float(np.nanmean(RES[key_of(c)]["flow"]["mar_far"]["평균"])) for c in all_conds() if c["mar"] == "나"]
    say(f"  조건 {len(RES)}개, 조건마다 세계 {RUNS}개(보탬 바의 L 80은 {BIG_RUNS}개), {GENS}세대(보탬 마의 {len(LONG)}개 조건만 {LONG_GENS}세대). 강조가 K가지가 아닌 사람이 생기면 멈추게 해 두었고, 멈춘 조건은 없다.")
    say(f"  혼인 (나)에서 거리 3 밖으로 밀려난 혼인: 조건별 평균의 최댓값 {max(far)*100:.4f}% (0이면 모든 혼인이 거리 3 이내).")
    secs = sorted(((RES[k]['secs'], k) for k in RES), reverse=True)
    say(f"  조건 하나에 걸린 시간: 가장 긴 것 {secs[0][0]:.0f}초({secs[0][1]}), 가운데 {secs[len(secs)//2][0]:.0f}초. 한꺼번에 {WORKERS}개씩 돌렸다.")
    say(f"  전체 걸린 시간: {total_secs:.0f}초 (2026-12-23. 표만 다시 찍은 경우에는 처음 돌린 때의 값).")
    flush()


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    t0 = time.time()
    if "--표만" in sys.argv:
        with open(CACHE, "rb") as f:
            saved = pickle.load(f)
        RES.update(saved["res"])
        total = saved["secs"]
    else:
        conds = all_conds()
        conds.sort(key=lambda c: -(c["L"] ** 2) * c["gens"] * c["runs"] * (1.3 if c["mar"] == "나" else 1.0))
        print(f"조건 {len(conds)}개를 돌린다", flush=True)
        with Pool(WORKERS) as pool:
            for i, (k, r) in enumerate(pool.imap_unordered(run_cond, conds)):
                RES[k] = r
                print(f"  [{i+1}/{len(conds)}] {k}  {r['secs']:.0f}초  (누적 {time.time()-t0:.0f}초)", flush=True)
        total = time.time() - t0
        with open(CACHE, "wb") as f:
            pickle.dump(dict(res=RES, secs=total), f)
    report(total)
    print(f"끝. {time.time()-t0:.0f}초", flush=True)


if __name__ == "__main__":
    main()
