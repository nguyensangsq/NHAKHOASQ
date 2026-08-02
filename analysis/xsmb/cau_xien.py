#!/usr/bin/env python3
"""
Tách từng VỊ TRÍ trong Bộ (mỗi Bộ 3 cặp) và ghép XIÊN chéo giữa các cầu.

39 vị trí đơn = 10 Bộ × 3 cặp + Cầu Cũ/X/Y × 3 cặp.
Mỗi vị trí cho đúng 1 số 2 chữ số mỗi ngày.

  Tầng 1 — bảng trúng/xịt từng vị trí, từng ngày
  Tầng 2 — xếp hạng 39 vị trí đơn
  Tầng 3 — xiên 2: cặp vị trí nào hay CÙNG về trong 1 ngày
  Tầng 4 — kiểm lại chính các xiên đó trên toàn lịch sử + nền ngẫu nhiên

    python3 cau_xien.py [start YYYY-MM-DD] [end YYYY-MM-DD]
"""
import math, sys, random, statistics
from collections import defaultdict
from datetime import date
from itertools import combinations

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import importlib
_m = importlib.import_module('cau_overlap')
rows, N, pair, BO = _m.rows, len(_m.rows), _m.pair, _m.BO

START = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date(2026, 7, 1)
END   = date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else date(2026, 7, 20)

# ── 39 vị trí đơn ─────────────────────────────────────────────────────────────
SLOTS = []          # (tên, nhóm, (vị trí A, vị trí B))
for k in range(1, 11):
    for j, (a, b) in enumerate(BO[f'Bo{k}'], 1):
        SLOTS.append((f'B{k}.{j}', f'Bộ{k}', (a, b)))
for nm, defs in (('Cũ', _m.CAU_CU), ('X', _m.CAU_X), ('Y', _m.CAU_Y)):
    for j, (a, b) in enumerate(defs, 1):
        SLOTS.append((f'{nm}.{j}', f'Cầu{nm}', (a, b)))
NAMES = [s[0] for s in SLOTS]
GROUP = {s[0]: s[1] for s in SLOTS}

def num_at(slot, i):
    return pair(rows[i], *slot[2])

idxs = [i for i in range(N - 1)
        if START <= rows[i]['date'] <= END and (rows[i + 1]['date'] - rows[i]['date']).days == 1]
if not idxs:
    sys.exit(f"Không có ngày nào trong khoảng {START} → {END}")
D = len(idxs)

HIT = {n: [] for n in NAMES}        # 1/0 theo ngày
NUM = {n: [] for n in NAMES}        # số của vị trí đó theo ngày
for i in idxs:
    nxt = rows[i + 1]['loto']
    for s in SLOTS:
        v = num_at(s, i)
        NUM[s[0]].append(v)
        HIT[s[0]].append(1 if v in nxt else 0)

print(f"# Thống kê theo VỊ TRÍ và XIÊN — nguồn {rows[idxs[0]]['date']:%d/%m} → "
      f"{rows[idxs[-1]]['date']:%d/%m/%Y} ({D} ngày)\n")

# ── Tầng 1 ────────────────────────────────────────────────────────────────────
print("## 1. Số của từng vị trí theo ngày (✅ = con đó về hôm sau)\n")
head = "| Ngày | " + " | ".join(NAMES) + " |"
print(head); print("|" + "---|" * (len(NAMES) + 1))
for r, i in enumerate(idxs):
    cells = [f"{NUM[n][r]}{'✅' if HIT[n][r] else ''}" for n in NAMES]
    print(f"| {rows[i]['date']:%d/%m}→{rows[i+1]['date']:%d/%m} | " + " | ".join(cells) + " |")

# ── Tầng 2 ────────────────────────────────────────────────────────────────────
print("\n## 2. Xếp hạng 39 vị trí đơn\n")
print(f"| Hạng | Vị trí | Nhóm | Ngày về | Tỉ lệ | Nền {D} ngày |")
print("|---|---|---|---|---|---|")
rank = sorted(NAMES, key=lambda n: -sum(HIT[n]))
base_p = sum(len(rows[i + 1]['loto']) for i in idxs) / D / 100
for r, n in enumerate(rank, 1):
    h = sum(HIT[n])
    print(f"| {r} | {n} | {GROUP[n]} | {h}/{D} | {h/D*100:.0f}% | {base_p*D:.1f} ngày |")

# ── Tầng 3: xiên 2 ────────────────────────────────────────────────────────────
print(f"\n## 3. Xiên 2 — hai vị trí CÙNG về trong một ngày\n")
print(f"Nền ngẫu nhiên: p₀={base_p:.4f} → xiên 2 độc lập = {base_p**2*100:.2f}%/ngày "
      f"= {base_p**2*D:.2f} ngày trong {D} ngày.\n")
