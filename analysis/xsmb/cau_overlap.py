#!/usr/bin/env python3
"""
Kết nối các cầu XSMB — đo tỉ lệ về khi NHIỀU CẦU TRÙNG NHAU.

Với mỗi ngày nguồn D (chỉ dùng dữ liệu tới hết D), mỗi "cầu" sinh ra một tập số
2 chữ số cho ngày D+1. Script đếm mỗi số được bao nhiêu cầu cùng chọn (mức trùng
k), rồi đo tỉ lệ số đó vào dàn lô ngày D+1 so với nền ngẫu nhiên p₀.

    python3 cau_overlap.py [đường-dẫn-xsmb.csv]

Các cầu được lấy đúng theo định nghĩa trong skill:
  - Cầu Cũ / Cầu X / Cầu Y      (skill xsmb-3-cau)
  - 10 Bộ Bất Tử                (skill loc-bo-10-bt)
  - Scoring V1+ gan đẹp, top 10 (skill xsmb-daily-cau)
  - Cầu ghép vị trí 11.342 cặp  (skill xsmb-daily-cau)

Chỉ thống kê mô tả + backtest trung thực. KHÔNG dự đoán "số sắp về".
"""
import csv, math, os, sys, statistics
from collections import Counter, defaultdict
from datetime import date

DEFAULT_DATA = os.environ.get("XSMB_CSV", "/root/.claude/skills/loc-bo-10-bt/data/xsmb.csv")

WIDTHS = {'special': 5, 'prize1': 5, 'prize2_1': 5, 'prize2_2': 5,
          'prize3_1': 5, 'prize3_2': 5, 'prize3_3': 5, 'prize3_4': 5, 'prize3_5': 5, 'prize3_6': 5,
          'prize4_1': 4, 'prize4_2': 4, 'prize4_3': 4, 'prize4_4': 4,
          'prize5_1': 4, 'prize5_2': 4, 'prize5_3': 4, 'prize5_4': 4, 'prize5_5': 4, 'prize5_6': 4,
          'prize6_1': 3, 'prize6_2': 3, 'prize6_3': 3,
          'prize7_1': 2, 'prize7_2': 2, 'prize7_3': 2, 'prize7_4': 2}
ORDER = list(WIDTHS)

# ── Dữ liệu ───────────────────────────────────────────────────────────────────
def load(path):
    out = []
    with open(path) as f:
        for r in csv.DictReader(f):
            padded = {p: str(int(r[p])).zfill(WIDTHS[p]) for p in ORDER}
            out.append({'date': date.fromisoformat(r['date']), 'p': padded,
                        'loto': set(padded[p][-2:] for p in ORDER)})
    return out

rows = load(sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else DEFAULT_DATA)
N = len(rows)
DIG = [[int(c) for p in ORDER for c in r['p'][p]] for r in rows]   # 107 chữ số/ngày
NDIG = len(DIG[0])

def dig(row, prize, pos):
    return row['p'][prize][pos - 1]

def pair(row, a, b):
    return dig(row, *a) + dig(row, *b)

# ── Định nghĩa cầu ────────────────────────────────────────────────────────────
CAU_CU = [(('special', 4), ('prize2_1', 4)), (('special', 4), ('prize3_1', 5)),
          (('prize2_1', 4), ('prize3_1', 5))]
CAU_X = [(('prize7_1', 2), ('prize3_1', 1)), (('prize7_1', 1), ('prize3_3', 2)),
         (('special', 3), ('prize5_5', 4))]
CAU_Y = [(('special', 4), ('prize4_2', 2)), (('prize4_4', 3), ('prize3_5', 5)),
         (('prize3_3', 1), ('prize5_2', 2))]

GMAP = {'GĐB-1': 'special', 'G1-1': 'prize1'}
for g, (base, cnt) in {'G2': ('prize2_', 2), 'G3': ('prize3_', 6), 'G4': ('prize4_', 4),
                       'G5': ('prize5_', 6), 'G6': ('prize6_', 3), 'G7': ('prize7_', 4)}.items():
    for i in range(1, cnt + 1):
        GMAP[f'{g}-{i}'] = f'{base}{i}'

def parse_pos(tok):
    *head, pos = tok.split('-')
    return (GMAP['-'.join(head)], int(pos))

