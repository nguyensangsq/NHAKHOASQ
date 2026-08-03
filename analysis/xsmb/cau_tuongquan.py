#!/usr/bin/env python3
"""
Tương quan giữa các cầu XSMB: khi cầu A xịt thì cầu B có hay trúng không?

Tầng 1 — bảng trúng/xịt từng ngày trong một khoảng ngắn (mặc định 10–20/07/2026)
Tầng 2 — ma trận tương quan từng cặp cầu trên chính khoảng đó
Tầng 3 — kiểm lại đúng các cặp đó trên toàn lịch sử để biết có thật hay không

    python3 cau_tuongquan.py [start YYYY-MM-DD] [end YYYY-MM-DD] [csv]

Voter đều là cầu 3 số để so sánh công bằng:
  CauCu, CauX, CauY (skill xsmb-3-cau) + Bo1..Bo10 (loc-bo-10-bt) + BoTop3
"""
import math, sys, statistics
from collections import Counter, defaultdict
from datetime import date

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import importlib
_m = importlib.import_module('cau_overlap')
rows, N = _m.rows, len(_m.rows)
pair, BO = _m.pair, _m.BO

START = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date(2026, 7, 10)
END   = date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else date(2026, 7, 20)

# ── 14 cầu, mỗi cầu 3 số ──────────────────────────────────────────────────────
def f_cau(defs):
    return lambda i: [pair(rows[i], a, b) for a, b in defs]

def f_bo(name):
    return lambda i: [pair(rows[i], a, b) for a, b in BO[name]]

def f_botop3(i):
    vals = [pair(rows[i], a, b) for prs in BO.values() for a, b in prs]
    return [n for n, _ in sorted(Counter(vals).items(), key=lambda x: (-x[1], x[0]))[:3]]

CAUS = ([('CầuCũ', f_cau(_m.CAU_CU)), ('CầuX', f_cau(_m.CAU_X)), ('CầuY', f_cau(_m.CAU_Y))]
        + [(f'Bộ{k}', f_bo(f'Bo{k}')) for k in range(1, 11)]
        + [('BộTop3', f_botop3)])
NAMES = [n for n, _ in CAUS]
IDX = {n: i for i, n in enumerate(NAMES)}

def hits_at(i):
    """{tên cầu: (3 số, số con trúng ngày i+1)}"""
    nxt = rows[i + 1]['loto']
    return {n: (nums := f(i), sum(1 for x in nums if x in nxt)) for n, f in CAUS}

# ── Tầng 1: bảng ngày ─────────────────────────────────────────────────────────
idxs = [i for i in range(N - 1)
        if START <= rows[i]['date'] <= END and (rows[i + 1]['date'] - rows[i]['date']).days == 1]
if not idxs:
    sys.exit(f"Không có ngày nào trong khoảng {START} → {END}")

daily = [(i, hits_at(i)) for i in idxs]

print(f"# Tương quan các cầu — nguồn {rows[idxs[0]]['date']:%d/%m} → {rows[idxs[-1]]['date']:%d/%m/%Y}"
      f" ({len(idxs)} ngày)\n")

print("## 1. Ba số của từng cầu và kết quả từng ngày\n")
print("| Nguồn → Đích | " + " | ".join(NAMES) + " |")
print("|" + "---|" * (len(NAMES) + 1))
for i, h in daily:
    cells = []
    for n in NAMES:
        nums, k = h[n]
        mark = "✅" if k else "❌"
        cells.append(f"{','.join(nums)} {mark}{k if k else ''}")
    print(f"| {rows[i]['date']:%d/%m}→{rows[i+1]['date']:%d/%m} | " + " | ".join(cells) + " |")

print("\n## 2. Tổng kết từng cầu trong khoảng\n")
print("| Cầu | Ngày trúng ≥1 | Tỉ lệ ngày | Tổng con trúng /33 | Tỉ lệ con |")
print("|---|---|---|---|---|")
tot_days = len(daily)
summary = {}
for n in NAMES:
    d = sum(1 for _, h in daily if h[n][1] > 0)
    c = sum(h[n][1] for _, h in daily)
    summary[n] = (d, c)
    print(f"| {n} | {d}/{tot_days} | {d/tot_days*100:.0f}% | {c}/{tot_days*3} | {c/(tot_days*3)*100:.1f}% |")

# ── Tầng 2: tương quan cặp trong khoảng ───────────────────────────────────────
def contingency(seq_a, seq_b):
    n11 = sum(1 for a, b in zip(seq_a, seq_b) if a and b)
    n10 = sum(1 for a, b in zip(seq_a, seq_b) if a and not b)
    n01 = sum(1 for a, b in zip(seq_a, seq_b) if not a and b)
    n00 = sum(1 for a, b in zip(seq_a, seq_b) if not a and not b)
    return n11, n10, n01, n00

