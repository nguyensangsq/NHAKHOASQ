#!/usr/bin/env python3
"""
Kiểm giả thuyết "ra nhiều rồi thì hôm sau ra bù" trên toàn lịch sử XSMB.

Nếu có cơ chế bù trừ, phải thấy ÍT NHẤT MỘT trong các dấu hiệu sau:
  A. Con về nhiều trong 30 ngày qua → hôm sau về ÍT hơn
  B. Con gan lâu → hôm sau về NHIỀU hơn
  C. Con đang "thiếu chỉ tiêu" so với kỳ vọng → hôm sau về nhiều hơn
  D. Độ lệch giữa các con phải CO LẠI theo thời gian
  E. Con vừa về hôm qua → hôm nay về ít hơn

    python3 kiem_thuyet_bu.py [số kỳ gần nhất cần đo, mặc định toàn bộ]
"""
import sys, math
from collections import Counter, defaultdict

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import importlib
_m = importlib.import_module('cau_overlap')
rows = _m.rows
N = len(rows)
ALL = [f"{i:02d}" for i in range(100)]

# chuẩn bị: hit[n][i] = con n có về kỳ i không
hit = {n: [1 if n in rows[i]['loto'] else 0 for i in range(N)] for n in ALL}
p0 = sum(len(r['loto']) for r in rows) / N / 100

def z(h, t, p=None):
    p = p if p is not None else p0
    return 0.0 if t == 0 else (h / t - p) / math.sqrt(p * (1 - p) / t)

print(f"# Kiểm giả thuyết bù trừ — {N} kỳ, {rows[0]['date']} → {rows[-1]['date']}")
print(f"\nNền: mỗi con về **{p0*100:.2f}%** số kỳ.\n")

RECENT = int(sys.argv[1]) if len(sys.argv) > 1 else 0
START = max(100, N - RECENT) if RECENT else 100   # cần ≥100 kỳ lịch sử trước khi đo
if RECENT:
    print(f"> Chỉ đo **{N - START} kỳ gần nhất** ({rows[START]['date']:%d/%m/%Y} → "
          f"{rows[-1]['date']:%d/%m/%Y}); lịch sử trước đó vẫn dùng để tính gan/tần suất.\n")

# ── A. Tần suất 30 ngày qua → hôm sau ────────────────────────────────────────
print("## A. Con về NHIỀU trong 30 ngày qua thì hôm sau thế nào?\n")
buckets = defaultdict(lambda: [0, 0])
run30 = {n: sum(hit[n][START - 30:START]) for n in ALL}
for i in range(START, N):
    for n in ALL:
        f = run30[n]
        b = min(f, 14)
        buckets[b][1] += 1
        if hit[n][i]:
            buckets[b][0] += 1
    for n in ALL:                      # trượt cửa sổ
        run30[n] += hit[n][i] - hit[n][i - 30]
print("| Số lần về trong 30 kỳ trước | Lượt quan sát | Về hôm sau | Tỉ lệ | Lift | z |")
print("|---|---|---|---|---|---|")
for b in sorted(buckets):
    h, t = buckets[b]
    lab = f"{b}" if b < 14 else "≥14"
    print(f"| {lab} | {t:,} | {h:,} | {h/t*100:.2f}% | {h/t/p0:.3f} | {z(h,t):+.2f} |")

# ── B. Gan ───────────────────────────────────────────────────────────────────
print("\n## B. Con GAN lâu thì hôm sau có dễ về hơn không?\n")
ganb = defaultdict(lambda: [0, 0])
gan = {n: 0 for n in ALL}
for i in range(N):
    if i >= START:
        for n in ALL:
            g = gan[n]
            b = 0 if g == 0 else (1 if g <= 2 else (2 if g <= 5 else (3 if g <= 9 else
                (4 if g <= 14 else (5 if g <= 19 else 6)))))
            ganb[b][1] += 1
            if hit[n][i]:
                ganb[b][0] += 1
    for n in ALL:
        gan[n] = 0 if hit[n][i] else gan[n] + 1
LAB = {0: "0 (vừa về hôm qua)", 1: "1–2 ngày", 2: "3–5 ngày", 3: "6–9 ngày",
       4: "10–14 ngày", 5: "15–19 ngày", 6: "≥20 ngày"}
print("| Gan (ngày chưa về) | Lượt quan sát | Về hôm sau | Tỉ lệ | Lift | z |")
print("|---|---|---|---|---|---|")
for b in sorted(ganb):
    h, t = ganb[b]
    print(f"| {LAB[b]} | {t:,} | {h:,} | {h/t*100:.2f}% | {h/t/p0:.3f} | {z(h,t):+.2f} |")