BO_RAW = {
    'Bo1':  [('G3-2-2', 'G6-1-3'), ('G3-2-2', 'G7-3-1'), ('G3-1-4', 'G6-1-3')],
    'Bo2':  [('G5-2-1', 'G3-5-1'), ('G6-1-2', 'G2-2-5'), ('G5-4-3', 'GĐB-1-5')],
    'Bo3':  [('G4-2-3', 'G6-1-3'), ('G5-1-2', 'G6-2-3'), ('G4-2-4', 'G3-4-5')],
    'Bo4':  [('G3-2-5', 'G4-4-2'), ('G3-3-1', 'G6-2-2'), ('G5-3-2', 'G4-4-4')],
    'Bo5':  [('G4-4-1', 'G5-3-2'), ('G4-2-4', 'G2-1-4'), ('G4-1-1', 'G2-2-3')],
    'Bo6':  [('G3-4-5', 'G3-1-4'), ('G7-3-2', 'G7-4-1'), ('G4-4-1', 'G5-5-4')],
    'Bo7':  [('G5-5-3', 'G4-3-1'), ('G4-3-2', 'G5-2-3'), ('G4-4-3', 'G2-1-1')],
    'Bo8':  [('G1-1-4', 'G5-4-4'), ('G3-1-1', 'G5-2-4'), ('G4-2-3', 'G3-2-2')],
    'Bo9':  [('G5-2-1', 'G3-1-4'), ('G6-2-2', 'GĐB-1-1'), ('G3-1-5', 'G5-6-4')],
    'Bo10': [('G3-4-4', 'G7-2-1'), ('G7-4-2', 'G5-6-4'), ('G5-2-3', 'G2-1-3')],
}
BO = {k: [(parse_pos(a), parse_pos(b)) for a, b in v] for k, v in BO_RAW.items()}

def v_cau(defs):
    return lambda i: set(pair(rows[i], a, b) for a, b in defs)

def v_bo_union(i):
    return set(pair(rows[i], a, b) for pairs in BO.values() for a, b in pairs)

def v_scoring(i):
    """Scoring V1+ gan đẹp — công thức khoá của skill, lấy top 10."""
    if i < 30:
        return set()
    ALL = [f"{n:02d}" for n in range(100)]
    f30 = Counter()
    for j in range(i - 29, i + 1):
        f30.update(rows[j]['loto'])
    gan = {}
    for num in ALL:
        g = 0
        for idx in range(i, max(-1, i - 50), -1):
            if num in rows[idx]['loto']:
                break
            g += 1
        gan[num] = g
    last1, last2 = rows[i]['loto'], rows[i - 1]['loto']
    roi2 = last1 & last2
    sc = {}
    for num in ALL:
        s = f30.get(num, 0) * 1.5
        g = gan[num]
        if 3 <= g <= 7: s += 6.0
        elif 8 <= g <= 12: s += 2.0
        elif g > 15: s -= 3.0
        if num in roi2: s -= 2.0
        elif num in last1: s += 0.5
        if f30.get(num, 0) / 30 > 0.3 and g >= 3: s += 1.5
        sc[num] = s
    return set(n for n, _ in sorted(sc.items(), key=lambda x: (-x[1], x[0]))[:10])

_ghep = {}
def ghep(i):
    """Quét 11.342 cặp vị trí trên 3 ngày i-2, i-1, i → (cầu 3 ngày, đếm cặp)."""
    if i in _ghep:
        return _ghep[i]
    if i < 2:
        _ghep[i] = (set(), Counter())
        return _ghep[i]
    d1, d2, d3 = DIG[i - 2], DIG[i - 1], DIG[i]
    star, cnt = set(), Counter()
    for a in range(NDIG):
        b2, b3, b1 = d2[a] * 10, d3[a] * 10, d1[a] * 10
        for b in range(NDIG):
            if a == b:
                continue
            n2, n3 = b2 + d2[b], b3 + d3[b]
            if n2 == n3:
                num = f"{n3:02d}"
                cnt[num] += 1
                if b1 + d1[b] == n2:
                    star.add(num)
    _ghep[i] = (star, cnt)
    return _ghep[i]

def v_ghep(i):
    star, cnt = ghep(i)
    return star | set(n for n, _ in sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[:10])

# 6 cầu ĐỘC LẬP — không cầu nào là tập con của cầu khác, nếu không mức trùng k
# sẽ bị thổi phồng giả tạo.
VOTERS = [('CauCu', v_cau(CAU_CU)), ('CauX', v_cau(CAU_X)), ('CauY', v_cau(CAU_Y)),
          ('Bo10', v_bo_union), ('Scoring', v_scoring), ('Ghep', v_ghep)]
NAMES = [n for n, _ in VOTERS]

_picks = {}
def picks_at(i):
    if i not in _picks:
        _picks[i] = {n: f(i) for n, f in VOTERS}
    return _picks[i]

def z(h, n, p0):
    return 0.0 if n == 0 else (h / n - p0) / math.sqrt(p0 * (1 - p0) / n)

def run(start, end, label):
    idxs = [i for i in range(N - 1)
            if start <= rows[i]['date'] <= end and (rows[i + 1]['date'] - rows[i]['date']).days == 1]
    if not idxs:
        return None
    base = sum(len(rows[i + 1]['loto']) for i in idxs) / len(idxs) / 100
    per, byk, prs, tri = (defaultdict(lambda: [0, 0]) for _ in range(4))
    for i in idxs:
        nxt, p = rows[i + 1]['loto'], picks_at(i)
        votes = Counter()
        for n in NAMES:
            for num in p[n]:
                per[n][1] += 1
                votes[num] += 1
                if num in nxt:
                    per[n][0] += 1
        for num, k in votes.items():
            byk[k][1] += 1
            if num in nxt:
                byk[k][0] += 1
        for a in range(len(NAMES)):
            for b in range(a + 1, len(NAMES)):
                for num in p[NAMES[a]] & p[NAMES[b]]:
                    prs[(NAMES[a], NAMES[b])][1] += 1
                    if num in nxt:
                        prs[(NAMES[a], NAMES[b])][0] += 1
        v3 = Counter()
        for n in ('CauCu', 'CauX', 'CauY'):
            v3.update(p[n])
        for num, k in v3.items():
            tri[k][1] += 1
            if num in nxt:
                tri[k][0] += 1
    return dict(label=label, n=len(idxs), base=base, per=per, byk=byk, prs=prs, tri=tri)