def phi(n11, n10, n01, n00):
    den = math.sqrt((n11+n10)*(n01+n00)*(n11+n01)*(n10+n00))
    return 0.0 if den == 0 else (n11*n00 - n10*n01)/den

BIN = {n: [1 if h[n][1] > 0 else 0 for _, h in daily] for n in NAMES}
pairs_short = {}
for a in range(len(NAMES)):
    for b in range(a+1, len(NAMES)):
        A, B = NAMES[a], NAMES[b]
        c = contingency(BIN[A], BIN[B])
        pairs_short[(A, B)] = (c, phi(*c))

print("\n## 3. Tương quan từng cặp trong khoảng (ngày trúng ≥1 con)\n")
print("Ký hiệu: **A✅B✅** = cùng trúng | **A✅B❌** = A trúng B xịt | **A❌B✅** = A xịt B trúng | **A❌B❌** = cùng xịt\n")
print("| Cặp cầu | A✅B✅ | A✅B❌ | A❌B✅ | A❌B❌ | phi | Kiểu |")
print("|---|---|---|---|---|---|---|")
srt = sorted(pairs_short.items(), key=lambda x: x[1][1])
show = srt[:8] + srt[-8:]
seen = set()
for (A, B), ((n11, n10, n01, n00), ph) in show:
    if (A, B) in seen: continue
    seen.add((A, B))
    kind = "BÙ NHAU (A xịt B trúng)" if ph < -0.3 else ("CÙNG NHỊP" if ph > 0.3 else "không rõ")
    print(f"| {A} + {B} | {n11} | {n10} | {n01} | {n00} | {ph:+.3f} | {kind} |")

print("\n## 3b. Riêng 3 cầu chính Cũ / X / Y trong khoảng — bảng chéo đầy đủ\n")
print("| Cặp | Cùng ✅ | A✅ B❌ | A❌ B✅ | Cùng ❌ | phi |")
print("|---|---|---|---|---|---|")
for A, B in (('CầuCũ','CầuX'), ('CầuCũ','CầuY'), ('CầuX','CầuY')):
    (n11, n10, n01, n00), ph = pairs_short[(A, B)]
    print(f"| {A} + {B} | {n11} | {n10} | {n01} | {n00} | {ph:+.3f} |")
n_none = sum(1 for _, h in daily if all(h[n][1] == 0 for n in ('CầuCũ','CầuX','CầuY')))
n_all = sum(1 for _, h in daily if all(h[n][1] > 0 for n in ('CầuCũ','CầuX','CầuY')))
print(f"\n- Số ngày cả 3 cầu cùng XỊT: **{n_none}/{tot_days}**")
print(f"- Số ngày cả 3 cầu cùng TRÚNG: **{n_all}/{tot_days}**")

# ── Tầng 3: kiểm lại trên toàn lịch sử ────────────────────────────────────────
print("\n## 4. Kiểm lại CHÍNH các cặp đó trên toàn lịch sử\n")
all_idx = [i for i in range(N-1)
           if rows[i]['date'] >= date(2006,1,1) and (rows[i+1]['date']-rows[i]['date']).days == 1]
BINL = {n: [] for n in NAMES}
for i in all_idx:
    nxt = rows[i+1]['loto']
    for n, f in CAUS:
        BINL[n].append(1 if any(x in nxt for x in f(i)) else 0)

print("| Cầu | Tỉ lệ ngày trúng ≥1 (20 năm) |")
print("|---|---|")
for n in NAMES:
    s = sum(BINL[n])
    print(f"| {n} | {s}/{len(all_idx)} = {s/len(all_idx)*100:.2f}% |")

allpairs = {}
for a in range(len(NAMES)):
    for b in range(a+1, len(NAMES)):
        A, B = NAMES[a], NAMES[b]
        c = contingency(BINL[A], BINL[B])
        n = sum(c)
        ph = phi(*c)
        z = ph * math.sqrt(n)          # chi-square 1 bậc tự do: n*phi² ~ χ², z = phi*sqrt(n)
        allpairs[(A, B)] = (c, ph, z)

npairs = len(allpairs)
thr = abs(statistics.NormalDist().inv_cdf(1 - 0.05/(2*npairs)))

