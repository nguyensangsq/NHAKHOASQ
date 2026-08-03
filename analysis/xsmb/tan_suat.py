#!/usr/bin/env python3
"""
Bảng tần suất đầy đủ 100 con số XSMB — nhiều cửa sổ thời gian + gan + kiểm định đều.

    python3 tan_suat.py [số ngày cửa sổ chính, mặc định 30]

Cột:
  20/30/60/90 ngày = số ngày con đó về trong N kỳ gần nhất
  Gan             = số ngày liên tiếp chưa về, tính tới kỳ cuối cùng trong dữ liệu
  20 năm          = tỉ lệ về trên toàn bộ lịch sử
"""
import sys
from collections import Counter

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import importlib
_m = importlib.import_module('cau_overlap')
rows = _m.rows
last = len(rows) - 1
D = len(rows)
ALL = [f"{i:02d}" for i in range(100)]
MAIN = int(sys.argv[1]) if len(sys.argv) > 1 else 30

def freq(w):
    c = Counter()
    for j in range(max(0, last - w + 1), last + 1):
        c.update(rows[j]['loto'])
    return c

WINDOWS = sorted({20, 30, 60, 90, MAIN})
F = {w: freq(w) for w in WINDOWS}

gan = {}
for n in ALL:
    g = 0
    for j in range(last, -1, -1):
        if n in rows[j]['loto']:
            break
        g += 1
    gan[n] = g

cAll = Counter()
for r in rows:
    cAll.update(r['loto'])

print(f"# Tần suất 100 con số XSMB — dữ liệu tới {rows[last]['date']:%d/%m/%Y} ({D} kỳ)\n")

rank = sorted(ALL, key=lambda n: (-F[MAIN].get(n, 0), -F[60].get(n, 0), gan[n]))
print("| # | Số | " + " | ".join(f"{w} ngày" for w in WINDOWS) + " | Gan | 20 năm |")
print("|---|---|" + "---|" * (len(WINDOWS) + 2))
for i, n in enumerate(rank, 1):
    cells = " | ".join(str(F[w].get(n, 0)) for w in WINDOWS)
    print(f"| {i} | **{n}** | {cells} | {gan[n]} | {cAll[n]/D*100:.1f}% |")

# Kiểm định: 100 con có thật sự lệch nhau không?
exp = sum(cAll.values()) / 100
chi = sum((cAll[n] - exp) ** 2 / exp for n in ALL)
print(f"\n## Kiểm định tính đều trên toàn lịch sử\n")
print(f"- Trung bình mỗi con về **{exp:.0f} lần / {D} kỳ = {exp/D*100:.2f}%**")
print(f"- Thấp nhất {min(cAll[n] for n in ALL)} lượt, cao nhất {max(cAll[n] for n in ALL)} lượt")
print(f"- Chi-square = **{chi:.1f}** (df = 99, ngưỡng 5% = 123,2)")
print(f"- Kết luận: **{'CÓ số được ưu ái' if chi > 123.2 else 'ĐỀU — không con nào được ưu ái'}**")

# Cửa sổ ngắn lệch bao nhiêu là bình thường?
import random, statistics
random.seed(0)
p = exp / D
sim = []
for _ in range(20000):
    sim.append(max(sum(1 for _ in range(MAIN) if random.random() < p) for _ in range(100)))
sim.sort()
print(f"\n## Trong {MAIN} ngày, con 'nóng nhất' thường về mấy lần?\n")
print(f"Mô phỏng 20.000 lần, 100 con ngẫu nhiên độc lập, p={p:.3f}:")
print(f"- Trung vị của con nóng nhất: **{sim[len(sim)//2]}/{MAIN}**")
print(f"- Ngưỡng 95%: **{sim[int(len(sim)*0.95)]}/{MAIN}** | Ngưỡng 99%: {sim[int(len(sim)*0.99)]}/{MAIN}")
print(f"- Thực tế cao nhất: **{F[MAIN][rank[0]]}/{MAIN}** (con {rank[0]})")