if __name__ == "__main__":
    PERIODS = [(date(2006, 1, 1), date(2015, 12, 31), '2006–2015'),
               (date(2016, 1, 1), date(2020, 12, 31), '2016–2020'),
               (date(2021, 1, 1), date(2023, 12, 31), '2021–2023'),
               (date(2024, 1, 1), date(2026, 12, 31), '2024–2026')]

    res = [r for r in (run(a, b, l) for a, b, l in PERIODS) if r]
    allr = run(date(2006, 1, 1), date(2026, 12, 31), 'TOÀN BỘ')

    print("## A. Từng cầu chạy riêng — Lift theo giai đoạn (1.00 = đúng bằng ngẫu nhiên)\n")
    print("| Cầu | " + " | ".join(r['label'] for r in res) + " | TOÀN BỘ |")
    print("|" + "---|" * (len(res) + 2))
    for n in NAMES:
        cells = [f"{r['per'][n][0] / r['per'][n][1] / r['base']:.3f}" if r['per'][n][1] else "—" for r in res]
        h, t = allr['per'][n]
        print(f"| {n} | " + " | ".join(cells) + f" | {h / t / allr['base']:.3f} (z={z(h, t, allr['base']):+.1f}) |")

    print("\n## B. Mức trùng k (bao nhiêu cầu độc lập cùng chọn 1 số) → tỉ lệ về\n")
    for r in res + [allr]:
        print(f"### {r['label']} — {r['n']} ngày, nền p₀={r['base']:.4f}\n")
        print("| k | Lượt | Trúng | Tỉ lệ | Lift | z |")
        print("|---|---|---|---|---|---|")
        for k in sorted(r['byk']):
            h, t = r['byk'][k]
            print(f"| {k} | {t} | {h} | {h / t * 100:.2f}% | {h / t / r['base']:.3f} | {z(h, t, r['base']):+.2f} |")
        print()

    print("## C. Riêng 3 cầu cố định (Cũ / X / Y) — khi ≥2 cầu ra cùng 1 số\n")
    print("| Giai đoạn | k=1 | k=2 | k=3 | Lift k≥2 | z k≥2 |")
    print("|---|---|---|---|---|---|")
    for r in res + [allr]:
        c = [f"{r['tri'][k][1]} / {r['tri'][k][0] / r['tri'][k][1] * 100:.1f}%" if r['tri'][k][1] else "0 / —"
             for k in (1, 2, 3)]
        h2 = sum(r['tri'][k][0] for k in (2, 3))
        t2 = sum(r['tri'][k][1] for k in (2, 3))
        print(f"| {r['label']} | {c[0]} | {c[1]} | {c[2]} | "
              f"{h2 / t2 / r['base']:.3f} | {z(h2, t2, r['base']):+.2f} |" if t2 else
              f"| {r['label']} | {c[0]} | {c[1]} | {c[2]} | — | — |")

    print("\n## D. Từng cặp cầu — chỉ tính số CẢ HAI cùng chọn\n")
    print("| Cặp cầu | Lượt trùng | Trúng | Tỉ lệ | Lift toàn bộ | z | Lift 2024–2026 |")
    print("|---|---|---|---|---|---|---|")
    recent = res[-1]
    for (a, b), (h, t) in sorted(allr['prs'].items(), key=lambda x: -(x[1][0] / x[1][1] if x[1][1] else 0)):
        if t < 100:
            continue
        hr, tr = recent['prs'][(a, b)]
        rec = f"{hr / tr / recent['base']:.3f} (n={tr})" if tr >= 20 else "mẫu nhỏ"
        print(f"| {a} + {b} | {t} | {h} | {h / t * 100:.2f}% | {h / t / allr['base']:.3f} | "
              f"{z(h, t, allr['base']):+.2f} | {rec} |")

    zs = [abs(z(h, t, allr['base'])) for h, t in allr['prs'].values() if t >= 100]
    thr = abs(statistics.NormalDist().inv_cdf(1 - 0.05 / (2 * len(zs))))
    print(f"\n## E. Hiệu chỉnh đa so sánh\n")
    print(f"- Số cặp kiểm định: {len(zs)} | |z| lớn nhất: {max(zs):.2f}")
    print(f"- Ngưỡng Bonferroni (α=0.05): |z| > {thr:.2f} → {sum(1 for v in zs if v > thr)} cặp vượt ngưỡng")