print(f"\n### 4a. Các cặp nổi bật ở khoảng 11 ngày — soi lại trên {len(all_idx)} ngày\n")
print("| Cặp cầu | phi (11 ngày) | phi (20 năm) | z | Vượt ngưỡng? |")
print("|---|---|---|---|---|")
for (A, B), (_, ph_s) in show:
    c, ph_l, z = allpairs[(A, B)]
    print(f"| {A} + {B} | {ph_s:+.3f} | {ph_l:+.4f} | {z:+.2f} | "
          f"{'CÓ' if abs(z) > thr else 'không'} |")

print(f"\n### 4b. Toàn bộ {npairs} cặp trên 20 năm\n")
srt_l = sorted(allpairs.items(), key=lambda x: x[1][2])
print("| Cặp cầu | A✅B✅ | A✅B❌ | A❌B✅ | A❌B❌ | phi | z |")
print("|---|---|---|---|---|---|---|")
for (A, B), ((n11, n10, n01, n00), ph, z) in srt_l[:5] + srt_l[-5:]:
    print(f"| {A} + {B} | {n11} | {n10} | {n01} | {n00} | {ph:+.4f} | {z:+.2f} |")

sig = [k for k, v in allpairs.items() if abs(v[2]) > thr]
print(f"\n- Số cặp kiểm định: {npairs} | Ngưỡng Bonferroni (α=0,05): |z| > {thr:.2f}")
print(f"- |z| lớn nhất: {max(abs(v[2]) for v in allpairs.values()):.2f}")
print(f"- Số cặp vượt ngưỡng: {len(sig)}" + (f" → {sig}" if sig else ""))

# ── Tầng 5: mô phỏng — 11 ngày thì phi dao động cỡ nào do ngẫu nhiên? ─────────
print("\n## 5. Với chỉ 11 ngày, |phi| bao nhiêu là 'bình thường'?\n")
import random
random.seed(0)
p = statistics.mean(sum(BINL[n])/len(all_idx) for n in NAMES)
mx = []
for _ in range(20000):
    A = [1 if random.random() < p else 0 for _ in range(tot_days)]
    best = 0.0
    for _ in range(len(NAMES)-1):
        B = [1 if random.random() < p else 0 for _ in range(tot_days)]
        best = max(best, abs(phi(*contingency(A, B))))
    mx.append(best)
mx.sort()
print(f"Mô phỏng 20.000 lần, 2 cầu HOÀN TOÀN NGẪU NHIÊN độc lập, p={p:.3f}, {tot_days} ngày:")
print(f"- |phi| trung vị của cặp 'đẹp nhất' trong {len(NAMES)} cầu: {mx[len(mx)//2]:.3f}")
print(f"- |phi| ngưỡng 95%: {mx[int(len(mx)*0.95)]:.3f}")
print(f"- |phi| ngưỡng 99%: {mx[int(len(mx)*0.99)]:.3f}")
print(f"\n→ Trong {tot_days} ngày, chỉ cần |phi| dưới ngưỡng 95% thì 'quy luật bù nhau' quan sát được"
      f" hoàn toàn giải thích được bằng ngẫu nhiên.")

# ── Tầng 6: ghép 2 cầu có bù nhau thật không? ─────────────────────────────────
print("\n## 6. Ghép 2 cầu (6 số) — tỉ lệ ngày có ít nhất 1 con về, trên 20 năm\n")
print("Nếu 2 cầu thật sự BÙ NHAU thì tỉ lệ gộp phải CAO HƠN mức 'độc lập'.\n")
print("| Cặp cầu | Cầu A | Cầu B | Gộp thực tế | Nếu độc lập | Chênh |")
print("|---|---|---|---|---|---|")
rows_out = []
for (A, B) in allpairs:
    a = sum(BINL[A]) / len(all_idx)
    b = sum(BINL[B]) / len(all_idx)
    both = sum(1 for x, y in zip(BINL[A], BINL[B]) if x or y) / len(all_idx)
    indep = 1 - (1 - a) * (1 - b)
    rows_out.append((both - indep, A, B, a, b, both, indep))
rows_out.sort(reverse=True)
for d, A, B, a, b, both, indep in rows_out[:5] + rows_out[-5:]:
    print(f"| {A} + {B} | {a*100:.1f}% | {b*100:.1f}% | {both*100:.2f}% | {indep*100:.2f}% | {d*100:+.2f} đ.p |")
best = max(abs(r[0]) for r in rows_out)
print(f"\n→ Chênh lệch lớn nhất trong {len(rows_out)} cặp chỉ là **{best*100:.2f} điểm phần trăm**"
      f" — không cặp nào bù nhau đủ để thay đổi cách chơi.")