# ── C. "Thiếu chỉ tiêu" so với kỳ vọng trên cửa sổ 100 kỳ ────────────────────
print("\n## C. Con đang THIẾU so với kỳ vọng có được bù không?\n")
W = 100
defb = defaultdict(lambda: [0, 0])
runW = {n: sum(hit[n][START - W:START]) for n in ALL}
expW = p0 * W
for i in range(START, N):
    for n in ALL:
        d = runW[n] - expW              # âm = đang thiếu
        b = max(-3, min(3, int(round(d / 4))))
        defb[b][1] += 1
        if hit[n][i]:
            defb[b][0] += 1
    for n in ALL:
        runW[n] += hit[n][i] - hit[n][i - W]
print(f"Kỳ vọng trong {W} kỳ = {expW:.1f} lượt. Nhóm theo chênh lệch thực tế − kỳ vọng.\n")
print("| Chênh so với kỳ vọng | Lượt quan sát | Về hôm sau | Tỉ lệ | Lift | z |")
print("|---|---|---|---|---|---|")
for b in sorted(defb):
    h, t = defb[b]
    lab = {-3: "thiếu ≥10 lượt", -2: "thiếu 6–9", -1: "thiếu 2–5", 0: "đúng kỳ vọng ±2",
           1: "dư 2–5", 2: "dư 6–9", 3: "dư ≥10"}[b]
    print(f"| {lab} | {t:,} | {h:,} | {h/t*100:.2f}% | {h/t/p0:.3f} | {z(h,t):+.2f} |")

# ── D. Độ lệch giữa 100 con co lại hay giãn ra? ──────────────────────────────
print("\n## D. Theo thời gian, các con có tự kéo nhau về bằng nhau không?\n")
cum = Counter()
marks = [500, 1000, 2000, 3000, 4000, 5000, 6000, 7000, N]
print("| Sau N kỳ | Cao nhất | Thấp nhất | Khoảng cách | Độ lệch chuẩn thực tế | "
      "Dự đoán nếu HOÀN TOÀN ngẫu nhiên |")
print("|---|---|---|---|---|---|")
mi = 0
for i in range(N):
    cum.update(rows[i]['loto'])
    if mi < len(marks) and i + 1 == marks[mi]:
        vals = [cum[n] for n in ALL]
        mean = sum(vals) / 100
        sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / 100)
        pred = math.sqrt(marks[mi] * p0 * (1 - p0))
        print(f"| {marks[mi]:,} | {max(vals):,} | {min(vals):,} | {max(vals)-min(vals):,} | "
              f"{sd:.1f} | {pred:.1f} |")
        mi += 1
print("\nNếu có cơ chế bù trừ, độ lệch chuẩn phải CO LẠI về 0. "
      "Nếu không có, nó GIÃN RA theo √N — đúng bằng cột cuối.")

# ── E. Vừa về hôm qua → hôm nay? ─────────────────────────────────────────────
print("\n## E. Con vừa về hôm qua, và vừa về 2–3 hôm liên tiếp\n")
seq = defaultdict(lambda: [0, 0])
for i in range(max(3, START), N):
    for n in ALL:
        k = hit[n][i-1] + hit[n][i-2] + hit[n][i-3]
        key = (hit[n][i-1], k)
        seq[key][1] += 1
        if hit[n][i]:
            seq[key][0] += 1
print("| Tình huống | Lượt quan sát | Về hôm nay | Tỉ lệ | Lift | z |")
print("|---|---|---|---|---|---|")
order = [((0, 0), "3 hôm trước đều xịt"), ((0, 1), "hôm qua xịt, có về 1 lần trong 3 hôm"),
         ((0, 2), "hôm qua xịt, về 2 lần trong 3 hôm"), ((1, 1), "chỉ về đúng hôm qua"),
         ((1, 2), "về hôm qua + 1 hôm nữa"), ((1, 3), "về cả 3 hôm liên tiếp")]
for key, lab in order:
    h, t = seq[key]
    if t == 0:
        continue
    print(f"| {lab} | {t:,} | {h:,} | {h/t*100:.2f}% | {h/t/p0:.3f} | {z(h,t):+.2f} |")

# ── F. Chạy thẳng chiến lược bù, tính lãi lỗ ────────────────────────────────
print("\n## F. Chơi thật theo thuyết bù — 10 con/ngày, lãi lỗ trên toàn lịch sử\n")
print("Chi 23.000đ/điểm, ăn 80.000đ/nháy → 230.000đ/ngày.\n")
print("| Chiến lược | Ngày chơi | Con trúng | Tỉ lệ | Lift | Chi | Thu | Lãi/lỗ | Biên |")
print("|---|---|---|---|---|---|---|---|---|")

