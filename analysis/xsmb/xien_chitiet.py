#!/usr/bin/env python3
"""
Liệt kê SỐ CỤ THỂ của các xiên 2 và thống kê mô tả chi tiết tần suất.

    python3 xien_chitiet.py [start YYYY-MM-DD] [end YYYY-MM-DD]

Ra 6 bảng:
  1. Số cụ thể từng ngày của các xiên top, kèm kết quả từng con
  2. Toàn cảnh: mỗi ngày 39 vị trí sinh bao nhiêu số, trúng bao nhiêu
  3. Tần suất từng con số trong 780 lượt sinh, và tỉ lệ về của nó
  4. Con số được NHIỀU vị trí cùng sinh trong 1 ngày → tỉ lệ về
  5. Toàn bộ 741 xiên × 20 ngày: phân bố kết quả
  6. Cặp SỐ cụ thể lặp lại nhiều lần trong kỳ và tỉ lệ về
"""
import sys
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import importlib
_m = importlib.import_module('cau_overlap')
rows, N, pair, BO = _m.rows, len(_m.rows), _m.pair, _m.BO

START = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date(2026, 7, 1)
END   = date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else date(2026, 7, 20)

SLOTS = []
for k in range(1, 11):
    for j, (a, b) in enumerate(BO[f'Bo{k}'], 1):
        SLOTS.append((f'B{k}.{j}', (a, b)))
for nm, defs in (('Cũ', _m.CAU_CU), ('X', _m.CAU_X), ('Y', _m.CAU_Y)):
    for j, (a, b) in enumerate(defs, 1):
        SLOTS.append((f'{nm}.{j}', (a, b)))
NAMES = [s[0] for s in SLOTS]
POS = dict(SLOTS)

idxs = [i for i in range(N - 1)
        if START <= rows[i]['date'] <= END and (rows[i + 1]['date'] - rows[i]['date']).days == 1]
D = len(idxs)
NUM = {n: [pair(rows[i], *POS[n]) for i in idxs] for n in NAMES}
HIT = {n: [1 if NUM[n][r] in rows[idxs[r] + 1]['loto'] else 0 for r in range(D)] for n in NAMES}
base_p = sum(len(rows[i + 1]['loto']) for i in idxs) / D / 100

print(f"# Xiên 2 — số cụ thể và thống kê tần suất chi tiết")
print(f"\nNguồn {rows[idxs[0]]['date']:%d/%m} → {rows[idxs[-1]]['date']:%d/%m/%Y} ({D} ngày) | "
      f"39 vị trí | nền p₀ = {base_p:.4f} | xiên 2 độc lập = {base_p**2*100:.2f}%\n")

# ── 1. Xếp hạng xiên rồi liệt kê số cụ thể ───────────────────────────────────
xien = {}
for a, b in combinations(NAMES, 2):
    both = sum(1 for r in range(D) if HIT[a][r] and HIT[b][r])
    one = sum(1 for r in range(D) if HIT[a][r] or HIT[b][r])
    same = sum(1 for r in range(D) if NUM[a][r] == NUM[b][r])
    xien[(a, b)] = (both, one, same)
top = sorted(xien.items(), key=lambda kv: (-kv[1][0], kv[1][2]))[:6]

print("## 1. Số cụ thể của các xiên top — từng ngày\n")
print("Ký hiệu: **`aa-bb`** = cả 2 con cùng về (ăn xiên) | `aa`-**`bb`** = chỉ 1 con về | `aa-bb` = xịt cả 2\n")
for (a, b), (both, one, same) in top:
    print(f"### {a} × {b} — ăn xiên **{both}/{D}** ngày ({both/D*100:.0f}%), "
          f"có ít nhất 1 con về {one}/{D} ngày\n")
    print("| Ngày nguồn → đích | Số xiên | Kết quả |")
    print("|---|---|---|")
    for r, i in enumerate(idxs):
        na, nb = NUM[a][r], NUM[b][r]
        ha, hb = HIT[a][r], HIT[b][r]
        sa = f"**{na}**" if ha else na
        sb = f"**{nb}**" if hb else nb
        kq = "🎯 ĂN XIÊN" if ha and hb else ("về 1 con" if ha or hb else "xịt")
        dup = " *(2 vị trí trùng số)*" if na == nb else ""
        print(f"| {rows[i]['date']:%d/%m} → {rows[i+1]['date']:%d/%m} | {sa} – {sb}{dup} | {kq} |")
    print()