xien = {}
for a, b in combinations(NAMES, 2):
    both = sum(1 for x, y in zip(HIT[a], HIT[b]) if x and y)
    same_num = sum(1 for x, y in zip(NUM[a], NUM[b]) if x == y)
    xien[(a, b)] = (both, same_num)
srt = sorted(xien.items(), key=lambda kv: (-kv[1][0], kv[1][1]))
print("| Xiên | Nhóm | Ngày cùng về | Tỉ lệ | Ngày 2 vị trí ra TRÙNG số | Chéo nhóm? |")
print("|---|---|---|---|---|---|")
for (a, b), (both, same) in srt[:20]:
    cross = "✔" if GROUP[a] != GROUP[b] else "— (cùng bộ)"
    print(f"| {a} × {b} | {GROUP[a]} / {GROUP[b]} | {both}/{D} | {both/D*100:.0f}% | {same} | {cross} |")

top_x = [k for k, v in srt[:10]]
best = srt[0][1][0]
print(f"\nSố xiên đạt ≥{best} ngày: {sum(1 for v in xien.values() if v[0] >= best)}/{len(xien)} cặp")

# ── Tầng 4: nền ngẫu nhiên cho bài toán quét 741 cặp ─────────────────────────
print(f"\n## 4. Quét {len(xien)} cặp trong {D} ngày thì ngẫu nhiên cho ra bao nhiêu?\n")
random.seed(0)
sim_max = []
T = 5000
for _ in range(T):
    H = [[1 if random.random() < base_p else 0 for _ in range(D)] for _ in range(len(NAMES))]
    m = 0
    for a, b in combinations(range(len(NAMES)), 2):
        c = sum(1 for x, y in zip(H[a], H[b]) if x and y)
        if c > m: m = c
    sim_max.append(m)
sim_max.sort()
print(f"Mô phỏng {T} lần, {len(NAMES)} vị trí ĐỘC LẬP NGẪU NHIÊN, {D} ngày, p={base_p:.3f}:")
print(f"- Số ngày cùng về của cặp tốt nhất — trung vị: **{sim_max[T//2]}**")
print(f"- Ngưỡng 95%: **{sim_max[int(T*0.95)]}** | Ngưỡng 99%: **{sim_max[int(T*0.99)]}**")
print(f"- Quan sát thực tế: **{best}**")
pval = sum(1 for v in sim_max if v >= best) / T
print(f"- p-value (ngẫu nhiên cho ra ≥{best}): **{pval:.3f}**")

# ── Tầng 5: kiểm top xiên trên toàn lịch sử ──────────────────────────────────
print(f"\n## 5. Kiểm 10 xiên tốt nhất trên toàn lịch sử\n")
all_idx = [i for i in range(N - 1)
           if rows[i]['date'] >= date(2006, 1, 1) and (rows[i + 1]['date'] - rows[i]['date']).days == 1]
HL = {n: [] for n in NAMES}
for i in all_idx:
    nxt = rows[i + 1]['loto']
    for s in SLOTS:
        HL[s[0]].append(1 if num_at(s, i) in nxt else 0)
n_all = len(all_idx)
print(f"| Xiên | {D} ngày | 20 năm (ngày cùng về) | Tỉ lệ | Nếu độc lập | Chênh | z |")
print("|---|---|---|---|---|---|---|")
for (a, b) in top_x:
    both = sum(1 for x, y in zip(HL[a], HL[b]) if x and y)
    pa = sum(HL[a]) / n_all
    pb = sum(HL[b]) / n_all
    exp = pa * pb
    obs = both / n_all
    se = math.sqrt(exp * (1 - exp) / n_all)
    print(f"| {a} × {b} | {xien[(a,b)][0]}/{D} | {both}/{n_all} | {obs*100:.2f}% | "
          f"{exp*100:.2f}% | {(obs-exp)*100:+.2f} đ.p | {(obs-exp)/se:+.2f} |")

# toàn bộ xiên trên 20 năm
allx = {}
for a, b in combinations(NAMES, 2):
    both = sum(1 for x, y in zip(HL[a], HL[b]) if x and y)
    pa, pb = sum(HL[a]) / n_all, sum(HL[b]) / n_all
    exp = pa * pb
    obs = both / n_all
    allx[(a, b)] = (obs, exp, (obs - exp) / math.sqrt(exp * (1 - exp) / n_all))
thr = abs(statistics.NormalDist().inv_cdf(1 - 0.05 / (2 * len(allx))))
srt2 = sorted(allx.items(), key=lambda kv: -kv[1][2])
print(f"\n### Xiên tốt nhất trên toàn 20 năm (không phải chọn từ {D} ngày)\n")
print("| Xiên | Cùng về | Nếu độc lập | Chênh | z |")
print("|---|---|---|---|---|")
for (a, b), (obs, exp, zz) in srt2[:8]:
    print(f"| {a} × {b} | {obs*100:.2f}% | {exp*100:.2f}% | {(obs-exp)*100:+.2f} đ.p | {zz:+.2f} |")