def strategy(name, keyfn, W, rev=False):
    tot = h = nhay = days = 0
    runw = {n: sum(hit[n][START - W:START]) for n in ALL}
    g = {n: 0 for n in ALL}
    for i in range(START):
        for n in ALL:
            g[n] = 0 if hit[n][i] else g[n] + 1
    for i in range(START, N):
        sc = {n: keyfn(n, runw, g) for n in ALL}
        pick = sorted(ALL, key=lambda n: ((-sc[n], n) if rev else (sc[n], n)))[:10]
        days += 1
        tot += 10
        for n in pick:
            if hit[n][i]:
                h += 1
                nhay += sum(1 for p in _m.ORDER if rows[i]['p'][p][-2:] == n)
        for n in ALL:
            runw[n] += hit[n][i] - hit[n][i - W]
            g[n] = 0 if hit[n][i] else g[n] + 1
    chi, thu = tot * 23000, nhay * 80000
    print(f"| {name} | {days:,} | {h:,}/{tot:,} | {h/tot*100:.2f}% | {h/tot/p0:.3f} | "
          f"{chi/1e9:.2f} tỉ | {thu/1e9:.2f} tỉ | {(thu-chi)/1e9:+.2f} tỉ | {thu/chi-1:+.2%} |")

strategy("10 con THIẾU nhất (cửa sổ 100)", lambda n, r, g: r[n], 100)
strategy("10 con THIẾU nhất (cửa sổ 30)", lambda n, r, g: r[n], 30)
strategy("10 con GAN nhất", lambda n, r, g: -g[n], 100)
strategy("10 con DƯ nhất (cửa sổ 100)", lambda n, r, g: r[n], 100, rev=True)
strategy("10 con NÓNG nhất (cửa sổ 30)", lambda n, r, g: r[n], 30, rev=True)
strategy("10 con cố định 00–09 (đối chứng)", lambda n, r, g: int(n) if int(n) < 10 else 999, 100)

# ── G. Cửa sổ 30 ngày đẹp có báo hiệu 30 ngày kế tiếp không? ────────────────
print("\n## G. Một cửa sổ 30 ngày đẹp có nói được gì về 30 ngày kế tiếp?\n")
import statistics

def daily_hits(keyfn, W, rev=False):
    out = []
    runw = {n: sum(hit[n][100 - W:100]) for n in ALL}
    g = {n: 0 for n in ALL}
    for i in range(100):
        for n in ALL:
            g[n] = 0 if hit[n][i] else g[n] + 1
    for i in range(100, N):
        sc = {n: keyfn(n, runw, g) for n in ALL}
        pick = sorted(ALL, key=lambda n: ((-sc[n], n) if rev else (sc[n], n)))[:10]
        out.append(sum(hit[n][i] for n in pick))
        for n in ALL:
            runw[n] += hit[n][i] - hit[n][i - W]
            g[n] = 0 if hit[n][i] else g[n] + 1
    return out

for label, keyfn, W in [("10 con THIẾU nhất (cửa sổ 30)", lambda n, r, g: r[n], 30),
                        ("10 con GAN nhất", lambda n, r, g: -g[n], 100)]:
    d = daily_hits(keyfn, W)
    M = len(d)
    wins = [sum(d[k:k + 30]) / 300 for k in range(M - 29)]
    cur = wins[-1]
    better = sum(1 for w in wins if w >= cur)
    pairs = [(wins[k], wins[k + 30]) for k in range(0, len(wins) - 30, 30)]
    mx = statistics.mean(x for x, _ in pairs)
    my = statistics.mean(y for _, y in pairs)
    sx = statistics.pstdev([x for x, _ in pairs])
    sy = statistics.pstdev([y for _, y in pairs])
    r = sum((x - mx) * (y - my) for x, y in pairs) / len(pairs) / (sx * sy)
    nxt = [y for x, y in pairs if x >= cur]
    print(f"### {label}\n")
    print(f"- Toàn lịch sử: {sum(d):,}/{M*10:,} = {sum(d)/(M*10)*100:.2f}% "
          f"(lift {sum(d)/(M*10)/p0:.3f})")
    print(f"- Cửa sổ 30 ngày cuối: {sum(d[-30:])}/300 = {cur*100:.2f}% (lift {cur/p0:.3f})")
    print(f"- Số cửa sổ 30 ngày trong lịch sử tốt bằng hoặc hơn: "
          f"**{better:,}/{len(wins):,} = {better/len(wins)*100:.1f}%**")
    print(f"- Phân bố cửa sổ 30 ngày: trung vị {statistics.median(wins)*100:.2f}%, "
          f"tốt nhất {max(wins)*100:.2f}%, tệ nhất {min(wins)*100:.2f}%")
    print(f"- Tương quan cửa sổ này ↔ cửa sổ kế tiếp: **r = {r:+.3f}** (n={len(pairs)} cặp)")
    if nxt:
        print(f"- Sau {len(nxt)} lần cửa sổ tốt như hiện tại, 30 ngày kế tiếp đạt trung bình "
              f"**{statistics.mean(nxt)*100:.2f}%** (lift {statistics.mean(nxt)/p0:.3f})\n")

print("\n## Kết luận\n")
print("Cơ chế bù trừ nếu tồn tại phải hiện ra ở A, B, C hoặc E dưới dạng lift lệch rõ "
      "khỏi 1,00 theo đúng một chiều, ở D dưới dạng độ lệch co lại, ở F dưới dạng "
      "chiến lược bù lãi hơn đối chứng, và ở G dưới dạng cửa sổ tốt kéo theo cửa sổ tốt.")