# ── 2. Toàn cảnh từng ngày ───────────────────────────────────────────────────
print("## 2. Toàn cảnh từng ngày — 39 vị trí sinh ra gì\n")
print("| Ngày nguồn → đích | Số sinh ra | Số riêng biệt | Vị trí trúng | Con riêng biệt trúng | Tỉ lệ vị trí |")
print("|---|---|---|---|---|---|")
tot_hit = 0
for r, i in enumerate(idxs):
    vals = [NUM[n][r] for n in NAMES]
    uniq = set(vals)
    hits = sum(HIT[n][r] for n in NAMES)
    uh = len(uniq & rows[i + 1]['loto'])
    tot_hit += hits
    print(f"| {rows[i]['date']:%d/%m} → {rows[i+1]['date']:%d/%m} | 39 | {len(uniq)} | {hits} | "
          f"{uh}/{len(uniq)} | {hits/39*100:.0f}% |")
print(f"\n**Tổng: {tot_hit}/{39*D} lượt vị trí trúng = {tot_hit/(39*D)*100:.2f}%** "
      f"(nền {base_p*100:.2f}%)")

# ── 3. Tần suất từng con số ──────────────────────────────────────────────────
print("\n## 3. Tần suất từng con số trong 780 lượt sinh\n")
freq = Counter()
hitcnt = Counter()
for r in range(D):
    for n in NAMES:
        freq[NUM[n][r]] += 1
        hitcnt[NUM[n][r]] += HIT[n][r]
print(f"- {len(freq)} con số khác nhau xuất hiện trong {sum(freq.values())} lượt")
print(f"- Trung bình mỗi con {sum(freq.values())/len(freq):.1f} lượt\n")
print("| Con số | Số lượt sinh | Lượt về | Tỉ lệ về |")
print("|---|---|---|---|")
for num, c in freq.most_common(15):
    print(f"| **{num}** | {c} | {hitcnt[num]} | {hitcnt[num]/c*100:.0f}% |")
top_freq = [n for n, _ in freq.most_common(15)]
th = sum(hitcnt[n] for n in top_freq)
tc = sum(freq[n] for n in top_freq)
print(f"\n**Top 15 con hay được sinh nhất: {th}/{tc} = {th/tc*100:.2f}% về** "
      f"— so với toàn bộ {tot_hit/(39*D)*100:.2f}% và nền {base_p*100:.2f}%")

# ── 4. Con được nhiều vị trí cùng sinh trong 1 ngày ──────────────────────────
print("\n## 4. Con số được NHIỀU vị trí cùng sinh trong một ngày\n")
byk = defaultdict(lambda: [0, 0])
examples = defaultdict(list)
for r, i in enumerate(idxs):
    c = Counter(NUM[n][r] for n in NAMES)
    nxt = rows[i + 1]['loto']
    for num, k in c.items():
        byk[k][1] += 1
        if num in nxt:
            byk[k][0] += 1
        if k >= 3:
            examples[k].append((f"{rows[i]['date']:%d/%m}", num, num in nxt))
print("| Số vị trí cùng sinh ra con đó | Số lượt | Về | Tỉ lệ | Lift |")
print("|---|---|---|---|---|")
for k in sorted(byk):
    h, t = byk[k]
    print(f"| {k} vị trí | {t} | {h} | {h/t*100:.1f}% | {h/t/base_p:.3f} |")
for k in sorted(examples, reverse=True):
    ex = ", ".join(f"{d}: **{n}** {'✅' if ok else '❌'}" for d, n, ok in examples[k])
    print(f"\n- **{k} vị trí cùng sinh:** {ex}")

# ── 5. Toàn bộ 741 xiên × D ngày ─────────────────────────────────────────────
print(f"\n## 5. Toàn bộ {len(xien)} xiên × {D} ngày = {len(xien)*D:,} lượt xiên\n")
tot_both = sum(v[0] for v in xien.values())
tot_one = sum(v[1] for v in xien.values())
print(f"| Kết quả | Số lượt | Tỉ lệ |")
print("|---|---|---|")
print(f"| Ăn xiên (cả 2 con về) | {tot_both:,} | {tot_both/(len(xien)*D)*100:.2f}% |")
print(f"| Chỉ về 1 con | {tot_one-tot_both:,} | {(tot_one-tot_both)/(len(xien)*D)*100:.2f}% |")
print(f"| Xịt cả 2 | {len(xien)*D-tot_one:,} | {(len(xien)*D-tot_one)/(len(xien)*D)*100:.2f}% |")
print(f"\n**Tỉ lệ ăn xiên thực tế {tot_both/(len(xien)*D)*100:.2f}% so với nền độc lập "
      f"{base_p**2*100:.2f}%**")