sig = [k for k, v in allx.items() if abs(v[2]) > thr]
print(f"\n- {len(allx)} cặp xiên kiểm định | Ngưỡng Bonferroni |z| > {thr:.2f}")
print(f"- |z| lớn nhất: {max(abs(v[2]) for v in allx.values()):.2f} | Số cặp vượt ngưỡng: {len(sig)}")
if sig:
    for k in sig[:10]:
        print(f"  - {k[0]} × {k[1]}: z={allx[k][2]:+.2f}, chênh {(allx[k][0]-allx[k][1])*100:+.2f} đ.p")

# ── Tầng 6: vì sao các cặp đó vượt ngưỡng? ───────────────────────────────────
print("\n## 6. Vì sao các cặp đó vượt ngưỡng — chúng DÙNG CHUNG chữ số\n")
POS = {s[0]: s[2] for s in SLOTS}
NUML = {n: [] for n in NAMES}
for i in all_idx:
    for s in SLOTS:
        NUML[s[0]].append(num_at(s, i))

def shares_pos(x, y):
    (a1, b1), (a2, b2) = POS[x], POS[y]
    return a1 == a2 or b1 == b2

agg = defaultdict(list)
for a, b in combinations(NAMES, 2):
    same = [k for k in range(n_all) if NUML[a][k] == NUML[b][k]]
    diff = [k for k in range(n_all) if NUML[a][k] != NUML[b][k]]
    both = sum(1 for k in range(n_all) if HL[a][k] and HL[b][k]) / n_all
    both_diff = sum(1 for k in diff if HL[a][k] and HL[b][k]) / len(diff) if diff else 0
    exp = (sum(HL[a]) / n_all) * (sum(HL[b]) / n_all)
    agg['chung vị trí' if shares_pos(a, b) else 'độc lập vị trí'].append(
        (len(same) / n_all, both, both_diff, exp))

print("| Nhóm cặp xiên | Số cặp | % ngày 2 số TRÙNG NHAU | P(cùng về) | "
      "P(cùng về) khi 2 số KHÁC nhau | Nếu độc lập |")
print("|---|---|---|---|---|---|")
for g, v in agg.items():
    c = len(v)
    print(f"| {g} | {c} | {sum(x[0] for x in v)/c*100:.1f}% | {sum(x[1] for x in v)/c*100:.2f}% | "
          f"{sum(x[2] for x in v)/c*100:.2f}% | {sum(x[3] for x in v)/c*100:.2f}% |")

print("\n→ Hai vị trí dùng chung 1 chữ số thì ~10% số ngày chúng cho ra CÙNG MỘT SỐ. "
      "Những ngày đó 'cả hai cùng về' thật ra chỉ là 'một con về' (~23,8%), nên tỉ lệ xiên bị "
      "đội lên giả tạo. Bỏ các ngày trùng số ra, tỉ lệ xiên còn 5,83% — THẤP HƠN mức độc lập 6,14%.")

# Kiểm chứng độc lập: 4.950 cặp số bất kỳ, không qua cầu
ALL100 = [f"{i:02d}" for i in range(100)]
hit100 = {x: [1 if x in rows[i + 1]['loto'] else 0 for i in all_idx] for x in ALL100}
grp = defaultdict(list)
for x, y in combinations(ALL100, 2):
    both = sum(1 for u, v in zip(hit100[x], hit100[y]) if u and v) / n_all
    exp = (sum(hit100[x]) / n_all) * (sum(hit100[y]) / n_all)
    g = 'lộn (AB/BA)' if x == y[::-1] else ('cùng ĐẦU' if x[0] == y[0] else
        ('cùng ĐUÔI' if x[1] == y[1] else 'khác hẳn'))
    grp[g].append((both, exp))
print("\n### Kiểm chéo: 4.950 cặp số bất kỳ 00–99, không dính gì tới cầu\n")
print("| Quan hệ | Số cặp | P(cùng về) | Nếu độc lập | Chênh |")
print("|---|---|---|---|---|")
for g, v in grp.items():
    o = sum(a for a, _ in v) / len(v)
    e = sum(b for _, b in v) / len(v)
    print(f"| {g} | {len(v)} | {o*100:.3f}% | {e*100:.3f}% | {(o-e)*100:+.3f} đ.p |")
print("\n→ Hai số cùng đầu hoặc cùng đuôi KHÔNG hề dễ cùng về hơn. Xác nhận hiệu ứng ở trên "
      "hoàn toàn do trùng số, không phải quy luật của xổ số.")