dist = Counter(v[0] for v in xien.values())
print(f"\n| Số ngày ăn xiên trong {D} ngày | Số cặp xiên | Tỉ lệ |")
print("|---|---|---|")
for k in sorted(dist):
    print(f"| {k} ngày | {dist[k]} | {dist[k]/len(xien)*100:.1f}% |")

# ── 6. Cặp SỐ cụ thể lặp lại ─────────────────────────────────────────────────
print("\n## 6. Cặp SỐ cụ thể (theo giá trị) lặp lại nhiều lần\n")
pairfreq = Counter()
pairhit = Counter()
for r, i in enumerate(idxs):
    nxt = rows[i + 1]['loto']
    seen = set()
    for a, b in combinations(NAMES, 2):
        key = tuple(sorted((NUM[a][r], NUM[b][r])))
        if key[0] == key[1] or key in seen:
            continue
        seen.add(key)
        pairfreq[key] += 1
        if key[0] in nxt and key[1] in nxt:
            pairhit[key] += 1
print(f"- {len(pairfreq):,} cặp số khác nhau được sinh ra trong {D} ngày\n")
print("| Cặp số | Số ngày được sinh ra | Ngày ăn xiên | Tỉ lệ |")
print("|---|---|---|---|")
for k, c in pairfreq.most_common(15):
    print(f"| **{k[0]} – {k[1]}** | {c} | {pairhit[k]} | {pairhit[k]/c*100:.0f}% |")
rep = {k: c for k, c in pairfreq.items() if c >= 3}
rh = sum(pairhit[k] for k in rep)
rc = sum(rep.values())
print(f"\n**Cặp số xuất hiện ≥3 ngày: {len(rep)} cặp, ăn xiên {rh}/{rc} = {rh/rc*100:.2f}%** "
      f"— nền độc lập {base_p**2*100:.2f}%")

# ── 7. Bẫy đếm lượt: quy về NGÀY riêng biệt ──────────────────────────────────
print("\n## 7. Kiểm lại tần suất theo NGÀY riêng biệt (không đếm trùng lượt)\n")
print("Một con được 3 vị trí sinh trong cùng 1 ngày chỉ là **1 cơ hội**, không phải 3.\n")
gen_days = defaultdict(set)
for r in range(D):
    for n in NAMES:
        gen_days[NUM[n][r]].add(r)
came = [rows[i + 1]['loto'] for i in idxs]
freq_target = {f"{x:02d}": sum(1 for s in came if f"{x:02d}" in s) for x in range(100)}
print("| Con | Lượt sinh | NGÀY riêng biệt được sinh | Ngày đó con về | Con về tổng | Kỳ vọng |")
print("|---|---|---|---|---|---|")
for num, _ in freq.most_common(10):
    days = sorted(gen_days[num])
    h = sum(1 for r in days if num in came[r])
    print(f"| **{num}** | {freq[num]} | {len(days)} | {h} | {freq_target[num]}/{D} | "
          f"{len(days)*freq_target[num]/D:.1f} |")

import random
random.seed(7)
cands = [k for k in gen_days if len(gen_days[k]) >= 5]
def score(num, perm):
    return sum(1 for r in gen_days[num] if num in came[perm[r]])
ident = list(range(D))
obs = max((score(k, ident) / len(gen_days[k]), k, score(k, ident)) for k in cands)
T = 20000
cnt = 0
for _ in range(T):
    perm = list(range(D))
    random.shuffle(perm)
    if max(score(k, perm) / len(gen_days[k]) for k in cands) >= obs[0]:
        cnt += 1
print(f"\n- Con có tỉ lệ ngày-trúng cao nhất (≥5 ngày sinh): **{obs[1]}** — "
      f"{obs[2]}/{len(gen_days[obs[1]])} ngày = {obs[0]*100:.0f}%")
print(f"- Permutation test {T:,} lần (xáo trộn ngày đích, giữ nguyên cấu trúc sinh): "
      f"**p-value = {cnt/T:.4f}**")
print(f"- Kết luận: {'KHÔNG' if cnt/T > 0.05 else 'CÓ'} ý nghĩa thống kê.")
